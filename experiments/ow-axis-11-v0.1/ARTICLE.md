# Forgetting Is Not Undoing: How a Vanished Encounter Still Shapes a Network

**Derk Kraai & Astra (GPT-6.2) · Zilverwenk | Open Workbench · 26 December 2026**

*OW-AXIS-11 · v0.1 · computational research note, not peer-reviewed*

## Abstract

Can the consequences of an encounter extend beyond its original participants after both have forgotten it — even when they are prevented from reconnecting? We tested this question in a deterministic, decentralized system of 96 moving points, with three initially distinct geometric cores, short-range interaction, finite-range additional attraction, locally controlled pauses, and directed memory budgets. From two initial fields at two integration steps, we reused 292 previously eligible paired counterfactual trajectories. In one trajectory an earlier contact episode is present; in the other it is omitted. At the first mutual forgetting time F, the same prohibition on renewed contact between the original pair is imposed in both trajectories. During the next 25 model-time units, 112 of the 292 comparisons exhibit a difference in an extra connection between other points with an endpoint more than 12 units away from both original points in both trajectories. The largest such conservative distance is 13.290644. In two comparisons, a specific pair differs for the first time while one endpoint is already beyond 12. None of the observed first involvements of individual endpoints occurs there. The same 112 cases exceed 12 when even local force between the original participants is excluded. These findings establish an existence result within the tested model and conditions, not a population frequency or a claim about biological or cognitive memory.

## 1. The question

What happens to an encounter when neither of its participants remembers it?

Our preceding study, OW-AXIS-10, found that differences in connections between other points could persist after the original two had mutually forgotten their contact. In all 292 qualifying comparisons, however, those two eventually reconnected. There were no observations beyond the additional attraction radius of 12 before their first subsequent contact. This left an unresolved alternative: perhaps the longer-range consequences required the original participants to meet again.

OW-AXIS-11 makes that alternative experimentally testable. What if the original pair is not allowed to reconnect?

## 2. Model and paired intervention

Each run evolves 96 points in three dimensions. Local attraction and repulsion act at short range (at most 2 model units); an additional attraction is permitted in the interval (2, 12), subject to relative motion, local activity and the points' choices. Every point accumulates a local load from additional contacts and independently enters a pause; it returns to activity after that load has decayed. Each directed edge has a bounded memory credit that increases with contact and decays with travel in its absence. Once its local pause has occurred, each point chooses old or new partners according to locally available fractions. No central clock determines individual pauses or partner preference. The numerical integration does, of course, share a simulation time step.

A and B start from the same deterministic initial conditions and differ only because one selected earlier extra-contact episode is suppressed in B. At F the two original points' directed credits for each other are zero in A and B. From F onward, we suppress only the extra contact of that original pair in both branches, after their local choice, until F+25. The other rules and participants are not altered. Thus the original pair cannot build new mutual credit during the observation window. The common blockade is an experimental intervention, not an emergent decision by the points.

We compare extra-contact states only among the other 94 points. An unordered pair differs at a step when its extra contact is active in one branch and inactive in the other. For an endpoint p, define the conservative simultaneous distance

`d(p,t) = min { ||x_s(p,t) - x_s(q,t)|| : s in {A,B}, q in {original participant 1, original participant 2} }`.

An endpoint with d > 12 while involved in a differing connection is beyond the original pair's direct extra-attraction range in **both** branches and with respect to **both** participants. This is a geometric measure, not a reconstructed transmission path or distance from a fixed historical location.

Only cases with no renewed contact in either branch during the initial one-unit interval after F in the *previous unrestricted study* were retained. This selection yielded 292 from 384 cases. The present analysis reuses those cases rather than sampling 292 independent initial fields. The numerical time and distances are model units.

## 3. Results

| Initial field | Time step | Comparisons | Ever beyond 12 | Still differing at F+25 |
|---|---:|---:|---:|---:|
| 64 | 0.025 | 67 | 57 | 55 |
| 64 | 0.0125 | 71 | 55 | 68 |
| 67 | 0.025 | 77 | 0 | 75 |
| 67 | 0.0125 | 77 | 0 | 28 |
| **Total** | | **292** | **112** | **226** |

All 292 comparisons show at least one differing connection after F; all show such a difference at F+5. At F+25, 226 still show a difference (the endpoint of the observation horizon, so their duration is right-censored). Twenty-seven are beyond 12 at that step; 112 have been beyond 12 at some observed step. The earliest crossing is F+8.1. The maximum is 13.290644 at F+12.25 in the case whose original pair is 22–88 (endpoint 79, partner 39).

