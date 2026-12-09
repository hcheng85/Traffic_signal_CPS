# Report evidence and build record

[Final manuscript](final_report.pdf) · [LaTeX source](final_report.tex) · [Course-template version](final_report_csci513.pdf) ([source](final_report_csci513.tex)) · [Presentation outline](PRESENTATION_OUTLINE.md)

**Final verified build (2026-12-09).** The checked-in PDF is built from the final source, which adds `82febe6`'s corrections to the NGSIM comparison, exactness claims, frozen-DQN corridor comparison and threshold substitution. The verification pass made only layout and figure-label fixes; it changed no scientific content or data. No simulations, evaluation rollouts or training were run.

The isolated evidence is archived on `class-project` at `14373cb`. The corridor results are archived through `2a454fe` on the research branch. The four-approach and NGSIM results are on the teammate's branch `feature/four-approach-ngsim-extension` of `sauravcodes-dotcom/Traffic_signal_CPS` at `fcbf4c4`. They are cited there, not copied into this repository.

The first revision started at `a6cc9fb`. The rubric revision of 9 December 2026 starts at `e0b39b0` and follows [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md). Both read and reaggregate existing data only. The final PDF has 22 pages:
- the main text and conclusion end on page 13;
- references fill pages 13–16;
- appendices A–G fill pages 17–22.

The corridor and four-approach sections each take under one page of text plus Figure 7.

## Course-template version

`final_report_csci513.tex` applies the instructors' LaTeX template to the verified manuscript. It uses the template's preamble, course header, title block, numbered headings, `plain` bibliography style and one file per section. The section files are in `csci513_sections/`, named as in the template.

**What differs from `final_report.tex`:**
- The template's section titles "Background / Preliminaries and Related Work" and "Methods / Algorithms".
- The template's run-in labels on existing paragraphs: Motivation, Technical background, Prior approaches, System architecture, Novelty, Software framework, Integration details and Summary.
- Two citations: `plain` cannot print author names through `\citet`, so they read "Wei et al.~[n]" and "Ault et al.~[n]".
- Three Appendix F paths set with `\path` so they can break.
- Reference style: `plain` sorts references alphabetically and does not print DOIs, except the NGSIM DOI, which is in its note.

**What is the same:** every other sentence, number, figure, table and equation. Figure, table, equation, section and appendix numbers are unchanged, so the presentation outline applies to both versions.

**Layout:**
- `formal_reasoning.tex` is placed in Methods as §4.5. The template's guidance asks for formal reasoning throughout the report, not only at the end.
- The template's `\usepackage{amsmath,amssymb}` does not compile after `newtxmath` (`\Bbbk` already defined). `amssymb` is omitted because `newtxmath` already provides its symbols, and `amsthm` is loaded before `newtxmath`.

**Shared files:** figures, `references.bib` and the corridor and four-approach sections are used by both versions. All other section text is a copy, so an edit to it must be made in both versions.

**Build:** from `report/`, run `latexmk -pdf -outdir=build final_report_csci513.tex`. It produces 20 pages:
- the main text ends on page 12;
- references fill pages 12–14;
- appendices A–G fill pages 15–20.

All pages were inspected; the LaTeX and BibTeX logs have no warnings or overfull boxes.

## Course requirements checked

The instructor's local copies of `CSCI_513_Final_Report_Template.pdf` and `CSCI_513_Final_Report_Rubric.pdf` were available and read. The report retains the requested abstract, Introduction, Background/Related Work, Solution Overview, Methods, Implementation, Experimental Results, Conclusion and References. The optional appendices carry proofs and supporting experiments. The rubric assigns 35 points each to technical rigor and results, 20 to context and novelty, and 10 to clarity. It asks authors to explain where formal reasoning applies and distinguish proof from empirical evidence. The available documents specify neither a report page limit nor a talk duration. The outline's ten-slide, roughly nine-minute structure is an editorial choice. Course files remain outside version control.

