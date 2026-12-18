import React, { useState } from "react";
import { Check, Copy, ExternalLink, FileText, MessageSquare, Search } from "lucide-react";
import { submitBenchCrossExamine } from "../api";
import { buildVerifySearchLinks } from "../data/credibleSources";
import { AdvocateOutput, AuditorOutput, EconomistOutput, JuryVote, PreferredEngine, VerdictResponse } from "../types";
import { JurorLedgerState, scoreToBenchCategory, voteDisplayLabel } from "../utils/jurorLedger";
import { FramingRadar } from "./FramingRadar";

interface JudicialOpinionProps {
  claim: string;
  verdict: VerdictResponse;
  userVote: JuryVote | null;
  jurorLedger: JurorLedgerState;
  advocate?: AdvocateOutput;
  auditor?: AuditorOutput;
  economist?: EconomistOutput;
  selectedEngine: PreferredEngine;
}

interface BenchQAEntry {
  question: string;
  response: string;
  engine_used: string;
}

const STARTER_CHIPS = [
  "Strongest counter-argument?",
  "What data would flip this ruling?",
  "Draft a 60-second MUN rebuttal",
];

export const JudicialOpinion: React.FC<JudicialOpinionProps> = ({
  claim,
  verdict,
  userVote,
  jurorLedger,
  advocate,
  auditor,
  economist,
  selectedEngine,
}) => {
  const [copiedClipping, setCopiedClipping] = useState(false);
  const [copiedBrief, setCopiedBrief] = useState(false);

  const [benchQuestion, setBenchQuestion] = useState("");
  const [benchTranscript, setBenchTranscript] = useState<BenchQAEntry[]>([]);
  const [isAskingBench, setIsAskingBench] = useState(false);
  const [benchError, setBenchError] = useState<string | null>(null);

  const benchCategory = scoreToBenchCategory(verdict.context_integrity_score);
  const agreed = userVote ? userVote === benchCategory : null;
  const searchLinks = buildVerifySearchLinks(claim);

  const handleCopyClipping = async () => {
    const clipping = [
      `THE CLAIM COURT — OFFICIAL ARCHIVAL CLIPPING`,
      `DOCKET: ${verdict.docket_number}`,
      `CLAIM: "${claim}"`,
      `VERDICT: ${verdict.verdict_classification}`,
      `CONTEXT INTEGRITY SCORE: ${verdict.context_integrity_score} / 100`,
      ``,
      `RULING SUMMARY:`,
      verdict.ruling_summary,
      ``,
      `HONEST HEADLINE REWRITE:`,
      verdict.corrected_framing,
      ``,
      `GALLERY JURY COMPARISON:`,
      verdict.jury_comparison,
    ].join("\n");

    try {
      await navigator.clipboard.writeText(clipping);
      setCopiedClipping(true);
      setTimeout(() => setCopiedClipping(false), 2500);
    } catch {
      // ignore clipboard restrictions
    }
  };

  const handleCopyDebateBrief = async () => {
    const brief = [
      `# ClaimCourt MUN / Debate Brief — Docket ${verdict.docket_number}`,
      ``,
      `**Indicted Claim:** "${claim}"`,
      `**Verdict:** ${verdict.verdict_classification} (**Context Integrity Score:** ${verdict.context_integrity_score}/100)`,
      ``,
      `## Key Statistical / Methodological Flaw`,
      `- **Mechanism:** ${auditor?.misleading_mechanism || "See ruling summary"}`,
      `- **Missing Variable / Baseline:** ${auditor?.missing_variable || "Unspecified baseline"}`,
      ``,
      `## Economic & Political Incentives (*Cui Bono?*)`,
      `- **Second-Order Distortion:** ${economist?.second_order_distortion || "See Column III"}`,
      ``,
      `## Presiding Judge's Synthesis`,
      verdict.ruling_summary,
      ``,
      `## Honest Framing Rewrite`,
      `> ${verdict.corrected_framing}`,
    ].join("\n");

    try {
      await navigator.clipboard.writeText(brief);
      setCopiedBrief(true);
      setTimeout(() => setCopiedBrief(false), 2500);
    } catch {
      // ignore clipboard restrictions
    }
  };

  const handleAskBench = async (rawQuestion: string) => {
    const q = rawQuestion.trim();
    if (q.length < 3 || isAskingBench) return;
    setBenchError(null);
    setIsAskingBench(true);
    setBenchQuestion("");

    try {
      const res = await submitBenchCrossExamine({
        claim,
        verdict_json: {
          ...verdict,
          misleading_mechanism: auditor?.misleading_mechanism,
          missing_variable: auditor?.missing_variable,
          second_order_distortion: economist?.second_order_distortion,
        },
        question: q,
        preferred_engine: selectedEngine,
      });
      setBenchTranscript((prev) => [...prev, res]);
    } catch (err) {
      setBenchError(err instanceof Error ? err.message : "Failed to cross-examine the bench.");
    } finally {
      setIsAskingBench(false);
    }
  };

  const scoreColor =
    verdict.context_integrity_score >= 65
      ? "text-[var(--forest)] border-[var(--forest)]"
      : verdict.context_integrity_score >= 40
      ? "text-[var(--ink)] border-[var(--rule-dark)]"
      : "text-[var(--crimson)] border-[var(--crimson)]";

  const calibrationPct =
    jurorLedger.totalReviewed > 0
      ? Math.round((jurorLedger.agreements / jurorLedger.totalReviewed) * 100)
      : 0;

  return (
    <section className="py-6 space-y-6">
      {/* Formal Double-Bordered Judicial Opinion Block */}
      <div className="border-2 border-[var(--rule-dark)] p-1 bg-[var(--paper)]">
        <div className="border border-[var(--rule-dark)] p-5 sm:p-7">
          {/* Opinion Header */}
          <div className="flex flex-wrap items-start justify-between gap-4 pb-4 mb-5 border-b-2 border-[var(--rule-dark)]">
            <div>
              <div className="flex flex-wrap items-center gap-2 font-docket text-[11px] uppercase tracking-[0.2em] text-[var(--ink-muted)] font-bold">
                <span>STAGE IV • PRESIDING JUDGE&apos;S OFFICIAL OPINION • DOCKET {verdict.docket_number}</span>
                {verdict.engine_used && !verdict.demo_mode_used && (
                  <span className="text-[10px] tracking-wider px-2 py-0.5 border border-[var(--rule)] text-[var(--ink-muted)]">
                    ENGINE: {verdict.engine_used.toUpperCase()}
                  </span>
                )}
              </div>
              <h2 className="font-display text-2xl sm:text-3xl font-black uppercase tracking-tight text-[var(--ink)] mt-1">
                {verdict.verdict_classification}
              </h2>
            </div>

            <div className={`border-2 px-4 py-2 text-center ${scoreColor}`}>
              <div className="font-docket text-[10px] uppercase tracking-widest font-bold">
                CONTEXT INTEGRITY
              </div>
              <div className="font-display text-3xl font-black leading-none mt-1">
                {verdict.context_integrity_score}
                <span className="text-base font-normal text-[var(--ink-muted)]">/100</span>
              </div>
            </div>
          </div>

          {/* Side-by-Side: Your Ballot vs. The Bench */}
          {userVote && (
            <div className="mb-5 grid grid-cols-1 sm:grid-cols-3 border border-[var(--rule-dark)] bg-[var(--paper-inset)] divide-y sm:divide-y-0 sm:divide-x divide-[var(--rule)]">
              <div className="p-3">
                <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold">
                  YOUR JUROR BALLOT
                </div>
                <div className="font-display text-lg font-bold text-[var(--ink)] mt-0.5">
                  {voteDisplayLabel(userVote)}
                </div>
              </div>
              <div className="p-3">
                <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold">
                  THE BENCH FINDING
                </div>
                <div className="font-display text-lg font-bold text-[var(--ink)] mt-0.5">
                  {voteDisplayLabel(benchCategory)}
                </div>
              </div>
              <div className="p-3">
                <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold">
                  CALIBRATION LEDGER
                </div>
                <div
                  className={`font-docket text-xs uppercase tracking-wider font-bold mt-1 ${
                    agreed ? "text-[var(--forest)]" : "text-[var(--crimson)]"
                  }`}
                >
                  {agreed ? "MATCHED THE BENCH" : "DIVERGED FROM BENCH"} • {calibrationPct}% ({jurorLedger.agreements}/{jurorLedger.totalReviewed})
                </div>
              </div>
            </div>
          )}

          {/* Ruling Body */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="lg:col-span-7 lg:pr-6 lg:border-r lg:border-[var(--rule)] space-y-5">
              <div>
                <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-2">
                  OPINION OF THE COURT
                </div>
                <p className="font-editorial text-lg leading-relaxed text-[var(--ink)] text-justify broadsheet-dropcap">
                  {verdict.ruling_summary}
                </p>
              </div>

              <div className="pt-4 border-t border-[var(--rule)]">
                <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-1">
                  JURY BENCH COMPARISON
                </div>
                <p className="font-editorial italic text-base text-[var(--ink)]">
                  {verdict.jury_comparison}
                </p>
              </div>

              <div
                className="border border-[var(--forest)] p-4"
                style={{ backgroundColor: "var(--forest-bg)" }}
              >
                <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--forest)] font-bold mb-1.5">
                  INTELLECTUALLY HONEST HEADLINE REWRITE
                </div>
                <p className="font-display text-xl font-bold leading-snug text-[var(--ink)]">
                  “{verdict.corrected_framing}”
                </p>
              </div>
            </div>

            <div className="lg:col-span-5 flex flex-col justify-between gap-4">
              <FramingRadar
                integrityScore={verdict.context_integrity_score}
                advocate={advocate}
                auditor={auditor}
                economist={economist}
              />

              {/* Export Buttons */}
              <div className="pt-3 border-t border-[var(--rule)] flex flex-wrap items-center justify-between gap-2">
                <button
                  type="button"
                  onClick={handleCopyDebateBrief}
                  className="bg-[var(--paper-inset)] text-[var(--ink)] border border-[var(--rule-dark)] px-3.5 py-2 font-docket text-[11px] uppercase tracking-wider font-bold hover:bg-[var(--ink)] hover:text-[var(--paper)] cursor-pointer flex items-center gap-1.5 transition-colors"
                >
                  {copiedBrief ? (
                    <>
                      <Check className="w-3.5 h-3.5" />
                      BRIEF COPIED
                    </>
                  ) : (
                    <>
                      <FileText className="w-3.5 h-3.5" />
                      COPY MUN / DEBATE BRIEF
                    </>
                  )}
                </button>

                <button
                  type="button"
                  onClick={handleCopyClipping}
                  className="bg-[var(--ink)] text-[var(--paper)] border border-[var(--rule-dark)] px-3.5 py-2 font-docket text-[11px] uppercase tracking-wider font-bold hover:bg-[var(--forest)] hover:border-[var(--forest)] hover:text-[var(--cream)] cursor-pointer flex items-center gap-1.5 transition-colors"
                >
                  {copiedClipping ? (
                    <>
                      <Check className="w-3.5 h-3.5" />
                      CLIPPING COPIED
                    </>
                  ) : (
                    <>
                      <Copy className="w-3.5 h-3.5" />
                      COPY ARCHIVAL CLIPPING
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>

          {/* Interactive Cross-Examine the Bench Bar */}
          <div className="mt-6 pt-5 border-t-2 border-[var(--rule-dark)]">
            <div className="flex flex-wrap items-baseline justify-between gap-2 mb-3">
              <span className="font-docket text-[11px] uppercase tracking-[0.18em] text-[var(--ink)] font-bold">
                CROSS-EXAMINE THE BENCH • LIVE DEBATE &amp; REBUTTAL DESK
              </span>
              <span className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)]">
                CHALLENGE THE RULING WITHOUT RESETTING THE DOCKET
              </span>
            </div>

            {/* 3 One-Click Starter Chips */}
            <div className="flex flex-wrap gap-2 mb-3">
              {STARTER_CHIPS.map((chip) => (
                <button
                  key={chip}
                  type="button"
                  disabled={isAskingBench}
                  onClick={() => handleAskBench(chip)}
                  className="border border-[var(--rule-dark)] bg-[var(--paper-inset)] px-3 py-1.5 font-docket text-[10px] uppercase tracking-wider text-[var(--ink)] hover:bg-[var(--ink)] hover:text-[var(--paper)] disabled:opacity-40 cursor-pointer transition-colors"
                >
                  + {chip}
                </button>
              ))}
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleAskBench(benchQuestion);
              }}
              className="flex flex-col sm:flex-row gap-2"
            >
              <input
                type="text"
                value={benchQuestion}
                onChange={(e) => setBenchQuestion(e.target.value)}
                placeholder="Ask the Presiding Bench for a rebuttal, sensitivity test, or counterfactual..."
                aria-label="Cross-examine the Presiding Bench"
                className="flex-1 bg-[var(--paper-inset)] border border-[var(--rule-dark)] px-3.5 py-2 font-editorial text-sm text-[var(--ink)] placeholder:italic focus:outline-none"
                disabled={isAskingBench}
              />
              <button
                type="submit"
                disabled={isAskingBench || benchQuestion.trim().length < 3}
                className="bg-[var(--ink)] text-[var(--paper)] border border-[var(--rule-dark)] px-5 py-2 font-docket text-xs uppercase tracking-wider font-bold hover:bg-[var(--crimson)] hover:border-[var(--crimson)] hover:text-[var(--cream)] disabled:opacity-40 cursor-pointer flex items-center justify-center gap-1.5 transition-colors"
              >
                <MessageSquare className="w-3.5 h-3.5" />
                {isAskingBench ? "BENCH DELIBERATING..." : "ASK THE BENCH"}
              </button>
            </form>

            {benchError && (
              <div className="mt-2 font-docket text-xs text-[var(--crimson)] uppercase tracking-wider">
                {benchError}
              </div>
            )}

            {benchTranscript.length > 0 && (
              <div className="mt-4 space-y-3 border-t border-[var(--rule)] pt-3">
                {benchTranscript.map((item, idx) => (
                  <div key={idx} className="border-l-2 border-[var(--rule-dark)] pl-3.5 py-1 bg-[var(--paper-inset)]/50">
                    <div className="flex items-center justify-between gap-2 font-docket text-[10px] uppercase tracking-wider text-[var(--crimson)] font-bold">
                      <span>BENCH EXAMINATION #{idx + 1}</span>
                      <span className="text-[var(--ink-muted)]">ENGINE: {item.engine_used.toUpperCase()}</span>
                    </div>
                    <p className="font-editorial italic text-sm text-[var(--ink-muted)] mt-0.5">
                      Q: “{item.question}”
                    </p>
                    <p className="font-editorial text-sm text-[var(--ink)] mt-1 leading-relaxed">
                      {item.response}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Where to Read & Watch Further (0 extra LLM calls) */}
      <div className="border border-[var(--rule-dark)] bg-[var(--paper-inset)] p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-2 pb-2 mb-3 border-b border-[var(--rule)]">
          <div className="flex items-center gap-2 font-docket text-[11px] uppercase tracking-[0.16em] text-[var(--ink)] font-bold">
            <Search className="w-3.5 h-3.5" />
            WHERE TO READ &amp; WATCH FURTHER • INDEPENDENT DESK SEARCH
          </div>
          <span className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)]">
            DIRECT KEYWORD VERIFICATION ACROSS TRUSTED OUTLETS
          </span>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5">
          {searchLinks.map((item) => (
            <a
              key={item.outlet}
              href={item.searchUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="border border-[var(--rule-dark)] bg-[var(--paper)] p-3 hover:bg-[var(--ink)] hover:text-[var(--paper)] transition-colors flex flex-col justify-between gap-1.5 group"
            >
              <div className="flex items-center justify-between gap-1">
                <span className="font-display text-sm font-bold">{item.outlet}</span>
                <ExternalLink className="w-3 h-3 shrink-0 opacity-70 group-hover:opacity-100" />
              </div>
              <span className="font-docket text-[9px] uppercase tracking-wider opacity-75">
                {item.tier}
              </span>
            </a>
          ))}
        </div>
      </div>
    </section>
  );
};
