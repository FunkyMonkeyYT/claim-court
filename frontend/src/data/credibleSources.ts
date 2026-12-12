export type SourceTier =
  | "Primary Wire Agency"
  | "Public Broadcaster"
  | "Economic/Policy Desk"
  | "IFCN Fact-Checker"
  | "Bias & Reliability Index";

export interface DomainProvenance {
  domain: string;
  name: string;
  tier: SourceTier;
  note: string;
}

export interface DirectoryOutlet {
  name: string;
  domain: string;
  url: string;
  category: "read" | "watch" | "factcheck";
  tier: SourceTier;
  description: string;
}

export const DOMAIN_PROVENANCE: DomainProvenance[] = [
  {
    domain: "reuters.com",
    name: "Reuters",
    tier: "Primary Wire Agency",
    note: "Primary Wire Service • Multi-sourced global reporting with strict corrections policy.",
  },
  {
    domain: "apnews.com",
    name: "Associated Press",
    tier: "Primary Wire Agency",
    note: "Primary Wire Service • Independent non-profit news cooperative and primary fact-check desk.",
  },
  {
    domain: "bbc.com",
    name: "BBC News",
    tier: "Public Broadcaster",
    note: "Public Broadcaster • Charter-mandated impartiality and BBC Verify forensic reporting.",
  },
  {
    domain: "bbc.co.uk",
    name: "BBC News (UK)",
    tier: "Public Broadcaster",
    note: "Public Broadcaster • Charter-mandated impartiality and BBC Verify forensic reporting.",
  },
  {
    domain: "pbs.org",
    name: "PBS NewsHour",
    tier: "Public Broadcaster",
    note: "Public Broadcaster • Long-form U.S. public-interest journalism with minimal sensationalism.",
  },
  {
    domain: "dw.com",
    name: "Deutsche Welle (DW)",
    tier: "Public Broadcaster",
    note: "Public Broadcaster • International public broadcaster with dedicated fact-checking unit.",
  },
  {
    domain: "ft.com",
    name: "Financial Times",
    tier: "Economic/Policy Desk",
    note: "Economic/Policy Desk • Rigorous macroeconomics, markets, and corporate filings coverage.",
  },
  {
    domain: "economist.com",
    name: "The Economist",
    tier: "Economic/Policy Desk",
    note: "Economic/Policy Desk • Data-driven policy, trade, and institutional incentive analysis.",
  },
  {
    domain: "thehindu.com",
    name: "The Hindu",
    tier: "Economic/Policy Desk",
    note: "Economic/Policy Desk • Newspaper of record in India for policy, courts, and data journalism.",
  },
  {
    domain: "indianexpress.com",
    name: "The Indian Express",
    tier: "Economic/Policy Desk",
    note: "Economic/Policy Desk • Investigative reporting and 'Explained' policy breakdowns.",
  },
  {
    domain: "altnews.in",
    name: "Alt News",
    tier: "IFCN Fact-Checker",
    note: "IFCN Fact-Checker • Forensic verification of viral social claims and manipulated media in India.",
  },
  {
    domain: "boomlive.in",
    name: "BOOM",
    tier: "IFCN Fact-Checker",
    note: "IFCN Fact-Checker • Cross-platform misinformation debunking and primary-source tracing.",
  },
  {
    domain: "factcheck.org",
    name: "FactCheck.org",
    tier: "IFCN Fact-Checker",
    note: "IFCN Fact-Checker • Non-partisan project of the Annenberg Public Policy Center.",
  },
  {
    domain: "fullfact.org",
    name: "Full Fact",
    tier: "IFCN Fact-Checker",
    note: "IFCN Fact-Checker • Independent UK charity auditing public statistics and policy claims.",
  },
];

