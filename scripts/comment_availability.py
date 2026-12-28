#!/usr/bin/env python3
"""Match proposal-specific IDs, file versions and availability. Never copy comments to tracked files."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata
import zipfile
from urllib.parse import quote, urlencode, urlparse
from xml.etree import ElementTree

import comment_frame as source

S3 = "https://mirrulations.s3.us-east-1.amazonaws.com/"
CACHE = source.CACHE


def mirror_prefix(docket, folder):
    kind = "binary" if folder.endswith("attachments") else "text"
    return f"raw-data/EPA/{docket}/{kind}-{docket}/{folder}/"


def listing(docket, folder):
    prefix = mirror_prefix(docket, folder)
    page, token = 0, None
    entries = {}
    while True:
        args = {"list-type": 2, "prefix": prefix}
        if token:
            args["continuation-token"] = token
        raw = source.private_request(S3+"?"+urlencode(args), CACHE/f"mirror-{docket}-{folder}-{page}.xml")
        doc = ElementTree.fromstring(raw)
        for entry in doc.findall(".//{*}Contents"):
            key = entry.findtext("{*}Key")
            if not key.startswith(prefix) or key in entries:
                raise ValueError("Unexpected or duplicate mirror key")
            entries[key] = int(entry.findtext("{*}Size"))
        if doc.findtext("{*}IsTruncated") != "true":
            return entries
        token = doc.findtext("{*}NextContinuationToken")
        page += 1
        if page >= 100 or not token:
            raise ValueError("Truncated mirror listing")


def rows(name):
    with (source.PUBLIC/name).open() as f:
        return list(csv.DictReader(f))


def metadata(item):
    row, mirror = item
    docket = row["proposal"].rsplit("-", 1)[0]
    cid = row["comment"]
    if not re.fullmatch(r"EPA-HQ-OAR-\d{4}-\d{4}-\d{4,6}", cid):
        raise ValueError("Invalid public identifier")
    if mirror:
        url = S3+mirror_prefix(docket, "comments")+cid+".json"
    else:
        url = source.API+"comments/"+cid+"?include=attachments"
    path = CACHE/("mirror" if mirror else "official")/(cid+".json")
    try:
        info = json.loads(source.private_request(url, path))
        return ("mirror" if mirror else "official", "retrieved")
    except (RuntimeError, ValueError) as err:
        return ("mirror" if mirror else "official", type(err).__name__)


def fetch_metadata():
    sample = rows("sample.csv")
    with ThreadPoolExecutor(6) as pool:
        tasks = [(row, mirror) for row in sample for mirror in (False, True)]
        print(Counter(pool.map(metadata, tasks)))


def fetch_file(task):
    kind, path, url, size = task
    try:
        data = source.private_request(url, path)
        return (kind, "size matches" if len(data) == size else "size differs")
    except RuntimeError as e:
        return (kind, str(e).split(" on ")[0])


def fetch_mirrors():
    ids = {r["comment"] for r in rows("sample.csv")}
    requests = []
    for p in rows("screen.csv"):
        if p["status"] != "selected":
            continue
        for key, size in listing(p["docket"], "comments_attachments").items():
            name = Path(key).name
            if name.split("_")[0] in ids:
                requests.append(("mirror", CACHE/"files-mirror"/name, S3+quote(key), size))
    with ThreadPoolExecutor(4) as pool:
        print(Counter(pool.map(fetch_file, requests)), flush=True)


def files(d, cid):
    for field in [d["data"]] + list(d.get("included") or []):
        attrs = field["attributes"]
        for f in attrs.get("fileFormats") or []:
            u = urlparse(f["fileUrl"])
            name = Path(u.path).name
            if (u.scheme != "https" or u.netloc != "downloads.regulations.gov" or
                u.path != f"/{cid}/{name}" or not re.fullmatch(r"(attachment_\d+|content)\.[A-Za-z0-9]+", name)):
                raise ValueError("Unexpected file path on " + cid)
            yield dict(file=cid+"_"+name, attachment=field["id"], order=attrs.get("docOrder"),
                       modified=attrs.get("modifyDate"), format=f["format"], size=int(f["size"]), url=f["fileUrl"])


def fetch_official():
    requests = []
    checkpoint = CACHE/"official-status.json"
    status = json.loads(checkpoint.read_bytes()) if checkpoint.exists() else {}
    for row in rows("sample.csv"):
        cid = row["comment"]
        path = CACHE/"official"/(cid+".json")
        if path.exists():
            for f in files(json.loads(path.read_bytes()), cid):
                if f["file"] not in status:
                    requests.append(("official", CACHE/"files-official"/f["file"], f["url"], f["size"]))
    with ThreadPoolExecutor(4) as pool:
        for (_, path, _, _), (_, result) in zip(requests, pool.map(fetch_file, requests)):
            status[path.name] = result
            checkpoint.write_text(json.dumps(status, sort_keys=True))
    print(Counter(status.values()), flush=True)


def rule_docs(p):
    registry = []
    for label in ("proposal", "final"):
        doc = p[label]
        date, fr = p[label+"Date"], p[label+"FR"]
        meta = source.get("documents/"+doc, doc+".json")["data"]
        a = meta["attributes"]
        if (a["documentType"] != {"proposal":"Proposed Rule", "final":"Rule"}[label]
                or a["docketId"] != p["docket"] or meta["id"] != doc or a["frDocNum"] != fr):
            raise ValueError(f"Federal Register crosswalk mismatch {doc}")
        url = f"https://www.govinfo.gov/content/pkg/FR-{date}/pdf/{fr}.pdf"
        target = CACHE/"rules"/(fr+".pdf")
        try:
            pdf = source.private_request(url, target)
            if not pdf.startswith(b"%PDF-"):
                raise ValueError("No PDF for " + fr)
            digest = hashlib.sha256(pdf).hexdigest()
        except RuntimeError:
            digest = ""
        registry.append(dict(docket=p["docket"], role=label, document=doc, fr=fr, title=a["title"],
                             date=date, modified=a["modifyDate"], url=url, sha256=digest))
    return registry


def fetch_rules():
    selected = [p for p in rows("screen.csv") if p["status"] == "selected"]
    with ThreadPoolExecutor(3) as pool:
        return sum(pool.map(rule_docs, selected), [])


def document_index(docket):
    index = {}
    for page in range(1, 101):
        params = {"filter[docketId]": docket, "page[size]": 250, "page[number]": page,
                  "sort": "lastModifiedDate,documentId"}
        r = source.get("documents?"+urlencode(params), f"documents-{docket}-{page}.json")
        for d in r["data"]:
            if d["id"] in index or d["attributes"]["docketId"] != docket:
                raise ValueError("Document listing mismatch")
            index[d["id"]] = d["attributes"]
        if page >= int(r["meta"]["totalPages"]):
            if len(index) != int(r["meta"]["totalElements"]):
                raise ValueError("Truncated document index")
            return index
    raise ValueError("Unresolved document pagination")


SUPPORT = {
    "2023-0234-0456": "response",
    "2019-0424-0364": "response",
    "2023-0330-0567": "scope list",
    "2023-0330-0566": "redline",
    "2023-0234-0515": "later correction",
    "2023-0330-0572": "later correction",
    "2023-0330-0575": "later revocation",
}


def supplement(item):
    doc, role = item
    doc = "EPA-HQ-OAR-"+doc
    d = source.get("documents/"+doc+"?include=attachments", doc+"-attachments.json")
    a = d["data"]["attributes"]
    if d["data"]["id"] != doc or a["docketId"] != doc.rsplit("-", 1)[0]:
        raise ValueError("Unexpected supporting record")
    date, fr = a["postedDate"][:10], a["frDocNum"]
    paths = [(f["url"], f["size"]) for f in files(d, doc)]
    if fr:
        paths = [(f"https://www.govinfo.gov/content/pkg/FR-{date}/pdf/{fr}.pdf", None)]
    if doc.endswith("0424-0364"):
        paths.insert(0, ("https://www.epa.gov/system/files/documents/2024-04/public-comments-2024-revisions.pdf", None))
    result = []
    for i, (url, size) in enumerate(paths):
        path = CACHE/"rules"/(doc+"-"+str(i)+Path(url).suffix)
        try:
            data = source.private_request(url, path)
            if not data.startswith(b"%PDF-" if path.suffix == ".pdf" else b"PK"):
                raise ValueError("Unexpected source file format")
            if size is not None and len(data) != size:
                raise ValueError("Size discrepancy")
            status = "retrieved"
            sha = hashlib.sha256(data).hexdigest()
        except RuntimeError as e:
            status = str(e).split(" on ")[0]
            sha = ""
        result.append(dict(docket=a["docketId"], role=role, document=doc, fr=fr,
                           date=date, modified=a["modifyDate"], url=url, size=size, status=status, sha256=sha))
    return result


def fetch_support():
    path = CACHE/"support.json"
    if path.exists():
        result = json.loads(path.read_text())
        for d in result:
            if d["sha256"] and not any(hashlib.sha256(f.read_bytes()).hexdigest() == d["sha256"]
                                      for f in (CACHE/"rules").glob(d["document"]+"-*")):
                raise ValueError("Changed or absent supporting instrument")
        return result
    with ThreadPoolExecutor(4) as pool:
        result = sum(pool.map(supplement, SUPPORT.items()), [])
    path.write_text(json.dumps(result))
    return result


def normalized(text):
    return " ".join(unicodedata.normalize("NFKC", text or "").casefold().split())


def text_digest(path):
    # Cluster candidates only. Neither OCR nor formula evaluation. Preserve originals locally.
    if not path.exists():
        return ""
    if path.suffix == ".pdf":
        proc = subprocess.run(["pdftotext", str(path), "-"], timeout=45, capture_output=True)
        text = normalized(proc.stdout.decode(errors="replace")) if proc.returncode == 0 else ""
    elif path.suffix == ".docx":
        with zipfile.ZipFile(path) as doc:
            xml = ElementTree.fromstring(doc.read("word/document.xml"))
            text = normalized(" ".join(t.text or "" for t in xml.findall(".//{*}t")))
    else:
        return ""
    return source.sha(text) if len(text) >= 100 else ""


def file_record(cid, f, mf, status):
    name = f["file"]
    local = CACHE/"files-mirror"/name
    official = CACHE/"files-official"/name
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""
    h1, h2 = digest(official), digest(local)
    if status.get(name) == "size matches" and not h1:
        raise ValueError("Lost downloaded primary record")
    return dict(comment=cid, file=name, attachment=f["attachment"], format=f["format"], order=f["order"],
                role="rendition" if cid == f["attachment"] else "attachment", size=f["size"],
                modified=f["modified"], mirrorModified=mf["modified"] if mf else "",
                fileMetadataMatch=all(mf.get(k) == v for k, v in f.items() if k != "modified") if mf else "",
                stampMatch=f["modified"] == mf["modified"] if mf else "",
                mirrorSizeMatch=local.stat().st_size == f["size"] if h2 else "",
                primaryStatus=status.get(name, "not checked"), primarySHA256=h1, mirrorSHA256=h2,
                primaryMirrorBytesMatch=h1 == h2 if h1 and h2 else "",
                mirrorTextSHA256=text_digest(local))


def audit_comment(row, proposal, status):
    cid = row["comment"]
    a, b = [json.loads((CACHE/folder/(cid+".json")).read_bytes()) for folder in ("official", "mirror")]
    x, y = [rec["data"]["attributes"] for rec in (a, b)]
    if not (a["data"]["id"] == b["data"]["id"] == cid and
            x["objectId"] == row["objectId"] == y["objectId"] and
            x["commentOn"] == proposal["objectId"] and
            x["commentOnDocumentId"] == row["proposal"] == y["commentOnDocumentId"] and
            x["modifyDate"] == row["modified"] and x["postedDate"] == row["posted"] and
            str(x["withdrawn"]) == row["withdrawn"]):
        raise ValueError("Stale or mismatched sampled ID")
    mf = {f["file"]: f for f in files(b, cid)}
    records = [file_record(cid, f, mf.pop(f["file"], {}), status) for f in files(a, cid)]
    if mf:
        raise ValueError("Unmapped mirror metadata")
    body = normalized(x.get("comment"))
    attached = [f for f in records if f["role"] == "attachment"]
    primary = (not x["withdrawn"] and not x["restrictReason"] and bool(body or records)
               and all(f["primarySHA256"] and f["primaryStatus"] == "size matches" for f in records))
    # A match on a cover note alone cannot link packages with different attachments.
    # The mirror version is provisional. A missing rendition remains flagged separately.
    signature = [f["mirrorTextSHA256"] or f["mirrorSHA256"] for f in attached]
    text_key = source.sha(body) if body else ""
    comparable = all(signature) and (bool(signature) or len(body) >= 100)
    fingerprint = source.sha("|".join([text_key] + signature)) if comparable else ""
    return (dict(proposal=row['proposal'], comment=cid, rank=row["rank"], inclusion=row["inclusion"],
                 modified=x["modifyDate"], mirrorModified=y["modifyDate"],
                 bodyPresent=bool(body), bodyMatch=x.get("comment") == y.get("comment"),
                 bodySHA256=text_key, attachments=len(attached), renditions=len(records)-len(attached),
                 mirrorAttachments=sum(bool(f["mirrorSHA256"]) for f in attached),
                 primaryComplete=bool(primary), provisionalPackageKey=fingerprint), records)


def group_summary(p, records, docs, total_mirror, total_frame, index):
    keys = Counter(r['provisionalPackageKey'] for r in records if r["provisionalPackageKey"])
    unique = len(records) - sum(n-1 for n in keys.values())
    complete = sum(r["primaryComplete"] for r in records)
    unique_complete = len(set(r["provisionalPackageKey"] or r["comment"] for r in records if r["primaryComplete"]))
    att = [f for f in docs if f['role'] == "attachment"]
    return dict(proposal=p["proposal"], posted=p["posted"], frameMirrorIDs=total_frame,
                allDocketMirrorIDs=total_mirror, docketDocuments=len(index),
                sampled=len(records), inlineOnly=sum(not (r["attachments"] + r["renditions"]) for r in records),
                mirrorBodyMatches=sum(r["bodyMatch"] for r in records),
                parentStampMatches=sum(r['modified'] == r['mirrorModified'] for r in records),
                attachments=len(att), mirrorAttachments=sum(bool(f["mirrorSHA256"]) for f in att),
                mirrorAttachmentStampMatches=sum(f["stampMatch"] is True for f in att),
                renditions=len(docs)-len(att), completePrimary=complete, unresolvedPrimary=len(records)-complete,
                provisionalUnits=unique, completePrimaryOnePerUnit=unique_complete,
                unassessedSubmissions=len(records), responseLower=0, responseUpper=1, changeLower=0, changeUpper=1)


def audit(output):
    status = json.loads((CACHE/"official-status.json").read_text())
    rules = fetch_rules()
    support = fetch_support()
    frames, samples = rows("frame.csv"), rows("sample.csv")
    sub, doc, summary = [], [], []
    for p in rows("screen.csv"):
        if p["status"] != "selected":
            continue
        docket = p["docket"]
        ids = {Path(f).stem for f in listing(docket, "comments")}
        index = document_index(docket)
        required = {r["document"] for r in rules+support if r["docket"] == docket}
        if not required.issubset(index):
            raise ValueError("Missing linked rule material")
        frame = [r for r in frames if r['proposal'] == p["proposal"]]
        selected = [r for r in samples if r["proposal"] == p["proposal"]]
        if len(frame) != int(p["posted"]) or selected != frame[:30]:
            raise ValueError("Sample mismatch")
        records, files_for_rule = [], []
        for r in selected:
            item, fileset = audit_comment(r, p, status)
            records.append(item)
            files_for_rule.extend(fileset)
        sub.extend(records)
        doc.extend(files_for_rule)
        summary.append(group_summary(p, records, files_for_rule, len(ids),
                                     len(ids.intersection(r["comment"] for r in frame)), index))
    for name, data in [("instruments", rules), ("support", support), ("versions", doc),
                       ("availability", sub), ("coverage", summary)]:
        source.write_csv(output/(name+".csv"), data)
    print(len(sub), "sampled", len(doc), "file entries", sum(r["primaryComplete"] for r in sub), "primary complete")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=CACHE)
    args = parser.parse_args()
    source.CACHE = CACHE = args.cache
    if args.fetch:
        fetch_metadata()
        fetch_mirrors()
        fetch_official()
    audit(args.output)
