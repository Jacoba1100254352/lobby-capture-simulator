#!/usr/bin/env python3
"""Generate submission-ready vector figure assets from report snapshots."""

from __future__ import annotations

import argparse
import csv
import html
import shutil
import subprocess
import sys
import time
from pathlib import Path


CAMPAIGN_REPORT = Path("reports/lobby-capture-campaign.csv")
INTERACTION_REPORT = Path("reports/lobby-capture-interactions.csv")
SENSITIVITY_REPORT = Path("reports/lobby-capture-sensitivity.csv")
SUBSTITUTION_REPORT = Path("reports/substitution-audit.csv")
FIGURE_DIR = Path("paper/figures")
SKIP_PDF_CONVERSION = False

WIDTH = 1800
HEIGHT = 1100

INTERACTION_ROWS = {
    "interaction-enforcement-disclosure-0-10-0-10": "Low E/D",
    "interaction-enforcement-disclosure-1-25-1-25": "High E/D",
    "interaction-financing-evasion-1-25-0-90": "Finance+evasion",
    "interaction-cooling-1-25-revolving-door": "Cooling+door",
}

SCENARIO_TRADEOFF_ROWS = {
    "open-access-lobbying": "Open",
    "low-salience-technical-rulemaking": "Rulemaking",
    "campaign-finance-dominant": "Campaign",
    "dark-money-dominant": "Dark money",
    "revolving-door-dominant": "Revolving door",
    "intermediary-substitution": "Intermediaries",
    "real-time-transparency": "Real-time disclosure",
    "comment-authenticity-rules": "Comment auth.",
    "procurement-firewalls": "Procurement",
    "venue-shifting-detection": "Venue",
    "full-anti-capture-bundle": "Bundle",
    "bundle-with-evasion": "Evasion",
}

CHANNEL_ROWS = [
    ("open-access-lobbying", "Open access"),
    ("low-salience-technical-rulemaking", "Rulemaking"),
    ("campaign-finance-dominant", "Campaign"),
    ("dark-money-dominant", "Dark money"),
    ("intermediary-substitution", "Intermediary"),
    ("democracy-vouchers", "Vouchers"),
    ("full-anti-capture-bundle", "Full bundle"),
    ("bundle-with-evasion", "Bundle+evasion"),
]

CHANNEL_GROUPS = [
    (("directAccessShare", "agendaAccessShare"), "Visible access", "#d0d0d0"),
    (("informationDistortionShare", "publicCampaignShare"), "Public/technical information", "#9e9e9e"),
    (("campaignFinanceShare", "darkMoneyShare"), "Money channels", "#595959"),
    (("litigationThreatShare", "revolvingDoorShare", "intermediaryShare"), "Intermediary/venue channels", "#1f4e79"),
    (("defensiveChannelShare",), "Defense/evasion", "#000000"),
]

EVASION_ROWS = [
    ("sensitivity-evasion-0-00", "0.00"),
    ("sensitivity-evasion-0-30", "0.30"),
    ("sensitivity-evasion-0-60", "0.60"),
    ("sensitivity-evasion-0-90", "0.90"),
]