export const VERIFIED_DIRECTORY: DirectoryOutlet[] = [
  // Read (Wire & Policy)
  {
    name: "Reuters",
    domain: "reuters.com",
    url: "https://www.reuters.com",
    category: "read",
    tier: "Primary Wire Agency",
    description: "Global wire standard for breaking economic data, markets, and primary-source dispatches.",
  },
  {
    name: "Associated Press (AP)",
    domain: "apnews.com",
    url: "https://apnews.com",
    category: "read",
    tier: "Primary Wire Agency",
    description: "Non-profit news cooperative known for straight-news reporting and election/policy verification.",
  },
  {
    name: "Financial Times",
    domain: "ft.com",
    url: "https://www.ft.com",
    category: "read",
    tier: "Economic/Policy Desk",
    description: "Deep macroeconomic, central-bank, and sovereign-debt reporting grounded in primary filings.",
  },
  {
    name: "The Economist",
    domain: "economist.com",
    url: "https://www.economist.com",
    category: "read",
    tier: "Economic/Policy Desk",
    description: "Comparative policy, trade, and second-order incentive analysis across global markets.",
  },
  {
    name: "The Hindu",
    domain: "thehindu.com",
    url: "https://www.thehindu.com",
    category: "read",
    tier: "Economic/Policy Desk",
    description: "Indian newspaper of record with strong parliamentary, judicial, and statistical coverage.",
  },
  {
    name: "The Indian Express",
    domain: "indianexpress.com",
    url: "https://indianexpress.com",
    category: "read",
    tier: "Economic/Policy Desk",
    description: "Investigative reporting and clear 'Explained' briefs on Indian regulation and macro policy.",
  },
  // Watch (Broadcast)
  {
    name: "BBC News / BBC Verify",
    domain: "bbc.com",
    url: "https://www.bbc.com/news",
    category: "watch",
    tier: "Public Broadcaster",
    description: "Charter-backed public broadcaster with forensic open-source intelligence via BBC Verify.",
  },
  {
    name: "PBS NewsHour",
    domain: "pbs.org",
    url: "https://www.pbs.org/newshour/",
    category: "watch",
    tier: "Public Broadcaster",
    description: "Measured, long-form broadcast interviews and policy context without partisan shouting.",
  },
  {
    name: "DW News",
    domain: "dw.com",
    url: "https://www.dw.com/en/",
    category: "watch",
    tier: "Public Broadcaster",
    description: "European international broadcaster featuring dedicated Fact Check and global economics desks.",
  },
  // Fact-Check & Bias Rating Tools
  {
    name: "Alt News",
    domain: "altnews.in",
    url: "https://www.altnews.in",
    category: "factcheck",
    tier: "IFCN Fact-Checker",
    description: "IFCN-certified Indian fact-checker specializing in reverse-image and viral video forensics.",
  },
  {
    name: "BOOM",
    domain: "boomlive.in",
    url: "https://www.boomlive.in",
    category: "factcheck",
    tier: "IFCN Fact-Checker",
    description: "IFCN-certified desk tracing WhatsApp, X, and statistical misinformation to primary sources.",
  },
  {
    name: "FactCheck.org",
    domain: "factcheck.org",
    url: "https://www.factcheck.org",
    category: "factcheck",
    tier: "IFCN Fact-Checker",
    description: "Non-partisan Annenberg Public Policy Center monitor auditing U.S. fiscal and scientific claims.",
  },
  {
    name: "Full Fact",
    domain: "fullfact.org",
    url: "https://fullfact.org",
    category: "factcheck",
    tier: "IFCN Fact-Checker",
    description: "Independent UK charity checking parliamentary statements and official statistical releases.",
  },
  {
    name: "Ad Fontes Media",
    domain: "adfontesmedia.com",
    url: "https://adfontesmedia.com/interactive-media-bias-chart/",
    category: "factcheck",
    tier: "Bias & Reliability Index",
    description: "Methodology-driven Media Bias Chart scoring outlets on factual reliability and partisan skew.",
  },
  {
    name: "AllSides",
    domain: "allsides.com",
    url: "https://www.allsides.com/media-bias/media-bias-ratings",
    category: "factcheck",
    tier: "Bias & Reliability Index",
    description: "Multi-perspective news aggregator and blind-survey media bias rating directory.",
  },
];

const URL_REGEX = /https?:\/\/[^\s<>\"'\]\)]+/i;

export interface ProvenanceLookupResult {
  url: string;
  hostname: string;
  entry: DomainProvenance | null;
}

export function lookupDomainProvenance(rawInput: string): ProvenanceLookupResult | null {
  const match = rawInput.match(URL_REGEX);
  if (!match) return null;

  const cleanUrl = match[0].replace(/[.,;:]+$/, "");
  try {
    const parsed = new URL(cleanUrl);
    const hostname = parsed.hostname.toLowerCase().replace(/^www\./, "");
    const entry =
      DOMAIN_PROVENANCE.find(
        (d) => hostname === d.domain || hostname.endsWith(`.${d.domain}`)
      ) || null;
    return { url: cleanUrl, hostname, entry };
  } catch {
    return null;
  }
}

const STOPWORDS = new Set([
  "the", "and", "for", "that", "this", "with", "from", "into", "about", "your",
  "only", "just", "more", "than", "when", "what", "which", "will", "would",
  "could", "should", "have", "been", "being", "their", "there", "these", "those",
  "automatically", "means", "proving", "directly", "single", "every", "given",
  "source", "headline", "summary", "article", "excerpt", "post", "claim",
]);

export function extractClaimKeywords(claimText: string): string {
  const words = claimText
    .replace(/https?:\/\/\S+/gi, " ")
    .replace(/[^\w\s₹$%.-]/g, " ")
    .split(/\s+/)
    .map((w) => w.trim())
    .filter((w) => w.length >= 3 && !STOPWORDS.has(w.toLowerCase()));

  const unique: string[] = [];
  const seen = new Set<string>();
  for (const w of words) {
    const low = w.toLowerCase();
    if (!seen.has(low)) {
      seen.add(low);
      unique.push(w);
    }
    if (unique.length >= 6) break;
  }
  return unique.join(" ") || claimText.slice(0, 60);
}

export interface VerifySearchLink {
  outlet: string;
  tier: string;
  searchUrl: string;
}

export function buildVerifySearchLinks(claimText: string): VerifySearchLink[] {
  const q = encodeURIComponent(extractClaimKeywords(claimText));
  return [
    {
      outlet: "Reuters",
      tier: "Primary Wire",
      searchUrl: `https://www.reuters.com/site-search/?query=${q}`,
    },
    {
      outlet: "AP News",
      tier: "Primary Wire",
      searchUrl: `https://apnews.com/search?q=${q}`,
    },
    {
      outlet: "BBC News",
      tier: "Public Broadcaster",
      searchUrl: `https://www.bbc.co.uk/search?q=${q}`,
    },
    {
      outlet: "Financial Times",
      tier: "Economic Desk",
      searchUrl: `https://www.ft.com/search?q=${q}`,
    },
    {
      outlet: "The Hindu",
      tier: "Policy Desk",
      searchUrl: `https://www.thehindu.com/search/?q=${q}`,
    },
    {
      outlet: "Alt News / BOOM",
      tier: "IFCN Fact-Check",
      searchUrl: `https://www.google.com/search?q=site:altnews.in+OR+site:boomlive.in+${q}`,
    },
  ];
}
