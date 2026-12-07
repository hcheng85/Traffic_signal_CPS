"""Independent physical comparisons for frozen fixed-J2 credit-study policies."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from network_counterfactual import prescribed
from network_service_study import (
    Case, EPS, FIXED, H, dry_panel, initial, schedules, supply_panel, teacher, visited, winners,
)
from scripts.network_physics_credit import FACTORS, GAMMA, TEST_SEED, evaluate, reward_cost
from scripts.network_learning_study import frozen_policy, scenario, weights_hash
from traffic_cps.arrival_rule import ArrivalCurveRule
from traffic_cps.network import A1, A2, B1, B2, EXTERNAL, Corridor, corridor_flux
from traffic_cps.network_learning import observation as old_observation
from traffic_cps.network_service import imitation_observation
from traffic_cps.planner import schedule_actions
from traffic_cps.rl import QNet

SEEDS = (513, 514, 515)
ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "outputs/investigation"
FORCED_DRY = {(1, 12), (2, 11), (4, 8)}
ROUTINE_SEED = 15131
MC_SEED = 16479


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Frozen:
    def __init__(self, name, seed, net, observe, manifest):
        self.name = name
        self.seed = seed
        self.net = net
        self.observe = observe
        self.manifest = manifest

    @torch.no_grad()
    def scores(self, env):
        return self.net(torch.from_numpy(self.observe(env))).numpy()

    def act(self, env):
        legal = env.signals[0].legal_actions()
        if not legal.all():
            return int(legal[1])
        return int(np.argmax(np.where(legal, self.scores(env), -np.inf)))


def load_policy(path, saved_hash, seed, name, observe, mode, objective, old=False):
    digest = sha(path.read_bytes())
    assert digest == saved_hash
    saved = torch.load(path, map_location="cpu", weights_only=False)
    assert (saved["seed"], saved["observation_mode"], saved["objective"]) == (seed, mode, objective)
    net = QNet(saved["obs_dim"])
    net.load_state_dict(saved["state_dict"])
    return Frozen(name, seed, net.eval(), observe, dict(file_sha256=digest,
                  weights_sha256=weights_hash(net), old=old, observation=mode, reward=objective))


def load_models(runs):
    for seed in SEEDS:
        folder = runs / str(seed)
        metadata = json.loads((folder / "run.json").read_text())
        assert (metadata["episodes"], metadata["horizon"], metadata["test_seed"]) == (180, 300, TEST_SEED)
        for mode, objective in FACTORS:
            name = f"{mode}_{objective}"
            expected = metadata["trained"][name]
            model = load_policy(folder / f"{name}.pt", expected["file_sha256"], seed, name,
                                lambda env, mode=mode: imitation_observation(env, mode), mode, objective)
            assert model.manifest["weights_sha256"] == expected["final_weights_sha256"]
            yield model
        folder = ARCHIVE / "network_learning/runs" / str(seed)
        metadata = json.loads((folder / "run.json").read_text())
        for name, mode, objective in (("local_local", "local", "local"),
                                       ("both_global", "both", "global")):
            yield load_policy(folder / f"{name}.pt", metadata["trained"][name]["file_sha256"],
                              seed, "archive_" + name,
                              lambda env, mode=mode: old_observation(env, mode=mode),
                              mode, objective, old=True)
    path = ROOT / "outputs/final/dqn.pt"
    policy, rates = frozen_policy(path)
    yield Frozen("original_dqn", -1, policy.net,
                 lambda env: env.view(0, observe_rates=rates).observation(),
                 dict(file_sha256=sha(path.read_bytes()), old=True, observation="isolated_rate_aware",
                      reward="isolated"))


def heldout_states():
    for tau, offset in sorted(FORCED_DRY):
        profile = [0.]*tau + [.5625, .5625, .5625, .3125]
        yield Case("archived_partial", str(tau), str(offset), initial(profile, 4., offset))
    for offset in (0, 18):
        profile = [0.]*3 + [.5625, .5625, .5625, .3125]
        yield Case("timing_anchor", "tau_3", str(offset), initial(profile, 4., offset))
    yield from dry_panel()
    yield from supply_panel()
    yield from visited(ROUTINE_SEED, "ordinary_visited", count=6)


def conditional_discounted(env):
    """Enumerate the same legal J1 histories with actual fixed J2 and mean rates."""
    cfg = env.cfg
    sig = env.signals[0]
    s1 = schedules(sig.elapsed, cfg.green_min, cfg.green_max, cfg.yellow+cfg.all_red, sig.green_approach)
    s2, _ = prescribed(env, H)
    rho = np.broadcast_to(env.density, (len(s1), *env.density.shape)).copy()
    q = np.broadcast_to(env.source_queue, (len(s1), 3)).copy()
    a = env.rates * cfg.dt
    discounted = np.zeros(len(s1))
    undiscounted = np.zeros(len(s1))
    b2 = np.zeros(len(s1))
    for k in range(H):
        cost = (rho.sum(axis=(1, 2))*cfg.dx + q.sum(axis=1))*cfg.dt
        b2 += GAMMA**k*(rho[:, B2].sum(axis=1)*cfg.dx + q[:, 2])*cfg.dt
        discounted += GAMMA**k*cost
        undiscounted += cost
        served = np.column_stack((s1[:, k], np.full(len(s1), s2[k])))
        f = corridor_flux(cfg, rho, q, a, served)
        rho += cfg.dt/cfg.dx*(f[:, :, :-1]-f[:, :, 1:])
        q += a - cfg.dt*f[:, EXTERNAL, 0]
    np.testing.assert_allclose(b2, b2[0], rtol=0, atol=EPS)
    best = winners(discounted, s1)
    undiscounted_best = winners(undiscounted, s1)
    check, _ = teacher(env)
    np.testing.assert_allclose(undiscounted[undiscounted_best], check, atol=EPS, rtol=0)
    return discounted[best], discounted[best]-b2[best], s1[best]


def replay(env, arrivals, model=None, first=None, schedule=None):
    env = copy.deepcopy(env)
    steps = []
    for t, a in enumerate(arrivals):
        action = schedule[t] if schedule is not None else first if t == 0 and first is not None else model.act(env)
        info = env.step((action, FIXED.act(env.view(1))), a)
        steps.append(dict(t=t, action=action, j1_green=info["served"][0], j2_green=info["served"][1],
                          transfer=info["flux"][A1,-1], main_exit=info["flux"][A2,-1],
                          side_exit=info["flux"][B1,-1], b2_out=info["flux"][B2,-1],
                          receiving=info["receiving"], network=reward_cost(info, "global"),
                          relevant=reward_cost(info, "relevant"), b2=info["road_mass"][B2]+info["source"][2]))
    return steps


def path_metrics(history, close):
    weight = GAMMA**np.arange(len(history))
    switch_t = next((x["t"] for x in history if x["action"]), len(history))
    return dict(full_discounted=weight @ [x["network"] for x in history],
                relevant_discounted=weight @ [x["relevant"] for x in history],
                network_cost=sum(x["network"] for x in history), switch_at=switch_t,
                transferred_before_switch=sum(x["transfer"] for x in history[:switch_t]),
                main_before_close=sum(x["main_exit"] for x in history[:close]),
                main_first_exit=next((x["t"] for x in history if x["main_exit"] > EPS), len(history)),
                side_first_exit=next((x["t"] for x in history if x["side_exit"] > EPS), len(history)))


def audit_pair(env, arrivals, close, *, model=None, patterns=None):
    paths = [replay(env, arrivals, model, first,
                    None if patterns is None else schedule_actions(patterns[first])) for first in (0, 1)]
    np.testing.assert_array_equal([x["b2"] for x in paths[0]], [x["b2"] for x in paths[1]])
    keep, switch = (path_metrics(history, close) for history in paths)
    gap = switch["full_discounted"]-keep["full_discounted"]
    np.testing.assert_allclose(gap, switch["relevant_discounted"]-keep["relevant_discounted"], atol=EPS, rtol=0)
    return paths, (keep, switch), gap


def compare(states, models):
    reference = pd.read_csv(ARCHIVE / "research_partial_service/imitation/test_labels.csv").set_index("case")
    scores, trace_rows, continuations, values, state_rows = [], [], [], [], []
    for case in states:
        env = case.env
        costs, patterns = teacher(env)
        gap = costs[1] - costs[0]
        if case.name in reference.index:
            np.testing.assert_allclose(gap, reference.loc[case.name, "gap"], atol=EPS, rtol=0)
        state_rows.append(dict(case=case.name, panel=case.panel, group=case.group, member=case.member,
                               gap=gap, keep=costs[0], switch=costs[1]))
        legal = env.signals[0].legal_actions()
        assert legal.all()
        for model in models:
            q = model.scores(env)
            action = int(np.argmax(q))
            scores.append(dict(case=case.name, panel=case.panel, group=case.group, member=case.member,
                               policy=model.name, seed=model.seed, q_keep=q[0], q_switch=q[1],
                               first_action=action, ctm_gap=gap, regret=max(0., (2*action-1)*gap),
                               input_sha256=sha(model.observe(env).tobytes())))
        # Prespecified archived examples and earliest legal state on test stream 2.
        selected = case.panel in ("archived_partial", "timing_anchor") or case.name == "ordinary_visited/2/42"
        if not selected:
            continue
        close = 24-int(case.member) if case.panel != "ordinary_visited" else 0
        arrivals = np.broadcast_to(env.rates*env.cfg.dt, (H, 3))
        ds, rel, dp = conditional_discounted(env)
        undiscounted_paths, um, _ = audit_pair(env, arrivals, close, patterns=patterns)
        discounted_paths, dm, ctmgap = audit_pair(env, arrivals, close, patterns=dp)
        np.testing.assert_allclose([m["network_cost"] for m in um], costs, atol=EPS, rtol=0)
        np.testing.assert_allclose([m["full_discounted"] for m in dm], ds, atol=EPS, rtol=0)
        np.testing.assert_allclose([m["relevant_discounted"] for m in dm], rel, atol=EPS, rtol=0)
        results = [("ctm_undiscounted", -1, int(gap < -EPS), undiscounted_paths, um),
                   ("ctm_discounted", -1, int(ctmgap < -EPS), discounted_paths, dm)]
        for model in models:
            paths, metrics, rollout_gap = audit_pair(env, arrivals, close, model=model)
            q = model.scores(env)
            values.append(dict(case=case.name, policy=model.name, seed=model.seed,
                               converted_q_gap=-50.*float(q[1]-q[0]), frozen_gap=rollout_gap,
                               discounted_optimal_gap=ctmgap, undiscounted_optimal_gap=gap,
                               frozen_keep=metrics[0]["full_discounted"], frozen_switch=metrics[1]["full_discounted"],
                               optimal_keep=ds[0], optimal_switch=ds[1]))
            results.append((model.name, model.seed, model.act(env), paths, metrics))
        for name, seed, greedy, paths, metrics in results:
            for action, (path, result) in enumerate(zip(paths, metrics)):
                ID = dict(case=case.name, policy=name, seed=seed, forced_first=action, greedy_first=greedy)
                continuations.append(dict(**ID, **result))
                trace_rows.extend(dict(**ID, **step) for step in path)
    return state_rows, scores, trace_rows, continuations, values


def monte_carlo(case, models, samples=32):
    rng = np.random.default_rng(MC_SEED)
    scenario_streams = rng.poisson(case.env.rates, (samples, H, 3)).astype(float)
    draws = []
    for index, arrivals in enumerate(scenario_streams):
        for model in models:
            _, metrics, gap = audit_pair(case.env, arrivals, 0, model=model)
            draws.append(dict(case=case.name, draw=index, stream_sha256=sha(arrivals.tobytes()),
                              policy=model.name, seed=model.seed,
                              keep=metrics[0]["full_discounted"], switch=metrics[1]["full_discounted"], gap=gap))
    rows = pd.DataFrame(draws)
    indices = rng.integers(samples, size=(4000, samples))
    stats = []
    for (policy, seed), sub in rows.groupby(["policy", "seed"]):
        values = sub.sort_values("draw").gap.to_numpy()
        means = values[indices].mean(axis=1)
        stats.append(dict(case=case.name, policy=policy, seed=seed, draws=samples, gap=values.mean(),
                          lo=np.quantile(means, .025), hi=np.quantile(means, .975)))
    return rows, stats


def baselines_and_mpc(models):
    """The full panel for archived baselines and a six-stream MPC comparison."""
    historical = []
    for policy in models:
        if not policy.manifest["old"]:
            continue
        # evaluate takes a local-view policy. The archived both/global model also
        # needs A2 and J2, so replay each corridor explicitly.
        historical.extend(paired_episode(policy.name, policy.seed, policy.act, 36, 600))
    bounded = []
    for policy in models:
        bounded.extend(paired_episode(policy.name, policy.seed, policy.act, 6, 240))
    for name, obj in (("fixed_j1", FIXED), ("adb_j1", ArrivalCurveRule())):
        bounded.extend(evaluate(obj, name, -1, None, 6, 240))

    def mpc(env):
        legal = env.signals[0].legal_actions()
        if not legal.all():
            return int(legal[1])
        q, _ = teacher(env)
        return int(q[1] < q[0] - EPS)
    bounded.extend(paired_episode("ctm_mpc", -1, mpc, 6, 240))
    return historical, bounded


def paired_episode(policy, seed, action, cases, horizon):
    for i in range(cases):
        rates, offset, arrivals = scenario(TEST_SEED, i, horizon, test=True)
        env = Corridor(rates=rates, offset=offset)
        local = b2 = exits = max_error = 0.
        blocked = clearance = 0
        for a_mass in arrivals:
            info = env.step((action(env), FIXED.act(env.view(1))), a_mass)
            b2 += info["road_mass"][B2]+info["source"][2]
            local += info["road_mass"][:2].sum()+info["source"][:2].sum()
            exits += info["sink"].sum()
            blocked += info["blocked"]
            clearance += info["served"][0] < 0
            max_error = max(max_error, abs(info["residual"]))
        yield dict(policy=policy, training_seed=seed, case=i, rate=rates[0], offset=offset,
                   arrival_sha256=sha(arrivals.tobytes()), network_cost=env.cost, relevant_cost=env.cost-b2,
                   b2_cost=b2, local_cost=local, exits=exits, blocked=blocked, clearance=clearance,
                   residual=env.mass, max_mass_error=max_error)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runs", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(1)
    models = list(load_models(args.runs))
    states = list(heldout_states())
    outputs = compare(states, models)
    maps = ("states", "responses", "traces", "continuations", "values")
    for name, rows in zip(maps, outputs):
        pd.DataFrame(rows).to_csv(args.output/f"{name}.csv", index=False)
    selected = next(c for c in states if c.name == "ordinary_visited/2/42")
    mc, ci = monte_carlo(selected, [model for model in models if not model.manifest["old"]])
    mc.to_csv(args.output/"paired_mc.csv", index=False)
    pd.DataFrame(ci).to_csv(args.output/"paired_mc_intervals.csv", index=False)
    old, bounded = baselines_and_mpc(models)
    pd.DataFrame(old).to_csv(args.output/"archived_baselines.csv", index=False)
    pd.DataFrame(bounded).to_csv(args.output/"bounded_mpc.csv", index=False)
    data = dict(models={f"{m.name}/{m.seed}": m.manifest for m in models}, mc_seed=MC_SEED,
                horizon=H, gamma=GAMMA, forecast="constant scenario means, zero in dry cases",
                test_seed=TEST_SEED, mpc_horizon=H, mpc_test_clock=240, mpc_test_cases=6)
    (args.output/"diagnostics.json").write_text(json.dumps(data, indent=2)+"\n")


if __name__ == "__main__":
    main()
