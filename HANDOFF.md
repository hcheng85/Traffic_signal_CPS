# Traffic Signal CPS handoff

## Formal-verification addition — 2026-12-09

**Status:** both report versions now include the bounded formal-verification results from `AbhinavSurendra/Traffic_signal_CPS`, branch `formal-methods-verification`, commit `06ce6bb`. The fork is cited (`surendra2026formal`), not merged or copied. Where the text is:
- §4.5 has a new *Solver checks* paragraph.
- Table 1 has two new rows and two extended rows.
- §6.1 has a new *Bounded proofs for the frozen controller* paragraph.
- Appendix A has four new paragraphs and a new Table 3, so the four-approach table is now Table 4.
- The abstract, contributions, conclusion and Appendix G each have a short addition.

The fork's ramp-metering study gets one conclusion sentence only, because its freeway mainline is not modeled. PDFs: `report/final_report.pdf` (24 pages) and `report/final_report_csci513.pdf` (22 pages), both with clean logs and the changed pages inspected.

**Verification:** `report/review_checks/formal_extension_check.py` (output `formal_extension_check.json`) checks the fork against our code and checkpoint:
- the checkpoint hash matches;
- all 14 SMT queries re-solve with Z3 4.16.0;
- the three corner traces match;
- the DQN keeps throughout 9,000 sampled runs;
- all 23 legal schedules from the congested corner overflow, so no controller can meet R4 there;
- the certificate rows match our simulator.

It runs deterministic replays only, with no training and no new scenarios. The fork's cluster files contain only placeholders.

**Next action (owner):**
- Edit the author line and the team-contributions paragraph for A. Surendra. The author line was left unchanged at the owner's request, and the text currently credits him by name and citation. Confirm the spelling "Abhinav Surendra" against his preferred name.
- If his work is added to the generative-AI disclosure, note that four of the fork's five commits are authored as an AI coding assistant.
- Apply any further wording change to both report versions.

## Course-template version — 2026-12-09

`report/final_report_csci513.tex` (PDF `report/final_report_csci513.pdf`, 20 pages) applies the CSCI 513 LaTeX template to the verified manuscript. Its section files are in `report/csci513_sections/`. The scientific text and numbering are unchanged; `report/RESULTS.md` lists the differences. `final_report.tex` and its PDF are retained unchanged.

**Next action:** the owners choose which PDF to submit. The template version follows the course format. Section text is duplicated across the two versions, so apply any further wording change to both, or retire one.

## Final verification and build — 2026-12-09 (submission review)

**Status:** the verification requested after `82febe6` is complete. `report/final_report.pdf` is now built from the final source: 22 pages, main text and conclusion ending on page 13. The build record is `report/RESULTS.md`.

**Checks:**
- All 14 snapshot hashes match.
- Both review scripts reran.
- The new numbers in `82febe6` were recomputed from archived rows and added to the figure-script audit.
- All pages were inspected.
- The LaTeX and BibTeX logs have no warnings.
- No experiments, training or code merges were run.

**Fixes in this pass:**
- Figures 1 and 3 had labels overlapping or crossed by lines. Figure 1's dotted line is the outlet limit μ, not road capacity, and is now labeled as such.
- Figure 2's box text was hyphenated.
- Figure 10 is redrawn from the archived CSV to show its clipped axis label.
- The NGSIM reference now prints its DOI.
- Appendix G no longer spills onto a near-empty page; its build commands now point to `RESULTS.md`.
- The presentation outline matches the final wording.

**Next action (owners):**
- Both authors approve the author line, the team-contributions paragraph and §6.5.
- Decide whether to add a generative-AI disclosure.
- Rehearse the ten-slide outline.
- Submit `report/final_report.pdf` from this branch.
- No research or merge work remains for the class report.

## Final editorial correction pass — 2026-12-09

Source corrections in `82febe6`, applied on `class-report/final-revision` only. The PDF rebuild and page inspection noted here as pending were completed in the section above.

## Independent review and rubric revision — 2026-12-09

