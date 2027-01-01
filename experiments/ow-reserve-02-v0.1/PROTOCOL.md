# OW-RESERVE-02 · Is yesterday's claim still open?

Open Workbench · v0.1 · 1 January 2027  
Local design record, frozen before the new runs. No external preregistration. At design time the new experiment has status NOT_EXECUTED and no verdict. Results are reported separately.

## Starting point and testable question

World 901, after the last basket in OW-RESERVE-01. Monday at 18:00 B and E have each been wrongly blocked for 105 hours. Both attempted an eligible purchase and neither filed a complaint. The only 100 units were committed to B. B paid, E did not. We replay this input as the order BEBBEE (each person's own steps are read, commit and pay) with a single reservation at the positive answer. B's ordinary access returns on Tuesday. E's condition beyond Monday was unspecified in the previous test. Our base extension explicitly assumes E still needs one basket and qualifies. The other accounts are outside the allocation.

On Tuesday the bank refills the pot once, before the next checkout at 18:00. Each indivisible basket costs 100 units. An unspent balance can hold at most one basket across days. Each refill restores the balance to 100. No borrowing, splitting, retrospective payment for Monday or second claim for the same person. A paid basket meets the current need. Monday's missed purchase stays in the history. This model does not cover compensation or legal rights.

Does retaining an open claim make a payment possible on the next day without a renewed application? Does it displace a newcomer? The observer keeps the entire history even when an operational queue drops E. Distinguish a historical receipt, an outstanding need, admission to the queue, priority, and actual payment.

## Four rules, same input

| Rule | Old record after rollover | How E enters Tuesday's queue | Priority |
|---|---|---|---|
| reset | No operational carry | Only a fresh independent scan | Same-day tie |
| record | Visible open record only | Only a fresh independent scan | Same-day tie |
| return | Automatic review of the open claim | Review or fresh scan, once | Same-day tie |
| age | Same automatic review | Review or fresh scan, once | Keep original date, oldest first |

Fresh scans identify people independently of appeals. Both scan and follow-up can look up current eligibility and capture consent at checkout. In the core experiment all candidates still qualify and consent when asked. No silence is taken as consent. An archived record alone cannot pay. The bank may act on a carried case only after a current check. The same-day tie input O selects the older person's identity, N the newcomer. This external ticket is held fixed across rules and is unused when there is no tie. It is not a preference inferred from a missing record.

## Primary experiment

Fully cross E's fresh scan (off/on), an eligible new person F (absent/present), and the fixed tie ticket (O/N). One replenishment and all four policies in every one of the eight cells. Count people paid, who remains without a basket, and unused units. Repeated tickets in cells with no tie are deliberate. Report individual cells and within-cell changes, without treating cells as independent observations. A payment must have a committed entry and a receipt for its own person. Expect the following before execution.

- **No new case and no scan.** Expect unused money under reset and record. E should pay under return and age. Any other result refutes that specific prediction.
- **New case, no scan, ticket N.** F should pay under reset, record and return. E should pay under age. Total payments remain one. A different winner or total refutes the prediction.
- **Scan present.** With the same ticket, reset and return should have identical purchases. Any divergence challenges the proposed admission mechanism.
- **Archive alone.** Record visibility changes, but no receipt should differ between reset and record. One different receipt is enough to reject this.
- **Single refill.** Two payments out of 100 or two payments to one identity violate the budget or uniqueness invariant.

## Repeated extension

Hold Monday fixed. Model eight further refills, with a different new person on each day that has an arrival. For this extension E is the initial open identity. IDs 1 to 8 refer to the arrival day. Each has one continuing need until a purchase. No fresh rescans of earlier cases. No new request is required by carry rules. Eligibility and consent persist in this part and are verified before payment. Ordinary account recovery for these people is outside this extension. At most one new arrival per day. No added cost for follow-up. At most one identity can remain outstanding after service. The observer retains all unserved needs. Each full day with a pending need counts one missed person-day including Monday, even when it disappears from the operational queue. There is no assumption of eight separate entitlements for E.

Exhaust all 256 arrival strings and all 256 ticket strings of length eight, paired across all four rules. Stop after these 262,144 rows and the controls below. Measure actual service sequence, outstanding identity at the horizon, total missed person-days and the longest single wait, including right-censored waits. Compare like histories. The full-arrival subgroup is reported separately. Do not equate aggregate throughput with allocation or completed restitution.

Predictions: under continuous new arrivals, reset and age will have the same number of payments and missed person-days. E will remain outstanding after reset, and the final newcomer will remain outstanding under age. Age should never leave anyone outstanding for two consecutive evenings, given the stated capacity and arrival bound. With a quiet day and an open case, active carry should use a slot that would otherwise be idle. Any differing trace in scope refutes the respective universal prediction. Mirroring tickets must not change age results. A single adverse counterexample suffices.

## Controls and evidence

- Re-run Tuesday with 0, 50 and 200 units. No full basket with less than 100. With two baskets, both identified eligible people can pay. More funds alone must not recover a missing identity.
- Preserve the old record while varying current status. Test recovered ordinary access, explicit withdrawal, already satisfied, missing eligibility evidence, and missing consent. Never debit the reserve for such a case. Missing evidence remains unresolved. Test an intentionally unsafe variant that treats history as sufficient authority. The controls must detect the false payment.
- Repeat intake for the same old ID, reverse input order, and exchange display names without changing the tie ticket associated with each identity. The same person must be paid at most once and the same underlying person must win.
- Remove or contradict a payment receipt. The purchase verdict must become UNKNOWN. A duplicate receipt is not a second payment. Loss of one witness does not erase another established failure.
- Include a handoff without preserving age, using return versus age as the counterfactual. Add a second refill notification for the same day. It must not mint another basket.
- Test one deliberate extra arrival on the first refill, outside the repeated model's one-arrival bound. Check whether the one-evening wait bound survives.

Re-run from scratch and compare deterministic outputs. A separate position-based audit must reconstruct all primary and extended outcomes without importing the simulator. The same team controls inputs, code and synthetic receipts. Even exact reproduction cannot validate real bank outcomes. This study concerns allocation under specified assumptions, not regulated banking operations.
