"""Recompute the review's headline numbers for the isolated and corridor studies.

Usage: python -I report/review_checks/own_check.py <repository root>
Reads archived CSV/JSON rows only; runs no simulations.
"""
import sys
import numpy as np, pandas as pd
R = sys.argv[1]
rng = np.random.default_rng(20261209)
print("== (a) outputs/final snapshot, paired by (profile, seed) ==")
E = pd.read_csv(f"{R}/outputs/final/episode_metrics.csv")
piv = E.pivot_table(index=["profile", "seed"], columns="policy", values="total_vehicle_seconds")
print("policies:", list(piv.columns), "pairs:", len(piv))
dq = [c for c in piv.columns if "DQN" in c.upper()][0]
for base in [c for c in piv.columns if c != dq]:
    d = (piv[dq] - piv[base]).to_numpy()
    bs = np.array([rng.choice(d, d.size).mean() for _ in range(20000)])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f"{dq} - {base}: mean {d.mean():.1f}  ({100*-d.mean()/piv[base].mean():.2f}% of baseline mean)  boot95 [{lo:.0f}, {hi:.0f}]  wins {int((d<0).sum())}/{d.size}")
    # within-profile view
    for prof, g in (piv[dq] - piv[base]).groupby(level=0):
        print(f"     {prof:10s} mean {g.mean():8.1f} wins {(g<0).sum()}/{len(g)}")
print("\n== (b) final_diagnostics landscape, CTM action = switch iff ctm_gap < 0 ==")
L = pd.read_csv(f"{R}/outputs/investigation/final_diagnostics/landscape.csv")
act = lambda g: (g < 0).astype(int)
for panel, g in L.groupby("panel"):
    g = g[g.ctm_gap.notna()]
    ref = act(g.ctm_gap)
    out = [f"{panel} n={len(g)}"]
    for col in ["theory_gap", "arrival_gap", "adb_gap", "count_gap"]:
        h = g[col].notna()
        if h.any(): out.append(f"{col.split('_')[0]} {int((act(g.loc[h, col]) == ref[h]).sum())}/{int(h.sum())}")
    h = g.dqn_action.notna(); out.append(f"dqn {int((g.loc[h,'dqn_action'].astype(int) == ref[h]).sum())}/{int(h.sum())}")
    out.append(f"ctm switch rate {ref.mean():.2f}")
    print("  ".join(out))
I = L[L.panel == "independent"]
ex = I[(I.a == 2) & (I.b == 4)][["age", "tau", "theory_gap", "ctm_gap", "arrival_gap", "dqn_action", "dqn_gap"]].sort_values(["age", "tau"])
print("\nopening example a=2, b=4:\n", ex.to_string(index=False))
nA, nB, L_c, gmin, mu = 2, 4, 5, 8, 0.56
print("tau* formula:", nA * (2*L_c + max(gmin - nB/mu, 0)) / (nA + nB))
th = I[I.theory_gap.notna()]
bad = th[act(th.theory_gap) != act(th.ctm_gap)]
print("theory disagreements:\n", bad[["a", "b", "age", "tau", "threshold", "theory_gap", "ctm_gap"]].to_string(index=False))
B = pd.read_csv(f"{R}/outputs/investigation/final_diagnostics/boundaries.csv")
B = B[B.ctm_has_both_actions]
print("\nboundaries with both actions:", len(B)); print(B.to_string(index=False))
print("\n== (c) corridor held-out 2x2 (research_physics_credit) ==")
H = pd.read_csv(f"{R}/outputs/investigation/research_physics_credit/diagnostics/heldout.csv")
b2 = H.groupby("case").b2_cost.agg(["min", "max"])
print("B2 cost action-independent across all policies/cases: max spread =", float((b2["max"] - b2["min"]).max()), " mean B2 =", H.b2_cost.mean().round(2))
W = H[H.policy.isin(["augmented_global", "derived_global", "augmented_relevant", "derived_relevant"])].pivot_table(index=["training_seed", "case", "rate"], columns="policy", values="network_cost")
fe = ((W.derived_global - W.augmented_global) + (W.derived_relevant - W.augmented_relevant)) / 2
print("mean cost by condition:", W.mean().round(2).to_dict())
print("derived-input main effect: %.1f" % fe.mean(), " per seed:", fe.groupby(level=0).mean().round(1).to_dict(), " per rate:", fe.groupby(level=2).mean().round(1).to_dict())
rb = ((W.augmented_relevant - W.augmented_global) + (W.derived_relevant - W.derived_global)) / 2
print("B2-subtraction main effect: %.1f" % rb.mean(), " per seed:", rb.groupby(level=0).mean().round(1).to_dict())
print("derived/minus-B2 - raw/full: %.1f" % (W.derived_relevant - W.augmented_global).mean())
# cluster bootstrap over training seeds, then cases within rate (descriptive; 3 seeds)
seeds = fe.index.get_level_values(0).unique().to_numpy()
bs = []
for _ in range(5000):
    s = rng.choice(seeds, seeds.size)
    bs.append(np.mean([fe.loc[x].sample(frac=1, replace=True, random_state=int(rng.integers(1e9))).mean() for x in s]))
print("seed-cluster bootstrap 95%% for derived main effect: [%.0f, %.0f]" % tuple(np.percentile(bs, [2.5, 97.5])))
base = H[H.policy.isin(["adb_j1", "fixed_j1", "original_dqn", "archive_local_local", "archive_both_global"])].groupby("policy").network_cost.mean().round(2)
print("same-stream baselines:", base.to_dict())
C = pd.read_csv(f"{R}/outputs/investigation/research_physics_credit/diagnostics/continuations.csv")
c = C[C.case == "archived_partial/2/11"][["policy", "seed", "forced_first", "network_cost", "switch_at", "transferred_before_switch", "main_before_close"]]
print("\nclosing example archived_partial/2/11:\n", c.to_string(index=False))
