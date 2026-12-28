#!/usr/bin/env python3
"""Outcome-blind Federal Register pair screen, exact proposal frames and 30-ID draws per rule."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.regulations.gov/v4/"
FR = "https://www.federalregister.gov/api/v1/documents.json"
PUBLIC = ROOT / "data/replication/comments"
CACHE = ROOT / "data/raw/uptake-20261228"


def private_request(url, path, live=False):
    if path.exists() and not live:
        return path.read_bytes()
    headers = {"User-Agent": "LobbyCaptureSimulator/Research"}
    if url.startswith(API):
        headers["X-Api-Key"] = os.environ.get("REGULATIONS_API_KEY", "DEMO_KEY")
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=75) as response:
                data = response.read()
            break
        except HTTPError as err:
            if err.code not in (502, 503, 504) or attempt == 2:
                raise RuntimeError(f"HTTP {err.code} on {path.name}") from None
        except (URLError, TimeoutError):
            if attempt == 2:
                raise RuntimeError(f"Connection failure on {path.name}") from None
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    path.write_bytes(data)
    return data


def forms(year, kind):
    params = {"conditions[agencies][]": "environmental-protection-agency", "conditions[type][]": kind,
              "conditions[publication_date][year]": year, "per_page": 1000,
              "fields[]": ["document_number", "publication_date", "regulation_id_numbers", "docket_ids",
                           "type", "regulations_dot_gov_info"]}
    response = json.loads(private_request(FR+"?"+urlencode(params, doseq=True), CACHE/f"{year}-{kind}.json"))
    rows = response["results"]
    if int(response["count"]) != len(rows) or len(set(x["document_number"] for x in rows)) != len(rows):
        raise ValueError("Incomplete or duplicate Federal Register metadata")
    return rows


def get(url, file):
    return json.loads(private_request(API+url, CACHE/file))


def count(oid, pass_id):
    params = {"filter[commentOnId]": oid}
    return int(get("comments?"+urlencode(params), f"count-{oid}-{pass_id}.json")["meta"]["totalElements"])


def screen():
    proposals = forms(2023, "PRORULE")
    finals = sum((forms(y, "RULE") for y in (2023, 2024, 2025)), [])
    sequence = pairs(proposals, finals)
    selected = set()
    for p in sequence:
        p.update(objectId="", posted="", status="not reached")
        if len(selected) == 3:
            continue
        doc = p["proposal"]
        record = get("documents/"+doc, doc+".json")["data"]
        a = record["attributes"]
        if record["id"] != doc or a["docketId"] != p["docket"]:
            raise ValueError("Proposal identity mismatch")
        if a["documentType"] != "Proposed Rule":
            p.update(status="document type")
            continue
        oid = a["objectId"]
        n = count(oid, 1)
        p.update(objectId=oid, posted=n)
        if n < 30:
            p.update(status="fewer than 30")
        elif p["docket"] in selected:
            p.update(status="duplicate docket")
        else:
            p.update(status="selected")
            selected.add(p["docket"])
        print(doc, n, p["status"], flush=True)
    if len(selected) < 3:
        raise ValueError("Fewer than three eligible dockets")
    return sequence


def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


def identifier(form):
    dockets = [d for d in form["docket_ids"] if re.fullmatch(r"EPA-HQ-OAR-\d{4}-\d{4}", d)]
    doc = (form["regulations_dot_gov_info"] or {}).get("document_id", "")
    if len(dockets) == len(form["regulation_id_numbers"]) == 1 and doc and doc.startswith(dockets[0]+"-"):
        if dockets[0] not in ("EPA-HQ-OAR-2022-0985", "EPA-R08-OAR-2024-0389"):
            return dockets[0], form["regulation_id_numbers"][0]


def pairs(proposals, finals):
    result = []
    for p in proposals:
        key = identifier(p)
        if not key or sum(identifier(q) == key for q in proposals) != 1:
            continue
        match = [r for r in finals if identifier(r) == key and r["publication_date"] > p["publication_date"]]
        if len(match) != 1:
            continue
        f = match[0]
        doc = p["regulations_dot_gov_info"]["document_id"]
        result.append(dict(docket=key[0], rin=key[1], proposal=doc, proposalFR=p["document_number"],
                           proposalDate=p["publication_date"], final=f["regulations_dot_gov_info"]["document_id"],
                           finalFR=f["document_number"], finalDate=f["publication_date"],
                           order=sha("LC-20261228-rules|"+doc)))
    return sorted(result, key=lambda r: r["order"])


def write_csv(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf8") as target:
        writer = csv.DictWriter(target, list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def page(oid, number):
    params = {"filter[commentOnId]": oid, "page[size]": 250, "page[number]": number, "sort": "lastModifiedDate,documentId"}
    return get("comments?"+urlencode(params), f"page-{oid}-{number}.json")


def frame(p):
    oid, total = p["objectId"], p["posted"]
    rows = []
    for i in range(1, 1+(total+249)//250):
        response = page(oid, i)
        meta = response["meta"]
        items = response["data"]
        if int(meta["totalElements"]) != total or int(meta["pageNumber"]) != i or len(items) != min(250, total-250*(i-1)):
            raise ValueError(f"Page coverage mismatch on {oid}")
        for record in items:
            sub = record["id"]
            attr = record["attributes"]
            if not sub.startswith(p["docket"]+"-") or attr["documentType"] != "Public Submission":
                raise ValueError("Submission out of scope")
            score = sha(f"LC-20261228-draw|{p['proposal']}|{sub}")
            rows.append(dict(proposal=p["proposal"], comment=sub, objectId=attr["objectId"], posted=attr["postedDate"],
                             modified=attr["lastModifiedDate"], withdrawn=attr["withdrawn"], draw=score,
                             inclusion=f"30/{total}"))
    if len(set(r["comment"] for r in rows)) != total or len({r["objectId"] for r in rows}) != total:
        raise ValueError("Incomplete or duplicate comment identifiers")
    if count(oid, 2) != total:
        raise ValueError("Count changed during enumeration")
    rows.sort(key=lambda r: r["draw"])
    for i, row in enumerate(rows, 1):
        row.update(rank=i, selected=int(i <= 30))
    return rows


def freeze(output):
    from concurrent.futures import ThreadPoolExecutor
    sequence = screen()
    chosen = [r for r in sequence if r["status"] == "selected"]
    with ThreadPoolExecutor(3) as pool:
        frames = list(pool.map(frame, chosen))
    rows = sum(frames, [])
    sample = [x for x in rows if x["selected"]]
    if len(sample) != 90 or len({r["comment"] for r in sample}) != 90:
        raise ValueError("Incomplete draw")
    write_csv(output/"screen.csv", sequence)
    write_csv(output/"frame.csv", rows)
    write_csv(output/"sample.csv", sample)
    print("Frozen", len(rows), "posted IDs and", len(sample), "selected IDs.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=CACHE)
    args = parser.parse_args()
    CACHE = args.cache
    freeze(args.output)
