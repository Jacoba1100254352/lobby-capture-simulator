# Lobby Capture Simulator Project Plan

The [version 2 outcome contract](docs/research/export-contract-v2.md) separates capture among eligible contests, capture per generated contest and enactment among reform contests. The [paired experiment](docs/research/switching-design.md) tests what the historical package comparisons leave unresolved.

The [mechanism article](paper/sections/reggov-body.tex) separates moving a fixed payment from assigning a return to the switch. In the common-policy experiment, moving money alone eroded the moderate reform's simulated advantage by 7.00 percentage points and widened the strong reform's advantage by 2.72 points. The [estimates and intervals](reports/article-claim-evidence.csv), [replication instructions](docs/research/replication-README.md) and [submission status](docs/submission-strategy.md) cover the same article. The [EPA crosswalk](data/replication/epa/README.md) and [90-submission pilot](data/replication/comments/README.md) document evidence quality separately.

This project should be a standalone Java simulation of lobbying, money-in-politics, regulatory capture, and anti-capture reforms. The existing congressional simulator is useful as a reference, but the new project should invert the center of gravity: lobby organizations, funders, and influence channels are the primary strategic actors; legislatures, regulators, campaigns, courts, disclosure systems, and enforcement bodies are target environments.

The base simulator already has useful primitives:

- `LobbyGroup` models issue preferences, budget, influence intensity, defensive multiplier, information bias, public campaign skill, capture strategy, and public-support mismatch tolerance.
- `BudgetedLobbyingProcess` models finite budgets, spend intent, channel allocation, defensive spending against anti-lobbying reforms, public financing/public advocate/blind review parameters, adaptive strategy switching, and channel-return learning.
- `LobbyAuditProcess` models audit probability, capture-risk weighting, failure thresholds, sanction severity, sponsor trust, and reversal of captured enactments.
- `LobbyTransparencyProcess` models disclosure strength, reputational backlash, and the effect of visible lobbying on public support.
- `ScenarioReport`, `MetricsAccumulator`, `MetricDefinition`, and `CampaignRunner` provide a mature reporting pattern with scenario catalogs, batch runs, CSV output, weighted case summaries, and directionally scored metrics.

The new project should not treat lobbying as one wrapper around a bill vote. It should model an influence economy in which organized interests allocate budgets across access, campaigns, litigation, information distortion, dark money, revolving-door incentives, regulatory comments, procurement pressure, and defensive anti-reform spending.

## Current Implementation Status

The repository now contains a runnable Java mechanism model with a Makefile workflow, scenario catalog, campaign reports, mechanism-comparison reports, sensitivity sweeps, ablation sweeps, interaction sweeps, source-gap-aware validation summaries, calibration queues, source-level moment reports, calibration fixtures, a partial 2024 EPA/ENV live snapshot, source-native live normalization hooks, source JSON parser fixtures, configurable generated paper tables and figures, a Regulation & Governance-oriented LaTeX manuscript, a supplement, a Wiley-template submission wrapper, a standalone submission package, and CI gates that rebuild the paper artifacts. Lobby organizations remain the central strategic actors. The active engine includes client funding, contribution-ledger flows, adaptive channel allocation, influence substitution, per-client/per-domain funding memory, regulator attention queues, watchdog monitoring budgets, rulemaking docket/comment campaigns, comment triage, evasion profiles, enforcement detection and penalties, adaptation-speed diagnostics, reform-decay pressure, and anti-capture reform bundles.

The publication-readiness path is treated as part of the project, not a side artifact. `make paper-artifacts-check` regenerates reports, paper tables, figures, PDFs, layout audits, manual visual-review checklists, and the Wiley submission ZIP, then verifies that the ZIP compiles from an extracted directory. The named manuscript identifies r208 as an earlier release. The replication archive records the current code, input, article and exhibit revisions separately. The EPA reconciliation covers one agency. It informs coverage checks and has zero weight in the primary experiment.

A source-definition review also corrects the prospective SAM import path:
signed action dates, exact action obligations and order offer counts no longer
inherit approval dates, contract totals or parent counts. Added source columns
preserve parent/subtier/transaction identity and offer-count provenance, and
parsed-record fingerprints prevent partial-key deduplication. Missing action
amounts block the export screen. Competition-procedure wording does not supply
historical exclusion evidence. Synthetic regressions and the companion notebook
check these changes; no live SAM records, frozen snapshot values or simulator
parameters are promoted by this repair.

A downstream follow-through preserves all thirteen SAM provenance columns through
generic CSV normalization and prevents Java/reporting from converting an explicit
unobserved-exclusion marker back into an exclusion flag. Unsupported or
contradictory statuses fail validation. Reporting separates unobserved rows from
the legacy competition-proxy denominator; a zero with no eligible rows is only
an unavailable-value placeholder. Synthetic import-to-Java checks preserve old
fixture replay without promoting historical vendor status or changing the frozen
source panel or model coefficients.

