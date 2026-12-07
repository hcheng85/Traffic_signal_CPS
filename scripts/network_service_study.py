"""Independent conditional CTM and partial-release comparison, plus shared imitation labels."""
import argparse
import copy
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from network_counterfactual import batch_values, prescribed
from scripts.network_theory_study import block, ctm_costs
from traffic_cps.arrival_rule import ArrivalCurveRule
from traffic_cps.network import A1, A2, B1, B2, Corridor, SINKS
from traffic_cps.network_service import ballistic, fixed_offset, imitation_observation, partial_plans
from traffic_cps.network_theory import fixed_green_windows, queue_costs
from traffic_cps.planner import _patterns, schedule_actions
from traffic_cps.policies import FixedTime

H = 40
EPS = 1e-8
FIXED = FixedTime(24)
MODES = ("local", "augmented", "derived")
ROOT = Path(__file__).resolve().parents[1]


@dataclass
class Case:
    panel: str
    group: str
    member: str
    env: Corridor

    @property
    def name(self):
        return f"{self.panel}/{self.group}/{self.member}"


@lru_cache(maxsize=None)
def schedules(age, gmin, gmax, clearance, green):
    raw = _patterns(age, H, gmin, gmax, clearance, 1)
    return np.where(raw < 0, -1, np.where(raw == 0, green, 1-green)).astype(np.int8)


def teacher(env):
    """40 s conditional CTM optimal branches and actual schedule patterns."""
    cfg = env.cfg
    signal = env.signals[0]
    s1 = schedules(signal.elapsed, cfg.green_min, cfg.green_max, cfg.yellow + cfg.all_red,
                   signal.green_approach)
    s2, _ = prescribed(env, H)
    served = np.stack((s1, np.broadcast_to(s2, s1.shape)), axis=-1)
    costs, _ = batch_values(env, served, H)
    indices = winners(costs, s1)
    return costs[indices], s1[indices]


def winners(values, plans):
    first_keep = plans[:, 0] >= 0
    return [np.flatnonzero(mask)[np.argmin(values[mask])] for mask in (first_keep, ~first_keep)]


def initial(profile, side, offset, downstream=(), age=12):
    env = Corridor(offset=offset)
    env.signals[0].elapsed = age
    env.density[A1, ::-1][:len(profile)] = np.asarray(profile) / env.cfg.dx
    env.density[A2, ::-1][:len(downstream)] = np.asarray(downstream) / env.cfg.dx
    env.density[B1] = block(env.cfg, env.cfg.dx * env.cfg.n_cells, side, env.cfg.jam_density)
    return env


def dry_panel():
    # Profiles are ordered by ballistic stop-line arrival step in vehicle units.
    # No member or group is sampled for training.
    shapes = (
        ((0, .55, .55, .27), 3.2, (), 12),
        ((0, 0, .55, .55, .55, .55), 3.8, (), 11),
        ((0, .38, 0, 0, .50, .32), 2.7, (), 12),
        ((0, 0, 0, .52, .49, 0, .44), 4.7, (), 10),
        ((.27, .43, 0, .30, .44), 1.6, (.34,), 15),
        ((0, 0, .51, 0, .48, .41), 4.3, (.42,), 12),
        ((0, 0, 0, 0, .55, .55, .34), 2.4, (0, .25, 0, .30), 8),
        ((0, .51, .37, 0, .45, .30), 3.6, (.23, .24, 0, .22), 13),
    )
    offsets = (0, 7, 9, 11, 13, 16, 41, 44, 47)
    for index, (profile, side, downstream, age) in enumerate(shapes):
        for offset in offsets:
            yield Case("dry", str(index), str(offset), initial(profile, side, offset, downstream, age))


def supply_panel():
    for index, (profile, side) in enumerate((((.48, .50, .32), 2.6),
                                              ((0, .52, .52, .48, .40), 4.2))):
        for offset in (0, 8, 13, 21, 43):
            for col in ((1, 3), (2, 6)):
                for arrangement in (0, 1):
                    env = initial(profile, side, offset)
                    env.density[A2, [0, *col]] = [.13, *([.14, .05] if arrangement == 0 else [.05, .14])]
                    yield Case("residual_supply", f"{index}_{offset}_{col[0]}", str(arrangement), env)


