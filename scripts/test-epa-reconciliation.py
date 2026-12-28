#!/usr/bin/env python3
import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("epa", Path(__file__).with_name("reconcile-epa.py"))
epa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(epa)


def action(mod, amount="0", signed="2024-09-30"):
    return {"contractId": {"piid": "TEST", "modificationNumber": mod, "transactionNumber": "0"},
            "coreData": {"awardOrIDV": "AWARD", "federalOrganization": {"contractingInformation": {
                "contractingDepartment": {"code": "6800"}, "contractingSubtier": {"code": "6800"}}}},
            "awardDetails": {"dates": {"dateSigned": signed}, "dollars": {"actionObligation": amount}}}


class Tests(unittest.TestCase):
    def test_read_every_member(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "multi.zip"
            with zipfile.ZipFile(path, "w") as z:
                for i, r in enumerate([action("0"), action("P00001", "-1.21")]):
                    z.writestr(f"{i}.json", json.dumps({"awardSummary": [r], "totalRecords": 2}))
            rows, meta = epa.read_zip(path, "sam")
            self.assertEqual(len(meta["members"]), 2)
            self.assertEqual(len(epa.require_scope(rows, "sam", 2)), 2)
            self.assertEqual(epa.composition(rows)["netUSD"], "-1.21")
            self.assertEqual(epa.composition(rows)["zero"], 1)
            with self.assertRaises(ValueError):
                epa.require_scope(rows, "sam", 3)
            with self.assertRaises(ValueError):
                epa.require_scope([rows[0], rows[0]], "sam", 2)

    def test_fail_closed(self):
        good = epa.sam(action("0"))
        for update in [{"signed": "2001-10-01"}, {"signed": ""}, {"signed": "2024-10-01"},
                       {"department": "1234"}, {"subtier": ""}, {"amount": None}, {"key": ("", "", "0", "0")}]:
            with self.subTest(update=update), self.assertRaises(ValueError):
                epa.require_scope([good | update], "sam", 1)

    def test_bilateral_missing_is_unknown(self):
        one, two = epa.sam(action("0")), epa.sam(action("1"))
        three = epa.sam(action("2"))
        left = {r["key"]: r for r in (one, two)}
        right = {one["key"]: one | {"offers": 0, "amount": -1}, three["key"]: three}
        result, diff = epa.compare(left, right)
        self.assertEqual([result[k] for k in ("matched", "samOnly", "usaOnly")], [1, 1, 1])
        self.assertEqual(result["fields"]["amount"]["differentKnown"], 1)
        self.assertEqual(result["fields"]["offers"]["samMissing"], 1)
        self.assertEqual(result["fields"]["competition"]["bothMissing"], 1)
        self.assertEqual(result["fields"]["competition"]["equalKnown"], 0)
        self.assertTrue(diff)


if __name__ == "__main__":
    unittest.main()
