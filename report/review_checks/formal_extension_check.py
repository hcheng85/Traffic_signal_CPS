"""Check the formal-verification fork against our own simulator and checkpoint.

Usage:
  python -I report/review_checks/formal_extension_check.py <repository root> \
      <checkout of AbhinavSurendra/Traffic_signal_CPS, branch formal-methods-verification, at 06ce6bb> \
      [output.json]

Reads the fork's archived results. Replays the committed checkpoint outputs/final/dqn.pt in
our CTM on the fork's three prespecified state boxes. Enumerates every legal 16-step schedule
from the fork's congested witness. Recomputes the fixed-time certificate rows with our
simulator. If z3-solver is importable, re-solves the fourteen archived SMT-LIB queries.
Deterministic and CPU-only (about a minute); no training and no new scenarios.
"""
import copy
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
import torch

R, F = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else None
sys.path.insert(0, str(R))
from traffic_cps.core import CTMIntersection, Phase, TrafficConfig  # noqa: E402
from traffic_cps.policies import FixedTime  # noqa: E402
from traffic_cps.rl import load_dqn  # noqa: E402

FV = F / "outputs/investigation/formal_verification"
res = json.loads((FV / "results.json").read_text())
out = {"fork_commit_expected": "06ce6bb", "fork_branch": res["branch"]}

# (a) The fork verified our committed checkpoint.
sha = hashlib.sha256((R / "outputs/final/dqn.pt").read_bytes()).hexdigest()
assert sha == res["checkpoint_sha256"], "the fork verified a different checkpoint"
out["checkpoint_sha256"] = sha
out["archived"] = {
    "ctm_and_kernel_queries": {q["name"]: q["solver_result"] for q in res["smt"]},
    "automaton": {"states": res["automaton"]["reachable_states"], "edges": res["automaton"]["edges"],
                  "max_intervals_without_service": [s["max_intervals_without_service"]
                                                    for s in res["automaton"]["service"]]},
    "cases": {c["name"]: {"status": c["status"],
                          "dqn_margin": str(c["dqn_reachability"]["queue_margin"]),
                          "all_legal": c["all_legal_reachability"]["status"],
                          "first_action_queries": {q["name"]: q["solver_result"] for q in c["initial_action_smt"]}}
              for c in res["cases"]},
}
print(json.dumps(out["archived"], indent=1))

# (b) Our simulator and checkpoint on the fork's boxes. Observed rates and per-step arrivals
# are drawn independently from the rate box, as in the fork's specification.
cfg = TrafficConfig(stochastic_arrivals=False)
policy = load_dqn(str(R / "outputs/final/dqn.pt"), cfg)
rng = np.random.default_rng(20261209)
fl = lambda xs: np.array([float(Fraction(x)) for x in xs])


def start(rho, q, obs_rate, arrivals):
    env = CTMIntersection(cfg)
    env.reset(seed=0, demand=obs_rate, profile="constant", initial_density=rho)
    env.source_queue[:] = q
    env.signal.phase, env.signal.elapsed, env.signal.last_served = Phase.A_GREEN, 8, Phase.A_GREEN
    seq = iter(arrivals)
    env.arrival_intensity = lambda t=None: next(seq)
    return env


out["replay"] = {}
for c in res["cases"]:
    lo, hi = fl(c["initial_box"]["lo"]), fl(c["initial_box"]["hi"])
    rlo, rhi = fl(c["rate_box"]["lo"]), fl(c["rate_box"]["hi"])
    H, n = c["horizon_steps"], 3000
    switched, worst_gap, worst_q, corner_q = 0, -np.inf, 0.0, None
    for i in range(n):
        if i == 0:  # the fork's upper corner with constant upper-bound arrivals
            x, obs, arr = hi, rhi, [rhi] * H
        else:
            x = rng.uniform(lo, hi)
            obs, arr = rng.uniform(rlo, rhi), [rng.uniform(rlo, rhi) for _ in range(H)]
        env = start(x[:20].reshape(2, 10), x[20:], obs, arr)
        qmax, any_switch = env.source_queue.max(), False
        for _ in range(H):
            with torch.no_grad():
                g = policy.net(torch.as_tensor(env.observation(), dtype=torch.float32)).numpy()
            a = policy.act(env)
            any_switch |= a == 1
            worst_gap = max(worst_gap, float(g[1] - g[0]))
            env.step(a)
            qmax = max(qmax, env.source_queue.max())
        if i == 0:
            corner_q = env.source_queue.copy()
            ref = np.array(c["corner_replay"]["trace"][-1]["float_queues"])
            assert np.allclose(corner_q, ref, atol=1e-9), (c["name"], corner_q, ref)
        switched += int(any_switch)
        worst_q = max(worst_q, float(qmax))
    out["replay"][c["name"]] = {"samples": n, "runs_with_any_switch": switched,
                               "max_switch_minus_keep_score": round(worst_gap, 4),
                               "max_queue": round(worst_q, 6), "corner_final_queues": corner_q.round(6).tolist()}
    print(c["name"], out["replay"][c["name"]])

