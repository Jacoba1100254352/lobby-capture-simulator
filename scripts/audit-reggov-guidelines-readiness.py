#!/usr/bin/env python3
"""Audit locally verifiable Regulation & Governance submission guidelines."""

from __future__ import annotations

import csv
import re
import sys
import zipfile
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from paper_word_counts import abstract_and_keywords, rendered, record
from paper_release_metadata import (
    RELEASE_METADATA_FIELDS,
    metadata_summary_lines,
    release_metadata,
    with_release_metadata,
)


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
REPORTS = ROOT / "reports"
DIST = ROOT / "dist"

FINAL_HUMAN_READTHROUGH = REPORTS / "final-human-readthrough.md"
CITATION_CFF = ROOT / "CITATION.cff"
LOCAL_BASENAME = "strategic-channel-substitution-regulatory-capture"
LOCAL_TEX = PAPER / f"{LOCAL_BASENAME}.tex"
LOCAL_BBL = PAPER / f"{LOCAL_BASENAME}.bbl"
WILEY_TEX = PAPER / "regulation-governance-wiley.tex"
WILEY_PDF = PAPER / "regulation-governance-wiley.pdf"
SUPPLEMENT_TEX = PAPER / "supplement.tex"
SUPPLEMENT_PDF = PAPER / "supplement.pdf"
SUBMISSION_DECLARATIONS = PAPER / "sections" / "submission-declarations.tex"
SUBMISSION_ZIP = DIST / "lobby-capture-wiley-submission.zip"
BLINDED_REVIEW_ZIP = DIST / "lobby-capture-wiley-blinded-review.zip"
WILEY_FORM_CSV = REPORTS / "wiley-submission-form-readiness.csv"
BLINDED_REVIEW_CSV = REPORTS / "blinded-review-package-readiness.csv"

PREFERRED_MIN_WORDS = 8000
PREFERRED_MAX_WORDS = 10000
NORMAL_MAX_WORDS = 11000
RESEARCH_FORUM_MAX_WORDS = 6000
ABSTRACT_MAX_WORDS = 150
WORD_RANGE_LABEL = "preferred 8,000-10,000; normal upper limit 11,000"
REGGOV_AUTHOR_GUIDELINES_URL = "https://onlinelibrary.wiley.com/page/journal/17485991/homepage/forauthors.html"
WILEY_SUBMISSION_HELP_URL = "https://authors.wiley.com/help/submitting-your-manuscript.html"
WILEY_LATEX_URL = "https://authors.wiley.com/author-resources/Journal-Authors/Prepare/latex-template.html"
WILEY_AI_URL = "https://www.wiley.com/en-us/publish/article/ai-guidelines/"
WILEY_SUPPORTING_INFO_URL = (
    "https://authors.wiley.com/author-resources/Journal-Authors/Prepare/"
    "manuscript-preparation-guidelines.html/supporting-information.html"
)
SUPPORTING_INFO_MAX_BYTES = 10 * 1024 * 1024
VERSION_PATTERN = re.compile(r"^version:\s*[\"']?([^\"'\n]+)[\"']?\s*$", re.MULTILINE)
DATE_RELEASED_PATTERN = re.compile(r"^date-released:\s*[\"']?([^\"'\n]+)[\"']?\s*$", re.MULTILINE)


def main() -> int:
    metadata = release_metadata()
    rows = with_release_metadata(guideline_rows(), metadata)
    REPORTS.mkdir(parents=True, exist_ok=True)
    write_csv(REPORTS / "reggov-guidelines-readiness.csv", rows)
    (REPORTS / "reggov-guidelines-readiness.md").write_text(
        markdown(rows, metadata),
        encoding="utf-8",
    )
    print("Wrote reports/reggov-guidelines-readiness.csv")
    print("Wrote reports/reggov-guidelines-readiness.md")
    return 0


