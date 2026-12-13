import React from "react";
import { AdvocateOutput, AuditorOutput, EconomistOutput } from "../types";

interface FramingRadarProps {
  integrityScore: number;
  advocate?: AdvocateOutput;
  auditor?: AuditorOutput;
  economist?: EconomistOutput;
}

interface AxisMetric {
  label: string;
  value: number;
  note: string;
}

function clamp(val: number, min = 8, max = 98): number {
  return Math.max(min, Math.min(max, Math.round(val)));
}

export const FramingRadar: React.FC<FramingRadarProps> = ({
  integrityScore,
  advocate,
  auditor,
  economist,
}) => {
  const mech = (auditor?.misleading_mechanism || "").toLowerCase();
  const hasGroundedSource = Boolean(auditor?.sources?.some((s) => s.is_grounded));
  const persuasion = advocate?.persuasion_score ?? 65;
  const beneficiaries = economist?.primary_beneficiaries?.length ?? 2;

  const hasDenominatorFlaw =
    /denominator|nominal|scope|per-query|cherry|baseline|accounting|marginal/.test(mech);

  const empiricalGrounding = clamp(integrityScore + (hasGroundedSource ? 12 : -4));
  const denominatorIntegrity = clamp(hasDenominatorFlaw ? integrityScore - 14 : integrityScore + 6);
  const incentiveTransparency = clamp(integrityScore + (beneficiaries >= 3 ? -8 : 8));
  const viralDistortionRisk = clamp(100 - integrityScore * 0.65 + (persuasion - 50) * 0.35);

  const axes: AxisMetric[] = [
    {
      label: "Empirical Grounding",
      value: empiricalGrounding,
      note: hasGroundedSource ? "Live grounded sources attached" : "Model/archival baseline check",
    },
    {
      label: "Denominator Integrity",
      value: denominatorIntegrity,
      note: hasDenominatorFlaw ? "Baseline/denominator gap flagged" : "Scope & units consistent",
    },
    {
      label: "Incentive Transparency",
      value: incentiveTransparency,
      note: `${beneficiaries} primary beneficiaries traced`,
    },
    {
      label: "Viral Distortion Risk",
      value: viralDistortionRisk,
      note: `Persuasion index ${persuasion}/100`,
    },
  ];

  // SVG 4-axis diamond geometry (center 90, 90, radius 62)
  const cx = 90;
  const cy = 90;
  const rMax = 62;
  const pts = [
    [cx, cy - (empiricalGrounding / 100) * rMax], // Top
    [cx + (denominatorIntegrity / 100) * rMax, cy], // Right
    [cx, cy + (incentiveTransparency / 100) * rMax], // Bottom
    [cx - (viralDistortionRisk / 100) * rMax, cy], // Left
  ];
  const polyPoints = pts.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");

  return (
    <div className="border border-[var(--rule-dark)] bg-[var(--paper-inset)] p-4">
      <div className="flex flex-wrap items-baseline justify-between gap-2 pb-2 mb-3 border-b border-[var(--rule)]">
        <span className="font-docket text-[10px] uppercase tracking-[0.18em] text-[var(--ink)] font-bold">
          4-AXIS FRAMING RADAR
        </span>
        <span className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)]">
          DETERMINISTIC AUDIT PROFILE • 0 EXTRA CALLS
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-[190px_1fr] gap-4 items-center">
        {/* Monochrome Editorial SVG Radar */}
        <div className="flex justify-center">
          <svg
            viewBox="0 0 180 180"
            className="w-44 h-44"
            role="img"
            aria-label="4-Axis Framing Radar"
          >
            {/* Concentric diamond rings */}
            {[0.33, 0.66, 1].map((scale) => {
              const r = rMax * scale;
              const ringPts = `${cx},${cy - r} ${cx + r},${cy} ${cx},${cy + r} ${cx - r},${cy}`;
              return (
                <polygon
                  key={scale}
                  points={ringPts}
                  fill="none"
                  stroke="var(--rule)"
                  strokeWidth="1"
                />
              );
            })}
            {/* Crosshair axes */}
            <line x1={cx} y1={cy - rMax} x2={cx} y2={cy + rMax} stroke="var(--rule)" strokeWidth="1" />
            <line x1={cx - rMax} y1={cy} x2={cx + rMax} y2={cy} stroke="var(--rule)" strokeWidth="1" />
            {/* Data polygon */}
            <polygon
              points={polyPoints}
              fill="var(--ink)"
              fillOpacity="0.14"
              stroke="var(--ink)"
              strokeWidth="2"
            />
            {pts.map(([x, y], idx) => (
              <rect
                key={idx}
                x={x - 2.5}
                y={y - 2.5}
                width="5"
                height="5"
                fill={idx === 3 ? "var(--crimson)" : "var(--ink)"}
              />
            ))}
            {/* Axis Labels */}
            <text x={cx} y={14} textAnchor="middle" fill="var(--ink)" fontSize="8" fontFamily="JetBrains Mono, monospace" fontWeight="700">
              GROUNDING
            </text>
            <text x={cx} y={173} textAnchor="middle" fill="var(--ink)" fontSize="8" fontFamily="JetBrains Mono, monospace" fontWeight="700">
              INCENTIVES
            </text>
            <text x={175} y={cy + 3} textAnchor="end" fill="var(--ink)" fontSize="7.5" fontFamily="JetBrains Mono, monospace" fontWeight="700">
              DENOM.
            </text>
            <text x={5} y={cy + 3} textAnchor="start" fill="var(--crimson)" fontSize="7.5" fontFamily="JetBrains Mono, monospace" fontWeight="700">
              DISTORT.
            </text>
          </svg>
        </div>

        {/* Breakdown Bars */}
        <div className="space-y-2.5">
          {axes.map((axis) => {
            const isRisk = axis.label === "Viral Distortion Risk";
            return (
              <div key={axis.label}>
                <div className="flex items-baseline justify-between gap-2 font-docket text-[10px] uppercase tracking-wider">
                  <span className="font-bold text-[var(--ink)]">{axis.label}</span>
                  <span className={isRisk ? "text-[var(--crimson)] font-bold" : "text-[var(--ink)] font-bold"}>
                    {axis.value}/100
                  </span>
                </div>
                <div className="h-2 w-full border border-[var(--rule-dark)] bg-[var(--paper)] mt-1">
                  <div
                    className="h-full transition-all"
                    style={{
                      width: `${axis.value}%`,
                      backgroundColor: isRisk ? "var(--crimson)" : "var(--ink)",
                    }}
                  />
                </div>
                <div className="font-editorial italic text-xs text-[var(--ink-muted)] mt-0.5">
                  {axis.note}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
