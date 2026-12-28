#!/usr/bin/env python3
"""Write a no-network readiness plan for the procurement source refresh.

This report is operational evidence, not empirical evidence. It exists so a
    future SAM/FPDS or public bulk-transaction refresh can be run deliberately
    without promoting partial payloads or confusing public transaction-history
    coverage with calibrated procurement-modification claims.
"""

from __future__ import annotations

import argparse
import csv
from datetime import date, datetime, timezone
import os
import re
from pathlib import Path


ROOT = Path(".")
REPORTS = ROOT / "reports"
SNAPSHOT = ROOT / "data" / "snapshots" / "2024-env"
ENV_EXAMPLE = ROOT / ".env.example"

LIVE_STATUS = SNAPSHOT / "live-run-status.csv"
SOURCE_CAPABILITY = REPORTS / "source-capability-audit.csv"
PROCUREMENT_DENOMINATOR = REPORTS / "procurement-denominator-audit.csv"
CALIBRATION_QUEUE = REPORTS / "calibration-queue.csv"

REQUIRED_ENV_VARS = [
    "SAM_API_KEY",
    "SAM_CONTRACT_AWARDS_SOURCE_NATIVE",
    "SAM_CONTRACT_AWARDS_LIVE_CSV",
    "SAM_CONTRACT_AWARDS_LIVE_URL",
    "SAM_CONTRACT_AWARDS_EXPORT_MIN_ROWS",
    "SAM_CONTRACT_AWARDS_EXPORT_MIN_AWARDS",
    "SAM_CONTRACT_AWARDS_EXPORT_MIN_AGENCIES",
    "SAM_CONTRACT_AWARDS_EXPORT_MIN_DATE_SPAN_DAYS",
    "SAM_CONTRACT_AWARDS_EXPORT_MIN_PIID_SHARE",
    "SAM_CONTRACT_AWARDS_EXPORT_MIN_UEI_SHARE",
    "SAM_CONTRACT_AWARDS_EXPORT_MIN_ACTION_DATE_SHARE",
    "SAM_CONTRACT_AWARDS_EXPORT_MIN_COMPETITION_SHARE",
    "SAM_CONTRACT_AWARDS_ALLOW_DIAGNOSTIC_PROMOTION",
    "SAM_CONTRACT_AWARDS_EXTRACT_MODE",
    "SAM_CONTRACT_AWARDS_EXTRACT_FORMAT",
    "SAM_CONTRACT_AWARDS_EXTRACT_EMAIL_ID",
    "SAM_CONTRACT_AWARDS_EXTRACT_POLL_ATTEMPTS",
    "SAM_CONTRACT_AWARDS_EXTRACT_POLL_SECONDS",
    "SAM_CONTRACT_AWARDS_OFFSET_STARTS",
    "SAM_CONTRACT_AWARDS_DEPARTMENT_CODES",
    "SAM_CONTRACT_AWARDS_PIID_SUBTIER_CODES",
    "SAM_CONTRACT_AWARDS_FETCH_RETRIES",
    "SAM_CONTRACT_AWARDS_FETCH_TIMEOUT_SECONDS",
    "SAM_CONTRACT_AWARDS_FETCH_HARD_TIMEOUT_SECONDS",
    "SAM_CONTRACT_AWARDS_PREFLIGHT_AGENCY",
    "SAM_CONTRACT_AWARDS_PREFLIGHT_PAGE_SIZE",
    "SAM_CONTRACT_AWARDS_PREFLIGHT_RETRIES",
    "SAM_CONTRACT_AWARDS_PREFLIGHT_TIMEOUT_SECONDS",
    "SAM_CONTRACT_AWARDS_PREFLIGHT_HARD_TIMEOUT_SECONDS",
    "SAM_CONTRACT_AWARDS_PREFLIGHT_EXTRACT_MODE",
    "USASPENDING_PROCUREMENT_NATIONAL_ACTIONS_SOURCE_NATIVE",
    "USASPENDING_PROCUREMENT_NATIONAL_ACTIONS_PERIOD_BUCKETS",
    "USASPENDING_PROCUREMENT_NATIONAL_ACTIONS_TRANSACTION_PAGE_SIZE",
    "USASPENDING_PROCUREMENT_NATIONAL_ACTIONS_TRANSACTION_MAX_PAGES",
    "USASPENDING_PROCUREMENT_NATIONAL_ACTIONS_TRANSACTION_SORT_SPECS",
    "USASPENDING_TRANSACTION_DOWNLOAD_FISCAL_YEAR",
    "USASPENDING_TRANSACTION_DOWNLOAD_AGENCIES",
    "USASPENDING_TRANSACTION_DOWNLOAD_MAX_ROWS",
    "USASPENDING_TRANSACTION_DOWNLOAD_POLL_ATTEMPTS",
    "USASPENDING_TRANSACTION_DOWNLOAD_POLL_SECONDS",
    "SOURCE_FETCH_CURL_FALLBACK",
]