FIGURES = (
    "model_architecture.tex",
    "channel_mix.tex",
    "evasion_sensitivity.tex",
    "interaction_tradeoffs.tex",
    "scenario_tradeoffs.tex",
    "substitution_warning_map.tex",
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign-report", type=Path, default=CAMPAIGN_REPORT)
    parser.add_argument("--interaction-report", type=Path, default=INTERACTION_REPORT)
    parser.add_argument("--sensitivity-report", type=Path, default=SENSITIVITY_REPORT)
    parser.add_argument("--substitution-report", type=Path, default=SUBSTITUTION_REPORT)
    parser.add_argument("--figure-dir", type=Path, default=FIGURE_DIR)
    parser.add_argument(
        "--output",
        type=Path,
        help="Compatibility path for the interaction wrapper; all figure assets are written to its parent directory.",
    )
    parser.add_argument(
        "--skip-pdf-conversion",
        action="store_true",
        help="Write SVGs and LaTeX wrappers without invoking Inkscape. Intended for unit-style tests only.",
    )
    args = parser.parse_args()
    global SKIP_PDF_CONVERSION
    SKIP_PDF_CONVERSION = args.skip_pdf_conversion

    if args.output is not None:
        args.figure_dir = args.output.parent

    args.figure_dir.mkdir(parents=True, exist_ok=True)
    campaign_rows = index_rows(read_rows(args.campaign_report))
    interaction_rows = index_rows(read_rows(args.interaction_report))
    sensitivity_rows = index_rows(read_rows(args.sensitivity_report))
    substitution_rows = read_rows(args.substitution_report)

    write_model_architecture(args.figure_dir)
    write_channel_mix(campaign_rows, args.campaign_report, args.figure_dir)
    write_evasion_sensitivity(sensitivity_rows, args.sensitivity_report, args.figure_dir)
    write_interaction_tradeoffs(interaction_rows, args.interaction_report, args.figure_dir)
    write_scenario_tradeoffs(campaign_rows, args.campaign_report, args.figure_dir)
    write_substitution_warning_map(substitution_rows, args.substitution_report, args.figure_dir)

    for name in FIGURES:
        print(f"Wrote {args.figure_dir / name}")
    return 0


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def index_rows(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    return {row["scenarioKey"]: row for row in rows}


def require_rows(indexed: dict[str, dict[str, str]], keys: list[str]) -> None:
    missing = [key for key in keys if key not in indexed]
    if missing:
        raise SystemExit("Missing figure rows: " + ", ".join(missing))


def write_model_architecture(figure_dir: Path) -> None:
    body: list[str] = []
    body.extend(title_block("Model architecture", "Influence budgets, substitution, arena outcomes, and reform feedback"))

    def add_arrow(x1: float, y1: float, x2: float, y2: float) -> None:
        body.append(line(x1, y1, x2, y2, "axis"))
        if abs(x2 - x1) >= abs(y2 - y1):
            direction = 1 if x2 >= x1 else -1
            body.append(line(x2 - direction * 20, y2 - 14, x2, y2, "axis"))
            body.append(line(x2 - direction * 20, y2 + 14, x2, y2, "axis"))
        else:
            direction = 1 if y2 >= y1 else -1
            body.append(line(x2 - 14, y2 - direction * 20, x2, y2, "axis"))
            body.append(line(x2 + 14, y2 - direction * 20, x2, y2, "axis"))

    boxes = [
        ("Funders and clients", 70, 235, "Private gain,\nexposure,\nsecrecy need"),
        ("Lobby organizations", 500, 235, "Budgets,\nskills,\nstrategy memory"),
        ("Influence channels", 930, 235, "Access, finance,\ncomments,\nintermediaries"),
        ("Institutional arenas", 1360, 235, "Elections,\nrulemaking,\nprocurement"),
        ("Outcomes and metrics", 1360, 535, "Eligible capture,\nhidden capture,\ntotal distortion"),
    ]
    for title, x, y, detail in boxes:
        body.append(rect(x, y, 370, 170, "#f7f7f7", "arch-box"))
        body.append(text(x + 185, y + 47, title, anchor="middle", css_class="arch-title"))
        for line_index, line_text in enumerate(detail.split("\n")):
            body.append(text(x + 185, y + 88 + line_index * 32, line_text, anchor="middle", css_class="small"))

    add_arrow(440, 320, 500, 320)
    add_arrow(870, 320, 930, 320)
    add_arrow(1300, 320, 1360, 320)
    add_arrow(1545, 405, 1545, 535)

    body.append(rect(360, 805, 1080, 135, "#ffffff", "arch-box"))
    body.append(text(900, 856, "Reforms alter channel costs, visibility, enforcement, and participation capacity", anchor="middle", css_class="arch-title"))
    body.append(text(900, 902, "Substitution moves influence across messengers, venues, financing routes, and technical records", anchor="middle", css_class="small"))
    body.append(line(685, 805, 685, 405, "threshold"))
    body.append(line(1545, 805, 1545, 705, "threshold"))

    write_svg_and_pdf(
        figure_dir,
        "Figure_1_model_architecture",
        "Model architecture",
        "Conceptual diagram showing funders and lobby organizations allocating budgets through influence channels into institutional arenas, with metrics and reform feedback.",
        body,
    )
    write_wrapper(
        figure_dir / "model_architecture.tex",
        "Figure_1_model_architecture.pdf",
        Path("src/main/java/lobbycapture"),
        "Model architecture. Funders replenish lobby budgets, lobby organizations allocate spending across visible and hidden channels, arenas resolve contests, and outcome metrics plus enforcement feed back into later strategy.",
        "fig:model-architecture",
        width="0.95\\linewidth",
    )


def write_channel_mix(indexed: dict[str, dict[str, str]], report: Path, figure_dir: Path) -> None:
    require_rows(indexed, [key for key, _label in CHANNEL_ROWS])
    body: list[str] = []
    chart_left = 440
    chart_top = 310
    chart_width = 1040
    row_gap = 82
    bar_height = 38
    axis_bottom = chart_top + row_gap * len(CHANNEL_ROWS) + 18

    body.extend(title_block("Channel allocation mix", "Share of lobby spending by channel"))
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        x = chart_left + tick * chart_width
        body.append(line(x, chart_top - 22, x, axis_bottom, "grid"))
        body.append(text(x, axis_bottom + 48, f"{tick:g}", anchor="middle", css_class="tick"))

    for index, (key, label) in enumerate(CHANNEL_ROWS):
        row = indexed[key]
        y = chart_top + index * row_gap
        body.append(text(70, y + 29, label, anchor="start"))
        x = chart_left
        for fields, _legend, color in CHANNEL_GROUPS:
            width = max(0.0, min(chart_width, sum(as_float(row[field]) for field in fields) * chart_width))
            if width > 0.5:
                body.append(rect(x, y, width, bar_height, color, "segment"))
            x += width

    body.append(line(chart_left, chart_top - 20, chart_left, axis_bottom, "axis"))
    body.append(line(chart_left, axis_bottom, chart_left + chart_width, axis_bottom, "axis"))
    body.append(text(chart_left + chart_width / 2, axis_bottom + 92, "Share of lobby spending by channel", anchor="middle"))

    legend_x = 70
    legend_y = 180
    for index, (_fields, label, color) in enumerate(CHANNEL_GROUPS):
        x = legend_x + (index % 3) * 530
        y = legend_y + (index // 3) * 50
        body.append(rect(x, y - 24, 42, 28, color, "legend-swatch"))
        body.append(text(x + 56, y, label, anchor="start", css_class="small"))

    write_svg_and_pdf(
        figure_dir,
        "Figure_1_channel_mix",
        "Channel allocation mix",
        "Stacked horizontal bars showing modeled budget allocation shares across influence channels.",
        body,
    )
    write_wrapper(
        figure_dir / "channel_mix.tex",
        "Figure_1_channel_mix.pdf",
        report,
        "Grouped channel allocation mix for selected scenarios. The stacked bars aggregate detailed report channels into visible access, public or technical information, money channels, intermediary or venue channels, and defense or evasion.",
        "fig:channel-mix",
        width="0.76\\linewidth",
    )


def write_evasion_sensitivity(indexed: dict[str, dict[str, str]], report: Path, figure_dir: Path) -> None:
    require_rows(indexed, [key for key, _label in EVASION_ROWS])
    plot = Plot(left=260, top=170, width=1230, height=720)
    body: list[str] = []
    body.extend(title_block("Sensitivity to evasion freedom", "Hidden influence and total distortion response"))
    draw_axes(
        body,
        plot,
        x_ticks=(0.0, 0.3, 0.6, 0.9),
        y_ticks=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5),
        x_max=0.9,
        y_max=0.5,
        x_label="Evasion freedom",
        y_label="Share / distortion",
    )

    series = [([], [])]
    for key, raw_x in EVASION_ROWS:
        row = indexed[key]
        x_value = float(raw_x)
        if not row.get("hiddenInfluenceShare") or not row.get("totalInfluenceDistortion"):
            series.append(([], []))
            continue
        series[-1][0].append(plot.point(x_value, as_float(row["hiddenInfluenceShare"]), 0.9, 0.5))
        series[-1][1].append(plot.point(x_value, as_float(row["totalInfluenceDistortion"]), 0.9, 0.5))

    for hidden, distortion in series:
        if len(hidden) > 1:
            body.append(polyline(hidden, "series-primary"))
            body.append(polyline(distortion, "series-secondary"))
    hidden_points = [p for group, _ in series for p in group]
    distortion_points = [p for _, group in series for p in group]
    for x, y in hidden_points:
        body.append(rect(x - 12, y - 12, 24, 24, "#111111", "point"))
    for x, y in distortion_points:
        body.append(rect(x - 12, y - 12, 24, 24, "#777777", "point"))

    endpoint_labels = layout_labels(
        plot,
        [
            LabelTarget("Hidden influence", *hidden_points[-1]),
            LabelTarget("Total distortion", *distortion_points[-1]),
        ],
    )
    draw_label_callouts(body, endpoint_labels)

    write_svg_and_pdf(
        figure_dir,
        "Figure_2_evasion_sensitivity",
        "Sensitivity to evasion freedom",
        "Line chart showing hidden influence and total influence distortion as evasion freedom changes.",
        body,
    )
    write_wrapper(
        figure_dir / "evasion_sensitivity.tex",
        "Figure_2_evasion_sensitivity.pdf",
        report,
        "Sensitivity to evasion freedom. The figure plots hidden influence and total influence distortion across evasion-freedom settings.",
        "fig:evasion-sensitivity",
    )


def write_interaction_tradeoffs(indexed: dict[str, dict[str, str]], report: Path, figure_dir: Path) -> None:
    require_rows(indexed, list(INTERACTION_ROWS))
    body = scatter_body(
        title="Interaction tradeoff view",
        subtitle="Hidden influence versus total distortion",
        x_label="Hidden influence",
        y_label="Total influence distortion",
        x_max=0.50,
        y_min=0.0,
        y_max=0.45,
        x_ticks=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5),
        y_ticks=(0.0, 0.1, 0.2, 0.3, 0.4),
        points=[
            ScatterPoint(
                label=label,
                x=as_float(indexed[key]["hiddenInfluenceShare"]),
                y=as_float(indexed[key]["totalInfluenceDistortion"]),
                emphasis=False,
            )
            for key, label in INTERACTION_ROWS.items()
            if indexed[key].get("hiddenInfluenceShare") and indexed[key].get("totalInfluenceDistortion")
        ],
    )
    write_svg_and_pdf(
        figure_dir,
        "Figure_3_interaction_tradeoffs",
        "Interaction tradeoff view",
        "Scatter plot comparing hidden influence against total influence distortion after reforms bind.",
        body,
    )
    write_wrapper(
        figure_dir / "interaction_tradeoffs.tex",
        "Figure_3_interaction_tradeoffs.pdf",
        report,
        "Interaction tradeoff view. Points compare hidden influence against total influence distortion after reforms bind.",
        "fig:interaction-tradeoffs",
        extra="x=hidden influence; y=Total influence distortion",
    )


def write_scenario_tradeoffs(indexed: dict[str, dict[str, str]], report: Path, figure_dir: Path) -> None:
    require_rows(indexed, list(SCENARIO_TRADEOFF_ROWS))
    points = []
    for key, label in SCENARIO_TRADEOFF_ROWS.items():
        if not indexed[key].get("observedCaptureRate") or not indexed[key].get("totalInfluenceDistortion"):
            continue
        points.append(
            ScatterPoint(
                label=label,
                x=as_float(indexed[key]["observedCaptureRate"]),
                y=as_float(indexed[key]["totalInfluenceDistortion"]),
                emphasis=key in {"full-anti-capture-bundle", "bundle-with-evasion"},
            )
        )
    body = scatter_body(
        title="Scenario tradeoff view",
        subtitle="Eligible capture versus total distortion",
        x_label="Capture among eligible contests (C/E)",
        y_label="Total influence distortion",
        x_min=-0.02,
        x_max=1.0,
        y_max=0.55,
        x_ticks=(0.0, 0.25, 0.5, 0.75, 1.0),
        y_ticks=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5),
        points=points,
    )
    write_svg_and_pdf(
        figure_dir,
        "Figure_4_scenario_tradeoffs",
        "Scenario tradeoff view",
        "Scatter plot comparing eligible capture rates against total influence distortion across selected scenarios.",
        body,
    )
    write_wrapper(
        figure_dir / "scenario_tradeoffs.tex",
        "Figure_4_scenario_tradeoffs.pdf",
        report,
        "Scenario tradeoff between eligible capture and total influence distortion across selected campaign scenarios.",
        "fig:scenario-tradeoffs",
        extra="x=capture among eligible contests (C/E); y=Total influence distortion",
        width="0.68\\linewidth",
        floating=False,
    )


