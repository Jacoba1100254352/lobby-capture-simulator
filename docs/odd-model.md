# ODD Model Description

This document is the supporting-information model description for the Lobby Capture Simulator. It follows the spirit of the ODD protocol: purpose, entities, state variables, process overview, scheduling, design concepts, initialization, inputs, submodels, and outputs.

## Purpose

The model compares how organized interests allocate influence budgets under ordinary policy capture opportunities and under anti-capture reform threats. Its main question is whether reforms reduce capture or shift influence into less visible channels. It is a mechanism model, not a causal estimate of any single statute, agency rule, or campaign-finance law.

## Entities and State Variables

### Lobby Organization

Lobby organizations are the central adaptive actors.

- Identity and scope: `id`, name, issue-domain preferences, baseline influence intensity.
- Budget state: total budget, channel-specific accounts, donor/client replenishment, defensive reform budget, operational disclosure lag, source-specific lobbying and campaign visibility lags, traceability.
- Capability state: direct access capital, technical expertise, public campaign skill, information-bias skill, astroturf skill, litigation skill, revolving-door network strength, disclosure-avoidance skill.
- Adaptation state: channel return memory, issue-specific funding multipliers, evasion profile, reform-threat sensitivity, defensive spending multiplier.
- Output state: spend records, money-flow records, influence-network paths, observed capture, hidden capture, total influence distortion, hidden influence, influence preservation, messenger substitution, venue substitution, evasion shift, defensive spending, and administrative burden.

### Interest Client and Funding Source

Interest clients replenish lobby budgets when expected private gain, regulatory exposure, procurement exposure, or reform threat justifies spending.

- Client state: issue domain, expected private gain, exposure to contests, secrecy preference, reputational risk tolerance.
- Funding-source state: source type, amount, traceability, disclosure lag, legal risk, reputational risk, contest link.
- Flow state: source-to-lobby transfers are recorded in the contribution ledger and later summarized as donor concentration, large-donor dependence, dark-money share, public-financing share, and traceability.

### Public Official, Regulator, Candidate, and Enforcement Agency

Target institutions define the contest arena and reform controls.

- Public officials: access susceptibility, agenda susceptibility, public backlash sensitivity.
- Regulators: queue pressure, technical review capacity, rulemaking susceptibility, enforcement attention.
- Candidates: campaign finance susceptibility, public-financing uptake, voucher participation.
- Enforcement agencies: audit probability, enforcement budget, sanction strength, false-positive cost, appeal delay, backlog.

### Watchdog and Public Advocate

Watchdogs and public advocates provide countervailing monitoring and review capacity.

- Watchdog state: attention budget, monitoring priority by issue, detection support, public-signal amplification.
- Public-advocate state: review capacity, blind-review strength, comment-record filtering, technical counterexpertise.

### Policy Contest and Arena

A policy contest is the unit of resolution. It can represent legislation, agency drafting, notice-and-comment rulemaking, enforcement priority, procurement, litigation posture, election pressure, or anti-capture reform.

- Contest state: issue domain, arena type, public benefit, private gain, baseline capture risk, public salience, technical complexity, reform relevance, procurement exposure, enforcement exposure.
- Arena state: susceptibility parameters for election, legislative, rulemaking, enforcement, litigation, procurement, and public-information arenas.
- Docket state for rulemaking: comment volume, template saturation, authentication confidence, technical-claim credibility, unique-information share, procedural acknowledgement, review burden, substantive uptake.

### Reform Regime

The reform regime changes channel costs, visibility, and enforcement.

- Transparency controls: disclosure strength, real-time contact transparency, machine-readable meeting logs, contact logs, beneficial-owner disclosure, dark-money disclosure, and venue-shifting detection.
- Participation controls: public financing, democracy vouchers, public-interest representation funds, contribution limits, public advocates, and blind review.
- Employment and access controls: hard lobbying budgets, lobbying bans, cooling-off rules, revolving-door restrictions, and procurement firewalls.
- Process controls: comment-authenticity rules, anti-astroturf authentication, randomized audits, sanctions, enforcement budgets, appeal delay, defensive-spending caps, constitutional challenge risk, administrative cost, and false-positive cost.

## Process Overview and Scheduling

Each simulation tick resolves one selected policy contest. Report runners aggregate many contests across many runs.