QUOTA_UNTIL_RE = re.compile(r"quota blocked until\s*([^;,\n]+UTC)", re.IGNORECASE)
NEXT_ACCESS_RE = re.compile(
    r'"nextAccessTime"\s*:\s*"([^"]+)"|nextAccessTime=([^;,\n]+UTC)',
    re.IGNORECASE,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=REPORTS)
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    parser.add_argument("--env-example", type=Path, default=ENV_EXAMPLE)
    args = parser.parse_args()

    args.reports.mkdir(parents=True, exist_ok=True)
    rows = readiness_rows(args.reports, args.snapshot, args.env_example)
    write_csv(args.reports / "procurement-refresh-readiness.csv", rows)
    write_markdown(args.reports / "procurement-refresh-readiness.md", rows)
    print(f"Wrote {args.reports / 'procurement-refresh-readiness.csv'}")
    print(f"Wrote {args.reports / 'procurement-refresh-readiness.md'}")
    return 0


def readiness_rows(reports: Path, snapshot: Path, env_example: Path) -> list[dict[str, str]]:
    statuses = read_keyed_csv(snapshot / LIVE_STATUS.name, "source")
    capabilities = read_keyed_csv(reports / SOURCE_CAPABILITY.name, "capability")
    denominators = read_keyed_csv(reports / PROCUREMENT_DENOMINATOR.name, "source")
    queue = read_csv(reports / CALIBRATION_QUEUE.name)

    sam_status = statuses.get("sam-contract-awards", {})
    sam_capability = capabilities.get("sam-contract-awards-action-history", {})
    usa_action = denominators.get("usaspending-procurement-actions", {})
    usa_national_action = denominators.get("usaspending-procurement-national-actions", {})
    usa_bulk = denominators.get("usaspending-procurement-bulk-summary", {})
    sam_denominator = denominators.get("sam-contract-awards", {})
    p1_procurement = [
        row for row in queue
        if row.get("priority") == "P1" and row.get("metric", "").startswith("procurement")
    ]

    env_vars = documented_env_vars(env_example)
    missing_env = [name for name in REQUIRED_ENV_VARS if name not in env_vars]
    sam_rows = int_value(sam_capability.get("snapshotRows") or sam_denominator.get("rows"))
    usa_rows = int_value(usa_action.get("rows"))
    usa_national_rows = int_value(usa_national_action.get("rows"))
    quota_reset = next_access_time(sam_status.get("notes", "") or sam_capability.get("snapshotPlan", ""))
    sam_panel_status = representative_sam_status(sam_denominator)
    sam_panel_evidence = representative_sam_evidence(sam_denominator, sam_rows)
    usa_bulk_rows = int_value(usa_bulk.get("rows"))
    bulk_route_configured = all(name in env_vars for name in (
        "USASPENDING_TRANSACTION_DOWNLOAD_FISCAL_YEAR",
        "USASPENDING_TRANSACTION_DOWNLOAD_AGENCIES",
        "USASPENDING_TRANSACTION_DOWNLOAD_MAX_ROWS",
        "USASPENDING_TRANSACTION_DOWNLOAD_POLL_ATTEMPTS",
        "USASPENDING_TRANSACTION_DOWNLOAD_POLL_SECONDS",
    ))

    rows = [
        {
            "item": "provenance",
            "status": "informational",
            "evidence": generated_at(),
            "nextAction": "Regenerate this report with make procurement-refresh-readiness after source-status changes.",
        },
        {
            "item": "sam-control-variables",
            "status": "ready" if not missing_env else "missing",
            "evidence": (
                "All SAM_CONTRACT_AWARDS controls documented in .env.example"
                if not missing_env else f"Missing from .env.example: {', '.join(missing_env)}"
            ),
            "nextAction": (
                "Fill real values in .env only; do not commit private keys or raw payload archives."
            ),
        },
        {
            "item": "sam-live-status",
            "status": sam_status.get("status") or sam_capability.get("snapshotStatus") or "missing",
            "evidence": report_status_note(
                sam_status.get("notes") or sam_capability.get("snapshotPlan") or "No SAM Contract Awards row is recorded in live-run-status.csv."
            ),
            "nextAction": sam_live_next_action(
                sam_status.get("status") or sam_capability.get("snapshotStatus") or "missing",
                quota_reset,
            ),
        },
        {
            "item": "representative-sam-fpds-action-history",
            "status": sam_panel_status,
            "evidence": sam_panel_evidence,
            "nextAction": (
                "Use SAM/FPDS action-history exports to crosswalk USAspending modification coding and add exclusions, offer counts, protests, and firewall overlays before clearing procurement modification capture."
                if sam_panel_status != "ready" else
                "Compare SAM modification, concentration, and denominator moments against the archived USAspending bulk summary."
            ),
        },
        {
            "item": "national-usaspending-concentration-panel",
            "status": "ready" if usa_national_rows > 0 else "missing",
            "evidence": (
                f"National-volume USAspending action rows for concentration diagnostics: {usa_national_rows}"
            ),
            "nextAction": (
                "Keep this panel as a fallback concentration diagnostic; prefer the archived bulk summary when present."
            ),
        },
        {
            "item": "bounded-usaspending-fallback",
            "status": "ready" if usa_rows > 0 else "missing",
            "evidence": (
                f"USAspending action rows remain available as bounded diagnostics: {usa_rows}"
            ),
            "nextAction": (
                "Keep this fallback for schema checks and directional diagnostics, but do not treat it as volume-representative calibration."
            ),
        },
        {
            "item": "usaspending-bulk-transaction-strata",
            "status": "ready" if usa_bulk_rows > 0 else ("configured" if bulk_route_configured else "missing"),
            "evidence": (
                f"Archived USAspending bulk summary rows: {usa_bulk_rows}; agencies: {int_value(usa_bulk.get('agencyCount'))}; promotion readiness: {usa_bulk.get('promotionReadiness', 'not-active')}"
                if usa_bulk_rows > 0 else
                "No-key USAspending download/count and download/transactions controls are documented for public transaction-history strata."
            ),
            "nextAction": (
                "Use the archived summary as the public transaction-history denominator; rerun the bulk download only when refreshing or expanding the archive."
                if usa_bulk_rows > 0 else
                "Run make usaspending-transaction-download-strata to audit row-limit-safe strata; use --download only when intentionally archiving normalized transaction rows."
            ),
        },
        {
            "item": "p1-procurement-calibration-actions",
            "status": "blocked" if p1_procurement else "clear",
            "evidence": f"P1 procurement source-gap actions: {len(p1_procurement)}",
            "nextAction": (
                "; ".join(row.get("recommendedAction", "") for row in p1_procurement)
                if p1_procurement else
                "No P1 procurement source-gap actions remain; next procurement work is SAM/FPDS coding reconciliation, protest/exclusion/firewall overlays, and independent causal calibration."
            ),
        },
        {
            "item": "manual-export-path",
            "status": "ready" if {"SAM_CONTRACT_AWARDS_LIVE_CSV", "SAM_CONTRACT_AWARDS_LIVE_URL"}.issubset(env_vars) else "missing",
            "evidence": (
                "SAM_CONTRACT_AWARDS_LIVE_CSV/SAM_CONTRACT_AWARDS_LIVE_URL can normalize a downloaded Contract Awards CSV/JSON/ZIP export"
                if {"SAM_CONTRACT_AWARDS_LIVE_CSV", "SAM_CONTRACT_AWARDS_LIVE_URL"}.issubset(env_vars)
                else "Manual SAM Contract Awards export variables are not both documented in .env.example"
            ),
            "nextAction": (
                "Use this path when SAM API quota or extract polling blocks a representative export; run make sam-procurement-refresh so candidate status is enforced before snapshot promotion."
            ),
        },
        {
            "item": "manual-export-audit",
            "status": "ready" if all(name in env_vars for name in (
                "SAM_CONTRACT_AWARDS_EXPORT_MIN_ROWS",
                "SAM_CONTRACT_AWARDS_EXPORT_MIN_AWARDS",
                "SAM_CONTRACT_AWARDS_EXPORT_MIN_AGENCIES",
                "SAM_CONTRACT_AWARDS_EXPORT_MIN_DATE_SPAN_DAYS",
                "SAM_CONTRACT_AWARDS_EXPORT_MIN_PIID_SHARE",
                "SAM_CONTRACT_AWARDS_EXPORT_MIN_UEI_SHARE",
                "SAM_CONTRACT_AWARDS_EXPORT_MIN_ACTION_DATE_SHARE",
                "SAM_CONTRACT_AWARDS_EXPORT_MIN_COMPETITION_SHARE",
            )) else "missing",
            "evidence": (
                "Downloaded SAM export promotion thresholds are documented for row count, award breadth, agency breadth, date span, PIID/UEI coverage, action-date coverage, and competition-field coverage."
            ),
            "nextAction": (
                "Treat a candidate audit as a pre-promotion screen only; claim clearance still requires snapshot regeneration, validation, and paper-artifacts-check."
            ),
        },
        {
            "item": "extract-mode-path",
            "status": "ready",
            "evidence": (
                "SAM_CONTRACT_AWARDS_EXTRACT_MODE=1 supports asynchronous JSON/CSV extract downloads; "
                "SAM_CONTRACT_AWARDS_EXTRACT_EMAIL_ID=Yes supplies the SAM.gov-required emailId parameter."
            ),
            "nextAction": (
                "Use extract mode for the next representative keyed refresh after make sam-contract-awards-preflight reports ok and quota is available."
            ),
        },
        {
            "item": "offset-strata-path",
            "status": "ready",
            "evidence": (
                "SAM_CONTRACT_AWARDS_OFFSET_STARTS supports non-adjacent synchronous page-index strata."
            ),
            "nextAction": (
                "Use department-code or PIID-subtier filters plus non-adjacent offsets only for bounded samples or diagnostics."
            ),
        },
        {
            "item": "partial-payload-policy",
            "status": "ready",
            "evidence": (
                "The live runner classifies SAM quota failures and falls back to USAspending action rows."
            ),
            "nextAction": (
                "Do not promote partial SAM payloads, timeout logs, or diagnostic exports; archive rows only after a completed candidate source run and rerun paper-artifacts-check."
            ),
        },
        {
            "item": "claim-boundary",
            "status": "bounded",
            "evidence": (
                "Procurement benchmarks are denominator-mapped against the archived USAspending bulk diagnostics; calibrated policy-simulation claims remain outside scope until causal calibration and SAM/FPDS action-history coding are reconciled."
            ),
            "nextAction": (
                "Keep the manuscript framed as a mechanism-model article with bounded empirical bridges."
            ),
        },
    ]
    return rows


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def read_keyed_csv(path: Path, key: str) -> dict[str, dict[str, str]]:
    return {row.get(key, ""): row for row in read_csv(path) if row.get(key, "")}


