#!/usr/bin/env python3
"""A level and a reform effect have incompatible units even if their numerical values coincide."""
from pathlib import Path
import runpy

root = Path(__file__).resolve().parents[1]
api = runpy.run_path(str(root/"scripts/validate-reports.py"))
benchmarks = api["read_parameter_map"](root/"data/calibration/parameter-map.csv")
target, = [r for r in benchmarks if r["metric"] == "procurementSingleBidShare"]
for v, relation in [(47/137, "outside"), (.1098, "inside")]:
    result, = api["validate_source_moments"](Path("source-moments.csv"), [target], {target["metric"]: v})
    assert result["status"] == "source_gap" and relation in result["validationNote"]
    assert result["observedMin"] == f"{v:.4f}"
    other = {**target, "key": "same-unit-benchmark"}
    level, = api["validate_source_moments"](Path("source-moments.csv"), [other], {target["metric"]: v})
    assert level["status"] == ("miss" if relation == "outside" else "fit")
missing, = api["validate_source_moments"](Path("source-moments.csv"), [target], {})
assert missing["status"] == "unknown"
print("A level cannot validate a change. Numeric range, missingness and same-unit checks passed.")