def roller(seed, count, horizon):
    for index in range(count):
        rng = np.random.default_rng([seed, index, 151206])
        rates = (0.08, 0.16, 0.23)[index % 3]
        rates = (rates,)*3 if index < 6 else (.38, .055, .12)
        env = Corridor(rates=rates, offset=int(rng.integers(58)))
        arrivals = rng.poisson(rates, (horizon, 3)).astype(float)
        yield index, env, arrivals


def visited(seed, panel, count=9):
    for index, env, arrivals in roller(seed, count, 240):
        policy = FIXED if index % 2 == 0 and index < 6 else ArrivalCurveRule()
        for t, a in enumerate(arrivals):
            if t >= 30 and t % 7 == 0 and env.signals[0].legal_actions().all():
                yield Case(panel, str(index), str(t), copy.deepcopy(env))
            env.step((policy.act(env.view(0)), FIXED.act(env.view(1))), a)


def training_cases():
    rng = np.random.default_rng(141516)
    for idx in range(64):
        n = int(rng.integers(1, 8))
        profile = rng.uniform(.25, .558, n) * (rng.random(n) > .23)
        if not profile.any():
            profile[0] = .43
        side = float(rng.uniform(1., 5.5))
        age = int(rng.integers(8, 19))
        front = int(np.flatnonzero(profile)[0])
        # Same upstream profile in all five timing variants.
        closing_offset = 24 - 10 - front
        reopening_offset = 58 - 10 - front
        offsets = (int(rng.integers(5)), closing_offset - 2, closing_offset + 1,
                   reopening_offset - 1, reopening_offset + 1)
        for offset in offsets:
            yield Case("train_dry", str(idx), str(offset), initial(profile, side, offset, age=age))
        if idx % 2 == 0:
            for level in (.085, .125, .15):
                env = initial(profile, side, offsets[0], age=age)
                env.density[A2] = level
                yield Case("train_supply", str(idx), str(level), env)
    yield from visited(15101, "train_visited")


def reference_release(case):
    """Compare independent release model and CTM with common schedules."""
    env = case.env
    cfg = env.cfg
    age = env.signals[0].elapsed
    s1 = schedules(age, cfg.green_min, cfg.green_max, 5, 0)
    offset = fixed_offset(env.signals[1])
    phase = (np.arange(H) + offset) % 58
    service = np.where(phase < 24, 0, np.where((29 <= phase) & (phase < 53), 1, -1))
    s2 = np.broadcast_to(service, s1.shape)
    np.testing.assert_array_equal(service, prescribed(env, H)[0])
    side = env.density[B1].sum() * cfg.dx
    a, d = (ballistic(env.density[i], cfg, H) for i in (A1, A2))
    theory, _, flows = queue_costs(a, side, s1, s2, cfg.n_cells, downstream_arrivals=d,
                                   return_flows=True)
    ctm, _, blocked = ctm_costs(cfg, env.density, s1, s2)
    reduced = partial_plans(age, side, H, cfg.green_min, cfg.green_max, 5, cfg.saturation_rate)
    lookup = {pattern.tobytes(): i for i, pattern in enumerate(s1)}
    subset = np.asarray([lookup[pattern.tobytes()] for pattern in reduced])
    # Compare against CTM optimal continuations conditional on each first duration.
    first_green_seconds = (s1 < 0).argmax(axis=1)
    first_green_seconds[~(s1 < 0).any(axis=1)] = H
    tw, cw = winners(theory, s1), winners(ctm, s1)
    rw, sw = (subset[winners(costs[subset], reduced)] for costs in (theory, ctm))
    def gap(v, idx):
        return float(v[idx[1]] - v[idx[0]])
    def action(delta):
        return int(delta < -EPS)
    rg, cg = gap(theory, rw), gap(ctm, cw)
    best_t = cw[action(cg)]
    best_r = rw[action(rg)]
    b2_capacity = cfg.saturation_rate * cfg.dt
    window = fixed_green_windows(offset, end=H)[0]
    closes = int(min(window[1], H))
    first_window_exits = flows[1][best_t, :closes].sum()
    row = dict(case=case.name, group=case.group, offset=offset, age=age,
               a1_mass=a.sum(), a2_initial=d.sum(), b1_mass=side,
               first_front=int(np.flatnonzero(a)[0]), window_open=window[0], window_close=window[1],
               saturation=b2_capacity, ctm_gap=cg, full_queue_gap=gap(theory, tw),
               partial_theory_gap=rg, same_plan_ctm_gap=gap(ctm, sw),
               strict_regret=abs(cg) if action(cg) != action(rg) else 0.,
               continuation_cost_error=ctm[best_r]-ctm[best_t],
               all_plan_max_error=float(np.max(abs(theory-ctm))), any_blocked=blocked.any(),
               ctm_first_switch=first_green_seconds[best_t], theory_first_switch=first_green_seconds[best_r],
               queue_on_ctm_first_window_main=first_window_exits,
               queue_on_ctm_initial_release=flows[0][best_t, :first_green_seconds[best_t]].sum())
    curve = []
    for i in subset:
        k = first_green_seconds[i]
        unrestricted = first_green_seconds == k
        curve.append(dict(case=case.name, group=case.group, offset=offset, duration=k,
                          predicted_cost=theory[i], same_plan_ctm=ctm[i],
                          optimal_ctm=(ctm[unrestricted]).min(),
                          main_window_exits=flows[1][i, :closes].sum(),
                          internal=flows[0][i, :k].sum()))
    return row, curve, (s1[cw[0]], s1[cw[1]], s1[best_r]), ctm[[*cw, best_r]]


