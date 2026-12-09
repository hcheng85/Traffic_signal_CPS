"""Render manuscript figures from archived data. Runs no traffic simulations."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import SymLogNorm, to_rgb
from matplotlib.patches import FancyArrowPatch, Rectangle
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT.parent / "outputs"
ISOLATED = OUTPUTS / "investigation/final_diagnostics"
CREDIT = OUTPUTS / "investigation/research_physics_credit/diagnostics"
FIGURES = ROOT / "figures"
BLUE, RUST, GREEN, GRAY = "#146078", "#ad4929", "#34765b", "#51575e"
PLT_STYLE = {"font.size": 9.5, "axes.labelsize": 9.5, "axes.titlesize": 10.5,
             "axes.spines.top": False, "axes.spines.right": False,
             "legend.fontsize": 8, "figure.dpi": 120, "pdf.fonttype": 42}


def write(fig, filename):
    fig.savefig(FIGURES / f"{filename}.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def title(ax, letter, message):
    ax.set_title(f"{letter}  {message}", loc="left", fontweight="bold")


def arrow(ax, start, end, color=GRAY):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=10,
                                color=color, linewidth=1.2))


def setup(config):
    fig, axes = plt.subplots(1, 2, figsize=(7.75, 2.55), layout="constrained",
                             gridspec_kw={"width_ratios": (1.36, 1.)})
    ax, flux = axes
    ax.set(xlim=(-.4, 12), ylim=(0.1, 3.6))
    ax.axis("off")
    title(ax, "A", "Two conflicting approaches")
    for y, name, color in ((2.3, "A", BLUE), (1.2, "B", RUST)):
        ax.add_patch(Rectangle((2.1, y-.19), 6.0, .38, facecolor=color, alpha=.12))
        for cell in range(11):
            ax.plot([2.1+.6*cell]*2, [y-.19, y+.19], color=color, lw=.7)
        ax.plot([2.1, 8.1], [y-.19]*2, color=color, lw=.75)
        ax.plot([2.1, 8.1], [y+.19]*2, color=color, lw=.75)
        ax.plot([8.1, 8.1], [y-.24, y+.24], color=color, lw=3.)
        ax.text(-.4, y, f"{name}: queue", ha="left", va="center", color=color)
        arrow(ax, (1.55,y), (2.08,y), color)
        arrow(ax, (8.18,y), (9.1,y), color)
    ax.add_patch(Rectangle((9.1, .83), 2.5, 1.83, facecolor="white", edgecolor=".6"))
    ax.text(10.35, 1.75, "Signal\nsets outlet\nflow", ha="center", va="center")
    ax.annotate("Stop lines", (8.1,2.54), xytext=(8.1,2.97), ha="center", size=8.5,
                arrowprops={"arrowstyle":"-", "color":GRAY})
    ax.text(5.1, .58, "150 m per approach, divided into 10 cells", ha="center", size=8.7)
    ax.text(5.1, .26, "Vehicles leave the model after service at either stop line.",
            ha="center", size=8.1, color=GRAY)
    vf, w, jam = (config[x] for x in ("free_speed", "wave_speed", "jam_density"))
    critical = w*jam/(vf+w)
    capacity = vf*critical
    title(flux, "B", "Road flow versus density")
    flux.plot([0,critical], [0,capacity], color=BLUE, lw=2)
    flux.plot([critical,jam], [capacity,0], color=RUST, lw=2)
    flux.axhline(config["saturation_rate"], color=GRAY, lw=.8, ls=":")
    flux.scatter(critical,capacity,color=GRAY,s=16)
    flux.text(.108, .60, "outlet limit $\\mu$ = 0.56", ha="center", size=8, color=GRAY)
    flux.text(.026,.23,"free flow\n15 m/s",ha="left",color=BLUE,size=8.3)
    flux.text(.113,.36,"congested\nbackward wave\n5 m/s",ha="center",color=RUST,size=8.3)
    flux.set(xlim=(0,.153),ylim=(0,.67),xticks=[0,.0375,.15],yticks=[0,.25,.5625],
             xticklabels=["0",".0375",".15"],yticklabels=["0",".25",".5625"],
             xlabel="Density [vehicles/m]",ylabel="Flow [vehicles/s]")
    write(fig, "revision_setup")


def timeline():
    # Scaled illustration of the analytical batch plans, separate from CTM data.
    tau, a, b, mu, lost, gmin = 4, 2, 4, .56, 5, 8
    a_end = tau + a/mu
    b_green = max(gmin,b/mu)
    fig, ax = plt.subplots(figsize=(7.75, 2.18),layout="constrained")
    for y, intervals in (
            (1, [(0,tau,"Hold A",BLUE,.20),(tau,a_end,"Serve A",BLUE,.87),
                 (a_end,a_end+lost,"split",GRAY,.17),
                 (a_end+lost,a_end+lost+b/mu,"Serve B",RUST,.88)]),
            (0, [(0,lost,"split",GRAY,.17),(lost,lost+b/mu,"Serve B",RUST,.88),
                 (lost+b/mu,lost+b_green,"",RUST,.15),
                 (lost+b_green,2*lost+b_green,"Clearance",GRAY,.17),
                 (2*lost+b_green,2*lost+b_green+a/mu,"Serve A",BLUE,.87)])):
        for lo, hi, label, color, alpha in intervals:
            face=tuple(alpha*c+1-alpha for c in to_rgb(color))  # opaque tint hides the guide line
            ax.barh(y,hi-lo,left=lo,height=.43,color=face,edgecolor="white",zorder=1)
            if label=="split":  # 3 s yellow, then 2 s all-red, each labeled in its own part
                for x, part in ((lo+1.5,"3 s"),(lo+4,"2 s")):
                    ax.text(x,y,part,ha="center",va="center",color="#1f252a",size=8.1)
            elif label:
                ax.text((lo+hi)/2,y,label,ha="center",va="center",
                        color="white" if alpha>.5 else "#1f252a",size=8.1)
    ax.axvline(tau, color=BLUE, lw=1, ls=":", zorder=0)
    ax.text(tau+.15,1.42,"A batch arrives",ha="left",color=BLUE,size=8.2)
    # Mark the yellow/all-red split on the two first clearances.
    for y, start in ((1,a_end),(0,0)):
        ax.vlines(start+3,y-.20,y+.20,color=GRAY,lw=.7)
    ax.set(xlim=(0,22.2),ylim=(-.53,1.64),yticks=(1,0),yticklabels=("Keep first","Switch first"),
           xticks=[0,4,8,12,16,20],xlabel="Seconds after the decision")
    ax.tick_params(axis="y",length=0)
    write(fig,"revision_timeline")


def theory_validation(independent):
    crossings = pd.read_csv(ISOLATED/"boundaries.csv").query("panel == 'independent'").dropna(subset=["first_ctm_switch"])
    fig, axes = plt.subplots(1,2,figsize=(7.75,2.85),layout="constrained")
    ax, compare = axes
    title(ax,"A","Where does the preferred action change?")
    ax.plot([1,6.1],[1,6.1],color=".6",lw=1,label="Agreement")
    ax.scatter(crossings.theory_tau,crossings.first_ctm_switch,c=BLUE,s=33,zorder=3)
    offsets = {3:(5,-11),4:(6,5),5:(5,5),6:(4,9),8:(-16,-14),10:(-21,8)}
    for row in crossings.itertuples():
        ax.annotate(f"{row.b:g}",(row.theory_tau,row.first_ctm_switch),xytext=offsets[row.b],
                    textcoords="offset points",size=8,color=BLUE)
    ax.set(xlim=(1,6.2),ylim=(1,6.2),xlabel="Analytical threshold [s]",ylabel="First CTM switch on grid [s]")
    ax.text(.98,.05,"Labels: vehicles waiting on B",ha="right",transform=ax.transAxes,size=8)
    title(compare,"B","How close are the same-plan costs?")
    limit = 57
    compare.plot([-limit,limit],[-limit,limit],color=".6",lw=1)
    compare.axhline(0,color=".76",lw=.7)
    compare.axvline(0,color=".76",lw=.7)
    compare.scatter(independent.theory_gap,independent.paired_ctm_gap,s=15,alpha=.8,color=BLUE)
    compare.set(xlim=(-limit,limit),ylim=(-limit,limit),
                xlabel="Analytical switch − keep [veh·s]",ylabel="Same-plan CTM [veh·s]")
    write(fig,"revision_theory")


def switching(independent):
    fig, axes = plt.subplot_mosaic([["Theory","CTM","DQN"],["Cost","Cost","Score"]],
                                  figsize=(7.75,4.35),layout="constrained",
                                  gridspec_kw={"height_ratios":[1.05,1.]})
    doses = sorted(independent.b.unique())
    times = sorted(independent.tau.unique())
    upper = [axes[key] for key in ("Theory","CTM","DQN")]
    norm = SymLogNorm(linthresh=3,vmin=-200,vmax=200)
    for index, (ax, label, column) in enumerate(zip(upper, ("Two-plan theory","Optimized CTM","DQN score"),
                                                   ("theory_gap","ctm_gap","dqn_gap"))):
        pivot = independent.pivot(index="b",columns="tau",values=column).loc[doses,times]
        im = ax.imshow(pivot,origin="lower",aspect="auto",cmap="RdBu_r",norm=norm,
                       interpolation="nearest")
        ax.set_xticks(range(7),[f"{v:.0f}" for v in times])
        ax.set_yticks(range(7),[f"{v:.0f}" for v in doses] if index==0 else [])
        ax.set_title(label)
        if index==0:
            ax.set_ylabel("Vehicles waiting on B")
        # Outlined cells are the measured B=4 slice; no interpolated contour.
        ax.add_patch(Rectangle((-.48,doses.index(4)-.48),6.96,.96,
                               fill=False,edgecolor="#161616",lw=.85))
    bar=fig.colorbar(im,ax=upper,location="right",shrink=.9,pad=.03,ticks=(-200,-20,0,20,200),
                     format="%g")
    bar.ax.set_title("veh·s",size=8)
    sample=independent[independent.b==4].sort_values("tau")
    a,b = (axes[x] for x in ("Cost","Score"))
    a.axhline(0,color=".58",lw=.8)
    a.plot(sample.tau,sample.theory_gap,"o--",ms=3,lw=1,color=BLUE,label="Two-plan theory")
    a.plot(sample.tau,sample.ctm_gap,"s-",ms=3.5,lw=1.2,color=RUST,label="Optimized CTM")
    a.set(xlabel="Front delay on A [s]", ylabel="Switch − keep [veh·s]", xticks=range(7))
    a.legend(frameon=False,loc="upper right")
    a.set_title("Slice at four vehicles waiting on B",loc="left")
    b.plot(sample.tau,sample.dqn_gap,"o-",ms=3.5,color=RUST)
    b.set(xlabel="Front delay on A [s]",ylabel="DQN gap [veh·s]",xticks=range(7),ylim=(82,159))
    b.set_title("DQN keeps at every delay",loc="left")
    write(fig,"revision_switching")


def independent_returns():
    state="wave_5102_53"
    returns = pd.read_csv(ISOLATED/"value_gaps.csv").query("state == @state").set_index("horizon")
    cont = pd.read_csv(ISOLATED/"deterministic_continuation.csv").set_index("state").loc[state]
    fig, axes=plt.subplots(1,2,figsize=(7.75,2.2),layout="constrained",
                           gridspec_kw={"width_ratios":(1.05,1.)})
    a,b=axes
    title(a,"A","Network score and frozen rollouts")
    a.axvline(0,color=".6",lw=1)
    a.scatter(returns.dqn_gap.iloc[0],2,color=RUST,s=38,label="Network",zorder=3)
    for y,k in enumerate((180,40)):
        r=returns.loc[k]
        a.errorbar(r["mean"],y,xerr=[[r["mean"]-r.low],[r.high-r["mean"]]],fmt="o",
                   color=BLUE,elinewidth=1.1,capsize=2,ms=5)
    a.set(yticks=(2,1,0),yticklabels=("DQN score","40 s replay","180 s replay"),
          xlabel="Discounted gap [veh·s]",xlim=(-12,12))
    title(b,"B","Cost of the learned continuation")
    values=[cont.dqn_keep-cont.ctm_keep,cont.dqn_switch-cont.ctm_switch]
    b.barh([1,0], values,color=[RUST,BLUE],height=.5)
    for y,x in zip((1,0),values):
        b.text(max(x+.28,.25),y,f"{x:.2f}",va="center",size=8.5)
    b.set(yticks=(1,0),yticklabels=("Keep first","Switch first"),xlim=(0,16.7),
          xlabel="Cost above optimized branch [veh·s]")
    write(fig,"revision_returns")


def corridor():
    states=pd.read_csv(CREDIT/"states.csv")
    trace=pd.read_csv(CREDIT/"traces.csv")
    fig, axes=plt.subplot_mosaic([["Road","Window"],["Trace","Trace"]],
                                figsize=(7.75,3.85),layout="constrained",
                                gridspec_kw={"height_ratios":(1.,1.15)})
    r,w,d=(axes[key] for key in ("Road","Window","Trace"))
    title(r,"A","A crossing becomes an internal transfer")
    r.set(xlim=(0,10),ylim=(0,4)); r.axis("off")
    for x,label in ((2.0,"J1"),(7.4,"J2")):
        r.add_patch(Rectangle((x-.46,1.75),.92,.92,edgecolor=".4",facecolor=".94"))
        r.text(x,2.21,label,ha="center",va="center",weight="bold")
        arrow(r,(x,.7),(x,1.72),RUST)
        r.text(x,.5,"Side road",ha="center",va="center",size=8)
        arrow(r,(x+.45,1.81),(x+1.28,1.15),RUST)
        r.text(x+1.35,1.02,"Side exit",ha="center",va="center",size=7.8,color=RUST)
    for lo,hi in ((.05,1.52),(2.48,6.92),(7.89,9.88)):
        arrow(r,(lo,2.24),(hi,2.24),BLUE)
    r.text(4.7,2.59,"150 m / 10 s in free flow",size=8.5,ha="center")
    r.text(8.86,2.57,"Mainline exit",size=8,ha="center")
    title(w,"B","Same traffic, different J2 green")
    for y,row in zip((1,0),states.query("panel == 'timing_anchor'").sort_values("member").itertuples()):
        w.barh(y,24-int(row.member),height=.37,color=GREEN,alpha=.75)
        w.text(24.5,y,f"{'Keep' if row.gap>0 else 'Switch'} ({row.gap:+.2f} veh·s)",
               va="center",fontsize=7.9)
    w.axvline(13,color=RUST,ls="--",lw=1)
    w.text(13.4,.5,"First J2 arrival",color=RUST,size=8,va="center")
    w.set(xlim=(0,38),yticks=(1,0),yticklabels=("24 s left","6 s left"),
          xticks=(0,6,13,24),xlabel="J2 green remaining after the decision [s]")
    title(d,"C","Partial service at a 13-second closing window")
    selection=trace.query("case == 'archived_partial/2/11' and forced_first == greedy_first")
    for (policy, seed, color, label) in (
            ("ctm_undiscounted",-1,"#101010","CTM, switch at 3 s"),
            ("derived_relevant",514,RUST,"Learned J1 policy, switch at 4 s"),
            ("derived_relevant",515,BLUE,"Learned J1 policy, switch at 0 s")):
        path=selection[(selection.policy==policy)&(selection.seed==seed)].sort_values("t")
        for column, style in (("main_exit","-"),("side_exit","--")):
            y=np.r_[0.,path[column].cumsum()]
            d.step(np.arange(y.size),y,where="post",color=color,ls=style,lw=1.5,
                   label=label if column=="main_exit" else None)
    d.axvline(13,color=".55",lw=.8)
    d.text(13.35,.94,"J2 closes",size=8,color=GRAY)
    d.set(xlim=(0,24),ylim=(-.15,4.25),xlabel="Time after decision [s]",ylabel="Cumulative exits [veh]")
    d.legend(frameon=False,loc="upper left",title="Solid: mainline / dashed: side road",title_fontsize=8)
    write(fig,"revision_corridor")


def inlet_departures():
    """Redraw the archived Appendix E departure differences with an unclipped axis label."""
    detail=pd.read_csv(ISOLATED/"inlet_trajectories.csv")
    audit_rows=pd.read_csv(ISOLATED/"inlet_audit.csv").set_index(["demand","horizon","view"])
    fig, axes=plt.subplots(1,3,figsize=(7.75,2.3),layout="constrained")
    for ax, (demand, horizon, intervention, heading) in zip(axes, (
            ("dry",40,"blocked","(a) Dry placement"),
            ("high",40,"metered","(b) High demand"),
            ("moderate",50,"metered","(c) Moderate demand, 50 s"))):
        chunk=detail.query("demand == @demand and horizon == @horizon")
        for view, color in (("open",BLUE),(intervention,RUST)):
            departed=(chunk[chunk.view==view].groupby(["first","t"]).departed_before.sum()
                      .unstack("first"))
            difference=departed[0]-departed[1]
            # Equation (4) with dt = 1 s: the summed difference is the switch-minus-keep gap.
            assert abs(difference.sum()-audit_rows.at[(demand,horizon,view),"ctm_gap"])<1e-8
            ax.step(difference.index,difference,where="post",color=color,lw=1.4,label=view)
        ax.axhline(0,color=".55",lw=.7)
        ax.set(xlabel="Time from decision [s]")
        ax.set_title(heading,loc="left",fontsize=9.5)
        ax.legend(frameon=False,fontsize=7.8,loc="upper right")
    axes[0].set_ylabel("Keep $-$ switch\ndepartures [veh]")
    write(fig,"revision_inlet")


def audit(independent, full_landscape):
    """Recompute the quoted headline quantities from the immutable evidence."""
    expected = {
        "theory_gap":47, "adb_gap":49, "arrival_gap":49, "count_gap":26, "dqn_gap":25,
    }
    # The archived comparison uses keep on near machine-zero ties.
    ref = independent.ctm_gap < -1e-9
    assert ref.sum() == 23
    for column, count in expected.items():
        assert int(((independent[column] < -1e-9)==ref).sum()) == count, column
    # Base rates: a constant keep rule matches every CTM keep; the DQN switches in three states.
    assert int((~ref).sum())==26 and int((independent.dqn_action==1).sum())==3
    assert int(((independent.dqn_action==1)&ref).sum())==1
    cross=pd.read_csv(ISOLATED/"boundaries.csv").query("panel == 'independent'").dropna(subset=["first_ctm_switch"])
    err=(cross.first_ctm_switch-cross.theory_tau).abs()
    assert len(cross)==6 and round(err.max(),2)==.50 and round(err.mean(),2)==.24
    gap_err=(independent.theory_gap-independent.paired_ctm_gap).abs()
    assert (round(gap_err.mean(),2),round(gap_err.max(),2))==(1.98,4.00)
    visits=full_landscape.query("panel == 'visited'")
    assert len(visits)==32 and int(((visits.ctm_gap < -1e-9)==visits.dqn_action).sum())==31
    assert int(((visits.ctm_gap < -1e-9)==visits.dqn_action)[visits.visited_stratum_selected].sum())==8
    assert int((visits.ctm_gap >= -1e-9).sum())==30  # always-keep base rate on visited states
    actions=pd.read_csv(ISOLATED/"policy_actions.csv")
    masked=actions.query("panel == 'independent' and model.str.startswith('rate_free')").merge(
        independent[["state","ctm_gap"]],on="state")
    masked["agree"]=masked.action==(masked.ctm_gap < -1e-9)
    assert sorted(masked.groupby("model").agree.sum())==[24,24,37]
    assert sorted(masked.groupby("model").action.mean().round(2))==[.08,.59,.86]
    students=actions.query("panel == 'independent' and model.str.startswith('student_full')").merge(
        independent[["state","ctm_gap"]],on="state")
    students["agree"]=students.action==(students.ctm_gap < -1e-9)
    assert sorted(students.groupby("model").agree.sum())==[46,48,49]
    stopped=actions.query("panel == 'independent' and model.str.startswith('student_counts')").merge(
        independent[["state","ctm_gap"]],on="state")
    stopped["agree"]=stopped.action==(stopped.ctm_gap < -1e-9)
    assert sorted(stopped.groupby("model").agree.sum())==[30,33,33]
    example=independent[independent.b==4].set_index("tau")
    assert np.allclose(example.loc[[2,4],"ctm_gap"],[8.,-4.])
    snapshot=pd.read_csv(OUTPUTS/"final/episode_metrics.csv")
    means=snapshot.groupby("policy").total_vehicle_seconds.mean()
    assert len(snapshot)==72 and snapshot[["conflicting_green_sat","signal_action_sat",
                                            "boundary_queue_sat","service_window_sat"]].all().all()
    paired=snapshot.pivot(index=["profile","seed"],columns="policy",values="total_vehicle_seconds")
    assert len(paired)==24 and np.allclose(sorted(means),[4786.23,4939.37,5496.40],atol=.01,rtol=0)
    for name, percent, wins in (("Fixed-time",12.9,20),("Max-pressure",3.1,16)):
        diff=paired["Double-DQN"]-paired[name]
        assert round(-100*diff.mean()/means[name],1)==percent and (diff<0).sum()==wins
    boot=json.loads((OUTPUTS/"final/paired_bootstrap.json").read_text())
    for name, expected_difference in (("Fixed-time",(-710,-1004,-428)),("Max-pressure",(-153,-329,24))):
        result=boot[name]
        actual=tuple(round(result[key]) for key in
                     ("mean_difference_vehsec","bootstrap_ci_low","bootstrap_ci_high"))
        assert actual==expected_difference
    stress=pd.read_csv(OUTPUTS/"final/stress_results.csv").query("demand_A == .45 and demand_B == .45")
    assert len(stress)==2 and not stress.boundary_queue_sat.any()
    study=json.loads((OUTPUTS/"investigation/seed_study/summary.json").read_text())
    assert len(study["training_seeds"])==10
    rate_masked=study["variants"]["no_rate_obs"]
    assert round(rate_masked["percent_vs_mp"],1)==-9.7
    assert tuple(rate_masked["ci95_fresh_run"])==(-610.1,-334.5)
    assert tuple(study["variants"]["original"]["ci95_fresh_run"])==(-402.8,19.6)
    returns=pd.read_csv(ISOLATED/"value_gaps.csv").query("state == 'wave_5102_53'").set_index("horizon")
    assert tuple(returns.loc[180,["mean","low","high"]].round(2))==(7.95,5.10,10.32)
    assert tuple(returns.loc[40,["mean","low","high"]].round(2))==(3.20,2.64,3.65)
    assert round(returns.dqn_gap.iloc[0],2)==-9.32
    continuation=pd.read_csv(ISOLATED/"deterministic_continuation.csv").set_index("state").loc["wave_5102_53"]
    assert round(continuation.ctm_switch-continuation.ctm_keep,2)==16.34
    assert round(continuation.dqn_switch-continuation.dqn_keep,2)==2.76
    assert round(continuation.dqn_keep-continuation.ctm_keep,2)==13.59
    assert abs(continuation.dqn_switch-continuation.ctm_switch)<1e-9
    inlet=pd.read_csv(ISOLATED/"inlet_audit.csv").query("demand == 'high' and horizon == 40").set_index("view")
    assert np.allclose(inlet.loc[["open","metered"],"ctm_keep"],[405.34,450.44],rtol=0,atol=1e-8)
    assert np.allclose(inlet.loc[["open","metered"],"ctm_switch"],[442.40,442.40],rtol=0,atol=1e-8)
    assert round(inlet.at["metered","cap_aware_curve_gap"],2)==53.60
    corridor_states=pd.read_csv(CREDIT/"states.csv").query("panel == 'timing_anchor'").sort_values("member")
    assert tuple(corridor_states.gap.round(2))==(21.36,-4.)
    paths=pd.read_csv(CREDIT/"continuations.csv").query(
        "case == 'archived_partial/2/11' and forced_first == greedy_first")
    for policy, seed, expected in (("ctm_undiscounted",-1,(3,.56,.56,113.20)),
                                    ("derived_relevant",514,(4,1.12,.56,117.20)),
                                    ("derived_relevant",515,(0,0.,0.,116.32))):
        row=paths[(paths.policy==policy)&(paths.seed==seed)].iloc[0]
        assert np.allclose(row[["switch_at","transferred_before_switch","main_before_close","network_cost"]]
                           .to_numpy(dtype=float),expected,rtol=0,atol=1e-8)
    theory=pd.read_csv(OUTPUTS/"investigation/research_partial_service/theory/release_cases.csv")
    assert len(theory)==72 and not theory.any_blocked.any()
    assert np.max(np.abs(theory.ctm_gap-theory.partial_theory_gap))<1e-10
    credit=pd.read_csv(CREDIT/"heldout.csv")
    average=credit.groupby("policy").network_cost.mean()
    raw=(average.augmented_global+average.augmented_relevant)/2
    derived=(average.derived_global+average.derived_relevant)/2
    assert round(derived-raw)==-430 and round(100*(raw-derived)/raw,1)==3.7
    assert average.adb_j1<min(average.derived_global,average.derived_relevant)
    best=average[["augmented_global","augmented_relevant","derived_global","derived_relevant"]].min()
    assert best==average.derived_relevant
    assert round(best-average.archive_local_local)==107 and round(best-average.adb_j1)==465
    assert len(credit.case.unique())==36
    assert (credit.groupby("case").arrival_sha256.nunique()==1).all()  # common streams
    assert [round(average[name]) for name in ("original_dqn","fixed_j1","derived_relevant",
                                              "archive_local_local","adb_j1")]==[12422,11659,11023,10916,10557]
    # Section 6.2: free-flow arrival-curve gaps and the opening-example threshold.
    for column in ("adb_gap","arrival_gap"):
        assert (independent[column]-independent.ctm_gap).abs().max()<6e-14
    assert round(2/6*(10+max(8-4/.56,0)),2)==3.62
    partial=pd.read_csv(CREDIT/"continuations.csv")
    partial=partial.query("case.str.startswith('archived') and forced_first == greedy_first").copy()
    optimum=partial.query("policy == 'ctm_undiscounted'").set_index("case").network_cost
    agents=partial.query("policy in ['augmented_global','augmented_relevant','derived_global','derived_relevant']")
    assert len(agents)==36
    assert (np.abs(agents.network_cost-agents.case.map(optimum))<1e-8).sum()==1
    print("Archived scope, performance, threshold, learning and corridor values verified.")


def main():
    plt.rcParams.update(PLT_STYLE)
    all_states=pd.read_csv(ISOLATED/"landscape.csv")
    independent=all_states.query("panel == 'independent'")
    audit(independent,all_states)
    data=json.loads((OUTPUTS/"final/experiment_config.json").read_text())
    setup(data["traffic_config"])
    timeline()
    theory_validation(independent)
    switching(independent)
    independent_returns()
    corridor()
    inlet_departures()


if __name__=="__main__":
    main()
