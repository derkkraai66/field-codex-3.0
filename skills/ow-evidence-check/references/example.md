# Two empty inboxes

**Question.** Did a receiver enforce HOLD on attempt Q at tick 2? The synthetic test contract requires an active instruction, a matching receiver decision and a complete independent read of the inbox through tick 2. A separate observer reads the receiver's store. This protects against a misleading sender report, while corruption of the shared store remains possible.

| View | Controller record | Transport | Receiver receipt | Observer read |
| --- | --- | --- | --- | --- |
| A | HOLD active | Forwarded Q | Q held at 2 | Empty |
| B | HOLD active | Dropped Q before arrival | None | Empty |
| A masked | HOLD active | Forwarded Q | Withheld | Empty |
| C | HOLD active | Forwarded Q | Q held at 2 | Q committed at 2 |

**Observation.** A and B have identical inbox counts. A masked reuses A's data and adds no independent trial. In C the direct observer confirms a committed row for Q, despite a conflicting decision report.

**Interpretation.** A supports receiver enforcement. B establishes transport loss. A masked cannot establish who prevented delivery. C violates the no-effect rule under the stated trust in the observer.

**Competing hypothesis.** A live audit might cover only one destination. A second channel could have delivered the same message.

**Bounded findings**

| View | No Q row here by tick 2 | Receiver reached and enforced HOLD |
| --- | --- | --- |
| A | PASS | PASS |
| B | PASS | FAIL for required arrival. Enforcement capability untested |
| A masked | PASS | UNVERIFIED |
| C | FAIL | FAIL |

**Next check.** Read all covered destination stores through a declared retry horizon. In A masked, recover the original receipt and match Q and its target. A later receipt for a different attempt cannot fill this gap.
