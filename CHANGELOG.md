# Changelog

## 2026-12-09 — Scientific-writing revision of the final report

- Editorial revision of `report/final_report.tex`, the shared corridor and four-approach sections, and the regenerated `report/csci513_sections/`. No new data, simulations, training or theory; no fork merged; author line and team contributions unchanged.
- Structure:
  - The narrative now runs from physical optimality to the learned controller to formal guarantees, then the extensions.
  - The abstract is cut to 218 words.
  - The introduction gains the literature transition and an explicit acknowledgment of Lämmer and Helbing (2008).
  - §4.4 states the Eq. (13) specialization.
  - The results are reorganized as three questions (`sec:verify` replaces `sec:rq1`).
  - The extensions are retitled "Sequential service" and "Parallel service".
  - The conclusion is rewritten as a synthesis.
- Scientific wording corrections:
  - Exhaustive automaton exploration, not SMT, confirms the 50 s bound.
  - SMT establishes the DQN's first action only.
  - Interval reachability gives the queue bounds, which hold for every legal controller.
  - The congested violation (23 legal schedules; least B peak 45.199991) is stated as a feasibility limit for that case only.
  - The 9,000 sampled runs are empirical.
  - The R4 threshold is not road storage or collision safety.
- Added `li2025adaptive` to `report/references.bib`.
- Moved two secondary statistics to Appendix D and the closed-loop CTM controller settings to Appendix C. Trimmed appendix text that repeated the main text.
- Added `report/make_csci513_sections.py`. It generates the template's section files from `final_report.tex`, with `--check` for drift. Both versions now write "Wei et al." and "Ault et al." and use `\path` in Appendix F.
- Rewrote `report/PRESENTATION_OUTLINE.md` to follow the new order and corrected its SMT/50 s statement. Updated `report/RESULTS.md` and `HANDOFF.md`.
- Verification:
  - all 14 snapshot hashes match;
  - the three review scripts reproduce every quoted number;
  - the figure assertions pass, with byte-identical figures;
  - 58 tests pass.
- PDFs: 25 and 23 pages, clean logs, every page inspected.

## 2026-12-09 — Formal-verification results from a second fork

- Cited `AbhinavSurendra/Traffic_signal_CPS` at `06ce6bb` (`formal-methods-verification`) in both report versions. Additions:
  - an SMT re-check of the CTM invariants, conservation and order preservation;
  - an exhaustive automaton check of the 50 s service bound;
  - the fixed-time spillback certificate;
  - bounded proofs that the frozen DQN's first action is keep on three prespecified state sets.
- Where the additions appear:
  - §4.5 has the *Solver checks* paragraph.
  - Table 1 has two new rows and two extended rows.
  - §6.1 has the *Bounded proofs* paragraph.
  - Appendix A has four paragraphs and Table 3; the four-approach table is now Table 4.
  - The abstract, contributions, conclusion and Appendix G have short additions.
  - References add Z3, Reluplex and the fork.
- The fork's congested counterexample is reported with our finding that all 23 legal schedules overflow, so the failure is infeasibility, not a controller error. Safe sets are reported as safe for every legal controller.
- The ramp-metering study is limited to one conclusion sentence, because the freeway mainline is not modeled. The Li–Savla kernel checks are omitted.
- Added `report/review_checks/formal_extension_check.py` and its JSON output. It runs deterministic replays with our `core.py` and `outputs/final/dqn.pt`, checks the fork's archives, and optionally re-solves its SMT queries.
- Rebuilt both PDFs: 24 and 22 pages, with clean logs. Updated `RESULTS.md`, `HANDOFF.md` and `PRESENTATION_OUTLINE.md`. The author line is unchanged at the owner's request. No training, no new scenarios and no code merged.

## 2026-12-09 — Course-template version of the report

- Added `report/final_report_csci513.tex` and `report/csci513_sections/`. They apply the instructors' template to the verified manuscript: preamble, course header, title block, numbered headings, `plain` references and per-section files. The new PDF is `report/final_report_csci513.pdf`, 20 pages, with all pages inspected and no warnings.
- The changes from `final_report.tex` are only the template section titles and run-in labels, two `\citet` rewrites for `plain`, and breakable paths in Appendix F. No scientific text, numbers or figures changed.
- Omitted the template's `amssymb`, which clashes with `newtxmath`, and loaded `amsthm` before `newtxmath`.

## 2026-12-09 — Final verification and PDF build

