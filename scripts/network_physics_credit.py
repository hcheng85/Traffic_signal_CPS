"""Bounded fixed-J2 physics-feature / action-relevant reward factorial.

The owner authorized one further research experiment after 7cf3623.
Run from the repository root:
  python -m scripts.network_physics_credit --output outputs/physics_credit/513 --seed 513
Smoke: add --episodes 3 --test-cases 3 --test-horizon 60.
Use the designated remote environment. No historical outputs are overwritten.
"""
import argparse
import copy
import hashlib
import json
import platform
import random
from collections import deque
from pathlib import Path

import numpy as np
import torch
from torch import nn

from scripts.network_learning_study import FIXED, GAMMA, scenario, greedy, weights_hash, write_csv
from traffic_cps.network import A1, A2, B2, Corridor
from traffic_cps.network_learning import step_cost
from traffic_cps.network_service import imitation_observation
from traffic_cps.core import Phase, receiving_flux
from traffic_cps.rl import QNet
from traffic_cps.arrival_rule import ArrivalCurveRule

FACTORS = (("augmented", "global"), ("derived", "global"),
           ("augmented", "relevant"), ("derived", "relevant"))
TEST_SEED = 8211
SCALE = 50.


def reward_cost(info, objective, dt=1.):
    """Pre-step network occupancy, optionally minus autonomous B2 occupancy.

    This subtraction is policy-equivalent for the prescribed, fixed J2
    signal and independent B2 inflow. It is not a local J1 objective.
    """
    if objective not in ("global", "relevant"):
        raise ValueError("unknown objective")
    mass = float(info["mass"])
    if objective == "relevant":
        mass -= float(info["road_mass"][B2] + info["source"][2])
    return mass * dt


def exposure(env):
    """Decision-state counts; no future information is used.
    
    window_edge is a free-flow leading-edge diagnostic, not an optimal label.
    It is restricted to legal A-green decisions with a nonempty A1 and
    J2 currently A-green. restricted_supply uses instantaneous receiving.
    """
    cfg = env.cfg
    a, b = env.signals
    legal = bool(a.legal_actions().all())
    a_legal = legal and a.phase == Phase.A_GREEN
    front = np.flatnonzero(env.density[A1, ::-1] > 1e-12)
    edge = (a_legal and b.phase == Phase.A_GREEN and len(front) > 0
            and abs(24 - b.elapsed - cfg.n_cells - int(front[0])) <= 2)
    supply = receiving_flux(cfg, env.density[A2, 0])
    return int(legal), int(a_legal), int(edge), int(a_legal and supply < cfg.capacity - 1e-9), int(a_legal and supply < .7 * cfg.capacity)


def learn(seed, mode, objective, episodes, horizon):
    # Matched initial network, scenarios and random seeds, as in the prior
    # factorial. Realized trajectories/replay necessarily depend on policy.
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    net = QNet(len(imitation_observation(Corridor(), mode)))
    initial = weights_hash(net)
    target = copy.deepcopy(net)
    opt = torch.optim.Adam(net.parameters(), lr=7e-4)
    buf = deque(maxlen=40000)
    logs, clock, updates = [], 0, 0
    for epi in range(episodes):
        rates, offset, arrivals = scenario(seed, epi, horizon)
        env = Corridor(rates=rates, offset=offset)
        s = imitation_observation(env, mode)
        counts = np.zeros(5, dtype=int)
        score = local = b2 = 0.
        blocked = 0
        for a_mass in arrivals:
            counts += exposure(env)
            legal = env.signals[0].legal_actions()
            eps = .05 + .95 * max(0., 1. - clock/max(1, episodes*horizon*.7))
            action = (int(random.choice(np.flatnonzero(legal))) if random.random() < eps
                      else greedy(net, s, legal))
            info = env.step([action, FIXED.act(env.view(1))], a_mass)
            sp = imitation_observation(env, mode)
            r = -reward_cost(info, objective, env.cfg.dt)/SCALE
            buf.append((s, action, r, sp, env.signals[0].legal_actions().copy()))
            s = sp
            score += r
            local += step_cost(info, 0, "local", env.cfg.dt)
            b2 += (info["road_mass"][B2] + info["source"][2])*env.cfg.dt
            blocked += int(info["blocked"])
            clock += 1
            # Continuing discounted task: administrative truncation is not terminal.
            if len(buf) >= 700 and clock % 4 == 0:
                batch = random.sample(buf, 64)
                st = torch.as_tensor(np.asarray([b[0] for b in batch]), dtype=torch.float32)
                ac = torch.as_tensor([b[1] for b in batch], dtype=torch.long)
                rw = torch.as_tensor([b[2] for b in batch], dtype=torch.float32)
                ns = torch.as_tensor(np.asarray([b[3] for b in batch]), dtype=torch.float32)
                mask = torch.as_tensor(np.asarray([b[4] for b in batch]), dtype=torch.bool)
                with torch.no_grad():
                    na = net(ns).masked_fill(~mask, -1e9).argmax(1, keepdim=True)
                    y = rw + GAMMA*target(ns).gather(1, na).squeeze(1)
                loss = nn.functional.smooth_l1_loss(net(st).gather(1, ac[:, None]).squeeze(1), y)
                opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(net.parameters(), 3.)
                opt.step()
                updates += 1
            if clock % 500 == 0:
                target.load_state_dict(net.state_dict())
        expected = env.cost - (b2 if objective == "relevant" else 0.)
        np.testing.assert_allclose(-SCALE*score, expected, atol=1e-8, rtol=0)
        logs.append(dict(episode=epi, rate=rates[0], offset=offset, reward=score,
                         local_cost=local, network_cost=env.cost, b2_cost=b2,
                         epsilon=eps, updates=updates, legal_decisions=int(counts[0]),
                         legal_a_green=int(counts[1]), window_edge=int(counts[2]),
                         restricted_supply=int(counts[3]), strong_restriction=int(counts[4]),
                         blocked=blocked, arrival_sha256=hashlib.sha256(arrivals.tobytes()).hexdigest()))
    return net.eval(), logs, initial


