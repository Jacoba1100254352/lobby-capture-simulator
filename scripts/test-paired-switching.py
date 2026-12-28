#!/usr/bin/env python3
"""Check ratio linearization, common shocks, switching arms and budget invariants."""
import importlib.util
import math
from pathlib import Path
import statistics
from tempfile import TemporaryDirectory
import unittest

spec = importlib.util.spec_from_file_location("paired", Path(__file__).with_name("paired-switching.py"))
paired = importlib.util.module_from_spec(spec)
spec.loader.exec_module(paired)


class Tests(unittest.TestCase):
    def test_cluster_contrast(self):
        rows = [dict(c=0, e=0), dict(c=1, e=1), dict(c=0, e=4)]
        result = paired.estimate(rows, "c", "e")
        self.assertEqual(result[0], .2)
        self.assertAlmostEqual(result[2], math.sqrt(.5))
        self.assertEqual(paired.contrast([(1, result), (-1, result)])["mcse"], 0)
        zero = paired.estimate([dict(c=0, e=2)]*3, "c", "e")
        se = paired.contrast([(1, result), (-1, zero)])["mcse"]
        self.assertAlmostEqual(se, statistics.stdev([0, .48, -.48])/math.sqrt(3))
        empty = paired.estimate(rows[:1], "c", "e")
        self.assertIsNone(paired.contrast([(1, result), (-1, empty)])["mcse"])

    def test_shared_world(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"test.csv"
            groups = paired.replay(path, None, 3, 542)
            baseline = groups["moderate60_a0_off"]
            active = groups["moderate60_a0_full"]
            self.assertTrue(any(a["decisions"] != b["decisions"] for a, b in zip(baseline, active)))
            self.assertTrue(any(a["sanctioned"] != b["sanctioned"] or a["detected"] != b["detected"]
                                for a, b in zip(baseline, active)))
            for i, (off, on) in enumerate(zip(baseline, active)):
                self.assertEqual(off["outlayHash"], on["outlayHash"])
                self.assertEqual(on["visible"], groups["moderate60_a0_route"][i]["visible"])
                self.assertEqual(off["visible"], groups["moderate60_a0_score"][i]["visible"])
                self.assertEqual(off["publicInterest"], groups["moderate60_a0_score"][i]["publicInterest"])
                self.assertGreater(groups["fee25_route"][i]["setup"], 0)
            self.assertTrue(any(a["caseHash"] != b["caseHash"] for a, b in
                                zip(groups["sequential_a0_off"], groups["sequential_a0_full"])))
            path.write_text(path.read_text().replace(active[0]["shockHash"], "changed", 1))
            with self.assertRaisesRegex(ValueError, "draws changed"):
                paired.read(path, 3, 542)


if __name__ == "__main__":
    unittest.main()
