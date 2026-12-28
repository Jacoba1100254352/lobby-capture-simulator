# Lobby Capture Simulator

The [version 2 outcome contract](docs/research/export-contract-v2.md) separates capture among eligible contests, capture per generated contest and enactment among reform contests. The [paired experiment](docs/research/switching-design.md) tests what the historical package comparisons leave unresolved.

The [mechanism article](paper/sections/reggov-body.tex) separates moving a fixed payment from assigning a return to the switch. In the common-policy experiment, moving money alone eroded the moderate reform's simulated advantage by 7.00 percentage points and widened the strong reform's advantage by 2.72 points. The [estimates and intervals](reports/article-claim-evidence.csv), [replication instructions](docs/research/replication-README.md) and [submission status](docs/submission-strategy.md) cover the same article. The [EPA crosswalk](data/replication/epa/README.md) and [90-submission pilot](data/replication/comments/README.md) document evidence quality separately.

Standalone Java simulation focused on lobbying, money in politics, regulatory capture, and anti-capture reforms.

This repository implements the Lobby Capture Simulator described in `PROJECT_PLAN.md`. It treats lobby organizations as strategic budget allocators across influence channels, then resolves outcomes in legislative, rulemaking, election, procurement, litigation, enforcement, and public-information arenas.

## Run

```sh
make test
make run ARGS="--list"
make run ARGS="--scenario reform-threat-mobilization --runs 10 --contests 30 --seed 7"
make campaign
make mechanism-comparison
make sensitivity
make ablation
make interactions
make portfolio
make source-moments
make validate
make calibration-queue
make snapshot-2024-env
make tables
make figures
make scrub-copy-suffix-artifacts
make paper
make paper-word-count
make wiley-template
make wiley-tex-deps
make paper-wiley
make submission-package
make paper-artifacts
make paper-artifacts-check
make wiley-submission-form-readiness-audit
make github-ci-status-audit
make external-finalization-checklist
```

`make campaign` writes:

- `reports/lobby-capture-campaign.csv`
- `reports/lobby-capture-campaign.md`

`make mechanism-comparison` writes:

- `reports/lobby-capture-mechanism-comparison.csv`
- `reports/lobby-capture-mechanism-comparison.md`

`make sensitivity` writes:

- `reports/lobby-capture-sensitivity.csv`
- `reports/lobby-capture-sensitivity.md`

`make ablation` writes:

- `reports/lobby-capture-ablation.csv`
- `reports/lobby-capture-ablation.md`

`make interactions` writes:

- `reports/lobby-capture-interactions.csv`
- `reports/lobby-capture-interactions.md`

`make portfolio` writes:

- `reports/lobby-capture-portfolio.csv`
- `reports/lobby-capture-portfolio.md`

Each report run also writes a `*.manifest.json` sidecar with seed, runs, contests, command, runtime provenance, source Git state, and calibration checksum. The committed review artifacts use a stable runtime-provenance label so Java 21 CI and local Java runtimes do not rewrite otherwise identical report snapshots. The Git-state field excludes tracked generated reports, paper tables, paper figures, and the pinned 2024-env snapshot outputs so rerunning the report suite does not falsely mark later manifests dirty because earlier generated artifacts changed. `make validate` compares committed report snapshots against benchmark plausibility ranges and writes:

- `reports/validation-summary.csv`
- `reports/validation-summary.md`

Validation now also reads `data/calibration/parameter-map.csv`, which classifies targets as observed, inferred, proxy, sectoral, or judgmental. The parameter map is the bridge from the Deep Research reports to simulator metrics.

`make source-moments` writes direct diagnostics from normalized source tables:

- `reports/source-moments.csv`
- `reports/source-moments.md`

`make calibration-queue` classifies validation misses and partial overlaps into model-tuning, metric-split, source-moment, scenario-coverage, scale-alignment, or benchmark-review work.

The fetch scripts seed normalized local calibration data from tracked fixtures:

```sh
./scripts/fetch-lda.sh
./scripts/fetch-fec.sh
./scripts/fetch-regulatory.sh
./scripts/fetch-usaspending.sh
./scripts/fetch-revolving-door.sh
./scripts/fetch-public-financing.sh
./scripts/fetch-intermediaries.sh
```

## Data Credentials

`.env.example` lists every configured source variable. Copy it to `.env` and fill in private values there; `.env` is ignored by git and the fetch scripts load it automatically.

Credential and source-access links:

- LDA API key: <https://lda.gov/api/register/>
- FEC/OpenFEC API key: <https://api.data.gov/signup/>
- Regulations.gov API key: <https://api.data.gov/signup/>
- Regulations.gov API docs: <https://open.gsa.gov/api/regulationsgov/>
- USAspending API docs: <https://api.usaspending.gov/docs/endpoints> (no key currently required)
- SAM.gov public APIs: <https://open.gsa.gov/api/>
- Reginfo.gov EO 12866 meeting logs (no key): <https://www.reginfo.gov/public/do/eom12866Search>
- OpenSecrets API/account access: <https://www.opensecrets.org/api/admin/index.php>
- ProPublica Nonprofit Explorer API: <https://projects.propublica.org/nonprofits/api>
- LegiStorm API/account access: <https://www.legistorm.com/api.html>

Optional live normalization uses the same output schemas. You can pass an explicit local CSV/URL, or let the scripts query their upstream source-native APIs:

```sh
LDA_LIVE_CSV=/path/to/lda.csv ./scripts/fetch-lda.sh --live
FEC_LIVE_URL=https://example.org/fec.csv ./scripts/fetch-fec.sh --live
REGULATORY_LIVE_CSV=/path/to/dockets.csv ./scripts/fetch-regulatory.sh --live
USASPENDING_LIVE_CSV=/path/to/awards.csv ./scripts/fetch-usaspending.sh --live
REVOLVING_DOOR_LIVE_CSV=/path/to/revolving-door.csv ./scripts/fetch-revolving-door.sh --live
PUBLIC_FINANCING_LIVE_CSV=/path/to/public-financing.csv ./scripts/fetch-public-financing.sh --live
INTERMEDIARY_LIVE_CSV=/path/to/nonprofit-association-panel.csv ./scripts/fetch-intermediaries.sh --live
SAM_CONTRACT_AWARDS_LIVE_CSV=/path/to/sam-contract-awards-export.csv ./scripts/run-2024-env-live-snapshot.sh

LDA_API_KEY=... ./scripts/fetch-lda.sh --live
FEC_API_KEY=... ./scripts/fetch-fec.sh --live
FEC_API_KEY=... FEC_ONLY_SCHEDULE_E=1 ./scripts/fetch-fec.sh --live
FEC_API_KEY=... FEC_ONLY_SCHEDULE_E=1 FEC_INCLUDE_ELECTIONEERING=1 FEC_INCLUDE_COMMUNICATION_COSTS=1 ./scripts/fetch-fec.sh --live
REGULATIONS_API_KEY=... ./scripts/fetch-regulatory.sh --live
REGULATORY_SOURCE=federal-register ./scripts/fetch-regulatory.sh --live
./scripts/fetch-usaspending.sh --live
SAM_API_KEY=... python3 scripts/fetch-source-data.py sam-contract-awards --output data/raw/sam-contract-awards.csv
REVOLVING_DOOR_SOURCE_NATIVE=1 python3 scripts/fetch-source-data.py revolving-door --output data/raw/revolving-door.csv
```