The rubric revision maps the template's named items as follows:
- *Problem statement* (inputs, outputs, objective, requirements R1–R4) and *Contributions* are in §1.
- *Prior approaches* and how this work differs are in §2.
- *Assumptions and constraints* are in §3.
- *Novelty* and the template's *Emphasis on Formal Reasoning* are in §4.5. Its Table 1 separates proofs, exact computations and statistical estimates.
- *Integration details* are in §5.
- The key challenge overcome is named in §7.
- The team's contributions follow the conclusion.

## Sources for each main result

| Report item | Archived evidence and check |
| --- | --- |
| Figure 1 and signal parameters | `outputs/final/experiment_config.json`, and the flux and automaton in `traffic_cps/core.py`. Figure 1 is conceptual geometry and a plot of the specified triangular flux. The road capacity (0.5625 veh/s, the peak) and the separate outlet limit (μ = 0.56 veh/s, the dotted line) are labeled separately. |
| Figures 2 and 3 | The feedback diagram follows the interfaces in `core.py` and `rl.py`. The analytical service schedule is drawn at the stated illustrative values. Its times follow the two legal complete-service plans, with 5 s clearance and the minimum B green. |
| Table 2 (closed-loop performance) and finite-trace checks | `outputs/final/episode_metrics.csv`, `paired_bootstrap.json`, `baseline_validation.csv`, `experiment_config.json` and `stress_results.csv`. Pair by profile and seed. Rechecked 72 snapshot rows, means, differences, wins and paired intervals. The 12.9% and 3.1% are relative to their respective baseline means. |
| Figure 4 and the opening count-preserving reversal | `outputs/investigation/final_diagnostics/{landscape,boundaries,metrics}.csv`. Rechecked the +8/−4 veh-s CTM pair, six observed crossovers, threshold errors, and same-plan error (1.98 mean, 4.00 maximum veh-s). Keep wins numerical ties. Full optimized CTM and the same rounded candidate plans are distinct references. |
| Figure 5 and controller agreement | `landscape.csv` and `policy_actions.csv` in the same folder. Reproduce signed gaps on the sampled grid and the slice at four vehicles waiting. The color scale is shared and cells are displayed without interpolation. Rechecked 47/49 theory, 49/49 arrival-curve Bellman and ADB, 25/49 DQN, 46–49/49 full-input and 30–33/49 stopped-view students. The fresh visited set has 31/32 candidate agreement and 8/9 after stratification. These sets are diagnostic, with their own denominators. |
| Figure 6, frozen values and continuation | `value_gaps.csv`, `paired_returns.csv` and `deterministic_continuation.csv` in the same folder. The figure uses the saved wave state `wave_5102_53`, finite discounted horizons of 40 and 180 s, and matched futures. The deterministic branch comparison holds the arrival forecast fixed. The network gap conversion changes units and sign, not the training objective. |
| Figure 7 and concise corridor extension | `outputs/investigation/research_physics_credit/diagnostics/{states,continuations,traces,heldout,factorial_contrasts,mechanism_pairs}.csv` and `outputs/investigation/research_partial_service/theory/release_cases.csv`. Matched timing anchors give +21.36/−4.00 veh-s; the separate closing example gives the 0/3/4 s traces and associated costs. The same current-window mass exits in both keep histories. The 72-state validation concerns dry fixed-J2 free-flow cases. The derived-input gain is the mean contrast over the two rewards, not a pure representation change on identical observations. |
| Base rates and checkpoint spread (§6.3) | `landscape.csv` and `policy_actions.csv`. The DQN switches in 3/49 independent states and matches 1/23 CTM switches. Never switching agrees in 26/49 states, and in 30/32 visited states. The rate-masked checkpoints `rate_free_513–515` agree in 24/24/37 states with switch rates 0.08/0.59/0.86. Their closed-loop means (4,742/4,448/4,674 veh-s) are below pressure (4,939) in `seed_study/episodes.csv`. |
| Two-plan misses and panel scope (§6.2) | `landscape.csv`: the misses are $n_B=3$, $\tau=5$ ($\tau^\star=5.057$; theory +0.29, CTM −1.0) and $n_B=8$, $\tau=2$ ($\tau^\star=2.000$, a tie resolved as keep; CTM −2.0). The archived panel has age 8, A masses 1 and 3, and B masses 2, 4 and 8, with 42/42 theory agreement. |
| Table 1 (what each claim rests on) | Appendix A propositions and lemmas; Equation (4) replay check in `final_diagnostics/inlet_audit.csv`; the remaining rows cite the sections listed. |
| Corridor comparator (§6.4) | `research_physics_credit/diagnostics/heldout.csv`: derived/minus-B2 averages 11,022.75 veh-s, archived local/local 10,915.51 (+107), and ADB 10,557.43 (+465). Frozen isolated DQN 12,422.29 and fixed timing 11,659.06 on the same 36 streams. |
| §6.5 and Appendix F (four approaches, NGSIM) | Teammate branch at `fcbf4c4`, all under `outputs/extension/`:<br>• `four_approach/equivalence.csv`: 6/6 deterministic ratios equal 2 with identical traces; Poisson means 2.087 (fixed) and 2.229 (pressure).<br>• `four_approach/episode_metrics.csv` and `summary.csv`: Table 3, paired differences and win counts, 252 safe episodes, overload violations 75% per policy.<br>• `four_approach_arrival/cases.csv` and `summary.json`: 52/52 actions, 3 near ties, MAE 0.138, maximum 4.00, the +0.64/−7.28 reduced counterexample.<br>• `four_approach_ngsim/summary.csv`: fixed time 13,035.83 vs pressure 13,427.60/13,429.39 veh-s; N/S mean maximum entry queues 2.67/2.18.<br>• `ngsim_lankershim_int2/metadata.json`: crossings 731/609/29/57, 2,060 s window, lanes 3/3/1/2, S detector at 75 m, E/W from discharge.<br>• Observed queues (25/30) and the critical flow ratio of about 0.25: the branch's `data/README.md` §5, not recomputed because the raw data are outside Git.<br>• Source citation: DOI 10.21949/1504477, CC BY-SA 3.0. |
| Appendices | Original seed evidence is in `outputs/investigation/seed_study/`, count-only studies in `bellman/`, spatial and regime studies in `spatial_value/`, `arrival_rule/` and `regime/`, and boundary checks in `section9_evidence/`. The inlet section uses `final_diagnostics/{inlet_audit,inlet_trajectories}.csv`. Figures 8 and 9 are the archived appendix figures. Figure 10 (`revision_inlet.pdf`) redraws the archived `inlet_departures.pdf` from `inlet_trajectories.csv` with an unclipped axis label. The script asserts that each trace sums to its `inlet_audit.csv` CTM gap. |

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