The September 2026 empirical work is tracked by `docs/substitution-study-redesign.md`,
`docs/comment-uptake-pilot.md`, `docs/procurement-source-reconciliation.md`, and
`reports/empirical-expansion-audit.md`. Expanded source history and observed PAC
outcomes remain design inputs. A separate 69-record F1
query inventory and eleven original documents (46 reviewed pages) distinguish
connected parents from affiliated committees, with explicit pre-2003 parent
observations for three candidates. Blank amendments, incomplete packets and
Benefits Council's earlier identity remain unresolved; no continuous affiliation,
principal funding or treatment exposure is inferred. The four-PAC acquisition
frame retains all 48 expected committee-half-years, including twelve unresolved
periods; 36 are
usable, one through a source-bound supplemental-filing adjudication. A separate
280-record FEC filings inventory now supplies 21 current and three superseded
version flags for all 24 frozen Benefits Council reports. Seven selected report
PDFs and two FEC letters establish native-form differences, three downloaded
packets lacking disbursement-summary pages, and a March 2006 header/itemized-date
conflict. Six transactions follow the March 1 header end and reconcile selected
summary totals; the earlier notice requests a March 31 period end but does not
certify the later filing's coverage. No corrected end or absence of activity is
established. The version-only reconciliation changes coverage reasons but adds
no usable half-years: eleven remain missing-outcome cases and one a date-gap
case with an explicit source-period-conflict flag. Raw values remain unchanged;
independent review is pending. Availability
does not assign treatment/control status. A scoped AdvaMed registration alias
restores fifteen LDA filings, bringing the source panel to 427 filings. Separate
filing-grain income/expense metadata and original-form reviews expose accounting
method differences and possible double counting; they do not establish comparable
organizational spending totals. A separate review of all three flagged posting-date
anomalies recovers full embedded covers and matches registration components.
Receipt and termination dates remain separate from unchanged API timestamps;
two additional Method A observations are filing-specific, and one API income zero
is a censored disclosure. These checks do not clear filing-family ordering or
control selection. A companion queue now covers all 22 multi-record candidate
groups, with one APGA partial-amendment comparison documenting field-level API
discrepancies. The available amendment issue image has no financial cover;
final version, amount and agency-exposure assignments remain unresolved.
A review of all 21 frozen NVG records finds six America Votes filings under the
API AAJ assignment, including one registration. Five mixed-client candidate
groups are marked not mergeable. Seventeen PDF covers and four HTML forms were
reviewed at identity/timing scope; two source-year disagreements and an explicit
House-ID transcription correction remain documented. Source indexing, complete
historical client/version mapping and independent review are not cleared.
A separate AAJ 2005H1 review checks fourteen distinct source images and resolves
one reported $4,020,000 Method A expense field through matching covers and an
explicit amendment letter. Its TOR addendum is missing from API activities;
original INS/TAX contacts also differ from the API. This field-specific decision
does not select an entire final filing, alter raw metadata, clear actor-period
aggregation or assign exposure/controls. Independent review remains pending.
Issue-level comment coding is separate from the
unreviewed individual-comment linkage product. A separate public-letter pilot
codes two policy positions already present in both the proposed and final action;
the docket-copy match and agency uptake remain unverified. Located 2004 travel
archive summaries supply exposure-research leads, but original forms are
login-gated and no travel baseline has been promoted. A separate four-award GAO pilot
links one FY2024 consolidated decision to live and archived bulk action records,
without promoting the selected cases into a representative protest denominator.
The companion docket ledger now reviews all thirteen listed case entries and
preserves filing dates separately from decision, posted and due dates. Multiple
solicitation fields and a cross-service-area supplemental entry prevent a simple
one-to-one join. A separate September 13 UTC follow-up acquires 26 transaction-history
rows and four full contract downloads. Two original-action descriptions explicitly
identify VISN 19 and VISN 22. Unique rounded-value matches add OGA and VISN 8
candidates, producing sixteen provisional pairs across thirteen dockets, not
verified solicitation identities. All four solicitation identifiers are blank;
the candidate VISN 8 offer count differs from GAO's timely-proposal count.
Baseline timing cells and independent-review gates remain unchanged.
A separate current-publisher review retains all twenty VA delivery-order table
rows and corroborates three pilot labels, including OGA beyond its previous
amount-only match. These cover eleven provisional pairs across nine dockets.
The table repeats one newer parent/child key under two service areas and omits
the old VISN 8 PIID; no historical absence or supersession is inferred. A visually
reviewed 2024 DoD slide establishes contemporaneous documentation of the offer-source
concept, not per-record values or a complete historical specification. Original
ledgers, offer counts, timing assignments and independent-review gates remain
unchanged. The saved publisher projection and notebook expose these limits.
The shared parent IDV's seven-action history and full export add source-reported
multiple-award context and six offers on the original May 23, 2023 parent action.
Parent counts and solicitation are not substituted for child fields; the
retrieval remains a 2026 vintage and supplies no per-record offer-source code.
A decision-reported SAM check supplies no independently verified historical
interval. Original-action mappings and independent coding review remain unresolved.

A June 13, 2024 archive of VA's page, displaying a June 6 update, now explicitly
labels all four pilot awards and supports all sixteen provisional pairs across
thirteen dockets. A separate September 6 archive preserves nineteen displayed
service areas, fourteen TBD entries and a performance-stay note. It repeats
VISN 19's order under VISN 22 and changes VISN 20's performance start. Both
source conflicts remain visible. Archive-index and payload checks bind the
reviewed snapshots; independent adjudication, original solicitation identity,
offer provenance and exact stay intervals remain open. Baseline timing is unchanged.