The pinned 2024 EPA/ENV live runner is:

```sh
scripts/run-2024-env-live-snapshot.sh
```

It preserves raw public API payloads under ignored `data/raw/source-payloads/2024-env/`, writes normalized rows into `data/raw/`, runs the snapshot freezer, and emits source moments. If no personal API keys are configured it uses official public/demo access where possible and records rate-limit gaps in `data/snapshots/2024-env/live-run-status.csv`. The no-key Reginfo.gov EO 12866 importer writes `data/raw/oira-meetings.csv` with meeting date, agency, RIN, rule title, requestor, requestor client, and disclosure flags when detail pages are fetched. Set `SAM_CONTRACT_AWARDS_LIVE_CSV` or `SAM_CONTRACT_AWARDS_LIVE_URL` to normalize a downloaded SAM.gov Contract Awards CSV/JSON/ZIP export as the primary procurement action panel. For SAM.gov emailed async-extract links, prefer `make sam-contract-awards-record-export-link < sam-email.txt` or `python3 scripts/record-sam-export-link.py --url 'https://api.sam.gov/contract-awards/v1/download?...'`; the helper writes the URL and expiration metadata into `.env`, keeps the private key in `SAM_API_KEY`, clears stale `SAM_CONTRACT_AWARDS_LIVE_CSV` overrides, and prints only redacted diagnostics. If no export is configured, set `SAM_CONTRACT_AWARDS_SOURCE_NATIVE=1` with `SAM_API_KEY` to try the SAM.gov Contract Awards API; the runner records SAM availability and falls back to USAspending action rows if that opt-in request fails.

Before promoting a downloaded SAM export, run `SAM_CONTRACT_AWARDS_LIVE_CSV=/path/to/export.csv make sam-contract-awards-export-audit` or `SAM_CONTRACT_AWARDS_LIVE_URL='https://api.sam.gov/contract-awards/v1/download?api_key=REPLACE_WITH_API_KEY&token=...' make sam-contract-awards-export-audit`. The audit writes ignored operational reports under `reports/sam-contract-awards-export-audit.*` and checks row count, agency breadth, date span, PIID coverage, UEI coverage, competition fields, modification denominators, and raw export coverage for action-date and amount fields. If SAM.gov returns a quota or token-download failure, the audit still writes a redacted report with the HTTP status and any `nextAccessTime`, but does not promote rows. Its markdown report also writes a next-export specification with the minimum representative-agency, field-family, and action-history requirements to fix blocked exports, including the common case where a solicitation-date extract lacks action dates and obligation amounts. A candidate audit result is still only a pre-promotion screen; the paper snapshot must then be regenerated and pass `make paper-artifacts-check`.

For an emailed SAM.gov async-export link, run `make sam-contract-awards-record-export-link < sam-email.txt` immediately after the email arrives, or pass the URL directly to `python3 scripts/record-sam-export-link.py --url ... --generated-at YYYY-MM-DDTHH:MM:SSZ`. If `sam-email.txt` includes a standard email `Date:` header, the helper uses that timestamp as the token generation time; otherwise use an explicit `--generated-at` value. Body-only pasted emails with no `Date:` header now fail closed unless you use `make sam-contract-awards-record-fresh-link < sam-email-body.txt` or pass `--assume-fresh`; that override should be used only when the email was just generated. If several SAM.gov emails are pasted together, `--url-selection auto` chooses the latest dated URL, or the last URL when dates are unavailable. Timestamped links that have already expired are rejected by default before `.env` is changed; use `--allow-expired` only for fixtures or diagnostics. Treat `timeSource=recorded_at_fallback` as usable only for an intentional `--assume-fresh` body-only capture; overnight or otherwise delayed messages should be discarded and replaced with a fresh export email. The helper stores `SAM_CONTRACT_AWARDS_LIVE_URL` with `api_key=REPLACE_WITH_API_KEY`, records generation, expiration, validity-window, recorded-at, and timestamp-source metadata, and clears `SAM_CONTRACT_AWARDS_LIVE_CSV` unless `--keep-live-csv` is supplied. `make sam-contract-awards-export-audit` substitutes the key at runtime, redacts both key and token from diagnostics, and treats an explicitly expired emailed link as a manual-refresh condition rather than a promotable source. If SAM.gov returns a quota reset after the emailed token expires, the export audit records that retry window and `make external-finalization-checklist` keeps the SAM input manual rather than treating the still-fresh token as promotable. The checklist summarizes whether a SAM export URL/CSV, GitHub release asset audit, GitHub CI audit, Zenodo token/draft/upload state, DOI record, human read-through, and live journal-guideline refresh are ready, manual, or blocked. Its reports are ignored because they can reflect private `.env` and live release state.

