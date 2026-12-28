# EPA FY2024 award actions

On 28 December 2026 UTC, **13,381 of 13,381** SAM actions matched **13,381 of 13,381** USAspending actions. Each source had zero duplicate action keys and zero unmatched actions. The scope is the EPA awarding department, signed 1 October 2023 through 30 September 2024 inclusive. The two publications share procurement reporting inputs. Agreement measures transfer across systems. Completeness is relative to their public records and the versions below.

| Population or field | Result |
| --- | --- |
| Independent counts | SAM one-row search and complete JSON header each 13,381. USAspending transaction-count search 12,713 contract actions and 668 indefinite-delivery vehicle (IDV) actions. A contracts-only search returned 12,713. |
| Identity | Award PIID, parent PIID, modification and transaction number, as strings. Transaction number is literal 0 for awards and absent for 668 vehicles. All 13,381 native USAspending transaction keys are distinct. There are 6,724 award keys. |
| Awarding agency | SAM contracting department/subtier 6800/6800 and USAspending awarding agency/subagency 068/6800 throughout. Five SAM identifier-owning subtiers are 4732. Ownership is separate from award administration. |
| Action type | 2,427 originals (modification 0), 10,954 modifications. Family and type agree on every action. |
| Signed dates | 13,381 known pairs agree. Earliest 2 October 2023, latest 30 September 2024. |
| Action obligations | 13,381 known pairs agree as decimals. 6,756 positive, 4,428 zero, 2,197 negative. Net $2,218,966,470.70, including $6,100,615.45 on IDVs. |
| Recipient | 13,381 known UEI pairs agree. Names are outside the join. |
| Competition and solicitation | 13,314 known competition codes agree, 67 both missing. 6,626 known solicitation identifiers agree, 6,755 both missing. |
| Offers | 7,612 known pairs agree, including 3,986 single offers and zero explicit zeros. Both omit 5,769 (928 original awards, 4,790 modified awards, 10 original IDVs, 41 modified IDVs). Parent offers exist for 5,718 of these. Keep them separate. |
| Selection | SAM records 1,957 lowest-price technically acceptable, 3,972 tradeoff, 3,933 other and 3,519 unknown. Among single offers, just 463 carry the first code. Neither one offer nor technical acceptability proves award solely by price. |
| Versions | One JSON member, status F and core/transaction v1.5 throughout. One 297-column CSV member in the 6 November 2026 full archive. Update calendar days differ on 130 records, 125 SAM dates later than the archive date. These are metadata differences, potentially including time zone conventions. No mismatches or unilateral gaps on the eight substantive comparison fields. |

[Counts, strata and hashes](reconciliation.json) and [field exceptions](exceptions.csv) cover every archive member. Exception rows mark missing values, differing known values, unmatched actions and differing update days. One action may contribute several rows. Keys are SHA-256 of the compact JSON array of the four strings in the order above. A blank is missing and a reported zero is known. There is no evidence here for a historical vendor exclusion, protest or safeguard. Dated vendor and event coverage is required before assigning those statuses. The earlier section-limited extract permitted identity checks only.

## Reproduce with authorized inputs

1. Use the [SAM Contract Awards API](https://open.gsa.gov/api/contract-awards/) v1 search. Supply the project credential privately. Set `contractingDepartmentCode=6800` and `dateSigned=[10/01/2023,09/30/2024]`. Save the JSON response to a one-row, offset-zero search. Request the same filters with `format=json` and `emailId=No` without a section filter or pagination. Retrieve the entire ZIP through the documented authenticated download. Keep the ticket, inputs and credential outside source control.
2. Use the [USAspending full FY2024 EPA contract archive](https://files.usaspending.gov/award_data_archive/FY2024_068_Contracts_Full_20261106.zip) and [action-date definition](https://www.usaspending.gov/?glossary=action-date). Compare SAM date signed to USAspending action date and action obligation to federal action obligation. Do not filter on performance, creation or revision dates.
3. From the project root, run the following with the three paths set in the local shell. Omit the final count option for a fresh API check. The script contains the complete query. The public [count response](search-count.json) is for this vintage.

```sh
python3 scripts/reconcile-epa.py --sam-zip "$SAM_ZIP" --sam-count "$SAM_ONE_ROW" \
  --usa-zip "$USA_ZIP" --output out/epa --usa-count data/replication/epa/search-count.json
python3 scripts/test-epa-reconciliation.py
```

The reader consumes every member through its CRC, checks reported totals and input scope, fails on duplicates or missing identifiers, and compares only after matching. Future downloads can differ in compression, corrections and metadata. Reconcile a different vintage separately. The replication kit includes aggregate results and synthetic reader tests. The project keeps the authorized input archives private.
