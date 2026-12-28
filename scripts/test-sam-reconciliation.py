#!/usr/bin/env python3
"""Synthetic SAM import regressions, not observations about real contract awards."""

import argparse
import copy
import csv
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FETCH = load("sam_reconciliation_fetch", "fetch-source-data.py")
AUDIT = load("sam_reconciliation_audit", "audit-sam-contract-awards-export.py")
NORMALIZER = load("sam_calibration_normalizer", "normalize-calibration.py")
MOMENTS = load("sam_source_moments", "extract-source-moments.py")


def synthetic_record():
    return {
        "contractId": {"piid": "SYNTHETIC-ORDER", "subtier": {"code": "TEST"},
            "modificationNumber": "0", "transactionNumber": "0",
            "referencedIDVPiid": "SYNTHETIC-PARENT", "referencedIDVSubtier": {"code": "PARENT"}},
        "coreData": {"federalOrganization": {"contractingInformation": {
            "contractingDepartment": {"name": "SYNTHETIC AGENCY"}}}},
        "awardDetails": {
            "dates": {"dateSigned": "2024-05-31T00:00:00Z", "periodOfPerformanceStartDate": "2024-06-01"},
            "transactionData": {"approvedDate": "2024-06-03"},
            "dollars": {"actionObligation": "-12.34", "baseAndAllOptionsValue": "9999999"},
            "totalContractDollars": {"totalActionObligation": "111111"},
            "competitionInformation": {"numberOfOffersReceived": "4", "idvNumberOfOffersReceived": "6",
                "numberOfOffersSource": {"code": "F", "name": "This Action"},
                "extentCompeted": {"name": "FULL AND OPEN COMPETITION AFTER EXCLUSION OF SOURCES"}},
        },
    }


def normalize(record):
    return FETCH.normalize_sam_contract_award_records([record])[0]