1. Select a contest from the scenario contest mix using the seeded random source.
2. Replenish lobby budgets through client funding when expected private gain, exposure, secrecy needs, or reform threat justify additional money.
3. For each lobby organization, compute substitution pressure and choose channel allocations subject to channel budgets and reform controls.
4. Apply channel effects to the contest state: public support, public benefit, private gain, agenda pressure, information distortion, campaign-finance pressure, dark-money influence, litigation threat, revolving-door influence, intermediary-sponsored expertise or association routing, technical comment quality, defensive anti-reform pressure, and hidden influence.
5. Convert channel allocations into influence-network paths linking funders, lobby organizations, intermediaries, officials, regulators, procurement venues, comment channels, and substitute venues.
6. If the contest has a rulemaking docket, generate and triage public comments into unique content, organized technical content, template saturation, and astroturf or misattributed comments.
7. Resolve the contest in its arena by combining contest vulnerability, arena susceptibility, channel pressure, network opacity, rulemaking/procurement friction, reform controls, public backlash, and stochastic noise.
8. Apply enforcement detection and sanctions. Detection can reverse or reduce a capture outcome and imposes evasion penalties.
9. Update lobby strategy memory, issue-specific funding multipliers, regulator attention, watchdog focus, adaptation speed, and reform-decay pressure.
10. Record metrics for the scenario report and manifest.

## Design Concepts

- Budget scarcity: influence is allocated across channels rather than applied as a scalar.
- Channel substitution: when one channel becomes costly or visible, actors shift to adjacent routes that preserve messengers, relationships, or objectives.
- Hidden influence: reforms can reduce observed capture while preserving influence capacity in less visible channels.
- Network legibility: the model distinguishes visible channel mix from funder-to-lobby-to-intermediary-to-official path opacity, because a disclosure surface can improve while the actual influence path becomes harder to inspect.
- Warning-aware reform scoring: a reform that lowers observed capture while increasing total distortion is flagged as a distortion failure; a reform that lowers observed capture while increasing hidden capture, hidden influence, or substitution risk is flagged as a substitution warning.
- Defensive reform spending: anti-capture reform threats can mobilize lobbying that targets the reform itself.
- Information asymmetry: rulemaking and low-salience technical contests are more vulnerable to expertise capture and comment-record distortion.
- Public backlash: transparency and public salience can reduce capture pressure when visible influence generates backlash.
- Enforcement deterrence: evasion is valuable only if opacity gains exceed expected detection, sanctions, legal cost, and disclosure cost.
- Adaptive memory: successful channels receive higher future allocation weight; failed or detected channels lose weight.

## Initialization

Scenarios define lobby organizations, interest clients, contest mixes, reform regimes, channel incentives, arena susceptibility, evasion freedom, and adaptation strength. Report builds default to the committed normalized snapshot under `data/snapshots/2024-env/normalized/` so ignored live-fetch outputs cannot silently change submitted artifacts. `LOBBY_CAPTURE_CALIBRATION_DIR` may point to another normalized calibration directory for exploratory runs, while embedded fixtures remain the fallback for parser tests and offline model construction. Seeded random sources make report runs reproducible.

Main report targets use fixed run designs. Each run has an independent deterministic seed offset, and reports include sample standard deviations for capture, hidden influence, and total influence distortion across runs.

- Campaign snapshot: 40 runs, 80 contests per run, seed 42.
- Mechanism comparison: 40 runs, 80 contests per run, seed 542.
- Sensitivity snapshot: 30 runs, 70 contests per run, seed 142.
- Ablation snapshot: 40 runs, 80 contests per run, seed 242.
- Interaction snapshot: 25 runs, 60 contests per run, seed 342.
- Portfolio screen: 35 runs, 70 contests per run, seed 442.

Each report manifest records the command, seed, run count, contest count, runtime provenance, Git state, and calibration checksum. The committed review artifacts use a stable runtime-provenance label so Java 21 CI and local Java runtimes do not rewrite otherwise identical report snapshots.

## Input Data and Calibration Mapping

External data constrain plausible ranges and schema behavior. They do not identify causal reform effects.