def guideline_rows() -> list[dict[str, str]]:
    local = read_text(LOCAL_TEX)
    wiley = read_text(WILEY_TEX)
    declarations = read_text(SUBMISSION_DECLARATIONS)
    package = inspect_package()
    names = set(package["names"])
    counts = rendered()
    record(counts)
    words = counts["regulation-governance-wiley-anonymous"]["inclusive"]
    supplement = counts["supplement-anonymous"]["inclusive"]
    figure_pdfs = sorted((PAPER / "figures").glob("Figure_*.pdf"))
    figure_svgs = sorted((PAPER / "figures").glob("Figure_*.svg"))
    figure_wrappers = sorted((PAPER / "figures").glob("*.tex"))
    tables = sorted((PAPER / "tables").glob("*.tex"))
    wiley_form_rows = read_gate_rows(WILEY_FORM_CSV)
    blinded_review_rows = read_gate_rows(BLINDED_REVIEW_CSV)
    live_author_page = live_author_page_refresh_state()
    # A check on the predecessor release cannot clear a new, unreleased article.
    if live_author_page["ready"] and (current_release_date() or date.min) < date(2026, 12, 28):
        live_author_page.update(ready=False, evidence="Recorded page check predates this article.",
                                nextAction="Check the current author instructions on the day of submission.")

    rows = [
        row(
            "journal-target-and-article-type",
            "ready" if journal_target_ready(local, wiley) else "blocked",
            journal_target_evidence(local, wiley),
            "Keep the Wiley wrapper targeted to Regulation & Governance as an original article.",
        ),
        row(
            "word-limit",
            "ready" if PREFERRED_MIN_WORDS <= words <= NORMAL_MAX_WORDS else "blocked",
            (
                f"inclusive rendered words={words}; separate supplement={supplement}; combined={words+supplement}; "
                f"preferred range={PREFERRED_MIN_WORDS}-{PREFERRED_MAX_WORDS}; "
                f"within preferred={yes_no(PREFERRED_MIN_WORDS <= words <= PREFERRED_MAX_WORDS)}; "
                f"normal upper limit={NORMAL_MAX_WORDS}; Research Forum limit={RESEARCH_FORUM_MAX_WORDS}"
            ),
            "Keep the manuscript in the preferred range when feasible and below the normal upper limit.",
        ),
        row(
            "abstract-and-keywords",
            "ready" if abstract_keywords_ready(local, wiley) else "blocked",
            abstract_keywords_evidence(local, wiley),
            "Retain extractable abstract and keyword metadata in both local and Wiley wrappers.",
        ),
        row(
            "title-page-metadata",
            "ready" if title_metadata_ready(local, wiley) else "blocked",
            title_metadata_evidence(local, wiley),
            "Keep author, affiliation, country, running title and email present in the editorial files.",
        ),
        row(
            "editorial-contact-and-declarations",
            "manual_required",
            "Postal address and telephone are private author fields. Acknowledgments, funding, conflicts and use of AI need author review.",
            "Confirm these items separately with the author for the version entering the portal.",
        ),
        row(
            "double-anonymized-review-package",
            "ready" if blinded_review_ready(blinded_review_rows) else "blocked",
            blinded_review_evidence(blinded_review_rows),
            "Keep the separate blinded review ZIP compiled, redacted, and paired with a separate title page.",
        ),
        row(
            "data-code-availability",
            "ready" if data_code_ready(declarations) else "blocked",
            data_code_evidence(declarations),
            "Maintain repository, release, license, private-credential, and source-snapshot details.",
        ),
        row(
            "ai-funding-conflict-disclosures",
            "ready" if disclosure_ready(declarations, wiley) else "blocked",
            disclosure_evidence(declarations, wiley),
            "Keep AI use, human responsibility, funding, and conflict statements in the manuscript.",
        ),
        row(
            "figures-and-tables",
            "ready" if figures_tables_ready(figure_pdfs, figure_svgs, figure_wrappers, tables, names) else "blocked",
            figures_tables_evidence(figure_pdfs, figure_svgs, figure_wrappers, tables, names),
            "Retain generated PDF graphics, reproducible SVG sources, LaTeX wrappers, and table files.",
        ),
        row(
            "supporting-information",
            "ready" if supporting_information_ready(names) else "blocked",
            supporting_information_evidence(names),
            "Keep supplement files, ODD model, scenario catalog, validation plan, source roadmap, and report data in the package.",
        ),
        row(
            "supporting-information-format-size",
            (
                "ready"
                if supporting_information_format_size_ready(names, package["sizes"])
                else "blocked"
            ),
            supporting_information_format_size_evidence(names, package["sizes"]),
            "Keep every supporting-information member clearly labeled and at or below Wiley's 10 MB per-file guidance.",
        ),
        row(
            "latex-submission-files",
            "ready" if latex_submission_ready(package, names, wiley_form_rows) else "blocked",
            latex_submission_evidence(package, names, wiley_form_rows),
            "Keep the ZIP, root .tex, compiled PDF, bibliography, class/style files, figures, tables, and package manifest together.",
        ),
        row(
            "live-reggov-author-page-refresh",
            "ready" if live_author_page["ready"] else "manual_required",
            live_author_page["evidence"],
            live_author_page["nextAction"],
        ),
    ]
    return rows