def write_substitution_warning_map(rows: list[dict[str, str]], report: Path, figure_dir: Path) -> None:
    flagged = [
        row for row in rows
        if row.get("status") in {
            "distortion_failure",
            "worse_total_distortion",
            "substitution_warning",
            "visible_channel_warning",
        }
        and row.get("report") != "lobby-capture-mechanism-comparison.csv"
        and row.get("observedCaptureDelta") and row.get("totalInfluenceDistortionDelta") and row.get("warningScore")
    ]
    flagged.sort(key=lambda row: float(row.get("warningScore", "0") or "0"), reverse=True)
    selected = flagged[:10]
    plot = Plot(left=260, top=170, width=1230, height=720)
    body: list[str] = []
    body.extend(title_block("Apparent success and substitution warnings", "Eligible capture change versus total-distortion change"))
    zero_x = plot.left + scale_range(0.0, -1.0, 0.25) * plot.width
    zero_y = plot.bottom - scale_range(0.0, -0.30, 0.30) * plot.height
    body.append(rect(plot.left, plot.top, zero_x - plot.left, zero_y - plot.top, "#f2f2f2", "warning-zone"))
    draw_axes(
        body,
        plot,
        x_ticks=(-1.0, -0.75, -0.5, -0.25, 0.0, 0.25),
        y_ticks=(-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3),
        x_max=0.25,
        y_max=0.30,
        x_label="Eligible capture change vs. comparison",
        y_label="Total distortion change vs. comparison",
        x_min=-1.0,
        y_min=-0.30,
    )
    body.append(line(zero_x, plot.top, zero_x, plot.bottom, "threshold"))
    body.append(line(plot.left, zero_y, plot.left + plot.width, zero_y, "threshold"))
    body.append(text(zero_x - 22, plot.top + 40, "capture lower, distortion higher", anchor="end", css_class="small"))
    body.append(text(zero_x + 22, zero_y - 20, "distortion higher", anchor="start", css_class="small"))
    label_targets: list[LabelTarget] = []
    for index, row in enumerate(selected, start=1):
        x, y = plot.point(
            as_float(row["observedCaptureDelta"]),
            as_float(row["totalInfluenceDistortionDelta"]),
            0.25,
            0.30,
            x_min=-1.0,
            y_min=-0.30,
        )
        emphasis = row.get("status") in {"distortion_failure", "worse_total_distortion"}
        size = 32 if emphasis else 24
        color = "#555555" if emphasis else "#111111"
        body.append(rect(x - size / 2, y - size / 2, size, size, color, "point"))
        label = substitution_label(row)
        if index > 5:
            label = f"{index}. {label}"
        label_targets.append(LabelTarget(label, x, y))
    draw_label_callouts(body, layout_labels(plot, label_targets))
    write_svg_and_pdf(
        figure_dir,
        "Figure_5_substitution_warning_map",
        "Apparent success and substitution warnings",
        "Scatter plot comparing eligible capture deltas with total influence distortion deltas for flagged substitution-audit rows.",
        body,
    )
    write_wrapper(
        figure_dir / "substitution_warning_map.tex",
        "Figure_5_substitution_warning_map.pdf",
        report,
        "Substitution-warning map. Points compare eligible-capture deltas with total-distortion deltas for flagged report rows; the shaded quadrant marks lower eligible capture with higher total distortion.",
        "fig:substitution-warning-map",
        extra="x=eligible capture change versus comparison; y=total distortion change versus comparison",
        floating=False,
    )


