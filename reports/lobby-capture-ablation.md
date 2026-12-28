# Lobby Capture Ablation Report

- Generated: `2026-05-05T00:00:00Z`
- Seed: `242`
- Runs per scenario: `40`
- Contests per run: `80`
- Baseline: `Ablation baseline full bundle`

## Distortion Opening Ranking

| Removed component | Total distortion increase | Capture increase | Hidden capture increase | Substitution risk | Comment flooding | Donor Gini | Enforcement capacity |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No beneficial-owner disclosure | 0.1441 | 0.5219 | 0.0586 | 0.2539 | 0.2162 | 0.4073 | 0.5310 |
| No enforcement | 0.1125 | 0.4752 | 0.0344 | 0.2125 | 0.2176 | 0.4038 | 0.0435 |
| No public advocate or blind review | 0.0596 | 0.2868 | -0.0046 | 0.1523 | 0.2491 | 0.4029 | 0.5172 |
| No public financing or vouchers | 0.0085 | 0.0444 | -0.0003 | 0.1603 | 0.2193 | 0.4086 | 0.5016 |
| No anti-astroturf authentication | -0.0013 | 0.0169 | -0.0091 | 0.1500 | 0.2424 | 0.4057 | 0.4979 |
| No cooling-off rules | -0.0066 | -0.0033 | -0.0068 | 0.1505 | 0.2198 | 0.4021 | 0.4959 |

## Full Snapshot

| Scenario | Total distortion | Capture among eligible | Hidden capture | Enactment among reforms | Comment authenticity | Template saturation | Admin cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ablation baseline full bundle | 0.1714 | 0.1356 | 0.0732 | 1.0000 | 0.6707 | 0.3219 | 0.4994 |
| No enforcement | 0.2839 | 0.6109 | 0.1076 | 0.9989 | 0.6712 | 0.3227 | 0.3784 |
| No beneficial-owner disclosure | 0.3155 | 0.6576 | 0.1317 | 0.9977 | 0.6722 | 0.3208 | 0.4512 |
| No public financing or vouchers | 0.1799 | 0.1800 | 0.0728 | 0.9988 | 0.6710 | 0.3213 | 0.4266 |
| No cooling-off rules | 0.1648 | 0.1323 | 0.0664 | 1.0000 | 0.6720 | 0.3187 | 0.4526 |
| No anti-astroturf authentication | 0.1701 | 0.1525 | 0.0640 | 1.0000 | 0.6314 | 0.3240 | 0.4639 |
| No public advocate or blind review | 0.2311 | 0.4224 | 0.0685 | 0.9863 | 0.6732 | 0.3163 | 0.4282 |

## Interpretation Guardrail

The largest modeled distortion opening is `No beneficial-owner disclosure`, with total-distortion change `0.1441`. This is a comparative simulation result, not a causal empirical estimate.
