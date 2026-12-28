#!/usr/bin/env python3
"""Editable double-spaced main text in journal order. Needs python-docx and the compiled Wiley bibliography."""
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path
import re
import sys
import zipfile
from lxml import etree

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT/"paper"
DEST = ROOT/"dist/journal/manuscript.docx"
TITLE, ABSTRACT, KEYS = [re.search(r"\\"+macro+r"\{(.*)\}", (PAPER/"regulation-governance-wiley-anonymous.tex").read_text())[1]
                         for macro in ("title", r"abstract\[ABSTRACT\]", "keywords")]
EXHIBITS = json.loads((PAPER/"exhibits/exhibits.json").read_text())
FONT = "Times New Roman"
WIDTH = 6.7
SIZES = {"isolation": [1.24,.80,.61,.61,1.86,.76,.82],
         "factorial": [.87,.73,.55,.5,1.72,.55,1.78],
         "sensitivity": [1.72,.57,1.72,1.72,.97]}
REF_ID = {"tab:"+k: str(i) for i,k in enumerate(SIZES, 1)} | {"fig:reform": "1"}


def normalize(s):
    s = re.sub(r"\{\\natexlab\{(.)\}\}", r"\1", s)
    s = s.replace(r"{\'o}", "ó").replace(r"\&", "&").replace("~", " ").replace(r"\%", "%")
    s = s.replace(r"\penalty0 ", "").replace(r"\newblock ", "").replace("--", "–")
    s = s.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", s)


def bibliography():
    bbl = (PAPER/"regulation-governance-wiley-anonymous.bbl").read_text()
    entries = re.split(r"\\bibitem\[(.*?)\]\{(\w+)\}\s*", bbl.split(r"\end{thebibliography}")[0], flags=re.S)
    labels, refs = {}, {}
    for short, key, full in zip(entries[1::3], entries[2::3], entries[3::3], strict=True):
        m = re.match(r"(.+?)\((\d{4}[ab]?)\)", normalize(short))
        labels[key] = m.groups()
        blocks = []
        # Retain the journal title in italics, as well as the DOI or record link.
        s = re.sub(r"\s+", " ", full.strip()).replace(r"\newblock ", "").replace(r"\penalty0 ", "")
        pos = 0
        for item in re.finditer(r"\\(url|doi|emph)\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", s):
            blocks.append(("text", normalize(s[pos:item.start()])))
            blocks.append((item[1], normalize(item[2])))
            pos = item.end()
        blocks.append(("text", normalize(s[pos:])))
        refs[key] = blocks
    if len(labels) != 37:
        raise ValueError("Reconcile Word and TeX references")
    return labels, refs


def body(labels):
    seen = set()
    def cite(m):
        keys = m[2].split(",")
        seen.update(keys)
        if m[1] == "t":
            author, year = labels[keys[0]]
            return f"{author} ({year})"
        return "(" + "; ".join(", ".join(labels[x]) for x in keys) + ")"
    text = (PAPER/"sections/reggov-body.tex").read_text()
    text = re.sub(r"\\cite([pt])\{([^}]+)\}", cite, text)
    text = re.sub(r"~\\ref\{([^}]*)\}", lambda m: " "+REF_ID[m[1]], text)
    if seen != set(labels):
        raise ValueError("Citation coverage mismatch")
    for para in re.split(r"\n\s*\n", text.strip()):
        match = re.fullmatch(r"\\(section|subsection)\{(.*)\}", para)
        if match:
            yield match[1], match[2]
        elif not para.startswith(r"\input"):
            yield "normal", normalize(para).strip()
    d = (PAPER/"sections/submission-declarations.tex").read_text().split("\n", 1)[1]
    d = re.sub(r"\\ifdefined\\blindreview\n(.*?)\n\\else.*?\\fi", r"\1", d, flags=re.S)
    d = re.sub(r"\\(begin|end)\{sloppypar\}", "", d)
    for part in re.split(r"\n\s*\n", d.strip()):
        if part.startswith(r"\submissionsection"):
            yield "section", re.search(r"\{(.+)\}", part)[1]
        else:
            yield "normal", normalize(part.strip())


def element(parent, tag, **atts):
    e = OxmlElement("w:"+tag)
    for k, v in atts.items():
        e.set(qn("w:"+k), str(v))
    parent.append(e)
    return e