def live_author_page_refresh_state() -> dict[str, str | bool]:
    text = read_text(FINAL_HUMAN_READTHROUGH)
    current_release = current_release_tag()
    release_date = current_release_date()
    reviewed_release = field_value(text, "reviewed-release")
    checked_by = field_value(text, "author-guidelines-checked-by")
    checked_date = field_value(text, "author-guidelines-checked-date")
    parsed_checked_date = parse_iso_date(checked_date)
    date_current = bool(parsed_checked_date and (not release_date or parsed_checked_date >= release_date))
    url = field_value(text, "author-guidelines-url")
    superseding = field_value(text, "author-guidelines-superseding-instructions")
    superseding_normalized = superseding.strip().lower()
    no_superseding = superseding_normalized in {
        "none",
        "no",
        "none identified",
        "no superseding instructions",
    }
    ready = all(
        [
            reviewed_release == current_release,
            checked_by,
            date_current,
            url == REGGOV_AUTHOR_GUIDELINES_URL,
            no_superseding,
        ]
    )
    evidence = (
        f"official URL recorded={REGGOV_AUTHOR_GUIDELINES_URL}; "
        f"record URL={'matches' if url == REGGOV_AUTHOR_GUIDELINES_URL else 'missing/mismatch'}; "
        f"checked-by={'present' if checked_by else 'missing'}; "
        f"checked-date={checked_date_evidence(checked_date, parsed_checked_date, release_date)}; "
        f"reviewed-release={reviewed_release or 'missing'}; "
        f"expected-release={current_release or 'missing'}; "
        f"superseding-instructions={superseding_evidence(superseding, no_superseding)}"
    )
    return {
        "ready": ready,
        "evidence": evidence,
        "nextAction": (
            "Keep the recorded live author-page check with the final signoff."
            if ready
            else live_author_page_next_action(superseding)
        ),
    }


def superseding_evidence(value: str, no_superseding: bool) -> str:
    if no_superseding:
        return "none"
    stripped = " ".join(value.split())
    if not stripped:
        return "missing"
    if len(stripped) > 180:
        stripped = stripped[:177].rstrip() + "..."
    return f"not-cleared: {stripped}"


def live_author_page_next_action(superseding: str) -> str:
    if superseding.strip():
        return (
            "Complete the live journal author-page browser review and replace the recorded non-clearance "
            "reason with none only if no superseding instructions require package changes."
        )
    return (
        "Immediately before submission, open the live journal author page and record checker, date, URL, "
        "and superseding-instruction status in reports/final-human-readthrough.md."
    )


def journal_target_ready(local: str, wiley: str) -> bool:
    return all(
        [
            "When Redirecting Lobbying Changes the Apparent Success of Reform" in local,
            "When Redirecting Lobbying Changes the Apparent Success of Reform" in wiley,
            r"\journal{Regulation \& Governance}" in wiley,
            r"\articletype{ORIGINAL ARTICLE}" in wiley,
            "Target venue: Regulation & Governance" in wiley,
        ]
    )


