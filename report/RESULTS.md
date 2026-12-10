# Report evidence and build record

[Final manuscript](final_report.pdf) · [LaTeX source](final_report.tex) · [Course-template version](final_report_csci513.pdf) ([source](final_report_csci513.tex)) · [Presentation outline](PRESENTATION_OUTLINE.md)

**Final verified build (2026-12-09).** The checked-in PDF is built from the final source, which adds `82febe6`'s corrections to the NGSIM comparison, exactness claims, frozen-DQN corridor comparison and threshold substitution. The verification pass made only layout and figure-label fixes; it changed no scientific content or data. No simulations, evaluation rollouts or training were run.

**Targeted wording corrections (2026-12-09, after `50b8774`).** These are localized corrections, not a rewrite. There are no new data, simulations, training, theory or literature; the structure, author line and team contributions are unchanged. Wording was changed in `final_report.tex` and the shared corridor and four-approach files, and `csci513_sections/` was regenerated with `make_csci513_sections.py`.
- *49-state panel.* The panel is seven matched-count groups ($n_A=2$; $n_B\in\{2,3,4,5,6,8,10\}$; seven front delays each). It is not one set of identical counts. The abstract, introduction, contributions, §6.1 and conclusion say so. §6.1 uses the owner's count-only sentence: within each group the count-only model cannot distinguish the states, and across the panel it keeps green in all 49 and misses all 23 CTM-optimal switches.
- *Opening example.* At 4 s, starting clearance at once can cut B's waiting by more than it delays the approaching vehicles. The +8/−4 values are kept, and the §6.1 interpretation matches Figure 3 (B starts at 5 s instead of about 12.6 s).
- *Discounting.* §4.3 now says that the DQN minimizes discounted vehicle-time while closed-loop performance uses the undiscounted occupancy cost. The CTM reference takes the continuation with the lowest undiscounted cost. §6.2 says that DQN and CTM optimize different objectives, so only actions are compared, and labels the replay gap as discounted.
- *Arrival-curve exactness.* Free-flow transport is exact at CFL 1, but treating congested mass as immediately available is an approximation. The 6×10⁻¹⁴ agreement establishes exactness on the tested panel only. The Table 1 row and the conclusion follow this.
- *Parallel service.* The more loaded approach determines the time required to complete parallel service, but the optimal switching time also depends on opposing demand and signal constraints. This is stated in §6.5 and the conclusion.
- *Lämmer–Helbing.* The report no longer claims a direct specialization of their Eq. (13); the specialization statement in the entry below is superseded. §4.4 says that the threshold is derived for this configuration following their pairwise comparison of competing service sequences, with the Eq. (13) citation kept. The introduction no longer says that anticipation and clearance losses are "not new".
- *Overstatement.* Replaced "reduces to the isolated case where it should", "the failure is not one of representation", "explain", "pays off only if" and "in the wrong direction" with scoped statements. Bare "optimal" now names its reference (CTM-optimal or two-plan).
- *Paragraph splits.* §4.5 is split into solver checks (CTM and automaton) and reachability (the learned controller). The upper bound now names the largest initial state, upper arrivals and lower discharge capacity for a fixed schedule. §6.1 is split into boundary agreement and same-plan cost-gap agreement.
- *Terminology.*
  - A green indication is not a discharge guarantee.
  - The 0.498 veh/s capacity bound is necessary, not sufficient.
  - The R4 threshold is not road storage or collision safety, and the requirement is written "at or below 45 vehicles", matching `core.py`.
  - The congested infeasibility holds for that initial condition, arrival sequence and 16 s horizon only.
  - The objective is "vehicle-time", not delay.
  - NGSIM data inform demand without validating the model.
- *Length.* Repetition was cut to keep the page counts:
  - the "How this work differs" paragraph was shortened;
  - the road-length sentence was removed from §5 (it remains in Appendix C);
  - the 9.7% sentence was removed from §6.2 (it remains in Appendix D);
  - the transport-limits sentence in §6.1 was shortened.
  
  The abstract grew by two words. Including the extensions, the main text is about 170 words (3%) longer, mostly from the required qualifications. The appendices are unchanged.
- *Outline.* Slides 1 and 3–10 are synchronized with these corrections.

Verification of this pass:
- All 14 `outputs/final` hashes match.
- `own_check.py` reproduces 47/49, 49/49, the count-only 26/49 (all keeps), 25/49 DQN, 31/32 versus 30/32 visited, 12.92% and 3.10%, +8/−4, τ* = 3.62 s, and the two near-threshold misses.
- `teammate_check.py` (at `fcbf4c4`) reproduces the four-approach and NGSIM numbers.
- `formal_extension_check.py` (at `06ce6bb`, Z3 4.16.0) writes a JSON byte-identical to the committed one.
- `make_revision_figures.py` passes its assertions and leaves every figure unchanged.
- `pytest`: 58 passed.
- `make_csci513_sections.py --check`: up to date.

