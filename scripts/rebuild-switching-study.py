#!/usr/bin/env python3
"""Rebuild the research archive offline. Run from the extracted folder or invoke with Python."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT/"reports/switching"
CANONICAL = ROOT/"provenance/original-manifest.json"
INPUT = ROOT/"data/snapshots/2024-env/normalized"
RUN = ROOT/"out/switching"
ENV = {**{k: v for k, v in os.environ.items() if not k.startswith("LOBBY_CAPTURE_")},
       "LOBBY_CAPTURE_CALIBRATION_DIR": str(INPUT),
       "LOBBY_CAPTURE_REPORT_TIMESTAMP": "2026-05-05T00:00:00Z",
       "LOBBY_CAPTURE_REPORT_GIT_COMMIT": "tracked-artifact-build", "LOBBY_CAPTURE_REPORT_WORKING_TREE_DIRTY": "false",
       "LOBBY_CAPTURE_REPORT_JAVA_VERSION": "tracked-artifact-build", "LC_ALL": "C", "TZ": "UTC", "PYTHONUTF8": "1"}
JAVA = ["java", "-Xmx768m", "-XX:ActiveProcessorCount=2", "-Dfile.encoding=UTF-8"]


def check(condition, reason):
    if not condition:
        raise SystemExit(reason)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(args, cwd=ROOT, stdout=None):
    print("Running", " ".join(map(str, args[:2])), flush=True)
    subprocess.run(args, cwd=cwd, env=ENV, stdout=stdout, check=True)


def verify_originals():
    for line in (ROOT/"SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        check(sha(ROOT/name) == digest, "Archive mismatch: "+name)
    original = json.loads(CANONICAL.read_text())
    archive = json.loads((FROZEN/"manifest.json").read_text())
    for field in ("precision", "seedStride", "cells", "ticks", "fixedShocks", "runHashes", "summaryHashes"):
        check(original[field] == archive[field], "Original differs: "+field)
    for name, hash_ in original["sourceHashes"].items():
        if not name.startswith("data/snapshots/"):
            check(sha(ROOT/name) == hash_, "Changed source: "+name)
    run([sys.executable, "scripts/verify-switching.py"])
    for name, digest in original["runHashes"].items():
        with gzip.open(RUN/(name+".gz"), "rb") as f:
            check(hashlib.sha256(f.read()).hexdigest() == digest, "Run mismatch: "+name)
    run([sys.executable, "scripts/check-threshold-trace.py"])
    run([sys.executable, "scripts/switching_exhibits.py", "--check"])
    run([sys.executable, "scripts/claim_evidence.py", "--check"])
    run([sys.executable, "scripts/check_run_records.py"])
    run([sys.executable, "scripts/comment_review.py"])
    run([sys.executable, "scripts/review-comment-pto.py"])
    run([sys.executable, "scripts/test-epa-reconciliation.py"])
    run([sys.executable, "scripts/verify-procurement-bridge.py", "--check"])
    paths = [ROOT/"reports"/name for name in ("contest-contract-hashes.json", "contest-composition.csv")]
    before = [sha(p) for p in paths]
    run([sys.executable, "scripts/check-contest-contract.py"])
    check([sha(p) for p in paths] == before, "Changed contest accounting")
    return original


def compare(d, original):
    meta = json.loads((d/"manifest.json").read_text())
    for field in ("runHashes", "summaryHashes"):
        check(meta[field] == original[field], "Changed "+field)
    for name, digest in original["summaryHashes"].items():
        check(sha(d/name) == digest, "Changed aggregate: "+name)
    print("Both run hashes and all eight pilot and fresh summary files agree.", flush=True)


def compile_classes(src, classes, extra=()):
    classes.mkdir(parents=True, exist_ok=True)
    files = sorted(src.rglob("*.java"))
    check(files, f"No Java sources in {src}")
    run(["javac", "-encoding", "UTF-8", "-d", classes, *files, *extra])


def historical(work):
    for source, base in (("dc9fcc0", "legacy-v1"), ("c29374d", "accounting-v2"),
                         ("current", None)):
        root = ROOT if base is None else ROOT/"history"/source
        expected = ROOT/"data/replication"/base if base else ROOT/"reports"
        dest = work/source
        (dest/"reports").mkdir(parents=True)
        classes = dest/"classes"
        compile_classes(root/"src/main/java", classes)
        for mode, seed in (("campaign", 42), ("mechanism-comparison", 542)):
            name = "lobby-capture-"+mode+".csv"
            run([*JAVA, "-cp", classes, "lobbycapture.Main", "--"+mode, "--runs", "40",
                 "--contests", "80", "--seed", str(seed)], cwd=dest)
            check(sha(dest/"reports"/name) == sha(expected/name), f"Changed {source}/{mode}")
        print("Reproduced both scenario exports for", source, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulate", action="store_true", help="Run Java for all pilot and fresh cells, and replay the mechanism")
    parser.add_argument("--history", action="store_true", help="Rebuild historical, corrected and current campaign and mechanism exports")
    parser.add_argument("--remove-awards", action="store_true", help="Also replay the 98 zero-weight conditions without award inputs")
    args = parser.parse_args()
    check(not sys.flags.optimize, "Run Python without -O")
    original = verify_originals()
    with tempfile.TemporaryDirectory(dir=ROOT/"out") as tmp:
        work = Path(tmp)
        if args.history:
            historical(work)
        if args.simulate or args.remove_awards:
            compile_classes(ROOT/"src/main/java", ROOT/"out/classes", [ROOT/"scripts/ThresholdTrace.java"])
        dest = work/"summaries"
        cmd = [sys.executable, "scripts/paired-switching.py", "--out", dest]
        if not args.simulate:
            cmd.extend(["--pilot", RUN/"pilot.csv.gz", "--fresh", RUN/"fresh.csv.gz"])
        run(cmd)
        compare(dest, original)
        if args.simulate:
            trace = work/"trace.csv"
            with trace.open("wb") as output:
                run([*JAVA, "-cp", ROOT/"out/classes", "lobbycapture.simulation.ThresholdTrace"], stdout=output)
            check(sha(trace) == sha(ROOT/"reports/threshold-trace.csv"), "Changed trace")
            run([sys.executable, "scripts/check-threshold-trace.py", trace])
        if args.remove_awards:
            prior = sha(FROZEN/"without-awards.json")
            run([sys.executable, "scripts/verify-zero-procurement.py"])
            check(prior == sha(FROZEN/"without-awards.json"), "Changed removal check")
    print("All requested comparisons passed.", flush=True)


if __name__ == "__main__":
    main()
