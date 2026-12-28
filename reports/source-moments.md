# Source Moments

These are direct moments from normalized calibration tables. They are source diagnostics, not causal estimates.

## Representativeness Warnings

- Snapshot EO 12866 meeting rows have limited requestor-client disclosure coverage; access-channel diagnostics should remain source-bounded.
- Snapshot procurement uses an archived USAspending bulk transaction summary (6449101 rows) as the preferred public denominator; remaining procurement evidence work is SAM/FPDS coding reconciliation, protest/exclusion/firewall overlays, and causal calibration rather than bulk acquisition.
- Snapshot procurement modification incidence differs by denominator: action-row share 0.1702, distinct-award share 0.1067, and amount-weighted share 0.5955; the benchmark crosswalk keeps these denominators separate while SAM/FPDS coding and causal calibration remain future evidence work.

| Scope | Source | Metric | Value | Evidence | Notes |
| --- | --- | --- | ---: | --- | --- |
| snapshot | lda | `ldaRows` | 121.0000 | observed | normalized LDA rows |
| snapshot | lda | `ldaTotalSpend` | 1.1295 | observed | sum of normalized LDA amount |
| snapshot | lda | `lobbyingClientTop1Share` | 0.3763 | observed | largest client share of normalized LDA amount |
| snapshot | lda | `lobbyingClientTop3Share` | 0.8898 | observed | top three clients share of normalized LDA amount |
| snapshot | lda | `lobbyingRegistrantTop3Share` | 0.8898 | observed | top three registrants share of normalized LDA amount |
| snapshot | lda | `lobbyingSectorTopShare` | 0.5551 | observed | largest issue-domain share of normalized LDA amount |
| snapshot | lda | `lobbyingDisclosureLagMean` | 0.1000 | observed | mean normalized LDA disclosure lag |
| snapshot | lda | `coveredOfficialShareMean` | 0.2000 | observed_proxy | mean share of covered-official contact visibility |
| snapshot | lda | `lobbyingClientHerfindahl` | 0.2885 | observed | client concentration Herfindahl over normalized LDA amount |
| snapshot | fec | `fecRows` | 1268.0000 | observed | normalized OpenFEC rows |
| snapshot | fec | `fecTotalReceipts` | 946.5268 | observed | sum of normalized FEC amount |
| snapshot | fec | `fecDonorTop1Share` | 0.1436 | observed | largest donor share of normalized FEC amount |
| snapshot | fec | `fecDonorTop3Share` | 0.3668 | observed | top three donor share of normalized FEC amount |
| snapshot | fec | `fecDonorGini` | 0.8032 | observed | donor amount Gini across normalized FEC rows |
| snapshot | fec | `fecRecipientTop3Share` | 0.7505 | observed | top three recipient share of normalized FEC amount |
| snapshot | fec | `fecLargeDonorWeightedShare` | 0.9457 | observed_proxy | amount-weighted normalized large donor share |
| snapshot | fec | `moneyFlowTraceability` | 0.6183 | observed_proxy | amount-weighted traceability across all normalized FEC rows |
| snapshot | fec | `darkMoneyRows` | 573.0000 | observed_proxy | DARK_MONEY rows from FEC or explicit dark-money/opaque-capacity bridge panels |
| snapshot | fec | `darkMoneyCapacityProxyRows` | 493.0000 | observed_proxy | DARK_MONEY rows marked as IRS EO BMF opaque-capacity proxies |
| snapshot | fec | `darkMoneyDirectRoutingRows` | 80.0000 | observed | non-proxy DARK_MONEY rows that can support direct hidden-donor or nonprofit-routing evidence |
| snapshot | fec | `darkMoneyDirectRoutingSourceShare` | 0.0778 | observed | non-proxy DARK_MONEY share of normalized campaign-finance plus bridge amount |
| snapshot | fec | `darkMoneyDirectVisibility` | 0.0607 | inferred | amount-weighted traceability among non-proxy DARK_MONEY routing rows only |
| snapshot | fec | `darkMoneySourceShare` | 0.1015 | observed_proxy | DARK_MONEY or opaque-capacity bridge share of normalized campaign-finance plus bridge amount |
| snapshot | fec | `superPacSourceShare` | 0.0070 | observed_proxy | SUPER_PAC share of normalized campaign-finance plus bridge amount |
| snapshot | fec | `opaqueElectoralSourceShare` | 0.1085 | observed_proxy | DARK_MONEY plus SUPER_PAC share of normalized campaign-finance plus bridge amount |
| snapshot | fec | `electioneeringRows` | 68.0000 | observed | normalized OpenFEC electioneering communication rows |
| snapshot | fec | `communicationCostRows` | 200.0000 | observed | normalized OpenFEC communication-cost rows |
| snapshot | fec | `electoralCommunicationRows` | 268.0000 | observed | normalized electioneering plus communication-cost rows |
| snapshot | fec | `electoralCommunicationSourceShare` | 0.0103 | observed_proxy | electioneering and communication-cost share of normalized campaign-finance plus bridge amount |
| snapshot | fec | `electoralCommunicationTraceabilityMean` | 0.5238 | observed_proxy | amount-weighted traceability among electioneering and communication-cost rows |
| snapshot | fec | `outsideSpendingRows` | 1241.0000 | observed | normalized independent expenditure, super PAC, dark-money, association, electioneering, or communication-cost rows |
| snapshot | fec | `outsideSpendingSourceShare` | 0.1188 | observed_proxy | outside-spending bridge share of normalized campaign-finance plus bridge amount |
| snapshot | fec | `outsideSpendingTop3SourceShare` | 0.6575 | observed_proxy | top three outside spenders by normalized amount |
| snapshot | fec | `outsideSpendingDisclosureLagMean` | 0.4839 | observed_proxy | amount-weighted reporting lag among outside-spending rows |
| snapshot | fec | `publicFinancingRows` | 136.0000 | observed_proxy | public-match or voucher rows from FEC or explicit public-financing panel |
| snapshot | fec | `publicFinancingProgramCount` | 2.0000 | observed_proxy | distinct public-financing program sources represented |
| snapshot | fec | `publicFinancingVoucherRows` | 4.0000 | observed | democracy-voucher rows from explicit public-financing panels |
| snapshot | fec | `publicFinancingMatchingRows` | 132.0000 | observed | public matching-fund rows from explicit public-financing panels |
| snapshot | fec | `publicFinancingVoucherAmount` | 0.0977 | observed_proxy | sum of normalized democracy-voucher amount |
| snapshot | fec | `publicFinancingProgramAmount` | 87.0535 | observed_proxy | sum of public-match and voucher bridge amount |
| snapshot | fec | `publicFinancingSourceShare` | 0.0757 | observed_proxy | public-match or voucher share of normalized campaign-finance plus bridge amount |
| snapshot | fec | `publicFinancingTraceabilityMean` | 0.9600 | observed_proxy | amount-weighted traceability among public-financing rows |
| snapshot | fec | `publicFinancingLargeDonorWeightedShare` | 0.0999 | observed_proxy | amount-weighted large-donor share among public-financing rows |
| snapshot | regulatory | `regulatoryRows` | 200.0000 | observed | normalized regulatory rows |
| snapshot | regulatory | `commentVolumeMean` | 119.7000 | observed_proxy | mean normalized comment volume |
| snapshot | regulatory | `commentVolumeTop1DocketShare` | 0.0752 | observed_proxy | largest docket share of normalized comments |
| snapshot | regulatory | `commentTemplateShareMean` | 0.4600 | observed_proxy | mean normalized template share |
| snapshot | regulatory | `commentAuthenticationShareMean` | 0.3200 | observed_proxy | mean normalized authentication share |
| snapshot | regulatory | `commentFloodingIndex` | 0.3072 | proxy | combined top-docket concentration, template share, and low-authentication pressure |
| snapshot | regulatory | `technicalClaimCredibilityMean` | 0.5000 | proxy | mean normalized technical claim credibility |
| snapshot | oira-meetings | `oiraMeetingRows` | 10.0000 | observed | normalized Reginfo.gov EO 12866 public meeting rows |
| snapshot | oira-meetings | `oiraMeetingDetailFetchedShare` | 1.0000 | diagnostic | share of meeting rows with detail pages fetched |
| snapshot | oira-meetings | `oiraMeetingParticipantDisclosureShare` | 1.0000 | observed | share of rows with requestor or participant disclosure fields populated |
| snapshot | oira-meetings | `oiraMeetingClientDisclosureShare` | 0.4000 | observed | share of rows with requestor-client disclosure |
| snapshot | oira-meetings | `oiraMeetingAgencyCount` | 3.0000 | observed | distinct agency acronyms in normalized EO 12866 meeting rows |
| snapshot | oira-meetings | `oiraMeetingRinCount` | 4.0000 | observed | distinct RINs in normalized EO 12866 meeting rows |
| snapshot | oira-meetings | `oiraMeetingRequestorTop3Share` | 0.3000 | observed_proxy | top three requestors by normalized EO 12866 meeting count |
| snapshot | oira-meetings | `oiraMeetingClientTop3Share` | 0.8000 | observed_proxy | top three requestor clients by normalized EO 12866 meeting count |
| snapshot | oira-meetings | `oiraMeetingCompletedShare` | 0.0000 | observed | share of rows marked completed |
| snapshot | oira-meetings | `oiraMeetingScheduledShare` | 1.0000 | observed | share of rows marked scheduled |
| snapshot | usaspending | `procurementRows` | 200.0000 | observed | normalized USAspending award rows |
| snapshot | usaspending | `procurementBridgeRows` | 150.0000 | observed | multi-agency USAspending bridge rows, if available |
| snapshot | usaspending | `procurementActionRows` | 28103.0000 | observed | primary procurement action denominator from stratified USAspending transaction/action rows |
| snapshot | usaspending | `procurementUsaspendingActionRows` | 28103.0000 | observed | normalized USAspending transaction/action rows, if available |
| snapshot | usaspending | `procurementNationalActionRows` | 1500.0000 | observed | national-volume no-agency-filtered USAspending transaction/action rows, if available |
| snapshot | usaspending | `procurementNationalActionAgencyCount` | 17.0000 | diagnostic | distinct awarding agencies in the national-volume USAspending transaction/action panel |
| snapshot | sam | `procurementSamContractAwardRows` | 0.0000 | observed | normalized SAM.gov Contract Awards rows, if available |
| snapshot | usaspending | `procurementActionPanelUsaspendingSample` | 1.0000 | diagnostic | 1 when the primary procurement action denominator uses USAspending transaction/action rows |
| snapshot | sam | `procurementActionPanelSamSample` | 0.0000 | diagnostic | 1 when the primary procurement action denominator uses SAM.gov Contract Awards rows |
| snapshot | usaspending | `procurementConcentrationPanelRows` | 1500.0000 | diagnostic | rows used for concentration moments from national-volume no-agency-filtered USAspending transaction/action rows |
| snapshot | usaspending | `procurementConcentrationPanelAgencyCount` | 17.0000 | observed | distinct awarding agencies in the procurement concentration panel |
| snapshot | usaspending | `procurementConcentrationPanelActionSample` | 1.0000 | diagnostic | 1 when procurement concentration moments use a transaction/action panel |
| snapshot | usaspending | `procurementConcentrationPanelNationalVolumeSample` | 1.0000 | diagnostic | 1 when procurement concentration moments use the national-volume no-agency-filtered USAspending action panel |
| snapshot | usaspending | `procurementConcentrationPanelTopAwardSample` | 0.0000 | diagnostic | 1 when procurement concentration moments use the multi-agency top-award bridge |
| snapshot | usaspending | `procurementCompetitionPanelRows` | 200.0000 | diagnostic | rows used for competition moments from normalized USAspending award rows with competition fields |
| snapshot | usaspending | `procurementModificationPanelRows` | 28103.0000 | diagnostic | rows used for modification moments from stratified USAspending transaction/action rows |
| snapshot | usaspending | `procurementBridgeAgencyCount` | 6.0000 | observed | distinct awarding agencies in procurement source moment panel |
| snapshot | usaspending | `procurementActionAgencyCount` | 12.0000 | diagnostic | distinct awarding agencies in the primary transaction/action panel from stratified USAspending transaction/action rows |
| snapshot | usaspending | `procurementBridgeTopAwardSample` | 1.0000 | diagnostic | 1 when a separate multi-agency top-award bridge is available |
| snapshot | usaspending | `procurementLatestTransactionModificationProxy` | 1.0000 | diagnostic | 1 when latest-transaction enrichment exists but is kept separate from action-level modification incidence |
| snapshot | usaspending | `procurementTotalAwards` | 194287.2847 | observed | sum of national-volume no-agency-filtered USAspending transaction/action rows amount |
| snapshot | usaspending | `procurementRecipientTop1Share` | 0.1139 | observed | largest recipient share of national-volume no-agency-filtered USAspending transaction/action rows amount |
| snapshot | usaspending | `procurementRecipientTop3Share` | 0.2753 | observed | top three recipients share of national-volume no-agency-filtered USAspending transaction/action rows amount |
| snapshot | usaspending | `procurementRecipientHerfindahl` | 0.0403 | observed | recipient award-amount Herfindahl over national-volume no-agency-filtered USAspending transaction/action rows |
| snapshot | usaspending | `procurementAgencyTop1Share` | 0.5889 | observed | largest awarding agency share of national-volume no-agency-filtered USAspending transaction/action rows amount |
| snapshot | usaspending | `procurementAgencyTop1CountShare` | 0.7167 | diagnostic | largest awarding agency row-count share of national-volume no-agency-filtered USAspending transaction/action rows |
| snapshot | usaspending | `procurementAgencyHerfindahl` | 0.4056 | observed | awarding-agency amount Herfindahl over national-volume no-agency-filtered USAspending transaction/action rows |
| snapshot | usaspending | `procurementSubAgencyTop3Share` | 0.5753 | observed | top three sub-agencies share of national-volume no-agency-filtered USAspending transaction/action rows amount |
| snapshot | usaspending | `procurementAwardCount` | 1500.0000 | observed | sum of normalized award or transaction counts in national-volume no-agency-filtered USAspending transaction/action rows |
| snapshot | usaspending | `procurementKnownOfferRows` | 137.0000 | diagnostic | award rows with a reported offer count |
| snapshot | usaspending | `procurementSingleBidShare` | 0.3431 | observed_proxy | one offer among 137 records with reported offers, of 200 awards |
| snapshot | usaspending | `procurementAmountWeightedSingleBidShare` | 0.2830 | observed_proxy | share of positive award dollars with reported offer counts going to single bids |
| snapshot | usaspending | `procurementInitialAwardShare` | 0.5779 | observed_proxy | share of stratified USAspending transaction/action rows that appear to be initial awards |
| snapshot | usaspending | `procurementExPostModificationShare` | 0.4221 | observed_proxy | share of stratified USAspending transaction/action rows marked as ex-post modifications or nonzero modification sequence |
| snapshot | usaspending | `procurementActionDistinctAwards` | 23810.0000 | diagnostic | distinct PIID/award identifiers in stratified USAspending transaction/action rows used for award-level modification diagnostics |
| snapshot | usaspending | `procurementModifiedAwardCount` | 8196.0000 | diagnostic | distinct PIID/award identifiers in stratified USAspending transaction/action rows with at least one ex-post modification row |
| snapshot | usaspending | `procurementModifiedAwardShare` | 0.3442 | observed_proxy | share of distinct PIID/award identifiers in stratified USAspending transaction/action rows with at least one ex-post modification row |
| snapshot | usaspending | `procurementModificationActionsPerModifiedAward` | 1.4472 | diagnostic | mean modified action rows per modified PIID/award identifier in stratified USAspending transaction/action rows |
| snapshot | usaspending | `procurementAmountWeightedModificationShare` | 0.6344 | observed_proxy | award-amount share of stratified USAspending transaction/action rows marked as ex-post modifications |
| snapshot | usaspending | `procurementActionModificationRows` | 11861.0000 | diagnostic | primary transaction/action rows from stratified USAspending transaction/action rows marked as ex-post modifications |
| snapshot | usaspending | `procurementLimitedCompetitionShare` | 0.2700 | observed_proxy | limited procedure among known procedures, separate from offer counts |
| snapshot | usaspending | `procurementKnownUeiShare` | 1.0000 | diagnostic | share of normalized award rows carrying a recipient UEI |
| snapshot | usaspending | `procurementKnownPiidShare` | 1.0000 | diagnostic | share of normalized award rows carrying a procurement instrument identifier |
| snapshot | usaspending-bulk | `procurementActionRows` | 6449101.0000 | observed | USAspending public bulk transaction download summary; normalized CSV/ZIP payloads are archived outside git |
| snapshot | usaspending-bulk | `procurementBulkTransactionRows` | 6449101.0000 | observed | USAspending public bulk transaction download summary; normalized CSV/ZIP payloads are archived outside git |
| snapshot | usaspending-bulk | `procurementUsaspendingBulkSummaryRows` | 6449101.0000 | diagnostic | USAspending public bulk transaction download summary; normalized CSV/ZIP payloads are archived outside git |
| snapshot | usaspending-bulk | `procurementActionPanelBulkSample` | 1.0000 | diagnostic | 1 when the primary procurement action denominator uses the USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementActionPanelUsaspendingSample` | 0.0000 | diagnostic | bounded USAspending action rows are superseded by the archived bulk summary for action-denominator moments |
| snapshot | usaspending-bulk | `procurementActionPanelSamSample` | 0.0000 | diagnostic | SAM.gov Contract Awards is not the active primary action denominator |
| snapshot | usaspending-bulk | `procurementConcentrationPanelRows` | 6449101.0000 | diagnostic | rows summarized in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementConcentrationPanelAgencyCount` | 12.0000 | observed | distinct awarding agencies in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementConcentrationPanelActionSample` | 1.0000 | diagnostic | 1 when procurement concentration moments use a transaction/action panel |
| snapshot | usaspending-bulk | `procurementConcentrationPanelNationalVolumeSample` | 0.0000 | diagnostic | bulk summary is agency-scoped rather than no-filter national-volume |
| snapshot | usaspending-bulk | `procurementConcentrationPanelTopAwardSample` | 0.0000 | diagnostic | bulk summary is not a top-award bridge |
| snapshot | usaspending-bulk | `procurementModificationPanelRows` | 6449101.0000 | diagnostic | rows summarized in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementActionAgencyCount` | 12.0000 | diagnostic | distinct awarding agencies in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementBridgeTopAwardSample` | 0.0000 | diagnostic | bulk summary supersedes top-award bridge for action-denominator moments |
| snapshot | usaspending-bulk | `procurementLatestTransactionModificationProxy` | 0.0000 | diagnostic | bulk summary uses transaction rows rather than latest-transaction enrichment |
| snapshot | usaspending-bulk | `procurementTotalAwards` | 774172.8475 | observed | sum of USAspending bulk transaction amount |
| snapshot | usaspending-bulk | `procurementRecipientTop1Share` | 0.0552 | observed | largest recipient amount share in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementRecipientTop3Share` | 0.1141 | observed | top three recipient amount share in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementRecipientHerfindahl` | 0.0078 | observed | recipient amount Herfindahl in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementAgencyTop1Share` | 0.6264 | observed | largest agency amount share in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementAgencyTop1CountShare` | 0.6854 | diagnostic | largest agency row-count share in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementAgencyHerfindahl` | 0.4133 | observed | agency amount Herfindahl in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementSingleBidFrequency` | 0.1098 | diagnostic | rows with one known offer per transaction including missing records in the denominator |
| snapshot | usaspending-bulk | `procurementBulkSingleBidShare` |  | unavailable | one offer among transaction rows with a reported offer count |
| snapshot | usaspending-bulk | `procurementAmountWeightedSingleBidShare` |  | unavailable | no independent field and denominator in the compact archive |
| snapshot | usaspending-bulk | `procurementInitialAwardShare` | 0.8298 | observed_proxy | initial-action share in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementExPostModificationShare` | 0.1702 | observed_proxy | modified-action share in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementActionDistinctAwards` | 5740062.0000 | diagnostic | distinct PIID/award identifiers in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementModifiedAwardCount` | 612402.0000 | diagnostic | distinct PIID/award identifiers with at least one modified row in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementModifiedAwardShare` | 0.1067 | observed_proxy | distinct-award modification share in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementModificationActionsPerModifiedAward` | 1.7920 | diagnostic | modified rows per modified PIID/award identifier in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementAmountWeightedModificationShare` | 0.5955 | observed_proxy | amount-weighted modification share in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementActionModificationRows` | 1097429.0000 | diagnostic | modified action rows in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementPriceOnlyAwardShare` |  | unavailable | no independent field and denominator in the compact archive |
| snapshot | usaspending-bulk | `procurementLimitedCompetitionShare` |  | unavailable | no independent field and denominator in the compact archive |
| snapshot | usaspending-bulk | `procurementProtestShare` |  | unavailable | no independent field and denominator in the compact archive |
| snapshot | usaspending-bulk | `procurementExclusionShare` |  | unavailable | no independent field and denominator in the compact archive |
| snapshot | usaspending-bulk | `procurementFirewallCoverageShare` |  | unavailable | no independent field and denominator in the compact archive |
| snapshot | usaspending-bulk | `procurementKnownUeiShare` | 1.0000 | diagnostic | UEI coverage in USAspending bulk transaction summary |
| snapshot | usaspending-bulk | `procurementKnownPiidShare` | 1.0000 | diagnostic | PIID coverage in USAspending bulk transaction summary |
| snapshot | usaspending | `procurementPriceOnlyAwardShare` |  | unavailable | selection based solely on price among 0 of 200 award records with evidence |
| snapshot | usaspending | `procurementPriceOnlyAwardEvidenceUnavailableRows` | 200.0000 | diagnostic | records without evidence of selection based solely on price |
| snapshot | usaspending | `procurementProtestShare` |  | unavailable | protest filing among 0 of 200 award records with evidence |
| snapshot | usaspending | `procurementProtestEvidenceUnavailableRows` | 200.0000 | diagnostic | records without evidence of protest filing |
| snapshot | usaspending | `procurementExclusionShare` |  | unavailable | vendor status with dated coverage among 0 of 200 award records with evidence |
| snapshot | usaspending | `procurementExclusionEvidenceUnavailableRows` | 200.0000 | diagnostic | records without evidence of vendor status with dated coverage |
| snapshot | usaspending | `procurementFirewallCoverageShare` |  | unavailable | documented safeguard coverage among 0 of 200 award records with evidence |
| snapshot | usaspending | `procurementFirewallCoverageEvidenceUnavailableRows` | 200.0000 | diagnostic | records without evidence of documented safeguard coverage |
| snapshot | revolving-door | `revolvingDoorRows` | 803.0000 | observed | normalized revolving-door rows |
| snapshot | revolving-door | `revolvingDoorFixtureShare` | 0.0000 | diagnostic | share of rows marked as tracked fixture rather than live/exported source |
| snapshot | revolving-door | `revolvingDoorFormerOfficialShare` | 1.0000 | observed_proxy | share of rows with former official role |
| snapshot | revolving-door | `revolvingDoorAgencyTop1Share` | 0.4919 | observed_proxy | largest agency share of normalized revolving-door rows |
| snapshot | revolving-door | `revolvingDoorCoolingOffUnderOneYearShare` | 0.0000 | observed_proxy | share of rows with cooling-off interval below one year |
| snapshot | revolving-door | `revolvingDoorCoolingOffMeanMonths` | 12.0000 | observed_proxy | mean cooling-off interval in months |
| snapshot | revolving-door | `revolvingDoorHighInfluenceShare` | 0.0000 | proxy | share of rows with high normalized influence |
| snapshot | revolving-door | `revolvingDoorInfluenceWeightedFormerOfficialShare` | 1.0000 | proxy | influence-weighted former-official share |
| snapshot | revolving-door | `revolvingDoorInfluenceMean` | 0.3400 | proxy | mean normalized influence share from source panel |
| snapshot | revolving-door | `revolvingDoorConfidenceMean` | 0.7400 | diagnostic | mean source-match confidence for revolving-door records |
| snapshot | intermediary | `intermediaryRows` | 3853.0000 | observed | normalized nonprofit, 527, association, or think-tank intermediary rows |
| snapshot | intermediary | `intermediaryTotalRevenue` | 31494.8492 | observed_proxy | sum of normalized intermediary revenue |
| snapshot | intermediary | `intermediaryPoliticalSpendShare` | 0.0340 | observed_proxy | political spend share of normalized intermediary revenue |
| snapshot | intermediary | `intermediaryTop3RevenueShare` | 0.1831 | observed_proxy | top three intermediary organizations by revenue |
| snapshot | intermediary | `intermediaryDonorDisclosureMean` | 0.6397 | observed_proxy | mean donor/source disclosure score |
| snapshot | intermediary | `intermediaryAssociationShare` | 0.1604 | observed_proxy | share of rows marked 501(c)(6) association |
| snapshot | intermediary | `intermediaryC4Share` | 0.0511 | observed_proxy | share of rows marked 501(c)(4) social welfare |
| snapshot | intermediary | `intermediaryC3Share` | 0.5671 | observed_proxy | share of rows marked 501(c)(3) nonprofit |
| snapshot | intermediary | `intermediary527Rows` | 500.0000 | observed | normalized IRS 527/Form 8872 intermediary rows |
| snapshot | intermediary | `intermediary527PoliticalSpend` | 857.0814 | observed_proxy | sum of normalized 527/IRS 8872 political spending |
| snapshot | intermediary | `intermediary527PoliticalSpendShare` | 0.8013 | observed_proxy | 527/IRS 8872 share of intermediary political spending |
| snapshot | intermediary | `intermediary527DonorDisclosureMean` | 0.7148 | observed_proxy | mean donor/source disclosure among 527/IRS 8872 rows |
| snapshot | intermediary | `intermediaryGrantmakingShare` | 0.0114 | observed_proxy | grantmaking share of normalized intermediary revenue |
| fixture | lda | `ldaRows` | 4.0000 | observed | normalized LDA rows |
| fixture | lda | `ldaTotalSpend` | 30.5000 | observed | sum of normalized LDA amount |
| fixture | lda | `lobbyingClientTop1Share` | 0.2984 | observed | largest client share of normalized LDA amount |
| fixture | lda | `lobbyingClientTop3Share` | 0.8230 | observed | top three clients share of normalized LDA amount |
| fixture | lda | `lobbyingRegistrantTop3Share` | 0.8230 | observed | top three registrants share of normalized LDA amount |
| fixture | lda | `lobbyingSectorTopShare` | 0.2984 | observed | largest issue-domain share of normalized LDA amount |
| fixture | lda | `lobbyingDisclosureLagMean` | 0.4925 | observed | mean normalized LDA disclosure lag |
| fixture | lda | `coveredOfficialShareMean` | 0.2500 | observed_proxy | mean share of covered-official contact visibility |
| fixture | lda | `lobbyingClientHerfindahl` | 0.2580 | observed | client concentration Herfindahl over normalized LDA amount |
| fixture | fec | `fecRows` | 5.0000 | observed | normalized OpenFEC rows |
| fixture | fec | `fecTotalReceipts` | 20.8000 | observed | sum of normalized FEC amount |
| fixture | fec | `fecDonorTop1Share` | 0.3269 | observed | largest donor share of normalized FEC amount |
| fixture | fec | `fecDonorTop3Share` | 0.7356 | observed | top three donor share of normalized FEC amount |
| fixture | fec | `fecDonorGini` | 0.1981 | observed | donor amount Gini across normalized FEC rows |
| fixture | fec | `fecRecipientTop3Share` | 1.0000 | observed | top three recipient share of normalized FEC amount |
| fixture | fec | `fecLargeDonorWeightedShare` | 0.6081 | observed_proxy | amount-weighted normalized large donor share |
| fixture | fec | `moneyFlowTraceability` | 0.6648 | observed_proxy | amount-weighted traceability across all normalized FEC rows |
| fixture | fec | `darkMoneyRows` | 1.0000 | observed_proxy | DARK_MONEY rows from FEC or explicit dark-money/opaque-capacity bridge panels |
| fixture | fec | `darkMoneyCapacityProxyRows` | 0.0000 | observed_proxy | DARK_MONEY rows marked as IRS EO BMF opaque-capacity proxies |
| fixture | fec | `darkMoneyDirectRoutingRows` | 1.0000 | observed | non-proxy DARK_MONEY rows that can support direct hidden-donor or nonprofit-routing evidence |
| fixture | fec | `darkMoneyDirectRoutingSourceShare` | 0.0905 | observed | non-proxy DARK_MONEY share of normalized campaign-finance plus bridge amount |
| fixture | fec | `darkMoneyDirectVisibility` | 0.2400 | inferred | amount-weighted traceability among non-proxy DARK_MONEY routing rows only |
| fixture | fec | `darkMoneySourceShare` | 0.0905 | observed_proxy | DARK_MONEY or opaque-capacity bridge share of normalized campaign-finance plus bridge amount |
| fixture | fec | `superPacSourceShare` | 0.1067 | observed_proxy | SUPER_PAC share of normalized campaign-finance plus bridge amount |
| fixture | fec | `opaqueElectoralSourceShare` | 0.1972 | observed_proxy | DARK_MONEY plus SUPER_PAC share of normalized campaign-finance plus bridge amount |
| fixture | fec | `electioneeringRows` | 0.0000 | observed | normalized OpenFEC electioneering communication rows |
| fixture | fec | `communicationCostRows` | 0.0000 | observed | normalized OpenFEC communication-cost rows |
| fixture | fec | `electoralCommunicationRows` | 0.0000 | observed | normalized electioneering plus communication-cost rows |
| fixture | fec | `electoralCommunicationSourceShare` | 0.0000 | observed_proxy | electioneering and communication-cost share of normalized campaign-finance plus bridge amount |
| fixture | fec | `electoralCommunicationTraceabilityMean` | 0.0000 | observed_proxy | amount-weighted traceability among electioneering and communication-cost rows |
| fixture | fec | `outsideSpendingRows` | 2.0000 | observed | normalized independent expenditure, super PAC, dark-money, association, electioneering, or communication-cost rows |
| fixture | fec | `outsideSpendingSourceShare` | 0.1972 | observed_proxy | outside-spending bridge share of normalized campaign-finance plus bridge amount |
| fixture | fec | `outsideSpendingTop3SourceShare` | 1.0000 | observed_proxy | top three outside spenders by normalized amount |
| fixture | fec | `outsideSpendingDisclosureLagMean` | 0.2800 | observed_proxy | amount-weighted reporting lag among outside-spending rows |
| fixture | fec | `publicFinancingRows` | 5.0000 | observed_proxy | public-match or voucher rows from FEC or explicit public-financing panel |
| fixture | fec | `publicFinancingProgramCount` | 5.0000 | observed_proxy | distinct public-financing program sources represented |
| fixture | fec | `publicFinancingVoucherRows` | 2.0000 | observed | democracy-voucher rows from explicit public-financing panels |
| fixture | fec | `publicFinancingMatchingRows` | 3.0000 | observed | public matching-fund rows from explicit public-financing panels |
| fixture | fec | `publicFinancingVoucherAmount` | 6.6000 | observed_proxy | sum of normalized democracy-voucher amount |
| fixture | fec | `publicFinancingProgramAmount` | 18.4000 | observed_proxy | sum of public-match and voucher bridge amount |
| fixture | fec | `publicFinancingSourceShare` | 0.4269 | observed_proxy | public-match or voucher share of normalized campaign-finance plus bridge amount |
| fixture | fec | `publicFinancingTraceabilityMean` | 0.9638 | observed_proxy | amount-weighted traceability among public-financing rows |
| fixture | fec | `publicFinancingLargeDonorWeightedShare` | 0.1179 | observed_proxy | amount-weighted large-donor share among public-financing rows |
| fixture | regulatory | `regulatoryRows` | 4.0000 | observed | normalized regulatory rows |
| fixture | regulatory | `commentVolumeMean` | 1147.5000 | observed_proxy | mean normalized comment volume |
| fixture | regulatory | `commentVolumeTop1DocketShare` | 0.3922 | observed_proxy | largest docket share of normalized comments |
| fixture | regulatory | `commentTemplateShareMean` | 0.4800 | observed_proxy | mean normalized template share |
| fixture | regulatory | `commentAuthenticationShareMean` | 0.3100 | observed_proxy | mean normalized authentication share |
| fixture | regulatory | `commentFloodingIndex` | 0.4888 | proxy | combined top-docket concentration, template share, and low-authentication pressure |
| fixture | regulatory | `technicalClaimCredibilityMean` | 0.4875 | proxy | mean normalized technical claim credibility |
| fixture | oira-meetings | `oiraMeetingRows` | 1.0000 | observed | normalized Reginfo.gov EO 12866 public meeting rows |
| fixture | oira-meetings | `oiraMeetingDetailFetchedShare` | 1.0000 | diagnostic | share of meeting rows with detail pages fetched |
| fixture | oira-meetings | `oiraMeetingParticipantDisclosureShare` | 1.0000 | observed | share of rows with requestor or participant disclosure fields populated |
| fixture | oira-meetings | `oiraMeetingClientDisclosureShare` | 1.0000 | observed | share of rows with requestor-client disclosure |
| fixture | oira-meetings | `oiraMeetingAgencyCount` | 1.0000 | observed | distinct agency acronyms in normalized EO 12866 meeting rows |
| fixture | oira-meetings | `oiraMeetingRinCount` | 1.0000 | observed | distinct RINs in normalized EO 12866 meeting rows |
| fixture | oira-meetings | `oiraMeetingRequestorTop3Share` | 1.0000 | observed_proxy | top three requestors by normalized EO 12866 meeting count |
| fixture | oira-meetings | `oiraMeetingClientTop3Share` | 1.0000 | observed_proxy | top three requestor clients by normalized EO 12866 meeting count |
| fixture | oira-meetings | `oiraMeetingCompletedShare` | 0.0000 | observed | share of rows marked completed |
| fixture | oira-meetings | `oiraMeetingScheduledShare` | 1.0000 | observed | share of rows marked scheduled |
| fixture | usaspending | `procurementRows` | 5.0000 | observed | normalized USAspending award rows |
| fixture | usaspending | `procurementBridgeRows` | 0.0000 | observed | multi-agency USAspending bridge rows, if available |
| fixture | usaspending | `procurementActionRows` | 5.0000 | observed | primary procurement action denominator from stratified USAspending transaction/action rows |
| fixture | usaspending | `procurementUsaspendingActionRows` | 5.0000 | observed | normalized USAspending transaction/action rows, if available |
| fixture | usaspending | `procurementNationalActionRows` | 0.0000 | observed | national-volume no-agency-filtered USAspending transaction/action rows, if available |
| fixture | usaspending | `procurementNationalActionAgencyCount` | 0.0000 | diagnostic | distinct awarding agencies in the national-volume USAspending transaction/action panel |
| fixture | sam | `procurementSamContractAwardRows` | 0.0000 | observed | normalized SAM.gov Contract Awards rows, if available |
| fixture | usaspending | `procurementActionPanelUsaspendingSample` | 1.0000 | diagnostic | 1 when the primary procurement action denominator uses USAspending transaction/action rows |
| fixture | sam | `procurementActionPanelSamSample` | 0.0000 | diagnostic | 1 when the primary procurement action denominator uses SAM.gov Contract Awards rows |
| fixture | usaspending | `procurementConcentrationPanelRows` | 5.0000 | diagnostic | rows used for concentration moments from normalized USAspending award rows |
| fixture | usaspending | `procurementConcentrationPanelAgencyCount` | 1.0000 | observed | distinct awarding agencies in the procurement concentration panel |
| fixture | usaspending | `procurementConcentrationPanelActionSample` | 0.0000 | diagnostic | 1 when procurement concentration moments use a transaction/action panel |
| fixture | usaspending | `procurementConcentrationPanelNationalVolumeSample` | 0.0000 | diagnostic | 1 when procurement concentration moments use the national-volume no-agency-filtered USAspending action panel |
| fixture | usaspending | `procurementConcentrationPanelTopAwardSample` | 0.0000 | diagnostic | 1 when procurement concentration moments use the multi-agency top-award bridge |
| fixture | usaspending | `procurementCompetitionPanelRows` | 5.0000 | diagnostic | rows used for competition moments from normalized USAspending award rows with competition fields |
| fixture | usaspending | `procurementModificationPanelRows` | 5.0000 | diagnostic | rows used for modification moments from stratified USAspending transaction/action rows |
| fixture | usaspending | `procurementBridgeAgencyCount` | 0.0000 | observed | distinct awarding agencies in procurement source moment panel |
| fixture | usaspending | `procurementActionAgencyCount` | 1.0000 | diagnostic | distinct awarding agencies in the primary transaction/action panel from stratified USAspending transaction/action rows |
| fixture | usaspending | `procurementBridgeTopAwardSample` | 0.0000 | diagnostic | 1 when a separate multi-agency top-award bridge is available |
| fixture | usaspending | `procurementLatestTransactionModificationProxy` | 0.0000 | diagnostic | 1 when latest-transaction enrichment exists but is kept separate from action-level modification incidence |
| fixture | usaspending | `procurementTotalAwards` | 700.0000 | observed | sum of normalized USAspending award rows amount |
| fixture | usaspending | `procurementRecipientTop1Share` | 0.3429 | observed | largest recipient share of normalized USAspending award rows amount |
| fixture | usaspending | `procurementRecipientTop3Share` | 0.8143 | observed | top three recipients share of normalized USAspending award rows amount |
| fixture | usaspending | `procurementRecipientHerfindahl` | 0.2469 | observed | recipient award-amount Herfindahl over normalized USAspending award rows |
| fixture | usaspending | `procurementAgencyTop1Share` | 1.0000 | observed | largest awarding agency share of normalized USAspending award rows amount |
| fixture | usaspending | `procurementAgencyTop1CountShare` | 1.0000 | diagnostic | largest awarding agency row-count share of normalized USAspending award rows |
| fixture | usaspending | `procurementAgencyHerfindahl` | 1.0000 | observed | awarding-agency amount Herfindahl over normalized USAspending award rows |
| fixture | usaspending | `procurementSubAgencyTop3Share` | 0.8143 | observed | top three sub-agencies share of normalized USAspending award rows amount |
| fixture | usaspending | `procurementAwardCount` | 48.0000 | observed | sum of normalized award or transaction counts in normalized USAspending award rows |
| fixture | usaspending | `procurementKnownOfferRows` | 5.0000 | diagnostic | award rows with a reported offer count |
| fixture | usaspending | `procurementSingleBidShare` | 0.4000 | observed_proxy | one offer among 5 records with reported offers, of 5 awards |
| fixture | usaspending | `procurementAmountWeightedSingleBidShare` | 0.3429 | observed_proxy | share of positive award dollars with reported offer counts going to single bids |
| fixture | usaspending | `procurementInitialAwardShare` | 0.6000 | observed_proxy | share of stratified USAspending transaction/action rows that appear to be initial awards |
| fixture | usaspending | `procurementExPostModificationShare` | 0.4000 | observed_proxy | share of stratified USAspending transaction/action rows marked as ex-post modifications or nonzero modification sequence |
| fixture | usaspending | `procurementActionDistinctAwards` | 3.0000 | diagnostic | distinct PIID/award identifiers in stratified USAspending transaction/action rows used for award-level modification diagnostics |
| fixture | usaspending | `procurementModifiedAwardCount` | 2.0000 | diagnostic | distinct PIID/award identifiers in stratified USAspending transaction/action rows with at least one ex-post modification row |
| fixture | usaspending | `procurementModifiedAwardShare` | 0.6667 | observed_proxy | share of distinct PIID/award identifiers in stratified USAspending transaction/action rows with at least one ex-post modification row |
| fixture | usaspending | `procurementModificationActionsPerModifiedAward` | 1.0000 | diagnostic | mean modified action rows per modified PIID/award identifier in stratified USAspending transaction/action rows |
| fixture | usaspending | `procurementAmountWeightedModificationShare` | 0.1398 | observed_proxy | award-amount share of stratified USAspending transaction/action rows marked as ex-post modifications |
| fixture | usaspending | `procurementActionModificationRows` | 2.0000 | diagnostic | primary transaction/action rows from stratified USAspending transaction/action rows marked as ex-post modifications |
| fixture | usaspending | `procurementLimitedCompetitionShare` | 0.2000 | observed_proxy | limited procedure among known procedures, separate from offer counts |
| fixture | usaspending | `procurementKnownUeiShare` | 1.0000 | diagnostic | share of normalized award rows carrying a recipient UEI |
| fixture | usaspending | `procurementKnownPiidShare` | 1.0000 | diagnostic | share of normalized award rows carrying a procurement instrument identifier |
| fixture | usaspending | `procurementPriceOnlyAwardShare` |  | unavailable | selection based solely on price among 0 of 5 award records with evidence |
| fixture | usaspending | `procurementPriceOnlyAwardEvidenceUnavailableRows` | 5.0000 | diagnostic | records without evidence of selection based solely on price |
| fixture | usaspending | `procurementProtestShare` |  | unavailable | protest filing among 0 of 5 award records with evidence |
| fixture | usaspending | `procurementProtestEvidenceUnavailableRows` | 5.0000 | diagnostic | records without evidence of protest filing |
| fixture | usaspending | `procurementExclusionShare` |  | unavailable | vendor status with dated coverage among 0 of 5 award records with evidence |
| fixture | usaspending | `procurementExclusionEvidenceUnavailableRows` | 5.0000 | diagnostic | records without evidence of vendor status with dated coverage |
| fixture | usaspending | `procurementFirewallCoverageShare` |  | unavailable | documented safeguard coverage among 0 of 5 award records with evidence |
| fixture | usaspending | `procurementFirewallCoverageEvidenceUnavailableRows` | 5.0000 | diagnostic | records without evidence of documented safeguard coverage |
| fixture | revolving-door | `revolvingDoorRows` | 14.0000 | observed | normalized revolving-door rows |
| fixture | revolving-door | `revolvingDoorFixtureShare` | 1.0000 | diagnostic | share of rows marked as tracked fixture rather than live/exported source |
| fixture | revolving-door | `revolvingDoorFormerOfficialShare` | 0.7857 | observed_proxy | share of rows with former official role |
| fixture | revolving-door | `revolvingDoorAgencyTop1Share` | 0.4286 | observed_proxy | largest agency share of normalized revolving-door rows |
| fixture | revolving-door | `revolvingDoorCoolingOffUnderOneYearShare` | 0.5000 | observed_proxy | share of rows with cooling-off interval below one year |
| fixture | revolving-door | `revolvingDoorCoolingOffMeanMonths` | 15.5714 | observed_proxy | mean cooling-off interval in months |
| fixture | revolving-door | `revolvingDoorHighInfluenceShare` | 0.4286 | proxy | share of rows with high normalized influence |
| fixture | revolving-door | `revolvingDoorInfluenceWeightedFormerOfficialShare` | 0.8781 | proxy | influence-weighted former-official share |
| fixture | revolving-door | `revolvingDoorInfluenceMean` | 0.5507 | proxy | mean normalized influence share from source panel |
| fixture | revolving-door | `revolvingDoorConfidenceMean` | 0.6386 | diagnostic | mean source-match confidence for revolving-door records |
| fixture | intermediary | `intermediaryRows` | 6.0000 | observed | normalized nonprofit, 527, association, or think-tank intermediary rows |
| fixture | intermediary | `intermediaryTotalRevenue` | 137.1000 | observed_proxy | sum of normalized intermediary revenue |
| fixture | intermediary | `intermediaryPoliticalSpendShare` | 0.1670 | observed_proxy | political spend share of normalized intermediary revenue |
| fixture | intermediary | `intermediaryTop3RevenueShare` | 0.7126 | observed_proxy | top three intermediary organizations by revenue |
| fixture | intermediary | `intermediaryDonorDisclosureMean` | 0.5300 | observed_proxy | mean donor/source disclosure score |
| fixture | intermediary | `intermediaryAssociationShare` | 0.3333 | observed_proxy | share of rows marked 501(c)(6) association |
| fixture | intermediary | `intermediaryC4Share` | 0.1667 | observed_proxy | share of rows marked 501(c)(4) social welfare |
| fixture | intermediary | `intermediaryC3Share` | 0.3333 | observed_proxy | share of rows marked 501(c)(3) nonprofit |
| fixture | intermediary | `intermediary527Rows` | 1.0000 | observed | normalized IRS 527/Form 8872 intermediary rows |
| fixture | intermediary | `intermediary527PoliticalSpend` | 9.6000 | observed_proxy | sum of normalized 527/IRS 8872 political spending |
| fixture | intermediary | `intermediary527PoliticalSpendShare` | 0.4192 | observed_proxy | 527/IRS 8872 share of intermediary political spending |
| fixture | intermediary | `intermediary527DonorDisclosureMean` | 0.6600 | observed_proxy | mean donor/source disclosure among 527/IRS 8872 rows |
| fixture | intermediary | `intermediaryGrantmakingShare` | 0.1751 | observed_proxy | grantmaking share of normalized intermediary revenue |
