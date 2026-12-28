# Calibration Queue

This queue classifies validation misses and partial overlaps into concrete follow-up actions.

## Category Counts

- `direct-source-moment`: `1`
- `model-tuning`: `1`

| Priority | Category | Report | Metric | Status | Observed | Benchmark | Source Moment | Action |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- |
| P1 | direct-source-moment | source-moments.csv | `procurementSingleBidShare` | source_gap | 0.3431-0.3431 | 0.10-0.25 | procurementSingleBidShare=0.3431 | measure a change using dated exposure and comparable offer coverage in both periods. Keep the frozen award level and bulk action frequency separate |
| P3 | model-tuning | lobby-capture-campaign.csv | `largeDonorDependence` | partial | 0.5796-0.6596 | 0.60-0.80 | fecLargeDonorWeightedShare=0.9457 | inspect remaining campaign/outside rows and tune allocation-to-source concentration only where high-end outside spending is intended |
