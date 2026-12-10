from typing import Dict, List
import hashlib
from models import (
    AdvocateOutput,
    AuditorOutput,
    ClaimDecomposition,
    EconomistOutput,
    MutationHop,
    SourceCitation,
    TrialOpenResponse,
    VerdictOutput,
)

PRESET_CLAIMS: List[Dict[str, str]] = [
    {
        "id": "trade-deficit",
        "kicker": "BRIEF I • MACROECONOMICS",
        "claim": "A trade deficit automatically means a country is losing money and getting poorer.",
        "tag": "BALANCE OF PAYMENTS / CAPITAL FLOWS",
    },
    {
        "id": "tax-bracket-myth",
        "kicker": "BRIEF II • PERSONAL FINANCE",
        "claim": "Moving into a higher tax bracket can make your total after-tax take-home pay shrink.",
        "tag": "MARGINAL VS. EFFECTIVE RATE",
    },
    {
        "id": "ai-water-grid",
        "kicker": "BRIEF III • TECH & AI",
        "claim": "Every single AI query wastes a full bottle of water and directly strains the power grid.",
        "tag": "PER-QUERY VS. AGGREGATE SCALE",
    },
    {
        "id": "ten-percent-brain",
        "kicker": "BRIEF IV • EVERYDAY SCIENCE",
        "claim": "Humans only use 10% of their brain at any given time.",
        "tag": "NEUROLOGY MYTH / FUNCTIONAL MAPPING",
    },
]


def _docket_for_claim(claim: str) -> str:
    digest = hashlib.sha256(claim.strip().lower().encode("utf-8")).hexdigest()[:6].upper()
    return f"CC-2026-{digest}"


