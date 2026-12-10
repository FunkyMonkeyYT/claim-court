import asyncio
import json
import os
from pathlib import Path
from typing import AsyncGenerator, Dict, List, Optional, Tuple
from dotenv import load_dotenv
from google import genai
from google.genai import types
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


async def _generate_with_retry(
    client: genai.Client,
    model: str,
    contents: str,
    config: types.GenerateContentConfig,
):
    last_exc: Exception | None = None
    for attempt in range(2):
        try:
            return await client.aio.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            )
        except Exception as exc:
            last_exc = exc
            err_str = str(exc).lower()
            if attempt == 0 and ("503" in err_str or "unavailable" in err_str):
                await asyncio.sleep(0.6)
                continue
            raise
    raise last_exc  # type: ignore[misc]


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


async def _run_decomposition(client: genai.Client, claim: str) -> ClaimDecomposition:
    prompt = (
        "Decompose this viral claim into 3 crisp cells for a broadsheet ledger:\n"
        "- core_assertion: central causal or factual assertion (1 sentence)\n"
        "- claimed_metric_timeframe: stated metric, magnitude, or time window\n"
        "- hidden_assumption: unstated premise required for the claim to hold\n\n"
        f"CLAIM: {claim}"
    )
    resp = await _generate_with_retry(
        client,
        GEMINI_MODEL,
        prompt,
        types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ClaimDecomposition,
            thinking_config=LOW_THINKING_CONFIG,
            max_output_tokens=COMPACT_MAX_TOKENS,
        ),
    )
    return ClaimDecomposition.model_validate_json(resp.text)


async def _run_advocate(client: genai.Client, claim: str) -> AdvocateOutput:
    prompt = (
        "You are Column I ('The Spin-Doctor / Advocate') in ClaimCourt.\n"
        "Steelman the claim persuasively in crisp broadsheet prose and identify its kernel of truth.\n\n"
        f"CLAIM: {claim}"
    )
    resp = await _generate_with_retry(
        client,
        ADVOCATE_MODEL,
        prompt,
        types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AdvocateOutput,
            thinking_config=LOW_THINKING_CONFIG,
            max_output_tokens=MAX_OUTPUT_TOKENS,
        ),
    )
    return AdvocateOutput.model_validate_json(resp.text)


async def _run_auditor(client: genai.Client, claim: str) -> AuditorOutput:
    prompt = (
        "You are Column II ('The Data Auditor / Skeptic') in ClaimCourt.\n"
        "Fact-check baselines, denominators, timeframes, and omitted variables.\n"
        "Include concrete figures, time periods, and measurement definitions (e.g., real vs. nominal, base year, fiscal/calendar quarter, per-capita scope).\n"
        "Identify the primary misleading_mechanism, provide exactly 3 concise audit_findings, and name the key missing_variable.\n\n"
        f"CLAIM: {claim}"
    )
    try:
        resp = await _generate_with_retry(
            client,
            AUDITOR_MODEL,
            prompt,
            types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())],
                response_mime_type="application/json",
                response_schema=AuditorOutput,
                thinking_config=LOW_THINKING_CONFIG,
                max_output_tokens=MAX_OUTPUT_TOKENS,
            ),
        )
        parsed = AuditorOutput.model_validate_json(resp.text)
    except Exception:
        resp = await _generate_with_retry(
            client,
            AUDITOR_MODEL,
            prompt,
            types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=AuditorOutput,
                thinking_config=LOW_THINKING_CONFIG,
                max_output_tokens=MAX_OUTPUT_TOKENS,
            ),
        )
        parsed = AuditorOutput.model_validate_json(resp.text)

    # Mark model-generated sources as ungrounded unless backed by live grounding_chunks
    for src in parsed.sources:
        src.is_grounded = False

    grounding_sources = _extract_grounding_sources(resp)
    if grounding_sources:
        # Prefer live grounded URLs first
        existing_urls = {s.url for s in grounding_sources}
        merged = list(grounding_sources)
        for s in parsed.sources:
            if s.url not in existing_urls:
                merged.append(s)
        parsed.sources = merged[:4]
    return parsed


