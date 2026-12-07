# Report evidence and build record

[Final manuscript](final_report.pdf) · [LaTeX source](final_report.tex) · [Presentation outline](PRESENTATION_OUTLINE.md)

The isolated evidence is archived on `class-project` at `14373cb`. The corridor results are archived through `2a454fe` on the research branch. The revision starts at `a6cc9fb` on `class-report/final-revision`. It reads and reaggregates existing data and uses the original bibliography. The revised report has 10 numbered pages through the conclusion, with references beginning on the last main-text page, and 16 pages total. The corridor section occupies parts of pages 8–9 (under two pages of content).

## Course requirements checked

The instructor's local copies of `CSCI_513_Final_Report_Template.pdf` and `CSCI_513_Final_Report_Rubric.pdf` were available and read. The report retains the requested abstract, Introduction, Background/Related Work, Solution Overview, Methods, Implementation, Experimental Results, Conclusion and References. The optional appendices carry proofs and supporting experiments. The rubric assigns 35 points each to technical rigor and results, 20 to context and novelty, and 10 to clarity. It asks authors to explain where formal reasoning applies and distinguish proof from empirical evidence. The available documents specify neither a report page limit nor a talk duration. The outline's nine-slide, roughly eight-minute structure is an editorial choice. Course files remain outside version control.

## Sources for each main result

| Report item | Archived evidence and check |
| --- | --- |
| Figure 1 and signal parameters | `outputs/final/experiment_config.json`, and the flux and automaton in `traffic_cps/core.py`. Figure 1 is conceptual geometry and a plot of the specified triangular flux. The road capacity and the separate outlet limit are distinguished. |
| Figures 2 and 3 | The feedback diagram follows the interfaces in `core.py` and `rl.py`. The analytical service schedule is drawn at the stated illustrative values. Its times follow the two legal complete-service plans, with 5 s clearance and the minimum B green. |
| Table 1 and finite-trace checks | `outputs/final/episode_metrics.csv`, `paired_bootstrap.json`, `baseline_validation.csv`, `experiment_config.json` and `stress_results.csv`. Pair by profile and seed. Rechecked 72 snapshot rows, means, differences, wins and paired intervals. The 12.9% and 3.1% are relative to their respective baseline means. |
| Figure 4 and the opening count-preserving reversal | `outputs/investigation/final_diagnostics/{landscape,boundaries,metrics}.csv`. Rechecked the +8/−4 veh-s CTM pair, six observed crossovers, threshold errors, and same-plan error (1.98 mean, 4.00 maximum veh-s). Keep wins numerical ties. Full optimized CTM and the same rounded candidate plans are distinct references. |
| Figure 5 and controller agreement | `landscape.csv` and `policy_actions.csv` in the same folder. Reproduce signed gaps on the sampled grid and the slice at four vehicles waiting. The color scale is shared and cells are displayed without interpolation. Rechecked 47/49 theory, 49/49 arrival-curve Bellman and ADB, 25/49 DQN, 46–49/49 full-input and 30–33/49 stopped-view students. The fresh visited set has 31/32 candidate agreement and 8/9 after stratification. These sets are diagnostic, with their own denominators. |
| Figure 6, frozen values and continuation | `value_gaps.csv`, `paired_returns.csv` and `deterministic_continuation.csv` in the same folder. The figure uses the saved wave state `wave_5102_53`, finite discounted horizons of 40 and 180 s, and matched futures. The deterministic branch comparison holds the arrival forecast fixed. The network gap conversion changes units and sign, not the training objective. |
| Figure 7 and concise corridor extension | `outputs/investigation/research_physics_credit/diagnostics/{states,continuations,traces,heldout,factorial_contrasts,mechanism_pairs}.csv` and `outputs/investigation/research_partial_service/theory/release_cases.csv`. Matched timing anchors give +21.36/−4.00 veh-s; the separate closing example gives the 0/3/4 s traces and associated costs. The same current-window mass exits in both keep histories. The 72-state validation concerns dry fixed-J2 free-flow cases. The derived-input gain is the mean contrast over the two rewards, not a pure representation change on identical observations. |
| Appendices | Original seed evidence is in `outputs/investigation/seed_study/`, count-only studies in `bellman/`, spatial and regime studies in `spatial_value/`, `arrival_rule/` and `regime/`, and boundary checks in `section9_evidence/`. The inlet section uses `final_diagnostics/{inlet_audit,inlet_trajectories}.csv`. The archived appendix figures were reused. |

The occupancy cost includes road travel and vehicles waiting upstream. It is not pure stopped delay. Comparisons across lengths subtract the matched permanent-green cost before dividing by mean arrivals. The original reference test suite recorded 36 passes. The later corridor suite recorded 58 passes. These are historical, and no test simulations, evaluation rollouts or training jobs were started for this revision.

## Editorial reproduction

From the repository root in the project Python environment with NumPy, pandas and Matplotlib installed:

```sh
awk '$2 ~ /^outputs\/final\//' SHA256SUMS.txt | shasum -a 256 -c
python report/make_revision_figures.py
cd report
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build final_report.tex
cp build/final_report.pdf final_report.pdf
```

The script rechecks numerical claims from the saved rows and writes the six vector `revision_*.pdf` figures. The architecture diagram is drawn in LaTeX. All 14 archived snapshot hashes matched. The checked-in PDF is the reviewed build. All pages were rasterized for a page-by-page layout check, with targeted inspection of the seven main figures; the final LaTeX log has no unresolved references, bibliography warnings or overfull boxes.