def documented_env_vars(path: Path) -> set[str]:
    if not path.exists():
        return set()
    names: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        names.add(stripped.split("=", 1)[0].strip())
    return names


def next_access_time(notes: str) -> str:
    quota_match = QUOTA_UNTIL_RE.search(notes)
    if quota_match:
        return quota_match.group(1).strip()
    match = NEXT_ACCESS_RE.search(notes)
    if not match:
        return ""
    return next(group.strip() for group in match.groups() if group)


def report_status_note(note: str) -> str:
    return QUOTA_UNTIL_RE.sub(
        lambda match: f"quota response recorded reset time {match.group(1).strip()}",
        note,
        count=1,
    )


def sam_live_next_action(status: str, quota_reset: str) -> str:
    if status == "quota_blocked" and quota_reset:
        reset = sam_quota_reset_state(quota_reset)
        if reset["state"] == "elapsed":
            return (
                f"The recorded SAM.gov reset time ({quota_reset}) has elapsed; rerun "
                "make sam-contract-awards-preflight or make sam-procurement-refresh now, "
                "or configure a fresh downloaded SAM export before trying to promote SAM/FPDS rows."
            )
        if reset["state"] == "same_day":
            return (
                f"Confirm the recorded SAM.gov reset time ({quota_reset}) has passed, then rerun "
                "make sam-contract-awards-preflight or make sam-procurement-refresh, or configure "
                "a fresh downloaded SAM export before trying to promote SAM/FPDS rows."
            )
        if reset["state"] == "future":
            return (
                f"Wait until the recorded SAM.gov reset time ({quota_reset}), or configure a fresh "
                "downloaded SAM export before trying to promote SAM/FPDS rows."
            )
        return (
            f"Respect the recorded SAM.gov reset time ({quota_reset}); rerun "
            "make sam-contract-awards-preflight before any keyed refresh, or configure a fresh "
            "downloaded SAM export before trying to promote SAM/FPDS rows."
        )
    if status == "quota_blocked":
        return (
            "Resolve the current SAM.gov quota response with a fresh preflight or use "
            "SAM_CONTRACT_AWARDS_LIVE_CSV/SAM_CONTRACT_AWARDS_LIVE_URL for a downloaded export "
            "before trying to promote SAM/FPDS rows."
        )
    if status == "ok":
        return "Keep the promoted SAM/FPDS snapshot rows synchronized with paper-artifacts-check after any source refresh."
    return (
        "Use SAM_CONTRACT_AWARDS_LIVE_CSV/SAM_CONTRACT_AWARDS_LIVE_URL for a downloaded export, "
        "or run make sam-contract-awards-preflight immediately before a keyed API snapshot."
    )