The independent recomputations in the review can be rerun with:

```sh
python -I report/review_checks/own_check.py .
python -I report/review_checks/teammate_check.py <checkout of fcbf4c4>
```

The script rechecks numerical claims from the saved rows and writes the seven vector `revision_*.pdf` figures. The architecture diagram is drawn in LaTeX.

Final verification, 9 December 2026, on `82febe6` plus the layout fixes:
- All 14 archived snapshot hashes matched. Both review scripts reran against the archive and `fcbf4c4`.
- The new numbers in `82febe6` were recomputed from the saved rows and are now asserted by the figure script:
  - corridor costs on the 36 common streams (identical arrival hashes per case): frozen isolated DQN 12,422.29, fixed timing 11,659.06, best new variant 11,022.75, local RL 10,915.51, ADB 10,557.43 veh-s;
  - free-flow arrival-curve and ADB gap error of at most 5.7×10⁻¹⁴ veh-s on the 49-state panel;
  - the 3.62 s threshold substitution.
- The NGSIM wording was checked against the teammate's `summary.csv` (12 episodes per policy) and `data/README.md` (snapshot maxima within detector distance); the 13,036 vs 13,430 case uses the 60 s smoothed demand.
- Figures 1 and 3 and the new Figure 10 changed only in labels and layout. The theory, switching, returns and corridor figures are byte-identical.
- All 22 pages were rasterized and inspected. The final LaTeX and BibTeX logs have no warnings, undefined references or overfull boxes.