def journal_target_evidence(local: str, wiley: str) -> str:
    checks = {
        "local title": "When Redirecting Lobbying Changes the Apparent Success of Reform" in local,
        "Wiley title": "When Redirecting Lobbying Changes the Apparent Success of Reform" in wiley,
        "journal metadata": r"\journal{Regulation \& Governance}" in wiley,
        "article type": r"\articletype{ORIGINAL ARTICLE}" in wiley,
        "target comment": "Target venue: Regulation & Governance" in wiley,
    }
    return evidence(checks)


def abstract_keywords_ready(local: str, wiley: str) -> bool:
    abstract_words = local_abstract_word_count(local)
    return all(
        [
            r"\begin{abstract}" in local,
            r"\end{abstract}" in local,
            r"\textbf{Keywords:}" in local,
            r"\abstract[ABSTRACT]" in wiley,
            r"\keywords{" in wiley,
            abstract_and_keywords(),
            abstract_words > 0,
            abstract_words <= ABSTRACT_MAX_WORDS,
        ]
    )


def abstract_keywords_evidence(local: str, wiley: str) -> str:
    abstract_words = local_abstract_word_count(local)
    checks = {
        "same abstract, five alphabetical keywords": abstract_and_keywords(),
        "local abstract": r"\begin{abstract}" in local and r"\end{abstract}" in local,
        "local keywords": r"\textbf{Keywords:}" in local,
        "Wiley abstract": r"\abstract[ABSTRACT]" in wiley,
        "Wiley keywords": r"\keywords{" in wiley,
        f"abstract words <= {ABSTRACT_MAX_WORDS}": 0 < abstract_words <= ABSTRACT_MAX_WORDS,
    }
    return evidence(checks) + f"; abstract words={abstract_words}"


def local_abstract_word_count(local: str) -> int:
    match = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", local, flags=re.S)
    return len(match.group(1).split()) if match else 0


def title_metadata_ready(local: str, wiley: str) -> bool:
    return title_running_head() and all(
        [
            r"\author{Jacob Anderson" in local,
            "Independent Researcher" in local,
            "United States" in local,
            "jacobdanderson@gmail.com" in local,
            r"\author[1]{Jacob Anderson}" in wiley,
            r"\address[1]" in wiley,
            r"\corres{" in wiley,
            "jacobdanderson@gmail.com" in wiley,
        ]
    )


def title_running_head() -> bool:
    page = read_text(PAPER / "regulation-governance-title-page.tex")
    title = re.search(r"\\textbf\{Running title\}\s+([^\n]+)", page)
    return bool(title and len(title[1].strip()) <= 40)


def title_metadata_evidence(local: str, wiley: str) -> str:
    checks = {
        "running title up to 40 characters": title_running_head(),
        "local author": r"\author{Jacob Anderson" in local,
        "local affiliation": "Independent Researcher" in local,
        "local country": "United States" in local,
        "local email": "jacobdanderson@gmail.com" in local,
        "Wiley author": r"\author[1]{Jacob Anderson}" in wiley,
        "Wiley address": r"\address[1]" in wiley,
        "Wiley correspondence": r"\corres{" in wiley and "jacobdanderson@gmail.com" in wiley,
    }
    return evidence(checks)


def data_code_ready(declarations: str) -> bool:
    required = [
        "Data and Code Availability",
        "https://github.com/Jacoba1100254352/lobby-capture-simulator",
        "paper-publication-readiness-",
        "MIT License",
        "Private credentials and raw API payload archives are intentionally excluded",
        r"\texttt{data/snapshots/}",
    ]
    return all(phrase in declarations for phrase in required)