A further archived-guidance review records DoD PGI versions labelled January
31, 2023 and May 30, 2024. Both distinguish specific multiple-award order offers,
the parent-contract count and the system-generated provenance field. The 2024
PDF review covers pages 1, 22 and 23, not every provision. These 2026 retrievals
do not certify historical capture, complete dictionary/code mappings, VA
applicability or per-award source values. The field-history evidence advances;
the four-versus-five discrepancy and all empirical-promotion gates remain open.
The full archived bulk frame audit now verifies all 56 selected ZIPs and their
6,449,101 rows, while exposing blank award types, extensive missing offer counts,
and a competition-procedure flag that cannot substitute for historical SAM
vendor exclusions. A reviewed EPA blank-type row has an official IDV identity;
unresolved types must remain separate from the intended A/B/C/D comparison.
A separate 34-archive comparison confirms that 33 smaller Agriculture exports
cover the quarter's 92 days and reproduce the same 34,657 complete thirteen-field
rows as the selected quarter file. Multiplicities are retained; no unmatched
or value-exact duplicate rows occur. The 21-row Agriculture count difference
and one-row Defense difference remain unidentified. Pinned upstream source
documents separate count/cache, export-job, ID-lookup and database stages, but
does not prove the deployed version or the cause. The source ledger, notebook
and native archive verifier preserve this negative result without appending
overlapping alternatives or promoting representative SAM and exclusion claims.
The separate heavy-duty Phase 3 comment-response pilot now links two
agency-reproduced request excerpts to named responses, separating a clarification
from disagreement with an alleged calculation error. It preserves submission and
attachment-order metadata plus reviewed response/rule pages; original attachments
and independent coding review remain unresolved. Its purposive observations do
not enter the Utah corpus or identify individual influence from a collective
method change. See `docs/comment-response-document-pilot.md`.
The companion retrospective section inventory now covers all six section pages:
seven agency-selected organization blocks and eleven segmented requests, including
the original two. It distinguishes three explicitly named responses, four links
through the named summary and collective response, one section-resolution-only
comparison and three requests without a separate disposition in this section.
Repeated wording, opposing positions and a conditional fallback remain explicit.
Appendix A's non-reproduced comments and theme incidences are different units,
not an unanswered-comment control group. This is neither a docket-rate denominator
nor independent coding clearance; original submissions and causal identification
remain unresolved.
A separate follow-up now links the existing DTNA averaging-set request to section
10.3.2's named summary and collective response, with the original section-2.5
coding preserved. Reviewed proposal/final pages show an option already under
consideration and a time-limited final provision, not full program-life acceptance
or a comment-caused change. Four facets are part of one existing request, not
four new observations. Original-file verification and independent review remain
pending.
A publisher-original MEMA inventory separately reviews all 28 pages and records
48 action/retention entries under a declared segmentation rule. The four-entry
warranty follow-up links original wording to the agency response and a shared
proposal/final clause comparison. Metadata title/size agreement does not verify
the inaccessible docket file's exact version. The access-led frame was not blind
to prior response snippets. A separate nine-entry technology/fuel follow-up adds
an explicit new-H2ICE-multiplier refusal, FCEV generation retained as proposed
with use limits, and an unchanged proposed neat-hydrogen vehicle zero-CO2 clause.
Seven additional infrastructure entries distinguish continued coordination and
specified final preamble monitoring commitments from the proposal's existing
monitoring and solicitation. The requested increased funding targets, bidirectional
public-purchase condition, Joint Office dashboard and full lifecycle/cybersecurity
standards are not separately established in the reviewed passages. A reporting
refusal directed to DTNA is not attributed to MEMA's dashboard request, and a
grouped efficiency summary does not redefine its lifecycle-standardization request.
That twenty-review checkpoint leaves 28 other entries unadjudicated,
not nonresponses; broad assessment and exact CARB-program/engagement questions
remain only partly resolved. Attribution, program-summary, engine-unit,
section-reference and corridor-timeline cautions are preserved in the ledger,
notebook and regression checks. No actual post-rule implementation is verified.
Original pilots, independent-review gates and simulator parameters are unchanged.
A separate two-entry timing review brought combined coverage to 22,
leaving 26 entries unadjudicated. The complete scoped response declines a claimed
uniform four-year minimum while the final preamble describes selected category
delays, some retained 2027 standards and the sleeper 2030 start as already proposed.
Several 2032 categories become more stringent. The legal rebuttal names EMA,
not MEMA; the cost note's ambiguous MY2028 condition is not silently repaired.
The specified cost-model addition remains unverified. Source-bound ledgers and
regressions preserve this mixed result, pending independent review and no causal
or current-law clearance. Its transition-cost source chain remains open.
A separate supply-chain review covers r10/r11 and raises combined coverage to
24 distinct entries, leaving 24 unadjudicated. The response's recycling discussion
and the RIA's added battery-replacement costs do not verify the requested
recycling/disposal cost input. Expanded lithium analysis and BMI project-weighted
scenarios partly align with the method request; ANL identifies uncertainty
sensitivities as future work. Forecast scenarios are not confidence intervals
or realized supply. The separate ledger, notebook and regressions retain exact
source scopes, date/reference variants and no-promotion boundaries. Full cost
inputs, original docket bytes, independent review and causal attribution remain
unresolved; simulator parameters and earlier follow-ups are unchanged.
A targeted four-entry study/lightweighting follow-up brought combined
coverage to 28, leaving 20 then awaiting adjudication. EPA engages with the requested
ATRI study but distinguishes its full-fleet scenario. Other MOVES and
ACT Research-to-TEMPO model revisions do not verify the requested bus-report
acquisition. A named response refers an existing lightweighting approval route;
all six later-phase wheel inputs and 22 nonwheel rows remain as proposed.
The ledger preserves the distinction between retention and a new default-input
refresh, including units, phase labels, merged cells and the axle override.
No supplier consultation, awarded credits, individual influence, representative
rate, independent-review clearance or simulator recalibration is promoted.
A remaining-entry follow-up completes bounded first-pass coverage of all 48
existing MEMA entries, with an integrated reading index for independent review.
EPA reports using MEMA's concrete-mixer range; the final RIA confirms its 42%
midpoint. Regional modeled utility-truck limits, existing custom-chassis
categories, a declined second comment period and an unperformed charging
sensitivity remain distinct outcomes. TRALA is named in the sensitivity
response; NREL data analysis is not a verified public RFI. Appendix-only
references do not reproduce the last three requests. Several requested
instruments remain unresolved within reviewed scopes. No independent
adjudication, docket-version match, representative rate, causal effect or
simulator recalibration is promoted. Procurement and substitution remain open.
A scoped r35 follow-up confirms a 25% mixer baseline in the draft RIA and native
webpage-workbook lookup, versus 42% in the final published analysis. The June 22,
2023 archived workbook matches the current EPA bytes, but postdates the MEMA
letter and differs in size from the proposal docket metadata. The 17-point
input revision is separate from the pumper's 40% baseline and is not a modeled
outcome effect. Final-model execution, original docket versions and independent
adjudication remain unresolved. `comment-pto-model-review.json`, the native
OOXML verifier and the notebook preserve these limits without changing the
48-entry inventory or simulator parameters.
A native proposal calculation now traces the 25% input into PTO gallons as a
multiple of driving fuel. The stored components imply a 20% PTO share of their
sum, with explicit formula and cached-value reconciliation. This sharpens the
denominator distinction without validating upstream VMT/GEM inputs, resolving
the submitted range's empirical denominator or executing the final model.
A separate NAM 2008Q1 coalition-disclosure probe reviews header/line-25 text
and checkbox attributes in two electronic filing versions outside the frozen
cohort. Both API affiliate lists are empty, but the original HTML forms disclose
different website addresses. An additions field is not a complete roster;
historical website contents, pre-reform funding/participation and prior disclosure
are still missing. The source ledger, notebook and regression checks preserve
this measurement limitation without assigning exposure or selecting financial
versions. Independent review remains pending.
The September 13 UTC travel-publisher review adds earlier-change and measurement
risks to the substitution design. Published pre-2007 declines require an assessment
of scrutiny/adaptation and election-cycle composition before selecting a baseline.
Currency-related zeros, imprecise dates and member/staff coverage need source-level
adjudication. The underlying travel rows were not recovered; the existing LDA/PAC
panel and treatment/control assignments remain unchanged.
The substitution comparison audit now closes the inference decision for the
current evidence freeze with a documented negative result. A 72-row availability
table retains the six observed LDA candidates, 36 PAC/source overlaps, twelve
unresolved PAC periods and 24 periods outside the PAC cohort. An exact legacy
design check finds treatment-post and federal-source-post terms identical across
231 included rows. Additional assumptions or comparison evidence are required
to separate those coefficients; this is not evidence of an actual source shock
or a null reform effect. A successor estimate requires pre-reform exposure,
credible controls, comparable measures and historical linkage. Procurement and
comment requirements remain separate parts of the unfinished empirical goal.
The exclusions acquisition probe now decodes the documented v4 entity array,
uses primary identity fields, and preserves separate action records and date
meanings. Unknown response structures are unavailable rather than observed empty
pages. Nine synthetic regressions verify this repair without retrying live access
or promoting historical exclusion intervals. The signed export and historical
archive acquisition requirements remain open.
`docs/empirical-study-outcome.md` consolidates the current cross-study outcome:
selected procurement linkage and documentary comment uptake are supported, while
causal effects and representative rates remain unidentified. The synthesis is
included in the submission and DOI handoff packages and preserves the missing SAM
export and comparison evidence as unfinished requirements of the full goal.
The Java mechanism model and its
policy parameters have not been recalibrated from these provisional products.