- **Branch.** Started from the clean `class-report/final-revision` at `e0b39b0`; changes are confined to this branch.
- **Review.** `report/INDEPENDENT_REVIEW.md` assesses all three configurations and the manuscript, and lists the verified and reported claims. The scripts in `report/review_checks/` recompute them from archived rows. The teammate script needs a checkout of `sauravcodes-dotcom/Traffic_signal_CPS` at `fcbf4c4`.
- **Owner decisions.** Saurav Sharma is a team member, and his work is integrated selectively; the full review is public in this repository.
- **Manuscript.** The essential items E1–E6 and the rubric items were applied (see review §11). The four-approach section is `report/four_approach_extension.tex`, with details in Appendix F. The PDF has 23 pages, and the main text ends on page 13.
- **Next action.**
  - Both authors confirm the author line, the team-contributions wording and §6.5.
  - The owner decides whether a generative-AI disclosure is needed. The rubric does not require one but holds the team responsible.
  - Then submit. No further experiments are recommended (review §10).

## Completed class-report revision

- The editorial checkout started clean and fast-forwarded to a6cc9fb on class-report/final-revision. The revised 16-page report, its six regenerated vector figures, and the nine-slide outline are in report/. The main text ends on page 10. The corridor section fits within two pages of content.
- Rechecked the saved evidence, all 14 isolated snapshot hashes, the instructor template and rubric, and every PDF page. The build is free of unresolved references, bibliography warnings and overfull boxes. See report/RESULTS.md for the exact build and figure sources.
- This was an editorial-only revision. The archived class and research results remain intact. The next milestone is owner review of the report PDF and presentation notes.

## Completed fixed-J2 credit experiment

- Fast-forwarded the clean research branch to cb6a62e. All 58 remote tests, the separate three-episode smoke, and all 14 isolated-snapshot hashes passed. All twelve authorized fits and independent diagnostics are complete.
- The derived-input main contrast was −430 veh-s on paired 600 s episodes. B2 subtraction had no demonstrated independent benefit. The dry replay shows missed or overlong upstream releases despite more informative service features. See INVESTIGATION.md §16 and EXTENSION.md.
- Exact commands, models, paired histories, figures and source hashes are archived under outputs/investigation/research_physics_credit/. There are no running jobs. The next milestone is owner review, with research changes kept exclusively on this branch.

## Branch separation and next milestone — 2026-12-06

- The completed class project is archived on branch class-project at 14373cb. Research extension branch research/physics-guided-network-control was created from ec0d0a3; main is unchanged.
- The new leading ROADMAP.md section defines Q1–Q7. The first study covers Q1–Q3 (partial-service theory and derived features, residual observation audit, bounded local/augmented/derived-feature imitation comparison) and an analytical conservation/credit derivation. Stop for owner review before further RL training or adaptive downstream control.
- The working tree was clean at the switch to the research branch at c2e8d10. The independent 72-state theory–CTM comparison, matched nine-model supervised experiment and analytical/numerical credit check are complete. All 56 remote tests and 14 archived hashes passed. No runs remain active.
- Retrieve exact commands and limitations from INVESTIGATION.md §15 and data from outputs/investigation/research_partial_service/. Derived inputs improved on the raw features in dry reversal recovery and learned partial continuation. Two same-input CTM reversals persist under downstream congestion. Ordinary visited/closed-loop comparisons remain mixed. Next step is owner review. Keep research changes on this branch.


## Physics-guided learning follow-up

- Independently reaggregated archived phase/supply counterfactuals: original local observations impose minimum 20/126 and 4/12 strict errors respectively, uniformly weighted mean first-action regret lower bounds 0.6921 and 2.0 veh-s. See §14 and scripts/network_aliasing_audit.py.
- Started from 0ac3bab. Its 51 remote tests and two-episode smoke passed. The smoke with frozen baselines found the historical DQN predates the rate-observation metadata flag. The repaired, hash-verified adapter passed a second smoke that crossed the first optimizer update.
- Completed all 12 fits, 648 deduplicated paired evaluation rows, and 202 mechanism states. The final 53 remote tests and all 14 historical output hashes passed. Full study results and exact commands are in INVESTIGATION.md §14. Checkpoints, logs, counterfactuals and figures are under outputs/investigation/network_learning/.
- The augmented/network condition cost 324 vehicle-s more per held-out episode than local/local. Timing scores frequently shifted in the expected direction, but correct reversals were uncommon. One augmented/network seed recovered the optimized partial-service first switch and exits in all three archived cases. All jobs are complete. Next step is owner review of this single-learner experiment, with the historical report and outputs preserved.

