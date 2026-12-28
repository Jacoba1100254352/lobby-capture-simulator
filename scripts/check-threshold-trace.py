#!/usr/bin/env python3
"""Reconcile the exploratory .60 crossing trace against the frozen, independently summarized runs."""
import csv
from pathlib import Path
import sys

with Path('reports/switching/conditions.csv').open() as f:
    counts = {r['cell']: (int(float(r['numerator'])), int(float(r['denominator'])))
              for r in csv.DictReader(f) if r['metric'] == 'capture'}
with Path(sys.argv[1] if len(sys.argv) > 1 else 'reports/threshold-trace.csv').open() as f:
    rows = list(csv.DictReader(f))
assert [r['regime'] for r in rows] == ['low', 'moderate', 'strong']
for r in rows:
    n = {k: int(v) for k, v in r.items() if v.isdigit()}
    name = r['regime']
    for arm in ('off', 'route', 'full', 'score'):
        if arm == 'score' and name != 'moderate':
            continue  # two exploratory cells outside the frozen grid
        assert counts[f'{name}60_a0_{arm}'] == (n[arm], n['eligible'])
    assert sum(n[k] for k in n if k.isupper()) == n['payments']
    assert n['off'] == n['initialOff'] - n['reversedOff']
    assert n['route'] == n['initialOff'] + n['up'] - n['down'] - n['reversedRoute']
    assert n['route'] == n['off'] + n['routeGain'] - n['routeLoss']
    assert n['score'] == n['off'] + n['scoreGain'] - n['scoreLoss']
    if name != 'strong':
        assert n['up'] == n['upWith'+name.title()+'Shift']
        assert n['amountVsLow'] == n['strategyVsLow'] == n['portfolioVsLow'] == 0
print("All 10 common capture totals and the threshold accounting agree.")