## 1. Proposed Repo Architecture

Use Java with a small Makefile first, matching the base simulator's low-friction workflow. Add Gradle or Maven only when external data ingestion requires stable third-party CSV/JSON dependencies.

```text
lobby-capture-sim/
  README.md
  Makefile
  .gitignore
  data/
    calibration/
      empirical-benchmarks.csv
      source-map.md
    fixtures/
      minimal-world.json
      lobbying-baseline.json
      public-financing-baseline.json
    raw/
      .gitkeep
  docs/
    project-plan.md
    odd-model.md
    validation.md
    scenario-catalog.md
  reports/
    .gitkeep
  scripts/
    fetch-fec.sh
    fetch-lda.sh
    fetch-regulatory.sh
    run-campaign.sh
  src/main/java/lobbycapture/
    Main.java
    actor/
      LobbyOrganization.java
      Lobbyist.java
      InterestClient.java
      PublicOfficial.java
      Regulator.java
      Candidate.java
      EnforcementAgency.java
      PublicAdvocate.java
      WatchdogGroup.java
    budget/
      BudgetAccount.java
      FundingSource.java
      MoneyFlow.java
      ContributionLedger.java
      DarkMoneyPool.java
    strategy/
      InfluenceStrategy.java
      InfluenceChannel.java
      ChannelAllocation.java
      StrategyMemory.java
      LobbyAllocationEngine.java
      DefensiveReformStrategy.java
    arena/
      InfluenceArena.java
      LegislativeArena.java
      RulemakingArena.java
      ElectionArena.java
      ProcurementArena.java
      LitigationArena.java
      EnforcementArena.java
      PublicInformationArena.java
    policy/
      PolicyContest.java
      RegulatoryAction.java
      CampaignContest.java
      EnforcementAction.java
      PublicSignal.java
      CaptureScoring.java
    reform/
      ReformRegime.java
      TransparencySystem.java
      LobbyingBan.java
      CoolingOffPolicy.java
      PublicFinancingSystem.java
      DemocracyVoucherSystem.java
      ContributionLimitSystem.java
      DarkMoneyDisclosureRule.java
      BlindReviewSystem.java
    simulation/
      WorldState.java
      WorldSpec.java
      SimulationClock.java
      Scenario.java
      ScenarioCatalog.java
      Simulator.java
      RandomSource.java
    metrics/
      MetricsAccumulator.java
      ScenarioReport.java
      MetricDefinition.java
      CaptureDiagnostics.java
    reporting/
      CampaignRunner.java
      CsvReportWriter.java
      MarkdownReportWriter.java
      ReportProvenance.java
    calibration/
      CalibrationBenchmark.java
      CalibrationTarget.java
      CalibrationTargetCatalog.java
      DataSourceRegistry.java
      EmpiricalValidator.java
    util/
      Values.java
      WeightedChoice.java
      Gini.java
  src/test/java/lobbycapture/
    actor/
    strategy/
    arena/
    reform/
    metrics/
```

Core runtime loop:

1. Clients fund lobby organizations based on expected private gain, regulatory exposure, procurement stakes, and reform threat.
2. Lobby organizations choose target arenas and allocate budgets across influence channels.
3. Public officials, regulators, candidates, courts, enforcement agencies, watchdogs, and public-information systems react.
4. Policy, campaign, rulemaking, procurement, and enforcement outcomes update the world state.
5. Lobby organizations observe channel returns and adapt future budgets/strategies.
6. Reform systems update disclosure, detection, sanctions, public financing, and access restrictions.

Architectural boundary: `arena/*` should process interactions, but `strategy/*` should decide lobby action. This prevents lobbying from collapsing back into a single pressure modifier.

## 2. Model Entities And State Variables

### LobbyOrganization

Represents a strategic influence firm, trade association, corporation, union, advocacy network, or coalition.

- `id`, `name`, `sector`, `issueDomains`
- `clients`, `coalitionPartners`, `frontGroups`
- `disclosedBudget`, `darkMoneyBudget`, `legalBudget`, `campaignBudget`, `grassrootsBudget`, `researchBudget`
- `cashOnHand`, `fundraisingCapacity`, `donorConcentration`, `memberDuesReliance`
- `preferredPolicyPositions` by domain
- `regulatoryExposure`, `procurementExposure`, `enforcementExposure`
- `influenceIntensity`, `accessCapital`, `technicalExpertise`, `publicCampaignSkill`
- `informationBias`, `astroturfSkill`, `mediaPlacementSkill`
- `litigationThreatSkill`, `delayTolerance`, `settlementLeverage`
- `revolvingDoorNetworkStrength`, `formerOfficialShare`, `futureEmploymentOfferRate`
- `disclosureAvoidanceSkill`, `complianceCapacity`, `legalRiskTolerance`
- `reformThreatSensitivity`, `defensiveMultiplier`
- `channelReturnMemory`, `issueReturnMemory`, `targetReturnMemory`
- `publicSupportMismatchTolerance`, `backlashSensitivity`
- `credibilityWithOfficials`, `credibilityWithPublic`, `watchdogVisibility`

