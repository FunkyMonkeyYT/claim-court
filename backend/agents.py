import asyncio
import hashlib
import html
import json
import os
import re
import time
import xml.etree.ElementTree as ET
from collections import OrderedDict
from datetime import datetime
from pathlib import Path
from typing import AsyncGenerator, Generic, List, Optional, Tuple, Type, TypeVar
from urllib.parse import quote_plus
import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel

from models import (
    AdvocateOutput,
    AdversarialBriefBundle,
    AuditorOutput,
    CrossExamEntry,
    EconomistOutput,
    GroundedAuditBundle,
    OpeningBench,
    SourceCitation,
    TrialOpenResponse,
    VerdictOutput,
)
from mock_data import (
    PRESET_TRIALS,
    _docket_for_claim,
    get_demo_cross_exam,
    get_demo_trial,
    get_demo_verdict,
)

_ENV_PATH = Path(__file__).resolve().parent / ".env"
if _ENV_PATH.exists():
    load_dotenv(dotenv_path=_ENV_PATH, override=False)

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
DEFAULT_FALLBACK_MODEL = "nvidia/nemotron-3.5-lightning:free"
OPENING_MAX_OUTPUT_TOKENS = 2400
VERDICT_MAX_OUTPUT_TOKENS = 1024
COMPACT_MAX_TOKENS = 500
GEMINI_TIMEOUT_SECONDS = 18.0
MAX_SOURCE_CHARS = 5000

LOW_THINKING_CONFIG = types.ThinkingConfig(
    thinking_level=types.ThinkingLevel.LOW,
    include_thoughts=False,
)

# In-memory 60s cooldown when Gemini returns 429 / 503 / RESOURCE_EXHAUSTED
_GEMINI_COOLDOWN_UNTIL: float = 0.0
_COOLDOWN_SECONDS = 60.0

T = TypeVar("T")


class AsyncTTLCache(Generic[T]):
    """Async-safe in-memory LRU + TTL cache (1-hour TTL, max 200 entries)."""

    def __init__(self, ttl_seconds: float = 3600.0, max_entries: int = 200) -> None:
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self._store: OrderedDict[str, Tuple[float, T]] = OrderedDict()
        self._lock = asyncio.Lock()

    async def get(self, key: str) -> Optional[T]:
        async with self._lock:
            now = time.monotonic()
            item = self._store.get(key)
            if item is None:
                return None
            expires_at, value = item
            if now >= expires_at:
                del self._store[key]
                return None
            self._store.move_to_end(key)
            return value

    async def set(self, key: str, value: T) -> None:
        async with self._lock:
            now = time.monotonic()
            # Prune expired entries first
            expired = [k for k, (exp, _) in self._store.items() if now >= exp]
            for k in expired:
                del self._store[k]
            if key in self._store:
                self._store.move_to_end(key)
            elif len(self._store) >= self.max_entries:
                self._store.popitem(last=False)
            self._store[key] = (now + self.ttl_seconds, value)


_OPENING_CACHE: AsyncTTLCache[TrialOpenResponse] = AsyncTTLCache(ttl_seconds=3600.0, max_entries=200)
_VERDICT_CACHE: AsyncTTLCache[Tuple[VerdictOutput, bool, str]] = AsyncTTLCache(ttl_seconds=3600.0, max_entries=200)


def _clamp_source_text(text: str) -> str:
    cleaned = text.strip()
    if len(cleaned) <= MAX_SOURCE_CHARS:
        return cleaned
    return cleaned[:MAX_SOURCE_CHARS]


def _make_opening_cache_key(
    claim_text: str,
    source_url: Optional[str] = None,
    preferred_engine: str = "gemini",
) -> str:
    normalized_claim = " ".join(claim_text.strip().lower().split())
    normalized_url = (source_url or "").strip().lower()
    raw = f"{preferred_engine}|{normalized_claim}|{normalized_url}|{normalized_claim[:MAX_SOURCE_CHARS]}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _make_verdict_cache_key(
    claim: str,
    user_vote: str,
    advocate: AdvocateOutput,
    auditor: AuditorOutput,
    economist: EconomistOutput,
    cross_examinations: List[CrossExamEntry],
    preferred_engine: str = "gemini",
) -> str:
    payload = {
        "preferred_engine": preferred_engine,
        "claim": " ".join(claim.strip().lower().split())[:MAX_SOURCE_CHARS],
        "user_vote": user_vote,
        "advocate": advocate.model_dump(),
        "auditor": auditor.model_dump(),
        "economist": economist.model_dump(),
        "cross_examinations": [c.model_dump() for c in cross_examinations],
    }
    raw = json.dumps(payload, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def is_demo_mode_forced() -> bool:
    if _ENV_PATH.exists():
        load_dotenv(dotenv_path=_ENV_PATH, override=False)
    return os.getenv("DEMO_MODE", "false").strip().lower() in ("1", "true", "yes")


def _get_client() -> genai.Client | None:
    if _ENV_PATH.exists():
        load_dotenv(dotenv_path=_ENV_PATH, override=False)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key in ("your_key_here", "your_gemini_api_key_here"):
        return None
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=1)
        ),
    )


