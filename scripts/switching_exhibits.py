#!/usr/bin/env python3
"""Generate the article's exhibit cells, editable table data and vector artwork from verified results."""
import argparse
import csv
from html import escape
import json
import os
from pathlib import Path
import subprocess

from switching_design import FAMILIES, PRIMARY, design

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"reports/switching"
OUT = ROOT/"paper/exhibits"
TABLES = {}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


S = {(r["cell"], r["metric"]): r for r in read(DATA/"conditions.csv")}
C = {(r["contrast"], r["metric"]): r for r in read(DATA/"contrasts.csv")}


def save(path, text, check):
    if path.is_file() and path.read_text() == text:
        return False
    if check:
        raise ValueError("Stale exhibit " + path.name)
    path.write_text(text)
    return True


def value(key, metric="capture", col="estimate"):
    raw = S[key, metric][col]
    return float(raw) if raw else None


def pretty(v, decimals=2):
    if v is None:
        return "undefined"
    text = f"{v:.{decimals}f}"
    return text.lstrip("-") if float(text) == 0 else text.replace("-", "−")


def rate(key, metric="capture"):
    x = value(key, metric)
    return pretty(100*x if x is not None else None)


def count(key, metric="capture", col="numerator"):
    return f"{int(value(key, metric, col)):,}"


def effect(key, metric="capture", interval=True):
    r = C[key, metric]
    if not r["difference"]:
        return "undefined"
    v, l, u = [pretty(100*float(r[f])) for f in ("difference", "lower95", "upper95")]
    return f"{v} [{l}, {u}]" if interval else v


def table(key, title, header, rows, note, left=1, source="conditions, contrasts"):
    assert len(rows) and all(len(r) == len(header) for r in rows)
    TABLES[key] = dict(title=title, header=header, rows=rows, note=note, left=left, source=source)


def main_tables():
    rows = []
    for label, mode in [("Off", "off"), ("Reallocation", "route"), ("Scores", "score"), ("Combined", "full")]:
        k = PRIMARY+"_"+mode
        rows.append([label, count(k), rate(k), rate(k, "frequency"),
                     effect(k) if mode != "off" else "Reference", rate(k, "eligibleVisible"),
                     pretty(value(k, "interest"), 5)])
    table("isolation", "What changes when the same groups spend the same amounts?",
          ["Response", "Captured", "C/E", "C/N", "Change in C/E", "Visible", "Interest"], rows,
          "Moderate reform, freedom 0.60, adaptation off. Each row has 42,656 eligible cases among 48,000 contests. "
          "C/E and C/N are percentages of eligible and all contests. Changes are percentage points from the off condition "
          "with paired 95% Monte Carlo intervals across 600 runs. Visible is the percentage of eligible expenditure in "
          "four observable channels. Interest is the mean modeled public interest score among eligible cases on a zero to one scale.")
    rows = []
    for name, level in FAMILIES:
        for a in (0, 1):
            k = f"{name}{level}_a{a}_"
            rows.append([name.title(), pretty(level/100), ("Off", "On")[a], rate(k+"off"),
                         effect(k+"route"), effect(k+"score", interval=False), effect(k+"full")])
    table("factorial", "Effects of changing the portfolio and the influence scores by policy and adaptation",
          ["Reform", "Freedom", "Adapt", "Off", "Reallocation", "Scores", "Combined"], rows,
          "Off is capture per 100 eligible cases without either response. The next three columns show changes from off in "
          "percentage points, with paired 95% Monte Carlo intervals for reallocation and the combined response. "
          "Adapt denotes adaptive feedback. Each row uses 600 runs. Low and moderate have 42,656 eligible cases. Strong "
          "uses the reform-heavy mix and has 29,407. A zero-width interval means no observed variation in the paired difference.")
    scenarios = [("Standard", PRIMARY), ("Fixed finance, adaptive", "equal_a1"),
                 ("Sequential draws", "sequential_a0"), ("More reform cases", "heavy"),
                 ("Setup cost 25%", "fee25"), ("Setup cost 50%", "fee50"),
                 ("Detection −0.20", "detection_lower"), ("Detection +0.20", "detection_higher"),
                 ("Cutoff 0.42", "cut42"), ("Cutoff 0.54", "cut54"),
                 ("Trigger 0.15", "trigger15"), ("Trigger 0.55", "trigger55")]
    rows = [[name, rate(prefix+"_off"), effect(prefix+"_route"), effect(prefix+"_full"),
             effect(prefix+"_route", "frequency", False)] for name, prefix in scenarios]
    table("sensitivity", "Sensitivity of capture to costs, enforcement, decision rules and the contest mix",
          ["Specification", "Off", "Reallocation", "Combined", "Per contest"], rows,
          "Moderate reform and freedom 0.60. Off is the percentage captured among eligible cases in the corresponding "
          "comparison. Changes are percentage points with paired 95% Monte Carlo intervals for 600 runs. The last column "
          "uses all generated contests for the reallocation effect. Adaptation is off except on the fixed finance row. "
          "Sequential draws allow cases and shocks to diverge. Costs consume a fraction of each reassigned payment.")


