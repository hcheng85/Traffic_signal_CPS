# Independent review: CSCI 513 traffic-signal project

*9 December 2026. Sections 1–10 are the review as written: a read-only inspection of `class-report/final-revision` at `e0b39b0`, during which no repository was modified, no branch was merged, and nothing was simulated or trained. Every number marked ✓ was recomputed from archived CSV/JSON rows by the scripts in [`review_checks/`](review_checks/). Section 11 records how the following manuscript revision applied the recommendations.*

## 1. Executive summary

- **The project is sufficient for the class, and the scientific core holds up.** The isolated-intersection study does what the original objective asked:
  - it derives a switching mechanism from conservation and signal clearance;
  - it tests that mechanism against an independently computed CTM optimum on states that differ only in where the vehicles are;
  - it then asks whether learning recovers the mechanism.

  Every headline number I rechecked reproduces from the archived rows.
- **Strongest contribution.** The theory is a closed-form threshold with no fitted parameters, built from waiting and clearance time:
  τ* = n_A[2L + (g_min − n_B/μ)⁺]/(n_A + n_B).
  - On 49 matched-count states it predicts 47 independent CTM first actions. Both misses lie within 0.06 s of the predicted threshold on a one-second control grid.
  - The reward-trained DQN does not use this mechanism: on the same panel it behaves almost exactly like "always keep".
  - The same network trained by imitation does use it (46–49/49).

  Together these give a clean "physics versus learning" result.
- **Our corridor extension** adds one real physical idea. A release at J1 is worth something only if it reaches J2 while J2 is green, which can make partial release optimal. That idea is exactly verified in the dry free-flow regime with J2 fixed. The learning results are mixed to negative. It deserves at most about one page.
- **The teammate's four-approach and NGSIM extension** is carefully engineered and honestly documented, and every number I rechecked reproduces. Its physical contribution is one idea that is easy to state. With parallel service, the slowest (critical) approach in a phase sets how long the green must last, while waiting cost adds over every approach. It also gives an exact symmetric reduction to the two-approach model. On the questions the review raised:
  - **RL:** the original RL controller was never transferred or evaluated in the four-approach model.
  - **NGSIM:** this is demand extraction, not validation. Where the model can be compared with the data, it disagrees: simulated maximum queues are about 2–3 vehicles where the data show 25–30.
- **Recommendation.** Adopt strategy 2, selective integration, in its lightest form, and only after the authorship question (E1 below) is settled. Run no new experiments. The remaining essential work is editorial: about half a day.

## 2. Status: what exists where

| Item | Location | State |
|---|---|---|
| Completed isolated class project | `origin/class-project` at `14373cb` | archived; 14/14 `outputs/final` hashes pass ✓ (rechecked today) |
| Corridor research (§§12–16) | `origin/research/physics-guided-network-control` at `2a454fe` | complete; waiting for owner review |
| Final manuscript and presentation outline | `class-report/final-revision` at `e0b39b0` (local = origin, clean) | 16 pp. PDF; main text ends p. 10; corridor is §6.4 |
| `main` | `ec0d0a3` | pre-split history |
| Teammate extension | `sauravcodes-dotcom/Traffic_signal_CPS`, branch `feature/four-approach-ngsim-extension` at `fcbf4c4` | merge base `14373cb`; purely additive (64 files, +8,183, −0); never merged or opened as a PR upstream |

## 3. Independently verified versus only reported

### Recomputed from archived data (✓ = matches what the manuscript or documents report)

**Isolated intersection**