- LDA rows constrain issue funding scale, registrant/client concentration, issue-domain mix, and the source timing input for the lobbying visibility-lag component. The model applies a public-visibility transform to avoid treating archived LDA row age as the same object as current public visibility. FEC, public-financing, and dark-money rows constrain a separate campaign visibility-lag component; the operational report metric keeps a blended lag for money-flow accounting.
- FEC rows constrain donor concentration, Schedule E outside-spending pressure, electioneering/communication-cost coverage, traceability, and large-donor dependence. Public-financing and dark-money bridge panels are loaded separately when present, so voucher, matching-fund, opaque-capacity, and Schedule I nonprofit-routing rows do not disappear into ordinary campaign receipts. Schedule I nonprofit-routing rows remain separate from super PAC, electioneering, communication-cost, capacity-proxy, and other outside-spending rows, and they are not treated as hidden-donor identity evidence.
- Federal Register and Regulations.gov rows constrain docket volume, comment authenticity, template saturation, and technical-claim credibility.
- USAspending rows constrain procurement-recipient and awarding-agency concentration. The archived USAspending bulk transaction summary supplies the preferred public transaction-history denominator for configured agencies, while the national-volume no-agency-filtered and balanced USAspending action panels remain diagnostic fallbacks. The normalized procurement-action schema also carries UEI, PIID, action date, competition type, number of offers, initial-award versus modification status, price-only, protest, exclusion, and firewall flags when USAspending transaction rows or the optional separate SAM.gov Contract Awards panel provide SAM/FPDS-style fields. The SAM path can use non-adjacent offset page-index strata for bounded synchronous refreshes or asynchronous JSON/CSV extract downloads for larger pulls; those rows are now most important for exclusions, offer counts, protest overlays, broader firewall coverage, and crosswalking USAspending modification coding.
- Intermediary rows constrain nonprofit, 527, association, and think-tank political-spend pressure and donor/source disclosure where IRS, ProPublica, OpenSecrets, or curated exports are configured.
- Revolving-door rows constrain former-official headcount, covered-position indicators, cooling-off intervals, source record IDs, position type, source URL coverage, match confidence, and source-weighted bridge pressure. The committed snapshot uses LDA-derived covered-position rows; a richer post-employment panel should replace or supplement it when a licensed/exported source is configured.
- Seattle voucher and public-financing benchmarks constrain participation and candidate uptake ranges.

The file `data/calibration/parameter-map.csv` records the intended low, middle, and high ranges, evidence class, source report, model target, and implementation status for each validation-facing quantity.

## Submodels

### Client Funding

Client funding is proportional to lobby issue preference, client exposure, issue scale, private gain, and reform-threat pressure, then clipped to the scenario maximum. Funding flows retain source type, traceability, lag, legal risk, reputational risk, and contest linkage. Large-donor dependence now blends the source panel's large-donor share with a donor-concentration index derived from top donor/client share and Herfindahl concentration.

### Channel Allocation

Lobby organizations allocate spend to direct access, agenda access, information distortion, public campaign, litigation threat, campaign finance, dark money, revolving door, think-tank/association intermediaries, and defensive reform spending. Channel weights combine the active strategy, issue preference, influence intensity, learned return memory, and evasion or reform-threat adjustments.

Current strategy-to-channel templates are deterministic share vectors before budget clipping:

| Strategy | Main intended route | Important secondary routes |
| --- | --- | --- |
| Direct access | meetings and official contact | agenda access, revolving-door access, intermediaries |
| Agenda access | rule/agenda positioning | direct access, technical information, litigation |
| Information distortion | technical claims and evidence framing | dark money, intermediaries, public campaign |
| Public campaign | salience and perceived support | dark money, technical information, intermediaries |
| Litigation threat | expected delay and legal risk | agenda access, revolving-door advice, intermediaries |
| Campaign finance | donor and outside-spending pressure | dark money, access, intermediaries |
| Dark money | opaque funding and pressure | public campaign, information distortion, intermediaries |
| Revolving door | relationship and employment incentives | access, agenda, intermediaries |
| Intermediary | sponsored expertise, associations, think tanks | dark money, information distortion, public campaign |
| Defensive reform | anti-reform lobbying | public campaign, litigation, dark money, intermediaries |

### Influence Network