def extra_tables():
    ledger = read(ROOT/"data/replication/accounting-v2/contest-composition.csv")
    rows = []
    modes = {"visible-scalar": "Visible", "multichannel-no-substitution": "Multiple", "multichannel-substitution": "Package"}
    for r in ledger:
        if r['family'] != 'mechanism-comparison' and r['scenarioKey'] != "democracy-vouchers":
            continue
        name = r['scenarioKey']
        if name.startswith("comparison-"):
            _, family, mode = name.split("-", 2)
            name = family.title()+" / "+modes[mode]
        else:
            name = "Vouchers"
        n, e, c, f, a = [int(r[k]) for k in ("generated", "eligible", "captured", "reform", "enacted")]
        assert n == 3200 and n == e+f and c <= e and a <= f
        rows.append([name, f"{c:,}", f"{e:,}", f"{f:,}", f"{a:,}", pretty(100*c/n),
                     pretty(100*c/e if e else None), pretty(100*a/f if f else None)])
    table("historical", "Frozen package comparisons and the voucher case",
          ["Setting", "C", "E", "R", "A", "C/N", "C/E", "A/R"], rows,
          "Each row has 3,200 contests in 40 runs. C counts captures, E eligible contests, R reforms and A enactments. "
          "Ratios are percentages. Multiple disables substitution. Package also changes adaptation, seeds and sometimes "
          "freedom. These rows retain the original procurement inputs.", source="accounting-v2/contest-composition")
    rows = []
    for family, level in FAMILIES:
        base = f"{family}{level}_adaptation_x_"
        rows.append([family.title()+" "+pretty(level/100), effect(base+"route"), effect(base+"score"),
                     effect(base+"full")])
    table("interaction", "How adaptation changes the effect on eligible contests",
          ["Reform and freedom", "Reallocation", "Scores", "Combined"], rows,
          "Each difference in percentage points compares response minus off with adaptation enabled versus disabled, "
          "using the same 600 run seeds. Brackets give paired 95% Monte Carlo intervals.", source="contrasts")
    rows = []
    for label, k in [("Off", PRIMARY+"_off"), ("Reallocation", PRIMARY+"_route"), ("Combined", PRIMARY+"_full"),
                     ("Cost 25%", "fee25_route"), ("Cost 50%", "fee50_route"),
                     ("Adaptive off response", "moderate60_a1_off"), ("Adaptive reallocation", "moderate60_a1_route"),
                     ("Adaptive combined", "moderate60_a1_full"), ("Fixed, adaptive, full", "equal_a1_full")]:
        rows.append([label]+[pretty(value(k, col), 3) for col in ("clients", "performance", "gross", "setup", "net", "closing")])
    table("funds", "Mean group finances per run in model units",
          ["Condition", "Client", "Feedback", "Gross", "Cost", "Net", "Closing"], rows,
          "All groups together start with 83 units under moderate reform at freedom 0.60. Client and feedback are additions. "
          "Gross equals net plus setup cost. Unmet requests and residuals are zero. The cost rows use reallocation alone. "
          "Rounding can affect sums.", source="conditions")
    rows = []
    for label, prefix in [("Zero weight", PRIMARY), ("Observed only", "bridge_observed"),
                          ("Lower risk", "bridge_lower"), ("Upper risk", "bridge_upper"), ("Original proxy", "bridge_legacy")]:
        rows.append([label, rate(prefix+"_off"), effect(prefix+"_route"), effect(prefix+"_full")])
    table("procurement", "Procurement assumptions on common cases",
          ["Signal", "Off", "Reallocation", "Combined"], rows,
          "Moderate reform, freedom 0.60 and adaptation off. Off is capture per 100 eligible cases. Changes in percentage "
          "points are relative to the corresponding off condition with paired 95% Monte Carlo intervals. Lower and upper "
          "refer to imputations for missing inputs. They do not bound effects in a population.")
    rows = []
    for r in read(ROOT/"reports/threshold-trace.csv"):
        rows.append([r["regime"].title(), pretty(float(r["pressureOff"]), 4), pretty(float(r["routeIncrement"]), 4)]
                    +[f"{int(r[k]):,}" for k in ("belowWithin02", "upWithLowShift", "upWithModerateShift", "up", "routeGain")])
    table("trace", "Replaying the distance to the decision threshold",
          ["Reform", "Off", "Shift", "Near", "Low shift", "Mod. shift", "Actual", "Net"], rows,
          "Same 42,656 eligible contests, freedom 0.60 and adaptation off. Off and Shift give mean pressure and its "
          "increment from reallocation. Near counts cases from 0.46 up to but excluding 0.48. Low and moderate shifts "
          "transplant each case's increment to the indicated row's baseline. Actual counts upward crossings before audit. "
          "Net counts additional captures after reversals. No downward crossings or lost captures occurred here.",
          source="threshold-trace")