| Claim | Recomputed value | Source |
|---|---|---|
| DQN vs fixed time | −710.2 veh-s, 12.92%, 20/24 wins, bootstrap 95% [−1004, −430] ✓ | `outputs/final/episode_metrics.csv` |
| DQN vs pressure | −153.1 veh-s, 3.10%, 16/24 wins, [−329, +26] ✓; the interval crosses zero. On the wave profile alone it is 7/12 wins | same |
| Ten-seed rate-free DQN vs pressure | 4,461.9 vs 4,939.4 = −9.7%, 10/10 seeds better ✓; the original observation set gives −4.2%, 7/10 seeds | `outputs/investigation/seed_study/episodes.csv` |
| Agreement with the CTM first action on 49 independent states | two-plan theory 47; arrival curve 49; ADB 49; count-only 26; DQN 25 (only 1 of 23 CTM switches); full-input students 49/48/46; stopped-view 30/33/33 ✓ | `final_diagnostics/landscape.csv`, `policy_actions.csv` |
| Opening example (n_A = 2, n_B = 4, age 12) | CTM gap +8.0 at τ = 2 and −4.0 at τ = 4 ✓; τ* = 3.619 ✓ | `landscape.csv` |
| Six crossovers | all within 0.50 s of τ*, mean 0.24 s ✓ | `boundaries.csv` |
| Theory misses | n_B = 3, τ = 5 (τ* = 5.057; theory +0.29, CTM −1.0); n_B = 8, τ = 2 (τ* = 2.000, a tie resolved as keep; CTM −2.0) | `landscape.csv` |
| DQN on 32 visited states | 31/32; CTM switches in only 2 of 32 ✓ | `landscape.csv` |
| Figure 6 wave state | DQN gap −9.32; 40 s replay +3.20 [2.64, 3.65]; 180 s replay +7.95 [5.10, 10.32]; discounted CTM +16.34; frozen continuation +2.76; keep-branch loss 13.59 ✓ | `value_gaps.csv`, `paired_returns.csv`, `deterministic_continuation.csv` |

**Corridor (research branch, archived at `2a454fe`)**

| Claim | Recomputed value | Source |
|---|---|---|
| Timing anchor | +21.36 / −4.00 veh-s ✓ | `research_physics_credit/diagnostics/states.csv` |
| Closing example | CTM switches at 3 s, cost 113.20, releases 0.56 veh; immediate switch 116.32; hold to 4 s releases 1.12 veh, of which 0.56 exits in the window, cost 117.20 ✓. The 117.20 run is derived/minus-B2 seed 514; five other policy runs also hold to 4 s | `continuations.csv` |
| Free-flow partial-release reduction vs CTM | 72/72 actions and first switches agree; maximum gap difference 2.84e−14 veh-s; 13 partial releases; no blocked candidate ✓ | `research_partial_service/theory/release_cases.csv` |
| Main effect of derived inputs | −429.6 veh-s; by seed −282 / −520 / −487; by rate −128 / −325 / −836 ✓. My seed-cluster bootstrap gives [−586, −274] (reported [−598, −268]); with three seeds this interval is descriptive only | `heldout.csv` |
| Effect of removing B2 occupancy | +126 ✓ (seeds +290 / −58 / +146); derived/minus-B2 vs raw/full −303 ✓ | same |
| B2 occupancy does not depend on the J1 policy | identical for every policy on every stream (spread exactly 0; mean 3,467.65). This is an independent numerical check of the fixed-J2 autonomy argument | same |
| Same-stream reference policies | ADB 10,557; archived local/local 10,916; fixed time 11,659; original DQN 12,422 ✓ | same |
| Heavy-demand visited state | 12 frozen policies, paired gaps +63.00 to +85.46, every interval excludes zero ✓ (from the stored intervals; draws not regenerated) | `paired_mc_intervals.csv` |

**Teammate (`fcbf4c4`)**

