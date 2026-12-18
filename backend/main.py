import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Any, Dict
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from agents import (
    cross_examine_agent,
    cross_examine_bench,
    is_demo_mode_forced,
    open_trial_agents,
    render_judicial_verdict,
    stream_trial_agents,
)
from headlines import DailyHeadlinesResponse, get_daily_headlines
from mock_data import PRESET_CLAIMS, _docket_for_claim
from models import (
    CrossExamineRequest,
    CrossExamineResponse,
    TrialOpenRequest,
    TrialOpenResponse,
    VerdictRequest,
    VerdictResponse,
)
from url_extractor import UrlExtractionError, resolve_claim_input

_ENV_PATH = Path(__file__).resolve().parent / ".env"
if _ENV_PATH.exists():
    load_dotenv(dotenv_path=_ENV_PATH, override=False)

app = FastAPI(
    title="ClaimCourt API",
    description="Adversarial Misinformation & Economic Incentive Simulator (SDG 16.10)",
    version="1.0.0",
)

_raw_origins = os.getenv("ALLOWED_ORIGINS", "*").strip()
if not _raw_origins or _raw_origins == "*":
    _allowed_origins = ["*"]
    _allow_credentials = False
else:
    _allowed_origins = [origin.strip().rstrip("/") for origin in _raw_origins.split(",") if origin.strip()]
    _allow_credentials = "*" not in _allowed_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=_allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    if _ENV_PATH.exists():
        load_dotenv(dotenv_path=_ENV_PATH, override=False)
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    has_key = bool(env_key and env_key not in ("your_key_here", "your_gemini_api_key_here"))
    return {
        "status": "ok",
        "demo_mode": is_demo_mode_forced() or not has_key,
        "gemini_configured": has_key,
    }


@app.get("/api/presets")
async def get_presets():
    return {"presets": PRESET_CLAIMS}


@app.get("/api/headlines", response_model=DailyHeadlinesResponse)
async def get_headlines(force: bool = False):
    return await get_daily_headlines(force_refresh=force)


@app.post("/api/trial/open", response_model=TrialOpenResponse)
async def open_trial(payload: TrialOpenRequest):
    try:
        resolved = await resolve_claim_input(payload.claim)
    except UrlExtractionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return await open_trial_agents(
        resolved.claim_text,
        use_cache=payload.use_cache,
        preferred_engine=payload.preferred_engine,
        source_url=resolved.source_url,
        source_title=resolved.source_title,
        source_author=resolved.source_author,
    )


@app.post("/api/trial/open/stream")
async def open_trial_stream(payload: TrialOpenRequest):
    try:
        resolved = await resolve_claim_input(payload.claim)
    except UrlExtractionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return StreamingResponse(
        stream_trial_agents(
            resolved.claim_text,
            use_cache=payload.use_cache,
            preferred_engine=payload.preferred_engine,
            source_url=resolved.source_url,
            source_title=resolved.source_title,
            source_author=resolved.source_author,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/trial/cross-examine", response_model=CrossExamineResponse)
async def cross_examine(payload: CrossExamineRequest):
    agent_title, response_text = await cross_examine_agent(
        claim=payload.claim,
        target_agent=payload.target_agent,
        question=payload.question.strip(),
        advocate=payload.advocate,
        auditor=payload.auditor,
        economist=payload.economist,
    )
    return CrossExamineResponse(
        agent=payload.target_agent,
        agent_title=agent_title,
        question=payload.question.strip(),
        response=response_text,
    )


@app.post("/api/trial/verdict", response_model=VerdictResponse)
async def deliver_verdict(payload: VerdictRequest):
    verdict, demo_used, engine_used = await render_judicial_verdict(
        claim=payload.claim,
        user_vote=payload.user_vote,
        advocate=payload.advocate,
        auditor=payload.auditor,
        economist=payload.economist,
        cross_examinations=payload.cross_examinations,
        preferred_engine=payload.preferred_engine,
    )
    return VerdictResponse(
        **verdict.model_dump(),
        demo_mode_used=demo_used,
        docket_number=_docket_for_claim(payload.claim),
        engine_used=engine_used,
    )


class BenchCrossExamineRequest(BaseModel):
    claim: str = Field(..., min_length=3, max_length=4000)
    verdict_json: Dict[str, Any] = Field(default_factory=dict)
    question: str = Field(..., min_length=3, max_length=600)
    preferred_engine: str = "gemini"


@app.post("/api/cross-examine")
async def cross_examine_verdict_bench(payload: BenchCrossExamineRequest):
    response_text, engine_used = await cross_examine_bench(
        claim=payload.claim,
        verdict_json=payload.verdict_json,
        question=payload.question.strip(),
        preferred_engine=payload.preferred_engine,
    )
    return {
        "question": payload.question.strip(),
        "response": response_text,
        "engine_used": engine_used,
    }