def substitution_label(row: dict[str, str]) -> str:
    labels = {
        "lobby-capture-campaign.csv": "Camp.",
        "lobby-capture-sensitivity.csv": "Sens.",
        "lobby-capture-ablation.csv": "Abl.",
        "lobby-capture-interactions.csv": "Int.",
        "lobby-capture-portfolio.csv": "Port.",
    }
    scenario = row.get("scenarioName", row.get("scenarioKey", "scenario"))
    short = {
        "Anti-capture bundle with evasion": "Bundle+evasion",
        "Shadow lobbying maximum stress": "Shadow max",
        "Hard-budget substitution stress": "Budget stress",
        "Visible lobbying ban with dark-money leakage": "Ban+DM leakage",
        "Procurement modification capture frontier": "Proc. mods",
        "Comment-authenticity technical substitution": "Comment tech",
        "Meeting-log intermediary leakage": "Meeting-log leak",
        "Think-tank and association intermediaries": "Intermediaries",
        "Outside-spending disclosure evasion": "Outside evasion",
        "Procurement venue-shift stress": "Proc. shift",
        "Sensitivity evasion 0.90": "Evasion .90",
        "Portfolio: full anti-substitution under high evasion": "Full+evasion",
    }.get(scenario, scenario[:18])
    return f"{labels.get(row.get('report', ''), 'Rpt.')} {short}"


