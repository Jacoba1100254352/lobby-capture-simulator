# Three EPA proposal samples, 28 December 2026 UTC

**Decision. Keep this as a sampling and document-availability study.** It cannot yet support a second article on responses or adoption. No reader has been recruited. Each of the 30 draws per rule remains unassessed. Both endpoints therefore have sample and finite-frame bounds of 0 to 100% in each rule, even with repeat texts collapsed. Request totals, reliability and agreement are undefined. The access counts below measure record availability alone.

| Proposal suffix | Posted IDs on exact proposal | Sample probability | Primary submissions complete | Mirror files with equal / different / unknown stamp | Provisional units after grouping | Complete per grouped units |
|---|---:|---:|---:|---:|---:|---:|
| 2023-0234-0001, oil and gas reporting | 224 | 30/224 | 8/30 | 19 / 2 / 2 | 27 | 5/27 |
| 2019-0424-0255, reporting data elements | 49 | 30/49 | 1/30 | 2 / 30 / 0 | 29 | 1/29 |
| 2023-0330-0001, source reclassification | 506 | 30/506 | 27/30 | 2 / 1 / 0 | 30 | 27/30 |

The [protocol](../../../docs/research/comment-frame-protocol.md) preceded the screen (568b38b). The ID freeze (7c0c3d3) preceded examination of the new final instruments. Among 273 EPA proposal and 997 final-rule records, 13 unique docket/RIN pairs passed the metadata filter. Five were screened in hash order (224, 49, 0, 19, 506 comments). The inclusion probabilities condition on the selected rules and a random-order interpretation of the fixed seed. These are proposal-specific public postings. Mirror lists for the whole dockets include a further 12, 145 and 23 records outside those frames. The design omits unposted comments and abandoned proposals. It samples neither signatories nor unique organizations.

## What the files establish

* `screen`, `frame` and `sample` contain the selection audit, every ranked posting and the selected records. All 779 IDs appeared in [Mirrulations](https://registry.opendata.aws/mirrulations/). Each selected [Regulations.gov](https://open.gsa.gov/api/regulationsgov/) ID, parent object, date and version was checked against the frame. The mirror preserves identical inline comment fields for 90/90, including two empty fields. The parent modification timestamp agrees for 56/90.
* `versions` records each file with public ID and hash where observed. The 60 primary file URLs returned HTTP 403. The mirror yielded 58 attachments of matching size (55 PDFs, two XLSX, one DOCX). For 56 the attachment identifier, order, format, file URL and size agreed. For submissions ending 0234-0206 and 0234-0207, mirror metadata has a parent PDF only. Each primary record lists both a parent PDF and an equal-length attachment. The two missing rendition bytes and the two missing attachment metadata entries are separate gaps. Equal lengths or modification times do not establish identical versions. The 54 submissions with attachments stay unresolved. All 36 inline-only submissions have primary text.
* `availability` and `coverage` preserve all draws. To check exact repetition, group normalized body plus ordered attachment fingerprints within rule. Apply NFKC, case-folding and whitespace collapse. Use extracted text of at least 100 characters for 53 PDFs and one DOCX and file hashes for the other four. One inline group has four members, one attached group has two. This is a provisional, post-draw check. It misses paraphrases and can merge identical text with different visual evidence. Human campaign and request judgments remain separate.
* `instruments` ties all six hashed [GovInfo](https://www.govinfo.gov/app/collection/FR) instruments to their docket and register IDs. `support` records related documents after screening all 592 docket entries. A [data-elements response volume](https://www.epa.gov/system/files/documents/2024-04/public-comments-2024-revisions.pdf) was retrieved from EPA. Its bytes differ in length from the docket entry. Compare versions before coding. The oil and gas response volume, reclassification scope list and redline remain inaccessible here. Search the final preambles as well. The two correction notices and [later revocation notice](https://www.govinfo.gov/content/pkg/FR-2026-01-02/pdf/2025-24202.pdf) are distinct events outside the chosen original final actions. Uniqueness applies to the prespecified key and window only.

## Training and minimum evidence

The [mixer trace](../../../docs/comment-response-document-pilot.md) establishes acknowledgment and EPA's express use of the 35% to 49% range's midpoint. The published input rose 17 percentage points from the 25% proposal. The [response](https://www.epa.gov/system/files/documents/2024-03/420r24007.pdf) at PDF pp. 557–558 and the [final analysis](https://nepis.epa.gov/Exe/ZyPDF.cgi?Dockey=P101A93R.pdf) at pp. 236–237 support these distinct codes. The two byte-matched proposal workbooks pass the native lookup and fuel-denominator checks. A 25% multiplier on driving fuel corresponds to 20% of driving plus auxiliary fuel in the proposal. The 42% figure is a published input. The final calculation remains unknown. On 28 December, agency metadata for EPA-HQ-OAR-2022-0985-3877 still listed a 7,469,339-byte model and 313,581-byte calculator. Both requests returned HTTP 403. Obtain those exact versions or authenticated equivalents, trace the mixer row and dependencies, and compare verified final outputs with and without the input change. Keep this training case outside the three samples.

For the pilot, resolve primary attachment and response versions or carry conservative missing-data bounds. Obtain two independent segmentations and disposition codings, preserve the pre-adjudication comparison and have a third reader resolve conflicts. Report rule-level results and precision under submission and template weights before expansion. A recorded response and a matching change do not identify a particular sponsor's causal effect.

## Reproduction

`python3 scripts/comment_review.py` verifies the frozen hashes, selection, file coverage and historical rank result without network access. `--prepare` creates two empty local review forms and matching/adjudication templates once. In a new checkout with the authorized API environment, run the following to compare a fresh vintage. Keep all raw returns private. Live versions can change. These commands write a comparison outside the frozen tables. The availability step intentionally audits the committed sample.

```sh
. scripts/load-env.sh
python3 scripts/comment_frame.py --cache data/raw/uptake-recheck --output out/uptake-frame
python3 scripts/comment_availability.py --cache data/raw/uptake-recheck --fetch --output out/uptake-availability
```

The download step uses Poppler's `pdftotext`. A new vintage must preserve changed identifiers and timestamps as discrepancies. Redistribute the public identifiers and derived checks here, without submitter text, attachments, contact records or reviewer files.
