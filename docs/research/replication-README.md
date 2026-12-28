# When Redirecting Lobbying Changes the Apparent Success of Reform

This is the author's offline research archive. It contains the original software license and named manuscript sources. Keep it separate from double-anonymized review files. Extract the ZIP to a new directory. All commands below run from that directory. No network, API account, cloned repository, cloud service or proprietary statistical package is required.

## Rebuild

Use Python 3.11 or newer with the standard library. The simulation also requires a JDK with both java and javac. The reference environment was Python 3.15.3 and OpenJDK 25. Run without optimization flags. Reserve about 1 GB for Java and 500 MB of free disk space.

```sh
python3 scripts/rebuild-switching-study.py
python3 scripts/rebuild-switching-study.py --simulate --history --remove-awards
```

The first command verifies SHA-256 checksums and derives the tables of estimates, intervals, flips and matching diagnostics from the two compressed ledgers. It also checks composition, outcome accounting, the claim table, the comment draws, the rank defect, the recorded proposal workbook trace and the EPA reader on synthetic fixtures. It requires no original workbook or fresh data access. The second independently compiles and reruns the full Java grid, threshold replay, two historical and one current export pairs, and the award-removal control. It can take considerably longer. Select flags independently for a shorter run. A failed comparison exits with a nonzero status. Keep the fresh extraction intact if diagnosing version differences.

A second implementation in `scripts/check_run_records.py` reconstructs counts from all 80 decisions and independently checks 1,100 pooled estimates and 1,180 paired estimates and intervals per block across ten measures. This is an automated cross-check. Independent human review remains outstanding.

The article uses a 40-run pilot starting at seed 542 and 600 fresh runs starting at 20261228. Both advance by 10007 and use 80 contests. The grid has 110 conditions. See `docs/research/switching-design.md` for the estimands, precision rule and exploratory decisions. In `out/switching`, 1 and 0 indicate captured and protected eligible contests, E and B enacted and blocked reforms. Order is run, then condition, then step within the ordered strings. `reports/switching/composition.csv` gives both capture rates and the enactment denominator. The original reporting timestamp for the scenario CSVs is a fixed serialization constant.

## Reading the results

Start with `reports/article-claim-evidence.csv`. The source and key columns locate every estimate in the archive. Positive differences for capture mean more cases classified as captured. Figure 1 reports reductions and therefore reverses the sign of the regime difference. Positive erosion means a smaller reduction. Interval endpoints are paired run-level Monte Carlo uncertainty on the same scale as the estimate. A blank interval marks descriptive accounting or an unsupported estimand. The 270 rows document calculations, including diagnostics and sensitivities. They are not independent tests.

The experiment keys use low, moderate or strong followed by the freedom level in hundredths. The suffix a0 or a1 disables or enables adaptation. Off retains the original allocation, route changes the portfolio, score activates the extra response terms on the original portfolio, full combines both, and placebo evaluates the response with zero output. See `data/replication/switching/design.csv` for every cell including the controls. `reports/threshold-trace.csv` records the separate post-result replay. `data/replication/legacy-v1` preserves the original definition. `data/replication/accounting-v2` changes only the accounting. The scenario exports directly under `reports` also set the procurement weight to zero.

The 231-row rank check retains only group codes, quarter, inclusion, reporting system and treatment and period indicators. The `scripts/comment_review.py` check reconstructs selection hashes and inclusion probabilities. It verifies availability evidence and leaves request coding open. For the full EPA and comment retrieval procedures see the README files under `data/replication/epa` and `data/replication/comments`. The network commands there are optional and may return later versions. Project-relative links in the research notes outside this subset refer to the public repository at the recorded revision.

## Provenance and privacy

`provenance/revisions.json` identifies the historical source trees and joint article and exhibit revision. `provenance/original-manifest.json` retains the published input hashes. The archive's parallel manifest indexes the same simulator and experiment scripts, with only the calibration input list updated for the reduced files. `provenance/input-versions.csv` maps the files. Empty archive hashes denote unused files. To derive the reduced set from the original snapshot, import `minimize` from `scripts/review_inputs.py` and pass the source directory and a new target directory as paths. Eight CSVs preserve grouping, order, presence, numeric fields and public docket identifiers used by the model. Participant labels are replaced with within-field codes. These data should be used for research only. Administrative registers, comments, workbooks, journal articles and publisher materials remain subject to their sources' terms. The code license does not grant rights in third-party material.

The included EPA and comment inventories summarize evidence. They supply no fitted effect. Retrieving the underlying administrative records is a separate online operation subject to access conditions. The archive contains no SAM raw exports, comment files, contact list, credentials or unpublished human review.

## Typeset the same text

The article and supplement are editable LaTeX. From `paper`, run pdfLaTeX on `strategic-channel-substitution-regulatory-capture.tex`, BibTeX on the same basename, then pdfLaTeX three more times. Run pdfLaTeX twice on `supplement.tex`. Standard LaTeX packages include natbib, booktabs, hyperref and geometry. The alternate layout uses the same body, exhibits and references as the Wiley wrapper. The vector figure is included. The analysis and exhibit checks do not require LaTeX, Inkscape or the Wiley design files.
