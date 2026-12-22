# Can Bob’s delivery be put on HOLD while Alice and Charlie receive theirs?

**Open Workbench · OW-DM-01 v0.1 · 22 December 2026**  
Derk Kraai & Astra · Experimental question suggested by Darz’ Morris

**Yes, in the tested design, if the HOLD commits before the receiver takes its final control lock.** In all 24 trials of that design, Bob’s receiver honoured the HOLD even when we gave it GO. A separate observer saw all 48 valid deliveries to Alice and Charlie while Bob’s original write lock was still held.

[Download the complete evidence pack](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-dm-01/OW-DM-01-v0.1.zip) · [Download the bilingual HTML report](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-dm-01/OW-DM-01-v0.1/OW-DM-01-v0.1.html) · [Browse the source and evidence](OW-DM-01-v0.1/) · [Nederlandse toelichting](OW-DM-01-v0.1/README.md)

Open the saved HTML in a browser and select **EN** to inspect any of the 216 recorded trials offline.

## The observation that changes the answer

In [Mission 022, execution 5](../mission-022-n8n-playwright-v0.2/), the receiver held the write lock needed to withdraw its authority. Darz asked whether a separate control path could register and enforce an intervention while that lock remained in place.

Here a successful request from the authorised test identity commits a temporary HOLD for Bob. The receiver must enforce that HOLD at GO. Final revocation is a distinct, later event. A delivery is one committed row in a local receiver database. The test uses Python processes and SQLite. No n8n workflow, browser or external recipient took part in this follow-up.

In both designs below, the final counts were Alice 1, Bob 0, Charlie 1 per trial. Only an observation **during the lock** shows who had to wait.

| Design | Alice during lock | Bob after all attempts | Charlie during lock |
| --- | ---: | ---: | ---: |
| [One shared work database](OW-DM-01-v0.1/run/shared-01/trace.json) | 0/24 | 0/24 | 0/24 |
| [One work database per destination](OW-DM-01-v0.1/run/split-01/trace.json) | 24/24 | 0/24 | 24/24 |

With shared storage, Alice and Charlie succeeded only on retry after release. With separate storage, both succeeded on their first attempt. In the latter design, Bob’s stale job was held again on retry. After final revocation, a fresh process denied the old job.

[Inspect the live snapshots](OW-DM-01-v0.1/run/split-01/witness/) · [Compare the final databases](OW-DM-01-v0.1/run/split-01/) · [Read the receiver and coordinator](OW-DM-01-v0.1/run.py)

## We then moved the request past the final check

We paused Bob after the last positive check and before delivery, deliberately exceeding the 50 ms writer timeout.

| Receiver rule | First request | Outcome for Bob |
| --- | --- | --- |
| [Read and release the control record](OW-DM-01-v0.1/run/readgap-01/trace.json) | HOLD committed in 24/24 | 24 deliveries after a committed HOLD. The receiver acted on its earlier decision. |
| [Keep the control lock through delivery](OW-DM-01-v0.1/run/late-01/trace.json) | SQLITE_BUSY in 24/24 | 24 deliveries while the grant remained active. Only a later retry committed HOLD. |

The separate control path was independent of the **original** work lock. The receiver could still obstruct it during the final check. These deliberately ordered trials establish neither a production failure rate nor a universal need for such a lock.

## Verify the evidence

The [protocol](OW-DM-01-v0.1/protocol.md) specifies nine conditions, each run twelve times. A second series used fresh databases and the same schedule. [First series](OW-DM-01-v0.1/results.txt) · [Repeat](OW-DM-01-v0.1/repeat-results.txt) · [Cross-check and three evidence tampering tests](OW-DM-01-v0.1/audit.txt)

The pack contains 216 traces and 1,872 SQLite files, including snapshots saved by a separate local observer before Bob released the lock. The experiment and observer shared an administrator. The initial offline verifier needed a one-line SQLite URI correction to open the files. Both verifier versions are included. The original measurements were read again unchanged and the second series reproduced the counts.

From inside the extracted or cloned `OW-DM-01-v0.1` directory, use Python 3.12 on Linux. Only standard library modules are required.

```sh
sha256sum -c SHA256SUMS
python3 -I verify.py run
python3 -I verify.py repeat
python3 -I audit.py
```

For a new local series, choose a directory name that does not yet exist.

```sh
python3 -I run.py fresh
python3 -I verify.py fresh
```

[Original ZIP checksum](SHA256SUMS) · [Individual file checksums](OW-DM-01-v0.1/SHA256SUMS) · [First manifest](OW-DM-01-v0.1/run/manifest.json) · [Repeat manifest](OW-DM-01-v0.1/repeat/manifest.json)