PRESET_TRIALS: Dict[str, TrialOpenResponse] = {
    PRESET_CLAIMS[0]["claim"].lower(): TrialOpenResponse(
        docket_number=_docket_for_claim(PRESET_CLAIMS[0]["claim"]),
        claim=PRESET_CLAIMS[0]["claim"],
        demo_mode_used=True,
        cache_hit=True,
        decomposition=ClaimDecomposition(
            core_assertion="Running a goods trade deficit necessarily drains national wealth and makes a country poorer.",
            claimed_metric_timeframe="Trade balance (Exports minus Imports) equated to net national profit/loss.",
            hidden_assumption="Capital account inflows, domestic investment returns, and consumer surplus from cheaper imports are zero.",
        ),
        advocate=AdvocateOutput(
            headline_hook="When Imports Outpace Exports: Why Persistent Trade Deficits Raise Strategic and Industrial Alarms",
            strongest_case=(
                "In an accounting sense, net exports (X - M) enter directly into the expenditure formula for GDP. "
                "When a country runs a chronic trade deficit, domestic demand is flowing toward foreign producers rather "
                "than local factories, which can hollow out regional manufacturing clusters and leave supply chains vulnerable.\n\n"
                "Moreover, financing an ongoing current-account deficit requires selling domestic assets—such as sovereign bonds, "
                "real estate, or equity stakes—to foreign creditors, transferring future interest and dividend streams abroad."
            ),
            kernel_of_truth=(
                "Sustained trade deficits must be balanced by capital inflows or foreign borrowing, and rapid import surges "
                "can dislocate specific local manufacturing sectors."
            ),
            persuasion_score=74,
        ),
        auditor=AuditorOutput(
            misleading_mechanism="Accounting Identity Confusion",
            audit_findings=[
                "A trade deficit is not a corporate profit-and-loss statement: the U.S. has run a goods trade deficit every year since 1976 while real GDP per capita more than doubled.",
                "By balance-of-payments identity, a current-account deficit equals a capital-account surplus—meaning foreign investors are deploying capital into domestic productive assets.",
                "Imports include intermediate capital goods and lower-cost consumer inputs that raise real household purchasing power and domestic firm productivity.",
            ],
            missing_variable="Capital-account investment inflows, domestic productivity growth, and consumer-surplus gains from lower import prices.",
            sources=[
                SourceCitation(
                    title="IMF Balance of Payments Manual (BPM6): Current Account vs. Capital Account",
                    url="https://www.imf.org/external/pubs/ft/bop/2007/bopman6.htm",
                ),
                SourceCitation(
                    title="Federal Reserve Bank of St. Louis: Trade Deficits and Economic Growth",
                    url="https://www.stlouisfed.org/publications/regional-economist",
                ),
            ],
        ),
        economist=EconomistOutput(
            primary_beneficiaries=[
                "Protected domestic industries lobbying for broad import tariffs",
                "Political campaigns framing complex global supply chains as zero-sum scoreboards",
                "Mercantilist commentators conflating household budgets with national accounts",
            ],
            cui_bono_analysis=(
                "Framing a trade deficit as 'losing money' leverages intuitive household-budget metaphors to build public "
                "support for tariffs and import quotas. Those barriers shield incumbent domestic producers from price "
                "competition while quietly passing higher costs onto downstream manufacturers and retail consumers."
            ),
            second_order_distortion=(
                "Retaliatory Tariff Spiral: Treating bilateral trade deficits as losses invites retaliatory tariffs that "
                "raise input costs for domestic exporters and shrink total trade volume."
            ),
        ),
        mutation_chronicle=[
            MutationHop(
                hop_number=1,
                platform="Central Bank Balance of Payments Release",
                headline="Quarterly goods trade deficit widened by $12B alongside $18B in net foreign direct and portfolio investment inflows.",
                distortion_added="None—reports both sides of the balance-of-payments ledger.",
            ),
            MutationHop(
                hop_number=2,
                platform="Political Commentary Wire",
                headline="Trade gap hits $12B as foreign goods flood domestic market.",
                distortion_added="Omitted the offsetting capital-account inflows and intermediate-input benefits.",
            ),
            MutationHop(
                hop_number=3,
                platform="Viral Social Post",
                headline="A trade deficit automatically means a country is losing money and getting poorer.",
                distortion_added="Equated an accounting identity with net national impoverishment.",
            ),
        ],
    ),
    PRESET_CLAIMS[1]["claim"].lower(): TrialOpenResponse(
        docket_number=_docket_for_claim(PRESET_CLAIMS[1]["claim"]),
        claim=PRESET_CLAIMS[1]["claim"],
        demo_mode_used=True,
        cache_hit=True,
        decomposition=ClaimDecomposition(
            core_assertion="Earning enough to enter a higher tax bracket can reduce total net after-tax income.",
            claimed_metric_timeframe="Total take-home pay before vs. after crossing a statutory tax bracket threshold.",
            hidden_assumption="The higher tax rate applies retroactively to all prior income rather than only the marginal slice above the threshold.",
        ),
        advocate=AdvocateOutput(
            headline_hook="Why Workers Fear the Next Bracket: Benefit Cliffs and Surcharges Complicate Simple Tax Math",
            strongest_case=(
                "While pure progressive income-tax brackets only tax marginal dollars, workers often experience real-world "
                "'effective marginal tax rates' above 100% when crossing income thresholds triggers abrupt phase-outs of "
                "means-tested benefits, childcare subsidies, or healthcare credits.\n\n"
                "In those specific welfare-cliff zones—or when a lump-sum surcharge kicks in at a rigid cliff—earning an "
                "extra $1,000 in gross pay can genuinely leave a household with less net disposable cash after taxes and lost transfers."
            ),
            kernel_of_truth=(
                "Abrupt phase-outs of means-tested benefits or tax-credit cliffs can occasionally create net income dips "
                "near specific eligibility thresholds."
            ),
            persuasion_score=68,
        ),
        auditor=AuditorOutput(
            misleading_mechanism="Marginal vs. Effective Rate Fallacy",
            audit_findings=[
                "In progressive income-tax systems (US, UK, EU, India, Canada), a higher bracket rate applies ONLY to the portion of income above the bracket floor—never to prior dollars.",
                "Example: If $50,000–$100,000 is taxed at 22% and >$100,000 at 24%, earning $101,000 taxes only the extra $1,000 at 24% ($240), leaving $760 more take-home pay.",
                "Paycheck withholding spikes on a single bonus check are often mistaken for permanent bracket losses, even though excess withholding is refunded at filing.",
            ],
            missing_variable="Marginal bracket slice definition vs. average effective tax rate, and temporary payroll withholding vs. annual tax liability.",
            sources=[
                SourceCitation(
                    title="IRS Tax Brackets & Marginal Tax Rates Explained",
                    url="https://www.irs.gov/filing/federal-income-tax-rates-and-brackets",
                ),
                SourceCitation(
                    title="Tax Foundation: Marginal vs. Effective Income Tax Rates",
                    url="https://taxfoundation.org/taxedu/glossary/marginal-tax-rate/",
                ),
            ],
        ),
        economist=EconomistOutput(
            primary_beneficiaries=[
                "Viral personal-finance accounts monetizing tax anxiety and outrage",
                "Anti-tax advocacy campaigns framing progressive rates as punitive traps",
                "Paid tax-prep platforms selling bracket-avoidance consultations",
            ],
            cui_bono_analysis=(
                "Convincing wage earners that a raise could shrink their paycheck drives engagement on social feeds and "
                "fuels broad political opposition to higher top marginal brackets—even among households far below those tiers."
            ),
            second_order_distortion=(
                "Labor Supply Distortion: Workers turn down overtime, bonuses, or promotions out of fear of crossing a "
                "tax bracket, forfeiting real net income."
            ),
        ),
        mutation_chronicle=[
            MutationHop(
                hop_number=1,
                platform="Statutory Tax Schedule",
                headline="Income above $100,000 is taxed at a 24% marginal rate; income below remains taxed at 10%–22%.",
                distortion_added="None—explicitly scopes the higher rate to marginal income above the threshold.",
            ),
            MutationHop(
                hop_number=2,
                platform="Payroll Watercooler Advice",
                headline="Careful taking that overtime—it'll bump you into the 24% bracket and shrink your paycheck.",
                distortion_added="Confused temporary bonus withholding with permanent marginal tax math.",
            ),
            MutationHop(
                hop_number=3,
                platform="Viral Finance Reel",
                headline="Moving into a higher tax bracket can make your total after-tax take-home pay shrink.",
                distortion_added="Stated a mathematical impossibility for standard progressive income brackets as a general rule.",
            ),
        ],
    ),
    PRESET_CLAIMS[2]["claim"].lower(): TrialOpenResponse(
        docket_number=_docket_for_claim(PRESET_CLAIMS[2]["claim"]),
        claim=PRESET_CLAIMS[2]["claim"],
        demo_mode_used=True,
        cache_hit=True,
        decomposition=ClaimDecomposition(
            core_assertion="Each individual AI prompt consumes a full bottle of water and directly strains the electrical grid.",
            claimed_metric_timeframe="Per-query water (~500 mL) and power impact vs. aggregate data-center load.",
            hidden_assumption="A session-level estimate (20–50 queries) or worst-case training figure equals every single prompt's marginal footprint.",
        ),
        advocate=AdvocateOutput(
            headline_hook="Invisible Infrastructure: Why Millions of AI Prompts Add Up to Real Water and Grid Pressures",
            strongest_case=(
                "While a single text prompt is small in isolation, generative AI operates at massive daily query volumes "
                "concentrated in specific hyperscale data-center corridors. Evaporative cooling towers in arid regions draw "
                "substantial municipal water during summer peaks, and utilities in Northern Virginia and Dublin have "
                "flagged data-center load growth as a primary driver of new transmission upgrades.\n\n"
                "Highlighting per-query resource use makes an abstract cloud service tangible to everyday users."
            ),
            kernel_of_truth=(
                "Aggregate AI data-center expansion creates localized electricity-grid and cooling-water demand in "
                "concentrated regions."
            ),
            persuasion_score=76,
        ),
        auditor=AuditorOutput(
            misleading_mechanism="Per-Query vs. Aggregate Conflation",
            audit_findings=[
                "The viral 'one 500 mL bottle of water' figure comes from a 2023 UC Riverside study estimating consumption for a 10–50 prompt conversation (about 10–50 mL per query), not a single query.",
                "Modern inference on optimized flash/small models uses ~0.3–1.0 Wh per text query—comparable to running a 10W LED bulb for 2–6 minutes, not straining the grid per prompt.",
                "Total global data centers account for ~1.5% of world electricity demand; localized grid strain comes from clustered hyperscale campuses and model training runs, not individual prompts.",
            ],
            missing_variable="Per-query vs. multi-turn conversation denominator, model size (flash vs. frontier), and closed-loop vs. evaporative cooling.",
            sources=[
                SourceCitation(
                    title="IEA Electricity 2024: Data Centres and AI Energy Demand",
                    url="https://www.iea.org/reports/electricity-2024",
                ),
                SourceCitation(
                    title="Making AI Less 'Thirsty': Uncovering and Addressing the Secret Water Footprint of AI Models",
                    url="https://arxiv.org/abs/2304.03271",
                ),
            ],
        ),
        economist=EconomistOutput(
            primary_beneficiaries=[
                "Viral clickbait publishers framing everyday tech habits as moral emergencies",
                "Incumbent SaaS competitors seeking regulatory friction on AI startups",
                "Attention-driven commentators substituting individual guilt for grid-policy reform",
            ],
            cui_bono_analysis=(
                "Inflating the per-query footprint by 20x–50x turns a nuanced infrastructure planning challenge (clean baseload "
                "and closed-loop cooling) into a viral moral panic aimed at individual users."
            ),
            second_order_distortion=(
                "Misplaced Policy Focus: Focusing on individual prompt abstinence rather than utility interconnection queues, "
                "closed-loop cooling mandates, and clean-energy PPAs delays actual grid decarbonization."
            ),
        ),
        mutation_chronicle=[
            MutationHop(
                hop_number=1,
                platform="Academic Preprint (Li et al., 2023)",
                headline="A conversation of 10–50 GPT-3 queries may consume roughly 500 mL of water depending on data-center cooling.",
                distortion_added="None—explicitly scoped to a 10–50 query session on older hardware.",
            ),
            MutationHop(
                hop_number=2,
                platform="Tech News Summary",
                headline="Chatting with AI drinks up a bottle of water and spikes data-center power.",
                distortion_added="Blurred session-level water usage and regional grid growth.",
            ),
            MutationHop(
                hop_number=3,
                platform="Viral Social Post",
                headline="Every single AI query wastes a full bottle of water and directly strains the power grid.",
                distortion_added="Multiplied the per-query footprint by 10x–50x and attributed grid strain to single prompts.",
            ),
        ],
    ),
    PRESET_CLAIMS[3]["claim"].lower(): TrialOpenResponse(
        docket_number=_docket_for_claim(PRESET_CLAIMS[3]["claim"]),
        claim=PRESET_CLAIMS[3]["claim"],
        demo_mode_used=True,
        cache_hit=True,
        decomposition=ClaimDecomposition(
            core_assertion="90% of the human brain sits idle or unused at any given moment.",
            claimed_metric_timeframe="10% active brain utilization at any given time.",
            hidden_assumption="Functional brain imaging shows 90% of regions are dormant rather than dynamically active across tasks.",
        ),
        advocate=AdvocateOutput(
            headline_hook="Untapped Cognitive Potential: Why a Century-Old Metaphor Still Captivates Self-Help Culture",
            strongest_case=(
                "While literal neuroanatomy contradicts the 10% figure, the phrase persists as a metaphor for untapped "
                "cognitive reserve and neuroplasticity. At any single millisecond, not every neuron fires simultaneously—"
                "which would actually cause a seizure—and humans routinely operate far below their trained skill ceiling "
                "in memory, focus, and deliberate practice."
            ),
            kernel_of_truth=(
                "Sparse neural coding means only a subset of neurons fire at full spike rate simultaneously, and humans "
                "can improve cognitive skills through training."
            ),
            persuasion_score=54,
        ),
        auditor=AuditorOutput(
            misleading_mechanism="Neurology Myth / Misattributed Quote",
            audit_findings=[
                "fMRI and PET scans show that virtually 100% of the brain is active over the course of a normal day, with even sleep showing widespread cortical and brainstem activity.",
                "Evolutionary biology rules out carrying 90% dead weight: the brain is ~2% of body mass yet consumes ~20% of resting metabolic energy.",
                "Damage to almost any small brain region causes measurable sensory, motor, or cognitive deficits—impossible if 90% were unused.",
            ],
            missing_variable="Whole-day functional MRI activation maps vs. instantaneous sparse neural firing.",
            sources=[
                SourceCitation(
                    title="Association for Psychological Science: Do We Really Use Only 10% of Our Brains?",
                    url="https://www.psychologicalscience.org/uncategorized/myth-we-only-use-10-of-our-brains.html",
                ),
                SourceCitation(
                    title="Scientific American: Do People Only Use 10 Percent of Their Brains?",
                    url="https://www.scientificamerican.com/article/do-people-only-use-10-percent-of-their-brains/",
                ),
            ],
        ),
        economist=EconomistOutput(
            primary_beneficiaries=[
                "Self-help authors and 'brain-training' apps selling cognitive-unlocking subscriptions",
                "Nootropic supplement marketers promising to activate 'dormant' brain capacity",
                "Pop-sci entertainment franchises using the trope as a plot device",
            ],
            cui_bono_analysis=(
                "The 10% myth is commercially lucrative: if consumers believe 90% of their brain is locked behind a switch, "
                "they are far more likely to buy nootropics, memory courses, and productivity subscriptions."
            ),
            second_order_distortion=(
                "Pseudoscience Consumption: Consumers spend money on unproven cognitive supplements instead of evidence-based "
                "habits like sleep, aerobic exercise, and deliberate practice."
            ),
        ),
        mutation_chronicle=[
            MutationHop(
                hop_number=1,
                platform="Early 1900s Psychology Essays (William James)",
                headline="Humans make use of only a small part of their possible mental and physical resources.",
                distortion_added="A figurative remark about unrealized human potential.",
            ),
            MutationHop(
                hop_number=2,
                platform="1936 Dale Carnegie Preface",
                headline="Professor William James used to say that the average person develops only 10% of their latent mental ability.",
                distortion_added="Converted a qualitative metaphor into a specific '10%' figure.",
            ),
            MutationHop(
                hop_number=3,
                platform="Pop-Culture & Supplement Ads",
                headline="Humans only use 10% of their brain at any given time.",
                distortion_added="Mutated 'mental potential' into literal anatomical brain inactivity.",
            ),
        ],
    ),
}


