"""Matched supervised corridor experiment. Training is classification only."""
import argparse
import copy
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from network_service_study import (
    Case, EPS, FIXED, H, MODES, ROOT, dry_panel, initial, label, roller,
    supply_panel, teacher, trace, training_cases, visited,
)
from scripts.network_learning_study import frozen_policy
from scripts.network_aliasing_audit import bound
from traffic_cps.arrival_rule import ArrivalCurveRule
from traffic_cps.network_service import FEATURE_NAMES, imitation_observation
from traffic_cps.planner import schedule_actions
from traffic_cps.rl import QNet

SEEDS = (513, 514, 515)
EPOCHS = 120
BATCH = 64
ARCHIVE = ROOT / "outputs/investigation"
BASE = ARCHIVE / "network_learning/runs"
GAMMA = .995


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dataset(cases):
    rows, inputs = [], []
    for case in cases:
        rows.append(label(case))
        inputs.append([imitation_observation(case.env, mode) for mode in MODES])
    return pd.DataFrame(rows), np.asarray(inputs)


def fit(seed, x, y):
    torch.manual_seed(seed)
    net = QNet(x.shape[1])
    initial = sha(b"".join(p.detach().numpy().tobytes() for p in net.parameters()))
    optim = torch.optim.Adam(net.parameters(), lr=.001)
    x, y = torch.from_numpy(x), torch.tensor(y, dtype=torch.long)
    weights = len(y) / (2 * torch.bincount(y).float())
    rng = np.random.default_rng(seed)
    loss_history = []
    for epoch in range(EPOCHS):
        epoch_loss = 0.
        for batch in np.array_split(rng.permutation(len(y)), int(np.ceil(len(y)/BATCH))):
            logits = net(x[batch])
            loss = torch.nn.functional.cross_entropy(logits, y[batch], weight=weights)
            optim.zero_grad()
            loss.backward()
            optim.step()
            epoch_loss += loss.item() * len(batch)
        loss_history.append(dict(epoch=epoch, training_loss=epoch_loss/len(y)))
    return net.eval(), initial, loss_history


@torch.no_grad()
def student(net, mode, env):
    legal = env.signals[0].legal_actions()
    if not legal.all():
        return int(legal[1])
    logits = net(torch.from_numpy(imitation_observation(env, mode))).numpy()
    return int(np.argmax(np.where(legal, logits, -np.inf)))


def test_predictions(table, observations, models):
    results = []
    for mode_idx, mode in enumerate(MODES):
        inputs = observations[:, mode_idx]
        for seed, net in models[mode].items():
            with torch.no_grad():
                logits = net(torch.from_numpy(inputs)).numpy()
            for row, x, scores in zip(table.itertuples(), inputs, logits):
                action = int(np.argmax(scores))
                regret = max(0., (action*2 - 1) * row.gap)
                results.append(dict(case=row.case, panel=row.panel, group=row.group, mode=mode,
                                    seed=seed, teacher_gap=row.gap, teacher_action=row.action,
                                    action=action, regret=regret, logit_keep=scores[0],
                                    logit_switch=scores[1], input_sha256=sha(x.tobytes())))
    return pd.DataFrame(results)


def match_summary(table):
    summary, matched, aliases = [], [], []
    for (mode, seed, panel), rows in table.groupby(["mode", "seed", "panel"]):
        strict_keep = rows.loc[rows.teacher_gap > EPS]
        strict_switch = rows.loc[rows.teacher_gap < -EPS]
        ka = (strict_keep.action == 0).mean()
        sa = (strict_switch.action == 1).mean()
        acc = (ka+sa)/2 if len(strict_keep) and len(strict_switch) else None
        summary.append(dict(mode=mode, seed=seed, panel=panel, n=len(rows),
                            strict_keep=len(strict_keep), strict_switch=len(strict_switch),
                            ties=len(rows)-len(strict_keep)-len(strict_switch),
                            keep_accuracy=ka, switch_accuracy=sa, balanced_accuracy=acc,
                            mean_regret=rows.regret.mean(),
                            wrong_outside_one_veh_s=int(((rows.teacher_gap.abs() > 1.) & (rows.regret > EPS)).sum())))
        if panel != "ordinary_visited":
            for group, pair in rows.groupby("group"):
                keep = pair.loc[pair.teacher_gap > EPS]
                switch = pair.loc[pair.teacher_gap < -EPS]
                matched.append(dict(mode=mode, seed=seed, panel=panel, group=group,
                                    strict_pairs=len(keep)*len(switch),
                                    both_correct=(keep.action == 0).sum()*(switch.action == 1).sum()))
        if seed == SEEDS[0]:
            stats = bound(rows.to_dict("records"), lambda r: r["input_sha256"], "teacher_gap")
            aliases.append(dict(mode=mode, panel=panel, **stats))
    return summary, matched, aliases


