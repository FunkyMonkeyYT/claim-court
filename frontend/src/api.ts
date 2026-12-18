import {
  AgentKey,
  AdvocateOutput,
  AuditorOutput,
  ClaimDecomposition,
  CrossExamEntry,
  DailyHeadlinesResponse,
  EconomistOutput,
  JuryVote,
  MutationHop,
  PreferredEngine,
  PresetClaim,
  TrialOpenResponse,
  VerdictResponse,
} from "./types";

const API_BASE = (import.meta.env.VITE_API_URL || "").replace(/\/+$/, "");

interface CrossExamineApiResponse {
  agent: AgentKey;
  agent_title: string;
  question: string;
  response: string;
}

async function extractErrorMessage(res: Response): Promise<string> {
  const text = await res.text();
  try {
    const parsed = JSON.parse(text);
    if (parsed && typeof parsed.detail === "string") {
      return parsed.detail;
    }
  } catch {
    // ignore non-JSON body
  }
  return text || `HTTP ${res.status}`;
}

async function handleJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    throw new Error(await extractErrorMessage(res));
  }
  return res.json() as Promise<T>;
}

export async function fetchHealth(): Promise<{ status: string; demo_mode: boolean; gemini_configured: boolean }> {
  const res = await fetch(`${API_BASE}/api/health`);
  return handleJson(res);
}

export async function fetchPresets(): Promise<PresetClaim[]> {
  const res = await fetch(`${API_BASE}/api/presets`);
  const data = await handleJson<{ presets: PresetClaim[] }>(res);
  return data.presets;
}

export async function fetchDailyHeadlines(force = false): Promise<DailyHeadlinesResponse> {
  const res = await fetch(`${API_BASE}/api/headlines${force ? "?force=true" : ""}`);
  return handleJson<DailyHeadlinesResponse>(res);
}

export async function openTrial(
  claim: string,
  useCache = true,
  preferredEngine: PreferredEngine = "gemini"
): Promise<TrialOpenResponse> {
  const res = await fetch(`${API_BASE}/api/trial/open`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ claim, use_cache: useCache, preferred_engine: preferredEngine }),
  });
  return handleJson<TrialOpenResponse>(res);
}

export interface StreamTrialHandlers {
  onMeta: (meta: {
    docket_number: string;
    claim: string;
    demo_mode_used: boolean;
    cache_hit?: boolean;
    engine_used?: string;
    source_url?: string;
    source_title?: string;
    source_author?: string;
  }) => void;
  onDecomposition: (data: ClaimDecomposition) => void;
  onAdvocate: (data: AdvocateOutput) => void;
  onAuditor: (data: AuditorOutput) => void;
  onEconomist: (data: EconomistOutput) => void;
  onChronicle: (data: MutationHop[]) => void;
  onDone: (info?: { cache_hit?: boolean; engine_used?: string }) => void;
}

export async function openTrialStream(
  claim: string,
  useCache: boolean,
  handlers: StreamTrialHandlers,
  preferredEngine: PreferredEngine = "gemini"
): Promise<void> {
  const res = await fetch(`${API_BASE}/api/trial/open/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ claim, use_cache: useCache, preferred_engine: preferredEngine }),
  });

  if (res.status === 422) {
    throw new Error(await extractErrorMessage(res));
  }

  if (!res.ok || !res.body) {
    const fallback = await openTrial(claim, useCache, preferredEngine);
    handlers.onMeta({
      docket_number: fallback.docket_number,
      claim: fallback.claim,
      demo_mode_used: fallback.demo_mode_used,
      cache_hit: fallback.cache_hit,
      engine_used: fallback.engine_used,
      source_url: fallback.source_url,
      source_title: fallback.source_title,
      source_author: fallback.source_author,
    });
    handlers.onDecomposition(fallback.decomposition);
    handlers.onAdvocate(fallback.advocate);
    handlers.onAuditor(fallback.auditor);
    handlers.onEconomist(fallback.economist);
    handlers.onChronicle(fallback.mutation_chronicle);
    handlers.onDone({ cache_hit: fallback.cache_hit, engine_used: fallback.engine_used });
    return;
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const parts = buffer.split("\n\n");
    buffer = parts.pop() || "";

    for (const part of parts) {
      let eventName = "message";
      let dataLine = "";
      for (const line of part.split("\n")) {
        if (line.startsWith("event:")) {
          eventName = line.slice(6).trim();
        } else if (line.startsWith("data:")) {
          dataLine += line.slice(5).trim();
        }
      }
      if (!dataLine) continue;
      const parsed = JSON.parse(dataLine);
      if (eventName === "meta") handlers.onMeta(parsed);
      else if (eventName === "decomposition") handlers.onDecomposition(parsed);
      else if (eventName === "advocate") handlers.onAdvocate(parsed);
      else if (eventName === "auditor") handlers.onAuditor(parsed);
      else if (eventName === "economist") handlers.onEconomist(parsed);
      else if (eventName === "chronicle") handlers.onChronicle(parsed.mutation_chronicle || []);
      else if (eventName === "done") handlers.onDone(parsed);
    }
  }
}

export async function submitCrossExamine(params: {
  claim: string;
  target_agent: AgentKey;
  question: string;
  advocate: AdvocateOutput;
  auditor: AuditorOutput;
  economist: EconomistOutput;
}): Promise<CrossExamEntry> {
  const res = await fetch(`${API_BASE}/api/trial/cross-examine`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  const data = await handleJson<CrossExamineApiResponse>(res);
  return {
    agent: data.agent,
    agent_title: data.agent_title,
    question: data.question,
    response: data.response,
  };
}

export async function requestVerdict(params: {
  claim: string;
  user_vote: JuryVote;
  advocate: AdvocateOutput;
  auditor: AuditorOutput;
  economist: EconomistOutput;
  cross_examinations: CrossExamEntry[];
  preferred_engine?: PreferredEngine;
}): Promise<VerdictResponse> {
  const res = await fetch(`${API_BASE}/api/trial/verdict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      claim: params.claim,
      user_vote: params.user_vote,
      advocate: params.advocate,
      auditor: params.auditor,
      economist: params.economist,
      preferred_engine: params.preferred_engine || "gemini",
      cross_examinations: params.cross_examinations.map((c) => ({
        agent: c.agent,
        question: c.question,
        response: c.response,
      })),
    }),
  });
  return handleJson<VerdictResponse>(res);
}

export interface BenchCrossExamResponse {
  question: string;
  response: string;
  engine_used: string;
}

export async function submitBenchCrossExamine(params: {
  claim: string;
  verdict_json: Record<string, unknown>;
  question: string;
  preferred_engine?: PreferredEngine;
}): Promise<BenchCrossExamResponse> {
  const res = await fetch(`${API_BASE}/api/cross-examine`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  return handleJson<BenchCrossExamResponse>(res);
}