### InterestClient

Represents the economic or ideological principal paying for influence.

- `id`, `sector`, `marketConcentration`, `affectedRegulations`
- `privateGainByPolicy`, `expectedCostOfRegulation`, `contractAwardUpside`
- `publicHarmExternality`, `consumerVisibility`, `workerVisibility`
- `riskTolerance`, `timeHorizon`, `needForSecrecy`
- `budgetCommitmentRule`, `defensiveFundingRule`
- `reputationalRisk`, `litigationExposure`

### Lobbyist

Represents an individual agent who converts money into access, expertise, and pressure.

- `id`, `employerId`, `issueExpertise`, `legalExpertise`
- `priorPublicRole`, `coveredOfficialHistory`, `coolingOffRemaining`
- `personalAccessNetwork`, `committeeConnections`, `agencyConnections`
- `credibility`, `messageDiscipline`, `fundraisingNetwork`
- `complianceRisk`, `violationHistory`, `sanctionRisk`
- `expectedRevolvingDoorValue`

### PublicOfficial

Represents elected officials, senior staff, appointees, and agency leaders.

- `id`, `role`, `institution`, `partyOrBloc`, `ideology`
- `constituencyPreference`, `donorDependence`, `fundraisingPressure`
- `technicalInformationNeed`, `staffCapacity`, `policyAttention`
- `careerAmbition`, `postGovernmentSalaryAttraction`, `ethicsResistance`
- `publicInterestCommitment`, `captureSusceptibility`
- `mediaRiskSensitivity`, `watchdogRiskSensitivity`
- `trustInLobbyBySector`, `trustInPublicAdvocate`, `trustInAgencyExperts`

### Regulator / Agency

Represents a rulemaking or enforcement body.

- `agencyId`, `domain`, `statutoryMandate`, `independence`
- `staffCapacity`, `technicalComplexity`, `industryExpertiseDependence`
- `budget`, `enforcementBudget`, `inspectionCapacity`
- `rulemakingBacklog`, `commentProcessingCapacity`
- `captureVulnerability`, `revolvingDoorFlow`, `procurementDependence`
- `politicalOversightPressure`, `judicialReviewRisk`
- `publicAdvocateAccess`, `watchdogAccess`, `transparencyCoverage`

### Candidate / Campaign

Represents election-facing money-in-politics.

- `candidateId`, `office`, `ideology`, `incumbency`
- `smallDonorBase`, `largeDonorDependence`, `PACDependence`
- `publicFinancingOptIn`, `voucherParticipation`, `matchingFundsEligibility`
- `hardMoneyRaised`, `independentExpenditureSupport`, `oppositionSpending`
- `fundraisingTimeBurden`, `messageResponsivenessToDonors`
- `probabilityOfWinning`, `policyDebtToSponsors`

### PolicyContest

A generic target of influence: bill, rule, procurement decision, enforcement priority, appointment, guidance document, or litigation posture.

- `id`, `domain`, `arena`, `stage`
- `truePublicBenefit`, `perceivedPublicSupport`, `publicSignalUncertainty`
- `privateGain`, `concentratedHarm`, `diffuseBenefit`, `diffuseCost`
- `technicalComplexity`, `salience`, `mediaAttention`
- `legalVulnerability`, `delayValue`, `implementationCost`
- `targetAgency`, `targetOfficials`, `affectedGroups`
- `lobbyPressure`, `publicAdvocatePressure`, `watchdogPressure`
- `informationDistortion`, `commentRecordDistortion`, `darkMoneyInfluence`
- `revolvingDoorInfluence`, `campaignFinanceInfluence`, `litigationThreat`
- `captureRisk`, `publicInterestScore`, `outcomeStatus`

### PublicInformationEnvironment

Represents the public signal that officials and regulators observe.

- `truePublicPreference`, `perceivedPublicPreference`, `pollQuality`
- `mediaAttention`, `mediaCapture`, `messageSaturation`
- `astroturfVolume`, `genuineGrassrootsVolume`, `commentAuthenticity`
- `misinformationLoad`, `technicalUncertainty`, `sourceCredibility`
- `transparencyVisibility`, `publicBacklash`, `publicTrust`

### ReformRegime

Represents anti-capture rules applied to a world or scenario.

- `disclosureStrength`, `realTimeDisclosure`, `beneficialOwnerDisclosure`
- `lobbyingBanStrength`, `coolingOffYears`, `giftBanStrength`
- `contactLogCoverage`, `meetingTransparency`, `blindReviewStrength`
- `campaignContributionLimits`, `independentExpenditureTransparency`
- `publicFinancingStrength`, `smallDonorMatchRate`, `democracyVoucherBudget`
- `darkMoneyDisclosureStrength`, `foreignMoneyDetection`
- `publicAdvocateStrength`, `citizenCommentAuthentication`
- `enforcementBudget`, `auditRate`, `sanctionSeverity`, `appealsDelay`
- `falsePositiveCost`, `administrativeCost`, `constitutionalConstraintRisk`

### EnforcementAgency

Represents FEC-like, ethics, inspector general, DOJ referral, agency compliance, or procurement oversight bodies.

- `id`, `jurisdiction`, `independence`, `budget`, `staffCapacity`
- `auditProbability`, `riskBasedAuditWeight`, `randomAuditRate`
- `detectionCapability`, `dataAccess`, `backlog`
- `sanctionSeverity`, `settlementProbability`, `referralProbability`
- `politicalInterferenceRisk`, `captureSusceptibility`
- `trustByActor`, `repeatOffenderEscalation`

### MoneyFlow

Represents disclosed and undisclosed political money.

- `sourceId`, `recipientId`, `intermediaryId`
- `flowType`: `DIRECT_CONTRIBUTION`, `PAC`, `SUPER_PAC`, `DARK_MONEY`, `TRADE_ASSOCIATION`, `GRASSROOTS_SMALL_DONOR`, `PUBLIC_MATCH`, `DEMOCRACY_VOUCHER`
- `amount`, `disclosureLag`, `traceability`, `coordinationRisk`
- `targetContest`, `issueDomain`, `time`
- `legalRisk`, `reputationalRisk`, `expectedInfluenceReturn`

## 3. Scenario Catalog

The catalog should be organized as scenario families so batch reports can compare baseline influence systems against reform systems.

### Baseline Influence Systems