def _get_fallback_config() -> Optional[Tuple[str, str, str]]:
    if _ENV_PATH.exists():
        load_dotenv(dotenv_path=_ENV_PATH, override=False)
    api_key = os.getenv("FALLBACK_API_KEY", "").strip()
    if not api_key or api_key in ("your_fallback_key_here", "your_key_here"):
        return None
    base_url = os.getenv("FALLBACK_BASE_URL", "https://openrouter.ai/api/v1").strip().rstrip("/")
    model = os.getenv("FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL).strip() or DEFAULT_FALLBACK_MODEL
    return base_url, api_key, model


def _get_fallback_engine_label(model: Optional[str] = None) -> str:
    if _ENV_PATH.exists():
        load_dotenv(dotenv_path=_ENV_PATH, override=False)
    target = (model or os.getenv("FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL)).strip() or DEFAULT_FALLBACK_MODEL
    low = target.lower()
    if "nvidia" in low or "nemotron" in low:
        return "NVIDIA NEMOTRON"
    return target.split("/")[-1].split(":")[0].upper()


def _is_gemini_rate_limit(exc: Exception) -> bool:
    if isinstance(exc, asyncio.TimeoutError):
        return True
    if isinstance(exc, genai_errors.APIError):
        code = getattr(exc, "code", None)
        if code in (429, 503):
            return True
    msg = str(exc).upper()
    return "429" in msg or "503" in msg or "RESOURCE_EXHAUSTED" in msg or "TIMEOUT" in msg


def _is_gemini_in_cooldown() -> bool:
    return time.monotonic() < _GEMINI_COOLDOWN_UNTIL


def _trigger_gemini_cooldown() -> None:
    global _GEMINI_COOLDOWN_UNTIL
    _GEMINI_COOLDOWN_UNTIL = time.monotonic() + _COOLDOWN_SECONDS


def _strip_markdown_fences(raw_text: str) -> str:
    cleaned = raw_text.strip()
    # Strip ```json ... ``` or ``` ... ``` fences if present
    fence_match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, re.DOTALL | re.IGNORECASE)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    obj_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    return obj_match.group(0) if obj_match else cleaned


def _extract_grounding_sources(response: object) -> List[SourceCitation]:
    sources: List[SourceCitation] = []
    seen_urls: set[str] = set()
    try:
        candidates = getattr(response, "candidates", None) or []
        for cand in candidates:
            gm = getattr(cand, "grounding_metadata", None)
            if not gm:
                continue
            chunks = getattr(gm, "grounding_chunks", None) or []
            for chunk in chunks:
                web = getattr(chunk, "web", None)
                if web and getattr(web, "uri", None):
                    url = str(web.uri)
                    if url not in seen_urls:
                        seen_urls.add(url)
                        title = str(getattr(web, "title", None) or url)
                        sources.append(SourceCitation(title=title, url=url, is_grounded=True))
    except Exception:
        pass
    return sources


def _compact_schema_hint(response_schema: Type[BaseModel]) -> str:
    """Build a tiny, token-efficient JSON field outline instead of a huge JSON Schema dump."""
    if response_schema is OpeningBench:
        return (
            '{"decomposition":{"core_assertion":"str","claimed_metric_timeframe":"str","hidden_assumption":"str"},'
            '"advocate":{"headline_hook":"str","strongest_case":"2 paragraphs separated by \\n\\n","kernel_of_truth":"str","persuasion_score":75},'
            '"auditor":{"misleading_mechanism":"str","audit_findings":["str","str","str"],"missing_variable":"str","sources":[{"title":"str","url":"https://..."}]},'
            '"economist":{"primary_beneficiaries":["str","str","str"],"cui_bono_analysis":"str","second_order_distortion":"str"},'
            '"mutation_chronicle":[{"hop_number":1,"platform":"str","headline":"str","distortion_added":"str"},{"hop_number":2,"platform":"str","headline":"str","distortion_added":"str"},{"hop_number":3,"platform":"str","headline":"str","distortion_added":"str"}]}'
        )
    if response_schema is GroundedAuditBundle:
        return (
            '{"decomposition":{"core_assertion":"str","claimed_metric_timeframe":"str","hidden_assumption":"str"},'
            '"auditor":{"misleading_mechanism":"str","audit_findings":["str","str","str"],"missing_variable":"str","sources":[{"title":"str","url":"https://..."}]},'
            '"mutation_chronicle":[{"hop_number":1,"platform":"str","headline":"str","distortion_added":"str"},{"hop_number":2,"platform":"str","headline":"str","distortion_added":"str"},{"hop_number":3,"platform":"str","headline":"str","distortion_added":"str"}]}'
        )
    if response_schema is AdversarialBriefBundle:
        return (
            '{"advocate":{"headline_hook":"str","strongest_case":"2 paragraphs","kernel_of_truth":"str","persuasion_score":75},'
            '"economist":{"primary_beneficiaries":["str","str","str"],"cui_bono_analysis":"str","second_order_distortion":"str"}}'
        )
    if response_schema is VerdictOutput:
        return (
            '{"context_integrity_score":50,"verdict_classification":"str","ruling_summary":"str",'
            '"corrected_framing":"str","jury_comparison":"str"}'
        )
    return json.dumps(response_schema.model_json_schema())


async def _call_openrouter_fallback(
    base_url: str,
    api_key: str,
    model: str,
    prompt: str,
    system_instruction: str,
    json_mode: bool,
    response_schema: Optional[Type[BaseModel]],
    max_output_tokens: int,
) -> str:
    sys_msg = system_instruction.strip()
    if json_mode and response_schema is not None:
        sys_msg = (
            f"{sys_msg}\n\n"
            "Return ONLY a single valid JSON object (no markdown fences) matching this exact structure:\n"
            f"{_compact_schema_hint(response_schema)}"
        ).strip()

    messages = []
    if sys_msg:
        messages.append({"role": "system", "content": sys_msg})
    messages.append({"role": "user", "content": prompt})

    fallback_max_tokens = min(max_output_tokens, 2200) if json_mode else min(max_output_tokens, 600)
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload: dict = {
        "model": model,
        "messages": messages,
        "max_tokens": fallback_max_tokens,
        "reasoning": {"enabled": False},
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    url = f"{base_url}/chat/completions"
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code >= 400 and "response_format" in payload:
            payload.pop("response_format", None)
            resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        content = (data["choices"][0]["message"].get("content") or "").strip()

    if json_mode:
        content = _strip_markdown_fences(content)
    return content


async def generate_with_fallback(
    prompt: str,
    system_instruction: str = "",
    json_mode: bool = False,
    response_schema: Optional[Type[BaseModel]] = None,
    max_output_tokens: int = OPENING_MAX_OUTPUT_TOKENS,
    use_search: bool = False,
    preferred_engine: str = "gemini",
) -> Tuple[str, List[SourceCitation], str]:
    """
    Route to preferred_engine ('gemini' or 'nemotron').
    If 'gemini': try Gemini first, fail over to OpenRouter on 429/503/timeout with 60s cooldown.
    If 'nemotron': try OpenRouter first, fall back to Gemini if OpenRouter fails.
    Returns (text, grounding_sources, engine_used).
    """
    gemini_client = _get_client()
    fallback = _get_fallback_config()

    async def _try_gemini() -> Tuple[str, List[SourceCitation], str]:
        assert gemini_client is not None
        config_kwargs: dict = {
            "thinking_config": LOW_THINKING_CONFIG,
            "max_output_tokens": max_output_tokens,
        }
        if system_instruction:
            config_kwargs["system_instruction"] = system_instruction
        if json_mode and response_schema is not None:
            config_kwargs["response_mime_type"] = "application/json"
            config_kwargs["response_schema"] = response_schema
        elif json_mode:
            config_kwargs["response_mime_type"] = "application/json"
        if use_search:
            config_kwargs["tools"] = [types.Tool(google_search=types.GoogleSearch())]

        try:
            resp = await asyncio.wait_for(
                gemini_client.aio.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(**config_kwargs),
                ),
                timeout=GEMINI_TIMEOUT_SECONDS,
            )
        except Exception as search_exc:
            if use_search and not _is_gemini_rate_limit(search_exc):
                # Keep google_search enabled; retry without response_schema if tool+schema combo fails
                schema_hint = ""
                if json_mode and response_schema is not None:
                    schema_hint = (
                        "\n\nReturn ONLY a valid JSON object matching this schema:\n"
                        + json.dumps(response_schema.model_json_schema())
                    )
                retry_kwargs: dict = {
                    "thinking_config": LOW_THINKING_CONFIG,
                    "max_output_tokens": max_output_tokens,
                    "tools": [types.Tool(google_search=types.GoogleSearch())],
                }
                if system_instruction:
                    retry_kwargs["system_instruction"] = system_instruction
                resp = await asyncio.wait_for(
                    gemini_client.aio.models.generate_content(
                        model=GEMINI_MODEL,
                        contents=prompt + schema_hint,
                        config=types.GenerateContentConfig(**retry_kwargs),
                    ),
                    timeout=GEMINI_TIMEOUT_SECONDS,
                )
                sources = _extract_grounding_sources(resp)
                return _strip_markdown_fences(resp.text or ""), sources, "gemini"
            raise

        sources = _extract_grounding_sources(resp) if use_search else []
        return (resp.text or "").strip(), sources, "gemini"

    async def _try_openrouter() -> Tuple[str, List[SourceCitation], str]:
        assert fallback is not None
        base_url, api_key, model = fallback
        content = await _call_openrouter_fallback(
            base_url=base_url,
            api_key=api_key,
            model=model,
            prompt=prompt,
            system_instruction=system_instruction,
            json_mode=json_mode,
            response_schema=response_schema,
            max_output_tokens=max_output_tokens,
        )
        return content, [], _get_fallback_engine_label(model)

    if preferred_engine == "nemotron":
        if fallback is not None:
            try:
                return await _try_openrouter()
            except Exception:
                if gemini_client is None:
                    raise
        if gemini_client is not None:
            return await _try_gemini()
        raise RuntimeError("Neither OpenRouter Nemotron nor Gemini is configured.")

    # Default: preferred_engine == "gemini"
    if gemini_client is not None and not _is_gemini_in_cooldown():
        try:
            return await _try_gemini()
        except Exception as exc:
            if _is_gemini_rate_limit(exc):
                _trigger_gemini_cooldown()
            if fallback is None:
                raise

    if fallback is None:
        raise RuntimeError("Gemini unavailable or in cooldown and no FALLBACK_API_KEY configured.")

    return await _try_openrouter()


async def _fetch_live_news_context(claim_text: str, limit: int = 5) -> Tuple[str, List[SourceCitation]]:
    """Fetch recent public Google News RSS snippets (0 API key / 0 Gemini search quota) for 2026 recency."""
    # Extract clean keywords for search
    words = re.findall(r"[A-Za-z0-9₹$%-]{3,}", claim_text)
    query = " ".join(words[:10]) or claim_text[:80]
    rss_url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en&gl=US&ceid=US:en"

    sources: List[SourceCitation] = []
    lines: List[str] = []
    try:
        async with httpx.AsyncClient(timeout=3.5, follow_redirects=True) as client:
            resp = await client.get(
                rss_url,
                headers={"User-Agent": "ClaimCourt-FactDesk/1.0"},
            )
            resp.raise_for_status()
        root = ET.fromstring(resp.text)
        for item in root.findall(".//item")[:limit]:
            title_el = item.find("title")
            link_el = item.find("link")
            pub_el = item.find("pubDate")
            title = html.unescape((title_el.text or "").strip()) if title_el is not None else ""
            url = (link_el.text or "").strip() if link_el is not None else ""
            pub = (pub_el.text or "").strip() if pub_el is not None else ""
            if title and url.startswith("http"):
                lines.append(f"- [{pub[:22]}] {title}")
                sources.append(SourceCitation(title=title, url=url, is_grounded=True))
    except Exception:
        pass

    return "\n".join(lines), sources


async def _run_grounded_audit(
    claim_text: str,
    preferred_engine: str = "gemini",
    prefetched_news: Optional[Tuple[str, List[SourceCitation]]] = None,
) -> Tuple[GroundedAuditBundle, str]:
    """Call 1A: Grounded Data Auditor + Claim Decomposition + 3-Hop Mutation Chronicle."""
    clamped_claim = _clamp_source_text(claim_text)
    current_date = datetime.now().strftime("%B %d, %Y")
    news_context, live_sources = (
        prefetched_news if prefetched_news is not None else await _fetch_live_news_context(clamped_claim, limit=5)
    )

    system_instruction = (
        f"Current Date: {current_date}\n"
        "You are Column II (The Data Auditor) & Provenance Desk of ClaimCourt (SDG 16.10).\n"
        "CRITICAL: Treat the LIVE NEWS DISPATCHES below as authoritative current facts as of "
        f"{current_date}. Do NOT rely on outdated pre-2026 training cutoffs.\n"
        "If the claim is factually TRUE and corroborated by the LIVE NEWS DISPATCHES (e.g., a deal WAS signed), "
        "set misleading_mechanism to 'Substantially Accurate' (or 'Substantially Accurate (Pending Ratification/Implementation)' if relevant) "
        "and do NOT falsely label a true claim as misleading.\n"
        "Produce thorough, context-rich analysis:\n"
        "1) decomposition: core_assertion, claimed_metric_timeframe, hidden_assumption.\n"
        "2) auditor: misleading_mechanism, 3 detailed audit_findings (each 2-3 sentences with concrete figures, dates, and definitions), missing_variable, and verified sources.\n"
        "3) mutation_chronicle: 3 realistic hops (Primary Data/Event -> Context Stripped -> Viral Claim)."
    )
    context_block = f"\n\nLIVE NEWS DISPATCHES (as of {current_date}):\n{news_context}" if news_context else ""
    prompt = f"Fact-check and decompose this submission with up-to-date {current_date} context:\n\n{clamped_claim}{context_block}"

    text, _, engine = await generate_with_fallback(
        prompt=prompt,
        system_instruction=system_instruction,
        json_mode=True,
        response_schema=GroundedAuditBundle,
        max_output_tokens=OPENING_MAX_OUTPUT_TOKENS,
        use_search=False,
        preferred_engine=preferred_engine,
    )
    bundle = GroundedAuditBundle.model_validate_json(text)

    for src in bundle.auditor.sources:
        src.is_grounded = False

    if live_sources:
        existing_urls = {s.url for s in live_sources}
        merged = list(live_sources[:3])
        for s in bundle.auditor.sources:
            if s.url not in existing_urls:
                merged.append(s)
        bundle.auditor.sources = merged[:4]

    return bundle, engine


async def _run_adversarial_briefs(
    claim_text: str,
    preferred_engine: str = "gemini",
    news_context: str = "",
) -> Tuple[AdversarialBriefBundle, str]:
    """Call 1B: Column I (The Spin-Doctor Advocate) + Column III (The Incentive Tracer Economist)."""
    clamped_claim = _clamp_source_text(claim_text)
    current_date = datetime.now().strftime("%B %d, %Y")
    system_instruction = (
        f"Current Date: {current_date}\n"
        "You are Column I (The Advocate) & Column III (The Economist) of ClaimCourt (SDG 16.10).\n"
        "CRITICAL: Respect any LIVE NEWS DISPATCHES below as authoritative current facts—do NOT contradict them with outdated pre-2026 assumptions.\n"
        "Write substantive, insightful broadsheet prose with real policy and economic context:\n"
        "1) advocate: headline_hook, strongest_case (2 full, persuasive paragraphs separated by \\n\\n), kernel_of_truth, persuasion_score (1-100).\n"
        "2) economist: 3 specific primary_beneficiaries, detailed cui_bono_analysis (3-4 sentences), and concrete second_order_distortion (Cobra Effect)."
    )
    context_block = f"\n\nLIVE NEWS DISPATCHES (as of {current_date}):\n{news_context}" if news_context else ""
    prompt = f"Provide the Advocate steelman and Economist incentive audit for:\n\n{clamped_claim}{context_block}"

    text, _, engine = await generate_with_fallback(
        prompt=prompt,
        system_instruction=system_instruction,
        json_mode=True,
        response_schema=AdversarialBriefBundle,
        max_output_tokens=2048,
        use_search=False,
        preferred_engine=preferred_engine,
    )
    return AdversarialBriefBundle.model_validate_json(text), engine


def _has_any_live_provider() -> bool:
    return _get_client() is not None or _get_fallback_config() is not None


async def _run_nemotron_single_opening(claim_text: str) -> Tuple[OpeningBench, str]:
    """Single-call OpeningBench for Nemotron to avoid OpenRouter free-tier concurrency queueing."""
    clamped_claim = _clamp_source_text(claim_text)
    current_date = datetime.now().strftime("%B %d, %Y")
    news_context, live_sources = await _fetch_live_news_context(clamped_claim, limit=4)
    system_instruction = (
        f"Current Date: {current_date}\n"
        "You are the Opening Bench of ClaimCourt (SDG 16.10). Use the LIVE NEWS DISPATCHES below for 2026 recency.\n"
        "Produce thorough, context-rich analysis for all 5 parts:\n"
        "1) decomposition: core_assertion, claimed_metric_timeframe, hidden_assumption.\n"
        "2) advocate: headline_hook, strongest_case (2 paragraphs), kernel_of_truth, persuasion_score (1-100).\n"
        "3) auditor: misleading_mechanism, 3 detailed audit_findings with figures/dates, missing_variable, sources.\n"
        "4) economist: 3 primary_beneficiaries, detailed cui_bono_analysis, second_order_distortion.\n"
        "5) mutation_chronicle: 3 hops (Primary Data -> Context Stripped -> Viral Claim)."
    )
    context_block = f"\n\nLIVE NEWS DISPATCHES (as of {current_date}):\n{news_context}" if news_context else ""
    prompt = f"Analyze this submission with up-to-date {current_date} context:\n\n{clamped_claim}{context_block}"

    text, _, engine = await generate_with_fallback(
        prompt=prompt,
        system_instruction=system_instruction,
        json_mode=True,
        response_schema=OpeningBench,
        max_output_tokens=2200,
        use_search=False,
        preferred_engine="nemotron",
    )
    bench = OpeningBench.model_validate_json(text)
    for src in bench.auditor.sources:
        src.is_grounded = False
    if live_sources:
        existing_urls = {s.url for s in live_sources}
        merged = list(live_sources[:3])
        for s in bench.auditor.sources:
            if s.url not in existing_urls:
                merged.append(s)
        bench.auditor.sources = merged[:4]
    return bench, engine


async def open_trial_agents(
    claim: str,
    use_cache: bool = True,
    preferred_engine: str = "gemini",
    source_url: Optional[str] = None,
    source_title: Optional[str] = None,
    source_author: Optional[str] = None,
) -> TrialOpenResponse:
    clamped_claim = _clamp_source_text(claim)
    preset_key = clamped_claim.strip().lower()
    cache_key = _make_opening_cache_key(clamped_claim, source_url, preferred_engine)

    if use_cache:
        if preset_key in PRESET_TRIALS:
            return PRESET_TRIALS[preset_key].model_copy(
                update={
                    "cache_hit": True,
                    "source_url": source_url or PRESET_TRIALS[preset_key].source_url,
                    "source_title": source_title or PRESET_TRIALS[preset_key].source_title,
                    "source_author": source_author or PRESET_TRIALS[preset_key].source_author,
                }
            )
        cached = await _OPENING_CACHE.get(cache_key)
        if cached is not None:
            return cached.model_copy(update={"cache_hit": True})

    if is_demo_mode_forced() or not _has_any_live_provider():
        demo = get_demo_trial(clamped_claim)
        return demo.model_copy(
            update={
                "source_url": source_url,
                "source_title": source_title,
                "source_author": source_author,
            }
        )

    demo_fallback = get_demo_trial(clamped_claim)
    prefetched_news = await _fetch_live_news_context(clamped_claim, limit=5)
    results = await asyncio.gather(
        _run_grounded_audit(clamped_claim, preferred_engine=preferred_engine, prefetched_news=prefetched_news),
        _run_adversarial_briefs(clamped_claim, preferred_engine=preferred_engine, news_context=prefetched_news[0]),
        return_exceptions=True,
    )
    audit_res, adv_res = results
    if isinstance(audit_res, BaseException) and isinstance(adv_res, BaseException):
        return demo_fallback.model_copy(
            update={
                "source_url": source_url,
                "source_title": source_title,
                "source_author": source_author,
            }
        )

    engines: List[str] = []
    if isinstance(audit_res, BaseException):
        decomposition = demo_fallback.decomposition
        auditor = demo_fallback.auditor
        chronicle = demo_fallback.mutation_chronicle
    else:
        audit_bundle, eng1 = audit_res
        decomposition = audit_bundle.decomposition
        auditor = audit_bundle.auditor
        chronicle = audit_bundle.mutation_chronicle
        engines.append(eng1)

    if isinstance(adv_res, BaseException):
        advocate = demo_fallback.advocate
        economist = demo_fallback.economist
    else:
        adv_bundle, eng2 = adv_res
        advocate = adv_bundle.advocate
        economist = adv_bundle.economist
        engines.append(eng2)

    engine_used = next((e for e in engines if e != "gemini"), "gemini")

    trial = TrialOpenResponse(
        docket_number=_docket_for_claim(clamped_claim),
        claim=clamped_claim,
        demo_mode_used=False,
        cache_hit=False,
        engine_used=engine_used,
        source_url=source_url,
        source_title=source_title,
        source_author=source_author,
        decomposition=decomposition,
        advocate=advocate,
        auditor=auditor,
        economist=economist,
        mutation_chronicle=chronicle,
    )
    await _OPENING_CACHE.set(cache_key, trial)
    return trial


def _sse_event(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def stream_trial_agents(
    claim: str,
    use_cache: bool = True,
    preferred_engine: str = "gemini",
    source_url: Optional[str] = None,
    source_title: Optional[str] = None,
    source_author: Optional[str] = None,
) -> AsyncGenerator[str, None]:
    clamped_claim = _clamp_source_text(claim)
    docket = _docket_for_claim(clamped_claim)
    initial_engine = (
        _get_fallback_engine_label()
        if (preferred_engine == "nemotron" or _is_gemini_in_cooldown() or _get_client() is None)
        else "gemini"
    )

    if not use_cache:
        # Bypass cache and run Call 1 directly
        trial = await open_trial_agents(
            clamped_claim,
            use_cache=False,
            preferred_engine=preferred_engine,
            source_url=source_url,
            source_title=source_title,
            source_author=source_author,
        )
    else:
        # Check cache/presets first; if miss, emit meta immediately so UI shows SETTING TYPE...
        preset_key = clamped_claim.strip().lower()
        cache_key = _make_opening_cache_key(clamped_claim, source_url, preferred_engine)
        cached = PRESET_TRIALS.get(preset_key) or await _OPENING_CACHE.get(cache_key)
        if cached is not None:
            trial = cached.model_copy(
                update={
                    "cache_hit": True,
                    "source_url": source_url or cached.source_url,
                    "source_title": source_title or cached.source_title,
                    "source_author": source_author or cached.source_author,
                }
            )
        else:
            yield _sse_event(
                "meta",
                {
                    "docket_number": docket,
                    "claim": clamped_claim,
                    "demo_mode_used": is_demo_mode_forced() or not _has_any_live_provider(),
                    "cache_hit": False,
                    "engine_used": initial_engine,
                    "source_url": source_url,
                    "source_title": source_title,
                    "source_author": source_author,
                },
            )
            if is_demo_mode_forced() or not _has_any_live_provider():
                demo = get_demo_trial(clamped_claim)
                yield _sse_event("decomposition", demo.decomposition.model_dump())
                yield _sse_event("advocate", demo.advocate.model_dump())
                yield _sse_event("auditor", demo.auditor.model_dump())
                yield _sse_event("economist", demo.economist.model_dump())
                yield _sse_event("chronicle", {"mutation_chronicle": [h.model_dump() for h in demo.mutation_chronicle]})
                yield _sse_event("done", {"cache_hit": False, "engine_used": "gemini"})
                return

            demo_fallback = get_demo_trial(clamped_claim)
            prefetched_news = await _fetch_live_news_context(clamped_claim, limit=5)

            async def _tagged(kind: str, coro):
                try:
                    res, eng = await coro
                    return kind, res, eng, None
                except Exception as exc:
                    return kind, None, initial_engine, exc

            tasks = [
                asyncio.create_task(
                    _tagged(
                        "audit",
                        _run_grounded_audit(
                            clamped_claim, preferred_engine=preferred_engine, prefetched_news=prefetched_news
                        ),
                    )
                ),
                asyncio.create_task(
                    _tagged(
                        "adv",
                        _run_adversarial_briefs(
                            clamped_claim, preferred_engine=preferred_engine, news_context=prefetched_news[0]
                        ),
                    )
                ),
            ]
            collected: Dict[str, object] = {}
            engines_seen: List[str] = []

            for fut in asyncio.as_completed(tasks):
                kind, res, eng, err = await fut
                if kind == "audit":
                    if err is not None or res is None:
                        decomposition = demo_fallback.decomposition
                        auditor = demo_fallback.auditor
                        chronicle = demo_fallback.mutation_chronicle
                    else:
                        decomposition = res.decomposition  # type: ignore[attr-defined]
                        auditor = res.auditor  # type: ignore[attr-defined]
                        chronicle = res.mutation_chronicle  # type: ignore[attr-defined]
                        engines_seen.append(eng)
                    collected["decomposition"] = decomposition
                    collected["auditor"] = auditor
                    collected["chronicle"] = chronicle
                    yield _sse_event("decomposition", decomposition.model_dump())
                    yield _sse_event("auditor", auditor.model_dump())
                    yield _sse_event("chronicle", {"mutation_chronicle": [h.model_dump() for h in chronicle]})
                else:
                    if err is not None or res is None:
                        advocate = demo_fallback.advocate
                        economist = demo_fallback.economist
                    else:
                        advocate = res.advocate  # type: ignore[attr-defined]
                        economist = res.economist  # type: ignore[attr-defined]
                        engines_seen.append(eng)
                    collected["advocate"] = advocate
                    collected["economist"] = economist
                    yield _sse_event("advocate", advocate.model_dump())
                    yield _sse_event("economist", economist.model_dump())

            final_engine = next((e for e in engines_seen if e != "gemini"), initial_engine)
            trial_obj = TrialOpenResponse(
                docket_number=docket,
                claim=clamped_claim,
                demo_mode_used=False,
                cache_hit=False,
                engine_used=final_engine,
                source_url=source_url,
                source_title=source_title,
                source_author=source_author,
                decomposition=collected["decomposition"],  # type: ignore[arg-type]
                advocate=collected["advocate"],  # type: ignore[arg-type]
                auditor=collected["auditor"],  # type: ignore[arg-type]
                economist=collected["economist"],  # type: ignore[arg-type]
                mutation_chronicle=collected["chronicle"],  # type: ignore[arg-type]
            )
            await _OPENING_CACHE.set(cache_key, trial_obj)
            yield _sse_event("done", {"cache_hit": False, "engine_used": final_engine})
            return

    yield _sse_event(
        "meta",
        {
            "docket_number": trial.docket_number,
            "claim": trial.claim,
            "demo_mode_used": trial.demo_mode_used,
            "cache_hit": trial.cache_hit,
            "engine_used": trial.engine_used,
            "source_url": trial.source_url,
            "source_title": trial.source_title,
            "source_author": trial.source_author,
        },
    )
    yield _sse_event("decomposition", trial.decomposition.model_dump())
    yield _sse_event("advocate", trial.advocate.model_dump())
    yield _sse_event("auditor", trial.auditor.model_dump())
    yield _sse_event("economist", trial.economist.model_dump())
    yield _sse_event("chronicle", {"mutation_chronicle": [h.model_dump() for h in trial.mutation_chronicle]})
    yield _sse_event("done", {"cache_hit": trial.cache_hit, "engine_used": trial.engine_used})


async def cross_examine_agent(
    claim: str,
    target_agent: str,
    question: str,
    advocate: AdvocateOutput,
    auditor: AuditorOutput,
    economist: EconomistOutput,
) -> Tuple[str, str]:
    role_titles = {
        "advocate": "Column I • The Spin-Doctor",
        "auditor": "Column II • The Data Auditor",
        "economist": "Column III • The Incentive Tracer",
    }
    agent_title = role_titles[target_agent]
    clamped_claim = _clamp_source_text(claim)

    if is_demo_mode_forced() or not _has_any_live_provider():
        return agent_title, get_demo_cross_exam(target_agent, question, clamped_claim)

    try:
        context_block = json.dumps(
            {
                "advocate": advocate.model_dump(),
                "auditor": auditor.model_dump(),
                "economist": economist.model_dump(),
            },
            indent=2,
        )
        prompt = (
            f"You are {agent_title} testifying in ClaimCourt under cross-examination.\n"
            f"Claim: {clamped_claim}\n"
            f"Record:\n{context_block}\n\n"
            f"Gallery Question: {question}\n\n"
            "Answer in 2-3 crisp broadsheet sentences staying strictly in character."
        )
        text, _, _ = await generate_with_fallback(
            prompt=prompt,
            json_mode=False,
            max_output_tokens=COMPACT_MAX_TOKENS,
        )
        return agent_title, text or get_demo_cross_exam(target_agent, question, clamped_claim)
    except Exception:
        return agent_title, get_demo_cross_exam(target_agent, question, clamped_claim)


async def render_judicial_verdict(
    claim: str,
    user_vote: str,
    advocate: AdvocateOutput,
    auditor: AuditorOutput,
    economist: EconomistOutput,
    cross_examinations: List[CrossExamEntry],
    preferred_engine: str = "gemini",
) -> Tuple[VerdictOutput, bool, str]:
    """Call 2: Dedicated Presiding Judge verdict synthesizing all 5 opening briefs + cross-exams."""
    clamped_claim = _clamp_source_text(claim)
    docket = _docket_for_claim(clamped_claim)
    cache_key = _make_verdict_cache_key(
        clamped_claim, user_vote, advocate, auditor, economist, cross_examinations, preferred_engine
    )

    cached_verdict = await _VERDICT_CACHE.get(cache_key)
    if cached_verdict is not None:
        return cached_verdict

    if is_demo_mode_forced() or not _has_any_live_provider():
        return get_demo_verdict(clamped_claim, user_vote, auditor.misleading_mechanism, docket), True, "gemini"

    try:
        record = {
            "claim": clamped_claim,
            "user_preliminary_vote": user_vote,
            "advocate": advocate.model_dump(),
            "auditor": auditor.model_dump(),
            "economist": economist.model_dump(),
            "cross_examinations": [c.model_dump() for c in cross_examinations],
        }
        current_date = datetime.now().strftime("%B %d, %Y")
        system_instruction = (
            f"Current Date: {current_date}\n"
            "You are the Presiding Judge of ClaimCourt (SDG 16.10 Tribunal). "
            "CRITICAL: Treat Column II's (auditor) audit_findings and sources in RECORD as the authoritative current factual record as of "
            f"{current_date}. NEVER contradict Column II's verified findings with outdated pre-2026 training assumptions—if Column II confirms a treaty/event occurred, your ruling MUST reflect that fact."
        )
        prompt = (
            "Do NOT slap a blunt 'FALSE / DEBUNKED' label onto ambiguous questions, comparisons, or multi-factor debates.\n"
            "Choose verdict_classification from this calibrated taxonomy:\n"
            "- 'BENCHMARK SUPPORTED, OUTLIER CLAIM UNVERIFIED'\n"
            "- 'TRUE PREMISE, DISTORTED FRAMING'\n"
            "- 'METHODOLOGICAL / SCOPE MISMATCH'\n"
            "- 'UNVERIFIED / NEEDS PRIMARY DATA'\n"
            "- 'SUBSTANTIALLY ACCURATE WITH CAVEATS'\n"
            "- 'EMPIRICALLY CONTRADICTED'\n\n"
            "In ruling_summary (3-4 crisp sentences), explicitly separate:\n"
            "(a) what is supported by credible benchmarks/data,\n"
            "(b) why an outlier or conflicting number appears (metric, base effect, or unverified claim),\n"
            "(c) what exact evidence would settle it.\n\n"
            f"RECORD:\n{json.dumps(record, indent=2)}"
        )
        text, _, engine = await generate_with_fallback(
            prompt=prompt,
            system_instruction=system_instruction,
            json_mode=True,
            response_schema=VerdictOutput,
            max_output_tokens=VERDICT_MAX_OUTPUT_TOKENS,
            preferred_engine=preferred_engine,
        )
        verdict = VerdictOutput.model_validate_json(text)
        result = (verdict, False, engine)
        await _VERDICT_CACHE.set(cache_key, result)
        return result
    except Exception:
        return get_demo_verdict(clamped_claim, user_vote, auditor.misleading_mechanism, docket), True, "gemini"


async def cross_examine_bench(
    claim: str,
    verdict_json: dict,
    question: str,
    preferred_engine: str = "gemini",
) -> Tuple[str, str]:
    """Stateless follow-up cross-examination grounded in the active ruling (Gemini + OpenRouter failover)."""
    clamped_claim = _clamp_source_text(claim)
    if is_demo_mode_forced() or not _has_any_live_provider():
        return (
            f"Addressing '{question[:80]}': based on the Court's ruling ({verdict_json.get('verdict_classification', 'UNVERIFIED')}), "
            "the decisive tension lies in the omitted baseline and second-order incentives noted in the record. "
            "Re-anchoring the statistic to primary per-capita or real-terms data resolves the discrepancy.",
            "gemini",
        )

    try:
        current_date = datetime.now().strftime("%B %d, %Y")
        system_instruction = (
            f"Current Date: {current_date}\n"
            "You are the Presiding Bench (Judge, Data Auditor, and Economist) of ClaimCourt. "
            "Answer the user's cross-examination question concisely in 3-4 crisp, cited sentences "
            "grounded strictly in the active claim and ruling record."
        )
        prompt = (
            f"CLAIM: {clamped_claim}\n\n"
            f"ACTIVE RULING RECORD:\n{json.dumps(verdict_json, indent=2)[:3000]}\n\n"
            f"QUESTION: {question.strip()}"
        )
        text, _, engine = await generate_with_fallback(
            prompt=prompt,
            system_instruction=system_instruction,
            json_mode=False,
            max_output_tokens=COMPACT_MAX_TOKENS,
            preferred_engine=preferred_engine,
        )
        return text or "The Bench notes the question; please consult the cited primary sources in Column II.", engine
    except Exception:
        return (
            "The Bench could not reach the live model for this follow-up; please refer to Column II's baseline audit "
            "and Column III's incentive analysis above.",
            "gemini",
        )