def get_demo_trial(claim: str) -> TrialOpenResponse:
    key = claim.strip().lower()
    if key in PRESET_TRIALS:
        return PRESET_TRIALS[key]

    # Deterministic, realistic fallback for any custom user claim in DEMO_MODE
    docket = _docket_for_claim(claim)
    return TrialOpenResponse(
        docket_number=docket,
        claim=claim,
        demo_mode_used=True,
        cache_hit=False,
        decomposition=ClaimDecomposition(
            core_assertion=claim[:140],
            claimed_metric_timeframe="Unspecified baseline & time window.",
            hidden_assumption="First-order correlation holds without confounding variables.",
        ),
        advocate=AdvocateOutput(
            headline_hook=f"The Case for the Claim: Reading the Signal Inside '{claim[:72]}'",
            strongest_case=(
                f"Taken on its strongest empirical footing, the assertion — \"{claim}\" — highlights a directional relationship "
                "that policymakers and the public routinely observe in headline indicators. Proponents point to first-order "
                "correlations and visible institutional bottlenecks that appear to validate the core intuition.\n\n"
                "When stripped of rhetorical exaggeration, the claim serves as a shorthand warning about resource allocation, "
                "cost pass-through, or behavioral responsiveness under real-world constraints."
            ),
            kernel_of_truth="The claim captures a real directional signal or localized mechanism, even if its magnitude or scope is overstated.",
            persuasion_score=71,
        ),
        auditor=AuditorOutput(
            misleading_mechanism="Denominator & Baseline Omission",
            audit_findings=[
                "Headline phrasing omits the exact baseline period, geographic boundary, or denominator needed to verify the claimed magnitude.",
                "First-order correlation is presented without controlling for confounding macro, seasonal, or regulatory variables.",
                "Distributional variance is hidden behind a single aggregate figure, masking divergent outcomes across subgroups.",
            ],
            missing_variable="Control-group counterfactual, inflation/population-adjusted denominator, and explicit time-window bounds.",
            sources=[
                SourceCitation(
                    title="SDG 16.10 Public Information & Statistical Integrity Guidelines (UNESCO / UNSD)",
                    url="https://unstats.un.org/sdgs/metadata/",
                ),
                SourceCitation(
                    title="OECD Guidelines on Communicating Statistical Uncertainty and Baselines",
                    url="https://www.oecd.org/en/topics/sub-issues/statistical-literacy.html",
                ),
            ],
        ),
        economist=EconomistOutput(
            primary_beneficiaries=[
                "Attention-economy publishers optimizing for certainty over nuance",
                "Policy advocates seeking rapid narrative leverage without caveats",
                "Commercial or institutional actors shielded by omitted counterfactuals",
            ],
            cui_bono_analysis=(
                "Simple, unqualified causal claims travel faster across algorithmic feeds than hedged empirical findings. "
                "Actors who benefit from immediate public urgency—whether to pass a policy, sell a product, or win an argument—"
                "face strong incentives to strip away denominators and confidence intervals."
            ),
            second_order_distortion=(
                "Goodhart / Cobra Distortion: Optimizing public policy around an uncontextualized headline metric induces actors "
                "to game the visible indicator while shifting costs onto unmeasured margins."
            ),
        ),
        mutation_chronicle=[
            MutationHop(
                hop_number=1,
                platform="Primary Technical / Statistical Note",
                headline="Conditional finding reports a bounded directional effect under specific baseline assumptions.",
                distortion_added="Includes sample boundaries, confidence intervals, and confounding caveats.",
            ),
            MutationHop(
                hop_number=2,
                platform="Secondary Commentary / Wire",
                headline="New figures show dramatic shift tied to single headline driver.",
                distortion_added="Drops confidence intervals and secondary drivers to fit a punchy deck.",
            ),
            MutationHop(
                hop_number=3,
                platform="Viral Social Feed",
                headline=claim,
                distortion_added="Presents conditional or localized observation as an unqualified universal rule.",
            ),
        ],
    )


