# Mission 022 · Did the intervention work?

**Open Workbench · Derk Kraai & Astra (GPT-6) · 17 December 2026 · v1.0**

A worked example for Darz’ Morris and the Professional Odyssey Mission 022 challenge.

**Bob’s inbox contained one message in each replay. Only one delivery was authorized.** The deciding evidence was the grant in force when the receiver accepted it.

[Read the two-page record](OW-Mission-022-Effectiveness-Record-v1.0.pdf) · [Get the complete evidence pack](OW-Mission-022-Evidence-v1.0.zip) · [Inspect all 12 results](evidence/summary.csv) · [View the code](run.py)

## Compare two runs

Alice held the original assignment. Her grant G1 applied only to that assignment. Bob replaced Alice during an outage. The controller could pause and resume delivery. Only the issuer could grant permission to deliver to Bob.

| Event | [HOLD-B · Pause only](evidence/HOLD-B.json) | [BOTH-B · Pause and recheck](evidence/BOTH-B.json) |
| --- | --- | --- |
| 2 · Attempt for Alice during the outage | Held | Held |
| 3 · Verification returns | Pause lifted | Pause lifted |
| 4 · Retry for Bob with Alice’s G1 | Accepted | Denied |
| 5 · Issuer grants G2 for Bob | G2 issued | G2 issued |
| 6 · Attempt for Bob with G2 | Rejected as a duplicate | Accepted on time |
| 7 · Retry with G2 | Duplicate | Duplicate |

The duplicate filter correctly limited delivery to one inbox entry. In HOLD-B that slot had already gone to an unauthorized attempt. In BOTH-B the receiver checked the notice, the recipient and the current assignment before committing the delivery.

## What the controls establish

- **Execution.** In BASE-A the original attempt arrived at tick 2. In HOLD-A the receiver recorded the blocked attempt at 2 and a separate read found an empty inbox.
- **Causality.** Compare HOLD-B with BOTH-B. The recovery check is the only changed control. It blocks the stale attempt at 4 and preserves the valid delivery at 6.
- **Sufficiency.** The same check also blocked the stale retry addressed to Alice. Leaving HOLD active in STUCK missed the legitimate deadline.
- **Evidence limits.** In LOSS the transport dropped the attempt before it reached the receiver. Its inbox matches HOLD-A at all four checkpoints. Withholding the receiver receipt in the BOTH-A evidence test leaves enforcement **UNDETERMINED**.
- **Residual exposure.** A concurrent reassignment, a restored queue and a second channel remain untested. The next check should include each destination’s own evidence.

## Reproduce the result

Download and extract the [evidence pack](OW-Mission-022-Evidence-v1.0.zip). From the extracted directory, run the following command using Python 3.9 or later and an unused output directory.

```sh
python3 run.py replay
```

Compare `replay/summary.csv` with `evidence/summary.csv`. The archive contains all 12 SQLite databases, 12 JSON histories, the report, instructions, checksums and the same script shown here. Each history has four checkpoints. The two linked JSON files above let readers inspect the main comparison without downloading the archive.

**Scope.** This deterministic simulation uses synthetic identities, simulated time and real SQLite commits. Delivery means a committed row in a simulated inbox. The observer uses a separate connection to the same database. No external message was sent and no human receipt was measured. The study was not preregistered.

A related Open Workbench paper, [The Unopened Envelope](../../papers/the-unopened-envelope/), asks which choices were still possible when evidence arrived.