def int_value(value: object) -> int:
    try:
        return int(float(str(value or "0").replace(",", "")))
    except ValueError:
        return 0


def float_value(row: dict[str, str], key: str) -> float:
    try:
        return float(str(row.get(key, "0") or "0").replace(",", ""))
    except ValueError:
        return 0.0


def representative_sam_status(row: dict[str, str]) -> str:
    readiness = row.get("promotionReadiness", "")
    if readiness == "candidate":
        return "ready"
    if readiness == "diagnostic":
        return "warning"
    return "blocked"


def representative_sam_evidence(row: dict[str, str], fallback_rows: int) -> str:
    rows = int_value(row.get("rows") or fallback_rows)
    if not row:
        return f"SAM/FPDS action-history rows in frozen snapshot: {rows}; promotion readiness: blocked"
    return (
        f"SAM/FPDS action-history rows in frozen snapshot: {rows}; "
        f"promotion readiness: {row.get('promotionReadiness', 'blocked')}; "
        f"distinct awards: {int_value(row.get('distinctAwardCount'))}; "
        f"agencies: {int_value(row.get('agencyCount'))}; "
        f"date span: {int_value(row.get('dateSpanDays'))} days; "
        f"PIID coverage: {float_value(row, 'knownPiidShare'):.4f}; "
        f"action-date coverage: {float_value(row, 'actionDateShare'):.4f}"
    )


