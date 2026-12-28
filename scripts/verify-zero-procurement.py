#!/usr/bin/env python3
"""Physically remove award inputs, then replay every zero-weight run with the same JVM and seeds."""
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from switching_design import design, FIELDS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"reports/switching"
MANIFEST = json.loads((DATA/"manifest.json").read_text())
CELLS = [c for c in design() if c["procurement"] == "ZERO"]
NAMES = {c["cell"].encode() for c in CELLS}


def verify(folder, sample):
    src = ROOT/f"out/switching/{sample}.csv.gz"
    with gzip.open(src, "rb") as f:
        raw = f.read()
    assert hashlib.sha256(raw).hexdigest() == MANIFEST["runHashes"][sample+".csv"]
    lines = raw.splitlines(keepends=True)
    expected = b"".join([lines[0]]+[r for r in lines[1:] if r.split(b",", 1)[0] in NAMES])
    runs, seed = [MANIFEST["precision"][sample+k] for k in ("Runs", "Seed")]
    assert len(expected.splitlines()) == 1+runs*len(CELLS)
    out = folder/(sample+".csv")
    env = {**os.environ, "LOBBY_CAPTURE_CALIBRATION_DIR": str(folder)}
    subprocess.run(["java", "-XX:ActiveProcessorCount=2", "-Xmx768m", "-cp", "out/classes",
                    "lobbycapture.simulation.PairedExperiment", str(folder/"design.csv"),
                    str(runs), str(seed), str(out)], env=env, check=True, cwd=ROOT)
    if out.read_bytes() != expected:
        raise ValueError("Omitting awards changed at least one recorded run")
    print(sample, "identical", runs*len(CELLS), "rows", flush=True)
    return dict(runs=runs, seed=seed, identicalRows=runs*len(CELLS), sha256=hashlib.sha256(expected).hexdigest())


def main():
    subprocess.run(["python3", "scripts/verify-switching.py"], cwd=ROOT, check=True)
    with tempfile.TemporaryDirectory(dir=ROOT/"out") as d:
        folder = Path(d)
        src = ROOT/"data/snapshots/2024-env/normalized"
        for p in src.glob("*.csv"):
            if not p.name.startswith("usaspending-"):
                shutil.copyfile(p, folder/p.name)
        assert all((folder/k).exists() for k in ("fec-campaign-finance.csv", "lda-lobbying.csv", "regulatory-dockets.csv"))
        assert not (folder/"usaspending-awards.csv").exists()
        with (folder/"design.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(CELLS)
        result = dict(cells=len(CELLS), omitted="usaspending-*", pilot=verify(folder, "pilot"),
                      fresh=verify(folder, "fresh"), originalHashes=MANIFEST["runHashes"])
        (DATA/"without-awards.json").write_text(json.dumps(result, sort_keys=True, indent=2)+"\n")


if __name__ == "__main__":
    main()