async def _run_economist(client: genai.Client, claim: str) -> EconomistOutput:
    prompt = (
        "You are Column III ('The Incentive Tracer / Economist') in ClaimCourt.\n"
        "Analyze 'Cui bono?' — who gains clicks, political capital, or financial upside if this claim spreads, "
        "and what behavioral distortion or Cobra Effect it triggers.\n\n"
        f"CLAIM: {claim}"
    )
    resp = await _generate_with_retry(
        client,
        ECONOMIST_MODEL,
        prompt,
        types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=EconomistOutput,
            thinking_config=LOW_THINKING_CONFIG,
            max_output_tokens=MAX_OUTPUT_TOKENS,
        ),
    )
    return EconomistOutput.model_validate_json(resp.text)


async def _run_mutation_chronicle(client: genai.Client, claim: str) -> List[MutationHop]:
    prompt = (
        "Reconstruct a 3-hop 'Viral Mutation Chronicle' showing how a neutral primary statistic or event "
        "mutates across 3 hops into the viral claim.\n"
        "Hop 1 = Primary Data/Event, Hop 2 = Context Stripped / Selective Framing, Hop 3 = Sensationalized Viral Claim.\n\n"
        f"CLAIM: {claim}"
    )
    resp = await _generate_with_retry(
        client,
        ECONOMIST_MODEL,
        prompt,
        types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=MutationChronicleOutput,
            thinking_config=LOW_THINKING_CONFIG,
            max_output_tokens=COMPACT_MAX_TOKENS,
        ),
    )
    return MutationChronicleOutput.model_validate_json(resp.text).mutation_chronicle