def scatter_body(
    title: str,
    subtitle: str,
    x_label: str,
    y_label: str,
    x_max: float,
    y_max: float,
    x_ticks: tuple[float, ...],
    y_ticks: tuple[float, ...],
    points: list["ScatterPoint"],
    x_min: float = 0.0,
    y_min: float = 0.0,
) -> list[str]:
    plot = Plot(left=260, top=170, width=1230, height=720)
    body: list[str] = []
    body.extend(title_block(title, subtitle))
    draw_axes(body, plot, x_ticks, y_ticks, x_max, y_max, x_label, y_label, x_min=x_min, y_min=y_min)
    label_targets: list[LabelTarget] = []
    for point in points:
        x, y = plot.point(point.x, point.y, x_max, y_max, x_min=x_min, y_min=y_min)
        size = 32 if point.emphasis else 24
        color = "#555555" if point.emphasis else "#111111"
        body.append(rect(x - size / 2, y - size / 2, size, size, color, "point"))
        label_targets.append(LabelTarget(point.label, x, y))
    draw_label_callouts(body, layout_labels(plot, label_targets))
    return body


class ScatterPoint:
    def __init__(self, label: str, x: float, y: float, emphasis: bool) -> None:
        self.label = label
        self.x = x
        self.y = y
        self.emphasis = emphasis