| Claim | Recomputed value | Source |
|---|---|---|
| Deterministic symmetric equivalence | cost ratio exactly 2 (maximum deviation 4.4e−16); 6/6 identical phase traces ✓ | `outputs/extension/four_approach/equivalence.csv` |
| Poisson cost ratio | fixed time 2.087 (range 1.47–2.89); pressure 2.229 (1.45–3.04); pressure phase traces diverge in 36/36 ✓ | same |
| Pressure-max minus fixed time | asym_groups −2,280 (11/12); variable −1,265 (11/12); wave −1,366 (12/12); asym_within −612 (10/12) ✓ | `episode_metrics.csv` |
| Pressure-max minus pressure-sum | asym_groups −243 ± 172 (11/12); asym_within −188 ± 277 (8/12), unresolved ✓ | same |
| Monitors | 252/252 signal-safety; overloaded queue limit violated in 75% of episodes ✓ | same |
| Four-approach arrival-curve rule vs CTM | 52/52 actions; 49 outside the tie band; zero regret; gap MAE 0.138, maximum 4.00 ✓ | `four_approach_arrival/cases.csv`, `summary.json` |
| Exhaustive-service counterexample | +0.64 vs −7.28 veh-s ✓ (stored values) | `summary.json` |
| Observed-demand run | fixed time 13,036 vs pressure 13,428 veh-s; simulated maximum source queues 2.7 (N) and 2.2 (S) vehicles ✓ | `four_approach_ngsim/summary.csv` |

### Only reported (not recomputed here)
- Test-suite pass counts: 36 isolated and 58 corridor; the teammate's 94.
- 78/80 boundaries across 96 parameter combinations; ADB 2,382/2,400.
- The Section 9–10 inlet and placement reversals.
- NGSIM counts (731/609/29/57) and observed queues (25/30): the raw data are not in Git.
- The teammate's geometry audit.

Nothing I checked contradicted a reported value.

## 4. Scientific and numerical assessment

### A. Isolated intersection: strong, and correctly scoped with four caveats

What makes it work:
- The hybrid CPS formulation is clean: conservative Godunov CTM, entry queues and a timed automaton.
- The exact discrete identity J_switch − J_keep = Δt Σ(D_keep − D_switch) puts every comparison in one physical currency: earlier exits.
- The two-plan threshold is genuinely independent of the numerical planner.
- The matched-count panel isolates position at fixed counts.
- Both theory misses come from rounding at the boundary, not from a failure of the mechanism.

Caveats:
1. **The 49/49 arrival-curve agreement is an exactness check, not a second validation.** In dry free flow at CFL = 1, transport is exact (the Appendix A lemma), so the arrival curve represents the CTM state exactly. Agreement then confirms the reduction and the code, not an approximation. The informative independent test is the two-plan closed form (47/49), together with the documented failures under congestion and inlet admission (Appendix E). The corridor's 72/72 at 2.8e−14 is the same kind of exactness check.
2. **The independent panel is narrow:** one green mass (n_A = 2), one green age (12 s), τ = 0–6 s, n_B = 2–10, one geometry and one clearance. Broader support exists (the reported 78/80 boundaries), but the scope should be stated.
3. **The DQN result needs its base rate.** On the 49-state panel the DQN switches in only 3 states. A constant always-keep rule scores 26/49, so the DQN's 25/49 is no better than never switching. On visited states CTM switches in only 2 of 32, so always-keep scores 30/32 against the DQN's 31/32. The visited agreement therefore mostly reflects how rare switching is there. This sharpens the physical conclusion: the reward-trained network learned "usually keep" and does not respond to arrival time in the right direction.
4. **Learned boundaries are unstable across training seeds.** The rate-free agents score 24, 24 and 37 of 49, with switch rates of 0.86, 0.08 and 0.59. Good closed-loop cost (−9.7%) coexists with very different boundaries. This supports the report's distinction between performance and recovery of the mechanism.

Two smaller points:
- The rate-free study reuses the same 24 held-out streams after the original result was already known. It is a fresh-training-seed comparison, not a fresh test set, and is correctly labeled supporting.
- The formal content (invariants, exact transport, timing safety, a controller-independent maximum red of 50 s) is correct and correctly separated from the empirical finite-trace monitors.

### B. Corridor: one good physical idea, mixed learning

