import React from "react";
import { ExternalLink } from "lucide-react";
import { PartialTrialState } from "../types";

interface ThreeColumnTrialProps {
  trial: PartialTrialState;
}

const SettingTypeNotice: React.FC<{ label: string }> = ({ label }) => (
  <div className="py-10 text-center border border-dashed border-[var(--rule)] bg-[var(--paper-inset)]">
    <div className="font-docket text-xs uppercase tracking-[0.2em] text-[var(--ink)] font-bold animate-pulse">
      SETTING TYPE...
    </div>
    <div className="font-editorial italic text-sm text-[var(--ink-muted)] mt-1">
      {label}
    </div>
  </div>
);

function getMechanismTone(mechanism: string): {
  border: string;
  text: string;
  bg: string;
} {
  const m = mechanism.toLowerCase();
  const isMisleading =
    /false|fabricated|contradicted|misleading|fallacy|trick|trap|cherry|conflation|blindspot|myth|error|distortion|manipulation|manipulative/.test(
      m
    );
  const isAccurate =
    !isMisleading &&
    /substantially accurate|accurate|verified|corroborated|supported|true premise/.test(m);

  if (isAccurate) {
    return {
      border: "border-[var(--forest)]",
      text: "text-[var(--forest)]",
      bg: "var(--forest-bg)",
    };
  }
  if (isMisleading) {
    return {
      border: "border-[var(--crimson)]",
      text: "text-[var(--crimson)]",
      bg: "var(--crimson-bg)",
    };
  }
  return {
    border: "border-[var(--amber)]",
    text: "text-[var(--amber)]",
    bg: "var(--amber-bg)",
  };
}