# (c) Every legal schedule from the congested witness (all cells at jam, queues 42, arrivals 0.2).
cong = next(c for c in res["cases"] if c["name"] == "congested_box")
hi, rhi = fl(cong["initial_box"]["hi"]), fl(cong["rate_box"]["hi"])
root = start(hi[:20].reshape(2, 10), hi[20:], rhi, [])
root.arrival_intensity = lambda t=None: rhi.copy()
counts = {"schedules": 0}


def dfs(env, k, peak):
    if k == cong["horizon_steps"]:
        counts["schedules"] += 1
        return peak
    best = np.full(2, np.inf)
    for a in np.flatnonzero(env.signal.legal_actions()):
        e = copy.deepcopy(env)
        e.arrival_intensity = lambda t=None: rhi.copy()
        e.step(int(a))
        best = np.minimum(best, dfs(e, k + 1, np.maximum(peak, e.source_queue)))
    return best


least_peak = dfs(root, 0, root.source_queue.copy())
out["congested_all_schedules"] = {"legal_schedules": counts["schedules"],
                                  "least_peak_queue_per_approach": least_peak.round(6).tolist()}
assert least_peak[1] > cfg.boundary_queue_limit
print("congested witness:", out["congested_all_schedules"])

# (d) Fixed-time certificate rows recomputed with our simulator (fixed 24 s green from reset,
# constant upper-bound arrivals, saturation 3% lower: the monotone upper envelope).
cert = pd.read_csv(F / "outputs/certification/fixed_time_certificate.csv")
rows = []
for (H, eps), g in cert.groupby(["horizon_s", "eps"]):
    best = g[g.spill_robustness >= 0].lam.max()
    for lam in (best, round(best + 0.005, 3)):
        row = g[np.isclose(g.lam, lam)].iloc[0]
        c2 = TrafficConfig(stochastic_arrivals=False, saturation_rate=0.56 * 0.97, horizon=int(H))
        env = CTMIntersection(c2)
        env.reset(seed=0, demand=[lam * (1 + eps)] * 2, profile="constant")
        ft, qmax = FixedTime(24), 0.0
        for _ in range(int(H)):
            env.step(ft.act(env))
            qmax = max(qmax, env.source_queue.max())
        assert abs(qmax - row.max_queue_hi) < 1e-6, (H, eps, lam, qmax, row.max_queue_hi)
        rows.append({"horizon_s": int(H), "eps": eps, "lam": lam, "max_queue": round(float(qmax), 4)})
    print(f"H={H} eps={eps}: certified {best:.3f}", rows[-2:])
out["fixed_time_certificate"] = rows

# (e) Ramp-corridor values quoted in the report (archived only; the ramp model is not in this repository).
b = pd.read_csv(F / "outputs/investigation/ramp_corridor/benchmark.csv").set_index("config")
m = pd.read_csv(F / "outputs/investigation/ramp_corridor/means.csv").set_index(["regime", "config"])
out["ramp"] = {"meter_0.15_t_ramp_full_s": float(b.loc["meter 0.15 veh/s", "t_ramp_full"]),
               "meter_0.15_t_first_j2_block_s": float(b.loc["meter 0.15 veh/s", "t_first_j2_block"]),
               "meter_0.15_t_first_j1_block_s": float(b.loc["meter 0.15 veh/s", "t_first_j1_block"]),
               "heavy_open_vehicle_time": float(m.loc[("heavy", "open"), "vehicle_time"]),
               "heavy_u0.15_override_vehicle_time": float(m.loc[("heavy", "u=0.15+override"), "vehicle_time"]),
               "heavy_open_street": float(m.loc[("heavy", "open"), "street_vehicle_time"]),
               "heavy_u0.15_override_street": float(m.loc[("heavy", "u=0.15+override"), "street_vehicle_time"])}
print("ramp:", out["ramp"])

# (f) Optional solver replay of the archived SMT-LIB queries.
try:
    import z3
except ImportError:
    out["z3_replay"] = "skipped: z3-solver not installed"
else:
    expected = dict(out["archived"]["ctm_and_kernel_queries"])
    for c in out["archived"]["cases"].values():
        expected.update(c["first_action_queries"])
    got = {}
    for name, want in sorted(expected.items()):
        s = z3.Solver()
        s.from_file(str(FV / "smt" / f"{name}.smt2"))
        got[name] = str(s.check())
        assert got[name] == want, (name, got[name], want)
    out["z3_replay"] = {"version": z3.get_version_string(), "results": got}
print("z3:", out["z3_replay"])

if OUT:
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print("wrote", OUT)
