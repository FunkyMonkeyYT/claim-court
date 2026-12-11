import asyncio
import json
import os
import re
import time
from pathlib import Path
from typing import AsyncGenerator, Dict, List, Optional, Tuple, Type
from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from openai import AsyncOpenAI
from pydantic import BaseModel

from models import (
    AdvocateOutput,
    AuditorOutput,
    ClaimDecomposition,
    CrossExamEntry,
    EconomistOutput,
    MutationHop,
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

GEMINI_MODEL = "gemini-3.5-flash-lite"
MAX_OUTPUT_TOKENS = 750
COMPACT_MAX_TOKENS = 650
LOW_THINKING_CONFIG = types.ThinkingConfig(
    thinking_level=types.ThinkingLevel.LOW,
    include_thoughts=False,
)

ADVOCATE_MODEL = GEMINI_MODEL
AUDITOR_MODEL = GEMINI_MODEL
ECONOMIST_MODEL = GEMINI_MODEL
JUDGE_MODEL = GEMINI_MODEL

# In-memory 60s cooldown when Gemini returns 429 / 503 / RESOURCE_EXHAUSTED
_GEMINI_COOLDOWN_UNTIL: float = 0.0
_COOLDOWN_SECONDS = 60.0

# In-memory normalized query cache for repeated or preset claims
_TRIAL_CACHE: Dict[str, TrialOpenResponse] = {}


class MutationChronicleOutput(BaseModel):
    mutation_chronicle: List[MutationHop]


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
    return genai.Client(api_key=api_key)


def _get_fallback_client() -> Tuple[AsyncOpenAI, str] | None:
    if _ENV_PATH.exists():
        load_dotenv(dotenv_path=_ENV_PATH, override=False)
    api_key = os.getenv("FALLBACK_API_KEY", "").strip()
    if not api_key or api_key in ("your_fallback_key_here", "your_key_here"):
        return None
    base_url = os.getenv("FALLBACK_BASE_URL", "https://openrouter.ai/api/v1").strip()
    model = os.getenv("FALLBACK_MODEL", "deepseek/deepseek-chat").strip()
    return AsyncOpenAI(base_url=base_url, api_key=api_key), model


def _is_gemini_rate_limit(exc: Exception) -> bool:
    if isinstance(exc, genai_errors.APIError):
        code = getattr(exc, "code", None)
        if code in (429, 503):
            return True
    msg = str(exc).upper()
    return "429" in msg or "503" in msg or "RESOURCE_EXHAUSTED" in msg


def _is_gemini_in_cooldown() -> bool:
    return time.monotonic() < _GEMINI_COOLDOWN_UNTIL


def _trigger_gemini_cooldown() -> None:
    global _GEMINI_COOLDOWN_UNTIL
    _GEMINI_COOLDOWN_UNTIL = time.monotonic() + _COOLDOWN_SECONDS


def _extract_json_block(raw_text: str) -> str:
    cleaned = raw_text.strip()
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    return match.group(0) if match else cleaned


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


async def generate_with_fallback(
    prompt: str,
    system_instruction: str = "",
    json_mode: bool = False,
    response_schema: Optional[Type[BaseModel]] = None,
    max_output_tokens: int = MAX_OUTPUT_TOKENS,
    use_search: bool = False,
) -> Tuple[str, List[SourceCitation], str]:
    """
    Try Gemini first (gemini-3.5-flash-lite with thinking_level=LOW).
    On 429/503/RESOURCE_EXHAUSTED, set a 60s cooldown and fail over to DeepSeek via AsyncOpenAI.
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
                resp = await gemini_client.aio.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt,
                    config=types.GenerateContentConfig(**config_kwargs),
                )
            except Exception as search_exc:
                # If search grounding specifically fails (e.g. search quota) without rate-limiting the model itself,
                # retry once without tools; if it's 429/503/RESOURCE_EXHAUSTED, let outer handler trigger cooldown.
                if use_search and not _is_gemini_rate_limit(search_exc):
                    config_kwargs.pop("tools", None)
                    resp = await gemini_client.aio.models.generate_content(
                        model=GEMINI_MODEL,
                        contents=prompt,
                        config=types.GenerateContentConfig(**config_kwargs),
                    )
                else:
                    raise

            sources = _extract_grounding_sources(resp) if use_search else []
            return (resp.text or "").strip(), sources, "gemini"

        except Exception as exc:
            if _is_gemini_rate_limit(exc):
                _trigger_gemini_cooldown()
            else:
                # Non-rate-limit error: still try fallback if available before raising
                if _get_fallback_client() is None:
                    raise

    fallback = _get_fallback_client()
    if fallback is None:
        raise RuntimeError("Gemini unavailable or in cooldown and no FALLBACK_API_KEY configured.")

    fb_client, fb_model = fallback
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

    fallback_max_tokens = max(max_output_tokens * 3, 2000)
    kwargs: dict = {
        "model": fb_model,
        "messages": messages,
        "max_tokens": fallback_max_tokens,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    content = ""
    try:
        completion = await fb_client.chat.completions.create(**kwargs)
        content = (completion.choices[0].message.content or "").strip()
    except Exception:
        if "response_format" not in kwargs:
            raise

    # Some OpenRouter free/reasoning models reject response_format or return empty content with it;
    # retry once without response_format relying on the JSON schema instruction.
    if not content and "response_format" in kwargs:
        kwargs.pop("response_format", None)
        completion = await fb_client.chat.completions.create(**kwargs)
        content = (completion.choices[0].message.content or "").strip()

    if json_mode:
        content = _extract_json_block(content)
    return content, [], "deepseek"


async def _run_decomposition(claim: str) -> Tuple[ClaimDecomposition, str]:
    prompt = (
        "Decompose this viral claim into 3 crisp cells for a broadsheet ledger:\n"
        "- core_assertion: central causal or factual assertion (1 sentence)\n"
        "- claimed_metric_timeframe: stated metric, magnitude, or time window\n"
        "- hidden_assumption: unstated premise required for the claim to hold\n\n"
        f"CLAIM: {claim}"
    )
    text, _, engine = await generate_with_fallback(
        prompt=prompt,
        json_mode=True,
        response_schema=ClaimDecomposition,
        max_output_tokens=COMPACT_MAX_TOKENS,
    )
    return ClaimDecomposition.model_validate_json(text), engine


async def _run_advocate(claim: str) -> Tuple[AdvocateOutput, str]:
    prompt = (
        "You are Column I ('The Spin-Doctor / Advocate') in ClaimCourt.\n"
        "Steelman the claim persuasively in crisp broadsheet prose and identify its kernel of truth.\n\n"
        f"CLAIM: {claim}"
    )
    text, _, engine = await generate_with_fallback(
        prompt=prompt,
        json_mode=True,
        response_schema=AdvocateOutput,
        max_output_tokens=MAX_OUTPUT_TOKENS,
    )
    return AdvocateOutput.model_validate_json(text), engine


async def _run_auditor(claim: str) -> Tuple[AuditorOutput, str]:
    prompt = (
        "You are Column II ('The Data Auditor / Skeptic') in ClaimCourt.\n"
        "Fact-check baselines, denominators, timeframes, and omitted variables.\n"
        "Include concrete figures, time periods, and measurement definitions (e.g., real vs. nominal, base year, fiscal/calendar quarter, per-capita scope).\n"
        "Identify the primary misleading_mechanism, provide exactly 3 concise audit_findings, and name the key missing_variable.\n\n"
        f"CLAIM: {claim}"
    )
    text, grounding_sources, engine = await generate_with_fallback(
        prompt=prompt,
        json_mode=True,
        response_schema=AuditorOutput,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        use_search=True,
    )
    parsed = AuditorOutput.model_validate_json(text)

    for src in parsed.sources:
        src.is_grounded = False

    if grounding_sources:
        existing_urls = {s.url for s in grounding_sources}
        merged = list(grounding_sources)
        for s in parsed.sources:
            if s.url not in existing_urls:
                merged.append(s)
        parsed.sources = merged[:4]
    return parsed, engine


async def _run_economist(claim: str) -> Tuple[EconomistOutput, str]:
    prompt = (
        "You are Column III ('The Incentive Tracer / Economist') in ClaimCourt.\n"
        "Analyze 'Cui bono?' — who gains clicks, political capital, or financial upside if this claim spreads, "
        "and what behavioral distortion or Cobra Effect it triggers.\n\n"
        f"CLAIM: {claim}"
    )
    text, _, engine = await generate_with_fallback(
        prompt=prompt,
        json_mode=True,
        response_schema=EconomistOutput,
        max_output_tokens=MAX_OUTPUT_TOKENS,
    )
    return EconomistOutput.model_validate_json(text), engine


async def _run_mutation_chronicle(claim: str) -> Tuple[List[MutationHop], str]:
    prompt = (
        "Reconstruct a 3-hop 'Viral Mutation Chronicle' showing how a neutral primary statistic or event "
        "mutates across 3 hops into the viral claim.\n"
        "Hop 1 = Primary Data/Event, Hop 2 = Context Stripped / Selective Framing, Hop 3 = Sensationalized Viral Claim.\n\n"
        f"CLAIM: {claim}"
    )
    text, _, engine = await generate_with_fallback(
        prompt=prompt,
        json_mode=True,
        response_schema=MutationChronicleOutput,
        max_output_tokens=COMPACT_MAX_TOKENS,
    )
    return MutationChronicleOutput.model_validate_json(text).mutation_chronicle, engine


def _get_cached_trial(claim: str) -> TrialOpenResponse | None:
    key = claim.strip().lower()
    if key in _TRIAL_CACHE:
        return _TRIAL_CACHE[key].model_copy(update={"cache_hit": True})
    if key in PRESET_TRIALS:
        return PRESET_TRIALS[key].model_copy(update={"cache_hit": True})
    return None


def _has_any_live_provider() -> bool:
    return _get_client() is not None or _get_fallback_client() is not None


async def open_trial_agents(
    claim: str,
    use_cache: bool = True,
    source_url: Optional[str] = None,
    source_title: Optional[str] = None,
    source_author: Optional[str] = None,
) -> TrialOpenResponse:
    if use_cache:
        cached = _get_cached_trial(claim)
        if cached is not None:
            return cached.model_copy(
                update={
                    "source_url": source_url or cached.source_url,
                    "source_title": source_title or cached.source_title,
                    "source_author": source_author or cached.source_author,
                }
            )

    if is_demo_mode_forced() or not _has_any_live_provider():
        demo = get_demo_trial(claim)
        return demo.model_copy(
            update={
                "source_url": source_url,
                "source_title": source_title,
                "source_author": source_author,
            }
        )

    demo_fallback = get_demo_trial(claim)
    results = await asyncio.gather(
        _run_decomposition(claim),
        _run_advocate(claim),
        _run_auditor(claim),
        _run_economist(claim),
        _run_mutation_chronicle(claim),
        return_exceptions=True,
    )
    if all(isinstance(r, BaseException) for r in results):
        return demo_fallback.model_copy(
            update={
                "source_url": source_url,
                "source_title": source_title,
                "source_author": source_author,
            }
        )

    engines: List[str] = []

    def _unpack(res, default_val):
        if isinstance(res, BaseException):
            return default_val
        val, eng = res
        engines.append(eng)
        return val

    dec_val = _unpack(results[0], demo_fallback.decomposition)
    adv_val = _unpack(results[1], demo_fallback.advocate)
    aud_val = _unpack(results[2], demo_fallback.auditor)
    eco_val = _unpack(results[3], demo_fallback.economist)
    chr_val = _unpack(results[4], demo_fallback.mutation_chronicle)

    engine_used = "deepseek" if "deepseek" in engines else "gemini"

    trial = TrialOpenResponse(
        docket_number=_docket_for_claim(claim),
        claim=claim,
        demo_mode_used=False,
        cache_hit=False,
        engine_used=engine_used,
        source_url=source_url,
        source_title=source_title,
        source_author=source_author,
        decomposition=dec_val,
        advocate=adv_val,
        auditor=aud_val,
        economist=eco_val,
        mutation_chronicle=chr_val,
    )
    _TRIAL_CACHE[claim.strip().lower()] = trial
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
    docket = _docket_for_claim(claim)

    if use_cache:
        cached = _get_cached_trial(claim)
        if cached is not None:
            yield _sse_event(
                "meta",
                {
                    "docket_number": cached.docket_number,
                    "claim": cached.claim,
                    "demo_mode_used": cached.demo_mode_used,
                    "cache_hit": True,
                    "engine_used": cached.engine_used,
                    "source_url": source_url or cached.source_url,
                    "source_title": source_title or cached.source_title,
                    "source_author": source_author or cached.source_author,
                },
            )
            yield _sse_event("decomposition", cached.decomposition.model_dump())
            yield _sse_event("advocate", cached.advocate.model_dump())
            yield _sse_event("auditor", cached.auditor.model_dump())
            yield _sse_event("economist", cached.economist.model_dump())
            yield _sse_event("chronicle", {"mutation_chronicle": [h.model_dump() for h in cached.mutation_chronicle]})
            yield _sse_event("done", {"cache_hit": True, "engine_used": cached.engine_used})
            return

    demo_fallback = get_demo_trial(claim)
    if is_demo_mode_forced() or not _has_any_live_provider():
        yield _sse_event(
            "meta",
            {
                "docket_number": docket,
                "claim": claim,
                "demo_mode_used": True,
                "cache_hit": False,
                "engine_used": "gemini",
                "source_url": source_url,
                "source_title": source_title,
                "source_author": source_author,
            },
        )
        yield _sse_event("decomposition", demo_fallback.decomposition.model_dump())
        yield _sse_event("advocate", demo_fallback.advocate.model_dump())
        yield _sse_event("auditor", demo_fallback.auditor.model_dump())
        yield _sse_event("economist", demo_fallback.economist.model_dump())
        yield _sse_event("chronicle", {"mutation_chronicle": [h.model_dump() for h in demo_fallback.mutation_chronicle]})
        yield _sse_event("done", {"cache_hit": False, "engine_used": "gemini"})
        return

    initial_engine = "deepseek" if (_is_gemini_in_cooldown() or _get_client() is None) else "gemini"
    yield _sse_event(
        "meta",
        {
            "docket_number": docket,
            "claim": claim,
            "demo_mode_used": False,
            "cache_hit": False,
            "engine_used": initial_engine,
            "source_url": source_url,
            "source_title": source_title,
            "source_author": source_author,
        },
    )

    async def _tagged(name: str, coro):
        try:
            res, eng = await coro
            return name, res, eng, None
        except Exception as exc:
            return name, None, initial_engine, exc

    tasks = [
        asyncio.create_task(_tagged("decomposition", _run_decomposition(claim))),
        asyncio.create_task(_tagged("advocate", _run_advocate(claim))),
        asyncio.create_task(_tagged("auditor", _run_auditor(claim))),
        asyncio.create_task(_tagged("economist", _run_economist(claim))),
        asyncio.create_task(_tagged("chronicle", _run_mutation_chronicle(claim))),
    ]

    collected: Dict[str, object] = {}
    engines_seen: List[str] = []
    for fut in asyncio.as_completed(tasks):
        name, res, eng, err = await fut
        if err is not None or res is None:
            if name == "decomposition":
                res = demo_fallback.decomposition
            elif name == "advocate":
                res = demo_fallback.advocate
            elif name == "auditor":
                res = demo_fallback.auditor
            elif name == "economist":
                res = demo_fallback.economist
            elif name == "chronicle":
                res = demo_fallback.mutation_chronicle
        else:
            engines_seen.append(eng)

        collected[name] = res
        if name == "chronicle":
            yield _sse_event("chronicle", {"mutation_chronicle": [h.model_dump() for h in res]})  # type: ignore[union-attr]
        else:
            yield _sse_event(name, res.model_dump())  # type: ignore[union-attr]

    final_engine = "deepseek" if "deepseek" in engines_seen else initial_engine

    _TRIAL_CACHE[claim.strip().lower()] = TrialOpenResponse(
        docket_number=docket,
        claim=claim,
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
    yield _sse_event("done", {"cache_hit": False, "engine_used": final_engine})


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

    if is_demo_mode_forced() or not _has_any_live_provider():
        return agent_title, get_demo_cross_exam(target_agent, question, claim)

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
            f"Claim: {claim}\n"
            f"Record:\n{context_block}\n\n"
            f"Gallery Question: {question}\n\n"
            "Answer in 2-3 crisp broadsheet sentences staying strictly in character."
        )
        text, _, _ = await generate_with_fallback(
            prompt=prompt,
            json_mode=False,
            max_output_tokens=COMPACT_MAX_TOKENS,
        )
        return agent_title, text or get_demo_cross_exam(target_agent, question, claim)
    except Exception:
        return agent_title, get_demo_cross_exam(target_agent, question, claim)


async def render_judicial_verdict(
    claim: str,
    user_vote: str,
    advocate: AdvocateOutput,
    auditor: AuditorOutput,
    economist: EconomistOutput,
    cross_examinations: List[CrossExamEntry],
) -> Tuple[VerdictOutput, bool, str]:
    docket = _docket_for_claim(claim)
    if is_demo_mode_forced() or not _has_any_live_provider():
        return get_demo_verdict(claim, user_vote, auditor.misleading_mechanism, docket), True, "gemini"

    try:
        record = {
            "claim": claim,
            "user_preliminary_vote": user_vote,
            "advocate": advocate.model_dump(),
            "auditor": auditor.model_dump(),
            "economist": economist.model_dump(),
            "cross_examinations": [c.model_dump() for c in cross_examinations],
        }
        prompt = (
            "You are the Presiding Judge of ClaimCourt (SDG 16.10 Tribunal).\n"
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
            json_mode=True,
            response_schema=VerdictOutput,
            max_output_tokens=MAX_OUTPUT_TOKENS,
        )
        return VerdictOutput.model_validate_json(text), False, engine
    except Exception:
        return get_demo_verdict(claim, user_vote, auditor.misleading_mechanism, docket), True, "gemini"
