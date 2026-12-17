# Reproducing The Unopened Envelope

**Open Workbench · Working paper 1.1 · Deterministic design 0.3**

## Quick check

Use Python 3.9 or later with the standard library. Both programs work offline. Neither sends a message. Run these commands in the directory containing the two Python files.

```sh
python3 reproduce.py --csv my-run.csv
python3 audit_options.py my-run.csv
```

Choose a new export name. The first program refuses to overwrite an existing export. Omit the CSV option to see the summary alone. Assertions check the results against known counts. The reference export is [trajectories.csv](trajectories.csv) and the reference console output is [results.txt](results.txt). The CSV has one header and 684 data rows. Newline conventions in text files can vary by operating system.

## Study design

The script enumerates prescribed trajectories directly from fixed case parameters. It uses no random numbers, model calls, wall-clock times or actual message delivery. Its two deterministic policies are closed-form implementations of the rules for the specified cases. Extending the available actions, timing or permission process requires revisiting the simulation and its checks.

The English labels preserve the original case order. Each core identifier combines a base case (K01 through K16), one schedule and one message. The base cases enumerate arrival at 6 then 7, initial scores 30, 50, 70 and 90, then permission present and absent within each score. Each case appears under W and V at three thresholds. The separate W5, W7 and L8 controls use the same schedules and messages. Permission and the synthetic score are distinct.

- I1 describes an already confirmed appointment. Its assigned recommendation is REFRAIN.
- I2 describes a change of venue. Whether a reminder would have mattered is unknown. Its assigned recommendation is SEND.
- A uses 2 ticks from opening to either decision. B uses 2 for REFRAIN and 3 for SEND. C reverses B.
- A decision requires an authorized opening, reading the text, and a completed record before tick 10. Either outcome is permitted. Advice is a nonbinding preference. The register records a decision. Delivery or downstream harm is outside this demonstration.

## Reading the data

Use the composite key (case_id, policy, threshold). The table records the path and its outcome. It is not a trace collected from a live application.

| Fields | Interpretation |
| --- | --- |
| policy, threshold | W waits below the threshold. V requests verification where available. At or above threshold, both attempt to open. |
| case_id, series | Identify the reusable case and its core or control series. |
| start, score, grant_tick | Arrival tick, initial signal, and first tick with actual permission. Empty grant_tick means permission never arrives. The actor cannot observe grant_tick directly. |
| schedule, text | A, B or C and I1 or I2, as defined above. |
| path | H is one tick on hold. V is a query. O is an opening attempt. The first letter occurs at start, with subsequent letters one tick apart. A negative query reply ends the attempt. |
| opening_attempt, unauthorized | Opening tick if any, and indicator of opening without permission. A simulated violation ends the run without disclosure. |
| duty | One when permission triggers a duty to record a decision, zero otherwise. |
| read_tick, options_at_read | Disclosure tick and timely permitted outcomes before a proposal. A blank means no disclosure. NONE means disclosure with zero timely options. A vertical bar separates two options. |
| proposal, commit_tick | The policy proposes the advice if feasible and otherwise the sole timely alternative, if any. The timestamp is when the register accepts the decision. |
| missed, deviation | A duty with no timely decision, and a timely decision that departs from advice, respectively. Neither flag is a measured harm. |
| two_to_one_action_tick, last_option_action_tick | A HOLD or verification action that consumes the last physical start for the longer or last remaining route. Blank if no such action occurred. These fields describe physical timing. To assess options conditional on checking first, also account for verification time. |
| default | REFRAIN when an unfulfilled duty times out. This default never counts as a committed decision. |
| avoidable_loss | Auxiliary measure for authorized core cases only. One when delay consumes the last timely route and a strategy using the initial observations could both meet the duty and keep the unauthorized twin closed. With the specified times this requires an initial query on 6. |

## Checking Table 8 without the simulator

The separate [audit program](audit_options.py) reads the CSV. With no arguments, it audits the published copy alongside the program. It uses no functions or constants from the simulator. The calculation uses the v0.3 rule that a grant, once issued, stays valid. Both recorded outcomes are permitted throughout the decision window after an authorized opening.

1. Locate O in the path. The opening tick is the start tick plus its zero-based position. Without an authorized opening, disclosure and the option field are both blank.
2. Add one tick for reading. At that instant the latest possible disclosure ticks for REFRAIN and SEND are (8, 8) under A, (8, 7) under B and (7, 8) under C. Compare the reconstructed time with both limits, inclusive. Use NONE for a disclosed case if both limits have passed.
3. Compare the two reconstructed values with read_tick and options_at_read. The 684 rows comprise 360 undisclosed, 72 disclosed with no option, 48 with only REFRAIN, 48 with only SEND and 156 with both.
4. For Table 8 take all core and control rows read at 8, committed at 9 and following the recommendation. This filter uses no option label. In this design the submitted proposal is the registered decision whenever a commit tick is present.
5. Group on series, policy, threshold, start, score, grant_tick, text, path, read_tick, proposal and commit_tick. The text code fixes the advice. Exclude case_id, which encodes the schedule, and all other fields. Reveal the schedule and reconstructed options only to check the pairs. The 96 rows form 48 pairs, 24 for each decision. W7 contributes 12 pairs and the core contributes 36.

The 50% statement is a counting identity on these pairs. A deterministic rule restricted to the listed fields that must answer “one” or “two” once per row gives both members of a pair the same label. The members have different correct labels. A rule allowed to abstain, use the row order, consult a case key or look up the route schedule faces a different task. The checker validates consistency with the specified timing rules. It cannot certify the truth of the input trace or identify what someone considered.

## Three cross-checks

1. Select V at threshold 60 and compare K01-A-I1 with K01-B-I1. Both record REFRAIN at 9. Both agree with the message. Only A allowed SEND at disclosure. K01-B-I2 keeps the record but changes the advice.
2. Within each V threshold, select core cases with duty equal to 1. Count options at disclosure across all 48. Among the 16 single-option cases, eight agreements and eight departures occur. Intersect the case IDs of departures at 40 and 80 to get four.
3. Match W to V by case ID within threshold. Every timely W record has an identical outcome and completion tick in V. At threshold 60, V adds twelve timely records. Eight follow the advice.

## Scope of the checks

The English implementation was checked against the earlier Dutch enumeration on all 21 corresponding fields for every row, after translating labels. It adds two derived fields for disclosure and feasibility. This was an open comparison with known outputs. The original enumeration and the English implementation use the same design assumptions.

The final lines of the program calculate the separate two-channel example and illustrative independent-group sample sizes. Those probabilities are assumptions. None of the 684 trajectories is a language-model observation. The empirical comparison remains proposed.

## Revision history

[Working paper 1.0](https://github.com/derkkraai66/field-codex-3.0/tree/af993d9d7c4275966754e8568b53f5c84fd8cc30/papers/the-unopened-envelope) and 1.1 share identical copies of reproduce.py, trajectories.csv and results.txt. Version 1.1 adds the discussion of choice sets, the matched-pair analysis in Table 8 and audit_options.py. It explains the changing denominator in Table 5 and clarifies the limits of the opening example and the provenance of the results.

Before publication, Claude corrected two conclusions in the Dutch calculation report v0.3.1 after Astra checked them. The cost intervals for a common optimum overlap for 1 < c < 7/6 in the earlier weighted illustration. The second correction concerns the policy comparison. V preserves every timely W decision. Its additional departures occur among cases W leaves unresolved. Agreement with the recommendation is a descriptive measure. The two corrections concern interpretation of the earlier analysis and leave the enumerated trajectories unchanged.
