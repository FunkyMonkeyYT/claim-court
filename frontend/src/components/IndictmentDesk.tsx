import React from "react";
import { Gavel } from "lucide-react";
import { PresetClaim } from "../types";
import { SourceProvenanceBanner } from "./SourceProvenanceBanner";

interface IndictmentDeskProps {
  claimInput: string;
  onClaimInputChange: (value: string) => void;
  onOpenTrial: (claim: string) => void;
  presets: PresetClaim[];
  isLoading: boolean;
  activeClaim?: string;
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
  presets,
  isLoading,
  activeClaim,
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

      {/* 4 Indexed Front-Page Briefs */}
      <div className="mt-4 pt-3 border-t border-[var(--rule)]">
        <div className="font-docket text-[10px] uppercase tracking-[0.18em] text-[var(--ink-muted)] mb-2.5">
          INDEXED FRONT-PAGE BRIEFS — CLICK ANY DOCKET TO CONVENE IMMEDIATELY:
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x divide-[var(--rule)] border border-[var(--rule)]">
          {presets.map((preset) => {
            const isSelected = activeClaim?.toLowerCase() === preset.claim.toLowerCase();
            return (
              <button
                key={preset.id}
                type="button"
                disabled={isLoading}
                onClick={() => {
                  onClaimInputChange(preset.claim);
                  onOpenTrial(preset.claim);
                }}
                className={`text-left p-3 cursor-pointer transition-colors flex flex-col justify-between gap-2 ${
                  isSelected
                    ? "bg-[var(--paper-inset)] border-b-2 border-b-[var(--rule-dark)]"
                    : "bg-[var(--paper)] hover:bg-[var(--paper-inset)]"
                }`}
              >
                <div>
                  <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--crimson)] font-bold mb-1">
                    {preset.kicker}
                  </div>
                  <p className="font-editorial text-sm leading-snug text-[var(--ink)] font-medium">
                    “{preset.claim}”
                  </p>
                </div>
                <div className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)] pt-1 border-t border-[var(--rule)]">
                  FILE: {preset.tag}
                </div>
              </button>
            );
          })}
        </div>
      </div>
    </section>
  );
};