def evaluate(policy, name, seed, mode, cases, horizon):
    rows = []
    for i in range(cases):
        rates, offset, arrivals = scenario(TEST_SEED, i, horizon, test=True)
        env = Corridor(rates=rates, offset=offset)
        local = b2 = exits = 0.
        blocked = clearance = 0
        max_error = 0.
        for a_mass in arrivals:
            legal = env.signals[0].legal_actions()
            action = (greedy(policy, imitation_observation(env, mode), legal)
                      if mode is not None else policy.act(env.view(0)))
            info = env.step([action, FIXED.act(env.view(1))], a_mass)
            local += step_cost(info, 0, "local", env.cfg.dt)
            b2 += (info["road_mass"][B2] + info["source"][2])*env.cfg.dt
            exits += info["sink"].sum()
            blocked += int(info["blocked"])
            clearance += int(info["served"][0] < 0)
            max_error = max(max_error, abs(info["residual"]))
        rows.append(dict(policy=name, training_seed=seed, case=i, rate=rates[0], offset=offset,
                         arrival_sha256=hashlib.sha256(arrivals.tobytes()).hexdigest(),
                         network_cost=env.cost, relevant_cost=env.cost-b2, b2_cost=b2,
                         local_cost=local, exits=exits, blocked=blocked, clearance=clearance,
                         residual=env.mass, max_mass_error=max_error))
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--seed", type=int, choices=(513, 514, 515), default=513)
    p.add_argument("--episodes", type=int, default=180)
    p.add_argument("--horizon", type=int, default=300)
    p.add_argument("--test-cases", type=int, default=36)
    p.add_argument("--test-horizon", type=int, default=600)
    args = p.parse_args()
    if min(args.episodes, args.horizon, args.test_cases, args.test_horizon) < 1:
        p.error("positive episode counts and horizons required")
    args.output.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(1)
    results, trained, training_logs = [], {}, []
    for mode, objective in FACTORS:
        name = f"{mode}_{objective}"
        net, logs, initial = learn(args.seed, mode, objective, args.episodes, args.horizon)
        training_logs.append(logs)
        path = args.output/f"{name}.pt"
        torch.save(dict(state_dict=net.state_dict(), obs_dim=len(imitation_observation(Corridor(), mode)),
                        observation_mode=mode, objective=objective, seed=args.seed,
                        episodes=args.episodes, horizon=args.horizon), path)
        write_csv(args.output/f"{name}_training.csv", logs)
        trained[name] = dict(initial_weights_sha256=initial,
                             final_weights_sha256=weights_hash(net),
                             file_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                             updates=logs[-1]["updates"])
        results.extend(evaluate(net, name, args.seed, mode, args.test_cases, args.test_horizon))
    assert len({v["initial_weights_sha256"] for v in trained.values()}) == 1
    for logs in training_logs[1:]:
        assert [(r["rate"],r["offset"],r["arrival_sha256"]) for r in logs] == [
            (r["rate"],r["offset"],r["arrival_sha256"]) for r in training_logs[0]]
    for name, policy in (("fixed_j1", FIXED), ("adb_j1", ArrivalCurveRule())):
        results.extend(evaluate(policy, name, -1, None, args.test_cases, args.test_horizon))
    for i in range(args.test_cases):
        group = [r for r in results if r["case"] == i]
        assert len({(r["offset"],r["arrival_sha256"]) for r in group}) == 1
        np.testing.assert_allclose([r["b2_cost"] for r in group], group[0]["b2_cost"], atol=1e-8, rtol=0)
    assert max(r["max_mass_error"] for r in results) < 1e-9
    write_csv(args.output/"evaluation.csv", results)
    (args.output/"run.json").write_text(json.dumps(dict(seed=args.seed, episodes=args.episodes,
        horizon=args.horizon, test_seed=TEST_SEED, test_cases=args.test_cases, test_horizon=args.test_horizon,
        factors=FACTORS, gamma=GAMMA, reward_scale=SCALE, fixed_j2_green=24,
        bootstrap_truncation=True, trained=trained, python=platform.python_version(),
        numpy=np.__version__, torch=torch.__version__), indent=2)+"\n")


if __name__ == "__main__":
    main()