- **Physics.** Internal transfers cancel, so only exits count. A release helps only if the remaining downstream green exceeds the travel time plus arrival delay, the margin T_g − τ − T_c. Partial release falls out of this naturally.
  - This is exact in the dry, unblocked, fixed-J2 regime.
  - Under downstream congestion the limit is clear: two reversals occur at identical derived inputs (for example −4.20 → +2.64 veh-s).
- **Size of the effect.** The closing example is worth 3.12 veh-s (2.7%). The physics is real but small there; the timing anchor (+21.36 / −4.00) is the stronger illustration.
- **Learning.**
  - The −430 derived-input effect is consistent in sign across all three seeds. However, it is confounded with extra A2 density information.
  - All four new conditions cost more than the archived local/local policy (10,916) and ADB (10,557). The best new condition is +107 against local/local and +465 against ADB.
  - So the physics-guided inputs repaired a deficit introduced by raw downstream inputs; they did not beat simple local learning.
  - Recovery of the mechanism is poor: 0–27 of 132 dry reversal pairs, and the exact partial release in 1 of 36 new replays.
  - B2 subtraction shows no benefit.

### C. The teammate's extension

**Generalization and symmetric reduction (sound).**
- The code reuses `TrafficConfig` and `SignalController` unchanged.
- Exact two-copy equivalence holds, to 4e−16 with identical phase traces, so the generalization adds no numerical artifact.
- The Poisson ratio of 2.09–2.23 rather than 2 is a real, intuitive effect. Two independent queues sharing one green cost more than one aggregate, because the green must last until the larger random queue clears.

**Parallel service and within-phase imbalance (mechanism sound; cost evidence partial).**
- The idea is clear and right: the critical approach sets how long the green must last, while waiting cost adds over all vehicles.
- The queue statistics support it: the maximum N queue on asym_within is 12.8 / 9.3 / 5.9 under fixed time, pressure-sum and pressure-max.
- The cleanest within-phase cost comparison, pressure-max vs pressure-sum on asym_within, is unresolved (−188 ± 277, 8/12).

**Four-approach arrival-curve theory vs CTM (correct, but the boundary is barely probed).** The 52/52 agreement is real, but:
- 36 of the 52 cases are the symmetric two-approach problem doubled.
- The 6 different-arrival-time cases all switch, with gaps of −9 to −12, far from the boundary.
- 9 of the 10 within-phase asymmetry cases keep, with gaps up to +160 veh-s. Only about 2 cases lie near a boundary (+0.72 and +2.32).
- As in our model, dry free-flow curves are exact by construction.
- Within the panel, exhaustive and optimized continuation never disagree (maximum saving 0.84 veh-s).
- The counterexample showing that exhaustive service is suboptimal lives only in the reduced model. It is never run in CTM, and it uses instantaneous pulses of 10 and 12 vehicles, far above the road's 0.5625 veh/s capacity. It is a valid statement about the reduced optimization problem, not a physical traffic example.
- No closed-form generalization of τ* was derived, and none is needed for the class.

**RL transfer: not done.**
- No DQN, torch or checkpoint is referenced anywhere in the new four-approach code.
- The documents say "No DQN was trained". The 31-input checkpoint cannot accept the 55-feature observation, which is only defined as a candidate.
- The four-approach work therefore says nothing about learning.

**NGSIM extraction (careful pipeline, weak correspondence to this model).**

Strengths:
- censoring audit;
- evidence register with uncertainty classes;
- geometry audit;
- raw data kept out of Git;
- CC BY-SA 3.0 attribution documented.

Weaknesses:
- The E/W demand comes from discharge lower bounds (0% of trips uncensored; 29 and 57 crossings in 34 min).
- S uses a 75 m detector and actually measures an upstream signal's discharge.
- Approaches with 3/3/1/2 lanes are projected onto one lane, with turns dropped.
- Every phase-timing field is null.
- South densities exceed jam density in 570 snapshots under the three-lane divisor.