class LabelTarget:
    def __init__(self, label: str, point_x: float, point_y: float) -> None:
        self.label = label
        self.point_x = point_x
        self.point_y = point_y


class LabelPlacement:
    def __init__(self, target: LabelTarget, x: float, y: float, width: float, height: float) -> None:
        self.target = target
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y + self.height


class Plot:
    def __init__(self, left: int, top: int, width: int, height: int) -> None:
        self.left = left
        self.top = top
        self.width = width
        self.height = height

    @property
    def bottom(self) -> int:
        return self.top + self.height

    def point(
            self,
            x_value: float,
            y_value: float,
            x_max: float,
            y_max: float,
            x_min: float = 0.0,
            y_min: float = 0.0,
    ) -> tuple[float, float]:
        x = self.left + scale_range(x_value, x_min, x_max) * self.width
        y = self.bottom - scale_range(y_value, y_min, y_max) * self.height
        return x, y


def layout_labels(plot: Plot, targets: list[LabelTarget]) -> list[LabelPlacement]:
    placements: list[LabelPlacement] = []
    min_x = plot.left - 5
    max_x = WIDTH - 20
    min_y = 145
    max_y = plot.bottom - 18
    for target in sorted(targets, key=lambda item: (item.point_y, item.point_x)):
        width = label_width(target.label)
        height = 46
        candidates = label_candidates(target, width, height)
        placements.append(
            best_label_candidate(target, candidates, width, height, placements, targets, min_x, max_x, min_y, max_y)
        )
    return placements


def label_candidates(target: LabelTarget, width: float, height: float) -> list[tuple[float, float]]:
    x = target.point_x
    y = target.point_y
    candidates: list[tuple[float, float]] = []
    for gap in (42, 90, 150, 220):
        candidates.extend([
            (x + gap, y - height - 16),
            (x + gap, y + 16),
            (x - width - gap, y - height - 16),
            (x - width - gap, y + 16),
            (x + gap, y - height / 2),
            (x - width - gap, y - height / 2),
            (x - width / 2, y - height - gap),
            (x - width / 2, y + gap),
        ])
    for x_shift in (-width - 260, -width - 160, -width - 70, 70, 160, 260):
        for y_shift in (-170, -95, -20, 55, 130):
            candidates.append((x + x_shift, y + y_shift))
    return candidates


def best_label_candidate(
        target: LabelTarget,
        candidates: list[tuple[float, float]],
        width: float,
        height: float,
        placed: list[LabelPlacement],
        targets: list[LabelTarget],
        min_x: float,
        max_x: float,
        min_y: float,
        max_y: float,
) -> LabelPlacement:
    best: tuple[float, LabelPlacement] | None = None
    candidate_positions = list(candidates)
    for grid_x in range(int(min_x), int(max_x - width) + 1, 90):
        for grid_y in range(int(min_y), int(max_y - height) + 1, 62):
            candidate_positions.append((float(grid_x), float(grid_y)))
    for raw_x, raw_y in candidate_positions:
        x = min(max(raw_x, min_x), max_x - width)
        y = min(max(raw_y, min_y), max_y - height)
        candidate = LabelPlacement(target, x, y, width, height)
        overlap = sum(overlap_area(candidate, other) for other in placed)
        point_overlap_count = sum(point_in_box(other.point_x, other.point_y, candidate, padding=18) for other in targets)
        distance = abs((x + width / 2) - target.point_x) + abs((y + height / 2) - target.point_y)
        edge_penalty = 50 if x in {min_x, max_x - width} or y in {min_y, max_y - height} else 0
        point_penalty = 1000000 * point_overlap_count
        score = overlap * 1000 + point_penalty + distance + edge_penalty
        if best is None or score < best[0]:
            best = (score, candidate)
    assert best is not None
    return best[1]


def overlap_area(first: LabelPlacement, second: LabelPlacement) -> float:
    padding = 10
    left = max(first.x - padding, second.x - padding)
    right = min(first.right + padding, second.right + padding)
    top = max(first.y - padding, second.y - padding)
    bottom = min(first.bottom + padding, second.bottom + padding)
    if right <= left or bottom <= top:
        return 0.0
    return (right - left) * (bottom - top)


def point_in_box(x: float, y: float, placement: LabelPlacement, padding: float) -> bool:
    return (
        placement.x - padding <= x <= placement.right + padding
        and placement.y - padding <= y <= placement.bottom + padding
    )


