#!/usr/bin/env python3
"""Paired run-cluster estimates. Uses Python 3.10+ and the standard library."""
from collections import Counter, defaultdict
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import tempfile

from switching_design import design, save, PRIMARY, FAMILIES

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data/replication/switching"
OUT = ROOT / "reports/switching"
CELLS = {r["cell"]: r for r in design()}
PILOT, FOLLOWUP = 542, 20261228
METRICS = {
    "capture": ("captured", "eligible"), "frequency": ("captured", "generated"),
    "enactment": ("enacted", "reform"), "reformShare": ("reform", "generated"),
    "preAudit": ("preAudit", "eligible"), "detected": ("detected", "eligible"),
    "sanctioned": ("sanctioned", "eligible"), "pressure": ("pressure", "eligible"),
    "interest": ("publicInterest", "eligible"), "benefit": ("benefit", "eligible"),
    "policy": ("policyDistortion", "eligible"), "visible": ("visible", "net"),
    "eligibleVisible": ("eligibleVisible", "eligibleNet"), "hidden": ("hidden", "one"),
    "rerouted": ("reroutes", "ordinaryPayments"), "reroutedDollars": ("reroutedGross", "gross"),
    **{k: (k, "one") for k in ("opening", "clients", "performance", "requested", "blocked", "gross",
                                "setup", "residual", "closing", "net", "unpaidCount", "nonCapturePart")},
}
ARENAS = ["legislative", "rulemaking", "election", "procurement", "litigation", "enforcement", "public_information"]


def require(value, message):
    if not value:
        raise ValueError(message)


def estimate(rows, numerator, denominator):
    n = len(rows)
    den = math.fsum(r[denominator] for r in rows)
    if not den:
        return None, None, None
    mean = math.fsum(r[numerator] for r in rows) / den
    influences = [(r[numerator] - mean * r[denominator]) * n / den for r in rows]
    values = [r[numerator]/r[denominator] for r in rows if r[denominator]]
    return mean, influences, statistics.stdev(values) if len(values) >= 2 else None


def contrast(arms):
    if any(result[0] is None for sign, result in arms):
        return {k: None for k in ("difference", "influenceSD", "mcse", "lower95", "upper95")}
    n = len(arms[0][1][1])
    require(n >= 2 and all(len(est[1]) == n for _, est in arms), "Unpaired runs")
    delta = math.fsum(c*est[0] for c, est in arms)
    sd = statistics.stdev(math.fsum(c*est[1][i] for c, est in arms) for i in range(n))
    se = sd/math.sqrt(n)
    return dict(difference=delta, influenceSD=sd, mcse=se, lower95=delta-1.96*se, upper95=delta+1.96*se)


def base(cell):
    return PRIMARY + "_off" if cell.startswith("dose") else cell.rsplit("_", 1)[0] + "_off"


def read(path, runs, start):
    groups = defaultdict(list)
    case_ids = {}
    with (gzip.open(path, "rt") if path.suffix == ".gz" else path.open()) as stream:
        for row in csv.DictReader(stream):
            key = row["cell"]
            cell = CELLS[key]
            run = len(groups[key])
            require(int(row["run"]) == run and int(row["seed"]) == start + run*10007, "Seed or run order")
            r = {k: (v if i < 9 else float(v)) for i, (k, v) in enumerate(row.items())}
            r.update(one=1, generated=80)
            d = r["decisions"]
            require(len(d) == len(r["arenas"]) == 80 and not set(d) - set("10EB"), "Missing ticks")
            require(r["eligible"] == d.count("0") + d.count("1") and r["reform"] == 80-r["eligible"]
                    and r["captured"] == d.count("1") and r["enacted"] == d.count("E"), "Invalid counts")
            require(r["captured"] <= r["preAudit"] <= r["eligible"], "Audit order")
            for x, y in [(r["opening"]+r["clients"]+r["performance"], r["gross"]+r["closing"]),
                         (r["requested"], r["gross"]+r["blocked"]), (r["gross"], r["net"]+r["residual"]+r["setup"]),
                         (r["setup"], r["reroutedGross"]*cell["fee"])]:
                require(math.isclose(x, y, abs_tol=1e-8), f"Ledger mismatch in {key}")
            if cell["stream"] == "indexed":
                bundle = (r["caseHash"], r["shockHash"], r["arenas"], "".join("R" if x in "EB" else "C" for x in d))
                require(r["shockHash"] and case_ids.setdefault((cell["mix"], run), bundle) == bundle, "Cases or draws changed")
            if cell["response"] in ("route", "off", "placebo"):
                require(r["hidden"] == 0, "Assigned influence left in score-free cell")
            if cell["response"] in ("score", "off", "placebo"):
                require(r["reroutes"] == 0, "Spending reassigned in fixed-route cell")
            if not cell["adaptive"] or cell["finance"] == "fixed":
                require(r["performance"] == 0, "Performance top-up in fixed balance")
            groups[key].append(r)
    require(set(groups) == set(CELLS) and all(len(rows) == runs for rows in groups.values()), "Incomplete design")
    for cell, rows in groups.items():
        spec = CELLS[cell]
        for off, on in zip(groups[base(cell)], rows, strict=True):
            require(off["inputHash"] == on["inputHash"], "Initial budgets or enforcement changed")
            if spec["stream"] == "indexed" and (not spec["adaptive"] or spec["finance"] == "fixed"):
                require(off["outlayHash"] == on["outlayHash"] and off["clients"] == on["clients"], "Unequal spending")
            if spec["stream"] == "indexed" and not spec["adaptive"]:
                if spec["response"] == "score":
                    require(all(off[k] == on[k] for k in ("visible", "net", "publicInterest", "benefit")),
                            "Score-only altered spending or preference inputs")
                if spec["response"] == "full" and cell.rsplit("_", 1)[0]+"_route" in groups:
                    allocation = groups[cell.rsplit("_", 1)[0]+"_route"][int(on["run"])]
                    require(all(allocation[k] == on[k] for k in ("visible", "net", "publicInterest", "benefit")),
                            "Full and route-only allocation inputs differ")
            if spec["response"] == "placebo":
                require(all(off[k] == on[k] for k in off if k != "cell"), "Zero-response placebo changed outcomes")
    return groups


