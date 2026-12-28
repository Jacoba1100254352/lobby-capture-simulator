#!/usr/bin/env python3
"""Cross-check the two run ledgers using only their encoded decisions and recorded case totals.

This implementation uses a run-by-condition index and computes the ratio covariance
directly. It does not import the simulator, design, aggregation or exhibit code.
"""
import argparse
import csv
import gzip
from hashlib import sha256
import io
from itertools import groupby
from math import fsum, isclose, sqrt
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RATIOS = {"capture": ("C","E"), "frequency": ("C","N"), "reformShare": ("R","N"),
          "enactment": ("A","R"), "eligibleVisible": ("eligibleVisible","eligibleNet"),
          "interest": ("publicInterest","E"), "benefit": ("benefit","E"), "policy": ("policyDistortion","E"),
          "pressure": ("pressure","E"), "reroutedDollars": ("reroutedGross","gross")}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def data_rows(content):
    return csv.DictReader(io.StringIO(content.decode("utf-8")))


def independent(stage, n, first, read):
    cases = {row["cell"]: row for row in data_rows(read("design.csv"))}
    check(len(cases) == 110, "Incomplete grid")
    raw = gzip.decompress(read(stage+"/runs.csv.gz"))
    runs = data_rows(raw)
    arrays = {k: [] for k in cases}
    for r, same_seed in groupby(runs, lambda row: int(row["run"])):
        block = list(same_seed)
        cells = {row["cell"]: row for row in block}
        check(len(block) == len(cells) and cells.keys() == cases.keys(), "Missing or repeated cell")
        for key, row in cells.items():
            check(r == len(arrays[key]) and int(row["seed"]) == first+10007*r, (key,r))
            d = row["decisions"]
            check(len(d) == len(row["arenas"]) == 80 and set(d) <= set("01EB"), "Invalid decision strings")
            x = {"C":d.count("1"), "R":d.count("E")+d.count("B"), "A":d.count("E"),
                 "E":d.count("1")+d.count("0"), "N":len(d)}
            check([x[k] for k in "CERA"] == [int(row[k]) for k in ("captured","eligible","reform","enacted")],
                  "Decision mismatch")
            for num, den in RATIOS.values():
                for k in (num, den):
                    if k not in x:
                        x[k] = float(row[k])
            arrays[key].append(x)
            spec = cases[key]
            if spec["response"] == "off":
                continue
            ref = cells["moderate60_a0_off" if key.startswith("dose") else key.rsplit("_",1)[0]+"_off"]
            check(row["inputHash"] == ref["inputHash"], "Exogenous input mismatch")
            if spec["stream"] == "indexed":
                check(all(row[k] == ref[k] for k in ("caseHash","shockHash","arenas")), "Unpaired contest")
                if spec["adaptive"] == "0" or spec["finance"] == "fixed":
                    check(row["outlayHash"] == ref["outlayHash"], "Outlay mismatch")
            if spec["response"] == "placebo":
                check(all(row[k] == ref[k] for k in row if k != "cell"), "Nonzero placebo")
        # Regime contrasts require common draws even across policies.
        for mode in ("off", "route", "full"):
            triplet = [cells[name+"60_a0_"+mode] for name in ("low","moderate","strong")]
            for k in ("caseHash","shockHash","arenas"):
                check(len({x[k] for x in triplet}) == 1, "Regime comparison changed "+k)
    check(all(len(v) == n for v in arrays.values()), "Incomplete run ledger")
    contributions = {}
    for key, block in arrays.items():
        for metric, (num, den) in RATIOS.items():
            d = fsum(v[den] for v in block)
            if d:
                p = fsum(v[num] for v in block)/d
                contributions[key,metric] = p, [(v[num]-p*v[den])/d for v in block]
            else:
                contributions[key,metric] = None
    checked = set()
    for row in data_rows(read(stage+"/conditions.csv")):
        k = row["cell"], row["metric"]
        if k[1] not in RATIOS:
            continue
        value = contributions[k]
        check(k not in checked and (not row["estimate"] if value is None else
              abs(value[0]-float(row["estimate"])) < 1e-9), k)
        checked.add(k)
    check(len(checked) == len(contributions), "Missing reported conditions")
    compared = set()
    for row in data_rows(read(stage+"/contrasts.csv")):
        metric = row["metric"]
        if metric not in RATIOS:
            continue
        terms = row["expression"].split()
        check(all(t[0] in "+-" and t[1:] in cases for t in terms), "Invalid expression")
        contrast = row["contrast"], metric
        check(contrast not in compared, "Duplicate contrast")
        compared.add(contrast)
        if any(contributions[t[1:],metric] is None for t in terms):
            check(not any(row[k] for k in ("difference","mcse","lower95","upper95")), "Unsupported ratio")
            continue
        arms = [(1 if t[0]=="+" else -1, *contributions[t[1:],metric]) for t in terms]
        difference = fsum(sign*p for sign, p, z in arms)
        ss = fsum(fsum(sign*z[i] for sign, p, z in arms)**2 for i in range(n))
        se = sqrt(ss*n/(n-1))
        fields = {"difference": difference, "mcse": se, "lower95": difference-1.96*se, "upper95": difference+1.96*se}
        for col, val in fields.items():
            check(isclose(float(row[col]), val, abs_tol=1e-9), (stage, contrast, col))
    check(len(compared) == 118*len(RATIOS), "Missing contrast")
    print(f"{stage}: {n} runs, {len(contributions)} pooled statistics, {len(compared)} paired estimates and intervals verified.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--zip", type=Path, help="Inspect the anonymized run-evidence ZIP instead of local files")
    args = p.parse_args()
    def local(name):
        if name == "design.csv":
            return (ROOT/"data/replication/switching"/name).read_bytes()
        stage, base = name.split("/")
        if base == "runs.csv.gz":
            return (ROOT/"out/switching"/(stage+".csv.gz")).read_bytes()
        return (ROOT/"reports/switching"/("" if stage=="fresh" else stage)/base).read_bytes()

    def run(read):
        independent("pilot", 40, 542, read)
        independent("fresh", 600, 20261228, read)
    if not args.zip:
        run(local)
    else:
        with zipfile.ZipFile(args.zip) as z:
            checks = dict(line.split("  ",1)[::-1] for line in z.read("SHA256SUMS").decode().splitlines())
            check(set(checks) | {"SHA256SUMS"} == set(z.namelist()) and len(checks)+1 == len(z.namelist()), "Unexpected files")
            for name, digest in checks.items():
                check(sha256(z.read(name)).hexdigest() == digest, name)
            run(z.read)


if __name__ == "__main__":
    main()