The SAM importer now keeps signed action dates separate from approval, performance
and modification dates; action obligations separate from totals/ceilings; and
order offer counts separate from parent counts. Missing values are not filled with
zero. Its CSV adds exact source-dollar amounts, parsed-record paths/fingerprints,
parent/subtier/transaction identifiers and offer-count provenance. Competition
"after exclusion of sources" does not establish a vendor exclusion: the model
flag remains a placeholder with an explicit unobserved-evidence status. The export
screen blocks missing or invalid action obligations. These are import corrections,
not newly acquired SAM observations or proof of representative coverage. See the
[reconciliation checks](docs/procurement-source-reconciliation.md#sam-import-semantics-regression-review).

For the remaining procurement-source refresh, prefer the guarded wrapper:

```sh
make sam-procurement-refresh
```

It uses a configured `SAM_CONTRACT_AWARDS_LIVE_CSV`/`SAM_CONTRACT_AWARDS_LIVE_URL` as a manual export path when present. Otherwise it runs a mode-matched preflight first: `make sam-contract-awards-preflight-extract` before keyed asynchronous extract mode, or `make sam-contract-awards-preflight-offset` before synchronous offset mode. A green synchronous preflight does not clear extract-mode quota by itself. The wrapper stops with a temporary-failure exit when SAM.gov reports a quota reset time, and only then runs the selected keyed live snapshot plus `make paper-artifacts-check`. Use `scripts/refresh-sam-procurement-panel.sh --dry-run` to inspect the selected mode without spending quota.

The SAM Exclusions preflight now recognizes the documented v4 `excludedEntity`
response and displays primary identities separately from each returned action.
Unknown response shapes fail as unavailable; missing identity and date fields
remain blank. Its offline regressions do not establish live access or historical
exclusion coverage. See the [response repair and limits](docs/procurement-source-reconciliation.md#exclusions-preflight-response-repair).

The remaining procurement overlay work is tracked by:

```sh
make first-wave-procurement-source-acquisition
make procurement-causal-upgrade-packet
make substitution-estimation-diagnostics
make substitution-causal-upgrade-packet
make comment-causal-upgrade-packet
make venue-causal-upgrade-packet
```

The acquisition report is an acquisition plan, not evidence. It maps the first-wave procurement source products to official public surfaces: SAM.gov Contract Awards for action history and offer-count/competition enrichment, GAO bid protest decisions and Legal Products feed for protest overlays, SAM.gov Exclusions API or public exclusion extracts for exclusion overlays, and agency procurement-integrity documents for broader firewall coverage. The procurement causal-upgrade packet consolidates those products with the causal target, denominator separation, manual promotion blockers, and claim boundary. The committed EPAAR Part 1503 row is a reviewed but bounded procurement-firewall control-design product; it does not clear SAM/FPDS action history, protest, exclusion, offer-count, broader firewall, or causal procurement-modification gates. Populate the named files under `data/calibration/first-wave/`, then rerun `make first-wave-source-products`, `make first-wave-source-readiness`, `make procurement-causal-upgrade-packet`, and `make paper-artifacts-check` before treating any stronger procurement claim as source-supported.

The substitution causal-upgrade packet is the matching control artifact for the central P1 substitution-elasticity target. The reviewed HLOGA source products now supply treated federal LDA rows and Colorado unaffected-jurisdiction controls, and `make substitution-estimation-diagnostics` builds the first actor-quarter descriptive estimator, pre-trend/placebo/window/outlier checks, leave-one-actor sensitivity, and an explicit no-claim report. That diagnostic reports `effect_model_and_falsification_gates_not_cleared`: treatment is confounded with source and jurisdiction, outcome and issue definitions are not comparable, only two clean pre quarters exist, the sole clean placebo is not independent, the actor-bootstrap interval crosses zero, and one actor omission reverses the descriptive sign. It therefore does not clear a causal HLOGA effect, cross-channel substitution elasticity, or calibrated policy-simulation claim. After editing substitution source products, rerun `make first-wave-source-products`, `make first-wave-source-readiness`, `make first-wave-manual-adjudication-plan`, `make substitution-estimation-diagnostics`, `make substitution-causal-upgrade-packet`, and `make paper-artifacts-check`.

The comment causal-upgrade packet is the matching control artifact for the P2 comment-authenticity and uptake target. It consolidates the comment-body corpus, duplicate/template cluster scaffold, candidate response/final-rule linkage blocker, and no-causal-clearance boundary. It is not source evidence and does not clear causal comment-uptake or calibrated policy-simulation claims; after editing comment source products, rerun `make first-wave-source-products`, `make first-wave-source-readiness`, `make first-wave-manual-adjudication-plan`, `make comment-causal-upgrade-packet`, and `make paper-artifacts-check`.

The September 2026 empirical expansion is documented in [the substitution redesign](docs/substitution-study-redesign.md), [comment-uptake pilot](docs/comment-uptake-pilot.md), and [procurement reconciliation](docs/procurement-source-reconciliation.md). It adds 2003-2008 LDA history, 229 reports from four candidate PACs, a coverage ledger retaining all 48 expected committee-half-years (36 usable, including one source-reviewed supplemental-filing decision), and two source-reviewed docket-issue observations. A reviewed AdvaMed registration alias restores fifteen LDA filings, bringing the source panel to 427 filings; separate filing-level metadata and two original-form reviews reveal accounting-method differences and possible income/expense double counting. Missing source amounts remain blank. It also repairs the 500-comment text corpus and separates GAO publication dates from decision dates. A separate FY2024 GAO pilot links four delivery orders from one consolidated decision to both live USAspending records and the archived bulk panel; none is in the small ranked-slice panel. Run `make empirical-expansion-audit` for the offline evidence checks. These products do not assign a valid treatment/control contrast or clear causal-calibration claims.

A [dated PAC organization review](docs/substitution-study-redesign.md#dated-pac-organization-links-parent-and-affiliated-committee-are-different-roles)
adds eleven original filings across all four candidates. Six parent observations
support three organization links before 2003. AAJ's forms distinguish its parent
from a separate affiliated committee that occupies the historical API name
field. Blank amendments and missing pages remain unresolved; the review does
not establish continuous affiliation, principal funding or reform exposure.
The unchanged outcome panels, source ledger and executed notebook retain those
boundaries, with independent review pending.

A separate public-letter position pilot records two positions agreeing with both EPA's proposal and final action. Its candidate docket-copy match and agency-response link remain unverified; policy agreement is not coded as uptake. The same audit checks metadata fingerprints, distinct submission identities, source-page provenance and the no-promotion boundary. Historical travel archive summaries now provide concrete 2004 exposure leads, but their original forms require login and no verified travel baseline has been acquired.

A separate NAM 2008Q1 original/amendment probe finds empty API affiliate lists
but two affiliation-website references in the original HTML forms. The additions
field is not a membership roster, and neither historical website was acquired.
This outside-cohort measurement check assigns no exposure or controls and does
not change the frozen LDA/PAC panels. Its source ledger and notebook retain
query, form-field and hash evidence; independent review remains pending.

A complete twenty-row current VA delivery-order table now corroborates three
GAO pilot service-area labels, including the previously amount-only OGA candidate.
Eleven provisional pairs cover nine distinct dockets; they are not independent
events. One newer key is repeated across two service areas, and the old VISN 8
PIID is absent from this current table. A 2024 DoD slide documents the offer-source
field without supplying per-award values. The separate publisher ledger and
notebook preserve current-versus-historical scope, unchanged baselines, and the
unresolved four-versus-five offer/proposal discrepancy.
The companion seven-action parent history reports a multiple-award IDIQ and six
offers on its original May 23, 2023 action. Parent counts and solicitation remain
separate from delivery-order fields; this 2026 retrieval does not recover 10F.

Archived DoD guidance labelled January 2023 and May 2024 now separately
documents order offers, parent-contract offers and system-generated count
provenance. The source ledger preserves revision versus retrieval dates,
limited PDF review and unresolved VA applicability. It does not establish a
field-introduction date, recover per-order values or resolve four offers versus
five timely proposals. The notebook checks both acquired source hashes when
the ignored originals are available; no award or simulator values change.

The Benefits Council PAC follow-up joins all 24 frozen reports to a separate
280-record FEC filing inventory, recovering 21 current and three superseded
version flags without overwriting raw reports. Seven selected report-PDF reviews
and two FEC letters document Form 3/Form 3X differences, three downloaded packets
without disbursement-summary pages, and an internal March 2006 date conflict.
Six itemized transactions occur after the March 1 header end; their selected
totals reconcile, but neither those dates nor the earlier FEC notice establishes
a corrected coverage end. The raw-date gap is not evidence of absent activity.
No additional complete half-year is recovered: eleven periods remain blocked
by missing outcomes and one by the date conflict/gap. The source ledger, coverage reasons and
companion notebook preserve those distinctions; independent review remains open.

The travel-source follow-up in the substitution redesign documents publisher-reported
declines before the 2007 restrictions, foreign-currency zero coding, and incompatible
member-only versus member-and-staff coverage. It changes the baseline and source-review
requirements, not the data panel: no trip-level corpus was recovered and no controls
were assigned. Those methodological findings are a source review, not an automated
verification by `make empirical-expansion-audit`.

All three flagged LDA posting-date anomalies now have full embedded-cover reviews
in `substitution-lda-date-reviews.json`. The scans recover clipped registration
fields and receipt stamps; receipt dates do not replace API posting dates.
Two covers add filing-specific Method A observations, and one API zero represents
below-threshold income rather than a point zero. Raw metadata is unchanged;
filing-family ordering, comparable controls and independent review remain unresolved.

The companion LDA family review now inventories all 22 multi-record candidate
groups and traces one APGA original/amendment pair at field level. Its single
available amendment image has no financial cover, and both API energy-contact
lists differ from the scanned pages. The queue flags conflicting amounts,
posting ties and missingness without choosing final versions or spending totals.
A follow-up reviews all 21 frozen NVG records: seventeen full PDF covers and
four HTML identity/timing sections. Six records name America Votes, including
one registration, despite API AAJ attribution. Five mixed-client candidate groups
are not mergeable. The source ledger records two cover/API year disagreements
and corrects the earlier America Votes House-ID transcription to 35960015.
The other fifteen records are not thereby cleared as final actor-period outcomes.
Run `make empirical-expansion-audit` to regenerate and verify these products.

A separate [AAJ 2005H1 expense review](docs/substitution-study-redesign.md#aaj-2005h1-an-explicit-expense-only-amendment-resolution)
checks all fourteen distinct images in an original/amended pair. Matching covers
and an explicit unchanged-expense letter support one reported $4,020,000 Method A
expense observation, not a sum of versions or selection of an entire final filing.
The amendment API omits its TOR activity, and two original contact lists differ
from API labels. Raw metadata stays unchanged; independent review, complete
actor-period aggregation and treatment/control assignments remain unresolved.

The [procurement original-action follow-up](docs/procurement-source-reconciliation.md#original-action-follow-up-recovered-fields-and-a-partial-crosswalk)
adds four full contract downloads and 26 transaction-history rows. Two original
descriptions identify VISN 19 and VISN 22; two unique rounded-value matches supply
OGA and VISN 8 candidates. The sixteen provisional pairs across thirteen dockets
are not verified solicitation identities. All four native solicitation identifiers
are blank. The candidate VISN 8 row reports four offers versus GAO's five timely
proposals; these definitions and sources have not been reconciled. The
baseline timing ledgers remain unchanged. Independent review, a twelve-agency
SAM comparison and historical exclusion evidence remain outstanding. The
[completed EPA comparison](data/replication/epa/README.md) covers all 13,381
signed actions in each FY2024 EPA extract. It has zero calibration weight.

The [SAM downstream checks](docs/procurement-source-reconciliation.md#downstream-exclusion-evidence-boundary)
preserve all thirteen added provenance fields through generic normalization.
Java and source reporting honor the explicit unobserved-exclusion marker and
reject contradictory or unsupported statuses. Unknown exclusions are excluded
from the legacy proxy denominator, not counted as observed non-exclusion.
Legacy fixture replay remains a competition proxy, not vendor-status evidence;
synthetic end-to-end checks add no empirical rows or causal clearance.

A separate [heavy-duty Phase 3 response pilot](docs/comment-response-document-pilot.md)
links two agency-reproduced request excerpts to explicitly named responses:
a Cummins clarification and disagreement with an Allison calculation-error claim.
It records original comment/attachment metadata and reviewed response/proposed/final
page references, while leaving unread original attachments and independent review
explicitly unresolved. It is separate from the Utah corpus; neither these selected
responses nor a collective rule-method change identifies a causal comment effect.
The companion full-section inventory reviews all six section pages and records
seven organization blocks and eleven distinct requests, including the same two
pilot requests. It preserves opposing positions, repeated requests, collective
responses and a conditional fallback. This retrospective agency-excerpt frame
is not a docket denominator. Appendix A's 1,011 non-reproduced comments are not
1,011 observed nonresponses; its 2,533 theme incidences use a different unit.
The source-bound inventory and offline notebook still require independent review.
A separate cross-section follow-up traces DTNA's averaging-set request to the
named summary and collective response in section 10.3.2. The published April 2024
clause supports partial alignment with an interim flexibility through MY2032,
not program-life acceptance. EPA had already invited comment on that option.
The original eleven-request inventory remains unchanged; the follow-up is not
an additional request, a causal effect or a current regulatory-status claim.

A separate publisher-original MEMA inventory now covers all 28 letter pages and
48 action/retention entries, including three retention positions and one
conditional request. It is an access-led single-letter case, not 48 independent
comments. Metadata title and exact byte size corroborate the publisher file;
the inaccessible docket attachment's byte version remains unverified. A four-entry
warranty follow-up distinguishes an existing-provision explanation, collective
scope clarification and a process request not separately resolved in the reviewed
passages. A separate nine-entry technology/fuel follow-up distinguishes a declined
new hydrogen-engine multiplier, FCEV generation retained as proposed with use
limits, and an unchanged proposed neat-hydrogen vehicle zero-CO2 clause. Broad
assessment requests remain partly unresolved. A seven-entry infrastructure follow-up
separates a specified final monitoring/reporting commitment from the proposal's
existing monitoring and invitation for comment. It does not establish the requested
funding targets, public-purchase condition, Joint Office dashboard or full charger
lifecycle/cybersecurity standards. A DTNA reporting refusal is not a named MEMA
dashboard rejection. That twenty-review checkpoint leaves 28 other entries
unadjudicated, not nonresponses; attribution, program, unit, reference and timeline
cautions remain explicit. Preamble commitments are not verified implementation.
The [source review and codebook](docs/comment-response-document-pilot.md#publisher-original-inventory-and-warranty-follow-up-september-13)
and offline notebook retain prior outcome exposure, request segmentation and
independent-review limits. Earlier pilots and simulator parameters are unchanged.

A separate two-entry timing follow-up brings combined coverage to 22 distinct
entries, with 26 still unadjudicated. The collective response rejects a claimed
blanket four-year requirement while the final preamble records category-specific
delays, retained 2027 standards and a sleeper-cab 2030 start already proposed.
Some 2032 standards become more stringent. EMA is not MEMA, and the cost note's
ambiguous MY2028 condition is preserved rather than repaired. Its requested
cost-model addition is not verified. These are historical response/preamble
comparisons, not individual influence, current-law findings or independent
review clearance. See the [timing review](docs/comment-response-document-pilot.md#timing-and-transition-cost-follow-up-september-13).

The two-entry supply-chain checkpoint covered 24 distinct entries in total,
with 24 then unadjudicated. Recycling/disposal cost additions
remain unverified in the reviewed passages; the final RIA's documented
battery-replacement addition is a different cost component. EPA adds BMI weighted
lithium scenarios, while ANL supplies assumptions and lists uncertainty
sensitivities as future work. This partly aligns with the requested methods,
not full acceptance, statistical confidence levels or observed production.
Source date/reference differences and pending independent review remain explicit.
See the [supply-chain review](docs/comment-response-document-pilot.md#supply-chain-methods-and-end-of-life-costs-september-13).

A four-entry study/lightweighting follow-up brought coverage to 28,
with 20 then awaiting adjudication. EPA discusses the requested ATRI study but
distinguishes its full-fleet estimates from rule impacts. MOVES fleet revisions
and a separate ACT Research-to-TEMPO adoption update do not establish acquisition
of the requested ACT bus forecasts. The named lightweighting response refers
an existing approval route; all six later-phase wheel values and 22 nonwheel
rows remain as proposed. Retention is not a default-input refresh or awarded
credits. Source scopes, table units, merged cells and pending independent review
remain explicit. See the [study/input review](docs/comment-response-document-pilot.md#study-inputs-and-lightweighting-follow-up-september-13).

A [complete first-pass case review](docs/comment-response-document-pilot.md#complete-first-pass-mema-case-review-september-13)
now covers all 48 existing entries. The remaining twenty-entry ledger confirms
EPA's use of MEMA's concrete-mixer estimate and the published 42% PTO input,
distinguishes regional modeled utility-truck limits from blanket exclusion, and
records a declined second comment period and an unperformed charging sensitivity.
The sensitivity response names TRALA. A new NREL study does not verify a public
RFI, and appendix references do not reproduce the final three requests.
The [48-entry reading index](reports/comment-publisher-case-review.md) preserves
source pages, bounded dispositions and unresolved facets. Independent review,
docket-byte identity, representative rates and causal effects remain uncleared;
procurement, substitution and simulator parameters are unchanged.

A [PTO baseline follow-up](docs/comment-response-document-pilot.md#proposal-pto-baseline-and-archived-workbook-september-13)
traces the mixer input from 25% in the draft RIA and native proposal-workbook
lookup to 42% in the final published analysis, a 17-percentage-point revision.
The June 22, 2023 archived webpage workbook matches the currently linked EPA
file. It postdates the letter and differs in size from the inaccessible proposal
docket workbook. Final-model and calculator files remain unread. The source
ledger and notebook preserve different mixer/pumper baselines, cached formula
values and the distinction between input revision and outcome effect.
A native calculation trace now verifies that the proposal multiplies driving
fuel by its 25% PTO input, then adds the two components. PTO is therefore 20%
of their stored sum. This scoped arithmetic does not establish a measured
fuel share, an executed final-model result or a causal effect.

The [substitution comparison review](reports/substitution-comparison-review.md)
documents a negative identification result for the current evidence freeze.
Its 72-row source-availability table retains 36 LDA/PAC overlaps, twelve
unresolved PAC periods and 24 periods outside the PAC cohort. In the legacy
231-observation comparison, treatment-by-post and federal-source-by-post are
identical; an augmented model cannot distinguish those coefficients without
additional restrictions or evidence. No source shock or zero reform effect is
inferred. The notebook and `make empirical-expansion-audit` reproduce the join
and exact rank check. Exposure, comparable controls and source measurement
remain prerequisites for fitting a successor model; the full goal remains open.

The archived procurement frame audit scans only the 56 manifest-selected bulk ZIPs.
All 6,449,101 rows match their saved archive counts and agency/date partitions,
but 243,700 have blank award types and 4,505,798 lack offers. One blank-type EPA
record is linked to an official IDV identity; the remaining blanks are not
automatically classified. Competition after exclusion of sources is not SAM
vendor exclusion status. See `reports/procurement-bulk-frame-audit.md` and the
reconciliation note. `make procurement-bulk-frame-audit` reproduces the report
from the committed profile; `python3 scripts/audit-procurement-bulk-frame.py --scan`
requires the ignored original ZIPs and repeats the raw-file checks. Neither mode
promotes a representative SAM export or causal calibration.

A [saved-partition comparison](docs/procurement-source-reconciliation.md#saved-agriculture-partition-comparison)
finds the same 34,657 complete Agriculture rows in the quarter ZIP and 33
smaller exports covering all 92 days. Finer saved partitioning recovers no
additional rows. The 21-row Agriculture count gap and one-row Defense gap
remain unidentified. A pinned upstream source review documents separate count,
cache, ID-lookup and database-export stages without assigning the cause or
certifying a production version. The alternatives are not added to the panel.

The venue causal-upgrade packet is the matching control artifact for the P2 venue-shifting detection target. It consolidates candidate actor identifiers, alias audits, issue crosswalks, false-match logs, linked actor-issue-venue-time rows, and the no-linkage-clearance boundary. It is not source evidence and does not clear causal venue-shifting or calibrated policy-simulation claims; after editing venue linkage products, rerun `make first-wave-source-products`, `make first-wave-source-readiness`, `make first-wave-manual-adjudication-plan`, `make venue-causal-upgrade-packet`, and `make paper-artifacts-check`.

For the GAO protest overlay, `make gao-protest-feed-preflight` uses the no-key GAO Legal Products XML feed to write ignored operational reports under `reports/gao-protest-feed-preflight.*`. The parser also attempts best-effort outcome enrichment from the official recent bid-protest decisions page when that page is reachable from the runtime, and supports `--recent-page-input` for saved HTML review fixtures when the live page is blocked. Those rows are a discovery worklist only: they remain candidate-only until a human review links protest IDs to agency, vendor, PIID/UEI, outcome, issue, and source-page fields in `data/calibration/first-wave/gao-protest-overlay.csv`, followed by the first-wave source-product and paper artifact gates.

`docs/source-data-roadmap.md` records the next source panels and matching identifiers: LDA registrant/client IDs, FEC committee/candidate IDs, IRS EINs, SAM UEIs, PIIDs, docket/document/comment IDs, and official/person records. The project keeps direct observed source rows separate from proxy overlays and synthetic design metrics.

`make snapshot-2024-env` freezes the current normalized source rows under `data/snapshots/2024-env/` and writes a manifest for the first closed-window paper snapshot: 2024 LDA `ENV`, EPA Regulations.gov/Federal Register activity, 2024 OpenFEC national party committee rows, Schedule E independent-expenditure rows, optional electioneering and communication-cost rows, configured public-financing bridge rows, EPA fiscal-year 2024 USAspending awards, the multi-agency procurement concentration bridge, a stratified 12-agency quarterly procurement transaction/action panel for concentration and modification-incidence diagnostics, an LDA-derived covered-position revolving-door panel, and the configured nonprofit/527/association intermediary panel. Live paper snapshots should run the source-native fetchers with those fixed filters before freezing.

`make tables` regenerates LaTeX table files under `paper/tables/` from the committed report CSV snapshots. `make figures` regenerates paper interaction figures under `paper/figures/`. `make paper` runs both generators before building the local PDF. Table selection lives in `paper/tables.yml`, so paper row/column/caption edits do not require changing the generator.

The separate [GAO docket timing review](docs/procurement-source-reconciliation.md#filing-date-coverage-and-unresolved-award-mappings)
covers all thirteen entries listed in the selected FY2024 consolidated decision.
It preserves six June 24, four June 26 and three August 2 filing dates, alongside
source-native solicitation fields and the decision's service-area footnotes.
This improves documentary timing without assigning an unsupported filing date to
each award, converting current descriptions into original-action facts, or treating
a decision-reported SAM check as historical exclusion coverage. Its source products
accompany the empirical audit and submission packages; the reproducible checks
are in the repository's `notebooks/empirical-expansion-review.ipynb`.

A [historical VA page review](docs/procurement-source-reconciliation.md#archived-va-labels-and-conflicting-later-cells)
adds a June 2024 table that explicitly labels all four pilot awards, including
the previously unresolved VISN 8 order. Its sixteen provisional docket pairs
retain separate evidence from a September archive with a duplicated VISN 22
order key, a changed VISN 20 performance date and a protest-related stay notice.
The full display projections, archive index and payload hashes accompany the
audit and submission bundles. No exact stay interval or baseline timing is inferred.

## Paper and Submission Target

The [verification record](docs/research/article-verification-2026-12-28.md)
gives the replication results, review file checksums, word counts and remaining
author decisions. The [empirical study outcome](docs/empirical-study-outcome.md)
preserves the September evidence freeze alongside the December findings.
The EPA comparison covers one of the twelve planned agencies. The full
procurement frame and independent variation in exposure remain open.

The article targets **Regulation & Governance**. `make paper` renders the local layout. `make paper-word-count` compares inclusive extractions of the complete manuscripts and separate supporting files with Poppler. The [journal strategy](docs/submission-strategy.md) explains the review and editorial files.

1. Run `make paired-switching` once to recreate the two local run ledgers from the frozen design if they are missing. `make run-records-check` recomputes ten measures, their contrasts and Monte Carlo intervals independently of the aggregation code. `make threshold-trace` repeats the exploratory replay.
2. Use `make test` and `make paper-artifacts-check` to rebuild and verify the evidence and PDFs, including the anonymous bibliography. The local Wiley dependencies are described below.
3. Run `make journal-files` with Python 3.11+ and python-docx 1.2 for the Word files. Set `DOCX_PYTHON` to that interpreter when it differs from the default. This creates `dist/journal/reviewer.zip` with anonymized documents and run evidence. The author template stays in `dist/journal/editorial`. Keep private edits outside generated directories. For tagged reading copies, run `python3 scripts/tagged-reading-copies.py` with LibreOffice and Poppler available. This creates `dist/journal/reading.zip` with column headers, headings and all six figure estimates and intervals in text.
4. Run `make replication-archive` with the committed inputs and ledgers to create the separate, attributed `dist/reform-replication.zip`. Its [offline instructions](docs/research/replication-README.md) distinguish analysis from full simulation. The following internal package targets also include editorial or administrative material.

The Wiley-template path is available but intentionally separate from the default build:

- `make wiley-template` downloads Wiley's official `WileyDesign.zip` into ignored `paper/.wiley-template/`.
- `make wiley-tex-deps` installs the extra Wiley-template LaTeX packages into the user TeX tree through `tlmgr --usermode`.
- `paper/regulation-governance-wiley.tex` is the Regulation & Governance/Wiley wrapper using Wiley's `USG` class.
- `make paper-wiley` builds the Wiley wrapper after the official bundle and TeX dependencies are available. It writes ignored scratch files under `paper/.wiley-build/` to work around a BibTeX failure in the current Wiley archive's primary Chicago style file while still using the downloaded Wiley class and template assets.
- `make submission-package` builds the Wiley wrapper and writes `dist/lobby-capture-wiley-submission.zip` with the root LaTeX file, compiled PDF, patched peer-review class copy, bibliography, generated tables, PDF graphics, SVG figure sources, LaTeX figure wrappers, supporting-information files, a package-member checksum manifest, and the full generated CSV/Markdown/manifest report bundle. The package ZIP is written with sorted entries and fixed timestamps so archive contents are reproducible across clean builds.
- `make scrub-copy-suffix-artifacts` removes local duplicate-copy artifacts such as `report 2.md`, `paper 2.aux`, or `bundle 2.zip` from `paper/`, `reports/`, and `dist/`. The paper, package, clean, and artifact-check paths run it automatically so local file-sync duplicates cannot enter the Wiley package or block the final checker.
- `make reviewer-risk-register` writes `reports/reviewer-risk-register.{csv,md}` from the readiness, source-dependency, causal-target, source-capability, procurement, policy-language, and final-read-through audits. It is a reviewer-facing construct-validity map: likely concern, current response, evidence boundary, and next action. The report is included directly in the Wiley supporting information, in the report-data bundle, and in the DOI handoff package.
- `make archive-handoff-audit` runs after the Wiley submission archive is built and writes `reports/archive-handoff-manifest.{csv,json,md}` with the DOI-deposit asset set and stable source-metadata checksums. It also writes ignored `dist/release-asset-checksums.{csv,json,md}` with local PDF/ZIP SHA-256 checksums for release upload verification. The tracked manifest is intentionally kept outside the Wiley ZIP and avoids environment-specific binary hashes.
- `make github-release-upload-paths` prints the exact release asset paths expected by the GitHub release audit. Use this list when creating or replacing a release instead of reading every row from `dist/release-asset-checksums.csv`, because some checksum rows are source-archive metadata and are not standalone release assets.
- `make github-release-asset-audit` is a post-release, networked check that uses `gh release view` to compare uploaded GitHub release assets against the local release-machine checksum manifests. It writes ignored `reports/github-release-asset-audit.{csv,md}` and is intentionally excluded from `make paper-artifacts-check` so the standard reviewer build remains offline-reproducible.
- `make github-ci-status-audit` is a post-release, networked check that uses `gh run list` to verify the current main commit and the current release tag both have completed, successful GitHub Actions CI runs. It writes ignored `reports/github-ci-status-audit.{csv,md}` and is folded into `make external-finalization-checklist`.
- `make release-postflight` is the one-command post-release handoff. Run it after pushing the release tag and uploading release assets; it runs the GitHub release-asset audit, the GitHub CI-status audit, and then regenerates the ignored external-finalization checklist so the local DOI/journal/SAM handoff state cannot remain on an older release tag.
- `make zenodo-deposit-preflight` writes ignored `dist/zenodo-deposit-metadata.json` plus tracked `reports/zenodo-deposit-preflight.{csv,md}`. It validates the Zenodo metadata, DOI package, claim boundary, and remaining manual gates without using the network or asserting that a DOI exists. With a Zenodo token configured as `ZENODO_ACCESS_TOKEN`, `ZENODO_API_TOKEN`, `ZENODO_TOKEN`, or the target-specific `ZENODO_SANDBOX_TOKEN`/`ZENODO_PRODUCTION_TOKEN`, `make zenodo-deposit-draft` creates or updates an unpublished Zenodo draft, and `make zenodo-deposit-upload` uploads `dist/lobby-capture-doi-deposit-package.zip` to that unpublished draft. These targets never publish a Zenodo record.
- `make doi-deposit-package` builds ignored `dist/lobby-capture-doi-deposit-package.zip` plus `dist/doi-deposit-package-manifest.{json,md}` and `dist/doi-deposit-package-checksum.{csv,json,md}` as a single archive handoff package containing the primary release assets, checksum files, citation metadata, journal-readiness reports, and final human read-through checklist. The DOI readiness report remains outside that ZIP so it can verify the package after construction.
- `make mechanism-review-circulation-readiness` writes `reports/mechanism-review-circulation-readiness.{csv,md}` after the DOI readiness audit. It is the compact deterministic gate for the current objective: mechanism-review circulation is ready only when automated artifact, build, packaging, reviewer-risk, candidate-source, and claim-boundary checks pass while calibrated policy-effect and final journal-submission claims remain separated unless their prerequisites clear. This verifier is intentionally kept outside the Wiley ZIP because it inspects post-package artifacts.
- `make external-finalization-checklist` writes ignored `reports/external-finalization-checklist.{csv,md}` from the latest local readiness reports and live/private environment state. It sources `.env`, folds in the post-release GitHub asset and CI audits if present, records Zenodo draft/upload state if present, checks whether a DOI has been recorded in repository metadata, and reports SAM.gov export-input readiness without leaking keys or emailed export tokens. The checklist reports DOI/journal finalization separately from source-refresh promotion, so a blocked SAM export blocks only promotion of that source into a refreshed snapshot. Run `make paper-artifacts-check` separately before creating or replacing release assets.
- `make wiley-submission-form-readiness-audit` runs after the Wiley submission archive is built and writes `reports/wiley-submission-form-readiness.{csv,md}`. It checks generic Wiley upload mechanics such as file size, file-name length, root LaTeX/PDF presence, support files, unsupported executable/script formats, and required manuscript statements, while leaving journal-specific author-guidelines refresh as a manual final-submission step.
- `make reggov-guidelines-readiness-audit` runs after the Wiley upload-form audit and writes `reports/reggov-guidelines-readiness.{csv,md}`. It checks locally verifiable Regulation & Governance/Wiley requirements: journal target metadata, original-article wrapper, 8,000-10,000-word preferred range, abstract and keywords, title-page metadata, data/code availability, AI/funding/conflict disclosures, figures, tables, supporting information, and LaTeX package contents. It still leaves the live Regulation & Governance author page refresh as a manual final-submission step.
- `make paper-artifacts` is the full paper refresh target. It reruns the committed report sweeps, mechanism comparison, portfolio screen, source moments, validation, causal-calibration and first-wave source-product gates, calibration queue, tables, figures, local PDF, Wiley PDF, word count, and submission zip.
- `make paper-artifacts-check` runs the same refresh and then verifies the local PDF, Wiley PDF, supplement PDF, layout audit, visual-review checklist, and submission zip are present, fresh relative to their inputs, free of generic Wiley-template placeholder text, and internally consistent. CI uses this target so stale paper inputs cannot pass without rebuilding the PDFs and submission package.

Makefile report targets set deterministic `LOBBY_CAPTURE_REPORT_TIMESTAMP` and `LOBBY_CAPTURE_REPORT_GIT_COMMIT` values so committed CSV, Markdown, and manifest artifacts can be regenerated without timestamp/provenance-only diffs. Direct `java -cp out/classes lobbycapture.Main ...` runs still use the live clock and current Git commit unless those variables or `SOURCE_DATE_EPOCH` are set.

The Wiley loader locates a unique `USG.cls` in the original and November 2026 ZIP layouts. All article layouts use TeX Live's `plainnat` bibliography style. For this reference list its output matches the earlier template's fallback byte for byte. The Wiley build patches only the generated `.wiley-build/USG.cls` copy to remove generic template sample journal art, the sample Open Access badge, and placeholder publication metadata. The downloaded Wiley template remains unmodified under ignored `paper/.wiley-template/`.

Submission strategy details live in `docs/submission-strategy.md`.

## Citation and Archive Metadata

Use the versioned GitHub release named in the paper's Data and Code Availability statement when citing the review bundle. `CITATION.cff` provides machine-readable software and preferred-paper citation metadata, and `.zenodo.json` provides release metadata for DOI archiving if the GitHub repository is connected to Zenodo. `reports/archive-handoff-manifest.*` records the DOI-deposit asset set and stable metadata checksums, `reports/reviewer-risk-register.*` records likely reviewer objections and the current evidence boundaries, `reports/zenodo-deposit-preflight.*` records the prepared Zenodo payload and unpublished-draft workflow, `reports/wiley-submission-form-readiness.*` records post-package upload-form readiness, `reports/reggov-guidelines-readiness.*` records locally verifiable journal-guideline readiness, and `reports/mechanism-review-circulation-readiness.*` records the final deterministic mechanism-review circulation posture, while ignored `dist/release-asset-checksums.*` records local PDF/ZIP SHA-256 checksums for the release machine. After uploading release assets and waiting for GitHub Actions, run `make release-postflight`; it verifies uploaded asset digests and sizes, records whether CI passed for both main and the release tag, and refreshes the local external-finalization checklist for the same release. `dist/lobby-capture-doi-deposit-package.zip` is a convenience package for DOI deposit workflows that need a single upload artifact; its ignored manifest records member-level checksums and `dist/doi-deposit-package-checksum.*` records the package ZIP checksum. The Wiley submission package includes copies of both metadata files under `supporting-information/`, a checksum manifest under `supporting-information/submission-package-manifest.*`, plus the full generated report bundle under `supporting-information/report-data/`. `make paper-artifacts-check` fails if those files are missing, stale, byte-different from the working tree where applicable, internally inconsistent with the package manifests, inconsistent with the archive-handoff manifest, or no longer point at the current review-bundle tag.

`reports/submission-readiness.md` separates mechanism-review readiness from final journal-submission signoff. A `ready_for_mechanism_review` posture means the bundle is reproducible and claim-bounded for review as a mechanism-model article; the separate `final-journal-submission` gate records external requirements such as DOI archiving and human scholarly read-through signoff. The manual read-through checklist lives at `reports/final-human-readthrough.md`, and `make final-human-readthrough-audit` turns its fields and checklist items into `reports/final-human-readthrough-audit.{csv,md}`. Pending scholarly items remain `manual_required` for review-bundle circulation, while malformed records or a completed signoff with unchecked items become `blocked`.

`make external-finalization-checklist` is the local handoff command to run while preparing final external steps. It does not replace `make paper-artifacts-check`; instead, it keeps private or live-state tasks out of the deterministic build and tells whether the release asset audit, GitHub CI audit, Zenodo token/draft/upload, DOI metadata record, human read-through, live author-page refresh, and configured SAM.gov export are ready for the next manual action.

`make first-wave-source-product-templates` writes acquisition templates under `docs/source-product-templates/first-wave/`, including CSV headers, the meeting/contact missing-channel design-note template, and a template manifest. These files are scaffolds only: they intentionally live outside `data/calibration/first-wave/` and cannot satisfy the source-product gate. `make first-wave-comment-products` is a networked helper that uses `REGULATIONS_API_KEY` to build a bounded public Regulations.gov comment-body corpus and reproducible duplicate/template cluster product for the configured docket under `data/calibration/first-wave/`; those products support comment-authenticity design but do not provide agency-response uptake or final-rule linkage. `make first-wave-source-products` writes `reports/first-wave-source-products.csv` plus `reports/first-wave-source-products.md`. It converts the first-wave causal protocols into executable source-product schemas under `data/calibration/first-wave/`, including expected paths, template paths, required columns or text terms, acceptable source families, field-level quality checks, validation rules, and claim boundaries. `make first-wave-source-readiness` consumes that schema gate before any first-wave protocol can move from design-ready to estimation-ready.

The source-native fetcher has tiny checked-in JSON fixtures under `data/fixtures/source-native/`, including OpenFEC contribution, electioneering, communication-cost, USAspending award/transaction, and SAM.gov Contract Awards payloads. `make test` verifies those parser paths without hitting the network. Live source requests retry transient `429` and `5xx` responses; tune with `SOURCE_FETCH_RETRIES`, `SOURCE_FETCH_BACKOFF_SECONDS`, `SOURCE_FETCH_TIMEOUT_SECONDS`, and `SOURCE_FETCH_HARD_TIMEOUT_SECONDS`.

## Current Modeling Slice

The MVP answers a narrow question from the project plan:

> When organized interests face a meaningful anti-capture reform threat, do they shift from ordinary policy capture to defensive reform blocking, and which reforms remain effective after that adaptation?

It includes:

- finite disclosed, dark-money, legal, campaign, grassroots, and research budgets;
- explicit client funding and client-to-lobby money flows;
- adaptive channel selection, channel-return memory, per-client/per-domain funding multipliers, regulator attention queues, watchdog monitoring budgets, and reform-decay pressure;
- direct access, agenda access, information distortion, public campaigns, litigation threats, campaign finance, dark money, revolving-door access, and defensive reform spending;
- first-class rulemaking dockets, comment campaigns, authenticity, template saturation, and technical-claim credibility;
- comment-record triage with unique-information share, duplicate compression, review burden, procedural acknowledgment, and substantive uptake;
- split validation-facing source metrics for all-flow traceability, non-proxy direct dark-money routing rows, direct dark-money visibility, Schedule E/electioneering/communication-cost outside-spending pressure, resident voucher participation, candidate public-financing uptake, procurement bridge coverage, intermediary donor disclosure, revolving-door source confidence, narrow reporting-error detection, and campaign sanction incidence;
- evasion profiles with dark-pool, litigation-funding, procurement-consultant, and revolving-door substitution pressure;
- an influence-substitution engine that reports hidden influence, preserved influence capacity, messenger substitution, venue substitution, and net transparency gain after reforms constrain a channel;
- an influence-network diagnostic layer that reports modeled path opacity, donor concentration, intermediary centrality, official-access centrality, procurement exposure, revolving-door bridges, comment-network load, venue-shift load, legibility, cross-venue detection, participation protection, and speech-restriction risk;
- arena-specific capture susceptibility;
- transparency, public financing, democracy vouchers, cooling-off, blind review, public advocates, enforcement, anti-astroturf systems, defensive-spend caps, and dark-money disclosure;
- raw and composite scenario metrics plus sensitivity, ablation, adaptation-speed, and reform-decay metrics.
- validation summaries, substitution-warning audits, mechanism comparisons, portfolio screens, and two-way reform interaction sweeps.
- wide generated paper tables, vector/PDF figures, and a Wiley submission-package target.

The formulas are stylized and comparative. Empirical files under `data/calibration/` and normalized fixtures under `data/fixtures/` are benchmark scaffolds, not causal estimates.