def continuation_cases():
    for tau, offset in ((1,12), (2,11), (4,8)):
        profile = [0.]*tau + [.5625, .5625, .5625, .3125]
        yield Case("archived_partial", str(tau), str(offset), initial(profile, 4., offset))
    for case in dry_panel():
        if case.member in ("9", "44"):
            yield case


def continuations(models):
    for case in continuation_cases():
        costs, plans = teacher(case.env)
        gap = costs[1] - costs[0]
        gt = int(gap < -EPS)
        paths = [("ctm_keep", -1, trace(case.env, "keep", pattern=plans[0])),
                 ("ctm_switch", -1, trace(case.env, "switch", pattern=plans[1]))]
        for mode, nets in models.items():
            for seed, net in nets.items():
                policy = lambda env: student(net, mode, env)
                paths.append((mode, seed, trace(case.env, mode, policy=policy)))
        j2_close = 24 - int(case.member) if int(case.member) < 24 else 82 - int(case.member)
        for mode, seed, history in paths:
            first = next((r["tick"] for r in history if r["j1_request"]), H)
            realized_cost = sum(r["pre_cost"] for r in history)
            if mode.startswith("ctm_"):
                np.testing.assert_allclose(realized_cost, costs[int(mode == "ctm_switch")], atol=EPS, rtol=0)
            yield dict(case=case.name, mode=mode, seed=seed, teacher_gap=gap, teacher_first=gt,
                       first_switch=first, initial_release=sum(r["internal"] for r in history[:first]),
                       main_window_exits=sum(r["a2_exit"] for r in history[:j2_close]),
                       main_first_exit=next((r["tick"] for r in history if r["a2_exit"] > EPS), H),
                       side_first_exit=next((r["tick"] for r in history if r["b1_exit"] > EPS), H),
                       realized_cost=realized_cost, continuation_regret=realized_cost-min(costs))


def closed_loop(models):
    def teacher_act(env):
        legal = env.signals[0].legal_actions()
        if not legal.all():
            return int(legal[1])
        costs, _ = teacher(env)
        return int(costs[1] < costs[0] - EPS)

    policies = [("fixed", -1, lambda env: FIXED.act(env.view(0))),
                ("adb", -1, lambda env: ArrivalCurveRule().act(env.view(0))),
                ("ctm_mpc", -1, teacher_act)]
    checkpoint_hashes = {}
    for mode, nets in models.items():
        for seed, net in nets.items():
            policies.append((mode, seed, lambda env, net=net, mode=mode: student(net, mode, env)))
    for seed in SEEDS:
        metadata = json.loads((BASE / str(seed) / "run.json").read_text())
        for mode in ("local_local", "both_global"):
            path = BASE / str(seed) / f"{mode}.pt"
            ckpt_sha = sha(path.read_bytes())
            assert ckpt_sha == metadata["trained"][mode]["file_sha256"]
            checkpoint_hashes[str(path.relative_to(ROOT))] = ckpt_sha
            saved = torch.load(path, weights_only=False, map_location="cpu")
            net = QNet(saved["obs_dim"])
            net.load_state_dict(saved["state_dict"])
            net.eval()
            raw = "local" if mode == "local_local" else "both"
            def act(env, net=net, raw=raw):
                from traffic_cps.network_learning import observation
                legal = env.signals[0].legal_actions()
                if not legal.all():
                    return int(legal[1])
                with torch.no_grad():
                    return int(net(torch.from_numpy(observation(env, mode=raw))).argmax())
            policies.append((f"reward_{mode}", seed, act))
    manifest = json.loads((ARCHIVE / "network_theory/remote_verification/audit_summary.json").read_text())
    for name, item in manifest["checkpoints"].items():
        path = ROOT / item["path"]
        ckpt, rates = frozen_policy(path)
        checkpoint_hashes[item["path"]] = item["sha256"]
        policies.append((name, -1, lambda env, ckpt=ckpt, rates=rates: ckpt.act(env.view(0, observe_rates=rates))))
    results = []
    for case, env, arrivals in roller(15207, 6, 240):
        for mode, seed, policy in policies:
            # Preserve the exact downstream phase as well as the clock offset.
            plant = copy.deepcopy(env)
            exits, blocked, clearance, error = 0., 0, 0, 0.
            for step in arrivals:
                info = plant.step((policy(plant), FIXED.act(plant.view(1))), step)
                exits += info["sink"].sum()
                blocked += info["blocked"]
                clearance += info["served"][0] < 0
                error = max(error, abs(info["residual"]))
            results.append(dict(case=case, mode=mode, seed=seed, rate=env.rates[0],
                                arrival_sha256=sha(arrivals.tobytes()), network_cost=plant.cost,
                                exits=exits, residual=plant.mass, blocked=blocked, clearance=clearance,
                                max_mass_error=error))
    return pd.DataFrame(results), checkpoint_hashes