def mathtext(s):
    return s.replace("%", r"\%").replace("−", "$-$").replace("&", r"\&")


def tex(key, spec):
    cols = "l"*spec["left"]+"r"*(len(spec["header"])-spec["left"])
    rows = [" & ".join(mathtext(v) for v in row) + r" \\" for row in [spec["header"]]+spec["rows"]]
    star = "*" if key in ("isolation", "factorial", "sensitivity") else ""
    return "\n".join([r"\begin{table"+star+"}[!htbp]", r"\centering",
        r"\caption{"+spec["title"]+r"}\label{tab:"+key+"}", r"\small\setlength{\tabcolsep}{2pt}",
        r"\renewcommand{\arraystretch}{1.15}", r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}"+cols+"@{}}",
        r"\toprule", rows[0], r"\midrule", *rows[1:], r"\bottomrule", r"\end{tabular*}",
        r"\par\smallskip\begin{minipage}{\linewidth}\raggedright\footnotesize "+mathtext(spec["note"])+r"\end{minipage}",
        r"\end{table"+star+"}", ""])


def figure():
    description = ("Change in captures per 100 eligible cases relative to low reform on the same 42,656 cases. "
                   "With reallocation alone, moderate reform reduces capture less than with the response off, "
                   "while strong reform reduces it more. The combined response erases most of the moderate reduction.")
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 636" width="1200" height="636" '
             'role="img" aria-labelledby="heading detail">',
             '<title id="heading">Capture under stronger reforms relative to low reform</title>',
             '<desc id="detail">'+description+'</desc>',
             '<rect width="1200" height="636" fill="white"/>']
    def text(x, y, s, size=27, weight=400, anchor="start", fill="#202d35"):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
                     f'font-family="Arial, sans-serif" fill="{fill}">{escape(s)}</text>')
    def line(x, y, xx, yy, stroke, width=2):
        lines.append(f'<path d="M{x},{y} L{xx},{yy}" stroke="{stroke}" stroke-width="{width}" fill="none"/>')
    def x(v):
        return round(246+5.65*(100+v), 3)
    text(20, 37, "Response", 26, 600)
    text(529, 37, "Change per 100 eligible contests", 26, 600, "middle")
    text(1175, 37, "Estimate [95% interval]", 26, 600, "end")
    line(20, 54, 1175, 54, "#263942")
    for g, (family, label) in enumerate([("moderate", "Moderate reform"), ("strong", "Strong reform")]):
        y = 99+253*g
        text(20, y, label, 29, 700)
        for v in range(-100, 1, 20):
            line(x(v), y+15, x(v), y+186, "#455963" if not v else "#d7dfe0", 2)
        for j, (mode, label) in enumerate([("off", "Off"), ("route", "Reallocation"), ("full", "Combined")]):
            yy = y+45+56*j
            key = f"policy_{family}_{mode}"
            r = C[key, "capture"]
            v, l, u = (float(r[k])*100 for k in ("difference", "lower95", "upper95"))
            color = ("#454c55", "#016264", "#81391e")[j]
            text(20, yy+9, label, 27, 400, "start", color)
            text(1175, yy+9, effect(key), 25, 400, "end", color)
            line(x(0), yy, x(v), yy, color, 5)
            for z in (x(l), x(u)):
                line(z, yy-11, z, yy+11, color, 3)
            line(x(l), yy, x(u), yy, color, 3)
        if g == 0:
            line(20, y+201, 1175, y+201, "#b3bfc0", 1)
    for v in range(-100, 1, 20):
        text(x(v), 581, str(v).replace("-", "−"), 23, 400, "middle")
    text(529, 624, "Percentage points", 25, 400, "middle")
    lines.append("</svg>")
    return "\n".join(lines)+"\n", description