def data_code_evidence(declarations: str) -> str:
    checks = {
        "statement": "Data and Code Availability" in declarations,
        "repository": "https://github.com/Jacoba1100254352/lobby-capture-simulator" in declarations,
        "release tag": "paper-publication-readiness-" in declarations,
        "license": "MIT License" in declarations,
        "credential/raw exclusion": "Private credentials and raw API payload archives are intentionally excluded" in declarations,
        "snapshot path": r"\texttt{data/snapshots/}" in declarations,
    }
    return evidence(checks)


def disclosure_ready(declarations: str, wiley: str) -> bool:
    required = [
        "AI Use Disclosure",
        "This assistance shaped the distinction",
        "The author is responsible for checking all sources, analyses and conclusions before submission",
        "The analysis scripts derive the tables and figure from the recorded runs",
        "Funding",
        "No external funding is reported",
        "Conflict of Interest",
        "No conflicts of interest have been reported",
    ]
    return all(phrase in declarations for phrase in required) and r"\fundingInfo{No external funding is reported.}" in wiley


def disclosure_evidence(declarations: str, wiley: str) -> str:
    checks = {
        "AI disclosure": "AI Use Disclosure" in declarations,
        "role in interpretation": "This assistance shaped the distinction" in declarations,
        "human responsibility": "The author is responsible for checking all sources, analyses and conclusions before submission" in declarations,
        "outcome provenance": "The analysis scripts derive the tables and figure from the recorded runs" in declarations,
        "funding statement": "No external funding is reported" in declarations,
        "Wiley funding metadata": r"\fundingInfo{No external funding is reported.}" in wiley,
        "conflict statement": "No conflicts of interest have been reported" in declarations,
    }
    return evidence(checks)


def figures_tables_ready(
    figure_pdfs: list[Path],
    figure_svgs: list[Path],
    figure_wrappers: list[Path],
    tables: list[Path],
    names: set[str],
) -> bool:
    article = {"figure", "isolation", "factorial", "sensitivity"}
    supplement = {"historical", "interaction", "funds", "procurement", "trace"}
    for source, expected in (("reggov-body", article), ("supplement-body", supplement)):
        used = set(re.findall(r"\\input\{exhibits/([^}]+)\}", read_text(PAPER / "sections" / (source+".tex"))))
        if used != expected or not all(f"exhibits/{item}.tex" in names for item in used):
            return False
    if not {"exhibits/Figure_1_reform_effects.pdf", "exhibits/Figure_1_reform_effects.svg",
            "exhibits/exhibits.json"} <= names:
        return False
    package_has_figures = any(name.startswith("figures/Figure_") and name.endswith(".pdf") for name in names)
    package_has_tables = any(name.startswith("tables/") and name.endswith(".tex") for name in names)
    return (
        len(figure_pdfs) >= 5
        and len(figure_svgs) >= 5
        and len(figure_wrappers) >= 5
        and len(tables) >= 10
        and package_has_figures
        and package_has_tables
    )


def figures_tables_evidence(
    figure_pdfs: list[Path],
    figure_svgs: list[Path],
    figure_wrappers: list[Path],
    tables: list[Path],
    names: set[str],
) -> str:
    package_pdf_figures = sum(1 for name in names if name.startswith("figures/Figure_") and name.endswith(".pdf"))
    package_tables = sum(1 for name in names if name.startswith("tables/") and name.endswith(".tex"))
    return (
        f"Article has 1 figure and 3 tables, supplement has 5 tables. Other diagnostics: PDF figures={len(figure_pdfs)}; SVG sources={len(figure_svgs)}; "
        f"figure wrappers={len(figure_wrappers)}; table files={len(tables)}; "
        f"ZIP PDF figures={package_pdf_figures}; ZIP table files={package_tables}"
    )


def supporting_information_ready(names: set[str]) -> bool:
    required = {
        "supplement.tex",
        "supplement.pdf",
        "supporting-information/ODD-model.md",
        "supporting-information/scenario-catalog.md",
        "supporting-information/validation-plan.md",
        "supporting-information/source-data-roadmap.md",
        "supporting-information/submission-readiness.md",
        "supporting-information/final-human-readthrough.md",
        "supporting-information/final-human-readthrough-audit.md",
        "supporting-information/final-readthrough-evidence.md",
        "supporting-information/first-wave-manual-adjudication-plan.md",
    }
    return all((ROOT / path).exists() for path in ["docs/odd-model.md", "docs/scenario-catalog.md", "docs/validation.md"]) and required <= names


