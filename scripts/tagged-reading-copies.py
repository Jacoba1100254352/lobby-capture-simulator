#!/usr/bin/env python3
"""Optional tagged reading files from the two anonymous Word sources. Requires LibreOffice and Poppler."""
from hashlib import sha256
from pathlib import Path
import re
import runpy
import subprocess
import tempfile
from zipfile import ZipFile

from switching_exhibits import effect

journal = runpy.run_path(str(Path(__file__).with_name("prepare-journal-files.py")))
dest = journal["DEST"]
check = journal["check"]


def figure_text():
    lines = ["Figure 1. Change in captures per 100 eligible contests relative to low reform",
             "", (dest/"Figure_1_description.txt").read_text().strip(), ""]
    fig = subprocess.check_output(["pdftotext", "-layout", dest/"Figure_1.pdf", "-"]).decode()
    for family in ("moderate", "strong"):
        lines.append(family.capitalize()+" reform compared with low reform")
        for mode, label in (("off", "Response off"), ("route", "Reallocation alone"), ("full", "Combined response")):
            estimate = effect(f"policy_{family}_{mode}")
            check(estimate in " ".join(fig.split()), "Figure changed: "+estimate)
            mean, bounds = estimate.removesuffix("]").split(" [")
            lo, hi = bounds.split(", ")
            lines.append(f"{label}, {mean} percentage points. The paired 95% interval runs from {lo} to {hi}.")
        lines.append("")
    return "\n".join(lines).encode()


def main():
    files = {}
    with tempfile.TemporaryDirectory(dir=dest) as folder:
        work = Path(folder).resolve()
        docs = [dest/"manuscript.docx", dest/"supplement.docx"]
        with ZipFile(dest/"reviewer.zip") as z:
            for src in [*docs, dest/"Figure_1.pdf", dest/"Figure_1_description.txt"]:
                check(src.read_bytes() == z.read(src.name), "Source differs from review packet")
        for src, tables in zip(docs, (3, 5)):
            journal["check_docx"](src.read_bytes(), tables)
        subprocess.run(["soffice", "-env:UserInstallation="+(work/"profile").as_uri(), "--headless",
                        "--convert-to", 'pdf:writer_pdf_Export:{"UseTaggedPDF":{"type":"boolean","value":"true"}}',
                        "--outdir", work, *docs], check=True, stdout=subprocess.DEVNULL, timeout=180)
        for src, n, cols in zip(docs, (3, 5), (19, 31)):
            pdf = work/src.with_suffix(".pdf").name
            result = journal["check_pdf"](pdf.name, pdf)
            tags = subprocess.check_output(["pdfinfo", "-struct", pdf]).decode()
            check(result["tagged"] and "H1 (block)" in tags, "Missing tags or headings")
            check(tags.count("Table (block)") == n and tags.count("TH:") == cols
                  and tags.count("/Scope /Column") == cols, "Missing table semantics")
            meta = subprocess.check_output(["pdfinfo", pdf])
            check(re.search(rb"Suspects:\s+no\b", meta), "Suspect document structure")
            text = subprocess.check_output(["pdftotext", "-layout", pdf, "-"])
            compact = b"".join(text.split())
            required = ([b"References", b"AIUseDisclosure", b"Figurelegend", b"Alternativetext", b"0.47286",
                         b"Thisassistanceshaped"] if n == 3 else [b"58,800", b"20261228", b"TableS5"])
            check(all(key in compact for key in required), "Missing content")
            print(pdf.name, n, "tables,", cols, "column headers,", result["layoutTextSHA256"])
            files[pdf.name] = pdf.read_bytes()
        files["Figure_1.txt"] = figure_text()
        files["Figure_1.pdf"] = (dest/"Figure_1.pdf").read_bytes()
        archive = journal["compress"](files)
        (work/"reading.zip").write_bytes(archive)
        (work/"reading.zip").replace(dest/"reading.zip")
        print("Reading copies", sha256(archive).hexdigest())


if __name__ == "__main__":
    main()
