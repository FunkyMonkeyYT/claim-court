import { useEffect, useState } from "react";
import {
  fetchHealth,
  fetchPresets,
  openTrialStream,
  requestVerdict,
  submitCrossExamine,
} from "./api";
import { IndictmentDesk } from "./components/IndictmentDesk";
import { JudicialOpinion } from "./components/JudicialOpinion";
import { Masthead } from "./components/Masthead";
import { MutationChronicle } from "./components/MutationChronicle";
import { PublicGallery } from "./components/PublicGallery";
import { ThreeColumnTrial } from "./components/ThreeColumnTrial";
import {
  AgentKey,
  CrossExamEntry,
  JuryVote,
  PartialTrialState,
  PresetClaim,
  VerdictResponse,
} from "./types";

const FALLBACK_PRESETS: PresetClaim[] = [
  {
    id: "congestion-tax",
    kicker: "BRIEF I • URBAN MOBILITY",
    claim: "A ₹500 congestion tax on city-center cars will cut urban traffic emissions by 40% within six months.",
    tag: "Cobra Effect / Substitution",
  },
  {
    id: "gdp-purchasing-power",
    kicker: "BRIEF II • MACROECONOMICS",
    claim: "Country X's GDP grew 8.2% this quarter, proving household purchasing power is booming.",
    tag: "Nominal vs. Real Trap",
  },
  {
    id: "ev-municipal-buses",
    kicker: "BRIEF III • ENERGY TRANSITION",
    claim: "Switching 100% of municipal buses to EVs immediately eliminates city transport carbon emissions.",
    tag: "Scope-2 Lifecycle Omission",
  },
  {
    id: "renewable-electricity-spike",
    kicker: "BRIEF IV • GRID ECONOMICS",
    claim: "A viral chart claiming renewable energy subsidies caused a 300% spike in retail electricity bills.",
    tag: "Baseline & Gas Shock Omission",
  },
];

