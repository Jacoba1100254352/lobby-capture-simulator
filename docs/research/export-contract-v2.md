# Contest outcomes for Cumulative and other consumers

The unit is a generated contest nested in a run. A reform has an enactment opportunity and no capture opportunity. An ordinary contest has the opposite status. Count capture after any reversal. Use the sum of counts across runs. An average of run rates gives short denominators more weight.

| Quantity | Contract 1 at dc9fcc0 | Contract 2 |
| --- | --- | --- |
| N, R, C, A | totalContests, antiCaptureReforms, capturedContests, enactedAntiCaptureReforms | same counts |
| E = N − R | implicit | eligibleContests |
| R/N | implicit | reformShare |
| C/N | captureRate, observedCaptureRate | capturePerGeneratedContest |
| C/E | derive from counts | captureAmongEligible, captureRate, observedCaptureRate |
| A/R | antiCaptureSuccess, zero if R = 0 | enactmentAmongReforms, antiCaptureSuccess, empty if R = 0 |
| Uncertainty | captureRate intervals and SD used N | captureRate uses E, capturePerGenerated uses N, antiCaptureSuccess uses R. Seed SDs use the corresponding within-run rates, with counts of defined runs. |

For E > 0, C/N = (E/N)(C/E). With E = 0 the frequency is zero for positive N and C/E is undefined. Empty cells denote undefined rates, intervals, dependent composites, or sample SDs with fewer than two defined runs. Zero events with opportunities give a rate of zero. Wilson limits are descriptive count checks. Run-level variation accounts for within-world dependence. Reports use four decimal places. Reconstruct ratios from counts before differencing.

## Migration and test cases

Read the explicit contractVersion column and pair the entire scenario row with its [file hash](../../reports/contest-contract-hashes.json). [Version 1](../../data/replication/legacy-v1/) retains all six original exports. [Accounting-only replay](../../data/replication/accounting-v2/) keeps the original decisions and calibration, conditional rates, recomputed scores, and a row per run for the campaign and three-mode comparisons. All 105 scenarios preserved their count vectors on that replay. [Current reports](../../reports/contest-composition.csv) show both vintages. The fixed Makefile timestamp is a reproducible build constant. Use the revision, experiment input manifest and checksums for provenance.

| Frozen fixture | N | E | C | R | A | C/N | C/E |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| democracy-vouchers | 3200 | 1242 | 783 | 1958 | 1891 | 0.2447 | 0.6304 |
| moderate, channels without substitution | 3200 | 2836 | 566 | 364 | 362 | 0.1769 | 0.1996 |
| moderate, channels with substitution | 3200 | 2827 | 2517 | 373 | 367 | 0.7866 | 0.8903 |

Run `make contest-contract` for all six current exports and row, run, SD, count, hash, interval and score checks. `ContestAccountingTest` exercises all reform, no reform, all eligible captured, zero captured, mixed and pooled unequal denominators. `scripts/check-contest-contract.py` cross-checks the two historical families from 1,760 run records.

## Affected scores

* The observed component is 0.16 C/E + 0.16 mean capture index. The latter retains all contests. Add the other four component groups, then clamp once to [0,1]. This also changes the raw sum, equal-weight and hidden-discounted diagnostics, run distortion SD, and the ordinary and burden-heavy design losses (distortion weights 0.30 and 0.28).
* Capture control uses 1 − C/E directly and 1 − distortion indirectly. Its 19th term is (A/R)(1 − substitution risk). For R = 0 it averages the other 18 applicable terms. Distortion minimization averages eight terms including 1 − distortion. Directional score averages those two scores, representation and reform feasibility. The last two are independent of the denominator correction. Detection and sanction counts per generated contest and the index-based return on spend keep their definitions.
* Accounting alone changed conditional rates in 29 of 35 campaign rows and changed capture control and directional score in all 35. Six lack a reform opportunity. Cumulative weights captureRate negatively at 1.8, antiCaptureSuccess positively at 1.8, captureControl at 2 and directionalScore at 3. Its existing no-missing rule requires an explicit migration before import. Either retain v1 as a unit or version the comparison and recompute the upstream and downstream scores together. For v2, omit the enactment weight only where R = 0, publish that coverage, and check a common-weight comparison without enactment in any scenario. Never impute an enactment failure.
* The prior one-column exercise changing 27 of 100 balanced entries is a supplied sensitivity result. It cannot predict the fully recomputed portfolio. Downstream adoption and reranking belong in Cumulative.

The current v2 reports apply [zero procurement calibration weight](procurement-evidence.md). The accounting-only revision c29374d isolates the denominator effects. Keep the calibration mode as well as the contract version in downstream provenance.
