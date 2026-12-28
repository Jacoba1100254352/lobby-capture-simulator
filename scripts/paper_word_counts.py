"""Conservative inclusive counts. Do not infer words from TeX citation keys."""
import csv
import hashlib
import io
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
MANUSCRIPTS = (
    "regulation-governance-wiley", "regulation-governance-wiley-anonymous",
    "strategic-channel-substitution-regulatory-capture", "supplement", "supplement-anonymous",
)


def pdf_text(path, layout):
    return subprocess.check_output(["pdftotext", *(["-layout"] if layout else []), str(path), "-"])


def count(path):
    text = pdf_text(path, True)
    linear = pdf_text(path, False)
    compact = b"".join(text.split()).lower()
    if path.name.startswith("supplement"):
        required = [b"tableS"+str(i).encode() for i in range(1, 6)] + [b"58,800", b"20261228"]
        # The S3 summation and wide hat previously extracted as P and b on
        # TeX Live 2025, without changing either word count.
        for extraction in (text, linear):
            if extraction.count("∑".encode()) < 5 or extraction.count("ˆ".encode()) < 3:
                raise ValueError(f"{path.name}: incomplete math glyph mapping in S3")
    else:
        required = [b"abstract", b"references", b"68.27", b"91.58", b"85.32", b"39353",
                    b"percent", b"42,656", b"trigger0.55", b"2024", b"0.47286"]
    missing = [x for x in required if x.lower() not in compact and x.lower() not in compact.replace(b",", b"")]
    if missing or b"??" in compact:
        raise ValueError(f"{path.name}: incomplete text extraction or unresolved reference {missing}")
    # Equivalent to LC_ALL=C wc -w. Retain numerals, running heads, page
    # numbers, formula fragments, labels, captions, tables and references.
    values = [len(s.split()) for s in (text, linear)]
    # Poppler's table padding can vary by platform. Hash the ordered tokens
    # counted above. The review packet records the exact layout bytes separately.
    tokens = b" ".join(text.split())
    return dict(file=path.name, pages=text.count(b"\f"), layout=values[0], linear=values[1],
                inclusive=max(values), layoutTokensSHA256=hashlib.sha256(tokens).hexdigest())


def rendered(complete=True):
    return {k: count(PAPER / f"{k}.pdf") for k in MANUSCRIPTS
            if complete or not k.endswith("-anonymous")}


def record(results):
    rows = list(results.values())
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    path = ROOT/"reports/manuscript-word-counts.csv"
    data = stream.getvalue().encode()
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)


def abstract_and_keywords():
    wrappers = [(PAPER / f"{name}.tex").read_text() for name in MANUSCRIPTS[:3]]
    abstract = re.findall(r"\\abstract\[ABSTRACT\]\{(.*?)\}", wrappers[0])[0]
    keys = re.findall(r"\\keywords\{(.*?)\}", wrappers[0])[0].split(" | ")
    return (all(abstract in t and (", ".join(keys) in t) for t in wrappers)
            and all(" | ".join(keys) in t for t in wrappers[:2])
            and sorted(set(keys), key=str.lower) == keys and len(keys) == 5
            and 0 < len(abstract.split()) <= 150
            and not re.search(r"\\cite|\b[A-Z]{2,}\b", abstract))
