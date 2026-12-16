import React, { useState } from "react";
import { BookOpen, ExternalLink, Globe, Radio, RefreshCw, ShieldCheck } from "lucide-react";
import { VERIFIED_DIRECTORY } from "../data/credibleSources";
import { DailyHeadline, DailyHeadlinesResponse, TrialOpenResponse } from "../types";

export interface FeaturedDocketSummary {
  id: string;
  section: string;
  claim: string;
  verdictBadge: string;
  integrityScore: number;
  mechanism: string;
  instantTrial?: TrialOpenResponse;
}

export const FEATURED_DOCKETS: FeaturedDocketSummary[] = [
  {
    id: "trade-deficit",
    section: "ECONOMICS",
    claim: "A trade deficit automatically means a country is losing money and getting poorer.",
    verdictBadge: "METHODOLOGICAL / SCOPE MISMATCH",
    integrityScore: 34,
    mechanism: "Accounting Identity Confusion",
  },
  {
    id: "tax-bracket-myth",
    section: "PERSONAL FINANCE",
    claim: "Moving into a higher tax bracket can make your total after-tax take-home pay shrink.",
    verdictBadge: "EMPIRICALLY CONTRADICTED",
    integrityScore: 18,
    mechanism: "Marginal vs. Effective Rate Fallacy",
  },
  {
    id: "ai-water-grid",
    section: "TECH & AI",
    claim: "Every single AI query wastes a full bottle of water and directly strains the power grid.",
    verdictBadge: "TRUE PREMISE, DISTORTED FRAMING",
    integrityScore: 42,
    mechanism: "Per-Query vs. Aggregate Conflation",
  },
  {
    id: "ten-percent-brain",
    section: "EVERYDAY SCIENCE",
    claim: "Humans only use 10% of their brain at any given time.",
    verdictBadge: "EMPIRICALLY CONTRADICTED",
    integrityScore: 12,
    mechanism: "Neurology Myth / Misattributed Quote",
  },
  {
    id: "india-upi-cash",
    section: "INDIA POLICY",
    claim: "Record UPI digital payment volume proves physical cash usage in India has collapsed.",
    verdictBadge: "TRUE PREMISE, DISTORTED FRAMING",
    integrityScore: 39,
    mechanism: "Volume vs. Currency-in-Circulation Split",
    instantTrial: {
      docket_number: "CC-2026-IND882",
      claim: "Record UPI digital payment volume proves physical cash usage in India has collapsed.",
      demo_mode_used: true,
      cache_hit: true,
      decomposition: {
        core_assertion: "Surging UPI transaction counts mean physical cash is disappearing from India's economy.",
        claimed_metric_timeframe: "Record monthly UPI transaction volume (>14B/month).",
        hidden_assumption: "Small-ticket digital payments directly substitute for cash hoarding and high-value cash settlement.",
      },
      advocate: {
        headline_hook: "Digital Rails Reshape Retail Commerce: UPI Displaces Small-Change Cash Across Urban India",
        strongest_case:
          "Unified Payments Interface (UPI) transactions have scaled past 14 billion monthly transfers, replacing small-denomination paper notes at street vendors, transit kiosks, and neighborhood kirana stores.\n\nFor everyday retail ticket sizes under ₹500, merchant QR adoption has demonstrably reduced friction and lowered cash-handling costs for millions of micro-enterprises.",
        kernel_of_truth: "UPI has dramatically displaced small-ticket retail cash transactions across urban and semi-urban India.",
        persuasion_score: 77,
      },
      auditor: {
        misleading_mechanism: "Denominator & Stock-vs-Flow Trap",
        audit_findings: [
          "RBI annual reports show Currency in Circulation (CIC) rose in absolute terms past ₹35 lakh crore even as UPI volumes hit record highs.",
          "UPI transaction count is dominated by high-frequency micro-payments (average ticket ~₹1,500), whereas cash continues to serve as a precautionary store of value and settlement medium in rural/informal trade.",
          "Comparing growth rate of digital flow against total cash stock conflates transaction velocity with monetary-base replacement.",
        ],
        missing_variable: "RBI Currency-in-Circulation (CIC) to GDP ratio and cash-withdrawal volumes at ATMs.",
        sources: [
          {
            title: "Reserve Bank of India (RBI) Annual Report: Currency in Circulation & Payment Systems",
            url: "https://www.rbi.org.in/Scripts/AnnualReportPublications.aspx",
            is_grounded: false,
          },
          {
            title: "NPCI UPI Product Statistics: Monthly Volume & Value",
            url: "https://www.npci.org.in/what-we-do/upi/product-statistics",
            is_grounded: false,
          },
        ],
      },
      economist: {
        primary_beneficiaries: [
          "Fintech payment apps & payment-gateway platforms pitching cashless-economy narratives",
          "Policy communicators highlighting headline digital-infrastructure adoption",
          "Commercial banks seeking lower ATM-maintenance expenses",
        ],
        cui_bono_analysis:
          "Headline UPI transaction counts are an attractive metric for fintech valuations and policy branding, masking the reality that formalizing high-frequency micro-payments coexists with resilient cash demand.",
        second_order_distortion:
          "Policy Blindspot: Assuming cash has vanished can lead to premature reductions in rural ATM cash logistics, hurting cash-dependent households.",
      },
      mutation_chronicle: [
        {
          hop_number: 1,
          platform: "NPCI Monthly Statistical Bulletin",
          headline: "UPI processed 14+ billion retail transactions this month while RBI currency-in-circulation remained elevated.",
          distortion_added: "None—separates digital transaction count from total cash stock.",
        },
        {
          hop_number: 2,
          platform: "Fintech Market Newsletter",
          headline: "UPI breaks another record as India goes cashless.",
          distortion_added: "Dropped RBI Currency-in-Circulation data.",
        },
        {
          hop_number: 3,
          platform: "Viral Social Post",
          headline: "Record UPI digital payment volume proves physical cash usage in India has collapsed.",
          distortion_added: "Equated micro-payment flow velocity with total collapse of cash usage.",
        },
      ],
    },
  },
  {
    id: "geopolitics-dedollarization",
    section: "GEOPOLITICS",
    claim: "BRICS bilateral local-currency trade deals mean the US dollar has lost its global reserve dominance.",
    verdictBadge: "METHODOLOGICAL / SCOPE MISMATCH",
    integrityScore: 36,
    mechanism: "Marginal Flow vs. Stock Share",
    instantTrial: {
      docket_number: "CC-2026-GEO419",
      claim: "BRICS bilateral local-currency trade deals mean the US dollar has lost its global reserve dominance.",
      demo_mode_used: true,
      cache_hit: true,
      decomposition: {
        core_assertion: "Bilateral local-currency trade agreements have ended US dollar dominance in global reserves.",
        claimed_metric_timeframe: "Recent bilateral trade settlements vs. global FX reserve & SWIFT share.",
        hidden_assumption: "Bilateral commodity invoicing automatically scales into deep, liquid reserve-asset holdings.",
      },
      advocate: {
        headline_hook: "Sanctions Risk Accelerates Currency Diversification Across Emerging Trade Corridors",
        strongest_case:
          "Following Western financial sanctions and weaponized dollar clearing, major commodity exporters and importers have expanded local-currency settlement rails in yuan, rupees, and dirhams.\n\nAt the margin, energy and agricultural corridors between BRICS+ partners increasingly bypass USD correspondent banks, signaling a gradual structural shift toward multipolar trade invoicing.",
        kernel_of_truth: "Bilateral local-currency trade invoicing has grown in specific sanctioned or commodity corridors.",
        persuasion_score: 73,
      },
      auditor: {
        misleading_mechanism: "Marginal Flow vs. Reserve Stock",
        audit_findings: [
          "IMF COFER data shows the US dollar still accounts for ~58% of global allocated foreign-exchange reserves (down gradually from ~71% in 2000, not a sudden collapse).",
          "BIS Triennial Central Bank Survey confirms the USD remains on one side of ~88% of all global foreign-exchange transactions.",
          "SWIFT messaging data places USD global payment share near ~47%–49%, while bilateral local-currency trade often struggles with non-convertible surplus balances.",
        ],
        missing_variable: "IMF COFER reserve share (~58%), BIS FX turnover share (~88%), and capital-account convertibility constraints.",
        sources: [
          {
            title: "IMF Currency Composition of Official Foreign Exchange Reserves (COFER)",
            url: "https://data.imf.org/COFER",
            is_grounded: false,
          },
          {
            title: "Bank for International Settlements (BIS): Triennial Central Bank Survey",
            url: "https://www.bis.org/statistics/rpfx22.htm",
            is_grounded: false,
          },
        ],
      },
      economist: {
        primary_beneficiaries: [
          "Geopolitical commentators monetizing dramatic 'end-of-empire' narratives",
          "Precious-metals and crypto marketers selling dollar-collapse hedges",
          "State media outlets amplifying multipolar currency headlines",
        ],
        cui_bono_analysis:
          "Equating marginal bilateral trade deals with an imminent collapse of the dollar's reserve status generates high engagement and drives retail flows into alternative-asset newsletters.",
        second_order_distortion:
          "Portfolio Misallocation: Retail investors act on 'collapse' headlines while overlooking that deep Treasury liquidity and open capital accounts still anchor institutional reserve demand.",
      },
      mutation_chronicle: [
        {
          hop_number: 1,
          platform: "Central Bank & Trade Ministry Communiqué",
          headline: "Two nations agree to settle a portion of bilateral oil and machinery trade in local currencies.",
          distortion_added: "Scoped strictly to bilateral trade settlement.",
        },
        {
          hop_number: 2,
          platform: "Macro Commentary Blog",
          headline: "BRICS local-currency push chips away at petrodollar dominance.",
          distortion_added: "Extrapolated bilateral trade invoicing to global monetary hegemony.",
        },
        {
          hop_number: 3,
          platform: "Viral Geopolitics Thread",
          headline: "BRICS bilateral local-currency trade deals mean the US dollar has lost its global reserve dominance.",
          distortion_added: "Erased IMF COFER (~58%) and BIS FX (~88%) stock benchmarks.",
        },
      ],
    },
  },
];