def size(groups):
    contrasts = {}
    off = estimate(groups[PRIMARY+"_off"], "captured", "eligible")
    for kind in ("full", "route"):
        active = estimate(groups[PRIMARY+"_"+kind], "captured", "eligible")
        contrasts[kind] = contrast([(1, active), (-1, off)])
    sd = max(r["influenceSD"] for r in contrasts.values())
    count = 20 * math.ceil(max(80, (2.05 * sd / .005)**2)/20)
    return {"pilot": contrasts, "pilotRuns": 40, "pilotSeed": PILOT, "freshRuns": count,
            "freshSeed": FOLLOWUP, "targetHalfWidth": .005, "materialContrast": .02, "sizingMultiplier": 2.05}


def effects():
    for key, cell in CELLS.items():
        if cell["response"] == "off":
            continue
        yield key, [(1, key), (-1, base(key))]
    for name, level in FAMILIES:
        for mode in ("full", "route", "score"):
            prefix = name + str(level)
            yield prefix+"_adaptation_x_"+mode, [(1, prefix+"_a1_"+mode), (-1, prefix+"_a1_off"),
                                                  (-1, prefix+"_a0_"+mode), (1, prefix+"_a0_off")]
    for name, lo, hi in [("low", 20, 35), ("moderate", 45, 60)]:
        for a in (0, 1):
            low, high = f"{name}{lo}_a{a}", f"{name}{hi}_a{a}"
            for mode in ("full", "route"):
                yield f"{name}_a{a}_evasion_x_{mode}", [(1, high+"_"+mode), (-1, high+"_off"),
                                                          (-1, low+"_"+mode), (1, low+"_off")]
    for family in ("moderate", "strong"):
        low, policy = "low60_a0_", family+"60_a0_"
        for mode in ("off", "full", "route"):
            yield f"policy_{family}_{mode}", [(1, policy+mode), (-1, low+mode)]
            if mode != "off":
                yield f"policy_{family}_x_{mode}", [(1, policy+mode), (-1, policy+"off"),
                                                    (-1, low+mode), (1, low+"off")]
    for i in ("full", "route", "score"):
        for other in ("full", "route", "score"):
            if (i, other) in (("full", "route"), ("full", "score"), ("route", "score")):
                yield f"{i}_minus_{other}", [(1, PRIMARY+"_"+i), (-1, PRIMARY+"_"+other)]
    yield "route_x_score", [(1, PRIMARY+"_full"), (-1, PRIMARY+"_score"),
                            (-1, PRIMARY+"_route"), (1, PRIMARY+"_off")]


def rates(rows):
    result = {k: estimate(rows, *pair) for k, pair in METRICS.items()}
    p, ip, _ = result["capture"]
    rest, ir, _ = result["nonCapturePart"]
    if p is not None:
        z = .16*p + rest
        require(0 < z < 1, "Pooled distortion on clamp boundary, revise linearization")
        result["distortion"] = z, [.16*x + y for x, y in zip(ip, ir)], statistics.stdev(r["distortion"] for r in rows)
    return result


def flips(rows, off):
    counts = defaultdict(Counter)
    for active, ref in zip(rows, off, strict=True):
        require(active["caseHash"] == ref["caseHash"] and active["shockHash"] == ref["shockHash"], "Flip pairing error")
        for x, y, arena in zip(ref["decisions"], active["decisions"], ref["arenas"], strict=True):
            require((x in "01") == (y in "01"), "Contest eligibility changed between arms")
            counts["all"][x+y] += 1
            counts[ARENAS[int(arena)]][x+y] += 1
    for arena, c in sorted(counts.items()):
        yield dict(arena=arena, eligible=sum(c[p] for p in ("00", "01", "10", "11")), gained=c["01"],
                   lost=c["10"], preserved=c["11"], uncaptured=c["00"],
                   reforms=sum(c[p] for p in ("BB", "BE", "EB", "EE")), newlyEnacted=c["BE"], newlyBlocked=c["EB"])


