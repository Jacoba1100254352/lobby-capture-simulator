#!/usr/bin/env python3
"""Verify the ID draw offline. Prepare empty, separate forms only in a new ignored directory."""
import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path
import runpy

import comment_frame as frame
from comment_availability import rows

OUTCOMES = ("acknowledged", "substantiveReasoning", "explicitReliance", "rationaleChange",
            "textChange", "inputChange", "calculationVerified", "matchesDirection")


def binary_agreement(pairs):
    """Treat unresolved codes separately. Neither missing agreement nor 0/0 is a zero kappa."""
    n = Counter((a, b) for a, b in pairs if a in {"0", "1"} and b in {"0", "1"})
    used = n.total()
    agreed = n["0", "0"] + n["1", "1"]
    expected = sum(sum(n[i, j] for i in "01")*sum(n[j, i] for i in "01") for j in "01")
    denominator = used*used - expected
    return dict(n00=n["0", "0"], n01=n["0", "1"], n10=n["1", "0"], n11=n["1", "1"],
                unresolved=len(pairs)-used, raw=agreed/used if used else None,
                kappa=(used*agreed-expected)/denominator if denominator else None)


def verify():
    screen, full, sample = (rows(k+".csv") for k in ("screen", "frame", "sample"))
    assert len(screen) == 13 and len(full) == len({r["comment"] for r in full}) == 779
    assert len({r["objectId"] for r in full}) == len(full)
    assert [r["order"] for r in screen] == sorted(frame.sha("LC-20261228-rules|"+r["proposal"]) for r in screen)
    selected = [r for r in screen if r['status'] == 'selected']
    assert len({r["docket"] for r in selected}) == len(selected) == 3
    assert all(int(r['posted']) < 30 for r in screen if r["status"] == "fewer than 30")
    assert len(sample) == 90 and sample == [r for r in full if r["selected"] == "1"]
    versions = rows("versions.csv")
    available = rows("availability.csv")
    coverage = rows("coverage.csv")
    assert [r["comment"] for r in sample] == [r["comment"] for r in available]
    assert len(versions) == len({r["file"] for r in versions}) == 60
    assert len([r for r in versions if r['role'] == 'rendition']) == 2
    attached = [r for r in versions if r["role"] == "attachment"]
    assert Counter(r["stampMatch"] for r in attached) == {"True": 23, "False": 33, "": 2}
    for f in versions:
        assert not f['primarySHA256'] and f['primaryStatus'] == 'HTTP 403' and not f['primaryMirrorBytesMatch']
        if f["role"] == "attachment":
            assert f["mirrorSizeMatch"] == "True" and len(f["mirrorSHA256"]) == 64
            assert f["fileMetadataMatch"] == ("True" if f["mirrorModified"] else "")
    assert len(rows('instruments.csv')) == 6 and all(len(r["sha256"]) == 64 for r in rows("instruments.csv"))
    for p in selected:
        proposal, n = p["proposal"], int(p["posted"])
        group = [r for r in full if r['proposal'] == proposal]
        assert len(group) == n
        draws = sorted(frame.sha("LC-20261228-draw|"+proposal+"|"+r["comment"]) for r in group)
        for i, r in enumerate(group):
            assert r["draw"] == draws[i] == frame.sha("LC-20261228-draw|"+proposal+"|"+r["comment"])
            assert r['rank'] == str(i+1) and r['selected'] == str(int(i < 30)) and r['inclusion'] == f'30/{n}'
        detail = [r for r in available if r["proposal"] == proposal]
        assert all(r['bodyMatch'] == 'True' and r['mirrorAttachments'] == r['attachments'] for r in detail)
        report, = [r for r in coverage if r['proposal'] == proposal]
        assert int(report["sampled"]) == len(detail) == 30 and int(report['frameMirrorIDs']) == n
        assert int(report["completePrimary"]) == sum(r["primaryComplete"] == "True" for r in detail)
        assert int(report['provisionalUnits']) == len({r['provisionalPackageKey'] or r['comment'] for r in detail})
        assert report['unassessedSubmissions'] == "30"
        assert report['responseLower'] == report['changeLower'] == "0"
        assert report['responseUpper'] == report['changeUpper'] == "1"
    with (frame.ROOT/"data/calibration/first-wave/substitution-estimation-panel.csv").open() as f:
        result = runpy.run_path(str(frame.ROOT/"scripts/audit-substitution-comparison.py"))["legacy_source_alias"](list(csv.DictReader(f)))
    assert result["primaryObservations"] == 231 and result["interactionColumnsIdentical"] and result["exactRank"] == 4
    assert binary_agreement([])["raw"] is None and binary_agreement([("1", "1")])["kappa"] is None
    test = binary_agreement([("1", "1"), ("0", "1"), ("0", "0"), ("1", "?")])
    assert test["kappa"] == .4 and test["unresolved"] == 1
    for line in (frame.PUBLIC/"SHA256SUMS").read_text().splitlines():
        sha, name = line.split("  ")
        assert hashlib.sha256((frame.PUBLIC/name).read_bytes()).hexdigest() == sha
    print("Verified 779 frame IDs, 90 draws, 60 file entries, 6 instruments and the historical rank failure.")


def header(path, columns):
    with path.open("x", newline="") as f:
        csv.writer(f, lineterminator="\n").writerow(columns)


def prepare():
    dest = frame.ROOT/"dist"/"comment-pilot-private"
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    for reader in ("reader-A", "reader-B"):
        directory = dest/reader
        directory.mkdir(mode=0o700)
        selection = [dict(proposal=r["proposal"], submission=r["comment"],
                          source="https://www.regulations.gov/comment/"+r["comment"],
                          primaryComplete=r["primaryComplete"], attachments=r["attachments"],
                          segmentationStatus="", campaign="", sponsorClass="", sourceVersion="", evidence="")
                     for r in rows("availability.csv")]
        frame.write_csv(directory/"stage1-submissions.csv", selection)
        header(directory/"stage1-requests.csv", ["submission", "request", "anchorStart", "anchorEnd", "issue",
                                                 "direction", "scope", "requestedChange", "evidence"])
        header(directory/"stage2-dispositions.csv", ["submission", "request", "responseID", "searchComplete",
                                                     "opposingRequests", *OUTCOMES, "disposition", "reason",
                                                     "proposalAnchor", "responseAnchor", "finalAnchor", "version"])
    header(dest/"anchor-matches.csv", ["submission", "requestA", "requestB", "matchType", "evidence"])
    header(dest/"adjudication.csv", ["submission", "requestA", "requestB", "outcome", "codeA",
                                    "codeB", "resolution", "rationale", "evidence"])
    (dest/"protocol.md").write_text((frame.ROOT/"docs/research/comment-frame-protocol.md").read_text())
    print("Two unfilled readers' forms and matching/adjudication templates prepared locally.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    verify()
    if args.prepare:
        prepare()
