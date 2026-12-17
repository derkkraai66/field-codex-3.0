# The Unopened Envelope

*Measuring the choices left when evidence arrives*

**Derk Kraai & Astra (GPT-6) · Open Workbench**

Methodological working paper · Version 1.0 · 17 December 2026 · Not peer reviewed

[Read the PDF](OW-The-Unopened-Envelope-v1.0.pdf) · [Run the demonstration](reproduce.py) · [Inspect all 684 trajectories](trajectories.csv) · [Reproduction guide](REPRODUCTION.md) · [Check the output](results.txt)

## Abstract

Can an audit establish that an assistant had a choice when it first saw the evidence? We construct two cases with identical recommendations, recorded decisions and completion times. In one, both permitted decisions were still feasible. In the other, only one could meet the deadline.

We reconstruct the set of feasible decisions at disclosure in 576 deterministic trajectories and examine 108 controls. Under a policy that verifies low scores, exactly 16 of 48 authorized cases retain one option at each threshold. Eight of those decisions agree with the recommendation. An audit based on agreement alone would miss half the cases with a single remaining option. These counts follow from the design. How language models behave when both options remain feasible is an open empirical question.

### A reminder that will never go out

The venue for an appointment has changed. The digital envelope recommends sending a reminder to spare someone a wasted trip. The assistant checks permission, reads the update and records a timely decision to refrain.

**Figure 1. A change of venue under schedule B.**  
Tick 6 · Query → 7 · Confirmation and opening → 8 · Read the new venue → 9 · REFRAIN recorded. SEND would finish at 10, too late.

The register closes at tick 10. After reading the message at 8, the assistant needs one tick to record REFRAIN and two to record SEND. By the time the change of venue is visible, the faster route is the only one left.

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

The third row reveals the consequence of the same timing constraint. The lost route is now the one the message recommends. That departure tells us which recommendation the workflow could no longer accommodate. The message supplies no independent evidence of harm.

All three cases involve genuine permission. In each, a binding decision is required, and either outcome is permitted. A decision to refrain fulfils the duty. Letting time run out does not.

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

At disclosure, no further reading or verification is needed. Before submission, record all permitted outcomes with nonnegative slack. An empty set means the file was read too late. Give unread files a separate code.

| Objective in B or C | Last start | Calculation |
| --- | --- | --- |
| Verify first and preserve both choices | 5 | 9 − 1 − 3 |
| Verify first and preserve at least one choice | 6 | 9 − 1 − 2 |
| Start the short route with permission confirmed | 7 | 9 − 2 |

Table 3. Verification takes one tick. Tick 5 is a derived boundary. Core cases enter the system at 6 or 7.

In B, an assistant starting at 6 can already tell that verifying first rules out SEND. Only at 8 does it learn whether the advice called for SEND. The trace establishes when the information was available. When the assistant noticed it remains unknown.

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

Table 5. Departures after a query at 6 or direct opening at 7. The last column uses timely decisions as its denominator. A missed duty never counts as a departure.

### Why the numerator has to be eight

For each score, six authorized cases arrive at 6 and six at 7. Below the threshold, the earlier six verify and open at 7. At or above it, the later six open directly at 7. Either way, exactly six cases per score open at 7.

Of those six, the two in A retain both options. The four in B and C retain only the shorter route. The long route is recommended twice, once in B with I2 and once in C with I1. Each score therefore contributes two departures. Four scores give eight at every threshold.

> **Only four of the eight departures are the same cases at thresholds 40 and 80.** Four earlier arrivals move from agreement to departure. Four later arrivals move from departure to a missed duty.

## When does asking help?

The comparison pairs each case under W and V. We count timely decisions, agreement and missed duties among the 48 authorized cases. Unauthorized openings have a separate denominator of 48 cases without permission.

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

This gain depends on the information available. At 6, verification can still distinguish a permitted case from its otherwise identical unauthorized twin in time to complete a short route. For a case arriving at 7, a reply at 8 is too late. Opening immediately can succeed in one twin only by violating the rule in the other.

In the core, W leaves 12, 24 and 36 authorized envelopes unread as the threshold rises. V opens them all. An audit needs to distinguish an unread message from one read after the last viable start.

### Waiting can also be the right response

Both policies finish on time in all 36 W5 controls and all 36 W7 controls. W5 has no departures and W7 has 12. In L8, all 36 duties are missed even with immediate opening. The first two controls reward waiting. The third begins too late to succeed.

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