def new_style(doc, key, size, bold=False, before=0, after=0, keep=False, leading=2):
    if key not in doc.styles:
        s = doc.styles.add_style(key, WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = doc.styles["Normal"]
    else:
        s = doc.styles[key]
    s.font.name, s.font.size = FONT, Pt(size)
    s.font.bold, s.font.italic = bold, False
    s.font.color.rgb = RGBColor(0,0,0)
    f = s.paragraph_format
    f.space_before, f.space_after, f.line_spacing = Pt(before), Pt(after), leading
    f.keep_with_next, f.widow_control = keep, True
    props = s.element.get_or_add_pPr()
    for b in props.findall(qn("w:pBdr")):
        props.remove(b)
    r = s.element.get_or_add_rPr().find(qn("w:rFonts"))
    if r is not None:
        for a in list(r.attrib):
            if "theme" in a.lower():
                del r.attrib[a]
    return s


def hyperlink(p, text, url):
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    r = element(link, "r")
    props = element(r, "rPr")
    element(props, "color", val="173D5A")
    element(props, "u", val="single")
    element(r, "t").text = text
    p._p.append(link)


def foot(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    element(p.add_run()._r, "fldChar", fldCharType="begin")
    element(p.add_run()._r, "instrText").text = "PAGE"
    element(p.add_run()._r, "fldChar", fldCharType="separate")
    p.add_run("1")
    element(p.add_run()._r, "fldChar", fldCharType="end")


SUPPORT_SIZES = {"historical": [1.65,.69,.69,.69,.69,.76,.76,.77],
                 "interaction": [1.68,1.67,1.67,1.68],
                 "funds": [1.72,.80,.90,.84,.74,.82,.88],
                 "procurement": [1.76,.78,2.08,2.08],
                 "trace": [1.02,.68,.68,.64,.99,1.03,.8,.86]}


def add_table(doc, index, key, support=False):
    spec = EXHIBITS["tables"][key]
    caption = doc.add_paragraph(f'Table {index}. {spec["title"]}', "Exhibit title")
    caption.paragraph_format.page_break_before = not support
    widths = (SUPPORT_SIZES if support else SIZES)[key]
    if abs(sum(widths) - WIDTH) > 1e-6:
        raise ValueError("Check column widths")
    t = doc.add_table(rows=0, cols=len(widths))
    t.autofit = False
    props = t._tbl.tblPr
    borders = element(props, "tblBorders")
    for side in ("top", "bottom", "insideH"):
        element(borders, side, val="single", sz="5" if side != "insideH" else "4",
                color="626A70" if side != "insideH" else "D3D8DB")
    margins = element(props, "tblCellMar")
    for side in ("top", "bottom", "left", "right"):
        element(margins, side, w=35 if side in ("left","right") else 60, type="dxa")
    element(props, "tblCaption", val=spec["title"])
    element(props, "tblDescription", val=spec["note"])
    for k, width in enumerate(widths):
        t.columns[k].width = Inches(width)
    for i, values in enumerate([spec["header"]]+spec["rows"]):
        row = t.add_row()
        element(row._tr.get_or_add_trPr(), "cantSplit")
        if i == 0:
            element(row._tr.get_or_add_trPr(), "tblHeader")
        for j, (cell, v, w) in enumerate(zip(row.cells, values, widths, strict=True)):
            cell.width = Inches(w)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.style = "Table text"
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.RIGHT
            p.add_run(v).bold = not i
            if not i:
                element(cell._tc.get_or_add_tcPr(), "shd", fill="E9EDEF")
                p.paragraph_format.keep_with_next = True
    doc.add_paragraph(spec["note"], "Exhibit note")


def save(doc, dest, *, editorial=False):
    b = io.BytesIO()
    meta = doc.core_properties
    meta.title = TITLE
    meta.subject = "Editorial title page" if editorial else "Original article"
    meta.author, meta.last_modified_by, meta.comments = "", "", ""
    meta.keywords = KEYS.replace("|",",")
    meta.created = meta.modified = datetime(2026,12,28)
    doc.save(b)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(b) as src, zipfile.ZipFile(dest,"w") as out:
        for name in sorted(src.namelist()):
            content = src.read(name)
            if name.startswith("word/") and name.endswith(".xml"):
                node = etree.fromstring(content)
                for e in node.iter():
                    for a in list(e.attrib):
                        if "}rsid" in a:
                            del e.attrib[a]
                    if e.tag == qn("w:rsids"):
                        e.getparent().remove(e)
                content = etree.tostring(node, encoding="UTF-8", xml_declaration=True, standalone=True)
            excluded = (b"/users/", b"/volumes/", b"python-docx", b"file://", b"\\cite")
            if not editorial:
                excluded += (b"anderson", b"jacoba110", b"@gmail", b"paper-publication-readiness")
            if any(x in content.lower() for x in excluded):
                raise ValueError("Review metadata or source in "+name)
            zi = zipfile.ZipInfo(name, (2026,12,28,0,0,0))
            out.writestr(zi, content, compress_type=zipfile.ZIP_DEFLATED)


def supplement(dest):
    """The display equation has an equivalent linear text reading for assistive technology."""
    source = (PAPER/"sections/supplement-body.tex").read_text()
    doc = Document()
    page = doc.sections[0]
    page.page_width, page.page_height = Inches(8.5), Inches(11)
    page.top_margin = page.bottom_margin = Inches(.78)
    page.left_margin = page.right_margin = Inches((8.5-WIDTH)/2)
    page.footer_distance = Inches(.38)
    foot(page)
    new_style(doc, "Normal", 11.5, after=6, leading=1.23)
    new_style(doc, "Title", 16, True, after=6, keep=True, leading=1.18)
    new_style(doc, "Heading 1", 15, True, before=6, after=8, keep=True, leading=1.16)
    new_style(doc, "Exhibit title", 12, True, before=6, after=5, keep=True, leading=1.16)
    new_style(doc, "Exhibit note", 10.5, before=6, after=8, leading=1.15)
    new_style(doc, "Table text", 10.5, after=0, leading=1.12)
    doc.add_paragraph("Supporting information for "+TITLE, "Title")
    order = {k:"S"+str(i) for i,k in enumerate(SUPPORT_SIZES,1)}
    source = re.sub(r"~\\ref\{tab:(\w+)\}", lambda m: " "+order[m[1]], source)
    sections = 0
    for part in re.split(r"\n\s*\n", source.strip()):
        if part.startswith(r"\section*"):
            h = doc.add_heading(re.fullmatch(r"\\section\*\{(.*)\}",part)[1], 1)
            h.paragraph_format.page_break_before = bool(sections)
            sections += 1
            continue
        if part.startswith(r"\input"):
            name = re.fullmatch(r"\\input\{exhibits/(\w+)\}", part)[1]
            add_table(doc, order[name], name, support=True)
            continue
        if part.startswith("For arm "):
            if r"\frac{\sum_i y_{ij}}{\sum_i e_{ij}}" not in part or r"\frac{y_{ij}-\widehat p_j e_{ij}}{\sum_i e_{ij}/m}" not in part:
                raise ValueError("Update the equation description")
            doc.add_paragraph("For condition j and run i, let y(i,j) count events and e(i,j) count opportunities. "
                              "With m independent runs, p(j) is the sum of y(i,j) divided by the sum of e(i,j) over all runs. "
                              "The contribution u(i,j) equals the observed count minus p(j) times that run’s opportunities, "
                              "divided by the mean number of opportunities per run in condition j.")
            part = ("For a contrast with coefficients a(j), sum the products a(j) times p(j) across conditions. "
                    "For each run, sum a(j) times u(i,j) across the same conditions. The sample standard deviation of "
                    "these sums across runs divided by the square root of m gives the Monte Carlo standard error. "
                    "Intervals extend "+part.split("Intervals extend ")[1])
        part = normalize(part.replace(r"\leq ", " ≤ ").replace(r"\texttt", "")).replace("$","")
        if "\\" in part:
            raise ValueError("Unconverted supplement macro")
        doc.add_paragraph(part)
    save(doc, dest)
    copy = Document(dest)
    for table, key in zip(copy.tables, SUPPORT_SIZES, strict=True):
        spec = EXHIBITS["tables"][key]
        if [[c.text for c in row.cells] for row in table.rows] != [spec["header"]]+spec["rows"]:
            raise ValueError(key)
    if sections != 6:
        raise ValueError("Supporting information section count")


def editorial_page(dest):
    """Generate a template from the public author fields. Save private edits outside the build directory."""
    title = (PAPER/"regulation-governance-title-page.tex").read_text()
    running = re.search(r"\\textbf\{Running title\}\s+([^\n]+)", title)[1]
    byline = re.search(r"\\author\{(.+?)\\\\\\texttt\{([^}]+)\}\}", title)
    if TITLE not in title or not byline or len(running)>40:
        raise ValueError("Reconcile public editorial fields")
    name, institution, country = byline[1].split(r"\\")
    doc = Document()
    page = doc.sections[0]
    page.page_width, page.page_height = Inches(8.5), Inches(11)
    page.top_margin = page.bottom_margin = Inches(.8)
    page.left_margin = page.right_margin = Inches(.92)
    new_style(doc, "Normal", 12, after=6, leading=1.16)
    new_style(doc, "Title", 19, True, after=4, keep=True, leading=1.15)
    new_style(doc, "Heading 1", 14, True, before=9, after=3, keep=True, leading=1.15)
    doc.add_paragraph(TITLE, "Title")
    doc.add_paragraph("Regulation & Governance     Original article")
    doc.add_paragraph("Running title     "+running)
    doc.add_heading("Corresponding author", 1)
    doc.add_paragraph(f"{name}, {institution}, {country}")
    doc.add_paragraph(byline[2])
    doc.add_paragraph("[Postal address for correspondence]")
    doc.add_paragraph("[Telephone including country code]")
    doc.add_heading("Acknowledgments", 1)
    doc.add_paragraph("[Add acknowledgments or confirm none.]")
    for heading in ("Funding", "Conflict of Interest", "AI Use Disclosure"):
        doc.add_heading(heading, 1)
        text = title.split(r"\submissionsection{"+heading+"}")[1].strip().split("\n\n")[0]
        if "\\" in text or not text:
            raise ValueError(heading)
        doc.add_paragraph(text)
    save(doc, dest, editorial=True)


def main():
    dest = Path(sys.argv[1]) if len(sys.argv)>1 else DEST
    labels, refs = bibliography()
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.left_margin = section.right_margin = Inches((8.5-WIDTH)/2)
    section.top_margin, section.bottom_margin = Inches(.88), Inches(.88)
    section.footer_distance = Inches(.4)
    new_style(doc, "Normal", 12)
    new_style(doc, "Title", 18, True, after=6, keep=True, leading=1.25).paragraph_format.right_indent = Inches(.91)
    new_style(doc, "Heading 1", 14, True, 12, 2, True, 1.45)
    new_style(doc, "Heading 2", 12, True, 9, 1, True, 1.5)
    new_style(doc, "Exhibit title", 13, True, 0, 10, True, 1.45)
    new_style(doc, "Exhibit note", 11, False, 8, 0, False)
    new_style(doc, "Table text", 10, False, 0, 0, False)
    ref = new_style(doc, "Reference", 12, False, 0, 3)
    ref.paragraph_format.left_indent = Inches(.28)
    ref.paragraph_format.first_line_indent = Inches(-.28)
    foot(section)
    doc.add_paragraph(TITLE, "Title")
    doc.add_heading("Abstract", 1)
    doc.add_paragraph(ABSTRACT)
    p = doc.add_paragraph()
    p.add_run("Keywords  ").bold = True
    p.add_run(KEYS.replace(" | ", ", "))
    paragraphs = list(body(labels))
    begin = True
    for kind, text in paragraphs:
        if "\\" in text:
            raise ValueError("Unconverted macro: "+text[:50])
        if kind != "normal":
            h = doc.add_heading(text, 1 if kind=="section" else 2)
            if text in ("Introduction", "Data and Code Availability"):
                h.paragraph_format.page_break_before = True
            begin = True
        else:
            p = doc.add_paragraph()
            if not begin:
                p.paragraph_format.first_line_indent = Inches(.25)
            begin = False
            for i,part in enumerate(text.split("$")):
                r = p.add_run(part.replace("-", "−") if i%2 else part)
                if i%2 and re.search("[A-Za-z]", part):
                    r.italic = True
    doc.add_heading("References", 1)
    for items in refs.values():
        p = doc.add_paragraph(style="Reference")
        p.paragraph_format.keep_together = True
        for kind, part in items:
            if "\\" in part:
                raise ValueError("Unconverted reference macro: "+part)
            if kind == "doi":
                hyperlink(p, "https://doi.org/"+part, "https://doi.org/"+part)
            elif kind == "url":
                hyperlink(p, part, part)
            else:
                p.add_run(part).italic = kind=="emph"
    for i,k in enumerate(SIZES,1):
        add_table(doc,i,k)
    doc.add_heading("Figure legend",1).paragraph_format.page_break_before = True
    p = doc.add_paragraph()
    p.add_run("Figure 1. ").bold = True
    p.add_run(EXHIBITS["figure"]["caption"])
    doc.add_heading("Alternative text", 2)
    doc.add_paragraph(EXHIBITS["figure"]["alt"])
    save(doc,dest)
    editorial_page(dest.parent/"editorial/title-page-template.docx")
    supplement(dest.parent/"supplement.docx")
    result = Document(dest)
    if [p.text for p in result.paragraphs[4:4+len(paragraphs)]] != [re.sub(r"\$-", "−", text).replace("$","") for _,text in paragraphs]:
        raise ValueError("Text export drift")
    for table, key in zip(result.tables, SIZES, strict=True):
        spec = EXHIBITS["tables"][key]
        assert [[cell.text for cell in row.cells] for row in table.rows] == [spec["header"]]+spec["rows"]
    print(f"Verified {len(paragraphs)} text blocks, {len(labels)} references and {len(result.tables)} native tables.",
          hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