export const ThreeColumnTrial: React.FC<ThreeColumnTrialProps> = ({ trial }) => {
  const { decomposition, advocate, auditor, economist } = trial;
  const advocateParagraphs = advocate ? advocate.strongest_case.split(/\n\n+/).filter(Boolean) : [];

  return (
    <section className="py-6 border-b border-[var(--rule-dark)]">
      {/* Section Header & Indicted Headline */}
      <div className="mb-4 pb-4 border-b border-[var(--rule)]">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
          <span className="font-docket text-[11px] uppercase tracking-[0.18em] text-[var(--ink-muted)] font-bold">
            STAGE II • THREE-COLUMN ADVERSARIAL TRIAL
          </span>
          <div className="flex items-center gap-2">
            {trial.engine_used && !trial.demo_mode_used && !trial.cache_hit && (
              <span className="font-docket text-[10px] uppercase tracking-wider px-2 py-0.5 border border-[var(--rule)] text-[var(--ink-muted)]">
                ENGINE: {trial.engine_used.toUpperCase()}
              </span>
            )}
            <span className="font-docket text-[10px] uppercase tracking-wider px-2 py-0.5 border border-[var(--rule-dark)] bg-[var(--paper-inset)] text-[var(--ink)]">
              {trial.cache_hit ? "CACHED BRIEF" : "LIVE WIRE"}
            </span>
            <span className="font-docket text-[11px] uppercase tracking-wider text-[var(--ink)]">
              DOCKET NO. {trial.docket_number}
            </span>
          </div>
        </div>
        <h2 className="font-display text-2xl sm:text-3xl md:text-4xl font-bold leading-tight text-[var(--ink)]">
          “{trial.source_url && trial.source_title ? trial.source_title : trial.claim}”
        </h2>
        {trial.source_url && (
          <div className="mt-3 space-y-2">
            <div className="flex flex-wrap items-center gap-2 font-docket text-[11px] uppercase tracking-wider">
              <span className="px-2 py-0.5 border border-[var(--forest)] text-[var(--forest)] font-bold">
                EXTRACTED SOURCE
              </span>
              <a
                href={trial.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-[var(--ink)] underline decoration-[var(--rule)] hover:text-[var(--crimson)] inline-flex items-center gap-1 break-all"
              >
                <span>{trial.source_url}</span>
                <ExternalLink className="w-3 h-3 shrink-0" />
              </a>
            </div>
            <p className="font-editorial text-sm text-[var(--ink-muted)] leading-relaxed border-l-2 border-[var(--rule)] pl-3 whitespace-pre-line max-h-36 overflow-y-auto">
              {trial.claim}
            </p>
          </div>
        )}
      </div>

      {/* Claim Decomposition & Key Assumptions Strip */}
      {decomposition && (
        <div className="mb-6 grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x divide-[var(--rule)] border border-[var(--rule-dark)] bg-[var(--paper-inset)]">
          <div className="p-3">
            <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-1">
              CORE ASSERTION
            </div>
            <p className="font-editorial text-sm leading-snug text-[var(--ink)]">
              {decomposition.core_assertion}
            </p>
          </div>
          <div className="p-3">
            <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-1">
              CLAIMED METRIC / TIMEFRAME
            </div>
            <p className="font-editorial text-sm leading-snug text-[var(--ink)]">
              {decomposition.claimed_metric_timeframe}
            </p>
          </div>
          <div className="p-3">
            <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--crimson)] font-bold mb-1">
              HIDDEN ASSUMPTION
            </div>
            <p className="font-editorial italic text-sm leading-snug text-[var(--ink)]">
              {decomposition.hidden_assumption}
            </p>
          </div>
        </div>
      )}

      {/* 3 Vertical Newspaper Columns separated by 1px solid rule */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 lg:gap-0 lg:divide-x lg:divide-[var(--rule)]">
        {/* COLUMN I: THE ADVOCATE */}
        <article className="lg:pr-6 flex flex-col justify-between">
          <div>
            <div className="font-docket text-[11px] uppercase tracking-[0.16em] text-[var(--ink)] font-bold border-b border-[var(--rule-dark)] pb-1 mb-2">
              COLUMN I • THE ADVOCATE
            </div>
            <div className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)] mb-2">
              THE SPIN-DOCTOR • STEELMAN BRIEF
            </div>

            {!advocate ? (
              <SettingTypeNotice label="Drafting strongest steelman brief..." />
            ) : (
              <>
                <h3 className="font-editorial italic text-xl leading-snug font-semibold text-[var(--ink)] mb-3">
                  {advocate.headline_hook}
                </h3>

                {advocateParagraphs.map((para, idx) => (
                  <p
                    key={idx}
                    className={`font-editorial text-[15.5px] leading-relaxed text-[var(--ink)] mb-3 text-justify ${
                      idx === 0 ? "broadsheet-dropcap" : ""
                    }`}
                  >
                    {para}
                  </p>
                ))}

                <blockquote className="my-4 py-3 border-t border-b border-[var(--rule-dark)]">
                  <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--forest)] font-bold mb-1">
                    KERNEL OF TRUTH
                  </div>
                  <p className="font-editorial italic text-base leading-snug text-[var(--ink)]">
                    “{advocate.kernel_of_truth}”
                  </p>
                </blockquote>
              </>
            )}
          </div>

          {advocate && (
            <div className="pt-2 border-t border-[var(--rule)] flex items-center justify-between font-docket text-[11px] uppercase tracking-wider">
              <span className="text-[var(--ink-muted)]">PERSUASION INDEX</span>
              <span className="font-bold text-[var(--ink)]">{advocate.persuasion_score} / 100</span>
            </div>
          )}
        </article>

        {/* COLUMN II: THE DATA AUDITOR */}
        <article className="lg:px-6 pt-6 lg:pt-0 border-t lg:border-t-0 border-[var(--rule)] flex flex-col justify-between">
          <div>
            <div className="font-docket text-[11px] uppercase tracking-[0.16em] text-[var(--ink)] font-bold border-b border-[var(--rule-dark)] pb-1 mb-2">
              COLUMN II • THE DATA AUDITOR
            </div>
            <div className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)] mb-2">
              EMPIRICAL SKEPTIC • GROUNDED AUDIT
            </div>

            {!auditor ? (
              <SettingTypeNotice label="Auditing baselines, denominators & primary releases..." />
            ) : (
              <>
                {(() => {
                  const tone = getMechanismTone(auditor.misleading_mechanism);
                  return (
                    <div
                      className={`border ${tone.border} px-3 py-2 mb-4`}
                      style={{ backgroundColor: tone.bg }}
                    >
                      <div className={`font-docket text-[10px] uppercase tracking-widest ${tone.text} font-bold`}>
                        DETECTED MECHANISM
                      </div>
                      <div className={`font-display text-lg font-bold ${tone.text} leading-tight mt-0.5`}>
                        {auditor.misleading_mechanism}
                      </div>
                    </div>
                  );
                })()}

                <ul className="space-y-2.5 mb-4">
                  {auditor.audit_findings.map((finding, idx) => (
                    <li
                      key={idx}
                      className={`font-editorial text-[15px] leading-relaxed text-[var(--ink)] text-justify ${
                        idx === 0 ? "broadsheet-dropcap" : "pl-3 border-l border-[var(--rule)]"
                      }`}
                    >
                      {finding}
                    </li>
                  ))}
                </ul>

                <blockquote className="my-4 py-3 border-t border-b border-[var(--forest)]">
                  <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--forest)] font-bold mb-1">
                    OMITTED BASELINE / VARIABLE
                  </div>
                  <p className="font-editorial italic text-base leading-snug text-[var(--forest)]">
                    {auditor.missing_variable}
                  </p>
                </blockquote>
              </>
            )}
          </div>

          {auditor && (
            <div className="pt-2 border-t border-[var(--rule)]">
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] mb-1.5">
                EVIDENTIARY CITATIONS
              </div>
              <ul className="space-y-1.5">
                {auditor.sources.map((src, idx) => (
                  <li key={idx} className="font-docket text-[11px] leading-snug">
                    {src.is_grounded && src.url ? (
                      <a
                        href={src.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-[var(--ink)] underline decoration-[var(--rule)] hover:text-[var(--crimson)] inline-flex items-baseline gap-1"
                      >
                        <span>[{idx + 1}] {src.title}</span>
                        <ExternalLink className="w-2.5 h-2.5 shrink-0 inline" />
                      </a>
                    ) : (
                      <div className="text-[var(--ink-muted)]">
                        <span>[{idx + 1}] {src.title}</span>{" "}
                        <span className="text-[10px] uppercase tracking-wider text-[var(--crimson)]">
                          [Model Reference — Verify Primary Release]
                        </span>
                      </div>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </article>

        {/* COLUMN III: THE ECONOMIST */}
        <article className="lg:pl-6 pt-6 lg:pt-0 border-t lg:border-t-0 border-[var(--rule)] flex flex-col justify-between">
          <div>
            <div className="font-docket text-[11px] uppercase tracking-[0.16em] text-[var(--ink)] font-bold border-b border-[var(--rule-dark)] pb-1 mb-2">
              COLUMN III • THE ECONOMIST
            </div>
            <div className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)] mb-2">
              INCENTIVE TRACER • CUI BONO?
            </div>

            {!economist ? (
              <SettingTypeNotice label="Tracing Cui bono? incentives & Cobra Effects..." />
            ) : (
              <>
                <h3 className="font-editorial italic text-xl leading-snug font-semibold text-[var(--ink)] mb-3">
                  Following the Rent, Clicks, and Behavioral Distortion
                </h3>

                <p className="font-editorial text-[15.5px] leading-relaxed text-[var(--ink)] mb-4 text-justify broadsheet-dropcap">
                  {economist.cui_bono_analysis}
                </p>

                <div className="mb-4 border-t border-[var(--rule)] pt-3">
                  <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-2">
                    PRIMARY BENEFICIARIES (CUI BONO)
                  </div>
                  <ul className="space-y-1.5">
                    {economist.primary_beneficiaries.map((actor, idx) => (
                      <li key={idx} className="font-editorial text-[14.5px] leading-snug text-[var(--ink)] flex gap-2">
                        <span className="font-docket text-[11px] text-[var(--crimson)] font-bold">§{idx + 1}</span>
                        <span>{actor}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <blockquote className="my-4 py-3 border-t border-b border-[var(--rule-dark)]">
                  <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--crimson)] font-bold mb-1">
                    SECOND-ORDER DISTORTION / COBRA EFFECT
                  </div>
                  <p className="font-editorial italic text-base leading-snug text-[var(--ink)]">
                    {economist.second_order_distortion}
                  </p>
                </blockquote>
              </>
            )}
          </div>

          {economist && (
            <div className="pt-2 border-t border-[var(--rule)] font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)]">
              STRUCTURAL INCENTIVE AUDIT • COMPLETE
            </div>
          )}
        </article>
      </div>
    </section>
  );
};
