import React from "react";
import { Gavel } from "lucide-react";
import { PreferredEngine } from "../types";
import { SourceProvenanceBanner } from "./SourceProvenanceBanner";

interface IndictmentDeskProps {
  claimInput: string;
  onClaimInputChange: (value: string) => void;
  onOpenTrial: (claim: string) => void;
  isLoading: boolean;
  selectedEngine: PreferredEngine;
  onSelectEngine: (engine: PreferredEngine) => void;
}

const POLICY_PILLS: { label: string; claim: string }[] = [
  {
    label: "Rent Control Caps",
    claim: "Strict citywide rent control caps guarantee affordable housing for all working residents.",
  },
  {
    label: "Unrealized Gains Tax",
    claim: "A wealth tax on unrealized stock gains will permanently fund universal healthcare.",
  },
  {
    label: "Short-Haul Flight Ban",
    claim: "Banning short-haul domestic flights cuts national aviation carbon emissions in half.",
  },
];

export const IndictmentDesk: React.FC<IndictmentDeskProps> = ({
  claimInput,
  onClaimInputChange,
  onOpenTrial,
  isLoading,
  selectedEngine,
  onSelectEngine,
}) => {
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (claimInput.trim().length >= 5 && !isLoading) {
      onOpenTrial(claimInput.trim());
    }
  };

  return (
    <section className="py-5 border-b-2 border-[var(--rule-dark)]">
      <div className="mb-3 flex flex-wrap items-baseline justify-between gap-2">
        <span className="font-docket text-[11px] uppercase tracking-[0.18em] text-[var(--crimson)] font-bold">
          STAGE I • LEAD INDICTMENT &amp; DOCKET FILING
        </span>
        <span className="font-docket text-[11px] uppercase tracking-wider text-[var(--ink-muted)]">
          SUPPORTS PLAIN-TEXT CLAIMS, X/TWITTER POST LINKS, &amp; NEWS ARTICLE URLS
        </span>
      </div>

      {/* Inline Ink-Bordered Filing Box */}
      <form onSubmit={handleSubmit} className="border border-[var(--rule-dark)] bg-[var(--paper-inset)] p-3 sm:p-4">
        <div className="flex flex-col md:flex-row gap-3 items-stretch">
          <input
            type="text"
            value={claimInput}
            onChange={(e) => onClaimInputChange(e.target.value)}
            placeholder='Paste a viral claim, an X/Twitter post URL, or a news article URL...'
            aria-label="Viral claim, X link, or article URL to audit"
            className="flex-1 bg-[var(--paper)] border border-[var(--rule-dark)] px-3.5 py-2.5 font-editorial text-lg text-[var(--ink)] placeholder:text-[var(--ink-muted)] placeholder:italic focus:outline-none focus:border-2"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={isLoading || claimInput.trim().length < 5}
            className="bg-[var(--ink)] text-[var(--paper)] border border-[var(--rule-dark)] px-6 py-2.5 font-docket text-xs uppercase tracking-[0.16em] font-bold hover:bg-[var(--crimson)] hover:border-[var(--crimson)] hover:text-[var(--cream)] disabled:opacity-40 cursor-pointer flex items-center justify-center gap-2 transition-colors"
          >
            <Gavel className="w-4 h-4" />
            {isLoading ? "CONVENING BENCH..." : "OPEN TRIBUNAL"}
          </button>
        </div>
      </form>

      {/* AI Model Switch right below input box */}
      <div className="mt-3 border border-[var(--rule)] bg-[var(--paper-inset)] px-3 py-2 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <span className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold">
          AI BENCH MODEL:
        </span>
        <div className="flex flex-col sm:flex-row gap-2 flex-1 sm:justify-end">
          <button
            type="button"
            disabled={isLoading}
            onClick={() => onSelectEngine("gemini")}
            className={`px-3 py-1.5 border text-left font-docket text-[10px] uppercase tracking-wider cursor-pointer transition-colors ${
              selectedEngine === "gemini"
                ? "bg-[var(--ink)] text-[var(--paper)] border-[var(--ink)] font-bold"
                : "bg-[var(--paper)] text-[var(--ink)] border-[var(--rule-dark)] hover:opacity-85"
            }`}
          >
            {selectedEngine === "gemini" ? "■ " : "□ "}
            GEMINI <span className="opacity-80 normal-case">(Faster answers, lower limit)</span>
          </button>

          <button
            type="button"
            disabled={isLoading}
            onClick={() => onSelectEngine("nemotron")}
            className={`px-3 py-1.5 border text-left font-docket text-[10px] uppercase tracking-wider cursor-pointer transition-colors ${
              selectedEngine === "nemotron"
                ? "bg-[var(--ink)] text-[var(--paper)] border-[var(--ink)] font-bold"
                : "bg-[var(--paper)] text-[var(--ink)] border-[var(--rule-dark)] hover:opacity-85"
            }`}
          >
            {selectedEngine === "nemotron" ? "■ " : "□ "}
            NVIDIA NEMOTRON — BETTER ANSWERS{" "}
            <span className="opacity-80 normal-case">(Slower answers, more information)</span>
          </button>
        </div>
      </div>

      {/* 3 One-Click Controversial Policy Claim Pills */}
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <span className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold">
          TRY A CONTROVERSIAL POLICY CLAIM:
        </span>
        {POLICY_PILLS.map((pill) => (
          <button
            key={pill.label}
            type="button"
            disabled={isLoading}
            onClick={() => {
              onClaimInputChange(pill.claim);
              onOpenTrial(pill.claim);
            }}
            className="border border-[var(--rule-dark)] bg-[var(--paper)] px-2.5 py-1 font-docket text-[10px] uppercase tracking-wider text-[var(--ink)] hover:bg-[var(--ink)] hover:text-[var(--paper)] disabled:opacity-40 cursor-pointer transition-colors"
          >
            + {pill.label}
          </button>
        ))}
      </div>

      <SourceProvenanceBanner rawInput={claimInput} />
    </section>
  );
};
