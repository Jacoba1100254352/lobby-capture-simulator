# What the award fields support

The fixed 2024-env award file contains 200 award records. The original collector prioritizes award detail `date_signed`, then an award record action date, then a latest transaction date. The frozen schema lacks row-level provenance. Dates span 15 June 2000 to 30 September 2024 and only 31 fall inside FY2024. They cannot date individual modifications or establish an FY2024 action frame. The [separate EPA check](../../data/replication/epa/README.md) uses action dates and a different population.

| Field | Frozen value | Treatment |
| --- | --- | --- |
| Offers | 47 single offers, 90 other positive counts, 63 undocumented zeros | 47/137 among known counts. Retain explicitly reported zero. |
| Selection solely by price | 48 flagged, including all 47 single offers | No independent selection record. One offer, pricing terms, technical acceptability and the competition procedure do not identify price-only selection. |
| Protest and firewall | 200 false for each | Neither field has independent evidence. Both rates are undefined. |
| Vendor exclusion | 50 flagged | Every positive reflects competition text. Historical status requires dated coverage for the vendor on the signed action. |

The import stores unsupported values as blanks. Source moments use documented observations and show unavailable counts. A reported false counts in its denominator. Price selection requires a distinct basis. Protest and firewall values require their own evidence sources. Vendor coverage requires a UEI, source, dated coverage interval and signed action. The total-offer, selection, protest and safeguard terms each use their own positive-dollar denominator in diagnostic scoring. The limited-procedure proxy no longer triggers on offer count. A source that covers no records gets zero weight for that term.

The main specification sets the procurement contribution to zero at both network and arena entry points. This sets a coefficient to zero, leaving the underlying measure unknown. Paired controls omit unsupported terms and condition on available exposures (OBSERVED), fill unresolved risk signals with their lower or upper endpoints (LOWER, UPPER), or replay the archived mapping (LEGACY). The latter includes the historic missing-firewall penalty and overlapping price and offer terms. Bounds are on inserted risks, with no monotonicity assumption about eventual decisions.

The [comparison](../../reports/procurement-bridge-sensitivity.json) uses original seeds, the same frozen files and stable sorting on the four-decimal export. Moving from contract 1 to 2 with unchanged inputs and outcomes changed 19 of 35 positions by directional score. Then removing the procurement term changed 12 headline scores and six capture counts, with no further change in directional order. Two positions each changed for design loss and distortion. Because branches draw from a shared random stream in these historical scenarios, four also change the number of reform cases. Use the paired study for fixed-case conclusions. Regenerate with `make contest-contract source-moments`. The historical files remain under `data/replication`.

## Level versus change

The parameter map asks how much open bidding improves after a reform. The old validation joined both award and bulk action ratios under one key. Its 0.1098 was the bulk frequency of one known offer across all actions including missing counts. That number passed a 0.10 to 0.25 range. The corrected 47/137 level is 0.3431 and fails the numerical comparison. Neither cross-sectional statistic measures a within-population change. The audit now reports a P1 source gap under either numerical outcome. The range stays frozen. The bulk conditional rate has a distinct key and remains blank when the reported-offer denominator is unavailable. A dated comparable pre/post design is needed for this particular benchmark.

## Physical removal check

After `make paired-switching`, run `make verify-zero-procurement`. The replay copies only non-award calibration CSVs into an empty directory, repeats all 98 zero-weight conditions and compares every byte to the corresponding rows of the hashed experiment. The [verification record](../../reports/switching/without-awards.json) covers 3,920 pilot rows and 58,800 fresh rows. All 62,720 match. The other 12 conditions deliberately vary the award input. Their comparison appears in the [supplement](../../paper/exhibits/procurement.tex).
