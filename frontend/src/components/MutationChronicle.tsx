import React, { useState } from "react";
import { ChevronDown, ChevronUp } from "lucide-react";
import { MutationHop } from "../types";

interface MutationChronicleProps {
  hops: MutationHop[];
}

export const MutationChronicle: React.FC<MutationChronicleProps> = ({ hops }) => {
  const [expanded, setExpanded] = useState(true);

  return (
    <section className="py-4 border-b border-[var(--rule-dark)]">
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        className="w-full flex items-center justify-between text-left py-1 cursor-pointer group"
      >
        <div className="flex flex-wrap items-baseline gap-3">
          <span className="font-docket text-[11px] uppercase tracking-[0.18em] text-[var(--ink)] font-bold group-hover:text-[var(--crimson)]">
            APPENDIX • VIRAL MUTATION CHRONICLE (3-HOP PROVENANCE)
          </span>
          <span className="font-editorial italic text-sm text-[var(--ink-muted)]">
            How a neutral primary statistic mutates into sensationalized clickbait
          </span>
        </div>
        <span className="font-docket text-[11px] uppercase tracking-wider text-[var(--ink)] flex items-center gap-1 border border-[var(--rule-dark)] px-2.5 py-1 bg-[var(--paper-inset)]">
          {expanded ? (
            <>
              HIDE APPENDIX <ChevronUp className="w-3.5 h-3.5" />
            </>
          ) : (
            <>
              INSPECT 3 HOPS <ChevronDown className="w-3.5 h-3.5" />
            </>
          )}
        </span>
      </button>

      {expanded && (
        <div className="mt-4 grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x divide-[var(--rule)] border border-[var(--rule-dark)] bg-[var(--paper-inset)]">
          {hops.map((hop) => (
            <div key={hop.hop_number} className="p-4 flex flex-col justify-between gap-3">
              <div>
                <div className="flex items-center justify-between font-docket text-[10px] uppercase tracking-widest text-[var(--crimson)] font-bold mb-1.5">
                  <span>HOP 0{hop.hop_number}</span>
                  <span>{hop.platform}</span>
                </div>
                <p className="font-editorial text-base leading-snug font-semibold text-[var(--ink)] mb-2">
                  “{hop.headline}”
                </p>
              </div>
              <div className="pt-2 border-t border-[var(--rule)] font-docket text-[11px] text-[var(--ink-muted)]">
                <span className="uppercase font-bold text-[var(--ink)]">MUTATION: </span>
                {hop.distortion_added}
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
};