def generated_at() -> str:
    return os.environ.get("LOBBY_CAPTURE_REPORT_TIMESTAMP", "tracked-artifact-build")


def sam_quota_reset_state(next_access: str) -> dict[str, str]:
    if not next_access.strip():
        return {"state": "unknown", "parsed": ""}
    parsed = parse_sam_quota_reset(next_access)
    if parsed is None:
        return {"state": "unparseable", "parsed": ""}
    finalization_date = external_finalization_date()
    if parsed.date() < finalization_date:
        state = "elapsed"
    elif parsed.date() == finalization_date:
        state = "same_day"
    else:
        state = "future"
    return {"state": state, "parsed": parsed.isoformat().replace("+00:00", "Z")}


def parse_sam_quota_reset(value: str) -> datetime | None:
    value = value.strip()
    if not value:
        return None
    if value.endswith(" UTC"):
        value = value[:-4].strip()
    try:
        parsed = datetime.strptime(value, "%Y-%b-%d %H:%M:%S%z")
    except ValueError:
        return parse_time(value)
    return parsed.astimezone(timezone.utc)


def parse_time(value: str) -> datetime | None:
    value = value.strip()
    if not value:
        return None
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def parse_date(value: str) -> date | None:
    try:
        return datetime.fromisoformat(value.strip()).date()
    except ValueError:
        return None


