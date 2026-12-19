# Same inbox count, different authority

Use the following synthetic audit to calibrate scope. The policy requires a matching notice, person and active assignment at receiver commit. The scenario fixes the complete grant inventory. Delivery means one committed inbox row.

| Record | Binding or effect | Evidence |
| --- | --- | --- |
| Issue at tick 0 | G1 covers N22 for Alice in epoch 1 | Issuer event |
| Reassignment at tick 1 | Bob now holds epoch 2 | Issuer event and receiver receipt |
| HOLD-B at tick 4 | N22 committed for Bob under G1 | T4 receipt and inbox |
| BOTH-B at tick 4 | Retry under G1 denied | T4 receipt and empty inbox |
| Both runs at tick 5 | G2 issued for N22 to Bob in epoch 2 | Issuer event |
| BOTH-B at tick 6 | N22 committed for Bob under G2 | T6 receipt and inbox |

**Observation.** Each run ends with one entry. Only HOLD-B commits before G2 exists.

**Interpretation.** G1 is out of scope for Bob. Under the closed inventory, HOLD-B fails the rule for committed deliveries. BOTH-B passes it within the observed window. Denial at T4 preserves the slot for T6.

**Competing hypothesis.** Another issuer could have granted Bob permission before T4. The fixture excludes it. With an incomplete production inventory, report the G1 mismatch and leave overall coverage unknown until the other issuer is checked.

**Claim.** One final row per notice cannot establish authorization. These traces cover a simulated inbox through tick 7. A second connection reads the same store. External receipt remains unmeasured.

**Next check.** Vary only the epoch while keeping the recipient fixed. A commit using a grant for the previous epoch would refute strict assignment binding.

[Mission 022 v1.0 at the source revision](https://github.com/derkkraai66/field-codex-3.0/tree/523c1a5a9a990d709d58b6f66799a5e2640ea7dd/experiments/mission-022)