interface FrontPageDocketProps {
  onSelectDocket: (docket: FeaturedDocketSummary) => void;
  onSelectHeadline: (headline: DailyHeadline) => void;
  dailyWire: DailyHeadlinesResponse | null;
  isRefreshingWire: boolean;
  onRefreshWire: () => void;
  isLoading: boolean;
}

export const FrontPageDocket: React.FC<FrontPageDocketProps> = ({
  onSelectDocket,
  onSelectHeadline,
  dailyWire,
  isRefreshingWire,
  onRefreshWire,
  isLoading,
}) => {
  const [activeTab, setActiveTab] = useState<"read" | "watch" | "factcheck">("read");
  const [wireScope, setWireScope] = useState<"ALL" | "NATIONAL" | "INTERNATIONAL">("ALL");

  const filteredOutlets = VERIFIED_DIRECTORY.filter((o) => o.category === activeTab);
  const wireHeadlines = (dailyWire?.headlines || []).filter((h) =>
    wireScope === "ALL" ? true : h.scope === wireScope
  );

  return (
    <section className="py-6 space-y-8 border-b border-[var(--rule)]">
      {/* Daily Refreshing National & International Wire Headlines */}
      <div>
        <div className="flex flex-wrap items-center justify-between gap-3 pb-2 mb-4 border-b-2 border-[var(--rule-dark)]">
          <div className="flex flex-wrap items-center gap-3">
            <h2 className="font-display text-xl sm:text-2xl font-bold text-[var(--ink)] flex items-center gap-2">
              <Globe className="w-5 h-5 text-[var(--crimson)]" />
              Today&apos;s National &amp; International Wire
            </h2>
            {dailyWire && (
              <span className="font-docket text-[10px] uppercase tracking-widest px-2 py-0.5 border border-[var(--rule-dark)] text-[var(--ink-muted)]">
                {dailyWire.date} • {dailyWire.refreshed_at}
              </span>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            {(["ALL", "NATIONAL", "INTERNATIONAL"] as const).map((scope) => (
              <button
                key={scope}
                type="button"
                onClick={() => setWireScope(scope)}
                className={`px-2.5 py-1 border font-docket text-[10px] uppercase tracking-wider font-bold cursor-pointer ${
                  wireScope === scope
                    ? "bg-[var(--ink)] text-[var(--paper)] border-[var(--ink)]"
                    : "bg-[var(--paper)] text-[var(--ink)] border-[var(--rule-dark)]"
                }`}
              >
                {scope === "ALL" ? "ALL WIRE" : scope}
              </button>
            ))}
            <button
              type="button"
              onClick={onRefreshWire}
              disabled={isRefreshingWire}
              className="px-2.5 py-1 border border-[var(--rule-dark)] bg-[var(--paper-inset)] text-[var(--ink)] hover:bg-[var(--ink)] hover:text-[var(--paper)] disabled:opacity-50 font-docket text-[10px] uppercase tracking-wider font-bold cursor-pointer inline-flex items-center gap-1"
            >
              <RefreshCw className={`w-3 h-3 ${isRefreshingWire ? "animate-spin" : ""}`} />
              {isRefreshingWire ? "REFRESHING..." : "REFRESH WIRE"}
            </button>
          </div>
        </div>

        {wireHeadlines.length === 0 ? (
          <div className="border border-[var(--rule)] bg-[var(--paper-inset)] p-4 font-docket text-xs uppercase tracking-wider text-[var(--ink-muted)]">
            {isRefreshingWire ? "FETCHING LIVE NATIONAL & INTERNATIONAL RSS WIRE..." : "WIRE DISPATCHES UNAVAILABLE — CLICK REFRESH WIRE TO RETRY."}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-0 border border-[var(--rule)] divide-y md:divide-y-0 md:divide-x divide-[var(--rule)]">
            {wireHeadlines.map((item, idx) => (
              <button
                key={item.id}
                type="button"
                disabled={isLoading}
                onClick={() => onSelectHeadline(item)}
                className={`group text-left p-3.5 bg-[var(--paper)] hover:bg-[var(--paper-inset)] hover:outline hover:outline-1 hover:outline-[var(--rule-dark)] cursor-pointer transition-colors flex flex-col justify-between gap-2.5 ${
                  idx >= 4 ? "lg:border-t lg:border-[var(--rule)]" : ""
                }`}
              >
                <div>
                  <div className="flex items-center justify-between gap-1.5 mb-1">
                    <span
                      className={`font-docket text-[9px] uppercase tracking-widest font-bold ${
                        item.scope === "NATIONAL" ? "text-[var(--forest)]" : "text-[var(--crimson)]"
                      }`}
                    >
                      {item.section}
                    </span>
                    <span className="font-docket text-[9px] uppercase tracking-wider text-[var(--ink-muted)]">
                      {item.outlet}
                    </span>
                  </div>
                  <p className="font-editorial text-sm font-semibold leading-snug text-[var(--ink)]">
                    “{item.title}”
                  </p>
                </div>
                <div className="pt-1.5 border-t border-[var(--rule)] flex items-center justify-between gap-2 font-docket text-[9px] uppercase tracking-wider">
                  <span className="text-[var(--ink-muted)] truncate">{item.published}</span>
                  <span className="font-bold text-[var(--ink)] group-hover:text-[var(--crimson)] shrink-0">
                    AUDIT STORY →
                  </span>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* NYT-Style Front-Page Featured Dockets */}
      <div>
        <div className="flex flex-wrap items-center justify-between gap-2 pb-2 mb-4 border-b-2 border-[var(--rule-dark)]">
          <div className="flex flex-wrap items-center gap-3">
            <h2 className="font-display text-xl sm:text-2xl font-bold text-[var(--ink)]">
              Front-Page Featured Dockets
            </h2>
            <span className="font-docket text-[10px] uppercase tracking-widest px-2 py-0.5 border border-[var(--forest)] text-[var(--forest)] font-bold">
              ● ACTIVE BENCH • READY
            </span>
          </div>
          <span className="font-docket text-[10px] uppercase tracking-widest text-[var(--ink-muted)]">
            INSTANT ARCHIVAL LOAD • ZERO API CALLS • CLICK ANY DOCKET TO INSPECT
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-0 border border-[var(--rule)] divide-y md:divide-y-0 md:divide-x divide-[var(--rule)]">
          {FEATURED_DOCKETS.map((item, idx) => (
            <button
              key={item.id}
              type="button"
              disabled={isLoading}
              onClick={() => onSelectDocket(item)}
              className={`group text-left p-4 bg-[var(--paper)] hover:bg-[var(--paper-inset)] hover:outline hover:outline-1 hover:outline-[var(--rule-dark)] cursor-pointer transition-colors flex flex-col justify-between gap-3 ${
                idx >= 3 ? "lg:border-t lg:border-[var(--rule)]" : ""
              }`}
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-1.5">
                  <span className="font-docket text-[10px] uppercase tracking-widest text-[var(--crimson)] font-bold">
                    {item.section}
                  </span>
                  <span className="font-docket text-[10px] uppercase tracking-wider px-1.5 py-0.5 border border-[var(--rule-dark)] text-[var(--ink)]">
                    SCORE {item.integrityScore}/100
                  </span>
                </div>
                <p className="font-editorial text-base font-semibold leading-snug text-[var(--ink)] mb-2">
                  “{item.claim}”
                </p>
              </div>

              <div className="pt-2 border-t border-[var(--rule)] space-y-1">
                <div className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink)] font-bold">
                  VERDICT: {item.verdictBadge}
                </div>
                <div className="flex items-center justify-between gap-2">
                  <span className="font-docket text-[10px] uppercase tracking-wider text-[var(--ink-muted)]">
                    MECHANISM: {item.mechanism}
                  </span>
                  <span className="font-docket text-[10px] uppercase tracking-widest font-bold text-[var(--ink)] group-hover:text-[var(--crimson)] shrink-0">
                    OPEN TRIAL →
                  </span>
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Verified Reading & Broadcast Desk */}
      <div className="border border-[var(--rule-dark)] bg-[var(--paper-inset)] p-4 sm:p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 pb-3 mb-4 border-b border-[var(--rule-dark)]">
          <div>
            <h3 className="font-display text-lg sm:text-xl font-bold text-[var(--ink)]">
              Verified Reading &amp; Broadcast Desk
            </h3>
            <p className="font-editorial italic text-sm text-[var(--ink-muted)]">
              Primary wire agencies, public broadcasters, and IFCN fact-checkers for independent cross-checking
            </p>
          </div>

          <div className="flex flex-wrap gap-1.5">
            <button
              type="button"
              onClick={() => setActiveTab("read")}
              className={`px-3 py-1.5 border font-docket text-[10px] uppercase tracking-wider font-bold cursor-pointer inline-flex items-center gap-1.5 ${
                activeTab === "read"
                  ? "bg-[var(--ink)] text-[var(--paper)] border-[var(--ink)]"
                  : "bg-[var(--paper)] text-[var(--ink)] border-[var(--rule-dark)]"
              }`}
            >
              <BookOpen className="w-3 h-3" />
              READ (WIRE &amp; POLICY)
            </button>
            <button
              type="button"
              onClick={() => setActiveTab("watch")}
              className={`px-3 py-1.5 border font-docket text-[10px] uppercase tracking-wider font-bold cursor-pointer inline-flex items-center gap-1.5 ${
                activeTab === "watch"
                  ? "bg-[var(--ink)] text-[var(--paper)] border-[var(--ink)]"
                  : "bg-[var(--paper)] text-[var(--ink)] border-[var(--rule-dark)]"
              }`}
            >
              <Radio className="w-3 h-3" />
              WATCH (BROADCAST)
            </button>
            <button
              type="button"
              onClick={() => setActiveTab("factcheck")}
              className={`px-3 py-1.5 border font-docket text-[10px] uppercase tracking-wider font-bold cursor-pointer inline-flex items-center gap-1.5 ${
                activeTab === "factcheck"
                  ? "bg-[var(--ink)] text-[var(--paper)] border-[var(--ink)]"
                  : "bg-[var(--paper)] text-[var(--ink)] border-[var(--rule-dark)]"
              }`}
            >
              <ShieldCheck className="w-3 h-3" />
              FACT-CHECK &amp; BIAS TOOLS
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {filteredOutlets.map((outlet) => (
            <a
              key={outlet.domain}
              href={outlet.url}
              target="_blank"
              rel="noopener noreferrer"
              className="border border-[var(--rule)] bg-[var(--paper)] p-3 hover:border-[var(--rule-dark)] transition-colors flex flex-col justify-between gap-2"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="font-display text-base font-bold text-[var(--ink)]">
                    {outlet.name}
                  </span>
                  <ExternalLink className="w-3.5 h-3.5 text-[var(--ink-muted)] shrink-0" />
                </div>
                <p className="font-editorial text-sm text-[var(--ink-muted)] leading-snug">
                  {outlet.description}
                </p>
              </div>
              <div className="font-docket text-[10px] uppercase tracking-wider text-[var(--forest)] font-bold pt-1 border-t border-[var(--rule)]">
                {outlet.tier} • {outlet.domain}
              </div>
            </a>
          ))}
        </div>
      </div>
    </section>
  );
};