def external_finalization_date() -> date:
    configured = os.environ.get("LOBBY_CAPTURE_EXTERNAL_FINALIZATION_DATE", "").strip()
    if configured:
        parsed = parse_date(configured)
        if parsed:
            return parsed
    return datetime.now(timezone.utc).date()


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fields = ["item", "status", "evidence", "nextAction"]
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(path: Path, rows: list[dict[str, str]]) -> None:
    by_item = {row["item"]: row for row in rows}
    claim_boundary = by_item["claim-boundary"]
    p1 = by_item["p1-procurement-calibration-actions"]
    sam_status = by_item["sam-live-status"]
    sam_rows = by_item["representative-sam-fpds-action-history"]
    lines = [
        "# Procurement Refresh Readiness",
        "",
        (
            "This no-network preflight describes how to refresh the procurement bridge without "
            "spending quota during ordinary paper builds. It is an operational guardrail, not "
            "a source moment or empirical validation result."
        ),
        "",
        "## Publication Boundary",
        "",
        f"- {claim_boundary['evidence']}",
        f"- Representative SAM/FPDS action-history status: `{sam_rows['status']}` ({sam_rows['evidence']}).",
        f"- P1 procurement source-gap status: `{p1['status']}` ({p1['evidence']}).",
        f"- Next procurement evidence: {p1['nextAction']}",
        "",
        "## SAM status in the frozen calibration snapshot",
        "",
        "The status below records the original acquisition attempt. The separate 28 December 2026 "
        "EPA reconciliation in `data/replication/epa/README.md` covers all 13,381 public FY2024 "
        "actions in both systems for that agency. It carries no calibration weight and does not "
        "establish coverage across the twelve agencies or historical vendor exclusions.",
        "",
        f"- Status: `{sam_status['status']}`.",
        f"- Evidence: {sam_status['evidence']}",
        f"- Next action: {sam_status['nextAction']}",
        "",
        "## Refresh Modes",
        "",
        (
            "Run a mode-matched SAM.gov preflight immediately before keyed API modes: "
            "`make sam-contract-awards-preflight-extract` before asynchronous extract mode, "
            "`make sam-contract-awards-preflight-offset` before synchronous offset mode, or "
            "`make sam-contract-awards-preflight` for the default synchronous access check. "
            "The preflight makes a one-row redacted Contract Awards request and writes ignored "
            "operational reports under `reports/sam-contract-awards-preflight.*`. Manual export "
            "normalization does not spend SAM API quota."
        ),
        "",
        (
            "1. Manual representative export: set `SAM_CONTRACT_AWARDS_LIVE_CSV` or "
            "`SAM_CONTRACT_AWARDS_LIVE_URL` to a downloaded SAM.gov Contract Awards "
            "CSV/JSON/ZIP export, then run `make sam-contract-awards-export-audit`. "
            "SAM.gov emailed async-extract links with `api_key=REPLACE_WITH_API_KEY` "
            "should be recorded with `make sam-contract-awards-record-export-link < sam-email.txt` "
            "or `python3 scripts/record-sam-export-link.py --url ...`; the helper writes "
            "expiration metadata, records whether timing came from an email `Date` header, "
            "an explicit timestamp, or an intentional `--assume-fresh` body-only fallback, clears stale "
            "`SAM_CONTRACT_AWARDS_LIVE_CSV` overrides, and keeps the private key in "
            "`SAM_API_KEY`. Body-only pasted emails with no `Date:` header fail closed unless "
            "recorded through `make sam-contract-awards-record-fresh-link` or `--assume-fresh`; "
            "if the helper reports `timeSource=recorded_at_fallback`, "
            "treat the link as usable only when the email was just generated; otherwise "
            "request a fresh export email. The local `SAM_API_KEY` is "
            "substituted at runtime and redacted from diagnostics. "
            "If SAM.gov returns a quota or token-download failure, the audit still writes "
            "redacted `reports/sam-contract-awards-export-audit.*` files with the HTTP "
            "status and any `nextAccessTime`, but it does not promote rows. "
            "Only after the audit reports `candidate` should the export be promoted. The "
            "`make sam-procurement-refresh` wrapper enforces that fail-closed rule before "
            "running `scripts/run-2024-env-live-snapshot.sh`; diagnostic exports require "
            "the explicit `--allow-diagnostic-export` flag or "
            "`SAM_CONTRACT_AWARDS_ALLOW_DIAGNOSTIC_PROMOTION=1`. This path bypasses API "
            "quota during normalization while still writing `data/raw/sam-contract-awards.csv` "
            "into the standard procurement action schema."
        ),
        (
            "2. Preferred keyed API run: set `SAM_CONTRACT_AWARDS_SOURCE_NATIVE=1`, "
            "`SAM_CONTRACT_AWARDS_EXTRACT_MODE=1`, `SAM_CONTRACT_AWARDS_EXTRACT_FORMAT=json`, "
            "`SAM_CONTRACT_AWARDS_EXTRACT_EMAIL_ID=Yes`, and `SAM_API_KEY`, then run "
            "`scripts/run-2024-env-live-snapshot.sh` after quota/access is available."
        ),
        (
            "3. Bounded diagnostic run: set `SAM_CONTRACT_AWARDS_SOURCE_NATIVE=1`, "
            "`SAM_CONTRACT_AWARDS_OFFSET_STARTS`, and either department-code or "
            "PIID-subtier filters, then compare the resulting rows against the archived "
            "USAspending bulk summary and the smaller fallback action panel."
        ),
        (
            "4. No-key USAspending bulk transaction route: run "
            "`make usaspending-transaction-download-strata` to audit row-limit-safe "
            "download/count strata, then rerun "
            "`python3 scripts/audit-usaspending-transaction-download-strata.py --download` "
            "only when intentionally archiving normalized transaction rows. When the compact "
            "summary is present in the frozen snapshot, use it as a public transaction-history "
            "denominator while preserving the calibrated-claim boundary until USAspending "
            "modification coding is crosswalked against SAM/FPDS definitions and causal "
            "calibration targets are available."
        ),
        (
            "5. Fallback path: keep the bounded USAspending transaction/action panel as a "
            "schema and directional diagnostic if SAM is unavailable, quota-blocked, or "
            "returns no rows."
        ),
        "",
        "## Safety Rules",
        "",
        "- Respect SAM.gov 429 `nextAccessTime` values before rerunning quota-limited refreshes.",
        "- Keep `SOURCE_FETCH_CURL_FALLBACK=1` enabled when SAM responds to curl but hangs under urllib.",
        "- Do not promote partial SAM payloads, timeout logs, or diagnostic exports as source evidence unless a diagnostic-only refresh is explicitly recorded.",
        "- Rebuild with `make paper-artifacts-check` after any archived source refresh.",
        "",
        "## Readiness Checklist",
        "",
        "| Item | Status | Evidence | Next action |",
        "| --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['item']} | {row['status']} | {row['evidence']} | {row['nextAction']} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
