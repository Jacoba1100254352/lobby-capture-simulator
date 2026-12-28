#!/usr/bin/env python3
"""Cheap independent checks on frozen results. make paired-switching regenerates all draws."""
import csv
import hashlib
import json
import math
from pathlib import Path

from switching_design import design, PRIMARY

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"reports/switching"


def require(check, message):
    if not check:
        raise ValueError(message)


def rows(folder, table):
    with (folder/(table+".csv")).open() as f:
        return list(csv.DictReader(f))


def validate(folder, n):
    cells = {row["cell"]: row for row in design()}
    estimates = {}
    for row in rows(folder, "conditions"):
        cell, metric = row["cell"], row["metric"]
        require(cell in cells and int(row["runs"]) == n and (cell, metric) not in estimates, "Unknown/repeated arm")
        if row["denominator"]:
            den = float(row["denominator"])
            if den:
                require(abs(float(row["estimate"]) - float(row["numerator"])/den) < 1e-8, "Ratio mismatch")
            else:
                require(not row["estimate"], "Nonempty estimate without opportunities")
        estimates[cell, metric] = float(row["estimate"]) if row["estimate"] else None
    for key in cells:
        p = estimates[key, "capture"]
        require(abs(p*(1-estimates[key, "reformShare"])-estimates[key, "frequency"]) < 1e-8, "Identity failed")
        require(abs(.16*p+estimates[key, "nonCapturePart"]-estimates[key, "distortion"]) < 1e-8, "Distortion mismatch")
    for row in rows(folder, "pairing"):
        cell = cells[row["cell"]]
        require(int(row["inputHash"]) == n, "Inputs changed")
        if cell["stream"] == "indexed":
            require(all(int(row[k]) == n for k in ("caseHash", "shockHash", "eligible")), "Pairing failed")
            if not cell["adaptive"] or cell["finance"] == "fixed":
                require(int(row["outlayHash"]) == n, "Unequal gross spending")
    contrasts = {}
    for row in rows(folder, "contrasts"):
        name, metric = row["contrast"], row["metric"]
        v = [((1 if term[0] == "+" else -1), estimates[term[1:],metric]) for term in row["expression"].split()]
        if any(value is None for sign, value in v):
            require(not row["difference"], "Undefined contrast evaluated")
            continue
        diff = float(row["difference"])
        require(abs(diff-sum(sign*value for sign, value in v)) < 1e-8, "Contrast mismatch")
        se = float(row["influenceSD"])/math.sqrt(n)
        require(abs(se-float(row["mcse"])) < 1e-8 and abs(diff-1.96*se-float(row["lower95"])) < 1e-8
                and abs(diff+1.96*se-float(row["upper95"])) < 1e-8, "Interval mismatch")
        contrasts[name, metric] = diff
    for r in rows(folder, "flips"):
        if r["arena"] == "all":
            require(abs((int(r["gained"])-int(r["lost"]))/int(r["eligible"])-
                        contrasts[r["cell"],"capture"]) < 1e-8, "Paired decision mismatch")
    for key in ("full", "route", "score", "placebo"):
        require((PRIMARY+"_"+key, "capture") in contrasts, "Missing primary arms")


def main():
    manifest = json.loads((OUT/"manifest.json").read_text())
    for section, root in (("sourceHashes", ROOT), ("summaryHashes", OUT)):
        for name, digest in manifest[section].items():
            require(hashlib.sha256((root/name).read_bytes()).hexdigest() == digest, "Stale paired artifact: " + name)
    validate(OUT/"pilot", 40)
    validate(OUT, manifest["precision"]["freshRuns"])
    print("Paired source and output hashes, counts, pairing, budgets, intervals and decision contrasts verified.")


if __name__ == "__main__":
    main()