def credit_check():
    """Discounted conservation and independent B2 accounting on visited states."""
    rows = []
    selected = {}
    for case in visited(15131, "credit"):
        selected.setdefault(case.group, case)
    for case in selected.values():
        _, plans = teacher(case.env)
        histories = [trace(case.env, kind, pattern=plan) for kind, plan in zip(("keep", "switch"), plans)]
        fields = ("b2_mass", "b2_exit")
        for field in fields:
            np.testing.assert_array_equal([r[field] for r in histories[0]], [r[field] for r in histories[1]])
        estimated, subtracted, reconstructed = [], [], []
        weight = GAMMA**np.arange(H)
        for history in histories:
            n, d, b2 = (np.array([r[key] for r in history]) for key in ("pre_cost", "exits", "b2_mass"))
            j = weight @ n
            terminal = history[-1]["post_mass"]
            exact = (n[0] + GAMMA*weight@(case.env.rates.sum()-d) - GAMMA**H*terminal)/(1-GAMMA)
            np.testing.assert_allclose(j, exact, atol=EPS, rtol=0)
            estimated.append(j)
            subtracted.append(weight @ (n - b2))
            reconstructed.append(exact)
        gap = estimated[1]-estimated[0]
        np.testing.assert_allclose(gap, subtracted[1]-subtracted[0], atol=EPS, rtol=0)
        rows.append(dict(case=case.name, gap=gap, gap_without_b2=subtracted[1]-subtracted[0],
                         reconstructed_gap=reconstructed[1]-reconstructed[0],
                         b2_discounted=estimated[0]-subtracted[0]))
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(1)
    training, train_obs = dataset(training_cases())
    test, test_obs = dataset([*dry_panel(), *supply_panel(), *visited(15131, "ordinary_visited", count=6)])
    training.to_csv(out / "training_labels.csv", index=False)
    test.to_csv(out / "test_labels.csv", index=False)
    strict = training.gap.abs().to_numpy() > EPS
    targets = training.action.to_numpy()[strict]
    models, metadata, log = {}, {}, []
    for index, mode in enumerate(MODES):
        models[mode] = {}
        for seed in SEEDS:
            net, initial_sha, losses = fit(seed, train_obs[strict, index], targets)
            models[mode][seed] = net
            path = out / f"{mode}_{seed}.pt"
            torch.save(dict(weights=net.state_dict(), inputs=train_obs.shape[-1], mode=mode, seed=seed), path)
            metadata.setdefault(seed, {})[mode] = dict(initial=initial_sha, file=sha(path.read_bytes()))
            log.extend(dict(mode=mode, seed=seed, **r) for r in losses)
    assert all(len({m["initial"] for m in entries.values()}) == 1 for entries in metadata.values())
    predictions = test_predictions(test, test_obs, models)
    summary, pairs, aliases = match_summary(predictions)
    for (mode, group), rows in predictions.query("panel == 'residual_supply'").groupby(["mode", "group"]):
        assert rows.input_sha256.nunique() == 1
    closed, prior = closed_loop(models)
    for name, data in (("training_losses", log), ("predictions", predictions), ("metrics", summary),
                       ("matched", pairs), ("aliases", aliases), ("continuations", list(continuations(models))),
                       ("closed_loop", closed), ("credit_identity", credit_check())):
        pd.DataFrame(data).to_csv(out / f"{name}.csv", index=False)
    config = dict(horizon=H, teacher_grid=1, teacher_gamma=1, teacher_terminal_cost=0,
                  epochs=EPOCHS, batch=BATCH, training_states=len(training), strict_training=int(strict.sum()),
                  feature_names=FEATURE_NAMES, seeds=SEEDS, models=metadata, frozen_hashes=prior,
                  python=platform.python_version(), numpy=np.__version__, torch=torch.__version__)
    (out / "run.json").write_text(json.dumps(config, indent=2) + "\n")


if __name__ == "__main__":
    main()
