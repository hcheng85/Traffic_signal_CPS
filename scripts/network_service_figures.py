"""Render the partial-service and imitation comparisons from archived CSVs."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def release_figure(study):
    cases = pd.read_csv(study / "release_cases.csv")
    curve = pd.read_csv(study / "release_curves.csv")
    trace = pd.read_csv(study / "release_traces.csv")
    fig, axes = plt.subplots(1, 3, figsize=(11., 3.3), layout="constrained")
    blue, orange = "#106b92", "#ae5330"
    ax = axes[0]
    sample = cases.query("group == 2").sort_values("offset")
    ax.axhline(0, color=".68", lw=1)
    ax.plot(sample.offset, sample.ctm_gap, "o-", ms=4, color=blue, label="Optimized CTM")
    ax.plot(sample.offset, sample.partial_theory_gap, "o", mfc="none", ms=8, mec=orange,
            label="Partial-release theory")
    ax.set(xlabel="J2 cycle offset [s]", ylabel="Switch − keep [veh·s]", title="Timing dependence")
    ax.legend(frameon=False)
    ax = axes[1]
    chosen = "dry/2/9"
    rows = curve.query("case == @chosen and duration <= 12")
    ax.plot(rows.duration, rows.predicted_cost, color=blue, label="Theory, specified continuation")
    ax.plot(rows.duration, rows.same_plan_ctm, "o", mfc="none", mec=orange, label="Same-plan CTM")
    ax.plot(rows.duration, rows.optimal_ctm, "--", color=".35", label="Optimized CTM at fixed duration")
    ax.set(xlabel="Initial upstream green [s]", ylabel="Network occupancy cost [veh·s]",
           title="Partial release at offset 9 s")
    ax.legend(frameon=False)
    ax = axes[2]
    selected = trace.query("case == @chosen")
    for movement, color, label in (("a2_exit", blue, "J2 mainline"), ("b1_exit", orange, "J1 side road")):
        for kind, style in (("keep", "-"), ("switch", "--")):
            series = selected.loc[selected.kind == kind, movement]
            ax.step(np.arange(len(series)+1), np.r_[0, series.cumsum()], where="post",
                    color=color, ls=style, label=f"{label}, {kind} first")
    ax.axvline(15, color=".65", lw=1)
    ax.set(xlim=(0, 24), xlabel="Time from decision [s]", ylabel="Cumulative exits [veh]",
           title="Discharge histories")
    ax.legend(frameon=False, loc="center right")
    fig.savefig(study / "partial_release.pdf")
    plt.close(fig)


def imitation_figure(imitation):
    metrics = pd.read_csv(imitation / "metrics.csv")
    closed = pd.read_csv(imitation / "closed_loop.csv")
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.2), layout="constrained")
    modes = ("local", "augmented", "derived")
    colors = ("#c06945", "#617353", "#31669e")
    ax = axes[0]
    for i, (panel, label) in enumerate((("dry", "Independent dry"), ("residual_supply", "Residual supply"),
                                       ("ordinary_visited", "Visited"))):
        for j, (mode, color) in enumerate(zip(modes, colors)):
            rows = metrics.query("panel == @panel and mode == @mode").sort_values("seed")
            ax.scatter(i + (j-1)*.23 + np.linspace(-.05, .05, len(rows)),
                       100*rows.balanced_accuracy, color=color, label=mode if i == 0 else None)
    ax.set(xticks=(0,1,2), xticklabels=("Independent\ndry", "Residual\nsupply", "Visited"),
           ylabel="Balanced accuracy [%]", ylim=(0, 105))
    ax.legend(frameon=False, loc="lower left")
    ax = axes[1]
    ref = closed.query("mode == 'ctm_mpc'").set_index("case").network_cost
    names = (*modes, "fixed", "adb", "reward_local_local", "reward_both_global", "dqn")
    display = ("Local", "Augmented", "Derived", "Fixed", "ADB", "RL local / local",
               "RL augmented / network", "Frozen DQN")
    for i, mode in enumerate(names):
        rows = closed.query("mode == @mode").copy()
        rows["difference"] = rows.network_cost - rows.case.map(ref)
        differences = rows.groupby("seed").difference.mean()
        ax.scatter(differences, i + np.linspace(-.15, .15, len(differences)) if len(differences) > 1 else [i],
                   c=colors[i] if i < 3 else ".35")
    ax.axvline(0, color=".65", lw=1)
    ax.set(yticks=range(len(names)), yticklabels=display, xlabel="Cost above CTM MPC [veh·s]")
    ax.invert_yaxis()
    fig.savefig(imitation / "imitation.pdf")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, required=True)
    parser.add_argument("--imitation", type=Path)
    args = parser.parse_args()
    plt.rcParams.update({"font.size": 8, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})
    release_figure(args.study)
    if args.imitation:
        imitation_figure(args.imitation)


if __name__ == "__main__":
    main()