## Network service-window theory verification

- Follow-up on main, based on 93e1d3d. Reproduced all 69 pilot cases on the designated Linux machine. The final 48-test suite and all isolated snapshot checksum checks passed. The audit compares the shared fields of the compact pilot export to the complete remote output.
- The 126-state panel adds 120 states and six anchors. Discrete optimal gaps match CTM to floating-point precision. Three closing cases expose a limitation of two complete-service plans; actual-automaton enumeration and cumulative exits establish the mechanism. Frozen outputs remain identical when only J2 phase changes.
- See INVESTIGATION.md §13 and outputs/investigation/network_theory/remote_verification/ for the exact commands, archived schedules, checkpoint hashes and common-axis figures. No runs remain active. The next action is owner review of the bounded two-junction extension. No retraining or topology expansion occurred.

## Two-intersection zero-shot extension — 2026-12-06

- Owner approved a zero-shot network-transfer extension after the completed class-project study at 14373cb. See [ROADMAP.md](ROADMAP.md) and the new leading section of AGENTS.md.
- Implemented and verified the corridor on main, based on 1920605. All 41 remote tests passed. The deterministic pulse propagated across A2 in 10 s in open flow, and jammed A2 initially blocked its transfer.
- Completed the paired 468-episode panel. The original DQN lost to coordinated fixed time, rate-free transfer varied across seeds, and ADB and full-input imitation transferred well. Under identical J1 observations, downstream supply reversed the coupled CTM action in four matched examples. The highlighted reversal survived mesh, horizon and restricted joint-search checks.
- Reproduction, caveats and the exact reported numbers are in INVESTIGATION.md §12. Tables, logs and figures are under outputs/investigation/network_transfer/. The class manuscript and original isolated snapshot remain intact.
- No network computations are running. The next action is owner review of the two-intersection results. Larger networks, new training and broader congestion reductions remain paused.

## Final class-project pass

- Fast-forwarded to 6ace5ee and completed the final roadmap: 42 archived, 6 earlier and 49 independent platoon states, 9 stratified DQN-visited states, and 12 independent frozen-policy gap checks. The theory matched 47/49 independent actions and the committed DQN 25/49. Six dry states and one visited state showed opposite network versus return preferences at both horizons.
- Completed the inlet discharge replay, one known-cap reduction check, and the Section 9 evidence archive. No retraining was required. The 36 tests passed on the designated remote resource. The manuscript was compiled remotely and includes the central comparison.
- Results and exact commands are in INVESTIGATION.md section 11 and outputs/investigation/final_diagnostics/. The class-project work stops here. The next administrative step is owner review for submission. A congestion-aware reduction or a new training intervention belongs to a later research study.

## Matched inlet experiment

- Followed the matched-state roadmap in AGENTS.md. All tests and numerical runs for this extension ran on the designated remote machine.
- From 60 cases, four placement reversals and one same-density inlet-cap reversal survived mesh and horizon refinement. The committed DQN missed the switch member of each placement pair. The tested fixed-duration inlet cap isolates admission from density relocation.
- See INVESTIGATION.md section 10 and outputs/investigation/inlet_counterfactual/ for reproduction and results. Next, compare a receiving-constrained arrival estimate against the CTM gaps on the verified reversals, with the moderate horizon-sensitive case as a control.

## Physical boundary and Bellman-to-DQN extension

