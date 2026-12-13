import asyncio
import hashlib
import json
import os
import re
import time
from collections import OrderedDict
from datetime import datetime
from pathlib import Path
from typing import AsyncGenerator, Generic, List, Optional, Tuple, Type, TypeVar
import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel

from models import (
    AdvocateOutput,
    AuditorOutput,
    CrossExamEntry,
    EconomistOutput,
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
OPENING_MAX_OUTPUT_TOKENS = 2048
VERDICT_MAX_OUTPUT_TOKENS = 650
COMPACT_MAX_TOKENS = 350
GEMINI_TIMEOUT_SECONDS = 10.0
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


def _make_opening_cache_key(claim_text: str, source_url: Optional[str] = None) -> str:
    normalized_claim = " ".join(claim_text.strip().lower().split())
    normalized_url = (source_url or "").strip().lower()
    raw = f"{normalized_claim}|{normalized_url}|{normalized_claim[:MAX_SOURCE_CHARS]}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _make_verdict_cache_key(
    claim: str,
    user_vote: str,
    advocate: AdvocateOutput,
    auditor: AuditorOutput,
    economist: EconomistOutput,
    cross_examinations: List[CrossExamEntry],
) -> str:
    payload = {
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
        schema_json = json.dumps(response_schema.model_json_schema())
        sys_msg = (
            f"{sys_msg}\n\n"
            "You MUST respond with a single valid JSON object matching this exact JSON Schema:\n"
            f"{schema_json}"
        ).strip()

    messages = []
    if sys_msg:
        messages.append({"role": "system", "content": sys_msg})
    messages.append({"role": "user", "content": prompt})

    fallback_max_tokens = max(max_output_tokens * 2, 4096) if json_mode else max(max_output_tokens, 1024)
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload: dict = {
        "model": model,
        "messages": messages,
        "max_tokens": fallback_max_tokens,
        "reasoning": {"effort": "low", "exclude": True},
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    url = f"{base_url}/chat/completions"
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code >= 400 and "response_format" in payload:
            payload.pop("response_format", None)
            resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        content = (data["choices"][0]["message"].get("content") or "").strip()

        if not content and "response_format" in payload:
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
) -> Tuple[str, List[SourceCitation], str]:
    """
    Try primary Gemini model (GEMINI_MODEL, default gemini-3.5-flash-lite with thinking_level=LOW).
    On error or 429/503/RESOURCE_EXHAUSTED, set 60s cooldown and fail over to OpenRouter via httpx.AsyncClient.
    Returns (text, grounding_sources, engine_used).
    """
    gemini_client = _get_client()

    if gemini_client is not None and not _is_gemini_in_cooldown():
        try:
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
                    config_kwargs.pop("tools", None)
                    resp = await asyncio.wait_for(
                        gemini_client.aio.models.generate_content(
                            model=GEMINI_MODEL,
                            contents=prompt,
                            config=types.GenerateContentConfig(**config_kwargs),
                        ),
                        timeout=GEMINI_TIMEOUT_SECONDS,
                    )
                else:
                    raise

            sources = _extract_grounding_sources(resp) if use_search else []
            return (resp.text or "").strip(), sources, "gemini"

        except Exception as exc:
            if _is_gemini_rate_limit(exc):
                _trigger_gemini_cooldown()
            if _get_fallback_config() is None:
                raise

    fallback = _get_fallback_config()
    if fallback is None:
        raise RuntimeError("Gemini unavailable or in cooldown and no FALLBACK_API_KEY configured.")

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


async def _run_opening_bench(claim_text: str) -> Tuple[OpeningBench, str]:
    """Call 1: Single structured JSON call returning all 5 opening courtroom briefs."""
    clamped_claim = _clamp_source_text(claim_text)
    current_date = datetime.now().strftime("%B %d, %Y")
    enable_search = os.getenv("ENABLE_SEARCH_GROUNDING", "false").strip().lower() in ("1", "true", "yes")
    system_instruction = (
        f"Current Date: {current_date}\n"
        "You are the Opening Bench of ClaimCourt (SDG 16.10). Be crisp, concise, and punchy (keep each field to 1-2 short sentences).\n"
        "In a single JSON response, produce:\n"
        "1) decomposition: core_assertion, claimed_metric_timeframe, hidden_assumption.\n"
        "2) advocate: headline_hook, strongest_case (1 tight paragraph), kernel_of_truth, persuasion_score (1-100).\n"
        "3) auditor: misleading_mechanism, exactly 3 concise audit_findings with concrete figures/definitions, missing_variable, and 2 sources.\n"
        "4) economist: 2-3 primary_beneficiaries, concise cui_bono_analysis, second_order_distortion.\n"
        "5) mutation_chronicle: exactly 3 short hops (hop_number 1..3: Primary Data -> Context Stripped -> Viral Claim)."
    )
    prompt = f"Analyze this submission:\n\n{clamped_claim}"

    text, grounding_sources, engine = await generate_with_fallback(
        prompt=prompt,
        system_instruction=system_instruction,
        json_mode=True,
        response_schema=OpeningBench,
        max_output_tokens=OPENING_MAX_OUTPUT_TOKENS,
        use_search=enable_search,
    )
    bench = OpeningBench.model_validate_json(text)

    for src in bench.auditor.sources:
        src.is_grounded = False

    if grounding_sources:
        existing_urls = {s.url for s in grounding_sources}
        merged = list(grounding_sources)
        for s in bench.auditor.sources:
            if s.url not in existing_urls:
                merged.append(s)
        bench.auditor.sources = merged[:4]

    return bench, engine


def _has_any_live_provider() -> bool:
    return _get_client() is not None or _get_fallback_config() is not None


async def open_trial_agents(
    claim: str,
    use_cache: bool = True,
    source_url: Optional[str] = None,
    source_title: Optional[str] = None,
    source_author: Optional[str] = None,
) -> TrialOpenResponse:
    clamped_claim = _clamp_source_text(claim)
    preset_key = clamped_claim.strip().lower()
    cache_key = _make_opening_cache_key(clamped_claim, source_url)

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

    try:
        bench, engine_used = await _run_opening_bench(clamped_claim)
    except Exception:
        demo = get_demo_trial(clamped_claim)
        return demo.model_copy(
            update={
                "source_url": source_url,
                "source_title": source_title,
                "source_author": source_author,
            }
        )

    trial = TrialOpenResponse(
        docket_number=_docket_for_claim(clamped_claim),
        claim=clamped_claim,
        demo_mode_used=False,
        cache_hit=False,
        engine_used=engine_used,
        source_url=source_url,
        source_title=source_title,
        source_author=source_author,
        decomposition=bench.decomposition,
        advocate=bench.advocate,
        auditor=bench.auditor,
        economist=bench.economist,
        mutation_chronicle=bench.mutation_chronicle,
    )
    await _OPENING_CACHE.set(cache_key, trial)
    return trial


def _sse_event(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def stream_trial_agents(
    claim: str,
    use_cache: bool = True,
    source_url: Optional[str] = None,
    source_title: Optional[str] = None,
    source_author: Optional[str] = None,
) -> AsyncGenerator[str, None]:
    clamped_claim = _clamp_source_text(claim)
    docket = _docket_for_claim(clamped_claim)
    initial_engine = _get_fallback_engine_label() if (_is_gemini_in_cooldown() or _get_client() is None) else "gemini"

    if not use_cache:
        # Bypass cache and run Call 1 directly
        trial = await open_trial_agents(
            clamped_claim,
            use_cache=False,
            source_url=source_url,
            source_title=source_title,
            source_author=source_author,
        )
    else:
        # Check cache/presets first; if miss, emit meta immediately so UI shows SETTING TYPE...
        preset_key = clamped_claim.strip().lower()
        cache_key = _make_opening_cache_key(clamped_claim, source_url)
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
            trial = await open_trial_agents(
                clamped_claim,
                use_cache=True,
                source_url=source_url,
                source_title=source_title,
                source_author=source_author,
            )
            yield _sse_event("decomposition", trial.decomposition.model_dump())
            yield _sse_event("advocate", trial.advocate.model_dump())
            yield _sse_event("auditor", trial.auditor.model_dump())
            yield _sse_event("economist", trial.economist.model_dump())
            yield _sse_event("chronicle", {"mutation_chronicle": [h.model_dump() for h in trial.mutation_chronicle]})
            yield _sse_event("done", {"cache_hit": trial.cache_hit, "engine_used": trial.engine_used})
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
) -> Tuple[VerdictOutput, bool, str]:
    """Call 2: Dedicated Presiding Judge verdict synthesizing all 5 opening briefs + cross-exams."""
    clamped_claim = _clamp_source_text(claim)
    docket = _docket_for_claim(clamped_claim)
    cache_key = _make_verdict_cache_key(
        clamped_claim, user_vote, advocate, auditor, economist, cross_examinations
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
            "Deliver a calibrated, empirically grounded judicial opinion."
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
        )
        return text or "The Bench notes the question; please consult the cited primary sources in Column II.", engine
    except Exception:
        return (
            "The Bench could not reach the live model for this follow-up; please refer to Column II's baseline audit "
            "and Column III's incentive analysis above.",
            "gemini",
        )
