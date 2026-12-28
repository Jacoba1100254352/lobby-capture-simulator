#!/usr/bin/env python3
"""Build an offline author archive from an explicit allowlist. No network or release action."""
import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import zipfile

from review_inputs import BASE, minimize, minimize_alias_panel

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ("paired-switching.py switching_design.py verify-switching.py switching_exhibits.py "
           "ThresholdTrace.java check-threshold-trace.py verify-zero-procurement.py rebuild-switching-study.py "
           "review_inputs.py check-contest-contract.py verify-procurement-bridge.py claim_evidence.py check_run_records.py "
           "comment_frame.py comment_availability.py comment_review.py audit-substitution-comparison.py "
           "reconcile-epa.py test-epa-reconciliation.py review-comment-pto.py load-env.sh").split()
ARCHIVE = ROOT/"dist/reform-replication.zip"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def put(root, path, content):
    p = root/path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(content)


def verify_snapshot(out, revision):
    """Reject a partial or mixed-vintage copy even while another report build is active."""
    derived = {"reports/switching/manifest.json", "provenance/revisions.json", "provenance/input-versions.csv",
               "data/calibration/first-wave/substitution-estimation-panel.csv"}
    aliases = {"README.md": "docs/research/replication-README.md",
               "provenance/original-manifest.json": "reports/switching/manifest.json"}
    remaining = {}
    for path in out.rglob("*"):
        name = path.relative_to(out).as_posix()
        if not path.is_file() or name in derived or name.startswith(("data/snapshots/", "out/switching/", "history/")):
            continue
        remaining[aliases.get(name, name)] = path
    with tarfile.open(fileobj=io.BytesIO(git("archive", revision, "--", *sorted(remaining)))) as t:
        for member in t.getmembers():
            if member.isfile():
                if t.extractfile(member).read() != remaining.pop(member.name).read_bytes():
                    raise ValueError("Uncommitted or incomplete archive copy: "+member.name)
    if remaining:
        raise ValueError("Missing versioned source: "+str(sorted(remaining)))