export function App() {
  const [presets, setPresets] = useState<PresetClaim[]>(FALLBACK_PRESETS);
  const [claimInput, setClaimInput] = useState<string>("");
  const [demoMode, setDemoMode] = useState<boolean | undefined>(undefined);
  const [darkMode, setDarkMode] = useState<boolean>(() => {
    try {
      return localStorage.getItem("claimcourt_dark_mode") === "true";
    } catch {
      return false;
    }
  });

  useEffect(() => {
    const root = document.documentElement;
    if (darkMode) {
      root.classList.add("dark-edition");
    } else {
      root.classList.remove("dark-edition");
    }
    try {
      localStorage.setItem("claimcourt_dark_mode", String(darkMode));
    } catch {
      // ignore
    }
  }, [darkMode]);

  const [trial, setTrial] = useState<PartialTrialState | null>(null);
  const [isOpeningTrial, setIsOpeningTrial] = useState(false);
  const [lastAttemptedClaim, setLastAttemptedClaim] = useState<string>("");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const [userVote, setUserVote] = useState<JuryVote | null>(null);
  const [crossExams, setCrossExams] = useState<CrossExamEntry[]>([]);
  const [isCrossExamining, setIsCrossExamining] = useState(false);

  const [verdict, setVerdict] = useState<VerdictResponse | null>(null);
  const [isRenderingVerdict, setIsRenderingVerdict] = useState(false);

  useEffect(() => {
    fetchHealth()
      .then((h) => setDemoMode(h.demo_mode))
      .catch(() => {});
    fetchPresets()
      .then((p) => {
        if (p && p.length > 0) setPresets(p);
      })
      .catch(() => {});
  }, []);

  const handleOpenTrial = async (rawClaim: string) => {
    const trimmed = rawClaim.trim();
    if (trimmed.length < 5) {
      setErrorMsg("Please enter a complete claim or statistic (at least 5 characters) before convening the bench.");
      return;
    }

    setErrorMsg(null);
    setLastAttemptedClaim(trimmed);
    setIsOpeningTrial(true);
    setUserVote(null);
    setCrossExams([]);
    setVerdict(null);
    setTrial(null);

    try {
      await openTrialStream(trimmed, true, {
        onMeta: (meta) => {
          setDemoMode(meta.demo_mode_used);
          setTrial({
            docket_number: meta.docket_number,
            claim: meta.claim,
            demo_mode_used: meta.demo_mode_used,
            cache_hit: meta.cache_hit,
            source_url: meta.source_url,
            source_title: meta.source_title,
            source_author: meta.source_author,
          });
        },
        onDecomposition: (decomposition) => {
          setTrial((prev) => (prev ? { ...prev, decomposition } : prev));
        },
        onAdvocate: (advocate) => {
          setTrial((prev) => (prev ? { ...prev, advocate } : prev));
        },
        onAuditor: (auditor) => {
          setTrial((prev) => (prev ? { ...prev, auditor } : prev));
        },
        onEconomist: (economist) => {
          setTrial((prev) => (prev ? { ...prev, economist } : prev));
        },
        onChronicle: (mutation_chronicle) => {
          setTrial((prev) => (prev ? { ...prev, mutation_chronicle } : prev));
        },
        onDone: () => {
          setIsOpeningTrial(false);
        },
      });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to convene tribunal.");
    } finally {
      setIsOpeningTrial(false);
    }
  };

  const trialColumnsReady = Boolean(trial?.advocate && trial?.auditor && trial?.economist);

  const handleCrossExamine = async (target: AgentKey, question: string) => {
    if (!trial || !trial.advocate || !trial.auditor || !trial.economist) return;
    setErrorMsg(null);
    setIsCrossExamining(true);
    try {
      const entry = await submitCrossExamine({
        claim: trial.claim,
        target_agent: target,
        question,
        advocate: trial.advocate,
        auditor: trial.auditor,
        economist: trial.economist,
      });
      setCrossExams((prev) => [...prev, entry]);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Cross-examination failed.");
    } finally {
      setIsCrossExamining(false);
    }
  };

  const handleRequestVerdict = async () => {
    if (!trial || !userVote || !trial.advocate || !trial.auditor || !trial.economist) return;
    setErrorMsg(null);
    setIsRenderingVerdict(true);
    try {
      const res = await requestVerdict({
        claim: trial.claim,
        user_vote: userVote,
        advocate: trial.advocate,
        auditor: trial.auditor,
        economist: trial.economist,
        cross_examinations: crossExams,
      });
      setVerdict(res);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to render judicial opinion.");
    } finally {
      setIsRenderingVerdict(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--paper)] text-[var(--ink)] overflow-x-hidden">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-12">
        <Masthead
          docketNumber={trial?.docket_number}
          demoMode={demoMode}
          darkMode={darkMode}
          onToggleDarkMode={() => setDarkMode((prev) => !prev)}
        />

        <IndictmentDesk
          claimInput={claimInput}
          onClaimInputChange={setClaimInput}
          onOpenTrial={handleOpenTrial}
          presets={presets}
          isLoading={isOpeningTrial}
          activeClaim={trial?.claim}
        />

        {errorMsg && (
          <div
            className="my-4 border-2 border-[var(--crimson)] px-4 py-3 flex flex-wrap items-center justify-between gap-3 font-docket text-xs text-[var(--crimson)] uppercase tracking-wider"
            style={{ backgroundColor: "var(--crimson-bg)" }}
          >
            <span>COURT CLERK NOTICE: {errorMsg}</span>
            {lastAttemptedClaim && (
              <button
                type="button"
                onClick={() => handleOpenTrial(lastAttemptedClaim)}
                className="border border-[var(--crimson)] px-3 py-1 bg-[var(--paper)] text-[var(--crimson)] hover:bg-[var(--crimson)] hover:text-[var(--cream)] cursor-pointer font-bold"
              >
                RETRY DOCKET
              </button>
            )}
          </div>
        )}

        {isOpeningTrial && !trial && (
          <div className="py-16 text-center border-b border-[var(--rule)]">
            <p className="font-display text-2xl italic text-[var(--ink)]">
              Convening the Three-Column Bench...
            </p>
            <p className="font-docket text-xs uppercase tracking-widest text-[var(--ink-muted)] mt-2">
              OPENING LIVE WIRE TO THE ADVOCATE, DATA AUDITOR &amp; ECONOMIST
            </p>
          </div>
        )}

        {!isOpeningTrial && !trial && (
          <div className="py-12 border-b border-[var(--rule)] grid grid-cols-1 md:grid-cols-3 gap-6 divide-y md:divide-y-0 md:divide-x divide-[var(--rule)]">
            <div className="md:pr-6">
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)] font-bold mb-1">
                DESK NOTICE I • THE ADVOCATE
              </div>
              <p className="font-editorial text-base text-[var(--ink-muted)] leading-relaxed">
                Steelmans every viral claim to isolate its strongest empirical kernel before critique begins.
              </p>
            </div>
            <div className="pt-4 md:pt-0 md:px-6">
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--crimson)] font-bold mb-1">
                DESK NOTICE II • THE DATA AUDITOR
              </div>
              <p className="font-editorial text-base text-[var(--ink-muted)] leading-relaxed">
                Audits baselines, denominators, timeframes, and omitted variables with grounded citations.
              </p>
            </div>
            <div className="pt-4 md:pt-0 md:pl-6">
              <div className="font-docket text-[10px] uppercase tracking-widest text-[var(--forest)] font-bold mb-1">
                DESK NOTICE III • THE ECONOMIST
              </div>
              <p className="font-editorial text-base text-[var(--ink-muted)] leading-relaxed">
                Traces <span className="italic">Cui bono?</span> incentives, media rents, and second-order Cobra Effects.
              </p>
            </div>
          </div>
        )}

        {trial && (
          <>
            <ThreeColumnTrial trial={trial} />
            {trial.mutation_chronicle && trial.mutation_chronicle.length > 0 && (
              <MutationChronicle hops={trial.mutation_chronicle} />
            )}
            {trialColumnsReady && (
              <PublicGallery
                userVote={userVote}
                onSelectVote={setUserVote}
                crossExams={crossExams}
                onCrossExamine={handleCrossExamine}
                isCrossExamining={isCrossExamining}
                onRequestVerdict={handleRequestVerdict}
                isRenderingVerdict={isRenderingVerdict}
                hasVerdict={Boolean(verdict)}
              />
            )}
            {verdict && <JudicialOpinion claim={trial.claim} verdict={verdict} />}
          </>
        )}

        <footer className="pt-6 mt-6 border-t border-[var(--rule)] flex flex-wrap items-center justify-between gap-2 font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)]">
          <span>THE CLAIM COURT • SDG 16.10 PUBLIC INFORMATION INTEGRITY TRIBUNAL</span>
          <span>PRINT BROADSHEET EDITION • NO TRACKERS • PUBLIC RECORD</span>
        </footer>
      </div>
    </div>
  );
}

export default App;
