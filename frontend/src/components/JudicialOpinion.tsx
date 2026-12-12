import React, { useState } from "react";
import { Check, Copy, ExternalLink, Search } from "lucide-react";
import { buildVerifySearchLinks } from "../data/credibleSources";
import { JuryVote, VerdictResponse } from "../types";
import { JurorLedgerState, scoreToBenchCategory, voteDisplayLabel } from "../utils/jurorLedger";

interface JudicialOpinionProps {
  claim: string;
  verdict: VerdictResponse;
  userVote: JuryVote | null;
  jurorLedger: JurorLedgerState;
}

export const JudicialOpinion: React.FC<JudicialOpinionProps> = ({
  claim,
  verdict,
  userVote,
  jurorLedger,
}) => {
  const [copied, setCopied] = useState(false);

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
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      // Clipboard fallback ignored if blocked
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
            <div className="lg:col-span-7 lg:pr-6 lg:border-r lg:border-[var(--rule)]">
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-2">
                OPINION OF THE COURT
              </div>
              <p className="font-editorial text-lg leading-relaxed text-[var(--ink)] text-justify broadsheet-dropcap">
                {verdict.ruling_summary}
              </p>

              <div className="mt-5 pt-4 border-t border-[var(--rule)]">
                <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-1">
                  JURY BENCH COMPARISON
                </div>
                <p className="font-editorial italic text-base text-[var(--ink)]">
                  {verdict.jury_comparison}
                </p>
              </div>
            </div>

            <div className="lg:col-span-5 flex flex-col justify-between gap-4">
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

              <div className="flex items-center justify-between gap-3 pt-2 border-t border-[var(--rule)]">
                <span className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)]">
                  SDG 16.10 PUBLIC ARCHIVE RECORD
                </span>
                <button
                  type="button"
                  onClick={handleCopyClipping}
                  className="bg-[var(--ink)] text-[var(--paper)] border border-[var(--rule-dark)] px-4 py-2 font-docket text-xs uppercase tracking-wider font-bold hover:bg-[var(--forest)] hover:border-[var(--forest)] hover:text-[var(--cream)] cursor-pointer flex items-center gap-1.5 transition-colors"
                >
                  {copied ? (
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