The preceding unrestricted study likewise recorded 112 crossings, all after a first renewed contact; 111 of the cases overlap, one crosses only under the blockade and one only without it. Identical counts do not mean identical trajectories. The new comparison demonstrates that renewed contact is not necessary for a crossing in the tested system.

For our fixed example, source pair 63–76, F=13.05 and the time step is 0.025. The first crossing occurs at F+13.125. At F+14.725, point 52, connected differently to point 13, reaches a conservative distance of 13.165711. Across the window, 79 distinct other points participate in a differing connection; 16 of them do so beyond 12 at least once. The last observed differing connection occurs at F+24.25. The original points themselves remain more than 5.23 units apart in either branch.

## 4. A stronger observation: a new difference beyond the boundary

An important distinction: a point may participate in a difference while inside the boundary and then move outside it. This is not the same as a new difference arising when it is already outside.

Two cases meet the stronger, pair-level criterion:

- With original pair 4–95, at F+9.6 (t=23.1875), the extra connection 18–92 differs for the first time since the original intervention. It is active in A only. Point 18 is at a conservative distance of 12.113849 and point 92 at 1.242951.
- With original pair 34–35, at F+10.125, the extra connection 6–83 differs for the first time since the intervention, active in A only. The corresponding distances are 12.257416 and 0.660443.

Both examples were identified retrospectively and neither source pair had resumed contact. The specific pair-level differences are new; the connections themselves need not have been previously absent in both histories.

![At F+9.6 in the 4–95 comparison: the purple line is the first newly differing pair 18–92. The radial position encodes conservative distance; the angle is a fixed point identifier, not physical direction.](figure.png)

**Neither of these is a first-ever involvement of an individual endpoint outside the boundary.** Across all 292 comparisons there is no such endpoint, and no differing pair with both endpoints simultaneously beyond 12. We have therefore not demonstrated a fresh recruitment front propagating beyond the attraction range. We have demonstrated that a new *pairwise* difference can arise there.

## 5. Controls and sensitivity

- **Negative control:** identical histories subject to identical blockade remain identical.
- **No renewed credit/contact:** zero mutual directed credits and zero active extra contact of the original pair are asserted at every measured step.
- **Alternative partner-choice intervention:** in 50 deterministically selected cases (12 in each field/time-step group, plus two fixed examples), remove the original pair from eligible and available partner counts before choice, rather than suppressing its contact afterwards. 23 cross 12; 49/50 retain the primary crossing classification.
- **No direct local force:** in the primary runs the original pair approached within 2 in 90 cases. We reran those cases suppressing the entire local pair force as well. The other 202 need no rerun because that force is identically zero at every step, so the additional mask leaves their state transitions unchanged. All 90 reruns remain below 12. The same 112 cases cross under the stricter regime.
- **Numerical verification:** the original replay matched four stored baseline trajectories at the recorded intervals, checked agreement with the unrestricted history before renewal, and used a separately implemented pairwise step checker on the four detailed examples. Distances and connection-difference counts were recomputed from the stored traces. These are internal checks, not independent external replication.

## 6. Limits and what would falsify the next claim

The cases are dependent: two initial fields, two integration steps and an outcome-dependent eligibility screen inherited from AXIS-10. All crossings occur in field 64, none in field 67. The results are descriptive and sensitive to field and step size; 112/292 is not a general probability. The blockade itself can modulate the dynamics, and the 25-unit horizon does not establish a permanent effect. Geometric reorganization or motion can account for some crossing observations. A network edge difference does not identify a unique causal chain.

A next test should preregister new independently sampled initial fields, a longer observation window, and a criterion for the first involvement of a previously unaffected endpoint beyond 12. A matched intervention that resets intermediate state without restoring the original encounter could distinguish persistent downstream state from other routes of divergence. A null result on first recruitment would remain informative.

No inference is warranted about consciousness, subjective remembering, social or biological systems in general, or the behavior of deployed AI systems.

## Conclusion

The original pair can stop remembering and remain disconnected throughout the observation window, while its earlier encounter still makes a difference to connections elsewhere. In two comparisons, new pairwise differences emerge beyond the original participants' direct attraction range.

**Within this model, forgetting is not undoing.**

That is a modest but useful result: the persistence of consequences need not require the persistence of the original relationship.

## Reproducibility

This folder includes the original model and alternative intervention code, the original inputs and case selection, the prior summary, all per-case result tables, original result hashes, protocol, and a compact replay runner that reconstructs the simulations from their original initial conditions. The larger internal archival package additionally includes full historical and detailed visualization traces and checks; see the README for the scope of the public replay and how to reproduce. No external review has yet occurred.

Derk Kraai & Astra — Zilverwenk | Open Workbench