def generate(check=False, render=False):
    main_tables()
    extra_tables()
    OUT.mkdir(exist_ok=True)
    for k, spec in TABLES.items():
        save(OUT/(k+".tex"), tex(k, spec), check)
    svg, alt = figure()
    path = OUT/"Figure_1_reform_effects.svg"
    changed = save(path, svg, check)
    pdf = path.with_suffix(".pdf")
    if render and (changed or not pdf.exists() or path.stat().st_mtime > pdf.stat().st_mtime):
        env = {**os.environ, "SOURCE_DATE_EPOCH": "1798416000", "TZ": "UTC"}
        subprocess.run(["inkscape", path, "--export-type=pdf", "--export-filename="+str(pdf)], check=True, env=env)
    caption = ("Change in eligible capture from low reform, at common freedom 0.60 and with adaptation off. "
               "Each comparison uses the same 600 runs of 80 contests. Brackets and end marks give paired 95% "
               "Monte Carlo intervals. Negative values indicate fewer captures.")
    save(OUT/"figure.tex", "\n".join([r"\begin{figure*}[!htbp]", r"\centering",
        r"\includegraphics[width=0.97\linewidth]{exhibits/Figure_1_reform_effects.pdf}",
        r"\caption{"+mathtext(caption)+r"}\label{fig:reform}", r"\end{figure*}", ""]), check)
    save(OUT/"exhibits.json", json.dumps(dict(tables=TABLES, figure=dict(alt=alt, caption=caption)),
                                       indent=2, ensure_ascii=False)+"\n", check)
    header = "cell,generated,eligible,captured,reforms,enacted,captureAmongEligible,capturePerGenerated,enactmentAmongReforms"
    lines = [header]
    for cell in design():
        k = cell["cell"]
        n, e, c, r, a = (int(value(k, name, col)) for name, col in [("frequency", "denominator"),
                      ("capture", "denominator"), ("capture", "numerator"), ("enactment", "denominator"),
                      ("enactment", "numerator")])
        assert e+r == n and 0 <= c <= e and 0 <= a <= r
        lines.append(",".join(map(str, [k, n, e, c, r, a]+[S[k, m]["estimate"] for m in ("capture", "frequency", "enactment")])))
    save(DATA/"composition.csv", "\n".join(lines)+"\n", check)
    print("Verified" if check else "Generated", len(TABLES), "tables, one figure and", len(lines)-1, "condition denominators.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    generate(args.check, args.render)