def supporting_information_evidence(names: set[str]) -> str:
    required = [
        "supplement.tex",
        "supplement.pdf",
        "supporting-information/ODD-model.md",
        "supporting-information/scenario-catalog.md",
        "supporting-information/validation-plan.md",
        "supporting-information/source-data-roadmap.md",
        "supporting-information/submission-readiness.md",
        "supporting-information/final-human-readthrough.md",
        "supporting-information/final-human-readthrough-audit.md",
        "supporting-information/final-readthrough-evidence.md",
        "supporting-information/first-wave-manual-adjudication-plan.md",
    ]
    report_data = sum(1 for name in names if name.startswith("supporting-information/report-data/"))
    return (
        "; ".join(f"{name}={yes_no(name in names)}" for name in required)
        + f"; report-data files={report_data}"
    )


def supporting_information_members(names: set[str]) -> list[str]:
    members = [
        name
        for name in names
        if name.startswith("supporting-information/") or name in {"supplement.tex", "supplement.pdf"}
    ]
    return sorted(members)


def supporting_information_format_size_ready(names: set[str], sizes: dict[str, int]) -> bool:
    members = supporting_information_members(names)
    return bool(members) and not oversized_supporting_members(names, sizes) and not unlabeled_supporting_members(names)


def oversized_supporting_members(names: set[str], sizes: dict[str, int]) -> list[str]:
    return [
        name
        for name in supporting_information_members(names)
        if int(sizes.get(name, 0)) > SUPPORTING_INFO_MAX_BYTES
    ]


def unlabeled_supporting_members(names: set[str]) -> list[str]:
    unlabeled: list[str] = []
    for name in supporting_information_members(names):
        normalized = name.lower()
        basename = Path(name).name.lower()
        labeled = (
            normalized.startswith("supporting-information/")
            or basename.startswith("supplement")
            or "suppinfo" in basename
            or "_supp" in basename
            or "-supp" in basename
        )
        if not labeled:
            unlabeled.append(name)
    return unlabeled


def supporting_information_format_size_evidence(names: set[str], sizes: dict[str, int]) -> str:
    members = supporting_information_members(names)
    oversized = oversized_supporting_members(names, sizes)
    unlabeled = unlabeled_supporting_members(names)
    largest_status = "within-limit" if members and not oversized else "over-limit"
    return (
        f"supporting members={len(members)}; "
        f"largest={largest_status}; limit={SUPPORTING_INFO_MAX_BYTES}; "
        f"oversized={'; '.join(oversized) if oversized else 'none'}; "
        f"unlabeled={'; '.join(unlabeled) if unlabeled else 'none'}"
    )


def latex_submission_ready(
    package: dict[str, object],
    names: set[str],
    wiley_form_rows: dict[str, dict[str, str]],
) -> bool:
    required = {
        f"{LOCAL_BASENAME}.tex",
        f"{LOCAL_BASENAME}.pdf",
        "references.bib",
        "USG.cls",
        "lettersp.sty",
        "wileyNJD-Chicago.bst",
        "supporting-information/submission-package-manifest.json",
        "supporting-information/submission-package-manifest.md",
    }
    wiley_form_ready = all(
        wiley_form_rows.get(gate, {}).get("status") == "ready"
        for gate in [
            "submission-archive-present",
            "upload-size",
            "filename-length",
            "root-latex-and-pdf",
            "supporting-files",
            "unsupported-upload-formats",
            "data-and-ai-statements",
        ]
    )
    return (
        bool(package["exists"])
        and bool(package["readable"])
        and not bool(package["encrypted"])
        and required <= names
        and WILEY_PDF.exists()
        and SUPPLEMENT_PDF.exists()
        and wiley_form_ready
    )