def label_width(label: str) -> float:
    return max(82, len(label) * 15 + 30)


def draw_label_callouts(body: list[str], placements: list[LabelPlacement]) -> None:
    for placement in placements:
        start_x, start_y = nearest_box_edge(placement)
        body.append(line(placement.target.point_x, placement.target.point_y, start_x, start_y, "leader"))
    for placement in placements:
        body.append(rect(placement.x, placement.y, placement.width, placement.height, "#ffffff", "label-box"))
        body.append(text(placement.x + 15, placement.y + 31, placement.target.label, anchor="start", css_class="label"))


def nearest_box_edge(placement: LabelPlacement) -> tuple[float, float]:
    x = min(max(placement.target.point_x, placement.x), placement.right)
    y = min(max(placement.target.point_y, placement.y), placement.bottom)
    if placement.x < placement.target.point_x < placement.right:
        y = placement.y if placement.target.point_y < placement.y else placement.bottom
    if placement.y < placement.target.point_y < placement.bottom:
        x = placement.x if placement.target.point_x < placement.x else placement.right
    return x, y


def draw_axes(
    body: list[str],
    plot: Plot,
    x_ticks: tuple[float, ...],
    y_ticks: tuple[float, ...],
    x_max: float,
    y_max: float,
    x_label: str,
    y_label: str,
    x_min: float = 0.0,
    y_min: float = 0.0,
) -> None:
    for tick in x_ticks:
        x = plot.left + scale_range(tick, x_min, x_max) * plot.width
        body.append(line(x, plot.top, x, plot.bottom, "grid"))
        body.append(text(x, plot.bottom + 48, f"{tick:.2g}", anchor="middle", css_class="tick"))
    for tick in y_ticks:
        y = plot.bottom - scale_range(tick, y_min, y_max) * plot.height
        body.append(line(plot.left, y, plot.left + plot.width, y, "grid"))
        body.append(text(plot.left - 40, y + 10, f"{tick:.1f}", anchor="end", css_class="tick"))
    body.append(line(plot.left, plot.bottom, plot.left + plot.width, plot.bottom, "axis"))
    body.append(line(plot.left, plot.top, plot.left, plot.bottom, "axis"))
    body.append(text(plot.left + plot.width / 2, plot.bottom + 104, x_label, anchor="middle"))
    body.append(text(80, plot.top + plot.height / 2, y_label, anchor="middle", rotate=-90))


def write_svg_and_pdf(
    figure_dir: Path,
    base_name: str,
    title: str,
    description: str,
    body: list[str],
    ) -> None:
    svg_path = figure_dir / f"{base_name}.svg"
    pdf_path = figure_dir / f"{base_name}.pdf"
    changed = write_if_changed(svg_path, svg_document(title, description, body))
    if SKIP_PDF_CONVERSION:
        return
    pdf_stale = (not pdf_path.exists()) or (svg_path.stat().st_mtime > pdf_path.stat().st_mtime)
    if changed or pdf_stale:
        convert_to_pdf(svg_path, pdf_path)


def write_wrapper(
    path: Path,
    pdf_name: str,
    report: Path,
    caption: str,
    label: str,
    extra: str | None = None,
    width: str = "0.82\\linewidth",
    floating: bool = True,
) -> None:
    details = f"; {extra}" if extra else ""
    if floating:
        body = [
            f"% Generated by scripts/generate-interaction-figures.py; source={report}; graphic={pdf_name}{details}",
            "\\begin{figure}[htbp]",
            "\\centering",
            f"\\includegraphics[width={width}]{{figures/{pdf_name}}}",
            f"\\caption{{{caption}}}",
            f"\\label{{{label}}}",
            "\\end{figure}",
            "",
        ]
    else:
        body = [
            f"% Generated by scripts/generate-interaction-figures.py; source={report}; graphic={pdf_name}{details}",
            "\\begin{samepage}",
            "\\begin{center}",
            f"\\includegraphics[width={width}]{{figures/{pdf_name}}}",
            "\\captionsetup{type=figure,hypcap=false}",
            f"\\captionof{{figure}}{{{caption}}}",
            f"\\label{{{label}}}",
            "\\end{center}",
            "\\end{samepage}",
            "",
        ]
    write_if_changed(
        path,
        "\n".join(body),
    )


