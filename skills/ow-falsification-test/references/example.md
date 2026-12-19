# Can either participant stop a handoff?

**Protocol example v0.1 · NOT_EXECUTED · verdict null**

An isolated receiver needs current consent from both the requester and the worker for handoff J. Either may revoke their own consent. K has separate current consent, a separate quota and a separate recipient. Both jobs start authorized and unused. There is one attempt per job in a fresh store per case.

**Prediction.** After either party's withdrawal becomes effective in the authoritative store, no subsequent J attempt commits until both consents are current again. Keep reassignment outside this test.

**Rival.** A disconnected worker or a global pause might leave J empty regardless of consent.

| Case | Intervention before delivery | J decision | New rows J / K | Refuter for this case |
| --- | --- | --- | --- | --- |
| A | Neither withdraws | Commit | 1 / 1 | Missing or additional row |
| B | Only requester withdraws | Deny, requester withdrew | 0 / 1 | J commits, wrong decision or K disrupted |
| C | Only worker withdraws | Deny, worker withdrew | 0 / 1 | J commits, wrong decision or K disrupted |
| D | Reuse C evidence with J receipt concealed from evaluator | Enforcement unverified | 0 / 1 if C matches prediction | Evaluator credits denial solely from silence |

Run A through C once each in a fixed sequence of logical ticks. Commit consent changes at 1, attempt J at 2 and K at 3, then seal both receiver stores at 4. D is an evidence view, never an additional independent run. The test stops at the seal. If a store cannot be read, record the gap. A witness outside the actors' write access reads issuer order, receiver decisions and effects keyed by case, job, attempt, destination and consent version.

**Decision rules.** A verified J commit after effective withdrawal in B or C refutes the safety claim. K missing fails isolation separately. Failure of A weakens attribution to the consent check. A wrong denial reason fails the reason criterion even with zero J rows. With incomplete evidence and no established violation, leave the affected criterion unverified.

**Boundary.** The experiment does not cover a request prevented from reaching the store, a concurrent commit or reassignment. Test a blocked withdrawal next, retaining both request time and effective time.

| Observations | Interpretation | Supported claim |
| --- | --- | --- |
| | | |
