#!/usr/bin/env python3
"""Stage and test local review materials. The editorial title and MIT archive remain separate."""
import argparse
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile
from xml.etree import ElementTree as ET

from paper_word_counts import abstract_and_keywords, rendered, PAPER, ROOT

DEST = ROOT/"dist/journal"
STUDY = ROOT/"reports/switching"
DOC = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
BANNED = (b"jacob anderson", b"jacoba110", b"jacobdanderson", b"@gmail", b"independent researcher",
          b"paper-publication-readiness", b"lobby-capture-simulator", b"/users/", b"/volumes/",
          b"file://", b"c:\\users\\", b"mailto:", b"api_key=", b"x-amz-signature=", b"private key-----")


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def anonymous(name, data):
    clean = data.lower().replace(b"\0", b"")
    check(not any(token in clean for token in BANNED), "Identifier in "+name)


def sums(files):
    return "".join(f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())).encode()


def compress(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name, data in sorted({**files, "SHA256SUMS": sums(files)}.items()):
            tag = zipfile.ZipInfo(name, (2026,12,28,0,0,0))
            tag.external_attr = 0o100644 << 16
            z.writestr(tag, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    with zipfile.ZipFile(stream) as z:
        check(z.testzip() is None and len(z.namelist()) == len(files)+1, "Invalid ZIP")
        for name, data in files.items():
            check(z.read(name) == data, name)
    return stream.getvalue()


def check_docx(data, tables):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        check(z.testzip() is None, "Word ZIP invalid")
        for name in z.namelist():
            xml = z.read(name)
            anonymous(name, xml)
            check("comments" not in name.lower() and "vbaproject" not in name.lower(), name)
            if name.endswith(".rels"):
                for rel in ET.fromstring(xml):
                    if rel.get("TargetMode") == "External":
                        check(rel.get("Target","").startswith("https://") and rel.get("Type","").endswith("/hyperlink"), name)
        content = z.read("word/document.xml")
        tree = ET.fromstring(content)
        for item in ("tbl", "tblHeader", "tblDescription", "tblCaption"):
            check(len(tree.findall(".//{"+DOC+"}"+item)) == tables, "Missing table feature "+item)
        check(not any(tree.findall(".//{"+DOC+"}"+tag) for tag in ("ins","del","commentRangeStart")), "Tracked changes")
        check(b"PAGE" in z.read("word/footer1.xml") and b"Heading1" in content, "Page numbers or headings missing")
        check(b"w:lang" in z.read("word/styles.xml"), "Language missing")
        if tables == 3:
            check(b"Alternative text" in content and b"AI Use Disclosure" in content, "Missing declaration or alternative text")


def check_pdf(name, path):
    fonts = subprocess.check_output(["pdffonts", path]).decode().splitlines()[2:]
    check(fonts and all(f.split()[-5] == "yes" for f in fonts if f.strip()), name+" has unembedded fonts")
    text = subprocess.check_output(["pdftotext", "-layout", path, "-"])
    meta = subprocess.check_output(["pdfinfo", path])
    for flag in (b"Encrypted", b"JavaScript"):
        check(re.search(flag+rb":\s+no\b", meta), name)
    check(b"??" not in text and text.strip(), "Empty text or unresolved links")
    for data in (text, meta, path.read_bytes(), subprocess.check_output(["pdfinfo","-url",path]),
                 subprocess.check_output(["pdfinfo","-meta",path])):
        anonymous(name, data)
    check(subprocess.check_output(["pdfdetach","-list",path]).startswith(b"0 embedded"), name+" has attachments")
    return {"fontsEmbedded": True, "tagged": bool(re.search(rb"Tagged:\s+yes\b",meta)),
            "layoutTextSHA256":sha256(text).hexdigest()}


def evidence():
    files = {"design.csv": (ROOT/"data/replication/switching/design.csv").read_bytes(),
             "analysis.txt": (ROOT/"docs/research/review-records.txt").read_bytes(),
             "composition.csv": (STUDY/"composition.csv").read_bytes(),
             "threshold-trace.csv": (ROOT/"reports/threshold-trace.csv").read_bytes()}
    manifest = json.loads((STUDY/"manifest.json").read_text())
    for stage in ("pilot","fresh"):
        data = (ROOT/"out/switching"/(stage+".csv.gz")).read_bytes()
        raw = gzip.decompress(data)
        check(sha256(raw).hexdigest() == manifest["runHashes"][stage+".csv"], "Stale run file")
        files[stage+"/runs.csv.gz"] = gzip.compress(raw, compresslevel=6, mtime=0)
        for base in ("conditions", "contrasts", "flips", "pairing"):
            name = ("" if stage == "fresh" else "pilot/")+base+".csv"
            data = (STUDY/name).read_bytes()
            check(sha256(data).hexdigest() == manifest["summaryHashes"][name], "Stale "+name)
            files[stage+"/"+base+".csv"] = data
    for name, data in files.items():
        anonymous(name, gzip.decompress(data) if name.endswith(".gz") else data)
    return compress(files)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-only", action="store_true")
    args = parser.parse_args()
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST) as stage:
        data = Path(stage)/"run-evidence.zip"
        data.write_bytes(evidence())
        subprocess.run([sys.executable, ROOT/"scripts/check_run_records.py", "--zip", data], check=True)
        if args.data_only:
            print(data.stat().st_size, "bytes of verified data")
            data.replace(DEST/data.name)
            return
        counts = rendered()
        check(abstract_and_keywords(), "Title metadata differs")
        inputs = {"manuscript.pdf":PAPER/"regulation-governance-wiley-anonymous.pdf",
                  "supplement.pdf":PAPER/"supplement-anonymous.pdf",
                  "Figure_1.pdf":PAPER/"exhibits/Figure_1_reform_effects.pdf"}
        meta = {name:check_pdf(name,path) for name,path in inputs.items()}
        files = {name:path.read_bytes() for name,path in inputs.items()}
        for base, n in (("manuscript",3),("supplement",5)):
            name = base+".docx"
            files[name] = (DEST/name).read_bytes()
            check_docx(files[name], n)
        spec = json.loads((PAPER/"exhibits/exhibits.json").read_text())["figure"]
        files["Figure_1_description.txt"] = (spec["caption"]+"\n\n"+spec["alt"]+"\n").encode()
        anonymous("legend", files["Figure_1_description.txt"])
        files[data.name] = data.read_bytes()
        package = compress(files)
        for name, content in files.items():
            if not name.endswith(".docx"):
                (Path(stage)/name).write_bytes(content)
        (Path(stage)/"reviewer.zip").write_bytes(package)
        (Path(stage)/"SHA256SUMS").write_bytes(sums({**files, "reviewer.zip":package}))
        status = {"pdfChecks":meta, "articleWords":counts["regulation-governance-wiley-anonymous"]["inclusive"],
                  "supplementWords":counts["supplement-anonymous"]["inclusive"], "reviewerFiles":sorted(files),
                  "reviewerSHA256":sha256(package).hexdigest(), "editorialFilesInReviewerPacket":False}
        (Path(stage)/"verification.json").write_text(json.dumps(status, sort_keys=True, indent=2)+"\n")
        for file in list(Path(stage).iterdir()):
            file.replace(DEST/file.name)
        print("Verified anonymous review packet,", len(package), "bytes.", status["reviewerSHA256"])


if __name__ == "__main__":
    run()