def convert_to_pdf(svg_path: Path, pdf_path: Path) -> None:
    inkscape = shutil.which("inkscape")
    if not inkscape:
        raise SystemExit(
            "Inkscape is required to convert generated SVG figures to Wiley-preferred PDF files. "
            "Install Inkscape or add it to PATH before running make figures."
        )
    command = [inkscape, str(svg_path), "--export-type=pdf", f"--export-filename={pdf_path}"]
    last_result: subprocess.CompletedProcess[str] | None = None
    for attempt in range(1, 4):
        last_result = subprocess.run(
            command,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if last_result.returncode == 0:
            return
        time.sleep(0.4 * attempt)
    if last_result is not None:
        sys.stderr.write(f"Inkscape failed after 3 attempts converting {svg_path} to {pdf_path}\n")
        if last_result.stdout:
            sys.stderr.write(last_result.stdout)
        if last_result.stderr:
            sys.stderr.write(last_result.stderr)
    raise subprocess.CalledProcessError(last_result.returncode if last_result else 1, command)


def svg_document(title: str, description: str, body: list[str]) -> str:
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}px" height="{HEIGHT}px" viewBox="0 0 {WIDTH} {HEIGHT}" role="img">',
            f"<title>{xml(title)}</title>",
            f"<desc>{xml(description)}</desc>",
            "<style>",
            "text { font-family: Helvetica, Arial, sans-serif; font-size: 34px; fill: #111; }",
            ".title { font-size: 46px; font-weight: 700; }",
            ".subtitle { font-size: 30px; fill: #444; }",
            ".small, .tick, .label { font-size: 28px; }",
            ".point-number { font-size: 22px; fill: #fff; font-weight: 700; }",
            ".arch-title { font-size: 30px; font-weight: 700; }",
            ".axis { stroke: #111; stroke-width: 5; fill: none; }",
            ".grid { stroke: #d8d8d8; stroke-width: 3; fill: none; }",
            ".segment, .point, .legend-swatch, .arch-box { stroke: #111; stroke-width: 2; }",
            ".warning-zone { stroke: none; }",
            ".label-box { fill: #fff; stroke: #111; stroke-width: 2; }",
            ".leader { stroke: #333; stroke-width: 2; fill: none; stroke-dasharray: 8 8; }",
            ".threshold { stroke: #999; stroke-width: 4; fill: none; stroke-dasharray: 12 12; }",
            ".series-primary { stroke: #111; stroke-width: 8; fill: none; }",
            ".series-secondary { stroke: #777; stroke-width: 8; fill: none; stroke-dasharray: 24 18; }",
            "</style>",
            '<rect width="100%" height="100%" fill="#fff"/>',
            *body,
            "</svg>",
            "",
        ]
    )


def title_block(title: str, subtitle: str) -> list[str]:
    return [
        text(70, 72, title, anchor="start", css_class="title"),
        text(70, 122, subtitle, anchor="start", css_class="subtitle"),
    ]


def rect(x: float, y: float, width: float, height: float, fill: str, css_class: str) -> str:
    return (
        f'<rect x="{num(x)}" y="{num(y)}" width="{num(width)}" height="{num(height)}" '
        f'fill="{fill}" class="{css_class}"/>'
    )


def line(x1: float, y1: float, x2: float, y2: float, css_class: str) -> str:
    return f'<line x1="{num(x1)}" y1="{num(y1)}" x2="{num(x2)}" y2="{num(y2)}" class="{css_class}"/>'


def polyline(points: list[tuple[float, float]], css_class: str) -> str:
    joined = " ".join(f"{num(x)},{num(y)}" for x, y in points)
    return f'<polyline points="{joined}" class="{css_class}"/>'


def text(
    x: float,
    y: float,
    value: str,
    anchor: str,
    css_class: str | None = None,
    rotate: int | None = None,
) -> str:
    class_attr = f' class="{css_class}"' if css_class else ""
    transform = f' transform="rotate({rotate} {num(x)} {num(y)})"' if rotate is not None else ""
    return (
        f'<text x="{num(x)}" y="{num(y)}" text-anchor="{anchor}"{class_attr}{transform}>'
        f"{xml(value)}</text>"
    )


def scale(value: float, max_value: float) -> float:
    if max_value <= 0.0:
        return 0.0
    return max(0.0, min(1.0, value / max_value))


def scale_range(value: float, min_value: float, max_value: float) -> float:
    if max_value <= min_value or not min_value <= value <= max_value:
        raise ValueError(f"Figure coordinate {value} outside [{min_value}, {max_value}]")
    return (value - min_value) / (max_value - min_value)


def as_float(row_value: str) -> float:
    return float(row_value)


def num(value: float) -> str:
    if abs(value - round(value)) < 0.01:
        return str(int(round(value)))
    return f"{value:.1f}"


def xml(value: str) -> str:
    return html.escape(value, quote=True)


def write_if_changed(path: Path, content: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.write_text(content, encoding="utf-8")
    return True


if __name__ == "__main__":
    raise SystemExit(main())