Page counts are unchanged: `final_report.pdf` has 25 pages and `final_report_csci513.pdf` has 23. Both logs have no overfull boxes, undefined references or BibTeX warnings. Every page of both PDFs was rasterized and inspected.

**Scientific-writing revision (2026-12-09, after `78cadd7`).** This is an editorial revision of both versions; it adds no new data, simulations, training or theory. Changes:
- *Narrative.* The report now runs from physical optimality to the learned controller to formal guarantees, then the two extensions.
- *Abstract.* Shortened from about 300 to 218 words.
- *Introduction.* Keeps the opening example, then moves from queue-based and anticipatory control to spatial information. It notes that giving a network positions does not show that it uses them, then turns to our derivation and the learned controller. Lämmer and Helbing (2008) are acknowledged explicitly. Section 4.4 states that the threshold specializes their pairwise comparison of service sequences (their Eq. 13). Anticipation and clearance losses are no longer presented as new.
- *Results.* Reorganized around three questions: §6.1 does the threshold predict the decision (`sec:rq3`); §6.2 does the learned controller recover it (`sec:rq4`, now including Table 2); §6.3 which guarantees depend on the learned controller (new label `sec:verify`, replacing `sec:rq1`).
- *Formal verification.* §4.5 now opens with a transition: optimality and performance do not establish constraint satisfaction. It explains that order preservation makes reachable bounds tractable, and that a state-dependent controller requires every action that cannot be excluded.
- *Extensions.* Retitled "Sequential service" and "Parallel service". Continuous prose, with every number unchanged.
- *Conclusion.* Rewritten as a synthesis; ramp metering appears only as one future-work sentence.
- *Appendices.* Text that now repeats the main text was trimmed. The secondary statistics (visited-state 8/9 and checkpoint switch rates) moved to Appendix D, and the closed-loop CTM controller details to Appendix C.
- *Unchanged.* Team contributions and author line.

Wording corrections in this revision:
- *SMT* covers the CTM invariants, conservation and order preservation.
- *Exhaustive automaton exploration*, not SMT, confirms the 50 s bound. The old abstract and slide 3 said a solver confirmed it.
- *DQN first action.* SMT establishes it over each initial observation box only, not at later states.
- *Queue bounds.* Interval reachability gives them, and they hold for every legal controller.
- *Congested corner.* All 23 legal schedules in our simulator violate R4, with a least B peak of 45.199991. This is stated as a feasibility limit for that case only.
- *Sampling.* The 9,000 sampled runs are labeled empirical evidence.
- *R4 threshold.* Stated as a warning level on the virtual entry queue, not road storage or collision safety.

Literature read as writing models and for positioning:
- Lämmer & Helbing 2008, arXiv 0802.0403. Eqs. 11–16 were read from the PDF.
- Coogan et al. 2016, arXiv 1408.1437.
- Li & Savla 2025, arXiv 2503.10934, added to `references.bib` as `li2025adaptive`.
- Ault et al. 2020, arXiv 1912.11023.

Verification of this revision:
- All 14 `outputs/final` hashes match.
- `own_check.py`, `teammate_check.py` (fork at `fcbf4c4`) and `formal_extension_check.py` (fork at `06ce6bb`, Z3 4.16.0) reproduce every quoted number. The last writes a JSON byte-identical to the committed one.
- `make_revision_figures.py` passes its assertions and leaves every figure byte-identical.
- `pytest`: 58 passed.

Page counts:
- `final_report.pdf`: 25 pages (24 before). The main text ends on page 15, references fill pages 15–18, and appendices A–G fill pages 19–25.
- `final_report_csci513.pdf`: 23 pages (22 before). The main text ends on page 13, references fill pages 14–16, and appendices fill pages 17–23.
- Including the two extensions, the main text is about 600 words (12%) longer than before. The requested positioning, transitions and verification explanation outweigh the cuts, and the abstract is shorter.
- Every page of both PDFs was rasterized and inspected. The logs have no overfull boxes, undefined references or BibTeX warnings.

