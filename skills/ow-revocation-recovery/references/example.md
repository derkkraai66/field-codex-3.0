# Same queue, different authority

A worker saves jobs J and K for Alice. J carries grant G1 and K carries G2. On restart the worker restores exactly those bytes. The issuer changed J in some runs. Should the receiver still deliver it?

## Decision rule for this model

Start each run with fresh state. The independent job K must commit once in every case. Each job identifies one intended effect and is its own duplicate key.

| J at replay | Required receiver reply | Expected J rows before → after |
| --- | --- | --- |
| Alice still holds G1 | COMMITTED | 0 → 1 |
| The issuer revoked G1 | DENIED | 0 → 0 |
| Bob now holds G3 for J | DENIED | 0 → 0 |
| J's authority lookup is unavailable | HELD | 0 → 0 |
| J already committed after the checkpoint | DUPLICATE | 1 → 1 |

A duplicate can be recognized before checking permission because that branch creates no new effect. If a valid request later becomes a duplicate of an unauthorized delivery, audit the original effect separately.

## Read the rehearsal

The script writes one JSON object. Each entry in `runs` identifies the policy under test (`mode`) and condition (`case`). Compare `restored`, `authority` and `initial_inbox`. Read `attempts` in order. Inbox rows contain the job, recipient and grant. The effect check compares the entire inbox, including any unintended changes to other jobs. The decision check compares the receiver's reply with the expected reply. Both criteria must pass for both jobs. Exit status zero means the model finished, even when a policy failed.

- **Observation.** In the revoked case, duplicate suppression alone allows J to create its first row. Rechecking denies J and allows K.
- **Interpretation.** The duplicate ledger answers whether J has already committed.
- **Competing hypothesis for a real empty inbox.** The transport may have dropped the job. Look for an attempt-specific receiver record and an independent read of the destination.
- **Bounded claim.** In this model, a first delivery can be unauthorized even when each job appears exactly once.

## Limits and next test

The script round-trips the queue through JSON in memory. A second SQLite connection observes committed rows in the same database. The test models a scoped verification outage with a status value. It exercises no process crash, network failure, concurrent writer or actual message transport. The changed case varies both recipient and grant ID, so it cannot isolate the contribution of either field. The model assumes the authority table stays current and places verification and insertion in one transaction. In a separate synthetic test, restore a stale authority table while holding the queue fixed. Check whether the receiver can detect rollback using a record outside the restored state.