def latex_submission_evidence(
    package: dict[str, object],
    names: set[str],
    wiley_form_rows: dict[str, dict[str, str]],
) -> str:
    required = [
        f"{LOCAL_BASENAME}.tex",
        f"{LOCAL_BASENAME}.pdf",
        "references.bib",
        "USG.cls",
        "lettersp.sty",
        "wileyNJD-Chicago.bst",
        "supporting-information/submission-package-manifest.json",
        "supporting-information/submission-package-manifest.md",
    ]
    ready_form_gates = sum(1 for row in wiley_form_rows.values() if row.get("status") == "ready")
    return (
        f"exists={yes_no(bool(package['exists']))}; readable={yes_no(bool(package['readable']))}; "
        f"encrypted={yes_no(bool(package['encrypted']))}; members={len(names)}; "
        + "; ".join(f"{name}={yes_no(name in names)}" for name in required)
        + f"; Wiley form ready gates={ready_form_gates}"
    )


def blinded_review_ready(rows: dict[str, dict[str, str]]) -> bool:
    required = {
        "package-present",
        "expected-files",
        "upload-surface",
        "source-redaction",
        "rendered-redaction",
        "separate-title-page",
        "manifest",
        "standalone-compile",
    }
    return BLINDED_REVIEW_ZIP.exists() and all(
        rows.get(gate, {}).get("status") == "ready" for gate in required
    )


def blinded_review_evidence(rows: dict[str, dict[str, str]]) -> str:
    required = [
        "package-present",
        "expected-files",
        "upload-surface",
        "source-redaction",
        "rendered-redaction",
        "separate-title-page",
        "manifest",
        "standalone-compile",
    ]
    ready = sum(1 for gate in required if rows.get(gate, {}).get("status") == "ready")
    blocked = [
        gate
        for gate in required
        if rows.get(gate, {}).get("status") not in {"ready"}
    ]
    return (
        f"zip exists={yes_no(BLINDED_REVIEW_ZIP.exists())}; "
        f"ready gates={ready}/{len(required)}; "
        f"blocked/missing gates={'; '.join(blocked) if blocked else 'none'}"
    )


def inspect_package() -> dict[str, object]:
    if not SUBMISSION_ZIP.exists():
        return {"exists": False, "readable": False, "encrypted": False, "names": [], "sizes": {}}
    try:
        with zipfile.ZipFile(SUBMISSION_ZIP) as archive:
            infos = [info for info in archive.infolist() if not info.is_dir()]
            encrypted = any(info.flag_bits & 0x1 for info in infos)
            return {
                "exists": True,
                "readable": True,
                "encrypted": encrypted,
                "names": [info.filename for info in infos],
                "sizes": {info.filename: int(info.file_size) for info in infos},
            }
    except (OSError, zipfile.BadZipFile):
        return {"exists": True, "readable": False, "encrypted": False, "names": [], "sizes": {}}


def read_gate_rows(path: Path) -> dict[str, dict[str, str]]:
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as source:
        return {row.get("gate", ""): row for row in csv.DictReader(source)}


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def field_value(text: str, field_name: str) -> str:
    match = re.search(
        rf"^[^\S\n]*{re.escape(field_name)}[^\S\n]*:[^\S\n]*(.*?)[^\S\n]*$",
        text,
        re.IGNORECASE | re.MULTILINE,
    )
    return match.group(1).strip() if match else ""


def current_release_tag() -> str:
    match = VERSION_PATTERN.search(read_text(CITATION_CFF))
    return match.group(1).strip() if match else ""


def current_release_date() -> date | None:
    match = DATE_RELEASED_PATTERN.search(read_text(CITATION_CFF))
    if not match:
        return None
    return parse_iso_date(match.group(1).strip())