- `open-access-lobbying`: direct access, ordinary disclosure lag, no public financing, modest enforcement.
- `budgeted-disclosed-lobbying`: LDA-like reporting, finite lobby budgets, channel allocation, and public backlash.
- `high-salience-low-disclosure`: high media attention but weak beneficial-owner visibility.
- `low-salience-technical-rulemaking`: technical agency rulemaking with high information asymmetry and weak public attention.
- `procurement-capture-baseline`: firms lobby for contracts, favorable procurement specifications, or enforcement forbearance.

### Strategic Lobbying Channels

- `direct-pressure-dominant`: access meetings, drafting help, committee/staff pressure.
- `agenda-access-dominant`: spending mainly buys issue priority, procedural timing, and bottleneck access.
- `information-distortion-dominant`: commissioned research, selective technical claims, comment manipulation.
- `public-campaign-dominant`: ad campaigns, earned media, astroturf, public-opinion pressure.
- `litigation-threat-dominant`: delay, injunction threats, settlement pressure, and judicial review risk.
- `campaign-finance-dominant`: hard money, PAC giving, independent expenditures, fundraising access.
- `dark-money-dominant`: opaque intermediaries with lower traceability and delayed public backlash.
- `revolving-door-dominant`: hiring former officials, implicit future job incentives, and access networks.

### Regulatory Capture

- `agency-expertise-dependence`: understaffed regulator depends on industry-provided data.
- `comment-flood-capture`: genuine comments are diluted by template or astroturf campaigns.
- `guidance-document-capture`: low-visibility guidance shifts practical enforcement without visible legislation.
- `enforcement-forbearance`: lobbying reduces inspections, penalties, or referral intensity.
- `procurement-specification-capture`: lobbying shapes specifications before public procurement competition.
- `appointment-and-staffing-capture`: lobby influence affects appointments, staffing, and agency priorities.

### Campaign Finance And Public Financing

- `large-donor-dependence`: candidates spend more time fundraising and respond more to high-dollar donors.
- `super-pac-saturation`: independent expenditure spending changes perceived electoral threat.
- `small-donor-matching`: public match increases small donor value and reduces large donor dependence.
- `democracy-vouchers`: voucher allocations produce public financing and broader participation.
- `public-financing-plus-dark-money`: public financing competes against outside independent spending.
- `contribution-caps-with-evasion`: caps shift money into independent or nonprofit channels.

### Anti-Capture Reforms

- `real-time-transparency`: immediate disclosure of contacts, spend, clients, and issue targets.
- `beneficial-owner-disclosure`: dark money traceability is increased, but laundering attempts remain possible.
- `cooling-off-ban`: former officials lose access value for a fixed period.
- `lobbying-ban-for-covered-officials`: stronger restriction with higher legal challenge risk.
- `blind-regulatory-review`: officials see public-interest and technical records before lobby identity.
- `public-advocate`: independent public-interest actor counters technical claims and information distortion.
- `audit-and-sanctions`: risk-weighted enforcement with sanctions and repeat-offender escalation.
- `anti-astroturf-authentication`: comment systems distinguish genuine public comments from coordinated scripts.
- `defensive-lobby-cap`: limits defensive anti-reform spending by affected lobby groups.

### Stress And Combined Cases

- `adaptive-lobby-learning`: groups switch channels based on returns.
- `reform-threat-mobilization`: strong public reform proposals trigger defensive lobbying.
- `watchdog-surge`: investigative visibility increases backlash and enforcement referrals.
- `agency-budget-cut`: low public capacity increases dependence on industry information.
- `polarized-public-low-trust`: public backlash signals are weaker because trust is degraded.
- `full-anti-capture-bundle`: transparency, enforcement, public financing, public advocate, blind review, cooling-off, and dark-money disclosure combined.
- `bundle-with-evasion`: same bundle, but lobbies can shift to less regulated channels.

## 4. Metrics

### Capture And Public-Interest Outcomes

- `captureIndex`: combined score from private gain, policy/rule movement toward lobby preference, weak public value, and low visibility.
- `publicInterestScore`: true public benefit, genuine public support, and low concentrated harm.
- `privateGainRatio`: private gain divided by public benefit, with bounded denominator.
- `policyDistortion`: distance between public-interest optimum and final policy/rule.
- `regulatoryDrift`: movement from statutory/public-interest mandate toward regulated-party preference.
- `enforcementForbearanceRate`: expected enforcement actions avoided after influence spending.
- `procurementBiasIndex`: award/specification movement toward connected firms.
- `concentratedHarmPassageRate`: harmful outcomes that survive process.

### Money And Strategy

- `lobbySpendPerContest`
- `spendShareDirectAccess`
- `spendShareAgendaAccess`
- `spendShareInformationDistortion`
- `spendSharePublicCampaign`
- `spendShareLitigationThreat`
- `spendShareCampaignFinance`
- `spendShareDarkMoney`
- `spendShareRevolvingDoor`
- `defensiveReformSpendShare`
- `captureReturnOnSpend`
- `publicBenefitPerInfluenceDollar`
- `channelSwitchRate`
- `budgetEscalationRate`
- `evasionShiftRate`

### Campaign Finance

- `largeDonorDependence`
- `smallDonorShare`
- `voucherParticipationRate`
- `publicMatchShare`
- `independentExpenditurePressure`
- `darkMoneyTraceability`
- `fundraisingTimeBurden`
- `candidatePolicyDebt`
- `donorInfluenceGini`

### Information Environment

- `publicPreferenceDistortion`
- `commentRecordDistortion`
- `astroturfShare`
- `technicalUncertaintyExploited`
- `mediaCaptureIndex`
- `transparencyBacklash`
- `sourceCredibilityDecay`
- `genuinePublicSignalRecovery`

### Revolving Door

- `formerOfficialAccessPremium`
- `coolingOffViolationRisk`
- `postGovernmentOfferInfluence`
- `agencyStaffChurnCapture`
- `coveredOfficialDisclosureCompleteness`
- `revolvingDoorNetworkConcentration`

### Reform Performance

- `antiCaptureSuccessRate`
- `detectionRate`
- `reportingErrorDetectionRate`
- `campaignSanctionIncidence`
- `auditFalseNegativeRate`
- `auditFalsePositiveRate`
- `sanctionDeterrence`
- `repeatOffenderRate`
- `administrativeCostIndex`
- `legitimateAdvocacyChillRate`
- `constitutionalChallengeDelay`
- `implementationFeasibilityScore`