def trace(env, kind, pattern=None, policy=None):
    env = copy.deepcopy(env)
    if pattern is not None:
        requests = schedule_actions(pattern)
    rows = []
    for k in range(H):
        action = requests[k] if pattern is not None else policy(env)
        info = env.step((action, FIXED.act(env.view(1))), env.rates * env.cfg.dt)
        rows.append(dict(kind=kind, tick=k, j1_request=action, j1_green=info["served"][0],
                         j2_green=info["served"][1], internal=info["flux"][A1,-1],
                         a2_exit=info["flux"][A2,-1], b1_exit=info["flux"][B1,-1],
                         b2_exit=info["flux"][B2,-1], receiving=info["receiving"],
                         exits=info["sink"].sum(), pre_cost=info["mass"],
                         b2_mass=info["road_mass"][B2]+info["source"][2], post_mass=env.mass))
    return rows


def label(case):
    costs, _ = teacher(case.env)
    gap = costs[1]-costs[0]
    return dict(case=case.name, panel=case.panel, group=case.group, member=case.member,
                keep=costs[0], switch=costs[1], gap=gap, action=int(gap < -EPS),
                receiving=imitation_observation(case.env, "augmented")[32],
                phase=int(case.env.signals[0].phase), age=case.env.signals[0].elapsed,
                rate_a=case.env.rates[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    rows, curves, traces = [], [], []
    for case in dry_panel():
        row, curve, plans, costs = reference_release(case)
        rows.append(row)
        curves.extend(curve)
        for kind, plan, expected in zip(("keep", "switch", "partial_rule"), plans, costs):
            replay = trace(case.env, kind, pattern=plan)
            np.testing.assert_allclose(sum(t["pre_cost"] for t in replay), expected, atol=EPS, rtol=0)
            if kind == ("switch" if row["ctm_gap"] < -EPS else "keep"):
                row["ctm_first_window_main"] = sum(t["a2_exit"] for t in replay if t["tick"] < row["window_close"])
                row["ctm_initial_release"] = sum(t["internal"] for t in replay if t["tick"] < row["ctm_first_switch"])
            traces.extend(dict(case=case.name, **r) for r in replay)
    for name, records in (("release_cases", rows), ("release_curves", curves), ("release_traces", traces)):
        pd.DataFrame(records).to_csv(args.output / f"{name}.csv", index=False)
    supply_records, supply_paths = [], []
    paired = {}
    for case in supply_panel():
        costs, plans = teacher(case.env)
        record = dict(case=case.name, group=case.group, arrangement=case.member,
                      keep=costs[0], switch=costs[1], gap=costs[1]-costs[0])
        supply_records.append(record)
        paired.setdefault(case.group, []).append((case, plans, record))
    for pair in paired.values():
        if pair[0][2]["gap"]*pair[1][2]["gap"] >= -EPS:
            continue
        for case, plans, record in pair:
            for action, (kind, plan) in enumerate(zip(("keep", "switch"), plans)):
                replay = trace(case.env, kind, pattern=plan)
                np.testing.assert_allclose(sum(r["pre_cost"] for r in replay), record[kind], atol=EPS, rtol=0)
                supply_paths.extend(dict(case=case.name, action=action, **r) for r in replay)
    pd.DataFrame(supply_records).to_csv(args.output / "residual_ctm.csv", index=False)
    pd.DataFrame(supply_paths).to_csv(args.output / "residual_traces.csv", index=False)


if __name__ == "__main__":
    main()