Each channel allocation creates weighted influence-network paths from a lobby organization to the contest domain. Paths are typed by channel and scored for opacity, donor concentration, intermediary dependence, official access, procurement linkage, revolving-door linkage, comment mobilization, and venue shift. Scenario reports aggregate these into `networkOpacityIndex`, `donorNetworkConcentration`, `intermediaryCentrality`, `officialAccessCentrality`, `procurementNetworkExposure`, `revolvingDoorBridgeIndex`, `commentNetworkLoad`, `venueShiftNetworkLoad`, `networkLegibilityIndex`, `crossVenueDetectionIndex`, `participationProtectionIndex`, and `speechRestrictionRisk`.

These are synthetic path diagnostics. They do not claim to reconstruct observed social networks. Their purpose is to keep substitution visible when formal lobbying declines but influence moves through sponsored research, trade associations, procurement relationships, dark-money routes, consulting, litigation, or adjacent venues.

### Procurement Bridge

The main design and current package screens set the empirical procurement weight to zero. Simulated pressure, official access, reviews and enforcement continue to operate. The [procurement sensitivity](research/procurement-evidence.md) compares a legacy proxy, observed evidence only, bounded imputations and exclusion on common seeds. Unknown safeguards, protests, dated exclusions and selection evidence remain missing. The denominator for the one-offer level is 137 supported rows of 200. Comparing that level with the expected change following a reform would mix units. The separate [EPA reconciliation](../data/replication/epa/README.md) checks FY2024 signed transactions and modification identifiers. It supplies no historical vendor exclusion measure.

### Rulemaking Comment Triage

Rulemaking contests create dockets. Comment campaigns can produce genuine public comments, sponsored technical comments, templates, synthetic comments, or misattributed comments. The triage model estimates authenticity, duplicate compression, unique-information share, review burden, technical credibility, procedural acknowledgement, and substantive uptake.

### Substitution Engine

The substitution engine calculates a switch score from expected substitute influence, messenger credibility, anonymity value, venue overlap, intermediary fit, legal cost, disclosure cost, and setup time. It reports substitution pressure, influence preservation, hidden influence, messenger substitution, venue substitution, and net transparency gain.

Simplified pseudocode:

```text
if contest is anti-capture reform:
    strategy = DEFENSIVE_REFORM
else:
    access_pressure = f(contact_logs, lobbying_bans, cooling_off)
    campaign_pressure = f(public_financing, vouchers, contribution_limits)
    opacity_pressure = f(dark_money_disclosure, beneficial_owner, real_time_disclosure)
    comment_pressure = f(comment_authenticity, blind_review, public_advocate, enforcement)
    legal_pressure = f(legal_vulnerability, delay_value, litigation_shift)
    channel_pressure = pressure_for(current_strategy)
    switch_score = channel_pressure + anonymity + messenger + intermediary_fit + venue_overlap
                   - legal_cost - disclosure_cost - setup_time
    if switch_score crosses threshold:
        strategy = nearest_substitute(current_strategy)
```

Nearest-substitute routing intentionally favors intermediaries when visible access or comment routes bind but messenger credibility remains useful. This represents sponsored research, trade associations, expert coalitions, and issue institutes without treating them as direct registered lobbying.

The legacy comparison crosses three packages with the low, moderate and strong regimes. The rows use different seeds and can differ in adaptation, evasion and case mix.

| Mode | Purpose |
| --- | --- |
| Single-channel visible lobbying | Conventional visible-access baseline with substitution disabled. |
| Multi-channel without substitution | Multiple channels are available. The extra substitution terms are disabled. |
| Multi-channel with substitution | Adds rerouting and the response terms. Adaptation and evasion can also change. |

### Contest Resolution

Non-reform contests combine baseline capture risk, arena susceptibility, channel pressure, hidden substitution pressure, reform controls, public backlash, and bounded stochastic noise. Hidden influence partially leaks through reform controls, so a strong formal rule can still fail when influence preserves messenger credibility or moves venues. Anti-capture contests compare public reform pressure against defensive lobbying, litigation delay, and constitutional challenge risk.

Simplified non-reform resolution:

