"""Recompute the review's four-approach and observed-demand numbers.

Usage: python -I report/review_checks/teammate_check.py <checkout of feature/four-approach-ngsim-extension at fcbf4c4>
Reads archived CSV/JSON rows only; runs no simulations.
"""
import sys, json
import pandas as pd, numpy as np
R = sys.argv[1]
eq = pd.read_csv(f"{R}/outputs/extension/four_approach/equivalence.csv")
print("== equivalence ==")
for (arr, pol), g in eq.groupby(["arrivals", eq.policy.str.split().str[0]]):
    print(arr, pol, "n=%d" % len(g), "ratio mean=%.3f min=%.3f max=%.3f" % (g.ratio_four_over_two.mean(), g.ratio_four_over_two.min(), g.ratio_four_over_two.max()),
          "identical trace=%d/%d" % (g.identical_phase_trace.sum(), len(g)))
det = eq[eq.arrivals == "deterministic"]
print("deterministic max |ratio-2| =", (det.ratio_four_over_two - 2).abs().max())
em = pd.read_csv(f"{R}/outputs/extension/four_approach/episode_metrics.csv")
print("\n== paired diffs (held-out seeds) ==")
piv = em.pivot_table(index=["scenario", "seed"], columns="policy", values="total_vehicle_seconds")
for sc in piv.index.get_level_values(0).unique():
    p = piv.loc[sc]
    fx = [c for c in p.columns if c.startswith("Fixed")][0]
    ps = [c for c in p.columns if c.startswith("Pressure-sum")][0]
    pm = [c for c in p.columns if c.startswith("Pressure-max")][0]
    d1 = p[pm] - p[fx]; d2 = p[pm] - p[ps]
    print(f"{sc:14s} n={len(p):2d} max-fixed {d1.mean():8.1f} wins {int((d1<0).sum())}/{len(d1)} | max-sum {d2.mean():7.1f} +/- {1.96*d2.std(ddof=1)/np.sqrt(len(d2)):6.1f} wins {int((d2<0).sum())}/{len(d2)}")
print("signal_safety_sat all:", em.signal_safety_sat.all(), " max mass residual:", em.max_mass_balance_residual.max(), " episodes:", len(em))
ov = em[em.scenario == "overloaded"]
print("overloaded queue_capacity violated frac:", 1 - ov.queue_capacity_sat.mean(), "service_window all:", em.service_window_sat.all())
c = pd.read_csv(f"{R}/outputs/extension/four_approach_arrival/cases.csv")
print("\n== four-approach arrival cases ==", c.shape)
print(list(c.columns))
s = json.load(open(f"{R}/outputs/extension/four_approach_arrival/summary.json"))
print(json.dumps(s, indent=1)[:2500])