**Data-informed simulation vs validation: it is the former.** No model output is compared with an observed quantity. Where a comparison is possible, the model is inconsistent with the data:
- the critical flow ratio Y is about 0.25;
- simulated maximum source queues are about 2–3 vehicles, against 25–30 observed;
- pressure controllers tuned on synthetic demand lose to fixed time;
- the tuned values sit at the edges of their grids.

To the teammate's credit, his own README states these limits. The report must not call this validation, calibration or real-world evaluation. The honest, useful sentence is: *projecting observed demand onto a one-lane, through-only model removes the mechanisms (turns, multiple lanes, neighbouring-signal spillback, actual timing) that create the observed queues.*

## 5. The three physical configurations compared

| | Isolated | Corridor (fixed J2) | Four-approach |
|---|---|---|---|
| New physics | clearance cost vs arrival timing | an exit is the only gain; downstream service window; partial release | parallel service; the critical approach sets the green; stochastic imbalance within a phase |
| Independent reduced theory | closed-form τ* (approximate, 47/49) + exact arrival curve (49/49) | exact delay–queue recurrence (72/72) | exact four-curve reduction (52/52; boundary hardly probed) |
| Numerical reference | CTM schedule enumeration | conditional CTM | four-arm CTM enumerator |
| Learning | DQN ≈ always keep on the dry panel; imitation 46–49/49 | 12 new agents; mixed or negative | none |
| Where the reduction breaks | congestion and inlet admission (App. E) | downstream density at identical inputs | not tested (no spillback) |
| Real data | none | none | NGSIM demand only; not validated |

**Common message:** the decision compares discharge opportunities. Per-movement arrival times give an exact reduction in dry free flow. Added complexity changes *where* exits happen (corridor) and *which movement limits the green* (four approaches).

## 6. Manuscript and presentation

**Strengths of the current PDF:**
- an intuitive opening example;
- one gap sign convention used throughout;
- data-driven figures, with Figures 4–6 especially effective;
- proof clearly separated from test;
- 10 main pages, with appendices carrying the depth.

Layout is clean; I visually inspected pages 1–3 and 6–10.

**Essential corrections**

| # | Issue | Fix |
|---|---|---|
| E1 | **Authorship.** The author line is only "Hao Cheng", and the template lists team members. The teammate's documents describe assigned team tasks ("Real-world data", "Simple method on complex intersections", "Data and experimental setup") and a "team Overleaf". The manuscript never mentions his work. | Owner decision. If he is a teammate, list him as an author and represent and credit his work (strategy 2). If not, nothing changes. |
| E2 | DQN agreement is shown without base rates. | Add "always keep scores 26/49 (dry) and 30/32 (visited)" in §6.3 and on slide 7. |
| E3 | The corridor's −430 is shown without the strongest comparator. | Add one clause: the best new condition still costs more than local/local learning (+107) and ADB (+465). |
| E4 | Figure 7C labels "DQN, switch at 4 s / 0 s". These are corridor-trained J1 networks. The original DQN, forced to keep, holds 28 s and costs 213.12 veh-s. | Relabel as "learned J1 policy (seed 514 / 515)". |
| E5 | The 49/49 and 72/72 agreements read as validation. | Call them exactness checks in dry free flow at CFL = 1, citing the lemma, and keep 47/49 as the substantive test. |
| E6 | No explicit statement of contributions (template: "Novelty"; 20-point rubric criterion). Only one sentence, in §2. | Add 3–4 contribution bullets to §1 and one sentence on how the work differs from anticipatory/platoon control, using the existing references [9–12]. Verify any new citation. |

**Optional improvements**
- A short "proved vs tested" table, since the rubric emphasizes formal reasoning.
- Figure 7B's axis label "Time [s] (gaps in veh·s)" mixes units; keep the gaps as annotations only.
- One sentence on the unstable rate-free boundaries (24–37/49).
- A one-line scope statement for the 49-state panel.