```text
channel_pressure = weighted(information, campaign_finance, revolving_door, litigation)
rulemaking_friction = f(comment_network_load, template_saturation, technical_complexity,
                       comment_distortion, anti_astroturf, blind_review)
procurement_pressure = f(procurement_network_exposure, official_access, revolving_door_bridge,
                         blind_review, enforcement)
hidden_pressure = weighted(hidden_influence, influence_preserved, venue_substitution,
                           messenger_substitution, network_opacity, intermediary_centrality)
reform_control = weighted(transparency, enforcement, public_advocate, blind_review,
                          campaign_finance_counterweight, anti_astroturf, cooling_off,
                          regulator_attention, watchdog_focus)
control_leakage = 1 - weighted(hidden_influence, influence_preserved, venue_substitution,
                               network_opacity, venue_shift_load)
capture_pressure = contest_risk + arena_susceptibility + channel_pressure + hidden_pressure
                   + technical_complexity + rulemaking_friction + procurement_pressure
                   - reform_control * control_leakage
                   - public_backlash + stochastic_noise
captured_before_audit = capture_pressure >= threshold
detection_probability = f(audit, enforcement, transparency, watchdogs, attention,
                          dark_money, hidden_influence, appeals_delay)
sanctions can reverse captured_before_audit
```

### Enforcement

Enforcement probability increases with audit rate, enforcement budget, sanctions, public visibility, and evasion legal risk. Detected capture attempts can be reduced or reversed and generate penalties that affect future adaptation.

## Outputs

Scenario reports include:

- pooled capture among eligible contests (C/E), its per-generated-contest frequency (C/N), counts and the eligible share E/N;
- hidden capture index;
- total influence distortion;
- substitution risk;
- multi-seed robustness standard deviations for capture, hidden influence, and total distortion;
- reform enactment among reform opportunities (A/R), where R = N − E;
- channel spend shares;
- visible lobbying spend share;
- intermediary spend share;
- defensive reform spending;
- hidden influence and influence preservation;
- messenger, venue, and evasion substitution;
- public-preference distortion;
- comment authenticity, template saturation, compression, and substantive uptake;
- comment flooding;
- dark-money traceability and donor concentration;
- revolving-door influence;
- technical rulemaking distortion;
- procurement bias;
- influence-network opacity, legibility, donor concentration, intermediary centrality, official-access centrality, procurement exposure, revolving-door bridge strength, comment-network load, venue-shift load, cross-venue detection, participation protection, and speech-restriction risk;
- enforcement capacity, broad capture detection, narrow reporting-error detection, campaign sanction incidence, broad capture sanctions, and backlog;
- Wilson intervals for binomial capture and reform-success outcomes.

The article compares pooled C/E on paired runs. The [outcome contract](research/export-contract-v2.md) specifies undefined rates, run variability and propagation through the composites. The [paired design](research/switching-design.md) holds contests and shocks fixed, separates rerouting from the additional pressure terms and retains a sequential-draw sensitivity. The older package screen also reports `totalInfluenceDistortion`. If observed capture falls while total distortion rises, the validation audit treats the row as an apparent-success distortion failure. If observed capture falls while hidden influence, hidden capture, or substitution risk rises, the row is reported as a substitution warning. If visible lobbying falls while hidden diagnostics or channel movement worsen without lower observed capture, the row is reported as a visible-channel warning. Network opacity, venue shifting, and channel-network load are still reported, but rows with channel movement and no higher distortion are classified as channel-shift tradeoffs.

Generated paper tables and figures are derived from committed report CSVs. The full report snapshots, portfolio screen, source moments, source-panel inventory, validation summary, substitution audit, paper-layout audit, and calibration queue remain in the repository and are included in the Wiley submission support bundle.

## Known Boundaries

The review model is strongest as a comparative mechanism prototype. The 2024 EPA/ENV source snapshot is not yet representative for hidden-donor identity evidence, all-organization nonprofit-routing networks, public-financing panels, intermediary networks, or SAM/FPDS procurement coding crosswalks. The archived USAspending bulk summary and procurement benchmark crosswalk improve the public procurement denominator, but calibrated procurement-modification capture claims still require SAM/FPDS coding reconciliation, protest/exclusion/firewall overlays, and independent causal calibration evidence. The revolving-door bridge now uses LDA-derived covered-position rows, but that is narrower than a true post-employment movement panel. The intermediary panel remains bounded by local campaign-intermediary rows, capacity proxies, IRS 527 rows, and the separate top-EIN Schedule I slice unless broader documented exports are configured. Strong-formal-control scenarios are used as comparison points, so the paper emphasizes total distortion, substitution diagnostics, network-path diagnostics, and robustness fields rather than definitive reform rankings.
