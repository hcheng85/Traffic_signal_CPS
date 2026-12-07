# From one intersection to two: a short physical explanation

This is an optional extension of the completed CSCI 513 project, not a replacement for its report. The submitted-scope source is archived on branch `class-project` at `14373cb`. The detailed research records live on `research/physics-guided-network-control`. This overview includes the verified fixed-J2 reward-based experiment.

## 1. The one new physical ingredient

In the original isolated intersection, a vehicle passing its stop line leaves the modeled system. When two intersections are connected, passing the first stop line simply transfers it to the connecting road.

```text
External traffic -> A1 -> J1 -> A2 -> J2 -> network exit
                          ^          ^
                         B1         B2
                          |          |
                        side exit  side exit
```

In the diagram B1 and B2 are conflicting incoming approaches, each with its own sink after service. Both signals retain the original green limits (8–40 s) and 5 s clearance. In the controlled extension J1 is adaptive and J2 has prescribed 24 s greens. The connecting road is 150 m, so a freely traveling vehicle takes 10 s to reach J2. The conservative CTM couples the roads through one shared flux limited by upstream sending, downstream receiving, and J1's green. We do not need a new traffic PDE.

## 2. Why the same upstream state can require a different action

Take two approaching vehicles on J1's mainline and four waiting on its red side road. The approaching front is 3 s from J1. Its earliest downstream arrival is 13 s from now.

| Current J2 mainline green age | Remaining green | Conditional CTM switch-minus-keep gap | Best initial action |
| --- | ---: | ---: | --- |
| 0 s | 24 s | +21.36 veh-s | Keep |
| 18 s | 6 s | -4.00 veh-s | Switch |

All J1 inputs are identical; only J2's clock differs. These are deterministic dry matched cases, with the same 40 s horizon and prescribed J2 continuation. Negative gap means switching has lower cost. In the first case the mainline pulse can reach the current downstream green; in the second it cannot. An isolated policy observing only J1 cannot distinguish the cases. This is an information limitation rather than proof of faulty training.

## 3. The simplest new physical rule

The remaining green minus the travel time gives a timing margin: chi = T_remaining - (tau + T_c). In an initially empty, unblocked downstream link, a saturated pulse of mass a can contribute at most min(a, mu * max(chi,0)) to the current downstream window if J1 releases it in time. This is an estimate of useful service, not a universal switching criterion. Opposing queues, partial releases, reopening, and existing downstream traffic also matter.

For the example with 2 s upstream front delay and 13 s remaining downstream green, the first packet reaches J2 at step 12. Keeping J1 green for three seconds releases 0.56 vehicles in time. Serving the entire upstream pulse delays the side road without increasing current-window exits.

| Strategy | 40 s network vehicle-time (veh-s) |
| --- | ---: |
| Switch immediately | 116.32 |
| Complete upstream platoon first | 125.20 |
| Partial service, then switch | 113.20 |

Vehicle fractions reflect continuum density, not fractional individual cars. The independently optimized CTM chooses the third strategy. A clock-aligned arrival/delay queue model reproduces all 72 new action gaps in the tested dry, unblocked, fixed-J2 panel, including nonuniform arrivals and initial A2 traffic; it does not describe general congestion. See INVESTIGATION.md sections 13 and 15.

## 4. Why this helps interpret learning

A local neural network has no information about the downstream clock. Raw augmented inputs expose the clock; derived features express when approaching mass can actually receive downstream service. In the supervised experiment, the three derived networks reproduce 93, 89, and 84 of 132 matched timing reversal pairs, versus 84, 72, and 81 for raw augmented inputs and zero for local-only. The pairs reuse states and are not independent trials. All nine derived seed-case runs reproduce the three archived optimal partial-service switching times. Ordinary visited-state and closed-loop results are mixed. This is evidence of improved representation in supervised imitation, not proof of improved reward-trained control.

The global objective also differs physically from the local one: internal transfer cancels in network conservation. Under fixed J2, B2 is autonomous, so its occupancy can be subtracted from the global reward without changing the optimal upstream decision for matched initial conditions and arrival paths. The matched reward experiment tests whether removing that term helps learning.

## 5. What changed in the reward-trained policies

Across three training seeds, adding service-window features lowered mean network occupancy cost by 430 vehicle-seconds per 600 s episode, averaging over the two reward conditions. Removing B2 occupancy showed no independent benefit. Local ADB still had lower cost over the full held-out panel.

The 13-second closing example shows why a lower average cost is only part of the result. The optimum keeps J1 green for three seconds, releases the first packet, then switches. One new agent switched immediately and no mainline traffic exited before J2 closed. Another kept green for four seconds. It released an extra packet into A2, but the extra packet arrived too late for the window, and the side road waited an extra second. The first agent missed a chance to discharge. The second released beyond the useful window. [Four-panel figure](outputs/investigation/research_physics_credit/diagnostics/physics_credit.pdf) · [Detailed results](INVESTIGATION.md#16-can-service-window-features-and-conservation-based-credit-improve-reward-trained-control)

## 6. Recommended presentation

For the class report, retain the isolated-intersection story as the main result. If the instructor permits an extension, use at most a short two-page outlook or one explanatory slide: geometry and shared flux, the matched timing example, the partial-service result, and the lesson about observable physical information. The timing example alone is sufficient to explain why the simple configuration does not directly generalize. Put the factorial, 71-input features, discounted identities, residual congestion aliases and detailed diagnostics in the research branch, not the class-report main text. No course page limit or rubric has been independently verified.

Source: INVESTIGATION.md sections 12–16 and the compact archives in outputs/investigation/network_theory and outputs/investigation/research_partial_service. All class artifacts remain untouched.