def write_csv(path, rows):
    with path.open("w", newline="") as target:
        writer = csv.DictWriter(target, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in r.items()})


def report(groups, folder):
    folder.mkdir(parents=True, exist_ok=True)
    summaries, contrasts, decisions, pairing = [], [], [], []
    estimates = {cell: rates(rows) for cell, rows in groups.items()}
    for cell, rows in groups.items():
        spec = CELLS[cell]
        for metric, (value, _, sd) in estimates[cell].items():
            numerator, denominator = METRICS.get(metric, (None, None))
            summaries.append(dict(cell=cell, metric=metric, estimate=value, runSD=sd, runs=len(rows),
                                  definedRuns=sum(r[denominator] > 0 for r in rows) if denominator else len(rows),
                                  numerator=math.fsum(r[numerator] for r in rows) if numerator else None,
                                  denominator=math.fsum(r[denominator] for r in rows) if denominator else None))
        if spec["response"] == "off":
            continue
        off = groups[base(cell)]
        matches = {k: sum(row[k] == control[k] for row, control in zip(rows, off, strict=True))
                   for k in ("caseHash", "outlayHash", "inputHash", "shockHash", "eligible")}
        if spec["stream"] == "sequential":
            matches["shockHash"] = None
        else:
            decisions.extend(dict(cell=cell, **row) for row in flips(rows, off))
        pairing.append(dict(cell=cell, runs=len(rows), **matches))
    for contrast_id, terms in effects():
        expression = " ".join(("+" if s == 1 else "-")+cell for s, cell in terms)
        for metric in estimates[terms[0][1]]:
            results = contrast([(c, estimates[cell][metric]) for c, cell in terms])
            contrasts.append(dict(contrast=contrast_id, metric=metric, expression=expression, **results))
    write_csv(folder/"conditions.csv", summaries)
    write_csv(folder/"contrasts.csv", contrasts)
    write_csv(folder/"flips.csv", decisions)
    write_csv(folder/"pairing.csv", pairing)


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(target, source, runs, seed):
    if source:
        raw = source.read_bytes()
        if source.suffix == ".gz":
            raw = gzip.decompress(raw)
        target.write_bytes(raw)
    else:
        subprocess.run(["java", "-XX:ActiveProcessorCount=2", "-Xmx768m", "-cp", "out/classes",
                        "lobbycapture.simulation.PairedExperiment", str(DIR/"design.csv"),
                        str(runs), str(seed), str(target)], cwd=ROOT, check=True)
    return read(target, runs, seed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=Path)
    parser.add_argument("--fresh", type=Path)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--archive", type=Path, help="Save full run records locally for independent inspection")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        save(folder/"design.csv")
        require((folder/"design.csv").read_bytes() == (DIR/"design.csv").read_bytes(), "Design differs from frozen grid")
        groups = replay(folder/"pilot.csv", args.pilot, 40, PILOT)
        plan = size(groups)
        locked = json.loads((DIR/"precision.json").read_text())
        for mode, estimates in plan["pilot"].items():
            for k, value in estimates.items():
                require(math.isclose(value, locked["pilot"][mode][k], abs_tol=1e-12), "Pilot estimate changed")
        require(plan["freshRuns"] == locked["freshRuns"], "Pilot differs from locked precision calculation")
        report(groups, args.out/"pilot")
        groups = replay(folder/"fresh.csv", args.fresh, plan["freshRuns"], FOLLOWUP)
        report(groups, args.out)
        meta = {"precision": plan, "cells": len(groups), "ticks": 80, "seedStride": 10007,
                "fixedShocks": "java.util.Random(runSeed ^ 0xd1b54a32d192ed03L), four uniform draws per tick",
                "sourceHashes": {}, "runHashes": {}, "summaryHashes": {}}
        for basepath in ("src/main/java", "data/snapshots/2024-env/normalized", "data/replication/switching"):
            for path in sorted((ROOT/basepath).rglob("*")):
                if path.is_file() and path.suffix in (".csv", ".java", ".json"):
                    meta["sourceHashes"][str(path.relative_to(ROOT))] = file_hash(path)
        for filename in ("scripts/paired-switching.py", "scripts/switching_design.py"):
            meta["sourceHashes"][filename] = file_hash(ROOT/filename)
        for path in sorted(args.out.rglob("*.csv")):
            meta["summaryHashes"][str(path.relative_to(args.out))] = file_hash(path)
        for name in ("pilot", "fresh"):
            path = folder/f"{name}.csv"
            meta["runHashes"][path.name] = file_hash(path)
            if args.archive:
                args.archive.mkdir(parents=True, exist_ok=True)
                (args.archive/f"{name}.csv.gz").write_bytes(gzip.compress(path.read_bytes(), compresslevel=6, mtime=0))
        (args.out/"manifest.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n")
        print(f"Verified {len(groups)} conditions, 40 pilot runs and {plan['freshRuns']} independent follow-up runs per condition.")


if __name__ == "__main__":
    main()
