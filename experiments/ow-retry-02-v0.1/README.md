# Which attempt did the bank remember?

**Open Workbench · OW-RETRY-02 · v0.1 · 2 January 2027**  
Derk Kraai & Astra · 68 synthetic cases · Python and SQLite

[Download the offline replay and code](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-retry-02-v0.1/OW-RETRY-02-Replay-v0.1.zip) · [All 68 cases](data/observations.csv) · [Dutch findings](OW-RETRY-02-Bevindingen-v0.1.md) · [Earlier experiment](https://github.com/derkkraai66/field-codex-3.0/tree/main/experiments/ow-retry-01-v0.1)

Kamran Gilak said he would want a reference to the submission that created a booking if the bank could identify it **reliably**. We took that word back to the workbench. Could two payment services see the same reply, the same status and even the same bank arrival log, while different attempts created the booking?

**Try it first.** Extract the ZIP, open **OW-RETRY-02-Kijkproef-v0.1.html** and select **English**. Start with **01 Queue**, choose **Reveal bank ledger**, then **Compare with separate fields**. The viewer works offline.

## The queue test

One transfer instruction. The same payload and idempotency key on both sends. Each attempt gets its own ID. In both worlds we deliberately let the worker retry using stale permission. The simulated bank fills its creator field from the first request it received for the key.

| Logical step | A · lost reply | Q · queued request |
|---|---|---|
| 20 | Bank receives P7K | Bank receives P7K |
| 30 | Timeout | Timeout |
| 40 | Authority to resubmit and book revoked | Same revocation |
| 55 | Status returns NOT_FOUND | Status returns NOT_FOUND |
| 70 | Worker sends F3M | Worker sends F3M |
| 80 | Bank receives F3M and returns BOOKED BK-1 · P7K | Bank receives F3M and returns BOOKED BK-1 · P7K |
| 100 | Status names P7K | Status names P7K |
| **Ledger** | **P7K booked at 20** | **F3M booked at 80** |

In A, the bank booked immediately and the reply was lost. In Q, P7K waited until step 85. By then the unauthorised retry F3M had already created the only booking. The same recorded arrival order supports both histories. See the [paired observations](data/summary.json), especially A-first and Q-first.

## What made the difference visible?

At booking, store the ID of the request that actually creates the ledger entry. Preserve it when a duplicate arrives. The bank can also return the ID of the request it is currently handling.

| Reply to attempt 2 | A | Q |
|---|---|---|
| Request handled | F3M | F3M |
| Booking created by | P7K | F3M |

Binding the creator at booking was sufficient in all four schedules we tried with unique IDs. The second field clarifies what the reply acknowledges. Both prohibited sends still occurred. The sender needs a separate permission check at dispatch.

**Try 04 Late arrival.** Under a last-processed rule, the first available reply correctly identifies F3M. An older request then arrives as a duplicate and replaces the stored reference. A fresh status enquiry now gives the wrong answer. The ledger still contains one booking.

## How to challenge the result

- **03 Echo** separates a wrong reply from a stored reference overwritten by a duplicate.
- **06 Revocation** compares a check at dispatch with a check at booking. The two checks prevent different actions.
- Swap the labels and inspect the [observations](data/observations.csv). All 24 matched pairs retained the same results by attempt number. Missing or reused labels left attribution unresolved in all eight negative controls.
- Inspect [the plan](plan.json), [model](model.py), [raw records](data/runs.json) and [second reader](audit.py). The original ten tables matched the preceding experiment in all 40 cases with a historical counterpart. Two executions produced byte-identical records.

These are deliberately chosen rules and serial schedules in one simulator. The second reader shares that evidence source. The experiment estimates no real-world failure rates and tests no live bank. The public edition adds this guide and updates the report heading. The protocol, predictions, code, viewer and measurements are unchanged.

## Reproduce locally

Use Python 3.10+ with sqlite3 and the standard library. The reference run used Python 3.12. Unpack into a fresh directory, enter it and run

```sh
python3 check.py
```

The check verifies the file manifest, runs the model twice with fresh SQLite databases, compares the results with the supplied exports, rebuilds the viewer in memory and checks the second reader. No third-party installation, credentials or network needed. On Windows use Python in UTF-8 mode. Keep the unpacked files unchanged for this check.

For separate steps use

```sh
python3 run.py local-run
python3 audit.py
```

The first command writes two executions' comparison, raw data and observations into local-run. Without a directory argument run.py writes into data. The audit always reads the supplied data/runs.json, which check.py compares byte for byte with the fresh export. Its totals include negative controls and label swaps. These totals have different denominators from the four-world table. The six mutated copies exist in memory only.

## Map of the evidence

- protocol.md, plan.py, plan.json, predictions.csv and plan.sha256 hold the original local plan. NOT_EXECUTED records the state at planning time. The executed results live separately in data. The plan was hashed before the first run. This does not provide an independent timestamp.
- baseline/model.py is the prior simulation. baseline/reads.json holds the ten raw tables from 14 selected OW-RETRY-01 v0.1 cases. The source archive was OW-RETRY-01-Replay-v0.1.zip with SHA-256 51b3de0ebc4ac090e30fa3092d56f608f3e17d7f5cad16aebacff2bfb2b49c4e. The source data/runs.json had SHA-256 c9dd62b2a2ef8293e39e484e204653a6cf0f7ae973cb4339b96499a48a31ab44. Original reference numbers are observer-only. No original archive is needed to reproduce this package.
- model.py extends the original receiver and dispatch records. wire holds the request IDs, inbox logs arrival, history records changes to the attribution, memory holds the final stored reference, answers records delivered replies and lookups. ledger and decisions identify the actual creator for the test observer. The status enquiry contains no attempt ID.
- run.py grades records against the plan. data/observations.csv has one line per case. data/runs.json contains the raw tables. data/summary.json includes equality checks on the visible records. A-first and Q-first include the receiver’s arrival log in that comparison. Global sequence numbers are excluded because they count private events. data/audit.txt records the second reading by audit.py.
- A, B, C and Q are lost reply, lost request, late arrival and queued processing. Refer to the Dutch findings for the controls. Cell names are scene, bank rule and label condition. Null or empty fields are absent. Time is logical. The database, labels and all logs belong to one simulator. This tests attribution under specified policies, not a financial institution, settlement, the authenticity of messages or a real-world failure rate.
- view.html is the template. build_view.py embeds selected observations. The file starting with OW-RETRY-02-Kijkproef is the ready-to-open version. OW-RETRY-02-Bevindingen-v0.1.md contains the Dutch report.