### Reporting Scores

Keep composite scores transparent and secondary to raw metrics:

- `captureControlScore`: lower capture, lower private-gain ratio, lower preference distortion, lower enforcement forbearance.
- `representationScore`: higher public alignment, higher small donor/voucher participation, lower donor influence concentration.
- `reformFeasibilityScore`: lower admin cost, lower false positives, lower litigation delay, higher enforcement capacity.
- `directionalScore`: average of capture control, representation, and feasibility, reported only as a navigational summary.

## 5. Validation Data Sources

Use empirical data for scale, distributions, and plausibility checks. Do not claim the simulation estimates causal effects from these sources alone.

### Federal Lobbying And Disclosure

- [LDA.gov](https://lda.gov/) for LD-1 registrations, LD-2 quarterly activity reports, and LD-203 contribution reports through search and REST API download. Use for lobbying clients, registrants, issue codes, spend, and covered-position disclosure fields.
- [U.S. Senate downloadable lobbying databases](https://www.senate.gov/legislative/Public_Disclosure/database_download.htm) for historical LDA bulk files by year/quarter.
- [House Lobbying Disclosure](https://lobbyingdisclosure.house.gov/) for LDA guidance, filing deadlines, contribution reporting rules, registration thresholds, and compliance context.
- [GAO lobbying disclosure compliance reports](https://files.gao.gov/reports/GAO-25-107523/index.html) for audit-compliance benchmarks, prior covered official disclosure checks, contribution-report issues, and self-reporting limits.

### Campaign Finance And Political Spending

- [FEC browse and bulk campaign finance data](https://www.fec.gov/data/browse-data/?cf=phome) for candidate/committee summaries, individual contributions, independent expenditures, electioneering communications, communication costs, leadership PACs, and lobbyist bundled contributions.
- [FEC API](https://api.open.fec.gov/developers/) for programmatic campaign finance queries where an API key is available.
- [FollowTheMoney APIs](https://followthemoney.org/our-data/apis/) for state-level campaign donor data, subject to account and license limits.
- State and local campaign finance boards for public financing, matching funds, and enforcement records.

### Public Financing And Democracy Vouchers

- [Seattle Democracy Voucher program data](https://www.seattle.gov/democracyvoucher/program-data/distributed-voucher-funds-and-program-data) for voucher assignments, candidate totals, and historical-data contact path.
- [New York City Campaign Finance Board matching funds program](https://www.nyccfb.info/program/) for small-donor match structure, independent expenditure reporting, audits, penalties, and public-funds payment data.

### Legislative And Voting Baselines

- [Voteview data](https://voteview.uga.edu/data) for roll-call votes, NOMINATE ideology scores, and party/coalition structure.
- [govinfo Bill Status XML bulk data](https://www.govinfo.gov/bulkdata/BILLSTATUS/resources/readme.html) and Congress.gov/govinfo bill histories for introduced/referred/passed/enacted bill attrition and issue-domain timing.

### Regulatory And Agency Baselines

- [Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1) for proposed rules, final rules, agencies, topics, and publication timing. Treat FederalRegister.gov as an access layer and verify legal-critical text against official govinfo PDFs when needed.
- [Regulations.gov API](https://open.gsa.gov/api/regulationsgov/) for documents, dockets, comments, and comment-search data.
- [Reginfo.gov OIRA review data](https://mobile.reginfo.gov/public/do/eoPackageMain) for EO 12866 review timing and regulatory review status.
- [USAspending API](https://api.usaspending.gov/docs/endpoints) for agency spending, award recipients, contract/grant flows, and procurement-capture proxy variables.

### Watchdog And Enrichment Sources

- OpenSecrets/Revolving Door data, LegiStorm, agency calendars, inspector general reports, enforcement releases, and manually curated investigative datasets can enrich network validation. Treat these as secondary because access, licensing, and field coverage vary.
- Court dockets and major litigation trackers can calibrate litigation-delay scenarios, but the MVP should use simple delay/cost distributions before building a legal-data importer.

## 6. Implementation Milestones

### Milestone 0: Repo scaffold and design document

- Create the package tree, Makefile, README, `docs/odd-model.md`, and seed fixtures.
- Copy/adapt `Values` and basic report scaffolding.
- Define the first `WorldSpec`, `Scenario`, and deterministic seeded run.
- Done when `make test` and `make run ARGS="--scenario open-access-lobbying --seed 1"` produce a minimal report.

### Milestone 1: Core actor and money-flow model

- Implement `LobbyOrganization`, `InterestClient`, `PublicOfficial`, `Regulator`, `Candidate`, `EnforcementAgency`, `BudgetAccount`, `MoneyFlow`, and `WorldState`.
- Implement hard money, PAC, independent expenditure, dark money, public match, and voucher money-flow types.
- Add tests for budget conservation, disclosure traceability, and source/recipient ledger consistency.

### Milestone 2: Lobby strategy and influence channels

- Adapt the base `BudgetedLobbyingProcess` into `LobbyAllocationEngine`.
- Implement direct access, agenda access, information distortion, public campaign, litigation threat, campaign finance, dark money, and revolving-door channels.
- Add channel-return memory and adaptive strategy switching.
- Done when a batch run can show channel spend shares, capture return on spend, and defensive reform spend share.

### Milestone 3: Target arenas

- Implement `LegislativeArena`, `RulemakingArena`, `ElectionArena`, `ProcurementArena`, `LitigationArena`, `EnforcementArena`, and `PublicInformationArena`.
- Make `PolicyContest` generic enough to represent bills, rules, guidance, procurement, enforcement priorities, and campaign outcomes.
- Keep arena rules simple and inspectable. The first version should be comparative, not realism-heavy.

### Milestone 4: Public information distortion and regulatory capture

- Implement perceived versus true public support.
- Add astroturf/comment flooding, technical uncertainty, media attention, and source credibility.
- Add agency expertise dependence, staff capacity, rulemaking delay, enforcement forbearance, and procurement-specification capture.
- Done when low-salience technical rulemaking behaves differently from high-salience electoral issues.

### Milestone 5: Anti-capture reform systems

- Implement transparency systems, real-time disclosure, beneficial-owner disclosure, cooling-off periods, lobbying bans, public financing, democracy vouchers, public advocates, blind review, anti-astroturf authentication, and enforcement agencies.
- Add defensive spending against anti-lobbying reforms as a first-class strategy, not a special bill flag.
- Include false positives, legitimate-advocacy chilling, administrative cost, enforcement backlog, and litigation delay.

### Milestone 6: Scenario catalog and campaign runner

- Port the scenario catalog/reporting pattern from the congressional simulator.
- Add scenario families listed above.
- Produce CSV and Markdown reports with raw metrics, scenario summaries, weighted cases, and source provenance.
- Done when `make campaign` writes a reproducible report under `reports/`.

### Milestone 7: Empirical bridge and calibration

- Build a `DataSourceRegistry` and `CalibrationTargetCatalog`.
- Add importers or fixture converters for LDA, FEC, Federal Register, Regulations.gov, Voteview, govinfo, Seattle vouchers, NYC matching funds, and USAspending.
- Start with benchmark ranges and distribution checks: spend distributions, issue-domain mix, disclosure lag, campaign finance concentration, rulemaking duration, comment volume, and audit failure rates.
- Done when `make validate` explains which metrics are calibrated, which are only plausibility screened, and which remain synthetic.

### Milestone 8: Hardening and paper-ready artifacts

- Add seed robustness, scenario ablations, sensitivity sweeps, and report manifests.
- Add tests for deterministic seeds, budget conservation, disclosure lag, enforcement sanctions, adaptive strategy learning, and reform bundle interactions.
- Write `docs/validation.md`, `docs/scenario-catalog.md`, and an ODD+D style model appendix.
- Maintain a Regulation & Governance submission path with word-count checks, a Wiley-template wrapper, supplement-ready separation between article claims and reproducibility artifacts, and a standalone submission ZIP compile check.
- Keep the review bundle tied to an explicit release tag, with CI verifying paper builds, committed generated artifacts, and release-tag exactness for publication-readiness tags.
- Package an anonymous/shareable archive if the paper is retargeted to a double-blind venue.

Status: implemented for the public review bundle. Future work should focus on stronger empirical panels, external archival DOI minting if required by the target venue, and domain-specific validation extensions rather than rebuilding the paper workflow from scratch.

## 7. Code To Copy Or Adapt From Existing Simulator

### Copy with light adaptation

- `congresssim.util.Values`: keep range validation, clamping, and simple numeric guardrails.
- `MetricDefinition`, `ScenarioReport`, `MetricsAccumulator`, and `CampaignRunner` reporting conventions: preserve the discipline of raw metrics plus transparent directional summaries.
- Scenario catalog registration pattern: keep named scenario keys and explicit scenario lists for campaign batches.

### Adapt heavily

- `LobbyGroup.java`: split into `LobbyOrganization`, `InterestClient`, `Lobbyist`, `BudgetAccount`, and `StrategyMemory`. Keep issue preferences, budgets, defensive multiplier, information bias, public campaign skill, capture strategy, and mismatch tolerance as starting concepts.
- `LobbyCaptureStrategy.java`: expand from six strategies into a channel taxonomy: direct access, agenda access, information distortion, public campaign, litigation threat, campaign finance, dark money, revolving door, procurement shaping, enforcement forbearance, and defensive reform blocking.
- `BudgetedLobbyingProcess.java`: convert the core loop into `LobbyAllocationEngine`. Reuse finite budgets, spend intent, channel shares, defensive anti-reform spending, public financing/public advocate/blind review effects, adaptive strategy updates, return signals, budget multipliers, issue multipliers, and channel-return memory. Remove the assumption that all effects mutate a `Bill`.
- `LobbyAuditProcess.java`: convert into `EnforcementAgency` plus `AuditQueue`. Reuse audit probability, risk weighting, failure threshold, sanctions, trust decay, reward for public-interest behavior, and reversal/blocked-action logic. Extend it to lobby organizations, public officials, agencies, campaigns, and regulated firms.
- `LobbyTransparencyProcess.java`: convert into `TransparencySystem`. Reuse disclosure strength and backlash, but add disclosure lag, beneficial ownership, contact logs, dark-money traceability, and strategic laundering.
- `LobbyCaptureScoring.java`: keep the idea of capture risk and public-interest scoring, but make scoring target-agnostic across policy, rulemaking, procurement, elections, and enforcement.

### Do not copy as central mechanics

- Do not make `Bill` the universal state object. Use `PolicyContest` and arena-specific records.
- Do not make `LegislativeProcess` the top-level abstraction. Use `InfluenceArena` and `LobbyAllocationEngine`.
- Do not let voting outcomes be the primary success metric. Capture may occur through rule text, enforcement priorities, procurement rules, litigation delay, staff incentives, or public-information distortion without any visible floor vote.
- Do not treat public financing or democracy vouchers as a single pressure correction. They need explicit candidates, contributors/voucher users, public funds, outside spending, and donor-dependence effects.

### First copied file set

Start by copying these into the new namespace and immediately renaming/reframing them:

- `../Congress Institutional Simulator/src/main/java/congresssim/util/Values.java` -> `src/main/java/lobbycapture/util/Values.java`
- `../Congress Institutional Simulator/src/main/java/congresssim/model/LobbyCaptureStrategy.java` -> `src/main/java/lobbycapture/strategy/InfluenceChannel.java`
- `../Congress Institutional Simulator/src/main/java/congresssim/institution/BudgetedLobbyingProcess.java` -> reference only while writing `LobbyAllocationEngine.java`
- `../Congress Institutional Simulator/src/main/java/congresssim/institution/LobbyAuditProcess.java` -> reference only while writing `EnforcementAgency.java`
- `../Congress Institutional Simulator/src/main/java/congresssim/institution/LobbyTransparencyProcess.java` -> reference only while writing `TransparencySystem.java`
- `../Congress Institutional Simulator/src/main/java/congresssim/simulation/ScenarioReport.java` -> `src/main/java/lobbycapture/metrics/ScenarioReport.java`
- `../Congress Institutional Simulator/src/main/java/congresssim/experiment/CampaignRunner.java` -> `src/main/java/lobbycapture/reporting/CampaignRunner.java`

The first implementation slice should prove this model can answer one core question: when organized interests face a meaningful anti-capture reform threat, do they shift from ordinary policy capture to defensive reform blocking, and which reforms remain effective after that adaptation?
