# Lobby Capture Ablation Report

- Generated: `2026-05-05T00:00:00Z`
- Seed: `242`
- Runs per scenario: `40`
- Contests per run: `80`
- Baseline: `Ablation baseline full bundle`

## Distortion Opening Ranking

| Removed component | Total distortion increase | Capture increase | Hidden capture increase | Substitution risk | Comment flooding | Donor Gini | Enforcement capacity |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No beneficial-owner disclosure | 0.1435 | 0.5204 | 0.0585 | 0.2539 | 0.2163 | 0.4071 | 0.5310 |
| No enforcement | 0.1119 | 0.4732 | 0.0344 | 0.2125 | 0.2176 | 0.4039 | 0.0435 |
| No public advocate or blind review | 0.0590 | 0.2831 | -0.0047 | 0.1524 | 0.2490 | 0.4034 | 0.5173 |
| No public financing or vouchers | 0.0084 | 0.0447 | -0.0004 | 0.1603 | 0.2193 | 0.4088 | 0.5018 |
| No anti-astroturf authentication | -0.0014 | 0.0184 | -0.0093 | 0.1498 | 0.2424 | 0.4051 | 0.4978 |
| No cooling-off rules | -0.0074 | -0.0082 | -0.0068 | 0.1506 | 0.2197 | 0.4024 | 0.4963 |

## Full Snapshot

| Scenario | Total distortion | Capture among eligible | Hidden capture | Enactment among reforms | Comment authenticity | Template saturation | Admin cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ablation baseline full bundle | 0.1727 | 0.1395 | 0.0733 | 1.0000 | 0.6709 | 0.3216 | 0.4998 |
| No enforcement | 0.2847 | 0.6127 | 0.1076 | 0.9989 | 0.6713 | 0.3224 | 0.3788 |
| No beneficial-owner disclosure | 0.3163 | 0.6599 | 0.1317 | 0.9978 | 0.6719 | 0.3216 | 0.4517 |
| No public financing or vouchers | 0.1811 | 0.1842 | 0.0729 | 0.9989 | 0.6709 | 0.3216 | 0.4270 |
| No cooling-off rules | 0.1653 | 0.1313 | 0.0664 | 1.0000 | 0.6722 | 0.3184 | 0.4533 |
| No anti-astroturf authentication | 0.1714 | 0.1579 | 0.0640 | 1.0000 | 0.6318 | 0.3232 | 0.4643 |
| No public advocate or blind review | 0.2318 | 0.4225 | 0.0686 | 0.9863 | 0.6731 | 0.3166 | 0.4287 |

## Interpretation Guardrail

The largest modeled distortion opening is `No beneficial-owner disclosure`, with total-distortion change `0.1435`. This is a comparative simulation result, not a causal empirical estimate.