**Presentation.** The 9-slide outline is good.
- Add the base rate on slide 7 and the relabeling on slide 8.
- If the teammate co-presents, add one slide, "What changes with four approaches", and cut the corridor to one slide. Total: 9–10 slides.

## 7. The three strategies

1. **Minimal changes.** Lowest risk. Correct only if the teammate is not a team member or agrees to be left out. Apply E2–E6 regardless.
2. **Selective integration (recommended if he is a teammate):**
   - one subsection, "Two extensions: a downstream signal and a four-approach junction", of about one page in total: the corridor trimmed to about 0.6 page, plus four-approach in about 0.3 page (parallel service and the critical approach; exact symmetric reduction; Poisson non-equivalence; 52/52 with its scope; no RL);
   - NGSIM in 3–4 sentences under limitations and outlook, or an appendix paragraph, framed as "data-informed demand, not validation", with CC BY-SA attribution and no main-text figure;
   - optionally, one appendix table of his paired baseline results;
   - cite his fork at `fcbf4c4` with his consent, and do not merge his branch for the report. AGENTS.md forbids committing private teammate work.
3. **Comprehensive manuscript: not recommended.**
   - It would dilute the strongest result and add a data story that validates nothing.
   - It would break the ~85% focus on the isolated intersection.
   - It invites the rubric's "unnecessarily verbose" penalty.

## 8. Answers to the nine questions

1. **What was accomplished?**
   - A verified hybrid CTM and signal-automaton plant with finite-trace monitors.
   - A closed-form switching threshold validated against independent CTM optimization (47/49).
   - An exact arrival-curve reduction and documented congestion failures.
   - A reward-trained DQN that beats tuned fixed time (12.9%) but not clearly pressure (3.1%, interval crosses zero), with rate-free seeds at −9.7%.
   - A diagnosis that the DQN does not use the mechanism, while imitation can.
   - A corridor extension showing downstream service windows and partial release.
   - The teammate's verified four-approach generalization and NGSIM demand pipeline.
2. **The strongest contribution?** The matched-count, theory-vs-CTM-vs-learning comparison on common states: Figures 4 and 5 and the opening example.
3. **What is unresolved?**
   - Why reward training misses the mechanism.
   - A congestion-aware reduction covering inlet admission and spillback.
   - Deterministic optimal control vs stochastic optimal control.
   - Within-phase boundary physics with four approaches.
   - Any real-data validation.
4. **What is unsupported or overstated?**
   - Our side: the four presentation issues E2–E5.
   - Teammate side:
     - the counterexample presented as anything beyond reduced-model evidence;
     - any wording implying NGSIM validation;
     - "critical-lane pressure helps" stated without noting that asym_within is unresolved;
     - 52/52 presented as a test of the within-phase boundary.
   - No archived number I checked was wrong.
5. **Is it sufficient for the class?** Yes. Against the rubric:
   - rigor: formulation, proofs and an independent reference;
   - results: paired statistics, failure cases and negative results;
   - writing: strong.

   Context and novelty is the weakest criterion, and E6 fixes it cheaply.
6. **Further experiments, or stop?** Stop. No experiment changes the conclusions or the grade-relevant content.
7. **Merge the teammate's extension?** Not as code for the report. Integrate it selectively in text, cite his branch, and get his consent. A code merge into the research repository is a separate later decision that needs his agreement and an NGSIM licensing check.
8. **What goes in the final report and talk?**
   - The current isolated story, plus E1–E6.
   - The corridor at about one page.
   - If he is a teammate, four-approach at about 0.3 page and NGSIM as a short honest limitation.
   - In the talk: 9–10 slides, with at most one slide each for the corridor and the four-approach work.
9. **What should be reserved for future research?**
   - a congestion-aware reduction;
   - adaptive J2 or two learning agents;
   - a four-approach τ* and boundary panels;
   - four-approach RL with N↔S/E↔W symmetry;
   - turning and ring-barrier phasing;
   - NGSIM calibration against observed discharge and queues once signal timing is available;
   - controlled RL credit-assignment studies.

