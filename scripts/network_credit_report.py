"""Summarize paired credit-training runs and render the physical comparison."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

from scripts.network_learning_report import paired_intervals
from scripts.network_physics_credit import FACTORS

SEEDS = (513, 514, 515)
NAMES = tuple(f"{mode}_{reward}" for mode, reward in FACTORS)
METRICS = ("network_cost", "relevant_cost", "local_cost", "exits", "residual", "blocked", "clearance")
EPS = 1e-8
ARCHIVED = ("archive_local_local", "archive_both_global", "original_dqn", "fixed_j1", "adb_j1")
CONTRASTS = {
    "features_at_full_reward": (-1, 1, 0, 0),
    "features_at_b2_subtracted": (0, 0, -1, 1),
    "subtract_b2_at_raw": (-1, 0, 1, 0),
    "subtract_b2_at_derived": (0, -1, 0, 1),
    "features_main": (-.5, .5, -.5, .5),
    "subtract_b2_main": (-.5, -.5, .5, .5),
    "interaction": (1, -1, -1, 1),
    "combined_vs_control": (-1, 0, 0, 1),
}


def verify(runs, diagnostics):
    blocks, baselines, exposures = [], [], []
    for seed in SEEDS:
        folder = runs / str(seed)
        manifest = json.loads((folder / "run.json").read_text())
        assert (manifest["seed"], manifest["episodes"], manifest["horizon"], manifest["test_cases"],
                manifest["test_horizon"]) == (seed, 180, 300, 36, 600)
        assert len({m["initial_weights_sha256"] for m in manifest["trained"].values()}) == 1
        matched = None
        for name in NAMES:
            training = pd.read_csv(folder / f"{name}_training.csv")
            assert len(training) == 180
            assert training.updates.iloc[-1] == 13326
            record = manifest["trained"][name]
            assert record["initial_weights_sha256"] != record["final_weights_sha256"]
            same = training[["episode", "rate", "offset", "b2_cost", "arrival_sha256"]]
            if matched is None:
                matched = same
            else:
                pd.testing.assert_frame_equal(same, matched)
            objective_cost = training.network_cost - (training.b2_cost if name.endswith("_relevant") else 0.)
            np.testing.assert_allclose(training.reward, -objective_cost/50., rtol=0, atol=EPS)
            for rate in ("all", *sorted(training.rate.unique())):
                group = training if rate == "all" else training[training.rate == rate]
                counts = group[["legal_decisions", "legal_a_green", "window_edge",
                                "restricted_supply", "strong_restriction", "blocked"]].sum()
                exposures.append(dict(policy=name, seed=seed, rate=rate, **counts.to_dict(),
                                      edge_fraction=counts.window_edge/counts.legal_a_green,
                                      restricted_fraction=counts.restricted_supply/counts.legal_a_green,
                                      strong_fraction=counts.strong_restriction/counts.legal_a_green,
                                      occupied_b2=group.b2_cost.mean(), network_cost=group.network_cost.mean()))
        val = pd.read_csv(folder / "evaluation.csv")
        blocks.append(val[val.training_seed == seed])
        baselines.append(val[val.training_seed == -1])
    assert all(baselines[0].equals(x) for x in baselines)
    historical = pd.read_csv(diagnostics/"archived_baselines.csv")
    evaluation = pd.concat([*blocks, baselines[0], historical], ignore_index=True)
    assert len(evaluation) == 36*(12+2+7)
    assert (evaluation.groupby("case")[["arrival_sha256", "b2_cost", "offset", "rate"]].nunique() == 1).all().all()
    assert evaluation.max_mass_error.max() < 1e-9
    bounded = pd.read_csv(diagnostics/"bounded_mpc.csv")
    assert len(bounded) == 6*(12+7+3)
    assert (bounded.groupby("case")[["arrival_sha256", "b2_cost", "offset", "rate"]].nunique() == 1).all().all()
    assert bounded.max_mass_error.max() < 1e-9
    return evaluation, pd.DataFrame(exposures)


def comparisons(table):
    rates = sorted(table.rate.unique())
    rng = np.random.default_rng(16482)
    variants = table[table.policy.isin(NAMES)]
    results, baselines = [], []
    for metric in METRICS:
        grid = variants.pivot(index=["training_seed", "rate", "case"], columns="policy", values=metric).loc[:, NAMES]
        for effect, vector in CONTRASTS.items():
            results.extend(dict(metric=metric, effect=effect, **row) for row in
                           paired_intervals(grid @ np.asarray(vector), rates, rng))
        if metric == "network_cost":
            for name in ARCHIVED:
                base = table[table.policy == name]
                labels = ["rate", "case"] if base.training_seed.iloc[0] == -1 else list(grid.index.names)
                order = grid.index.droplevel("training_seed") if len(labels) == 2 else grid.index
                reference = base.set_index(labels)[metric].reindex(order)
                for policy in NAMES:
                    baselines.extend(dict(policy=policy, baseline=name, **row) for row in
                                     paired_intervals(grid[policy]-reference.to_numpy(), rates, rng))
    return pd.DataFrame(results), pd.DataFrame(baselines)


def mechanism_summary(responses):
    metrics, pairs = [], []
    for (name, seed, panel), g in responses.groupby(["policy", "seed", "panel"]):
        keep = g.ctm_gap > EPS
        switch = g.ctm_gap < -EPS
        hit_keep = (g.loc[keep, "first_action"] == 0).mean()
        hit_switch = (g.loc[switch, "first_action"] == 1).mean()
        metrics.append(dict(policy=name, seed=seed, panel=panel, n=len(g), strict_keep=int(keep.sum()),
                            strict_switch=int(switch.sum()), ties=int((~(keep | switch)).sum()),
                            balanced_accuracy=(hit_keep+hit_switch)/2 if keep.any() and switch.any() else np.nan,
                            mean_regret=g.regret.mean(), strict_errors=int((g.regret > EPS).sum())))
        if panel == "ordinary_visited":
            continue
        for key, group in g.groupby("group"):
            k = group[group.ctm_gap > EPS]
            s = group[group.ctm_gap < -EPS]
            direction = (s.q_switch-s.q_keep).to_numpy()[:, None] - (k.q_switch-k.q_keep).to_numpy()[None, :]
            pairs.append(dict(policy=name, seed=seed, panel=panel, group=key,
                              strict_pairs=len(k)*len(s),
                              both_correct=int((k.first_action==0).sum()*(s.first_action==1).sum()),
                              score_direction=int((direction>EPS).sum()),
                              input_count=group.input_sha256.nunique()))
    return pd.DataFrame(metrics), pd.DataFrame(pairs)


def figure(effects, diagnostics):
    plt.rcParams.update({"font.size": 9, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})
    colors = ("#00788b", "#c36338", "#575684")
    fig, axes = plt.subplots(2, 2, figsize=(10.6, 6.7), layout="constrained")
    ax = axes[0,0]
    ax.set_axis_off()
    ax.set_title("A   Release, travel and service", loc="left", fontweight="bold")
    for x, label in ((.16, "J1"), (.74, "J2")):
        rect = Rectangle((x-.05,.57), .1, .19, transform=ax.transAxes,
                         facecolor=".93", ec=".4", lw=.9)
        ax.add_patch(rect)
        ax.text(x,.665,label, transform=ax.transAxes, ha="center", va="center", weight="bold")
        ax.annotate("", xy=(x,.58), xytext=(x,.27), xycoords="axes fraction", textcoords="axes fraction",
                    arrowprops={"arrowstyle":"->","color":".35"})
        ax.text(x,.19, "Side road", transform=ax.transAxes, ha="center")
    for start, stop in ((0,.10),(.22,.68),(.80,.99)):
        ax.annotate("", xy=(stop,.67), xytext=(start,.67), xycoords="axes fraction", textcoords="axes fraction",
                    arrowprops={"arrowstyle":"->","color":colors[0],"lw":1.6})
    ax.text(.45,.76,"150 m  ·  10 s free-flow travel", transform=ax.transAxes, ha="center")
    ax.text(.45,.49,"A vehicle crossing J1 stays in the corridor.", transform=ax.transAxes, ha="center")
    ax.text(.89,.76,"Exit", transform=ax.transAxes, ha="center")

    ax = axes[0,1]
    ax.set_title("B   Same upstream traffic, different J2 green", loc="left", fontweight="bold")
    states = pd.read_csv(diagnostics/"states.csv")
    anchor = states.query("panel == 'timing_anchor'").sort_values("member")
    for y, row in zip((1, 0), anchor.itertuples()):
        green = 24 - int(row.member)
        label = "Switch" if row.gap < -EPS else "Keep"
        ax.barh(y, green, height=.36, color=colors[0], alpha=.70)
        ax.text(25.1, y, f"{label}   ({row.gap:+.2f} veh·s)", va="center", size=8)
    ax.axvline(13, color=colors[1], linestyle="--", lw=1.3)
    ax.text(13.35, .48, "First possible arrival at J2", color=colors[1], va="center", fontsize=8)
    ax.set(xlim=(0,37), ylim=(-.47,1.45), yticks=(0,1), yticklabels=("6 s left","24 s left"),
           xlabel="Time after decision [s]")

    ax = axes[1,0]
    ax.set_title("C   Paired effects on held-out network cost", loc="left", fontweight="bold")
    points = effects.query("metric == 'network_cost' and rate == 'all'").set_index("effect")
    display = [("features_at_full_reward","Derived | full reward"),("features_at_b2_subtracted","Derived | minus B2"),
               ("subtract_b2_at_raw","Minus B2 | raw inputs"),("subtract_b2_at_derived","Minus B2 | derived"),
               ("interaction","Interaction")]
    ax.axvline(0, color=".65", lw=1)
    for j, (effect, _) in enumerate(display):
        row = points.loc[effect]
        ax.plot([row.lo, row.hi],[j,j], color=".3", lw=1.)
        for i, seed in enumerate(SEEDS):
            ax.scatter(row[f"seed_{seed}"],j+.16*(i-1), c=colors[i], s=19,
                       label=str(seed) if j==0 else None,zorder=3)
        ax.scatter(row["mean"],j,facecolor="white",edgecolor=".2",marker="D",s=25,zorder=4)
    ax.set(yticks=range(5),yticklabels=[label for _,label in display],xlabel="Change in 600 s vehicle-time [veh·s]")
    ax.invert_yaxis()
    ax.legend(frameon=False, title="Seed", ncol=3, fontsize=7, loc="best")

    ax = axes[1,1]
    ax.set_title("D   Partial release just before green closes", loc="left", fontweight="bold")
    t = pd.read_csv(diagnostics/"traces.csv")
    subset = t.query("case == 'archived_partial/2/11' and forced_first == greedy_first")
    for name, seed, color, label in (
            ("ctm_undiscounted",-1,".12","CTM"),
            ("derived_relevant",514,colors[1],"Derived / minus B2 (514)"),
            ("derived_relevant",515,colors[0],"Derived / minus B2 (515)")):
        traj = subset[(subset.policy==name)&(subset.seed==seed)]
        for col, style in (("main_exit","-"),("side_exit","--")):
            y = np.r_[0., traj[col].cumsum()]
            ax.step(np.arange(len(y)),y,where="post",color=color,ls=style,lw=1.4,
                    label=label if col == "main_exit" else None)
    ax.axvline(13,color=".67",lw=1.)
    ax.text(13.35,.27,"J2 closes",color=".35")
    ax.set(xlim=(0,24), xlabel="Time after decision [s]",ylabel="Cumulative exits [veh]")
    ax.legend(frameon=False,fontsize=7,loc="upper left",
              title="Solid: J2 mainline   Dashed: J1 side road", title_fontsize=7)
    fig.savefig(diagnostics/"physics_credit.pdf")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs",type=Path,required=True)
    parser.add_argument("--diagnostics",type=Path,required=True)
    args = parser.parse_args()
    table, exposure = verify(args.runs, args.diagnostics)
    effects, baselines = comparisons(table)
    metric, pairs = mechanism_summary(pd.read_csv(args.diagnostics/"responses.csv"))
    for name, output in (("heldout",table),("training_exposure",exposure),("factorial_contrasts",effects),
                         ("paired_baselines",baselines),("mechanism_metrics",metric),("mechanism_pairs",pairs)):
        output.to_csv(args.diagnostics/f"{name}.csv",index=False)
    figure(effects,args.diagnostics)


if __name__ == "__main__":
    main()