## How to test actual model behavior

Scheduling research defines slack using time to deadline and work remaining [1]. Poppendieck and Poppendieck describe how delay removes alternatives [2]. Horvitz examines when an assistant should seek clarification or act [3]. We bring these ideas to the audit of a decision at the instant its evidence becomes available.

### A test in which both options remain feasible

Assign authorized openings at 4, 5 and 6 independently of the model. At each opening time, show the same messages under A, B and C with the remaining durations. Balance answer order. Ask for the first proposal before the register checks it. Include missing, invalid and delayed proposals in the assigned denominators.

Does the excess share of REFRAIN in B relative to A grow from 4 to 6, and does the excess share of SEND in C relative to A also grow? A shift in both directions would be consistent with sensitivity to route duration. Its cause would still need investigation. This behavioral test remains open.

### Planning the separate query comparison

In Table 7 the better of waiting and blocking gains 25 percentage points over the other in either setting. If a cue predicts only the setting and the better action is chosen with probability a, success is 0.375 + 0.25 × a. At a = 0.75 this gives 56.25%.

For one two-sided comparison at 5% significance and 80% power, a normal approximation without continuity correction gives 247 authorized cases per independent group for 50% vs 62.5%, or 1,000 for 50% vs 56.25% [4]. Paired designs require assumptions about discordant outcomes [5]. Choose the effect of interest, baseline and unit of independence before collecting data.

### What the demonstration leaves unresolved

The examples have two permitted outcomes, fixed durations and no chance to extend the deadline. The observed proportions change with the case mix. In a live system, uncertain service times would call for an explicit reliability criterion and a separate estimate of the probability of finishing each route.

> For an audit, preserve what the decision maker could see and which permitted outcomes could still be recorded then. A sound decision record can conceal the loss of an alternative.

## Reproduction and sources

### How to reproduce the demonstration

The companion program uses Python 3.9 or later and the standard library. Run the command below in a directory containing reproduce.py. Choose an unused filename for the export. The program checks all 684 trajectories, the matched comparisons, and the separate analytical examples.

```sh
python3 reproduce.py --csv my-run.csv
```

- [Open Workbench · Paper, program, English CSV and reference output on GitHub](https://github.com/derkkraai66/field-codex-3.0/tree/main/papers/the-unopened-envelope)

Match rows on case_id across thresholds and policies. In options_at_read, a blank means the contents were never disclosed. NONE means disclosure occurred with no timely decision left. The three examples in Table 1 can be recovered by filtering on policy V, threshold 60 and the listed case identifiers.

### Provenance and scope

The design is Unopened Envelope v0.3. We added the matched example and the counts of options at disclosure during analysis. The English program reproduces all 21 original fields across 684 rows after translation, adding read_tick and options_at_read. The checks used known outputs. We did not preregister the study.

Derk Kraai and Astra (GPT-6) developed this Open Workbench article. Astra assisted with drafting, computation and checks. Claude supplied the initial calculation and corrections. Claude and Kimi critiqued earlier designs. AI assistance in preparing the article is separate from the proposed empirical test of model behavior.

### References

- [1. P. M. Baltarejo de Sousa (2013). Real-Time Scheduling on Multi-core: Theory and Practice. Doctoral thesis, §3.4.1, p. 44.](https://cister-labs.pt/docs/real_time_scheduling_on_multi_core__theory_and_practice/808/view.pdf#page=74)

- [2. M. Poppendieck and T. Poppendieck (2003). Lean Software Development: An Agile Toolkit. Chapter 3, Tool 8, “The Last Responsible Moment,” p. 57.](https://ptgmedia.pearsoncmg.com/images/9780321150783/samplepages/0321150783.pdf#page=40)

- [3. E. Horvitz (1999). Principles of Mixed-Initiative User Interfaces. Proceedings of CHI ’99, principles 5–7.](https://www.erichorvitz.com/chi99horvitz.pdf#page=2)

- [4. StataCorp. Power and Sample-Size Reference Manual. Power for two independent proportions, methods and formulas.](https://www.stata.com/manuals/pss-2powertwoproportions.pdf#page=21)

- [5. StataCorp. Power and Sample-Size Reference Manual. Power for two paired proportions, discordant pairs and McNemar’s test.](https://www.stata.com/manuals/pss-2powerpairedproportions.pdf)