def checked_date_evidence(value: str, parsed: date | None, release_date: date | None) -> str:
    release = release_date.isoformat() if release_date else "missing"
    if not value:
        return f"missing; release-date={release}"
    if not parsed:
        return f"invalid:{value}; release-date={release}"
    stale = bool(release_date and parsed < release_date)
    return f"{parsed.isoformat()}; release-date={release}; stale={'yes' if stale else 'no'}"


def parse_iso_date(value: str) -> date | None:
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def row(gate: str, status: str, evidence_text: str, next_action: str) -> dict[str, str]:
    return {
        "gate": gate,
        "status": status,
        "evidence": evidence_text,
        "nextAction": next_action,
    }


def evidence(checks: dict[str, bool]) -> str:
    return "; ".join(f"{name}={yes_no(ok)}" for name, ok in checks.items())


def yes_no(value: bool) -> str:
    return "yes" if value else "no"


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(
            target,
            fieldnames=[*RELEASE_METADATA_FIELDS, "gate", "status", "evidence", "nextAction"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def markdown(rows: list[dict[str, str]], metadata: dict[str, str]) -> str:
    ready = sum(1 for item in rows if item["status"] == "ready")
    manual = sum(1 for item in rows if item["status"] == "manual_required")
    blocked = sum(1 for item in rows if item["status"] == "blocked")
    if blocked:
        status = "blocked"
    elif manual:
        status = "ready_with_manual_live_check"
    else:
        status = "ready"
    lines = [
        "# Regulation & Governance Guideline Readiness",
        "",
        "This audit checks the locally verifiable Regulation & Governance and Wiley submission requirements for the generated manuscript bundle. It intentionally does not replace the final live journal author-page check.",
        "",
        "## Summary",
        "",
        *metadata_summary_lines(metadata),
        f"- Automated guideline status: `{status}`",
        f"- Ready gates: `{ready}`",
        f"- Manual-required gates: `{manual}`",
        f"- Blocked gates: `{blocked}`",
        f"- Preferred word range checked: `{WORD_RANGE_LABEL}` words including abstract, references, endnotes, tables, and figures",
        f"- Research Forum word limit noted: `{RESEARCH_FORUM_MAX_WORDS}` words",
        f"- Abstract limit checked: `{ABSTRACT_MAX_WORDS}` words",
        "- Manuscript declarations checked: Data and Code Availability; AI Use Disclosure; funding; conflict of interest",
        "- Supporting-information checks include Wiley's clear-labeling and 10 MB per-file guidance",
        "",
        "## Source Notes",
        "",
        f"- Official Regulation & Governance author page: {REGGOV_AUTHOR_GUIDELINES_URL}",
        f"- Wiley submission help: {WILEY_SUBMISSION_HELP_URL}",
        f"- Wiley LaTeX template guidance: {WILEY_LATEX_URL}",
        f"- Wiley AI guidelines: {WILEY_AI_URL}",
        f"- Wiley supporting-information guidance: {WILEY_SUPPORTING_INFO_URL}",
        "",
        "The live Regulation & Governance author page records free-format first submission, double-anonymized review, at least three suggested reviewers, expected data sharing, LaTeX/PDF/source upload rules, and separate figure/supporting-information expectations. It should still be opened immediately before final submission because journal-specific instructions can change.",
        "",
        "## Gate Matrix",
        "",
        "| Gate | Status | Evidence | Next action |",
        "| --- | --- | --- | --- |",
    ]
    for item in rows:
        lines.append(
            "| {gate} | {status} | {evidence} | {nextAction} |".format(
                gate=md(item["gate"]),
                status=md(item["status"]),
                evidence=md(item["evidence"]),
                nextAction=md(item["nextAction"]),
            )
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "A `ready` guideline status means the repository satisfies the checked Regulation & Governance/Wiley format surface for this release, including the recorded live author-page refresh. It does not mean the journal submission is complete: DOI archiving and human final read-through remain separate final-submission controls, and the live author page should still be checked again immediately before submission.",
            "",
        ]
    )
    return "\n".join(lines)


def md(value: str) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


if __name__ == "__main__":
    raise SystemExit(main())
