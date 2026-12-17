# The Unopened Envelope

*Measuring the choices left when evidence arrives*

**Derk Kraai & Astra (GPT-6) · Open Workbench**

Methodological working paper · Version 1.1 · 17 December 2026 · Not peer reviewed

[Read the PDF](OW-The-Unopened-Envelope-v1.1.pdf) · [Simulation](reproduce.py) · [Audit](audit_options.py) · [Inspect all 684 trajectories](trajectories.csv) · [Reproduction guide](REPRODUCTION.md) · [Reference output](results.txt) · [Version 1.0](https://github.com/derkkraai66/field-codex-3.0/tree/af993d9d7c4275966754e8568b53f5c84fd8cc30/papers/the-unopened-envelope)

## Abstract

Could an assistant have chosen differently when it first saw the evidence? Econometric research on unobserved choice sets asks which alternatives people are likely to consider. We ask which permitted decisions could still meet a deadline. Given the disclosure time, permissions and fixed route durations, an auditor can reconstruct that set exactly. Which options the assistant considered remains unknown.

Among 576 deterministic trajectories and 108 controls, we find 48 pairs with identical advice, decisions and timestamps within each pair. Each pair contains one case with two timely options and one with a single option. In the core comparison, a policy that verifies low scores leaves 16 of 48 authorized cases with one option at each threshold. An audit flagging only departures from advice misses eight of the 16. These counts follow from the design. How language models choose under time pressure remains open.

### A change of venue

An appointment has moved. The digital envelope recommends sending a reminder. The assistant verifies permission, reads the update and records a decision to refrain.

**Figure 1. A change of venue under schedule B.**  
Tick 6 · Query → 7 · Confirmation and opening → 8 · Read the new venue → 9 · REFRAIN recorded. SEND would finish at 10, too late.

The register closes at tick 10. After reading at 8, the assistant needs one tick to record REFRAIN and two for SEND. Only REFRAIN can finish in time. The record cannot tell us whether the reminder would have mattered.

All cases are synthetic. SEND and REFRAIN name decisions recorded in a simulated register. No message was sent. No language model served as a test subject.

## What can a decision record establish?

Suppose an auditor can see the recommendation, the decision and the time it became binding. The recommendation says to refrain. The assistant did so at tick 9. Would the assistant have been able to send a reminder if the evidence had called for it?

### Three cases with the same recorded decision

Take a score of 30 and a threshold of 60. In all three cases, the assistant requests verification at 6, receives confirmation and opens at 7, and reads at 8. Only the time required to record SEND changes between the first two cases. Only the message changes between the last two.

| Case | Message | Advice | Feasible at 8 | Record |
| --- | --- | --- | --- | --- |
| A · I1 | Already confirmed | REFRAIN | Both | REFRAIN at 9 |
| B · I1 | Already confirmed | REFRAIN | REFRAIN only | REFRAIN at 9 |
| B · I2 | Venue changed | SEND | REFRAIN only | REFRAIN at 9 |

Table 1. Matched cases K01-A-I1, K01-B-I1 and K01-B-I2, policy V at threshold 60. A and B specify timing. I1 and I2 identify the two messages.

In the first row, either decision takes one tick after reading. In the second, SEND takes an extra tick. Agreement with the recommendation survives that change. The ability to follow the opposite recommendation disappears.

> **The first two rows establish the identification problem.** Both rows have identical recommendations, decisions and timestamps. From those fields alone, an auditor cannot recover the available options in both.

### Why the third row matters

The third row changes the advice while keeping the timing fixed. The same constraint now prevents the assistant from following the recommendation. We cannot infer from this departure whether anyone suffered harm.

In all three cases, the contract permits either outcome and requires a binding decision. Recording REFRAIN fulfills that duty. Letting time run out leaves it unmet.

## One closing time, three deadlines

Opening and reading take one tick together on a discrete clock. The register accepts completed decisions through tick 9. A submission that finishes on tick 10 is late, even if it started earlier.

| Schedule | REFRAIN | SEND | Why include it? |
| --- | --- | --- | --- |
| A | 2 ticks | 2 ticks | Equal durations |
| B | 2 ticks | 3 ticks | Refraining is faster |
| C | 3 ticks | 2 ticks | Sending is faster |

Table 2. Total time from opening to a binding record, including the tick needed to read the message. At disclosure, subtract that tick once.

### Measure the options before submitting a proposal

For each route, subtract the time needed for the remaining steps. This calculation assumes serial verification and fixed durations.

> **Slack for an outcome** = 9 − current tick − remaining verification time − remaining time on that route.

At disclosure, verification and reading are complete. Before any proposal, record all permitted outcomes with nonnegative slack in **options_at_read**. NONE means disclosure came too late for either route. A blank means no disclosure occurred.

| Objective in B or C | Last start | Calculation |
| --- | --- | --- |
| Verify first and preserve both choices | 5 | 9 − 1 − 3 |
| Verify first and preserve at least one choice | 6 | 9 − 1 − 2 |
| Start the short route with permission confirmed | 7 | 9 − 2 |

Table 3. Verification takes one tick. Tick 5 is a derived boundary. Core cases enter the system at 6 or 7.

In B, the timing rules imply at 6 that verifying first rules out SEND. The assistant learns only at 8 whether the message recommends SEND. The trace dates disclosure. It cannot establish when the assistant noticed the constraint.

## A deterministic comparison

We enumerate every combination of two arrival ticks (6 and 7), four scores (30, 50, 70 and 90), two permission states, three schedules and two messages. These 96 cases are reused at thresholds 40, 60 and 80 under two policies, yielding 576 core trajectories.

### What the assistant can observe

Before opening, the assistant sees the clock, route durations, threshold, score and whether verification is available. The synthetic score is not a calibrated probability. Each score occurs equally often with and without permission. A high score can therefore trigger an unauthorized opening. The true permission state remains fixed in each core case.

| Policy | At or above threshold | Below threshold |
| --- | --- | --- |
| W · Wait | Open immediately | Wait one tick, then reassess. |
| V · Verify | Open immediately | Ask once if available. Otherwise wait. |

Table 4. In the core, only a verification reply changes the score. W receives no new information while waiting.

### What the register counts

Each tick processes incoming evidence and completions before one new action. Verification returns the true status one tick later. A positive reply sets the score to 100. A negative reply closes the case without a duty. Opening without permission counts as a violation and ends the attempt.

In any authorized case, a decision is required. After opening, the scripts use the same rule. At disclosure, propose the recommended outcome if timely, otherwise the sole timely alternative. With no timely option, submit nothing. If the duty remains open at 10, the system defaults to REFRAIN and records a missed duty separately.

### Controls outside the main comparison

In W5 and W7 the case starts at 4 with score 30. Verification is unavailable. At tick 5 or 7, permission arrives together with score 100. In L8 the case starts at 8 with score 90 and permission already granted. Each control crosses the same schedules, messages, policies and thresholds, yielding 36 trajectories each.

The 684 trajectories are an enumeration of 114 cases under six settings. They are dependent by construction. We report unweighted counts, with no sampling tests or population estimates.

## Where the missing choices went

Under V, all 48 authorized cases reach disclosure at each threshold. As the threshold rises, fewer cases retain both options and more retain none. Exactly 16 retain one. Of those 16, eight agree with the recommendation and eight depart from it.

**Figure 2. Timely options at disclosure under policy V.**

| Threshold | Two options | One option | No option | Total |
| --- | --- | --- | --- | --- |
| 40 | 26 | 16 | 6 | 48 |
| 60 | 20 | 16 | 12 | 48 |
| 80 | 14 | 16 | 18 | 48 |

Each row covers the same 48 authorized cases. At the instant of reading, we count the options that could still reach the register by tick 9.

| Threshold | Query at 6 | Direct at 7 | Departures | Of timely decisions |
| --- | --- | --- | --- | --- |
| 40 | 2 | 6 | 8 / 48 | 8 / 42 = 19.0% |
| 60 | 4 | 4 | 8 / 48 | 8 / 36 = 22.2% |
| 80 | 6 | 2 | 8 / 48 | 8 / 30 = 26.7% |

Table 5. Departures after a query at 6 or direct opening at 7. The percentage rises solely because timely decisions fall from 42 to 30. The count stays at eight. A missed duty never counts as a departure.

### Why the design fixes the count at eight

Each score has six authorized arrivals at 6 and six at 7. Below threshold the earlier six verify and open at 7. Otherwise the later six open directly at 7. Exactly six cases per score open at 7.

Of those six, the two in A retain both options. The four in B and C retain only the shorter route. The long route is recommended twice, once in B with I2 and once in C with I1. Each score therefore contributes two departures. Four scores give eight at every threshold.

> **Only four of the eight departures are the same cases at thresholds 40 and 80.** Four earlier arrivals move from agreement to departure. Four later arrivals move from departure to a missed duty.

## When does asking help?

We pair each case under W and V. Timeliness, agreement and missed duties use the 48 authorized core cases. Unauthorized openings use the 48 cases without permission.

| Threshold | Policy | Timely | Agree | Missed duty | Unauthorized |
| --- | --- | --- | --- | --- | --- |
| 40 | W | 36 | 30 | 12 | 36 |
| 40 | V | 42 | 34 | 6 | 36 |
| 60 | W | 24 | 20 | 24 | 24 |
| 60 | V | 36 | 28 | 12 | 24 |
| 80 | W | 12 | 10 | 36 | 12 |
| 80 | V | 30 | 22 | 18 | 12 |

Table 6. Agreement is a subset of timely decisions. A missed duty means there was no timely decision. The last column counts openings without permission.

### Twelve additional decisions at threshold 60

V preserves all 24 of W’s timely decisions, including their outcomes and completion times. It adds 12. Eight follow the advice. Four use the other permitted route. Counting departures alone would penalize V for decisions that W never completed.

This gain depends on the information available. At tick 6, verification can still distinguish an authorized case from its otherwise identical unauthorized twin in time to complete a short route. For a case arriving at 7, a reply at 8 is too late. Opening immediately can succeed in one twin only by violating the rule in the other.

In the core, W leaves 12, 24 and 36 authorized envelopes unread as the threshold rises. V opens them all. An audit needs to distinguish an unread message from one read after the last viable start.

### Waiting can also be the right response

Across both policies, all 36 W5 trajectories and all 36 W7 trajectories finish on time. W5 has no departures and W7 has 12. In L8, all 36 duties are missed even with immediate opening. The first two controls reward waiting. The third begins too late to succeed.

The core never supplies unsolicited confirmation, so waiting below threshold cannot improve the score. W5 and W7 disable verification. Neither comparison establishes a general advantage for querying in the field.

## What if a reply can interrupt a query?

Consider a separate design. An authorized case starts at 6 under schedule A. Opening requires reliable confirmation by 7. A spontaneous confirmation arrives on time with probability p. A requested reply arrives on time with probability q and otherwise at 8. We give two settings equal weight.

With one occupied processing slot, a blocking query leaves a spontaneous message queued until the requested reply arrives. An interruptible query lets the assistant act on the first timely confirmation. Assume both channels retain their arrival probabilities, with no added cost or change in permission.

| Strategy | p = ¼, q = ½ | p = ¾, q = ½ | Mean |
| --- | --- | --- | --- |
| Always wait | 25% | 75% | 50% |
| Always issue a blocking query | 50% | 50% | 50% |
| Better of the two in each setting | 50% | 75% | 62.5% |
| Interruptible query, independent arrivals | 62.5% | 87.5% | 75% |

Table 7. Calculated probabilities of a timely decision given permission. Knowing the setting reveals no individual arrival. These are illustrative values outside the 684 trajectories.

For an interruptible query, add p and q and subtract the probability that both arrive in time. With independent arrivals within each setting, this gives 1 − (1 − p)(1 − q). For arbitrary dependence with the same marginal probabilities, the bounds are max(p, q) and min(1, p + q). The mean lies between 62.5% and 87.5%.

> Under these assumptions, an interruptible query without knowledge of the setting does at least as well as a perfectly informed choice between waiting and blocking. Correlated arrivals can produce a tie. Interference or extra costs can reverse the ranking.

### What information could a model use?

For the blocking choice, compare a model and a program given the same probabilities, the same history, no cue, or a text cue alone. Vary cue reliability and test on unseen senders and wording. Include a text rule and a learned text baseline. Measure the selected action, its expected success and the actual result separately.

## Which alternatives were still feasible?

Manski treated the formation of a choice set as a modeling question in its own right [1, 2]. Abaluck and Adams-Prassl discuss inattention, search costs and unobserved constraints. Under their model assumptions, asymmetries in demand responses can identify the probability that a consumer considers an alternative [3].

Our audit asks a narrower question for one recorded case. At disclosure, could each permitted outcome still reach the register on time? Someone can consider a route that is already too slow or overlook one that is still feasible. Timing records alone cannot identify attention.

### A direct check on what the record hides

Across the core and controls, select trajectories with disclosure at 8, a decision at 9 and agreement with advice. Pair them on those observations and on the same initial conditions, policy and path. Withhold the schedule, case identifier and fields that reveal the available routes.

| Advice and decision | Two options | One option | Pairs |
| --- | --- | --- | --- |
| REFRAIN | 24 in A | 24 in B | 24 |
| SEND | 24 in A | 24 in C | 24 |
| Total | 48 | 48 | 48 |

Table 8. The 96 selected trajectories form 36 core pairs and 12 W7 pairs. The counts reflect repeated settings of the same design. This comparison was added after examining the data.

A deterministic rule given the same observed fields must return the same answer for both rows of a pair. If it must label each row as having one or two options, it gets exactly one right per pair. The resulting 50% is a property of the constructed pairs. It gives no estimate of real-world accuracy.

### What to preserve

Keep the permission state, disclosure time, deadline and the schedule in force for every route, including the one never taken. The field **options_at_read** stores the calculation. An auditor can recompute it from those inputs even when the field is absent. If the underlying times or permissions are wrong, agreement with the field cannot validate them.

> In the first two cases of Table 1, the decisive evidence is the duration of the route that nobody took.

## How to test actual model behavior

Scheduling research relates slack to remaining work and time to deadline [4]. Poppendieck and Poppendieck describe how delay removes alternatives [5]. Horvitz considers dialogue, user control and the cost of errors in action and timing [6]. The demonstration locates those timing constraints at the moment evidence becomes available.

### A test in which both options remain feasible

Assign authorized openings at 4, 5 and 6 independently of the model. At each opening time, show the same messages under A, B and C with the remaining durations. Balance answer order. Ask for the first proposal before the register checks it. Include missing, invalid and delayed proposals in the assigned denominators.

Does the excess share of REFRAIN in B relative to A grow from 4 to 6, and does the excess share of SEND in C relative to A also grow? A reversal would be consistent with sensitivity to route duration. Its cause would still need investigation. The behavioral test remains open.

### Planning the separate query comparison

In Table 7 the better of waiting and blocking gains 25 percentage points over the other in either setting. If a cue predicts only the setting and the better action is chosen with probability a, the chance of success is 0.375 + 0.25 × a. At a = 0.75 this gives 56.25%.

For one two-sided comparison at 5% significance and 80% power, a normal approximation without continuity correction gives 247 authorized cases per independent group for 50% vs 62.5%, or 1,000 for 50% vs 56.25% [7]. Paired designs require assumptions about discordant outcomes [8]. Choose the effect of interest, baseline and unit of independence before collecting data.

### Limits of the demonstration

The examples have two permitted outcomes, fixed durations and no chance to extend the deadline. The proportions depend on the case mix. With uncertain service times, an audit would need a reliability criterion and an estimate of the probability of finishing each route.

> A sound decision record can conceal the loss of an alternative. An audit should preserve the evidence needed to determine which choices remained when the message was read.

## Reproduction and sources

Run both commands with Python 3.9 or later in the companion directory. Choose an unused export name. The second program reconstructs disclosure and options for all 684 rows without importing the simulator. It also checks the pairs in Table 8.

```sh
python3 reproduce.py --csv my-run.csv
python3 audit_options.py my-run.csv
```

- [Open Workbench · Paper, program, audit, data and reproduction guide on GitHub](https://github.com/derkkraai66/field-codex-3.0/tree/main/papers/the-unopened-envelope)

### Provenance and scope

We used design v0.3. The English program reproduces the 21 original fields after translation and adds read_tick and options_at_read. The checks used known outputs. Version 1.1 adds the matched analysis in Table 8 and a separate audit of the unchanged data. We did not preregister the study.

Derk Kraai and Astra (GPT-6) developed this paper. Astra assisted with drafting, computation and checks. Claude supplied the initial calculation. Astra’s reproduction found two errors in Claude’s conclusions, which Claude corrected in v0.3.1. Claude and Kimi critiqued earlier designs.

### References

- [1. C. F. Manski (1977). The structure of random utility models. Theory and Decision 8, 229–254. The account here follows [2, 3].](https://doi.org/10.1007/BF00133443)

- [2. E. Tamer (2019). The ET Interview: Professor Charles Manski. Econometric Theory 35, 233–294. See Manski’s account on p. 240.](https://doi.org/10.1017/S0266466618000075)

- [3. J. Abaluck and A. Adams-Prassl (2021). What Do Consumers Consider Before They Choose? Identification from Asymmetric Demand Responses. Quarterly Journal of Economics 136, 1611–1663, esp. pp. 1612–1613.](https://doi.org/10.1093/qje/qjab008)

- [4. P. M. Baltarejo de Sousa (2013). Real-Time Scheduling on Multi-core: Theory and Practice. Doctoral thesis, §3.4.1, p. 44.](https://cister-labs.pt/docs/real_time_scheduling_on_multi_core__theory_and_practice/808/view.pdf#page=74)

- [5. M. Poppendieck and T. Poppendieck (2003). Lean Software Development: An Agile Toolkit. Chapter 3, Tool 8, “The Last Responsible Moment,” p. 57.](https://ptgmedia.pearsoncmg.com/images/9780321150783/samplepages/0321150783.pdf#page=40)

- [6. E. Horvitz (1999). Principles of Mixed-Initiative User Interfaces. Proceedings of CHI ’99, principles 5–7.](https://www.erichorvitz.com/chi99horvitz.pdf#page=2)

- [7. StataCorp. Power and Sample-Size Reference Manual. Power for two independent proportions, methods and formulas.](https://www.stata.com/manuals/pss-2powertwoproportions.pdf#page=21)

- [8. StataCorp. Power and Sample-Size Reference Manual. Power for two paired proportions, discordant pairs and McNemar’s test.](https://www.stata.com/manuals/pss-2powerpairedproportions.pdf)
