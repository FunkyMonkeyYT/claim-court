import React from "react";
import { ShieldAlert, ShieldCheck } from "lucide-react";
import { lookupDomainProvenance } from "../data/credibleSources";

interface SourceProvenanceBannerProps {
  rawInput: string;
}

export const SourceProvenanceBanner: React.FC<SourceProvenanceBannerProps> = ({ rawInput }) => {
  const result = lookupDomainProvenance(rawInput);
  if (!result) return null;

  const isListed = Boolean(result.entry);

  return (
    <div
      className={`mt-3 border px-3.5 py-2.5 flex flex-wrap items-center justify-between gap-2 ${
        isListed
          ? "border-[var(--forest)]"
          : "border-[var(--crimson)]"
      }`}
      style={{
        backgroundColor: isListed ? "var(--forest-bg)" : "var(--crimson-bg)",
      }}
    >
      <div className="flex items-start sm:items-center gap-2.5">
        {isListed ? (
          <ShieldCheck className="w-4 h-4 text-[var(--forest)] shrink-0 mt-0.5 sm:mt-0" />
        ) : (
          <ShieldAlert className="w-4 h-4 text-[var(--crimson)] shrink-0 mt-0.5 sm:mt-0" />
        )}
        <div>
          <div className="font-docket text-[10px] uppercase tracking-widest font-bold text-[var(--ink)]">
            SOURCE PROVENANCE CHECK •{" "}
            <span className={isListed ? "text-[var(--forest)]" : "text-[var(--crimson)]"}>
              {result.hostname}
            </span>
          </div>
          <p className="font-editorial text-sm text-[var(--ink)] leading-snug mt-0.5">
            {result.entry
              ? `${result.entry.name} — ${result.entry.note}`
              : "Unlisted / Social Domain — Independent Verification Recommended before accepting statistical claims."}
          </p>
        </div>
      </div>

      <span
        className={`font-docket text-[10px] uppercase tracking-widest px-2 py-0.5 border font-bold ${
          isListed
            ? "border-[var(--forest)] text-[var(--forest)]"
            : "border-[var(--crimson)] text-[var(--crimson)]"
        }`}
      >
        {result.entry ? result.entry.tier : "UNVERIFIED DOMAIN"}
      </span>
    </div>
  );
};
