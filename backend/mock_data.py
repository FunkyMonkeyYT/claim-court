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
        "id": "congestion-tax",
        "kicker": "BRIEF I • URBAN MOBILITY",
        "claim": "A ₹500 congestion tax on city-center cars will cut urban traffic emissions by 40% within six months.",
        "tag": "Cobra Effect / Substitution",
    },
    {
        "id": "gdp-purchasing-power",
        "kicker": "BRIEF II • MACROECONOMICS",
        "claim": "Country X's GDP grew 8.2% this quarter, proving household purchasing power is booming.",
        "tag": "Nominal vs. Real Trap",
    },
    {
        "id": "ev-municipal-buses",
        "kicker": "BRIEF III • ENERGY TRANSITION",
        "claim": "Switching 100% of municipal buses to EVs immediately eliminates city transport carbon emissions.",
        "tag": "Scope-2 Lifecycle Omission",
    },
    {
        "id": "renewable-electricity-spike",
        "kicker": "BRIEF IV • GRID ECONOMICS",
        "claim": "A viral chart claiming renewable energy subsidies caused a 300% spike in retail electricity bills.",
        "tag": "Baseline & Gas Shock Omission",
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
            core_assertion="A ₹500 city-center car toll will cut urban traffic emissions by 40%.",
            claimed_metric_timeframe="40% emissions reduction within 6 months.",
            hidden_assumption="No perimeter detouring (Cobra Effect) and sufficient peak transit capacity.",
        ),
        advocate=AdvocateOutput(
            headline_hook="Pricing the Peak: How Steep Road Tolls Clear Gridlock Faster Than Transit Megaprojects",
            strongest_case=(
                "Urban congestion is a classic tragedy of the commons: solo motorists impose severe time and exhaust "
                "externalities on everyone else while paying zero marginal road rent. A ₹500 daily cordon charge forces "
                "discretionary drivers to internalize that social cost immediately, shifting marginal trips to carpools, "
                "metro rail, or off-peak hours.\n\n"
                "Empirical precedents in Stockholm, London, and Singapore demonstrate that cordon pricing produces steep, "
                "immediate drops in inner-ring vehicle entries—often 18% to 30% within the first quarter—while accelerating "
                "bus speeds and eliminating stop-and-go idling, where internal-combustion engines emit disproportionately high CO2 and NOx."
            ),
            kernel_of_truth=(
                "Congestion pricing reliably reduces peak-hour vehicle entries inside a tolled cordon and improves average "
                "traffic speeds when paired with viable public transit alternatives."
            ),
            persuasion_score=78,
        ),
        auditor=AuditorOutput(
            misleading_mechanism="Second-Order Blindspot",
            audit_findings=[
                "Cordon-zone tailpipe drops (15%–22% in London/Stockholm) are conflated with citywide emissions; boundary-skirting detours increase total vehicle-kilometers traveled.",
                "In cities where metro capacity is already saturated at peak hours, a flat ₹500 fee pushes price-sensitive commuters onto older two-wheelers or unregulated paratransit with higher per-passenger particulate emissions.",
                "A 6-month 40% citywide emissions cut has no empirical precedent; commercial freight and diesel buses—not private cars—account for the majority of urban transport CO2.",
            ],
            missing_variable="Citywide vs. cordon-boundary VKT (vehicle-kilometers traveled) and modal-shift elasticity to high-emission two-wheelers.",
            sources=[
                SourceCitation(
                    title="OECD / ITF Urban Congestion Pricing Review: Stockholm & London Cordon Effects",
                    url="https://www.itf-oecd.org/congestion-pricing",
                ),
                SourceCitation(
                    title="World Bank: Urban Transport Externalities and Modal Substitution in Developing Cities",
                    url="https://www.worldbank.org/en/topic/transport",
                ),
            ],
        ),
        economist=EconomistOutput(
            primary_beneficiaries=[
                "Municipal revenue authorities seeking rapid non-tax-hike fiscal inflows",
                "Ride-hailing & toll-tech vendors campaigning for camera-gantry contracts",
                "Advocacy outlets framing complex transit deficits as simple car-ban wins",
            ],
            cui_bono_analysis=(
                "A flat ₹500 charge acts as a regressive fiscal instrument that clears road space primarily for high-income "
                "motorists whose value of time exceeds ₹500, while generating dedicated toll revenue for municipal coffers. "
                "Politically, announcing a dramatic '40% in six months' target wins immediate environmental headlines without "
                "funding multi-year bus-lane or suburban rail expansion."
            ),
            second_order_distortion=(
                "Cobra Effect: Drivers detour around the tolled perimeter to avoid the ₹500 gate, lengthening trip distances "
                "and concentrating idling and emissions along residential ring roads just outside the cordon."
            ),
        ),
        mutation_chronicle=[
            MutationHop(
                hop_number=1,
                platform="Primary Transport Working Paper",
                headline="Cordon pricing simulation projects 18%–24% peak-hour vehicle reduction inside the 12 sq. km central business district.",
                distortion_added="Scoped strictly to peak-hour entries inside the central cordon, assuming simultaneous bus frequency upgrades.",
            ),
            MutationHop(
                hop_number=2,
                platform="Policy Blog & Local Wire",
                headline="New ₹500 congestion fee could slash downtown traffic emissions by up to 40% under optimal transit shift.",
                distortion_added="Substituted modeled peak-cordon tailpipe drop for 'traffic emissions' and dropped the bus-capacity prerequisite.",
            ),
            MutationHop(
                hop_number=3,
                platform="Viral Social Thread",
                headline="A ₹500 congestion tax on city-center cars will cut urban traffic emissions by 40% within six months.",
                distortion_added="Collapsed conditional model into a guaranteed citywide 6-month outcome, erasing boundary-detour leakage.",
            ),
        ],
    ),
    PRESET_CLAIMS[1]["claim"].lower(): TrialOpenResponse(
        docket_number=_docket_for_claim(PRESET_CLAIMS[1]["claim"]),
        claim=PRESET_CLAIMS[1]["claim"],
        demo_mode_used=True,
        cache_hit=True,
        decomposition=ClaimDecomposition(
            core_assertion="8.2% quarterly GDP growth proves household purchasing power is booming.",
            claimed_metric_timeframe="8.2% GDP growth this quarter.",
            hidden_assumption="Headline GDP is real (inflation-adjusted) and distributed evenly to median households.",
        ),
        advocate=AdvocateOutput(
            headline_hook="Output Surges 8.2%: Why Broad Macro Expansion Signals Rising Wage and Credit Capacity",
            strongest_case=(
                "An 8.2% quarterly GDP print—even before granular sectoral decomposition—reflects vigorous aggregate demand, "
                "expanding corporate order books, and heightened fiscal or investment velocity. Historically, sustained high-single-digit "
                "output growth tightens labor markets, bids up nominal wages, and expands formal employment.\n\n"
                "For households, rising aggregate national income creates the tax base for public transfers and fuels consumer "
                "credit expansion, enabling durable-goods purchases that were deferred during slower quarters."
            ),
            kernel_of_truth=(
                "Strong headline GDP growth indicates expanding aggregate production and total nominal income across the economy."
            ),
            persuasion_score=72,
        ),
        auditor=AuditorOutput(
            misleading_mechanism="Nominal vs. Real Trap",
            audit_findings=[
                "Headline 8.2% growth without specifying the GDP deflator conflates inflation-driven nominal expansion with real volume growth; at 6% inflation, real growth is roughly 2.2%.",
                "Quarterly annualized vs. year-over-year base effects: rebounding from a depressed prior-year quarter artificially inflates percentage growth.",
                "GDP is an aggregate sum, not a median: capital-intensive exports or financial-sector gains can lift GDP while median real household wages stagnate.",
            ],
            missing_variable="CPI-adjusted median household wage growth, GDP deflator, and Gini/quintile income distribution.",
            sources=[
                SourceCitation(
                    title="IMF World Economic Outlook: Nominal vs. Real GDP and Deflator Methodology",
                    url="https://www.imf.org/en/Publications/WEO",
                ),
                SourceCitation(
                    title="OECD: Household Disposable Income vs. Headline GDP Divergence",
                    url="https://www.oecd.org/en/data/indicators/household-disposable-income.html",
                ),
            ],
        ),
        economist=EconomistOutput(
            primary_beneficiaries=[
                "Incumbent finance ministries campaigning ahead of electoral cycles",
                "Equity-market strategists pitching domestic consumption rallies",
                "Financial media optimizing for bullish macro headlines",
            ],
            cui_bono_analysis=(
                "Conflating aggregate output with household purchasing power allows policymakers to claim broad-based prosperity "
                "using a single macro figure, deflecting scrutiny from food/housing inflation or stagnant median wages. Asset "
                "holders and equity desks benefit as retail sentiment shifts risk-on."
            ),
            second_order_distortion=(
                "Policy Misallocation: Treating nominal or top-heavy GDP growth as proof of household resilience delays targeted "
                "cost-of-living relief and encourages premature monetary tightening or subsidy cuts."
            ),
        ),
        mutation_chronicle=[
            MutationHop(
                hop_number=1,
                platform="National Statistics Quarterly Bulletin",
                headline="Nominal GDP rose 8.2% YoY in Q3; real GDP adjusted by the 5.4% implicit deflator grew 2.7%, led by industrial exports.",
                distortion_added="None—explicitly separates nominal, real, and sectoral drivers.",
            ),
            MutationHop(
                hop_number=2,
                platform="Market Commentary Wire",
                headline="Economy posts blistering 8.2% growth this quarter on resilient demand.",
                distortion_added="Dropped 'nominal' and the 5.4% deflator, attributing export-led output to domestic demand.",
            ),
            MutationHop(
                hop_number=3,
                platform="Viral Political Infographic",
                headline="Country X's GDP grew 8.2% this quarter, proving household purchasing power is booming.",
                distortion_added="Equated aggregate nominal output directly with median household purchasing power.",
            ),
        ],
    ),
    PRESET_CLAIMS[2]["claim"].lower(): TrialOpenResponse(
        docket_number=_docket_for_claim(PRESET_CLAIMS[2]["claim"]),
        claim=PRESET_CLAIMS[2]["claim"],
        demo_mode_used=True,
        cache_hit=True,
        decomposition=ClaimDecomposition(
            core_assertion="100% EV municipal buses immediately eliminate city transport carbon emissions.",
            claimed_metric_timeframe="100% immediate elimination of transport CO2.",
            hidden_assumption="Zero Scope-2 grid generation emissions and zero Scope-3 battery debt.",
        ),
        advocate=AdvocateOutput(
            headline_hook="Zero Tailpipe Exhaust: Electrifying Transit Fleets Strips Diesel PM2.5 From Street-Level Air",
            strongest_case=(
                "Diesel transit buses operate 12 to 16 hours daily in dense, low-ventilation urban corridors where pedestrian "
                "exposure to nitrogen oxides and fine particulate matter (PM2.5) is highest. Replacing 100% of those buses with "
                "battery-electric coaches immediately eliminates street-level tailpipe exhaust along every bus route.\n\n"
                "Moreover, electric drivetrains convert roughly 80%–85% of grid energy into motion compared to 25%–35% thermal "
                "efficiency in diesel engines, yielding substantial net energy savings even before the power grid fully decarbonizes."
            ),
            kernel_of_truth=(
                "Electric buses eliminate 100% of street-level tailpipe emissions and outperform diesel buses on tank-to-wheel energy efficiency."
            ),
            persuasion_score=84,
        ),
        auditor=AuditorOutput(
            misleading_mechanism="Denominator Trick",
            audit_findings=[
                "Tailpipe (Scope 1) emissions drop to zero, but charging-grid (Scope 2) emissions remain proportional to coal/gas generation share—often 55%–75% of grid mix in developing grids.",
                "Battery manufacturing (Scope 3) introduces an upfront carbon debt of 40–70 tonnes CO2e per 300 kWh bus pack, taking 2–4 years of operation to break even on a coal-heavy grid.",
                "Nighttime depot charging often coincides with baseload coal dispatch rather than midday solar peaks unless paired with dedicated storage.",
            ],
            missing_variable="Regional grid carbon intensity (gCO2e/kWh) during overnight depot charging hours and battery manufacturing Scope-3 debt.",
            sources=[
                SourceCitation(
                    title="IEA Global EV Outlook: Well-to-Wheel Lifecycle Emissions of Heavy-Duty Buses",
                    url="https://www.iea.org/reports/global-ev-outlook-2024",
                ),
                SourceCitation(
                    title="ICCT: Lifecycle Greenhouse Gas Emissions of Electric vs. Diesel Buses",
                    url="https://theicct.org/publication/lifecycle-ghg-buses/",
                ),
            ],
        ),
        economist=EconomistOutput(
            primary_beneficiaries=[
                "Municipal administrations seeking instant 'Net-Zero Transit' press releases",
                "Electric bus OEMs and depot-charging infrastructure contractors",
                "Utility incumbents selling off-peak coal baseload without grid-cleanliness mandates",
            ],
            cui_bono_analysis=(
                "Counting only tailpipe emissions lets city officials claim '100% emission-free transport' on procurement day "
                "while outsourcing the carbon accounting to state power utilities. Bus manufacturers capture high-margin capex "
                "contracts without performance clauses tied to renewable power purchase agreements."
            ),
            second_order_distortion=(
                "Carbon Displacement: Cities exhaust transit budgets on fleet electrification while under-investing in bus-rapid-transit "
                "lanes and clean-grid PPAs, locking in coal-powered charging for a decade."
            ),
        ),
        mutation_chronicle=[
            MutationHop(
                hop_number=1,
                platform="Transit Authority Press Release",
                headline="Full fleet electrification eliminates 100% of tailpipe exhaust emissions from municipal bus corridors.",
                distortion_added="Accurately scopes claim to tailpipe exhaust, though omits upstream grid generation.",
            ),
            MutationHop(
                hop_number=2,
                platform="Cleantech Trade Newsletter",
                headline="All-electric bus fleet wipes out city bus carbon footprint on day one.",
                distortion_added="Conflated zero tailpipe exhaust with zero lifecycle carbon footprint.",
            ),
            MutationHop(
                hop_number=3,
                platform="Viral Climate Post",
                headline="Switching 100% of municipal buses to EVs immediately eliminates city transport carbon emissions.",
                distortion_added="Expanded 'bus tailpipe' to 'city transport carbon emissions' and added 'immediately', erasing Scope-2/3.",
            ),
        ],
    ),
    PRESET_CLAIMS[3]["claim"].lower(): TrialOpenResponse(
        docket_number=_docket_for_claim(PRESET_CLAIMS[3]["claim"]),
        claim=PRESET_CLAIMS[3]["claim"],
        demo_mode_used=True,
        cache_hit=True,
        decomposition=ClaimDecomposition(
            core_assertion="Renewable energy subsidies caused a 300% spike in retail electricity bills.",
            claimed_metric_timeframe="300% retail bill spike (post-2020 baseline).",
            hidden_assumption="No confounding wholesale natural-gas price shock or pandemic trough baseline.",
        ),
        advocate=AdvocateOutput(
            headline_hook="Subsidy Costs Surface on Retail Bills: How Grid-Balancing Levies Compound Household Tariffs",
            strongest_case=(
                "The viral chart highlights a genuine accounting reality: rapid wind and solar deployment requires transmission "
                "upgrades, frequency-stabilization reserves, and feed-in tariff surcharges that utilities frequently pass through "
                "to retail ratepayers as fixed network or policy levies.\n\n"
                "Because residential consumers cannot easily hedge wholesale volatility, non-bypassable green levies appear as a "
                "visible line item on monthly bills, creating a direct correlation in public data between rising renewable capacity "
                "and higher retail tariffs."
            ),
            kernel_of_truth=(
                "Retail electricity bills do include grid-integration and policy-levy surcharges alongside wholesale generation costs."
            ),
            persuasion_score=69,
        ),
        auditor=AuditorOutput(
            misleading_mechanism="Cherry-Picked Timeframe",
            audit_findings=[
                "The chart's 300% spike anchors on an unusually low 2020 pandemic-lockdown demand trough and peaks during the 2022–2023 imported natural-gas price shock.",
                "Wholesale marginal pricing (merit-order effect) meant gas-fired peaker plants set the clearing price for the entire grid—accounting for ~75% of the bill surge.",
                "In markets with high renewable penetration, solar/wind merit-order effects actually suppressed wholesale daytime prices compared to fossil-only counterfactuals.",
            ],
            missing_variable="Imported LNG/natural-gas spot price index (TTF/Henry Hub) and the 2020 pandemic demand-trough baseline.",
            sources=[
                SourceCitation(
                    title="ACER / European Commission: Drivers of 2022–2023 Retail Electricity Price Spikes",
                    url="https://www.acer.europa.eu/electricity/market-monitoring",
                ),
                SourceCitation(
                    title="IEA Electricity Market Report: Marginal Gas Pricing vs. Renewable Levies",
                    url="https://www.iea.org/reports/electricity-2024",
                ),
            ],
        ),
        economist=EconomistOutput(
            primary_beneficiaries=[
                "Fossil-fuel trade associations lobbying against clean-energy tax credits",
                "Outrage-driven media accounts monetizing utility-bill anxiety",
                "Partisan campaigns seeking a single scapegoat for inflation",
            ],
            cui_bono_analysis=(
                "Blaming renewable subsidies for a fossil-fuel price shock protects incumbent gas generators from scrutiny over "
                "windfall marginal-pricing profits while mobilizing ratepayer anger against clean-energy mandates. The chart's "
                "dramatic 300% slope is engineered for maximum viral shareability among inflation-stressed households."
            ),
            second_order_distortion=(
                "Policy Backlash: Freezing renewable buildout in response to a gas-driven price spike prolongs dependence on "
                "volatile imported fossil fuels, worsening future household bill shocks."
            ),
        ),
        mutation_chronicle=[
            MutationHop(
                hop_number=1,
                platform="Energy Regulator Annual Tariff Table",
                headline="Retail tariffs rose sharply from 2020 lows due to wholesale gas spikes, alongside a 4% grid-levy adjustment.",
                distortion_added="Separates wholesale fossil-fuel spike from minor network levy.",
            ),
            MutationHop(
                hop_number=2,
                platform="Partisan Commentary Column",
                headline="Electricity bills tripled since green subsidies ramped up in 2020—ratepayers foot the bill.",
                distortion_added="Anchored on the 2020 lockdown trough and juxtaposed renewable capacity against total bill growth.",
            ),
            MutationHop(
                hop_number=3,
                platform="Viral Chart Post",
                headline="A viral chart claiming renewable energy subsidies caused a 300% spike in retail electricity bills.",
                distortion_added="Converted temporal correlation into sole causation, erasing the natural-gas price shock.",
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
        score = 38
        classification = "TRUE PREMISE, DISTORTED FRAMING"
        ruling = (
            "The Court finds that while cordon congestion pricing reliably reduces peak-hour vehicle entries inside a tolled "
            "zone, the claim's promise of a 40% citywide emissions drop within six months is empirically unsupported. "
            "It overlooks perimeter detour leakage (the Cobra Effect) and modal substitution onto older two-wheelers where "
            "transit capacity is constrained. Effective congestion policy requires pairing tolls with dedicated bus-rapid-transit expansion."
        )
        corrected = "A ₹500 central cordon fee can cut peak-zone car entries by ~20%, though citywide emissions depend on transit capacity and perimeter detours."
    elif key == PRESET_CLAIMS[1]["claim"].lower():
        score = 32
        classification = "ECONOMICALLY FLAWED"
        ruling = (
            "The Court rules that equating an unadjusted 8.2% headline GDP print with booming household purchasing power "
            "commits a textbook nominal-versus-real fallacy. Without subtracting the GDP deflator and inspecting median "
            "real wage growth, aggregate output figures mask inflation erosion and top-heavy capital gains. Public reporting "
            "must pair GDP releases with real disposable household income."
        )
        corrected = "Nominal GDP grew 8.2% this quarter, but real household purchasing power depends on inflation-adjusted median wages and price deflators."
    elif key == PRESET_CLAIMS[2]["claim"].lower():
        score = 44
        classification = "TRUE PREMISE, INCOMPLETE SCOPE"
        ruling = (
            "The Court affirms that electric buses immediately eliminate street-level tailpipe exhaust (Scope 1), delivering "
            "substantial urban air-quality gains. However, claiming they 'immediately eliminate city transport carbon emissions' "
            "omits Scope-2 power-grid emissions and Scope-3 battery manufacturing debt. Full decarbonization requires pairing "
            "fleet electrification with clean-grid power purchase agreements."
        )
        corrected = "Electrifying 100% of municipal buses eliminates street-level tailpipe exhaust immediately, while net carbon cuts track the power grid's clean-energy share."
    elif key == PRESET_CLAIMS[3]["claim"].lower():
        score = 26
        classification = "MANIPULATIVE CAUSAL ATTRIBUTION"
        ruling = (
            "The Court finds the viral chart's causal claim severely misleading. Anchoring on the 2020 pandemic demand trough "
            "and attributing a 300% retail bill surge solely to renewable subsidies erases the dominant role of imported "
            "natural-gas price shocks under marginal-cost grid pricing. While network levies are real, they represent a minor "
            "fraction of the observed tariff spike."
        )
        corrected = "Retail electricity bills surged sharply from 2020 lows, driven primarily by wholesale natural-gas price shocks alongside modest grid-integration levies."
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