**Formal-verification addition (2026-12-09, after `c2daec6`).** The owner asked to include the formal-verification results from a second fork, `AbhinavSurendra/Traffic_signal_CPS`, branch `formal-methods-verification` at `06ce6bb`, branched from this repository's `ec0d0a3`. They are cited there, not copied. Both versions of the report now carry:
- a *Solver checks* paragraph in §4.5 and three new or extended rows in Table 1;
- a *Bounded proofs for the frozen controller* paragraph in §6.1 (now §6.3);
- one sentence each in the abstract and contributions, and two in the conclusion (the second notes the fork's ramp-metering coupling and why it measures only street-side costs);
- four paragraphs and the new Table 3 at the end of Appendix A;
- the solver commit in Appendix G.

The fork's ramp-metering study and its Li–Savla kernel checks are deliberately left out beyond that sentence. The freeway mainline is not modeled, so the study cannot show a metering benefit.

Authorship is unchanged at the owner's request; the owner will edit the author line. The fork is cited as `surendra2026formal`. The only computations are the deterministic replays in `review_checks/formal_extension_check.py` (below); there is no training and no new scenario.

The isolated evidence is archived on `class-project` at `14373cb`. The corridor results are archived through `2a454fe` on the research branch. The four-approach and NGSIM results are on the teammate's branch `feature/four-approach-ngsim-extension` of `sauravcodes-dotcom/Traffic_signal_CPS` at `fcbf4c4`. The solver checks are on `formal-methods-verification` of `AbhinavSurendra/Traffic_signal_CPS` at `06ce6bb`. Both are cited there, not copied into this repository.

The first revision started at `a6cc9fb`. The rubric revision of 9 December 2026 starts at `e0b39b0` and follows [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md). Both read and reaggregate existing data only. After the scientific-writing revision the final PDF has 25 pages:
- the main text and conclusion end on page 15;
- references fill pages 15–18;
- appendices A–G fill pages 19–25.

The corridor and four-approach sections each take under one page of text plus Figure 7.

## Course-template version

`final_report_csci513.tex` applies the instructors' LaTeX template to the verified manuscript. It uses the template's preamble, course header, title block, numbered headings, `plain` bibliography style and one file per section. The section files are in `csci513_sections/`, named as in the template.

**What differs from `final_report.tex`:**
- The template's section titles "Background / Preliminaries and Related Work" and "Methods / Algorithms".
- The template's run-in labels on existing paragraphs: Motivation, Technical background, Prior approaches, System architecture, Novelty, Software framework, Integration details and Summary.
- Reference style: `plain` sorts references alphabetically and does not print DOIs, except the NGSIM DOI, which is in its note.

**What is the same:** every other sentence, number, figure, table and equation. Since the writing revision, both versions write "Wei et al.~[n]" and "Ault et al.~[n]" (instead of `\citet`, which `plain` cannot print) and set the Appendix F paths with `\path`. Figure, table, equation, section and appendix numbers are unchanged, so the presentation outline applies to both versions.

**Layout:**
- `formal_reasoning.tex` is placed in Methods as §4.5. The template's guidance asks for formal reasoning throughout the report, not only at the end.
- The template's `\usepackage{amsmath,amssymb}` does not compile after `newtxmath` (`\Bbbk` already defined). `amssymb` is omitted because `newtxmath` already provides its symbols, and `amsthm` is loaded before `newtxmath`.

**Shared files:** figures, `references.bib` and the corridor and four-approach sections are used by both versions. The files in `csci513_sections/` are generated from `final_report.tex` by `make_csci513_sections.py`. That script applies only the template headings, the run-in labels and the abstract wrapper listed above. Edit `final_report.tex`, then run `python report/make_csci513_sections.py`; `--check` reports any file that differs.

**Build:** from `report/`, run `latexmk -pdf -outdir=build final_report_csci513.tex`. It produces 23 pages:
- the main text ends on page 13;
- references fill pages 14–16;
- appendices A–G fill pages 17–23.

All pages were inspected; the LaTeX and BibTeX logs have no warnings or overfull boxes.

## Course requirements checked

The instructor's local copies of `CSCI_513_Final_Report_Template.pdf` and `CSCI_513_Final_Report_Rubric.pdf` were available and read. The report retains the requested abstract, Introduction, Background/Related Work, Solution Overview, Methods, Implementation, Experimental Results, Conclusion and References. The optional appendices carry proofs and supporting experiments. The rubric assigns 35 points each to technical rigor and results, 20 to context and novelty, and 10 to clarity. It asks authors to explain where formal reasoning applies and distinguish proof from empirical evidence. The available documents specify neither a report page limit nor a talk duration. The outline's ten-slide, roughly nine-minute structure is an editorial choice. Course files remain outside version control.

The rubric revision maps the template's named items as follows:
- *Problem statement* (inputs, outputs, objective, requirements R1–R4) and *Contributions* are in §1.
- *Prior approaches* and how this work differs are in §2.
- *Assumptions and constraints* are in §3.
- *Novelty* and the template's *Emphasis on Formal Reasoning* are in §4.5. Its Table 1 separates proofs, solver checks, exact computations and statistical estimates.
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
| Base rates and checkpoint spread (§6.2, Appendix D) | `landscape.csv` and `policy_actions.csv`. The DQN switches in 3/49 independent states and matches 1/23 CTM switches. Never switching agrees in 26/49 states, and in 30/32 visited states. The rate-masked checkpoints `rate_free_513–515` agree in 24/24/37 states with switch rates 0.08/0.59/0.86. Their closed-loop means (4,742/4,448/4,674 veh-s) are below pressure (4,939) in `seed_study/episodes.csv`. |
| Two-plan misses and panel scope (§6.1) | `landscape.csv`: the independent panel has $n_A=2$, age 12 and seven matched-count groups ($n_B$ = 2, 3, 4, 5, 6, 8, 10), each with front delays 0–6 s; CTM switches in 23 of the 49 states. The misses are $n_B=3$, $\tau=5$ ($\tau^\star=5.057$; theory +0.29, CTM −1.0) and $n_B=8$, $\tau=2$ ($\tau^\star=2.000$, a tie resolved as keep; CTM −2.0). The archived panel has age 8, A masses 1 and 3, and B masses 2, 4 and 8, with 42/42 theory agreement. |
| Table 1 (mathematical and empirical basis of the principal results) | Appendix A propositions and lemmas; Equation (4) replay check in `final_diagnostics/inlet_audit.csv`; the remaining rows cite the sections listed. |
| Corridor comparator (§6.4) | `research_physics_credit/diagnostics/heldout.csv`: derived/minus-B2 averages 11,022.75 veh-s, archived local/local 10,915.51 (+107), and ADB 10,557.43 (+465). Frozen isolated DQN 12,422.29 and fixed timing 11,659.06 on the same 36 streams. |
| Solver checks (§4.5, §6.3, Table 1 rows, Appendix A, Table 3) | Fork branch `formal-methods-verification` at `06ce6bb`:<br>• `outputs/investigation/formal_verification/results.json` and `smt/*.smt2`: CTM invariant, mass and order queries unsat; the automaton has 90 states and 154 edges with a longest non-service run of 50; first action keep proved (unsat) on all three sets; queue specification proved with margins 44 and 1/2, refuted on the congested set with corner queues 45.191666 and 45.2.<br>• `outputs/certification/fixed_time_certificate.csv`: largest certified demand 0.415/0.395/0.375 (300 s) and 0.250/0.240/0.230 veh/s (1,800 s) at ±0/5/10%.<br>• `outputs/investigation/ramp_corridor/{benchmark,means}.csv` for the conclusion's ramp sentence: the ramp fills at 256 s, J2 blocks at 256 s and J1 at 311 s.<br>• Our replay: `review_checks/formal_extension_check.py`, output `review_checks/formal_extension_check.json`. It also enumerates the 23 legal schedules from the congested corner (smallest peaks 45.191666 on A and 45.199991 on B). |
| §6.5 and Appendix F (four approaches, NGSIM) | Teammate branch at `fcbf4c4`, all under `outputs/extension/`:<br>• `four_approach/equivalence.csv`: 6/6 deterministic ratios equal 2 with identical traces; Poisson means 2.087 (fixed) and 2.229 (pressure).<br>• `four_approach/episode_metrics.csv` and `summary.csv`: Table 4 (Table 3 before the formal-verification addition), paired differences and win counts, 252 safe episodes, overload violations 75% per policy.<br>• `four_approach_arrival/cases.csv` and `summary.json`: 52/52 actions, 3 near ties, MAE 0.138, maximum 4.00, the +0.64/−7.28 reduced counterexample.<br>• `four_approach_ngsim/summary.csv`: fixed time 13,035.83 vs pressure 13,427.60/13,429.39 veh-s; N/S mean maximum entry queues 2.67/2.18.<br>• `ngsim_lankershim_int2/metadata.json`: crossings 731/609/29/57, 2,060 s window, lanes 3/3/1/2, S detector at 75 m, E/W from discharge.<br>• Observed queues (25/30) and the critical flow ratio of about 0.25: the branch's `data/README.md` §5, not recomputed because the raw data are outside Git.<br>• Source citation: DOI 10.21949/1504477, CC BY-SA 3.0. |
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

Formal-verification addition, 9 December 2026, on `c2daec6`. The command below, with `z3-solver` importable, took about 30 s on CPU:

```bash
python report/review_checks/formal_extension_check.py . <fork checkout at 06ce6bb> report/review_checks/formal_extension_check.json
```

It checks:
- the fork verified `outputs/final/dqn.pt` (SHA-256 `ae3349f2…`);
- all 14 archived SMT queries re-solve to the archived result with Z3 4.16.0;
- the three corner traces match to 1e-9 in our `core.py`;
- the committed DQN keeps throughout in 3,000 sampled states and arrival sequences per set;
- all 23 legal schedules from the congested corner overflow;
- all six certificate rows, and the next grid point above each, match our simulator to 1e-6.

The fork's cluster files contain only placeholders, with no committed hostnames or accounts. The report adds no figure. Both PDFs (24 and 22 pages) were rebuilt and their changed pages inspected. The LaTeX and BibTeX logs have no warnings, undefined references or overfull boxes.
