export interface PresetClaim {
  id: string;
  kicker: string;
  claim: string;
  tag: string;
}

export interface SourceCitation {
  title: string;
  url: string;
  is_grounded?: boolean;
}

export interface ClaimDecomposition {
  core_assertion: string;
  claimed_metric_timeframe: string;
  hidden_assumption: string;
}

export interface AdvocateOutput {
  headline_hook: string;
  strongest_case: string;
  kernel_of_truth: string;
  persuasion_score: number;
}

export interface AuditorOutput {
  misleading_mechanism: string;
  audit_findings: string[];
  missing_variable: string;
  sources: SourceCitation[];
}

export interface EconomistOutput {
  primary_beneficiaries: string[];
  cui_bono_analysis: string;
  second_order_distortion: string;
}

export interface MutationHop {
  hop_number: number;
  platform: string;
  headline: string;
  distortion_added: string;
}

export interface TrialOpenResponse {
  docket_number: string;
  claim: string;
  demo_mode_used: boolean;
  cache_hit?: boolean;
  engine_used?: string;
  source_url?: string;
  source_title?: string;
  source_author?: string;
  decomposition: ClaimDecomposition;
  advocate: AdvocateOutput;
  auditor: AuditorOutput;
  economist: EconomistOutput;
  mutation_chronicle: MutationHop[];
}

export interface PartialTrialState {
  docket_number: string;
  claim: string;
  demo_mode_used: boolean;
  cache_hit?: boolean;
  engine_used?: string;
  source_url?: string;
  source_title?: string;
  source_author?: string;
  decomposition?: ClaimDecomposition;
  advocate?: AdvocateOutput;
  auditor?: AuditorOutput;
  economist?: EconomistOutput;
  mutation_chronicle?: MutationHop[];
}

export type AgentKey = "advocate" | "auditor" | "economist";
export type JuryVote = "Plausible" | "Needs Context" | "Manipulative";
export type PreferredEngine = "gemini" | "nemotron";

export interface CrossExamEntry {
  agent: AgentKey;
  agent_title: string;
  question: string;
  response: string;
}

export interface VerdictResponse {
  docket_number: string;
  demo_mode_used: boolean;
  engine_used?: string;
  context_integrity_score: number;
  verdict_classification: string;
  ruling_summary: string;
  corrected_framing: string;
  jury_comparison: string;
}

export interface DailyHeadline {
  id: string;
  scope: "NATIONAL" | "INTERNATIONAL";
  section: string;
  outlet: string;
  title: string;
  url: string;
  published: string;
}

export interface DailyHeadlinesResponse {
  date: string;
  refreshed_at: string;
  cached: boolean;
  headlines: DailyHeadline[];
}
