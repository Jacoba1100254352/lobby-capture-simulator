#!/usr/bin/env python3
"""An all-reform run has no conditional rate. A zero-capture run with opportunities has one."""
import csv
from pathlib import Path
import runpy
import tempfile

here = Path(__file__).resolve().parent
check = runpy.run_path(str(here / "validate-reports.py"))
table = runpy.run_path(str(here / "generate-paper-tables.py"))
measures = ("hiddenInfluenceShare hiddenCaptureIndex totalInfluenceDistortion substitutionRisk "
            "visibleLobbyingSpendShare networkOpacityIndex venueShiftNetworkLoad intermediaryCentrality "
            "procurementNetworkExposure revolvingDoorBridgeIndex commentNetworkLoad designLoss").split()
base = {**dict.fromkeys(measures, "0.21"), "scenarioKey": "open-access-lobbying", "observedCaptureRate": "0.20"}
zero = {**base, "scenarioKey": "zero", "observedCaptureRate": "0"}
missing = {**base, "scenarioKey": "all-reform", "observedCaptureRate": "", "totalInfluenceDistortion": "", "designLoss": ""}
with tempfile.TemporaryDirectory() as tmp:
    report = Path(tmp) / "checks.csv"
    with report.open("w", newline="") as target:
        write = csv.DictWriter(target, fieldnames=base)
        write.writeheader()
        write.writerows((base, zero, missing))
    _, observed, unknown = check["audit_substitution_warnings"]([report])
    assert observed["status"] == "improved" and observed["observedCaptureDelta"] == "-0.2000"
    assert unknown["status"] == "undefined"
    for key in ("observedCaptureDelta", "totalInfluenceDistortionDelta", "warningScore", "designLoss"):
        assert unknown[key] == ""
    assert check["substitution_status"](zero, missing) == "undefined"
    benchmark = dict(key="eligible", metric="observedCaptureRate", min="0", max=".5",
                     source="fixture", observable="eligible", notes="")
    result, = check["validate_report"](report, [benchmark])
    assert result["validatedRows"] == "2" and "undefined=1" in result["validationNote"]
    assert result["observedMin"] == "0.0000" and result["observedMax"] == "0.2000"
for fmt in ("float3", "float4", "float3ci", "signed4", "delta4"):
    spec = {"source": "observedCaptureRate", "format": fmt}
    assert table["render_cell"](spec, missing, base) == "n/a"
assert table["render_cell"](spec, zero, missing) == "n/a"
assert table["render_cell"](spec, zero, base) == "-0.2000"
assert table["render_cell"]({"source": "observedCaptureRate", "format": "float3"}, zero, None) == "0.000"
assert table["render_cell"]({"source": "designLoss", "format": "float3"}, missing, None) == "n/a"
print("Undefined rates stayed out of benchmarks and warnings. Zero events with opportunities were retained.")