- **Current branch and base.** Local `main` at `78ee170`, with the report and these changes in the working tree. All extension runs used the local CPU.
- **Completed.** `scripts/physical_chain.py` runs red-shock, green-release and blocked-inlet checks, computes CTM and reduced first-action values on matched states, and compares those actions with trained DQN checkpoints. The 35 tests pass. A one-step DQN parity run reproduced every weight and training log from the prior implementation.
- **Latest results.** All 58 matched actions agree across the three control meshes. A matched jam relocation changes the CTM gap by 84 vehicle-s while preserving the approximate arrival curves. Both placements still favor keep. The committed DQN agrees with CTM on 27 of 42 platoon states. Eight-step targets worsen held-out cost on all three paired seeds.
- **Outputs and reproduction.** [INVESTIGATION.md section 9](INVESTIGATION.md#9-connecting-the-pde-boundary-fluxes-optimal-switching-and-learned-values) gives the equations, results and commands. Results are under `outputs/physical_chain/{matched,learning}/`. Appendix D of the LaTeX report summarizes the study.
- **Next research task.** Build matched states with equal counts, source queues and stop-line demand, varying entrance supply independently. Evaluate whether a revised arrival-curve representation recovers both CTM action values and preferences before another RL training sweep.

## Recovery on 4 December 2026

- **Objective.** Explain when a signal should switch in the modeled intersection, how stop-line arrival timing changes the decision, and what the learned policy does with that information. Finish the CSCI 513 manuscript using existing results.
- **Git.** `main` at `78ee1709e9a7e4d69edd864011cf8166fe568aa1`, matching the local `origin/main` reference. The index and tracked working tree were clean at recovery. The untracked `report/` directory contained a 651-line manuscript, bibliography, 22-page PDF and TeX build files. No project experiment or TeX build was running.
- **Completed before recovery.** `REPORT.md` describes the original snapshot and `INVESTIGATION.md` documents the completed Bellman correction, CTM planner, matched-state and closed-loop tests, multiple DQN seeds, arrival-curve rule, regime sweep, and DAgger imitation. The CSVs, JSONs, checkpoints and plots are present under `outputs/final/` and `outputs/investigation/`. The prior checkpoint verification reproduced all 72 reference rows. Regime and imitation logs show completed runs.
- **Interrupted work.** The latest local work was preparing and compiling `report/final_report.tex` at about 13:00 Pacific. The resulting PDF carries a draft label. The source and bibliography are substantial, but the draft still has overbroad interpretation, two administrative placeholders, and build warnings. The pre-resume `report/` is backed up in ignored `outputs/report-recovery.hjMHdL/report/`.
- **Work completed on resumption.** The existing LaTeX manuscript has been audited and compiled as [report/final_report.pdf](report/final_report.pdf). The editable files are [final_report.tex](report/final_report.tex) and [references.bib](report/references.bib). Six figures in `report/figures/` are regenerated by [make_figures.py](report/make_figures.py). [RESULTS.md](report/RESULTS.md) maps the figures, tables and numerical claims to their source rows and records their denominators and bootstrap units. Historical report artifacts and all simulation results are intact.
- **Course materials.** Found `CSCI_513_Final_Report_Template.pdf` and `CSCI_513_Final_Report_Rubric.pdf` in `~/Downloads`. The draft follows their section order. Neither specifies a page limit or a disclosure format. The rubric assigns 35 points each to rigor and results, 20 to context and novelty, and 10 to writing.
- **Latest verified results.** All 32 tests pass and all 14 reference files match their original SHA-256 checksums. The paired snapshot DQN advantage over pressure remains 3.1%, with an interval crossing zero. The reduced Bellman correction changes values by up to 33.52 vehicle-s with no coarse-grid action flips. The strict integer platoon prediction matches 21/24 long-road no-background boundaries, and 78/80 observed boundaries are within one second. ADB and the CTM planner agree in 2,382/2,400 matched-count states. Across the 42 regimes, the 5 s clearance slice saves 2.26–4.59 s per arrival with full state, relative to the stopped view. Four regimes select a pressure margin of zero. The full-input student costs 221.46 fewer vehicle-s per case than the stopped-input student. The 98.5% agreement measures training rollouts before the fifth refit, and the reported held-out costs use the final refit.
- **Current work and next task.** The manuscript deliverables are complete locally. The next task is the owner’s course-submission review, including confirming the author line inherited from the draft. A next research experiment, if the project continues, is to vary upstream blockage at matched counts and forecast, then compare ADB and deterministic CTM first-action values on the same states and schedule grid.
- **Open scientific questions.** Whether the position benefit persists under strong spillback and imperfect sensing, whether alternative RL recipes find the mechanism, and how well deterministic planning transfers to stochastic optimal control.
- **Local commands.** From the root, `.venv/bin/python -m pytest -q` checks the implementation and `.venv/bin/python report/make_figures.py` regenerates the figures. Then `cd report && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build final_report.tex` rebuilds the PDF. [RESULTS.md](report/RESULTS.md) gives the preserved checkpoint re-evaluation commands. [CHANGELOG.md](CHANGELOG.md) records the local completion.
