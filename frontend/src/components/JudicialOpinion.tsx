import React, { useState } from "react";
import { Check, Copy } from "lucide-react";
import { VerdictResponse } from "../types";

interface JudicialOpinionProps {
  claim: string;
  verdict: VerdictResponse;
}

export const JudicialOpinion: React.FC<JudicialOpinionProps> = ({ claim, verdict }) => {
  const [copied, setCopied] = useState(false);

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

  return (
    <section className="py-6">
      {/* Formal Double-Bordered Judicial Opinion Block */}
      <div className="border-2 border-[var(--rule-dark)] p-1 bg-[var(--paper)]">
        <div className="border border-[var(--rule-dark)] p-5 sm:p-7">
          {/* Opinion Header */}
          <div className="flex flex-wrap items-start justify-between gap-4 pb-4 mb-5 border-b-2 border-[var(--rule-dark)]">
            <div>
              <div className="font-docket text-[11px] uppercase tracking-[0.2em] text-[var(--ink-muted)] font-bold">
                STAGE IV • PRESIDING JUDGE&apos;S OFFICIAL OPINION • DOCKET {verdict.docket_number}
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
    </section>
  );
};
