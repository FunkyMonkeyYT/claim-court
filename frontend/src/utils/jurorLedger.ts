import { JuryVote } from "../types";

export interface JurorLedgerState {
  totalReviewed: number;
  agreements: number;
  recordedDockets: Record<string, { vote: JuryVote; benchCategory: JuryVote; agreed: boolean }>;
}

const STORAGE_KEY = "claimcourt_juror_ledger_v1";

export function loadJurorLedger(): JurorLedgerState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return { totalReviewed: 0, agreements: 0, recordedDockets: {} };
    const parsed = JSON.parse(raw) as JurorLedgerState;
    return {
      totalReviewed: parsed.totalReviewed || 0,
      agreements: parsed.agreements || 0,
      recordedDockets: parsed.recordedDockets || {},
    };
  } catch {
    return { totalReviewed: 0, agreements: 0, recordedDockets: {} };
  }
}

export function scoreToBenchCategory(score: number): JuryVote {
  if (score >= 65) return "Plausible";
  if (score >= 35) return "Needs Context";
  return "Manipulative";
}

export function voteDisplayLabel(vote: JuryVote): string {
  if (vote === "Plausible") return "Credible";
  if (vote === "Manipulative") return "Misleading";
  return "Needs Context";
}

export function recordJurorDecision(
  docketNumber: string,
  userVote: JuryVote,
  contextIntegrityScore: number
): JurorLedgerState {
  const current = loadJurorLedger();
  const benchCategory = scoreToBenchCategory(contextIntegrityScore);
  const agreed = userVote === benchCategory;

  const existing = current.recordedDockets[docketNumber];
  const updatedDockets = {
    ...current.recordedDockets,
    [docketNumber]: { vote: userVote, benchCategory, agreed },
  };

  let totalReviewed = Object.keys(updatedDockets).length;
  let agreements = Object.values(updatedDockets).filter((d) => d.agreed).length;

  // Keep consistent even if existing was overwritten
  if (existing && existing.agreed === agreed) {
    totalReviewed = current.totalReviewed;
    agreements = current.agreements;
  }

  const next: JurorLedgerState = {
    totalReviewed,
    agreements,
    recordedDockets: updatedDockets,
  };

  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  } catch {
    // ignore storage quota
  }
  return next;
}