def build(out):
    primary = Path("reports/switching/manifest.json")
    manifest = json.loads((ROOT/primary).read_text())
    copy(ROOT/primary, out/"provenance/original-manifest.json")
    for name, digest in manifest["sourceHashes"].items():
        if sha(ROOT/name) != digest:
            raise ValueError("Unverified source: "+name)
        if name.startswith("data/snapshots/"):
            continue
        copy(ROOT/name, out/name)
    counts = minimize(ROOT/BASE, out/BASE)
    minimize_alias_panel(ROOT, out)
    with (out/"provenance/input-versions.csv").open("w", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(["file", "includedRows", "originalSHA256", "archiveSHA256"])
        for name in list(manifest["sourceHashes"]):
            if name.startswith("data/snapshots/"):
                old = manifest["sourceHashes"].pop(name)
                basename = Path(name).name
                if basename in counts:
                    manifest["sourceHashes"][name] = sha(out/name)
                w.writerow([basename, counts.get(basename, ""), old, manifest["sourceHashes"].get(name,"")])
    put(out, primary, (json.dumps(manifest, indent=2, sort_keys=True)+"\n").encode())
    for name in manifest["summaryHashes"]:
        file = primary.parent/name
        if sha(ROOT/file) != manifest["summaryHashes"][name]:
            raise ValueError("Stale result: "+name)
        copy(ROOT/file, out/file)
    for name, expected in manifest["runHashes"].items():
        path = Path("out/switching")/(name+".gz")
        raw = gzip.decompress((ROOT/path).read_bytes())
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("Stale run file")
        put(out, path, gzip.compress(raw, compresslevel=6, mtime=0))
    for name in SCRIPTS:
        copy(ROOT/"scripts"/name, out/"scripts"/name)
    for file in ("LICENSE", "reports/article-claim-evidence.csv", "docs/research/comment-frame-protocol.md",
                 "data/calibration/first-wave/comment-pto-model-review.json",
                 "data/calibration/first-wave/comment-publisher-remaining-review.json",
                 "docs/comment-response-document-pilot.md", "reports/threshold-trace.csv", "reports/switching/composition.csv",
                 "reports/switching/without-awards.json", "reports/contest-runs.csv", "reports/contest-composition.csv",
                 "reports/contest-contract-hashes.json", "reports/procurement-bridge-sensitivity.json",
                 "docs/research/export-contract-v2.md", "docs/research/switching-design.md",
                 "docs/research/procurement-evidence.md", "docs/research/literature-comparison-2026-12-28.md",
                 "paper/references.bib", "paper/strategic-channel-substitution-regulatory-capture.tex", "paper/supplement.tex"):
        copy(ROOT/file, out/file)
    for directory, allowed in [
        ("data/replication/legacy-v1", {".csv", ""}), ("data/replication/accounting-v2", {".csv", ".json"}),
        ("paper/sections", {".tex"}), ("paper/exhibits", {".tex", ".json", ".svg", ".pdf"}),
        ("data/replication/epa", {".csv", ".json", ".md"}), ("data/replication/comments", {".csv", ".json", ".md", ""})]:
        for p in sorted((ROOT/directory).glob("*")):
            if p.is_file() and p.suffix in allowed and not p.name.startswith("."):
                copy(p, out/directory/p.name)
    for line in (out/"data/replication/legacy-v1/SHA256SUMS").read_text().splitlines():
        _, name = line.split("  ")
        copy(ROOT/"reports"/name, out/"reports"/name)
    for rev in ("dc9fcc0", "c29374d"):
        raw = git("archive", rev, "src/main/java")
        with tarfile.open(fileobj=io.BytesIO(raw)) as t:
            for member in t.getmembers():
                if member.isfile() and member.name.endswith(".java"):
                    put(out, Path("history")/rev/member.name, t.extractfile(member).read())
    pinned = {tag: git("rev-parse", tag).decode().strip() for tag in ("dc9fcc0","c29374d","ab50267","7c09be5","794e418","8301f41")}
    paths = ["src/main/java", "data/replication/switching", "scripts/paired-switching.py",
             "scripts/switching_design.py", "scripts/switching_exhibits.py", "paper/sections", "paper/exhibits",
             "paper/references.bib", "paper/strategic-channel-substitution-regulatory-capture.tex",
             "paper/regulation-governance-wiley-anonymous.tex", "paper/regulation-governance-wiley.tex",
             "paper/supplement.tex", "paper/supplement-anonymous.tex"]
    pinned["articleAndExhibits"] = git("log", "-1", "--format=%H", "--", *paths).decode().strip()
    components = [*paths, "scripts/package-switching-study.py", "scripts/review_inputs.py", "docs/research/replication-README.md",
                  *("scripts/"+name for name in SCRIPTS), "reports/article-claim-evidence.csv", "data/replication",
                  "reports/threshold-trace.csv", "reports/switching", "reports/contest-composition.csv",
                  "reports/contest-runs.csv", "data/calibration/first-wave/substitution-estimation-panel.csv",
                  "docs/comment-response-document-pilot.md", "data/snapshots/2024-env/normalized",
                  "reports/contest-contract-hashes.json", "reports/procurement-bridge-sensitivity.json"]
    pinned["archiveSources"] = git("log", "-1", "--format=%H", "--", *components).decode().strip()
    if git("status", "--porcelain", "--", *components):
        raise ValueError("Commit article sources and exhibits before packaging")
    put(out, "provenance/revisions.json", (json.dumps(pinned, sort_keys=True, indent=2)+"\n").encode())
    copy(ROOT/"docs/research/replication-README.md", out/"README.md")
    verify_snapshot(out, pinned["archiveSources"])
    sums = [f"{sha(p)}  {p.relative_to(out)}\n" for p in sorted(out.rglob("*")) if p.is_file()]
    put(out, "SHA256SUMS", "".join(sums).encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=ARCHIVE)
    path = parser.parse_args().dest.resolve()
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        out = Path(tmp)/"study"
        build(out)
        archive = Path(tmp)/"archive.zip"
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for p in sorted(out.rglob("*")):
                if p.is_file():
                    stamp = zipfile.ZipInfo(p.relative_to(out).as_posix(), (2026,12,28,0,0,0))
                    stamp.external_attr = 0o100644 << 16
                    z.writestr(stamp, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:
                raise ValueError("CRC failure")
            print(len(z.namelist()), "files,", sha(archive))
        archive.replace(path)


if __name__ == "__main__":
    main()
