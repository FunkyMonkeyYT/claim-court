import React, { useState } from "react";
import { MessageSquare, Scale } from "lucide-react";
import { AgentKey, CrossExamEntry, JuryVote } from "../types";

interface PublicGalleryProps {
  userVote: JuryVote | null;
  onSelectVote: (vote: JuryVote) => void;
  crossExams: CrossExamEntry[];
  onCrossExamine: (target: AgentKey, question: string) => Promise<void>;
  isCrossExamining: boolean;
  onRequestVerdict: () => Promise<void>;
  isRenderingVerdict: boolean;
  hasVerdict: boolean;
}

const VOTES: { value: JuryVote; label: string; desc: string }[] = [
  { value: "Plausible", label: "Credible", desc: "Core claim holds up on balance" },
  { value: "Needs Context", label: "Needs Context", desc: "True kernel, missing key bounds" },
  { value: "Manipulative", label: "Misleading", desc: "Distorted framing or false causality" },
];

const TARGET_AGENTS: { value: AgentKey; label: string }[] = [
  { value: "advocate", label: "Column I • The Advocate" },
  { value: "auditor", label: "Column II • The Data Auditor" },
  { value: "economist", label: "Column III • The Economist" },
];

export const PublicGallery: React.FC<PublicGalleryProps> = ({
  userVote,
  onSelectVote,
  crossExams,
  onCrossExamine,
  isCrossExamining,
  onRequestVerdict,
  isRenderingVerdict,
  hasVerdict,
}) => {
  const [targetAgent, setTargetAgent] = useState<AgentKey>("auditor");
  const [question, setQuestion] = useState("");

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (question.trim().length < 3 || isCrossExamining) return;
    const q = question.trim();
    setQuestion("");
    await onCrossExamine(targetAgent, q);
  };

  return (
    <section className="py-6 border-b-2 border-[var(--rule-dark)]">
      <div className="border border-[var(--rule-dark)] bg-[var(--paper-inset)] p-4 sm:p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-2 pb-3 mb-4 border-b border-[var(--rule-dark)]">
          <span className="font-docket text-[11px] uppercase tracking-[0.18em] text-[var(--ink)] font-bold">
            STAGE III • PUBLIC GALLERY &amp; JURY BENCH
          </span>
          <span className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)]">
            CAST PRELIMINARY BALLOT &amp; CROSS-EXAMINE ANY COLUMNIST
          </span>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left: Preliminary Jury Vote */}
          <div className="lg:col-span-5 lg:pr-6 lg:border-r lg:border-[var(--rule)]">
            <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-2">
              1. PRELIMINARY GALLERY BALLOT
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-1 gap-2">
              {VOTES.map((v) => {
                const active = userVote === v.value;
                return (
                  <button
                    key={v.value}
                    type="button"
                    onClick={() => onSelectVote(v.value)}
                    className={`text-left px-3.5 py-2.5 border cursor-pointer transition-colors ${
                      active
                        ? "bg-[var(--ink)] text-[var(--paper)] border-[var(--ink)]"
                        : "bg-[var(--paper)] text-[var(--ink)] border-[var(--rule-dark)] hover:opacity-85"
                    }`}
                  >
                    <div className="font-docket text-xs uppercase tracking-wider font-bold">
                      {active ? "■ " : "□ "}
                      {v.label}
                    </div>
                    <div
                      className={`font-editorial italic text-xs mt-0.5 ${
                        active ? "text-[var(--rule)]" : "text-[var(--ink-muted)]"
                      }`}
                    >
                      {v.desc}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Right: Cross-Examination Form */}
          <div className="lg:col-span-7 flex flex-col justify-between">
            <div>
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-2">
                2. DIRECT CROSS-EXAMINATION TO THE BENCH
              </div>
              <form onSubmit={handleAsk} className="space-y-2.5">
                <div className="flex flex-col sm:flex-row gap-2">
                  <select
                    value={targetAgent}
                    onChange={(e) => setTargetAgent(e.target.value as AgentKey)}
                    aria-label="Select columnist to cross-examine"
                    className="bg-[var(--paper)] border border-[var(--rule-dark)] px-3 py-2 font-docket text-xs uppercase tracking-wider text-[var(--ink)] focus:outline-none"
                    disabled={isCrossExamining}
                  >
                    {TARGET_AGENTS.map((a) => (
                      <option key={a.value} value={a.value}>
                        {a.label}
                      </option>
                    ))}
                  </select>
                  <input
                    type="text"
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="Ask a pointed follow-up question for the court record..."
                    aria-label="Cross-examination question"
                    className="flex-1 bg-[var(--paper)] border border-[var(--rule-dark)] px-3 py-2 font-editorial text-sm text-[var(--ink)] placeholder:italic focus:outline-none"
                    disabled={isCrossExamining}
                  />
                  <button
                    type="submit"
                    disabled={isCrossExamining || question.trim().length < 3}
                    className="bg-[var(--paper)] text-[var(--ink)] border border-[var(--rule-dark)] px-4 py-2 font-docket text-xs uppercase tracking-wider font-bold hover:bg-[var(--ink)] hover:text-[var(--paper)] disabled:opacity-40 cursor-pointer flex items-center justify-center gap-1.5"
                  >
                    <MessageSquare className="w-3.5 h-3.5" />
                    {isCrossExamining ? "EXAMINING..." : "SUBMIT"}
                  </button>
                </div>
              </form>

              {/* Numbered Courtroom Transcript */}
              {crossExams.length > 0 && (
                <div className="mt-4 border-t border-[var(--rule)] pt-3 space-y-3 max-h-60 overflow-y-auto pr-1">
                  <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)]">
                    COURTROOM TRANSCRIPT ENTRIES ({crossExams.length})
                  </div>
                  {crossExams.map((entry, idx) => (
                    <div key={idx} className="border-l-2 border-[var(--rule-dark)] pl-3 py-0.5">
                      <div className="font-docket text-[10px] uppercase tracking-wider text-[var(--crimson)] font-bold">
                        ENTRY #{idx + 1} • TO {entry.agent_title}
                      </div>
                      <p className="font-editorial italic text-sm text-[var(--ink-muted)] mt-0.5">
                        Q: “{entry.question}”
                      </p>
                      <p className="font-editorial text-sm text-[var(--ink)] mt-1 leading-snug">
                        A: {entry.response}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Trigger Stage 4 Verdict */}
            <div className="mt-5 pt-3 border-t border-[var(--rule-dark)] flex flex-wrap items-center justify-between gap-3">
              <span className="font-editorial italic text-sm text-[var(--ink-muted)]">
                {userVote
                  ? `Ballot recorded: "${userVote}". Ready for the Presiding Judge's opinion.`
                  : "Select a preliminary ballot on the left to unlock the Presiding Judge's opinion."}
              </span>
              <button
                type="button"
                disabled={!userVote || isRenderingVerdict}
                onClick={onRequestVerdict}
                className="bg-[var(--crimson)] text-[var(--cream)] border border-[var(--crimson)] px-5 py-2.5 font-docket text-xs uppercase tracking-[0.16em] font-bold hover:bg-[var(--ink)] hover:text-[var(--paper)] hover:border-[var(--ink)] disabled:opacity-40 cursor-pointer flex items-center gap-2 transition-colors"
              >
                <Scale className="w-4 h-4" />
                {isRenderingVerdict
                  ? "DELIBERATING OPINION..."
                  : hasVerdict
                  ? "RE-ISSUE JUDICIAL OPINION"
                  : "RENDER PRESIDING OPINION"}
              </button>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
