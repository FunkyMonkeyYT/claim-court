import React from "react";
import { Info, Moon, Sun } from "lucide-react";
import { JurorLedgerState } from "../utils/jurorLedger";

interface MastheadProps {
  docketNumber?: string;
  demoMode?: boolean;
  darkMode: boolean;
  onToggleDarkMode: () => void;
  jurorLedger: JurorLedgerState;
  onOpenArchitecture: () => void;
}

export const Masthead: React.FC<MastheadProps> = ({
  docketNumber,
  demoMode,
  darkMode,
  onToggleDarkMode,
  jurorLedger,
  onOpenArchitecture,
}) => {
  const calibrationPct =
    jurorLedger.totalReviewed > 0
      ? Math.round((jurorLedger.agreements / jurorLedger.totalReviewed) * 100)
      : null;

  return (
    <header className="pt-5 pb-2">
      {/* Top Masthead Row with Flanking Ear Boxes */}
      <div className="grid grid-cols-1 md:grid-cols-[190px_1fr_190px] items-center gap-4 pb-4">
        {/* Left Ear Box */}
        <div className="border border-[var(--rule-dark)] px-3 py-2 text-center bg-[var(--paper)]">
          <p className="font-docket text-[10px] leading-snug tracking-widest uppercase text-[var(--ink)] font-medium">
            ALL THE INCENTIVES
            <br />
            FIT TO AUDIT • SDG 16.10
          </p>
        </div>

        {/* Giant Centered Masthead */}
        <div className="text-center px-2">
          <h1 className="font-masthead text-5xl sm:text-6xl md:text-7xl tracking-tight text-[var(--ink)] leading-none select-none">
            The Claim Court
          </h1>
        </div>

        {/* Right Ear Box */}
        <div className="border border-[var(--rule-dark)] px-3 py-2 text-center bg-[var(--paper)]">
          <p className="font-docket text-[10px] leading-snug tracking-widest uppercase text-[var(--ink)] font-medium">
            SPECIAL TRIBUNAL EDITION
            <br />
            {docketNumber ? `DOCKET ${docketNumber}` : "DOCKET DESK"}
          </p>
        </div>
      </div>

      {/* Double Ink Rule & Dateline Strip */}
      <div className="ink-double-rule py-1.5 px-1 flex flex-wrap items-center justify-between gap-2 font-docket text-[11px] uppercase tracking-wider text-[var(--ink)]">
        <div className="flex flex-wrap items-center gap-2">
          <span>VOL. I — NO. 16</span>
          <span className="hidden sm:inline text-[var(--rule)]">|</span>
          <span>ADVERSARIAL ECONOMIC &amp; FACT TRIBUNAL</span>
          <span className="hidden md:inline text-[var(--rule)]">|</span>
          <span className="hidden md:inline text-[var(--forest)] font-bold">
            {calibrationPct !== null
              ? `JUROR CALIBRATION: ${calibrationPct}% (${jurorLedger.agreements}/${jurorLedger.totalReviewed})`
              : "JUROR CALIBRATION: 0 REVIEWED"}
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {demoMode !== undefined && (
            <span className="text-[10px] text-[var(--ink-muted)]">
              [{demoMode ? "ARCHIVAL DEMO" : "LIVE BENCH"}]
            </span>
          )}
          <button
            type="button"
            onClick={onOpenArchitecture}
            className="border border-[var(--rule-dark)] px-2 py-0.5 bg-[var(--paper)] text-[var(--ink)] hover:bg-[var(--ink)] hover:text-[var(--paper)] cursor-pointer inline-flex items-center gap-1 text-[10px] font-bold tracking-wider transition-colors"
          >
            <Info className="w-3 h-3" />
            HOW THE BENCH WORKS
          </button>
          <button
            type="button"
            onClick={onToggleDarkMode}
            aria-label={darkMode ? "Switch to Day Edition (Light Mode)" : "Switch to Night Edition (Dark Mode)"}
            className="border border-[var(--rule-dark)] px-2 py-0.5 bg-[var(--paper-inset)] text-[var(--ink)] hover:bg-[var(--ink)] hover:text-[var(--paper)] cursor-pointer inline-flex items-center gap-1.5 text-[10px] font-bold tracking-widest transition-colors"
          >
            {darkMode ? (
              <>
                <Sun className="w-3 h-3" />
                DAY EDITION
              </>
            ) : (
              <>
                <Moon className="w-3 h-3" />
                NIGHT EDITION
              </>
            )}
          </button>
        </div>
      </div>
    </header>
  );
};