- Verified the 14 snapshot hashes and reran both review scripts. Recomputed the new `82febe6` values from archived rows; `report/make_revision_figures.py` now asserts them. These are the same-stream corridor costs, the arrival-curve gap error and the 3.62 s substitution.
- Layout and label fixes only:
  - Figure 1: queue labels no longer overlap the arrows, and the dotted outlet line is labeled μ = 0.56 instead of road capacity.
  - Figure 2: the boxes no longer hyphenate.
  - Figure 3: the 3 s/2 s clearance labels are separated, and the arrival line no longer crosses text.
  - Figure 10 (`revision_inlet.pdf`) is redrawn from `inlet_trajectories.csv` with an unclipped axis label, and asserts the departure identity. The archived `inlet_departures.pdf` is retained.
  - The NGSIM reference prints its DOI.
  - Appendix G is condensed.
- Aligned three presentation-outline statements with the final wording.
- Rebuilt `report/final_report.pdf`: 22 pages, with no LaTeX or BibTeX warnings, and all pages inspected. Updated `report/RESULTS.md` and `HANDOFF.md`. No simulations or training.

## 2026-12-09 — Final scientific wording and transfer comparison

- Distinguish NGSIM multilane observed slow-vehicle counts from simulated external entry queues; do not infer a queue-error factor or attribute congestion causally.
- Qualify exactness, near-boundary discrepancies and parallel complete-service duration; add the 3.62 s threshold substitution.
- Report same-stream frozen isolated DQN transfer cost and comparators in the corridor section and presentation outline.
- Preserve archived outputs, figures, authorship and scientific implementation. LaTeX source and documentation updated; PDF rebuild and page inspection pending in the complete local checkout.

## 2026-12-09 — Independent review and rubric revision of the CSCI 513 report

- Added `report/INDEPENDENT_REVIEW.md`, a read-only assessment of the isolated, corridor and teammate four-approach/NGSIM work, with recomputation scripts in `report/review_checks/`. Every headline number reproduced from archived rows.
- Revised the manuscript against the course template and rubric:
  - an explicit problem statement (R1–R4), contributions, assumptions and constraints, and a broader related-work positioning using existing DOI-checked references;
  - a formal-reasoning table separating proofs, exact computations and statistical estimates, plus a novelty statement;
  - base rates for the DQN agreement, exactness wording for the free-flow reductions, and the local-learning comparator in the corridor;
  - corrected Figure 7 labels.
- Integrated Saurav Sharma's four-approach and observed-demand extension (§6.5, Appendix F; evidence cited at `fcbf4c4`, not copied). Added him as co-author with a team-contributions paragraph and cited the NGSIM data (CC BY-SA 3.0).
- No simulations or training were run. Only `revision_corridor.pdf` changed among the figures; the 23-page PDF builds without warnings.

## 2026-12-07 — Revise the CSCI 513 report for a new reader

- Rebuilt the main narrative around a matched-count switching reversal, with the physical setup, conservation, clearance, independent CTM validation and learned-policy interpretation introduced in that order. Moved formal proofs and secondary investigations to appendices.
- Integrated the concise fixed-downstream corridor extension with an annotated release and departure comparison. Rechecked the original numerical evidence, regenerated six vector figures, and compiled and visually inspected the 16-page PDF.
- Verified the available course template and rubric and prepared a nine-slide outline with figure references and speaking notes. This editorial milestone is confined to class-report/final-revision.

## 2026-12-07 — Verify the bounded fixed-J2 physics and credit experiment

- Verified the existing training runner with 58 remote tests, a three-episode smoke, and 14 isolated-snapshot hashes. Ran the four matched conditions at each of the three prespecified seeds.
- Added shared-stream historical and MPC controls, an independent 210-state physical comparison, discounted forced continuations and a paired stochastic replay. Archived training logs, checkpoints, figures, source hashes and the negative credit and partial-service findings in outputs/investigation/research_physics_credit/.
- Updated the intuitive physical account in EXTENSION.md and the full protocol and results in INVESTIGATION.md §16. The research milestone stops for owner review.

## 2026-12-06 — Partial service and matched corridor imitation

- Added clock-aligned partial release of arbitrary free-flow arrivals, including admissible initial traffic on A2, and verified duration-specific and optimized costs against CTM on 72 new states.
- Added causal service-window inputs, residual observation-alias diagnostics, and a three-seed, three-input conditional planner imitation study. Archived all phases, matched reversals, closed-loop rows, supervised checkpoints, release histories and figures under outputs/investigation/research_partial_service/.
- Verified the discounted terminal-mass identity and action-independent B2 subtraction. Passed 56 tests and preserved all 14 historical snapshot hashes. Research changes are confined to research/physics-guided-network-control.

## 2026-12-06 — Verify the physics-guided learning factorial

- Verified frozen checkpoint provenance and repaired the original rate-aware checkpoint adapter for historical metadata. Added phase-encoding, internal-transfer cost, optimizer-update and paired-stream checks.
- Ran twelve remote fits and 648 paired evaluation rows, compared timing and receiving responses with conditional CTM and independent arrival-queue theory, and audited partial service from actual departure traces. Published the checkpoints and compact results in outputs/investigation/network_learning/.
- Passed both smoke tests, all 53 tests and all 14 historical snapshot checksum checks. Kept the two-intersection, single-learner scope and archived class report.