class SamReconciliationTests(unittest.TestCase):
    def test_native_action_fields_take_precedence_without_mutation(self):
        record = synthetic_record()
        before = copy.deepcopy(record)
        row = normalize(record)
        self.assertEqual(record, before)
        self.assertEqual(row["actionDate"], "2024-05-31T00:00:00Z")
        self.assertEqual(row["actionDateSourcePath"], "awardDetails.dates.dateSigned")
        self.assertEqual(row["actionObligationDollars"], "-12.34")
        self.assertEqual(row["amount"], "-0.00001234")
        self.assertEqual(row["numberOfOffers"], "4")
        self.assertEqual(row["idvNumberOfOffersReceived"], "6")
        self.assertEqual(row["numberOfOffersSourceCode"], "F")
        self.assertEqual(row["numberOfOffersSourceName"], "This Action")

    def test_approval_performance_and_modified_dates_do_not_supply_action_date(self):
        record = synthetic_record()
        del record["awardDetails"]["dates"]["dateSigned"]
        record.update({"approvedDate": "2024-06-03", "Last Modified Date": "2026-09-13", "Award Date": "2024-06-01"})
        row = normalize(record)
        self.assertEqual(row["actionDate"], "")
        self.assertEqual(row["actionDateSourcePath"], "")
        self.assertEqual(AUDIT.raw_field_metrics(FETCH, [record])["rawActionDateCandidateShare"], 0)

    def test_totals_and_ceiling_do_not_supply_action_amount(self):
        record = synthetic_record()
        del record["awardDetails"]["dollars"]["actionObligation"]
        record.update({"Total Action Obligation": "111111", "totalDollarsObligated": "222222",
            "Current Total Value of Award": "333333"})
        row = normalize(record)
        self.assertEqual(row["amount"], "")
        self.assertEqual(row["actionObligationDollars"], "")
        self.assertEqual(AUDIT.raw_field_metrics(FETCH, [record])["rawAmountFieldShare"], 0)

    def test_missing_and_invalid_amounts_remain_distinct_from_explicit_zero(self):
        for value, expected in (("", ""), ("N/A", ""), ("NaN", ""), ("Infinity", ""),
                                ("0", "0"), ("0.01", "0.00000001"), ("-0.01", "-0.00000001")):
            with self.subTest(value=value):
                record = synthetic_record()
                record["awardDetails"]["dollars"]["actionObligation"] = value
                row = normalize(record)
                self.assertEqual(row["amount"], expected)
                self.assertEqual(AUDIT.export_metrics([row])["actionObligationShare"], int(expected != ""))

    def test_parent_offer_count_never_becomes_order_count(self):
        record = synthetic_record()
        del record["awardDetails"]["competitionInformation"]["numberOfOffersReceived"]
        row = normalize(record)
        self.assertEqual(row["numberOfOffers"], "")
        self.assertEqual(row["idvNumberOfOffersReceived"], "6")
        self.assertEqual(row["offersSourcePath"], "")

    def test_offers_remain_missing_when_provenance_is_available_without_count(self):
        record = synthetic_record()
        competition = record["awardDetails"]["competitionInformation"]
        del competition["numberOfOffersReceived"]
        competition["numberOfOffersSource"] = {"code": "B", "name": "IDC"}
        row = normalize(record)
        self.assertEqual(row["numberOfOffers"], "")
        self.assertEqual(row["numberOfOffersSourceCode"], "B")

    def test_explicit_zero_offers_is_observed_not_missing(self):
        self.assertEqual(AUDIT.known_offer_share([{"numberOfOffers": "0"}, {"numberOfOffers": ""}]), 0.5)
        self.assertEqual(AUDIT.known_offer_share([{"numberOfOffers": "-1"}, {"numberOfOffers": "1.5"}]), 0)

    def test_competition_exclusion_is_not_vendor_exclusion_evidence(self):
        row = normalize(synthetic_record())
        self.assertIn("EXCLUSION", row["competitionType"])
        self.assertEqual(row["exclusionFlag"], "")
        self.assertEqual(row["exclusionEvidenceStatus"], "not_observed_in_contract_awards")

    def test_parent_competition_is_not_order_competition(self):
        record = synthetic_record()
        competition = record["awardDetails"]["competitionInformation"]
        del competition["extentCompeted"]
        competition["extentCompetedForReferencedIdv"] = {"name": "FULL AND OPEN COMPETITION"}
        self.assertEqual(normalize(record)["competitionType"], "unknown")

    def test_csv_aliases_do_not_reintroduce_forbidden_substitutions(self):
        raw = {"PIID": "SYNTHETIC-ORDER", "Approved Date": "2024-05-31",
            "Last Modified Date": "2024-09-30", "Total Action Obligation": "100",
            "Current Total Value of Award": "200", "IDV Number Of Offers Received": "6"}
        aliased = FETCH.sam_contract_awards_csv_record_aliases(raw)
        row = normalize(aliased)
        self.assertEqual((row["actionDate"], row["amount"], row["numberOfOffers"]), ("", "", ""))
        self.assertEqual(row["idvNumberOfOffersReceived"], "6")

    def test_missing_modification_is_not_an_observed_original_action(self):
        record = synthetic_record()
        del record["contractId"]["modificationNumber"]
        row = normalize(record)
        self.assertEqual(row["modificationNumber"], "")
        self.assertEqual(row["exPostModification"], "")

    def test_partial_key_cannot_collapse_distinct_transactions_or_parent_ids(self):
        records = [synthetic_record() for _ in range(3)]
        records[1]["contractId"]["transactionNumber"] = "1"
        records[2]["contractId"]["referencedIDVPiid"] = "ANOTHER-SYNTHETIC-PARENT"
        rows = FETCH.normalize_sam_contract_award_records(records + [copy.deepcopy(records[0])])
        self.assertEqual(len(FETCH.dedupe_usaspending_action_rows(rows)), 3)
        self.assertEqual(AUDIT.export_metrics(rows)["distinctAwardCount"], 2)

    def test_parsed_record_hash_is_order_independent_but_sensitive_to_source_changes(self):
        record = synthetic_record()
        reordered = dict(reversed(list(record.items())))
        self.assertEqual(normalize(record)["parsedRecordSha256"], normalize(reordered)["parsedRecordSha256"])
        reordered["additionalSourceField"] = "different revision"
        self.assertNotEqual(normalize(record)["parsedRecordSha256"], normalize(reordered)["parsedRecordSha256"])

    def test_csv_export_retains_cents_identity_and_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_path, output = Path(tmp)/"source.json", Path(tmp)/"normalized.csv"
            input_path.write_text(json.dumps({"awardSummary": [synthetic_record()]}))
            FETCH.fetch_sam_contract_awards_export(input_path, output)
            with output.open() as stream:
                row = next(csv.DictReader(stream))
            self.assertEqual(row["amount"], "-0.00001234")
            self.assertEqual(row["actionObligationDollars"], "-12.34")
            self.assertEqual(row["transactionNumber"], "0")
            self.assertEqual(row["awardingSubtierCode"], "TEST")
            self.assertEqual(row["referencedIdvPiid"], "SYNTHETIC-PARENT")
            self.assertEqual(row["referencedIdvSubtierCode"], "PARENT")
            self.assertEqual(row["numberOfOffersSourceCode"], "F")

    def test_zip_import_reads_every_award_member_and_skips_sidecars(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive_path = Path(tmp) / "export.zip"
            header = "PIID,Modification Number,Action Obligation,Date Signed\n"
            native = synthetic_record()
            native["contractId"]["piid"] = "JSON-AWARD"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("inventory.csv", "file,rowCount\npart1.csv,1\n")
                archive.writestr("README.txt", "Generated by SAM\nThe data are under actions/.\n")
                archive.writestr("actions/part1.csv", "\ufeff" + header + "CSV-AWARD-1,0,10,2024-01-01\n")
                archive.writestr("actions/part2.csv", header + "CSV-AWARD-2,P00001,-10,2024-09-30\n")
                archive.writestr("actions/part3.json", json.dumps({"awardSummary": [native]}))
            records = FETCH.sam_contract_awards_records_from_export_file(archive_path)
            rows = FETCH.normalize_sam_contract_award_records(records)
            self.assertEqual([row["piid"] for row in rows], ["CSV-AWARD-1", "CSV-AWARD-2", "JSON-AWARD"])
            self.assertEqual([row["actionObligationDollars"] for row in rows], ["10", "-10", "-12.34"])

    def test_export_screen_blocks_missing_action_obligations_even_with_complete_totals(self):
        record = synthetic_record()
        del record["awardDetails"]["dollars"]["actionObligation"]
        metrics = AUDIT.export_metrics([normalize(record)])
        metrics.update(AUDIT.raw_field_metrics(FETCH, [record]))
        args = argparse.Namespace(min_rows=1, min_awards=1, min_agencies=1, min_date_span_days=0,
            min_piid_share=0, min_uei_share=0, min_action_date_share=0, min_competition_share=0)
        checks = {row["item"]:row for row in AUDIT.checklist_rows(args, metrics)}
        self.assertEqual(checks["promotion-readiness"]["status"], "blocked")
        self.assertEqual(checks["action-obligation-coverage"]["status"], "blocked")


class SamDownstreamTests(unittest.TestCase):
    def write_csv(self, path, rows):
        fields = list(dict.fromkeys(key for row in rows for key in row))
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def moments(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path, missing = Path(tmp) / "sam.csv", Path(tmp) / "missing.csv"
            self.write_csv(path, rows)
            result = MOMENTS.usaspending_moments("synthetic", missing, missing, missing, missing, missing, path)
        return {r["metric"]: r for r in result}

    def test_generic_normalization_preserves_all_sam_provenance(self):
        row = normalize(synthetic_record())
        with tempfile.TemporaryDirectory() as tmp:
            source, target = Path(tmp) / "input.csv", Path(tmp) / "output.csv"
            self.write_csv(source, [row])
            for kind in ("usaspending", "usaspending-actions"):
                subprocess.run([sys.executable, str(ROOT / "scripts/normalize-calibration.py"),
                                kind, str(source), str(target)], check=True, capture_output=True)
                with target.open() as stream:
                    reader = csv.DictReader(stream)
                    self.assertEqual(reader.fieldnames, FETCH.SAM_CONTRACT_AWARDS_FIELDS)
                    output = next(reader)
                self.assertEqual(output, {key: str(value) for key, value in row.items()})

    def test_legacy_normalization_layout_is_unchanged(self):
        schema = NORMALIZER.SCHEMAS["usaspending"]
        mapping = NORMALIZER.resolve_mapping("usaspending", FETCH.USASPENDING_FIELDS, schema)
        self.assertEqual(list(mapping), FETCH.USASPENDING_FIELDS)

    def test_source_export_through_generic_normalizer_and_java_loader(self):
        if not (ROOT / "out/test-classes/lobbycapture/CalibrationLoaderTest.class").exists():
            self.skipTest("Run make test to compile the Java integration checker")
        with tempfile.TemporaryDirectory() as tmp:
            source, exported, target = [Path(tmp) / name for name in ("source.json", "sam.csv", "model.csv")]
            source.write_text(json.dumps({"awardSummary": [synthetic_record()]}))
            FETCH.fetch_sam_contract_awards_export(source, exported)
            subprocess.run([sys.executable, str(ROOT / "scripts/normalize-calibration.py"),
                            "usaspending-actions", str(exported), str(target)], check=True, capture_output=True)
            checked = subprocess.run(["java", "-cp", str(ROOT / "out/classes") + ":" + str(ROOT / "out/test-classes"),
                                      "lobbycapture.CalibrationLoaderTest", str(target)],
                                     check=True, capture_output=True, text=True)
            self.assertIn("normalization-to-Java exclusion check passed", checked.stdout)

    def test_unobserved_sam_exclusions_are_not_a_zero_observed_rate(self):
        result = self.moments([normalize(synthetic_record())])
        exclusion = result["procurementExclusionShare"]
        self.assertEqual(exclusion["value"], "")
        self.assertEqual(exclusion["evidenceType"], "unavailable")
        self.assertEqual(result["procurementExclusionEvidenceUnavailableRows"]["value"], "1.0000")

    def test_missing_and_dated_evidence(self):
        unobserved = normalize(synthetic_record())
        known = dict(unobserved, awardId="DOCUMENTED", selectionBasis="TO", uei="TEST",
                     protestEvidenceSource="case register", protestFiled="false",
                     exclusionEvidenceStatus="dated_vendor_coverage", exclusionFlag="true",
                     exclusionEvidenceSource="vendor register", exclusionCoverageFrom="2024-01-01",
                     exclusionCoverageThrough="2024-08-01")
        stale = dict(known, awardId="STALE", exclusionCoverageThrough="2024-03-01", exclusionFlag="false")
        result = self.moments([unobserved, known, stale])
        self.assertEqual(result["procurementExclusionShare"]["value"], "1.0000")
        self.assertEqual(result["procurementExclusionEvidenceUnavailableRows"]["value"], "2.0000")
        self.assertEqual(result["procurementProtestShare"]["value"], "0.0000")
        self.assertEqual(result["procurementFirewallCoverageShare"]["value"], "")
        self.assertEqual(result["procurementPriceOnlyAwardShare"]["value"], "0.0000")

    def test_one_offer_and_competition_heuristics_are_not_selection_evidence(self):
        row = dict(normalize(synthetic_record()), numberOfOffers="1", priceOnlyAward="true",
                   exclusionEvidenceStatus="legacy_competition_proxy")
        for basis in ("", "LPTA", "O"):
            result = self.moments([dict(row, selectionBasis=basis)])
            self.assertEqual(result["procurementExclusionShare"]["value"], "")
            self.assertEqual(result["procurementPriceOnlyAwardShare"]["value"], "")
        result = self.moments([dict(row, selectionBasis="PRICE ONLY")])
        self.assertEqual(result["procurementPriceOnlyAwardShare"]["value"], "1.0000")
        row.pop("exclusionEvidenceStatus")
        self.assertEqual(self.moments([row])["procurementExclusionShare"]["value"], "")

    def test_wrong_time_period_fails_promotion(self):
        record = synthetic_record()
        record["awardDetails"]["dates"]["dateSigned"] = "2001-05-31"
        metrics = AUDIT.export_metrics([normalize(record)])
        metrics.update(AUDIT.raw_field_metrics(FETCH, [record]))
        args = argparse.Namespace(min_rows=1, min_awards=1, min_agencies=1, min_date_span_days=0,
            min_piid_share=0, min_uei_share=0, min_action_date_share=0, min_competition_share=0)
        checks = {r["item"]: r for r in AUDIT.checklist_rows(args, metrics)}
        self.assertEqual(checks["signed-fy2024"]["status"], "blocked")
        self.assertEqual(checks["promotion-readiness"]["status"], "blocked")

    def test_blank_unknown_and_claimed_observed_statuses_fail_closed(self):
        for status in ("", "unknown", "observed_vendor_exclusion"):
            row = dict(normalize(synthetic_record()), exclusionEvidenceStatus=status)
            with self.subTest(status=status), self.assertRaisesRegex(ValueError, "exclusion evidence status"):
                self.moments([row])

    def test_true_flag_cannot_override_unobserved_status(self):
        row = dict(normalize(synthetic_record()), exclusionFlag="true")
        with self.assertRaisesRegex(ValueError, "exclusion flag contradicts"):
            self.moments([row])


if __name__ == "__main__":
    unittest.main()
