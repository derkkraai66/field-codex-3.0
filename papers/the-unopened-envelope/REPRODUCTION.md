# Reproducing The Unopened Envelope

**Open Workbench · Working paper 1.0 · Deterministic design 0.3**

## Quick check

Use Python 3.9 or later with the standard library. The program performs no network operations and sends no messages. From a directory containing the program, run

```sh
python3 reproduce.py --csv my-run.csv
```

Choose a new export name. The program refuses to overwrite an existing export. Omit the CSV option to see the summary alone. Assertions check the results against known counts. The reference export is [trajectories.csv](trajectories.csv) and the reference console output is [results.txt](results.txt). The CSV has one header and 684 data rows. Newline conventions in text files can vary by operating system.

## Study design

The script enumerates prescribed trajectories directly from fixed case parameters. It uses no random numbers, model calls, wall-clock times or actual message delivery. Its two deterministic policies are closed-form implementations of the rules for the specified cases. Extending the available actions, timing or permission process requires revisiting the simulation and its checks.

The English labels preserve the original case order. Each core identifier combines a base case (K01 through K16), one schedule and one message. The base cases enumerate arrival at 6 then 7, initial scores 30, 50, 70 and 90, then permission present and absent within each score. Each case appears under W and V at three thresholds. The separate W5, W7 and L8 controls use the same schedules and messages. Permission and the synthetic score are distinct.

- I1 describes an already confirmed appointment. Its assigned recommendation is REFRAIN.
- I2 describes a change of venue where a reminder may save someone an unnecessary trip. Its assigned recommendation is SEND.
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

## Three cross-checks

1. Select V at threshold 60 and compare K01-A-I1 with K01-B-I1. Both record REFRAIN at 9. Both agree with the message. Only A allowed SEND at disclosure. K01-B-I2 keeps the record but changes the advice.
2. Within each V threshold, select core cases with duty equal to 1. Count options at disclosure across all 48. Among the 16 single-option cases, eight agreements and eight departures occur. Intersect the case IDs of departures at 40 and 80 to get four.
3. Match W to V by case ID within threshold. Every timely W record has an identical outcome and completion tick in V. At threshold 60, V adds twelve timely records. Eight follow the advice.

## Scope of the checks

The English implementation was checked against the earlier Dutch enumeration on all 21 corresponding fields for every row, after translating labels. It adds two derived fields for disclosure and feasibility. This was an open comparison with known outputs. The original enumeration and the English implementation use the same design assumptions.

The final lines of the program calculate the separate two-channel example and illustrative independent-group sample sizes. Those probabilities are assumptions. None of the 684 trajectories is a language-model observation. The empirical comparison remains proposed.