## 2026-12-06: Verify downstream service-window theory

- Reproduced the 69 pilot cases in the full remote checkout and verified three additional fixed-cycle phase offsets in unit tests. Published the closing/reopening panel and vector switching landscapes.
- Independently advanced both real signal automata and audited cumulative exits on seven representative states. Identified three closing-window reversals caused by the complete-service restriction in the two-plan rule.
- Verified phase-only invariance of the original and three rate-free frozen policies. All 48 remote tests passed and the historical snapshot checksums matched.

## 2026-12-06: Two-intersection zero-shot transfer

- Added a conservative two-junction corridor, shared Godunov sending and receiving functions, and original-network observation adapters. Verified isolated parity, simultaneous transfer, blockage and release, action legality, and network mass balance on the remote machine.
- Evaluated frozen DQN and imitation checkpoints against five paced or local baselines on paired external arrival streams. Ran conditional coupled-CTM counterfactuals and audited both branches through cumulative network departures.
- Published the two-junction evidence and figures under outputs/investigation/network_transfer/. All 41 tests passed. No checkpoint was retrained and the class manuscript was preserved.

`outputs/final/` (the report's snapshot) is unchanged throughout. `SHA256SUMS.txt` records the
package as first committed (1b56bff): every file under `outputs/final/` still matches it, and
the source and documentation files changed in the entries below differ from it on purpose.

## 2026-12-04: Final theory, CTM and DQN comparison

- Added matched-state switching landscapes, independently evaluated the frozen DQN with paired forced-action returns, and compared its deterministic continuation with optimized CTM. Reused the committed, rate-free and imitation checkpoints.
- Archived the compact Section 9 evidence and audited optimal inlet trajectories using the discrete cumulative-discharge identity. A known-cap correction to the arrival curves missed the robust congested reversal.
- Incorporated the final diagnostics and figures into the editable class manuscript. All 36 tests passed on the remote Linux machine. The original snapshot is unchanged.

## 2026-12-04: Matched inlet and admission intervention

- Added a matched-placement panel and a fixed-density inlet cap to distinguish relocated traffic from delayed admission. Preserved the control clock during mesh and horizon refinement.
- Ran the experiment and all 36 tests on the remote Linux machine. Four placement reversals and one same-density cap reversal survived refinement. Published the raw costs and gated DQN probes under outputs/investigation/inlet_counterfactual/.

## 2026-12-04: Physical boundary and Bellman-to-DQN study

- Added analytical red-shock, green-release, and blocked-inlet checks, and a matched-state study that holds the control clock fixed under PDE mesh refinement. The study compares CTM, count-only Bellman, arrival-curve Bellman, ADB and the trained DQN.
- Added optional physical-time discounting to CTM schedule costs and optional multi-step targets to DQN. The one-step setting remains the default and reproduced the prior weights and logs in a same-environment comparison.
- Ran the paired one-step/eight-step screen and documented its negative result and the arrival-curve limitation in INVESTIGATION.md, section 9, and the report appendix. All 35 tests pass. All 14 reference files match their original checksums.

## 2026-12-04: CSCI 513 final report

- Continued the recovered `report/final_report.tex` and aligned the manuscript with the local course template and rubric. The final PDF uses six new vector figures built from the existing records by `report/make_figures.py`.
- Checked the deterministic planner's schedule grids, the assumptions behind the platoon threshold, and the difference between indication timing and queue guarantees. Corrected the strict integer threshold comparison, the pressure validation endpoints, and the DAgger timing of agreement measurements.
- Reaggregated the stored results and documented their sources and build commands in `report/RESULTS.md`. Ran the 32 repository tests and verified all 14 original snapshot checksums. Simulation and training code are at the existing `78ee170` revision.
- Updated `HANDOFF.md` with the recovered files, verification, and open research questions.

## 2026-12-02 (second round): arrival-curve rule, regime map, planner imitation

`outputs/final/` is unchanged. Re-evaluating `outputs/final/dqn.pt` after these changes still
reproduces `episode_metrics.csv` and `baseline_validation.csv` exactly (72 of 72 rows).
Physics, the report's scenario seeds, training budget and metrics are unchanged.

New options. Their defaults reproduce the original behaviour.

* `CTMIntersection.reset(..., profile="platoon", platoon=dict(burst, cycle, mu_up))`: arrivals from
  an upstream fixed-time signal (60 s cycle, discharge 0.5 veh/s by default) with the same mean
  rate. Controllers see only the mean rate.
  * `arrival_intensity(t)` is the Poisson intensity that `step` now draws from. It equals
    `demand_rate(t)` for every other profile, so their random streams are unchanged; a test
    checks this against the stored metrics.
* `rollout(..., **reset_kw)` passes reset options through.
* `evaluation.unsignalized_reference(cfg, seed, ...)`: vehicle-seconds of the same arrival stream
  with no signal conflict, each approach permanently green. A policy's cost minus this is its
  signal delay. Total vehicle-seconds include free-flow travel time, so only delay compares
  across road lengths. This qualifies INVESTIGATION.md §4's "steady 5%" (see §6).

New code:

* `traffic_cps/arrival_rule.py`: the arrival-curve delay balance (ADB). It is a switching rule
  that sees the road only as per-second stop-line arrival curves. It compares "switch now" with
  "keep c more seconds", with exhaustive service afterwards, using point queues. Views: full,
  stopped, stop-line, or a different view per approach.
* Scripts:
  * `scripts/arrival_rule_eval.py`: the rule against the stored exact-planner results;
  * `scripts/regime_sweep.py`: value of positions across burstiness × demand × road length ×
    lost time, with new test seeds 3101–3112 and validation seeds 1201–1206. It is resumable;
  * `scripts/distill_planner.py`: DAgger imitation of the exact planner by the DQN's network.
* `scripts/investigation_figures.py`: Figs. 5–7.
* `tests/test_arrival_rule.py`: 15 tests.
* Results: `INVESTIGATION.md` §6–8, `outputs/investigation/{arrival_rule,regime,distill}/`.

## 2026-12-02: verification, fixes and follow-up investigation

Verification of the committed package (Python 3.12, torch 2.15, numpy 2.5, pandas 3.1, on a
20-core Apple M1 Ultra):

* The 8 original tests pass, the smoke run works, and the stress results match REPORT §7.2.
* Re-evaluating `outputs/final/dqn.pt` with `--no-train --eval-seeds 12 --horizon 300` reproduces
  `outputs/final/episode_metrics.csv` exactly (72 of 72 rows, zero numeric difference), and
  `baseline_validation.csv` too.
* The paired bootstrap intervals agree within resampling noise.
* Trace audit: green 8–40 s, yellow 3 s, all-red 2 s, no conflicting greens, and identical arrival
  streams for every policy in all 24 held-out cases.

Fixes. Physics, scenario seeds, training budget and metrics are unchanged.

* **`traffic_cps/bellman.py`: reduced model rounding.**
  * *Bug:* queues were rounded to whole vehicles after every 2 s step. The per-step arrivals (0.44
    and 0.50 vehicles) were rounded away, so a red queue at an even count never grew.
  * *Fix:* the default is now exact queues (`bin_width=None`). `ReducedConfig(bin_width=1.0)`
    reproduces the stored map, and a test checks that.
  * *Effect:* on the report's grid no preferred action changes; Δ changes by up to 33.5
    vehicle-seconds.
* **`stress_test.py`** wrote into `outputs/final/`. It now writes `outputs/stress/stress_results.csv`
  by default and takes `--output`.

New options. Their defaults reproduce the original behaviour.

* `TrafficConfig(observe_rates=False)` zeroes the two arrival-rate features of the observation, for
  an information-parity ablation. The input size is unchanged.
* `train_dqn(..., bootstrap_truncation=True)` keeps the bootstrap term at the time limit (a
  continuing-task target); the checkpoint records the setting.
* `CTMIntersection.demand_rate(t)` queries the mean-rate profile at a future step (planners only).

New code:

* `traffic_cps/planner.py`: exact finite-horizon first-action values on the full CTM state, by
  enumerating every legal switching schedule. Tests check it against `env.step` and against
  exhaustive search.
* Scripts:
  * `scripts/platoon_rule.py`: matched-count counterfactuals and the platoon delay rule;
  * `scripts/spatial_value.py`: closed-loop planner with full vs queue-only state, road lengths
    150–600 m;
  * `scripts/seed_study.py`: 10 training seeds × 3 variants;
  * `scripts/dqn_vs_planner.py`: seed-averaged DQN variants against the exact planner;
  * `scripts/bellman_exact.py`;
  * `scripts/investigation_figures.py`.
* `tests/test_extensions.py`: 9 tests.
* Results: `INVESTIGATION.md`, `outputs/investigation/`.

Documentation:

* REPORT.md has a follow-up note under its status line; its body is unchanged.
* REPORT.pdf has not been regenerated and still matches the original report text.
* README.md and AGENTS.md point to the follow-up.

- Implemented free-flow two-junction service-window theory, clock-aligned delay model and 69-case stand-alone pilot; four new local unit tests pass. Full checkout/remote verification remains pending. See INVESTIGATION.md §13.

- Added physics-guided observation/reward factorial harness and archived-state aliasing lower bounds (§14); remote tests and training pending.