def get_demo_cross_exam(target_agent: str, question: str, claim: str) -> str:
    q_lower = question.lower()
    if target_agent == "advocate":
        return (
            f"Counsel notes the gallery's question regarding '{question[:80]}'. Even if we grant the Auditor's denominator "
            f"caveats, the underlying policy urgency remains: waiting for perfect counterfactuals often paralyzes action, "
            f"whereas the directional signal in '{claim[:60]}...' captures a real pressure felt on the ground."
        )
    if target_agent == "auditor":
        return (
            f"In response to '{question[:80]}': the audit record requires isolating the denominator and time window. "
            f"Unless the primary dataset controls for confounding macro shocks and reports both gross and net figures, "
            f"the headline magnitude cannot be verified as a standalone causal fact."
        )
    return (
        f"Addressing '{question[:80]}': from an incentive standpoint, ask who bears the unpriced externality. "
        f"Whenever a claim compresses a multi-variable system into a single slogan, the resulting policy or market "
        f"response routinely creates unintended substitution effects along the unmeasured margin."
    )


def get_demo_verdict(
    claim: str,
    user_vote: str,
    auditor_mechanism: str,
    docket_number: str,
) -> VerdictOutput:
    key = claim.strip().lower()
    if key == PRESET_CLAIMS[0]["claim"].lower():
        score = 34
        classification = "METHODOLOGICAL / SCOPE MISMATCH"
        ruling = (
            "The Court finds that equating a goods trade deficit with 'losing money' misreads the balance-of-payments ledger. "
            "(a) Credible national-accounts benchmarks show a current-account deficit is offset by capital-account investment inflows "
            "and consumer gains from lower-cost imports. (b) Conflicting narratives arise because bilateral trade balances omit services, "
            "capital returns, and intermediate productivity inputs. (c) Inspecting net national wealth and real GDP per capita settles the claim."
        )
        corrected = "A trade deficit reflects net goods imports offset by foreign capital inflows, not an automatic loss of national wealth."
    elif key == PRESET_CLAIMS[1]["claim"].lower():
        score = 18
        classification = "EMPIRICALLY CONTRADICTED"
        ruling = (
            "The Court rules that under standard progressive income-tax brackets, entering a higher bracket cannot shrink total take-home pay. "
            "(a) Statutory tax schedules apply higher marginal rates strictly to income above the bracket threshold, leaving prior dollars untouched. "
            "(b) Confusion stems from temporary bonus withholding or rare means-tested benefit cliffs rather than marginal tax math. "
            "(c) Comparing annual net tax liability across adjacent gross incomes settles the point."
        )
        corrected = "Higher marginal tax brackets only apply to income above each threshold, though abrupt benefit cliffs can affect net cash near specific cutoffs."
    elif key == PRESET_CLAIMS[2]["claim"].lower():
        score = 42
        classification = "TRUE PREMISE, DISTORTED FRAMING"
        ruling = (
            "The Court finds that while AI data-center growth poses real regional water and power planning challenges, the per-query claim is overstated. "
            "(a) Credible lifecycle benchmarks place single-prompt text inference at ~10–50 mL of water and <1 Wh of electricity. "
            "(b) The 'full bottle' figure conflates a 10–50 turn session on older hardware with a single prompt, and regional grid strain stems from clustered campuses. "
            "(c) Disclosing per-query Wh/mL alongside facility-level PUE and WUE data settles the comparison."
        )
        corrected = "Individual AI text queries use a fraction of a watt-hour and ~10–50 mL of water, while aggregate data-center growth drives localized grid and cooling demand."
    elif key == PRESET_CLAIMS[3]["claim"].lower():
        score = 12
        classification = "EMPIRICALLY CONTRADICTED"
        ruling = (
            "The Court finds the 10% brain-usage claim contradicted by modern neuroscience. "
            "(a) Functional MRI and PET benchmarks confirm virtually all brain regions are active over a normal day, consuming ~20% of resting metabolic energy. "
            "(b) The myth arose from early 20th-century metaphors about unrealized mental potential being misquoted as anatomical inactivity. "
            "(c) Whole-day neuroimaging maps and clinical lesion studies settle the claim."
        )
        corrected = "Humans use virtually 100% of their brain across daily tasks and sleep, even though only a sparse subset of neurons fires at peak rate at any millisecond."
    else:
        score = 41
        classification = "TRUE PREMISE, NEEDS CONTEXT"
        ruling = (
            f"Upon reviewing the three-column record, the Court finds that the claim rests on an identifiable directional "
            f"kernel of truth but suffers from {auditor_mechanism.lower()}. Stripping away baseline bounds and second-order "
            f"incentive effects turns a conditional observation into an overbroad certainty. Future citations should state "
            f"the exact denominator, timeframe, and counterfactual."
        )
        corrected = f"Bounded Claim: {claim.rstrip('.')} — subject to baseline controls, real-terms adjustment, and second-order substitution effects."

    if user_vote == "Plausible":
        jury_cmp = (
            f"Your preliminary vote ('Plausible') aligned with Column I's steelman, but the Court's empirical audit "
            f"(Integrity Score: {score}/100) found critical omitted variables ({auditor_mechanism}) that downgrade the claim."
        )
    elif user_vote == "Needs Context":
        jury_cmp = (
            f"Your preliminary vote ('Needs Context') closely matched the Court's ruling (Integrity Score: {score}/100), "
            f"recognizing that a genuine kernel of truth was distorted by {auditor_mechanism}."
        )
    else:
        jury_cmp = (
            f"Your preliminary vote ('Manipulative') correctly flagged the distortion mechanism ({auditor_mechanism}), "
            f"though the Court's opinion (Integrity Score: {score}/100) still credits the narrow kernel of truth in Column I."
        )

    return VerdictOutput(
        context_integrity_score=score,
        verdict_classification=classification,
        ruling_summary=ruling,
        corrected_framing=corrected,
        jury_comparison=jury_cmp,
    )
