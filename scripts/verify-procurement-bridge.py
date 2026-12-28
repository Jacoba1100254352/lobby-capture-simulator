#!/usr/bin/env python3
"""Trace the frozen proxies and separate accounting from the zero-weight replay."""
from collections import Counter
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
SOURCE = ROOT / "data/snapshots/2024-env/normalized/usaspending-awards.csv"
HISTORICAL = ROOT / "data/replication"


def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def order(rows, metric):
    return [r["scenarioKey"] for r in sorted(rows, key=lambda r: float(r[metric]), reverse=metric == "directionalScore")]


def compare(family):
    csv_name = f"lobby-capture-{family}.csv"
    old, accounting, current = [read(directory / csv_name) for directory in
                                (HISTORICAL / "legacy-v1", HISTORICAL / "accounting-v2", REPORTS)]
    for x, y, z in zip(old, accounting, current, strict=True):
        for k in ("scenarioKey", "seed", "runs", "contestsPerRun"):
            if x[k] != y[k] or y[k] != z[k]:
                raise ValueError("Incompatible design")
        for k in ("capturedContests", "totalContests", "antiCaptureReforms", "enactedAntiCaptureReforms"):
            if x[k] != y[k]:
                raise ValueError("Accounting-only replay changed events")
    result = {}
    for name, before, after in [("accounting", old, accounting), ("zeroWeight", accounting, current)]:
        result[name] = {"changed": {k: sum(r[k] != s[k] for r, s in zip(before, after)) for k in
                                   ("captureRate", "capturedContests", "antiCaptureReforms", "totalInfluenceDistortion",
                                    "captureControl", "designLoss", "directionalScore")}}
        for k in ("directionalScore", "totalInfluenceDistortion", "designLoss"):
            a, b = order(before, k), order(after, k)
            result[name][k] = {"first": b[0], "changedRanks": [x for x, y in zip(a, b) if x != y]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = read(SOURCE)
    if not all((r["exclusionFlag"] == "true") == ("EXCLUSION" in r["competitionType"]) for r in rows):
        raise ValueError("Unexpected exclusion source")
    out = {"sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(), "awards": len(rows),
           "falseProtest": sum(r["protestFiled"] == "false" for r in rows),
           "falseFirewall": sum(r["firewallCovered"] == "false" for r in rows),
           "competitionExclusions": sum(r["exclusionFlag"] == "true" for r in rows),
           "undocumentedZeros": sum(r["numberOfOffers"] == "0" for r in rows),
           "priceByOffers": dict(Counter(r["numberOfOffers"] for r in rows if r["priceOnlyAward"] == "true")),
           "single": sum(r["numberOfOffers"] == "1" for r in rows),
           "withinFY2024": sum("2023-10-01" <= r["actionDate"] <= "2024-09-30" for r in rows),
           "dateRange": [min(r["actionDate"] for r in rows), max(r["actionDate"] for r in rows)]}
    for family in ("campaign", "mechanism-comparison"):
        out[family] = compare(family)
    path = REPORTS / "procurement-bridge-sensitivity.json"
    if args.check:
        saved = json.loads(path.read_text())
        provenance = ROOT/"provenance/original-manifest.json"
        if provenance.exists():
            # Offline archive replaces labels while preserving groups, dates, flags and counts.
            with (ROOT/"provenance/input-versions.csv").open(newline="") as f:
                source, = [r for r in csv.DictReader(f) if r["file"] == SOURCE.name]
            if source["archiveSHA256"] != out["sha256"] or source["originalSHA256"] != saved["sha256"]:
                raise ValueError("Unverified input version")
            out["sha256"] = source["originalSHA256"]
        if out != saved:
            raise ValueError("Changed procurement diagnostics or rankings")
        print("Verified frozen award diagnostics and separate changes in accounting and calibration.")
    else:
        path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
