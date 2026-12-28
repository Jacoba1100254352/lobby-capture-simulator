#!/usr/bin/env python3
"""Map article results to row keys, denominators, units and uncertainty, without hand-entering estimates."""
import argparse
import csv
import io
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports/article-claim-evidence.csv"
S = "reports/switching/"
PRIMARY = "moderate60_a0_"
HISTORY = "data/replication/legacy-v1/lobby-capture-"
HEAD = ("section", "claim", "source", "rowOrCalculation", "population", "unit", "estimate", "lower95", "upper95", "uncertaintyOrLimit")


def rows(path):
    with (ROOT / path).open(newline="") as f:
        return list(csv.DictReader(f))


def render():
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEAD)

    def emit(section, label, source, key, population, unit, estimate, scope, lo="", hi=""):
        if not (ROOT / source).is_file():
            raise ValueError(source)
        writer.writerow([section, label, source, key, population, unit, estimate, lo, hi, scope])

    contrasts = {(r["contrast"], r["metric"]): r for r in rows(S+"contrasts.csv")}
    counts = {r["cell"]: r for r in rows(S+"composition.csv")}
    conditions = {(r["cell"], r["metric"]): r for r in rows(S+"conditions.csv")}
    units = {"capture": "percentage points of eligible contests", "frequency": "percentage points of all contests",
             "eligibleVisible": "percentage points of eligible net spending", "enactment": "percentage points of reforms",
             "reroutedDollars": "percentage points of gross spending", "hidden": "index per run",
             "interest": "public interest score per eligible contest", "benefit": "benefit per eligible contest",
             "distortion": "pooled distortion index", "policy": "policy distortion score per eligible contest",
             "net": "model units per run", "gross": "model units per run", "closing": "model units per run",
             "blocked": "model units per run", "setup": "model units per run"}

    def effect(section, label, key, metric="capture", sign=1):
        r = contrasts[key, metric]
        unit = units[metric]
        factor = (100 if unit.startswith("percentage") else 1)*sign
        expression = r["expression"]
        arms = [t[1:] for t in expression.split()]
        if any(int(counts[a]["generated"]) != 48000 for a in arms):
            raise ValueError(key)
        denominator = "600 paired runs"
        if metric in ("capture", "interest", "benefit", "policy", "enactment", "frequency"):
            col = {"enactment": "reforms", "frequency": "generated"}.get(metric, "eligible")
            denominator += ", " + "/".join(dict.fromkeys(counts[a][col] for a in arms))+" "+col+" per condition"
        key_expr = f"{key}, {metric}, " + ("negative of " if sign < 0 else "") + "("+expression+")"
        limits = ["lower95", "upper95"] if sign == 1 else ["upper95", "lower95"]
        def val(field):
            return f"{float(r[field])*factor:.8f}" if r[field] else ""
        emit(section, label, S+"contrasts.csv", key_expr, denominator, unit, val("difference"),
             "Paired run-level Monte Carlo interval conditional on model inputs. No adjustment for multiple contrasts.",
             *(val(k) for k in limits))

    frozen = "Descriptive accounting of frozen simulated events. These rows have no paired intervention interval."
    source = HISTORY+"campaign.csv"
    v, = [r for r in rows(source) if r["scenarioKey"] == "democracy-vouchers"]
    for label, num, den in (("Vouchers C/N", int(v["capturedContests"]), int(v["totalContests"])),
                            ("Vouchers C/E", int(v["capturedContests"]), int(v["totalContests"])-int(v["antiCaptureReforms"])),
                            ("Vouchers A/R", int(v["enactedAntiCaptureReforms"]), int(v["antiCaptureReforms"]))):
        emit("S1", label, source, v["scenarioKey"], f"{num}/{den}", "fraction", f"{num/den:.9f}", frozen)
    source = HISTORY+"mechanism-comparison.csv"
    legacy = {r["scenarioKey"]: r for r in rows(source)}
    pair = [legacy["comparison-moderate-multichannel-"+k] for k in ("substitution","no-substitution")]
    for metric in ("C/N", "C/E"):
        ratios = [(int(r["capturedContests"]), int(r["totalContests"]) -
                   (int(r["antiCaptureReforms"]) if metric == "C/E" else 0)) for r in pair]
        emit("S1", "Moderate package difference "+metric, source, " minus ".join(r["scenarioKey"] for r in pair),
             " minus ".join(f"{c}/{n}" for c,n in ratios), "difference in fractions",
             f"{ratios[0][0]/ratios[0][1] - ratios[1][0]/ratios[1][1]:.9f}", frozen)
    for arm, name in [("off", "Off"), ("route", "Reallocation"), ("score", "Scores"), ("full", "Combined")]:
        k = PRIMARY+arm
        r = counts[k]
        for rate, n, d in (("C/E","captured","eligible"), ("C/N","captured","generated"), ("A/R","enacted","reforms")):
            emit("Table 1", name+" "+rate, S+"composition.csv", k, r[n]+"/"+r[d], "percent",
                 f"{100*int(r[n])/int(r[d]):.7f}" if int(r[d]) else "",
                 "Pooled descriptive rate. Use paired intervals for differences.")
        if arm != "off":
            for metric in ("capture", "frequency", "eligibleVisible", "interest", "benefit", "hidden", "distortion", "policy"):
                effect("Table 1 and text", name+" minus off", k, metric)
    for key, label in (("route_x_score", "Interaction of reallocation and scores"),
                       ("full_minus_score", "Reallocation with scores already active"),
                       ("full_minus_route", "Scores with reallocation already active")):
        effect("Table 1 and text", label, key)
    for regime in ("moderate", "strong"):
        prefix = "policy_"+regime+"_"
        for arm in ("off", "route", "full"):
            effect("Figure 1", "Reduction under "+regime+" relative to low, "+arm, prefix+arm, sign=-1)
            if arm != "off":
                effect("Figure 1", "Erosion of "+regime+" advantage, "+arm, prefix+"x_"+arm)
    for k, m in contrasts:
        if m != "capture" or k.startswith("policy_") or k in {"route_x_score", "full_minus_score", "full_minus_route", "route_minus_score"}:
            continue
        if "_x_" in k:
            effect("Table 2 and S2", "Interaction on eligible capture", k)
        elif k.startswith(("low20", "low35", "moderate45", "moderate60", "strong90")):
            if not k.startswith(PRIMARY) or k.endswith("placebo"):
                effect("Table 2 and S2", "Response minus off", k)
        else:
            effect("Table 3, S3, S4 and text", "Sensitivity, response minus matched off", k)
    effect("Case composition", "Reform-heavy reallocation", "heavy_route", "frequency")
    for m in ("opening", "clients", "gross", "blocked", "closing", "reroutedDollars"):
        r = conditions[PRIMARY+"route", m]
        emit("S3", "Reallocation", S+"conditions.csv", PRIMARY+"route, "+m, "600 runs",
             "fraction of gross spend" if m == "reroutedDollars" else "model units per run", r["estimate"],
             "Descriptive. Across-run SD "+r["runSD"])
    for k in ("equal_a1_full", "moderate60_a1_full", "fee25_route", "fee50_route"):
        for m in ("gross", "net", "setup", "closing"):
            effect("S3", "Budget response relative to off", k, m)
    for r in rows(S+"flips.csv"):
        if r["cell"] in (PRIMARY+"route","low20_a1_route") and int(r["eligible"]):
            for direction in ("gained", "lost"):
                emit("Decision changes", "Captures "+direction, S+"flips.csv", r["cell"]+", "+r["arena"],
                     r["eligible"]+" eligible", "cases", r[direction], "Matched observations on realized tapes.")
    for r in rows(S+"pairing.csv"):
        if r["cell"] in (PRIMARY+"route", PRIMARY+"full", "sequential_a0_route", "sequential_a0_full"):
            emit("Common worlds", "Matching contest sequences", S+"pairing.csv", r["cell"]+", caseHash",
                 r["runs"]+" runs", "pairs", r["caseHash"], "Exact agreement of recorded sequence fingerprints.")
    source = "reports/threshold-trace.csv"
    trace = {r["regime"]: r for r in rows(source)}
    for regime, r in trace.items():
        for m in ("belowWithin02", "up", "down", "upWithLowShift", "upWithModerateShift", "routeGain",
                  "reversedOff", "reversedRoute", "overlap", "newTogether", "pressureOff", "routeIncrement"):
            emit("S5", "Threshold replay", source, regime+", "+m, r["eligible"]+" eligible",
                 "mean pressure" if m in {"pressureOff","routeIncrement"} else "cases", r[m],
                 "Exploratory replay using the same cases and shocks. No independent test.")
    low, mod = trace["low"], trace["moderate"]
    delta = int(mod["up"])-int(low["up"])
    baseline = ((int(mod["upWithLowShift"])-int(low["up"]))+(int(mod["up"])-int(low["upWithModerateShift"])))/2
    emit("S5", "Baseline contribution to extra upward crossings", source, "symmetric average across both sets of increments",
         str(delta)+" additional upward crossings", "percent", f"{100*baseline/delta:.8f}",
         "Post-result arithmetic decomposition before enforcement.")
    source = "reports/switching/without-awards.json"
    removal = json.loads((ROOT/source).read_text())
    for stage in ("pilot", "fresh"):
        v = removal[stage]
        emit("S4", "Rows identical after physically removing award inputs", source, stage,
             f"{removal['cells']} conditions by {v['runs']} runs", "run records", v["identicalRows"], "Exact replay at zero weight.")
    source = "reports/procurement-bridge-sensitivity.json"
    bridge = json.loads((ROOT/source).read_text())
    for item in ("withinFY2024", "falseFirewall", "falseProtest", "single", "undocumentedZeros"):
        emit("Procurement", "Historical input coding", source, item, f"{bridge['awards']} frozen rows",
             "rows", bridge[item], "Presence of a code is distinct from evidence for the underlying event.")
    price = bridge["priceByOffers"]
    emit("Procurement", "One offer among legacy price-only rows", source, "priceByOffers, 1",
         f"{sum(price.values())} flagged rows", "rows", price["1"], "Independent selection evidence is unavailable.")
    emit("Procurement", "One offer among informative counts", source, "single / (awards - undocumentedZeros)",
         f"{bridge['awards']-bridge['undocumentedZeros']} supported counts", "percent",
         f"{100*bridge['single']/(bridge['awards']-bridge['undocumentedZeros']):.7f}",
         "Frozen level, distinct from the change following a reform.")
    source = "data/replication/epa/reconciliation.json"
    epa = json.loads((ROOT/source).read_text())["comparison"]
    for field in ("matched", "samOnly", "usaOnly", "updatedDayDifferent", "updatedAfterUSASnapshot"):
        emit("Procurement", "EPA FY2024 signed action crosswalk", source, field, "SAM and USAspending", "actions",
             epa[field], "Source-defined census. Shared upstream reporting.")
    for field in ("signed", "amount", "recipientUEI", "competition", "offers", "solicitation"):
        for item in ("bothMissing", "differentKnown"):
            emit("Procurement", field, source, item, str(epa["matched"])+" matched actions", "pairs",
                 epa["fields"][field][item], "Unknown information is counted separately.")
    panel = "data/calibration/first-wave/substitution-estimation-panel.csv"
    rank = runpy.run_path(str(ROOT/"scripts/audit-substitution-comparison.py"))["legacy_source_alias"](rows(panel))
    emit("Identification", "Exposure and reporting-source interactions coincide", panel, "legacy_source_alias",
         str(rank["primaryObservations"])+" actor-quarters", "rank of five columns", rank["exactRank"], "Causal contrast unidentified.")
    source = "data/replication/comments/coverage.csv"
    for r in rows(source):
        emit("Comment pilot", "Complete primary records", source, r["proposal"], r["sampled"]+" of "+r["posted"],
             "submissions", r["completePrimary"], "Response and adoption both bounded from 0 to 1. No independent coding.")
    source = "data/calibration/first-wave/comment-pto-model-review.json"
    training = json.loads((ROOT/source).read_text())["comparison"]
    emit("Training case", "Mixer input in the proposal and final technical report", source,
         "A2_Aux Load J25, response PDF pp. 557-558, final RIA pp. 236-237", training["vehicleId"],
         "reported percentages", f"{training['proposalPercent']} to {training['finalPercent']}",
         "Proposal formula checked. Final workbook calculation and causal attribution unresolved.")
    return out.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    text = render()
    if ap.parse_args().check:
        if OUTPUT.read_bytes() != text.encode():
            raise ValueError("Stale claim table")
    else:
        OUTPUT.write_text(text)
    print(len(text.splitlines())-1, "claim and source records")


if __name__ == "__main__":
    main()