## 9. Prioritized final tasks

- **Essential (P0), about half a day, editorial only:**
  - settle E1 with the teammate;
  - apply E2–E6;
  - if strategy 2 is chosen, write the four-approach and NGSIM paragraphs using only numbers already in his CSVs;
  - rebuild the PDF and inspect every page;
  - update `report/RESULTS.md` source rows and the presentation outline;
  - commit on `class-report/final-revision` only.
- **Optional (P1):**
  - the "proved vs tested" table;
  - the Figure 7B axis clean-up;
  - the panel-scope sentence;
  - the rate-free instability sentence.
- **Longer term:** the items listed under question 9.

## 10. Stopping criteria

Stop when all of the following hold:
1. The author line and credit for the teammate's work are settled in writing with him.
2. E2–E6 are applied.
3. Every number in the PDF maps to an archived row listed in `RESULTS.md`, with no new numbers lacking a stored source.
4. The PDF builds with no unresolved references or overfull boxes, and every page has been inspected.
5. The presentation outline matches the final figures.

Do **not**:
- run simulations, train, or tune;
- extend NGSIM, add four-approach RL, or derive a four-approach τ*;
- add literature beyond what is needed to position the work.

## 11. Applied in this revision

The owner confirmed that Saurav Sharma is a team member and chose selective integration (strategy 2). The revision is editorial: it adds no simulations or training, and every new number comes from an archived row listed in [`RESULTS.md`](RESULTS.md).

| Item | Change in `final_report.tex` and its inputs |
|---|---|
| E1 authorship | Author line and PDF metadata list both authors; a short *Team contributions* paragraph follows the conclusion. Both authors should confirm its wording. |
| E2 base rates | §6.3 states that the DQN switches in 3 of 49 states and that never switching would agree in 26/49, and on 30/32 visited states. The rate-masked checkpoints' 24/24/37 agreements and 0.08–0.86 switch rates are added. |
| E3 corridor comparator | §6.4 adds that the best new variant costs +107 veh-s against local/local learning and +465 against ADB. |
| E4 Figure 7C labels | The learned curves are labelled *Learned J1 policy*, and the caption states they are corridor-trained networks. Panel B's axis no longer mixes units. |
| E5 exactness wording | §6.2 and §6.4 describe the 49/49 and 72/72 agreements as exactness checks (Lemma 2). §6.2 names both two-plan misses and their distance from τ*, and gives the panel's scope (42/42 on the earlier panel). |
| E6 contributions and context | §1 has separate *Problem statement* (R1–R4) and *Contributions* paragraphs. §2 now positions the work against adaptive, platoon-based, CTM-based, max-pressure, polling-system, formal-methods and RL literature, using DOI-checked entries that already existed in `references.bib`. |
| Rubric: assumptions | §3 has an explicit *Assumptions and constraints* paragraph. |
| Rubric: formal reasoning and novelty | New §4.5 adds Table 1, which states what rests on proof, exact computation or statistical estimate, and gives a one-sentence novelty statement. |
| Rubric: integration details | §5 describes how the corridor, the four-approach model and the NGSIM pipeline reuse the core modules. |
| Teammate's extension | New §6.5 (`four_approach_extension.tex`, about 0.6 page) and Appendix F (held-out table, four-curve rule scope, the reduced-model-only counterexample, NGSIM processing, licence and provenance). The data are cited per the portal's recommended citation (CC BY-SA 3.0). NGSIM is described as informing demand, not as validation. |
| Conclusion | Answers the questions directly, names the key difficulty overcome, and adds the four-approach result and NGSIM limitation. |

`make_revision_figures.py` now also asserts the base rates, the rate-masked agreements and the corridor comparator. Only `revision_corridor.pdf` changed; the other five figures are byte-identical. The rebuilt PDF has 23 pages: the main text and conclusion end on page 13, and the references run to page 16. The LaTeX log has no undefined references or overfull boxes.
