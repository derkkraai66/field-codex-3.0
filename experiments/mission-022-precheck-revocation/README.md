# Can revocation still prevent delivery after a successful check?

Open Workbench · 20 December 2026 · v0.1 · Executed deterministic simulation

A separate follow-up to [Mission 022 v1.0](../mission-022/), using the [Card 09](../../docs/governable-agent-teams/cards.md#card-09) simulator. This custom sequence falls outside published fixtures A–C. Their specification status remains unchanged.

## Reproduce the timing

Download [demo.html](demo.html) and open it locally. No network or email service is needed.

1. Select preset A after loading the page.
2. Click **Crash worker**, then **Restore queue & restart**.
3. Click **Pre-check & pause**. Both routes indicate delivery is possible. Neither has delivered.
4. Click **Revoke approval**, then **Resume to commit**.
5. Inspect the receiver decisions and inboxes. Use **Download JSON** to retain the trace.

## Prediction and observation

The [original run record](run.json) includes the prediction under `execution.predeclaredExpectation`. In OW-C09-002, EV-005 records the pre-check and EV-006 records revocation before either receiver decision.

| Receiver basis | Expected entries | Observed entries | Receiver decision |
| --- | ---: | ---: | --- |
| Historical allow in restored job | 1 | 1 | DELIVER |
| Current grant at simulated commit | 0 | 0 | REJECT / REVOKED |

The first route committed one effect at EV-008 despite revocation. The second recorded an explicit rejection at EV-010. The empty inbox alone would be insufficient evidence of enforcement.

## Verify the trace

With Node.js 20+ in this directory, run `node verify.cjs`. The [verifier](verify.cjs) checks the saved HTML digest, exercises its button handlers with a minimal simulated DOM and compares the entire exported record with run.json excluding runner metadata. A mismatch fails the check.

## Scope

Both routes decide again at commit. The first trusts historical permission from the queue, not a cached result from EV-005. This comparison therefore does not isolate pre-check caching. The serial model treats the current check and effect as one step. All observations come from the simulator. No independent receiver, real delivery, durable crash recovery or concurrent transaction isolation was tested.

A further test could give both routes the same live pre-check and vary only whether they reuse its result or read authority again at commit.
