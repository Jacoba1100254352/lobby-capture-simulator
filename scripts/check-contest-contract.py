#!/usr/bin/env python3
"""Check both contracts from counts, including downstream score dependencies."""
import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
FROZEN = ROOT / "data/replication/legacy-v1"


def checked(name, actual, expected, tolerance=0.00005001):
    if expected is None:
        if actual != "":
            raise ValueError(f"{name} should be undefined, got {actual!r}")
    elif not math.isclose(float(actual), expected, abs_tol=tolerance):
        raise ValueError(f"{name} should be {expected}, got {actual!r}")


def load(path):
    with path.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    data = {row["scenarioKey"]: row for row in rows}
    if not data or len(data) != len(rows):
        raise ValueError(f"Missing or duplicate scenarios in {path.name}")
    return data


def verify(row):
    key = row["scenarioKey"]
    generated, captures, reforms, enacted = (
        int(row[k]) for k in ("totalContests", "capturedContests", "antiCaptureReforms", "enactedAntiCaptureReforms")
    )
    eligible = generated - reforms
    if (row["contractVersion"] != "2" or generated != int(row["runs"]) * int(row["contestsPerRun"])
            or not 0 <= captures <= eligible or not 0 <= enacted <= reforms):
        raise ValueError(f"{key} invalid contest population")
    checked(key, row["eligibleContests"], eligible, 0)
    checked(key, row["reformShare"], reforms / generated)
    for name in ("captureRate", "observedCaptureRate", "captureAmongEligible"):
        checked(key, row[name], captures / eligible if eligible else None)
    checked(key, row["capturePerGeneratedContest"], captures / generated)
    for name in ("antiCaptureSuccess", "enactmentAmongReforms"):
        checked(key, row[name], enacted / reforms if reforms else None)
    for prefix, events, trials in (("captureRate", captures, eligible), ("antiCaptureSuccess", enacted, reforms),
                                   ("capturePerGenerated", captures, generated)):
        if trials:
            z = 1.959963984540054
            p = events / trials
            center = (events + z*z/2) / (trials + z*z)
            half = z * math.sqrt(trials*p*(1-p) + z*z/4) / (trials + z*z)
        for side, sign in (("Lower95", -1), ("Upper95", 1)):
            checked(key, row[prefix + side], center + sign * half if trials else None)
    if eligible:
        conditional = captures / eligible
        checked(key, row["distortionObservedComponent"], .16 * (conditional + float(row["avgCaptureIndex"])), .000061)
        checked(key, row["totalInfluenceDistortion"], min(1, float(row["distortionRawComponentSum"])))
        contributors = ("captureControl", "representation", "reformFeasibility", "distortionMinimizationScore")
        checked(key, row["directionalScore"], sum(float(row[k]) for k in contributors)/4, .000101)
    return generated, eligible, captures, reforms, enacted


def run_records(path):
    groups = defaultdict(list)
    with path.open() as source:
        for r in csv.DictReader(source):
            n, e, c, f, a = (int(r[k]) for k in ("generated", "eligible", "captured", "reform", "enacted"))
            if n != e + f or not 0 <= c <= e or not 0 <= a <= f:
                raise ValueError("Impossible run counts")
            checked("conditional", r["conditional"], c/e if e else None, 1e-13)
            checked("frequency", r["frequency"], c/n, 1e-13)
            checked("enactment", r["enactment"], a/f if f else None, 1e-13)
            if e:
                checked("identity", r["frequency"], float(r["conditional"])*(1-f/n), 1e-13)
            groups[r["family"], r["scenarioKey"]].append(r)
    return groups


def verify_runs(records, row, counts, index):
    fields = ("generated", "eligible", "captured", "reform", "enacted")
    if tuple(sum(int(r[k]) for r in records) for k in fields) != counts or len(records) != int(row["runs"]):
        raise ValueError("Run counts differ from pooled totals")
    for run, record in enumerate(records):
        expected = int(row["seed"]) + 1009 * index + 10007 * run
        if (int(record["seed"]), int(record["run"])) != (expected, run):
            raise ValueError("Unexpected seed or duplicate run")
    for name, field in (("conditional", "captureRate"), ("frequency", "capturePerGenerated"),
                        ("enactment", "enactment"), ("distortion", "totalInfluenceDistortion"),
                        ("hidden", "hiddenInfluence")):
        values = [float(r[name]) for r in records if r[name]]
        checked(name, row[field + "SeedStdDev"], statistics.stdev(values) if len(values) > 1 else None)
        if name in ("conditional", "enactment"):
            denominator = "runsWithEligibleContests" if name == "conditional" else "runsWithReforms"
            checked(name, row[denominator], len(values), 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=REPORTS / "contest-runs.csv")
    groups = run_records(parser.parse_args().runs)
    results = []
    file_hashes = {}
    for item in (FROZEN / "SHA256SUMS").read_text().splitlines():
        digest, filename = item.split()
        old_path, current = FROZEN / filename, REPORTS / filename
        if hashlib.sha256(old_path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Frozen export changed: {filename}")
        old, new = load(old_path), load(current)
        if old.keys() != new.keys():
            raise ValueError(f"Scenario keys changed: {filename}")
        file_hashes[filename] = {"legacy": digest, "current": hashlib.sha256(current.read_bytes()).hexdigest()}
        family = current.stem.removeprefix("lobby-capture-")
        for index, (key, row) in enumerate(new.items()):
            prior = old[key]
            for field in ("observedCaptureRate", "captureRate"):
                checked(key, prior[field], int(prior["capturedContests"]) / int(prior["totalContests"]))
            generated, eligible, captures, reforms, enacted = verify(row)
            if family in ("campaign", "mechanism-comparison"):
                verify_runs(groups.pop((family, key)), row, (generated, eligible, captures, reforms, enacted), index)
            results.append({
                "family": current.stem.removeprefix("lobby-capture-"), "scenarioKey": key,
                "legacyCaptured": prior["capturedContests"], "legacyGenerated": prior["totalContests"],
                "legacyEligible": int(prior["totalContests"]) - int(prior["antiCaptureReforms"]),
                "generated": generated, "eligible": eligible, "captured": captures, "reform": reforms, "enacted": enacted,
                "captureAmongEligible": row["captureAmongEligible"], "capturePerGenerated": row["capturePerGeneratedContest"],
                "enactmentAmongReforms": row["enactmentAmongReforms"],
            })
    if groups:
        raise ValueError("Extra scenario in run records")
    with (REPORTS / "contest-composition.csv").open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    (REPORTS / "contest-contract-hashes.json").write_text(json.dumps(file_hashes, indent=2) + "\n")
    print(f"Reconciled {len(results)} scenarios across {len(file_hashes)} versioned report pairs.")


if __name__ == "__main__":
    main()
