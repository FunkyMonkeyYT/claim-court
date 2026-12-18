from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class SourceCitation(BaseModel):
    title: str
    url: str
    is_grounded: bool = Field(default=False, description="True if backed by a live retrieved URL")


class ClaimDecomposition(BaseModel):
    core_assertion: str = Field(..., description="The central causal or factual assertion")
    claimed_metric_timeframe: str = Field(..., description="Stated metric, magnitude, or time window")
    hidden_assumption: str = Field(..., description="Unstated premise required for the claim to hold")


class AdvocateOutput(BaseModel):
    headline_hook: str = Field(..., description="Punchy broadsheet-style deck hook steelmanning the claim")
    strongest_case: str = Field(..., description="Persuasive 2-paragraph steelman of the claim")
    kernel_of_truth: str = Field(..., description="The core empirical or logical truth the claim rests on")
    persuasion_score: int = Field(..., ge=1, le=100, description="Persuasiveness score from 1 to 100")


class AuditorOutput(BaseModel):
    misleading_mechanism: str = Field(
        ...,
        description="Primary distortion mechanism e.g. 'Cherry-Picked Timeframe', 'Nominal vs. Real Trap', 'Denominator Trick', 'Second-Order Blindspot', 'Correlation as Causation', or 'Substantially Accurate'",
    )
    audit_findings: List[str] = Field(..., min_length=3, max_length=3, description="Three concise audit bullets")
    missing_variable: str = Field(..., description="The key omitted variable, baseline, or denominator")
    sources: List[SourceCitation] = Field(default_factory=list, description="Verified reference citations")


class EconomistOutput(BaseModel):
    primary_beneficiaries: List[str] = Field(..., description="Actors who gain clicks, capital, or political leverage")
    cui_bono_analysis: str = Field(..., description="Analysis of economic, political, and attention incentives")
    second_order_distortion: str = Field(..., description="Behavioral distortion or Cobra Effect triggered by the claim")


class MutationHop(BaseModel):
    hop_number: int = Field(..., ge=1, le=3)
    platform: str
    headline: str
    distortion_added: str


class OpeningBench(BaseModel):
    decomposition: ClaimDecomposition
    advocate: AdvocateOutput
    auditor: AuditorOutput
    economist: EconomistOutput
    mutation_chronicle: List[MutationHop] = Field(..., min_length=3, max_length=3)


class GroundedAuditBundle(BaseModel):
    decomposition: ClaimDecomposition
    auditor: AuditorOutput
    mutation_chronicle: List[MutationHop] = Field(..., min_length=3, max_length=3)


class AdversarialBriefBundle(BaseModel):
    advocate: AdvocateOutput
    economist: EconomistOutput


class TrialOpenRequest(BaseModel):
    claim: str = Field(..., min_length=5, max_length=4000)
    use_cache: bool = Field(default=True, description="Use instant cache for preset/repeated claims")
    preferred_engine: Literal["gemini", "nemotron"] = Field(default="gemini")


class TrialOpenResponse(BaseModel):
    docket_number: str
    claim: str
    demo_mode_used: bool
    cache_hit: bool = False
    engine_used: str = "gemini"
    source_url: Optional[str] = None
    source_title: Optional[str] = None
    source_author: Optional[str] = None
    decomposition: ClaimDecomposition
    advocate: AdvocateOutput
    auditor: AuditorOutput
    economist: EconomistOutput
    mutation_chronicle: List[MutationHop]


class CrossExamineRequest(BaseModel):
    claim: str
    target_agent: Literal["advocate", "auditor", "economist"]
    question: str = Field(..., min_length=3, max_length=600)
    advocate: AdvocateOutput
    auditor: AuditorOutput
    economist: EconomistOutput


class CrossExamineResponse(BaseModel):
    agent: Literal["advocate", "auditor", "economist"]
    agent_title: str
    question: str
    response: str


class CrossExamEntry(BaseModel):
    agent: str
    question: str
    response: str


class VerdictRequest(BaseModel):
    claim: str
    user_vote: Literal["Plausible", "Needs Context", "Manipulative"]
    advocate: AdvocateOutput
    auditor: AuditorOutput
    economist: EconomistOutput
    cross_examinations: List[CrossExamEntry] = Field(default_factory=list)
    preferred_engine: Literal["gemini", "nemotron"] = Field(default="gemini")


class VerdictOutput(BaseModel):
    context_integrity_score: int = Field(..., ge=0, le=100)
    verdict_classification: str
    ruling_summary: str
    corrected_framing: str
    jury_comparison: str


class VerdictResponse(VerdictOutput):
    demo_mode_used: bool
    docket_number: str
    engine_used: str = "gemini"