def _get_cached_trial(claim: str) -> TrialOpenResponse | None:
    key = claim.strip().lower()
    if key in _TRIAL_CACHE:
        cached = _TRIAL_CACHE[key].model_copy(update={"cache_hit": True})
        return cached
    if key in PRESET_TRIALS:
        return PRESET_TRIALS[key].model_copy(update={"cache_hit": True})
    return None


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

    client = _get_client()
    if is_demo_mode_forced() or client is None:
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
        _run_decomposition(client, claim),
        _run_advocate(client, claim),
        _run_auditor(client, claim),
        _run_economist(client, claim),
        _run_mutation_chronicle(client, claim),
        return_exceptions=True,
    )
    dec_res, adv_res, aud_res, eco_res, chr_res = results
    if all(isinstance(r, BaseException) for r in results):
        return demo_fallback.model_copy(
            update={
                "source_url": source_url,
                "source_title": source_title,
                "source_author": source_author,
            }
        )

    trial = TrialOpenResponse(
        docket_number=_docket_for_claim(claim),
        claim=claim,
        demo_mode_used=False,
        cache_hit=False,
        source_url=source_url,
        source_title=source_title,
        source_author=source_author,
        decomposition=demo_fallback.decomposition if isinstance(dec_res, BaseException) else dec_res,
        advocate=demo_fallback.advocate if isinstance(adv_res, BaseException) else adv_res,
        auditor=demo_fallback.auditor if isinstance(aud_res, BaseException) else aud_res,
        economist=demo_fallback.economist if isinstance(eco_res, BaseException) else eco_res,
        mutation_chronicle=demo_fallback.mutation_chronicle if isinstance(chr_res, BaseException) else chr_res,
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
            yield _sse_event("done", {"cache_hit": True})
            return

    client = _get_client()
    demo_fallback = get_demo_trial(claim)
    if is_demo_mode_forced() or client is None:
        yield _sse_event(
            "meta",
            {
                "docket_number": docket,
                "claim": claim,
                "demo_mode_used": True,
                "cache_hit": False,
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
        yield _sse_event("done", {"cache_hit": False})
        return

    yield _sse_event(
        "meta",
        {
            "docket_number": docket,
            "claim": claim,
            "demo_mode_used": False,
            "cache_hit": False,
            "source_url": source_url,
            "source_title": source_title,
            "source_author": source_author,
        },
    )

    async def _tagged(name: str, coro):
        try:
            res = await coro
            return name, res, None
        except Exception as exc:
            return name, None, exc

    tasks = [
        asyncio.create_task(_tagged("decomposition", _run_decomposition(client, claim))),
        asyncio.create_task(_tagged("advocate", _run_advocate(client, claim))),
        asyncio.create_task(_tagged("auditor", _run_auditor(client, claim))),
        asyncio.create_task(_tagged("economist", _run_economist(client, claim))),
        asyncio.create_task(_tagged("chronicle", _run_mutation_chronicle(client, claim))),
    ]

    collected: Dict[str, object] = {}
    for fut in asyncio.as_completed(tasks):
        name, res, err = await fut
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

        collected[name] = res
        if name == "chronicle":
            yield _sse_event("chronicle", {"mutation_chronicle": [h.model_dump() for h in res]})  # type: ignore[union-attr]
        else:
            yield _sse_event(name, res.model_dump())  # type: ignore[union-attr]

    _TRIAL_CACHE[claim.strip().lower()] = TrialOpenResponse(
        docket_number=docket,
        claim=claim,
        demo_mode_used=False,
        cache_hit=False,
        source_url=source_url,
        source_title=source_title,
        source_author=source_author,
        decomposition=collected["decomposition"],  # type: ignore[arg-type]
        advocate=collected["advocate"],  # type: ignore[arg-type]
        auditor=collected["auditor"],  # type: ignore[arg-type]
        economist=collected["economist"],  # type: ignore[arg-type]
        mutation_chronicle=collected["chronicle"],  # type: ignore[arg-type]
    )
    yield _sse_event("done", {"cache_hit": False})


async def cross_examine_agent(
    claim: str,
    target_agent: str,
    question: str,
    advocate: AdvocateOutput,
    auditor: AuditorOutput,
    economist: EconomistOutput,
) -> Tuple[str, str]:
    role_titles = {
        "advocate": ("Column I • The Spin-Doctor", ADVOCATE_MODEL),
        "auditor": ("Column II • The Data Auditor", AUDITOR_MODEL),
        "economist": ("Column III • The Incentive Tracer", ECONOMIST_MODEL),
    }
    agent_title, model_name = role_titles[target_agent]

    client = _get_client()
    if is_demo_mode_forced() or client is None:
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
        resp = await _generate_with_retry(
            client,
            model_name,
            prompt,
            types.GenerateContentConfig(
                thinking_config=LOW_THINKING_CONFIG,
                max_output_tokens=COMPACT_MAX_TOKENS,
            ),
        )
        return agent_title, (resp.text or "").strip() or get_demo_cross_exam(target_agent, question, claim)
    except Exception:
        return agent_title, get_demo_cross_exam(target_agent, question, claim)


async def render_judicial_verdict(
    claim: str,
    user_vote: str,
    advocate: AdvocateOutput,
    auditor: AuditorOutput,
    economist: EconomistOutput,
    cross_examinations: List[CrossExamEntry],
) -> Tuple[VerdictOutput, bool]:
    docket = _docket_for_claim(claim)
    client = _get_client()
    if is_demo_mode_forced() or client is None:
        return get_demo_verdict(claim, user_vote, auditor.misleading_mechanism, docket), True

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
        resp = await _generate_with_retry(
            client,
            JUDGE_MODEL,
            prompt,
            types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=VerdictOutput,
                thinking_config=LOW_THINKING_CONFIG,
                max_output_tokens=MAX_OUTPUT_TOKENS,
            ),
        )
        return VerdictOutput.model_validate_json(resp.text), False
    except Exception:
        return get_demo_verdict(claim, user_vote, auditor.misleading_mechanism, docket), True
