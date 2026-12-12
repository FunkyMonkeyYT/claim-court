import React from "react";
import { X } from "lucide-react";

interface ArchitectureModalProps {
  open: boolean;
  onClose: () => void;
}

export const ArchitectureModal: React.FC<ArchitectureModalProps> = ({ open, onClose }) => {
  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="arch-modal-title"
    >
      <div className="max-w-3xl w-full border-2 border-[var(--rule-dark)] bg-[var(--paper)] text-[var(--ink)] p-1 max-h-[90vh] overflow-y-auto">
        <div className="border border-[var(--rule-dark)] p-5 sm:p-6">
          <div className="flex items-start justify-between gap-4 pb-3 mb-4 border-b-2 border-[var(--rule-dark)]">
            <div>
              <div className="font-docket text-[10px] uppercase tracking-[0.2em] text-[var(--crimson)] font-bold">
                SYSTEM ARCHITECTURE &amp; ENGINEERING BRIEF
              </div>
              <h2 id="arch-modal-title" className="font-display text-2xl font-black text-[var(--ink)] mt-1">
                How The Claim Court Bench Works
              </h2>
            </div>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close architecture modal"
              className="border border-[var(--rule-dark)] p-1.5 bg-[var(--paper-inset)] text-[var(--ink)] hover:bg-[var(--ink)] hover:text-[var(--paper)] cursor-pointer"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-[var(--rule)] p-3.5 bg-[var(--paper-inset)]">
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink)] font-bold mb-1">
                1. 2-CALL ADVERSARIAL PIPELINE
              </div>
              <p className="font-editorial text-sm text-[var(--ink-muted)] leading-relaxed">
                <strong>Call 1 (Opening Bench):</strong> A single structured JSON call (<code>OpeningBench</code>) generates
                the 3-cell Claim Decomposition, Column I (Advocate), Column II (Data Auditor with Google Search grounding),
                Column III (Economist), and the 3-Hop Mutation Chronicle—streamed via SSE.
                <br />
                <strong>Call 2 (Presiding Judge):</strong> Synthesizes all 5 briefs, your Juror Ballot, and any Cross-Examination
                into a calibrated 6-tier opinion.
              </p>
            </div>

            <div className="border border-[var(--rule)] p-3.5 bg-[var(--paper-inset)]">
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--forest)] font-bold mb-1">
                2. DETERMINISTIC SOURCE PROVENANCE
              </div>
              <p className="font-editorial text-sm text-[var(--ink-muted)] leading-relaxed">
                Submitted URLs are checked client-side against <code>credibleSources.ts</code> (Reuters, AP, BBC, FT,
                The Economist, The Hindu, Indian Express, Alt News, BOOM, FactCheck.org, Full Fact, PBS, DW) with zero
                extra LLM calls. Paywalled/bot-blocked sites (HTTP 401/403/429) fail safely with HTTP 422 instead of
                hallucinating from URL slugs.
              </p>
            </div>

            <div className="border border-[var(--rule)] p-3.5 bg-[var(--paper-inset)]">
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink)] font-bold mb-1">
                3. 1-HOUR TTL CACHE &amp; 5,000-CHAR TPM GUARD
              </div>
              <p className="font-editorial text-sm text-[var(--ink-muted)] leading-relaxed">
                Both Opening Bench and Presiding Verdict stages are cached in an async-safe <code>AsyncTTLCache</code>{" "}
                (1-hour TTL, max 200 entries, keyed by SHA-256 of normalized claim + URL + first 5,000 chars). Scraped
                articles are clamped to 5,000 characters to stay well within free-tier TPM limits.
              </p>
            </div>

            <div className="border border-[var(--rule)] p-3.5 bg-[var(--paper-inset)]">
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--crimson)] font-bold mb-1">
                4. AUTOMATIC 429 / 503 OPENROUTER FAILOVER
              </div>
              <p className="font-editorial text-sm text-[var(--ink-muted)] leading-relaxed">
                Primary calls run on <code>gemini-3.5-flash-lite</code> (<code>thinking_level=LOW</code>). If Gemini
                returns HTTP <code>429 RESOURCE_EXHAUSTED</code> or <code>503</code>, a 60-second in-memory cooldown
                routes remaining calls to OpenRouter via <code>httpx.AsyncClient</code> with schema validation.
              </p>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-[var(--rule)] flex items-center justify-between font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)]">
            <span>SDG 16.10 • PUBLIC ACCESS TO INFORMATION &amp; INSTITUTIONAL INTEGRITY</span>
            <button
              type="button"
              onClick={onClose}
              className="border border-[var(--rule-dark)] px-3 py-1 bg-[var(--ink)] text-[var(--paper)] font-bold cursor-pointer"
            >
              RETURN TO DOCKET
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
