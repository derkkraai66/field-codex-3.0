# The last minute · OW-LM-01 v0.1

**Open Workbench · Derk Kraai & Astra (ChatGPT) · 21 December 2026**  
Two local experiments, each executed twice. Both include the failures.

[Download both experiments, code and run evidence](OW-LM-01-v0.1-public.zip?raw=true) · [Archive checksum](SHA256SUMS) · [Main observations](study/analysis/observations.csv) · [Follow-up observations](study/repair/check.csv)

Evelyne-Claudia Yantony asked how we might make the ability to correct a decision in the future a condition of authorizing it today. Thank you to Evelyne-Claudia and Darz’ Morris for the conversation.

Imagine you have until 17:00 to withdraw permission. The system accepts your withdrawal at **16:59:59.999**. Its register receives the message 90 seconds later. Can your answer still change the outcome while someone else’s work continues?

Our proposed condition is to authorize preparation now and withhold the irreversible step for the affected job until the system can account for every timely response. The second experiment asks what evidence must survive recovery for that condition to work.

## A · Can the last minute survive delay and interruption?

Job J is scheduled for Bob. Job K is independently authorized for Carol. Both use the same receiver. For each of 61 instants in the final minute, we paired a withdrawal with a neutral message. We tested six schedules covering normal operation, two message delays, a database write lock, a process restart and a delayed closing notice.

| Rule for release | J delivered despite withdrawal, out of 366 | K delayed, out of 732 | Longest wait for a valid J |
|---|---:|---:|---:|
| Read the register at 17:00 | 213 | 0 | 0 s |
| Wait a fixed 60 seconds for J | 91 | 0 | 60 s |
| Hold both jobs until the record for J is complete | 0 | 548 | 90 s |
| Hold only J until its record is complete | **0** | **0** | **90 s** |

The intake issues a closing notice with a final sequence number. The receiver waits for every numbered message through that number, then checks for withdrawal. With the last rule, all 366 timely withdrawals resulted in a definitive refusal to deliver J. All 366 valid controls delivered J exactly once, 92 immediately and 274 later. We set a 120-second limit for valid J. K had to proceed on its first turn.

**Look at L0365 and L0366.** The withdrawal and its neutral counterpart reached intake one millisecond before 17:00. K proceeded at 17:00 in both cases under the last rule. At 17:01:30 the receiver refused the withdrawn J and delivered the valid one in the paired run.

### Where that rule failed

Six empty controls and 16 boundary cases were scored separately from the table.

- **L0743, restored intake.** Intake acknowledged withdrawal number 1. We then restored an older copy. A neutral closing note reused number 1. The register looked complete and all four rules delivered J. Compare [L0733 and L0743](study/contrast.json). Except for case IDs, the receiver saw identical records in a case with no withdrawal and one with an acknowledged withdrawal.
- **L0739–L0742, missing evidence.** With only J held, missing messages or a missing closing notice left J unresolved through 180 seconds. Both valid controls missed their deadline. K proceeded immediately.
- **L0745, L0747 and L0749, whose clock counts?** A button press before the cutoff failed to protect J if the request arrived too late or never reached intake. A timely intake record still worked when the acknowledgement reached the sender ten seconds late.

[Design in Dutch](study/Protocol-NL.md) · [Inputs](study/protocol/cases.csv) · [Predictions](study/protocol/predictions.csv) · [Runner](study/run.py) · [Summary](study/analysis/audit.json) · [First run](study/results/) · [Repeat](study/repeat/) · [Receiver check](study/check.json)

## B · What has to survive a restore?

We designed this exploratory follow-up after observing L0743. Before acknowledging a message we wrote it to two separate local databases. One rule used only a count from the second record. The other inspected the contents of both records for the job and grant version. Either could establish a timely withdrawal. Both rules waited for access to both closed records.

| What we restored | Count only, withdrawn J | Contents, withdrawn J | Valid J under both rules |
|---|---|---|---|
| Neither database | Stopped | Stopped | Immediate |
| First database | Delivered | Stopped | Immediate |
| First, second available after 75 s | Delivered at +75 s | Stopped at +75 s | +75 s |
| First, second unavailable throughout | Unresolved | Unresolved | Unresolved |
| Second database | Stopped | Stopped | Immediate |
| Both databases | Delivered | Delivered | Immediate |

Each row pairs a withdrawal and a neutral message at 16:59:59.999. The unrelated job proceeded immediately in all 12 cases under each rule. A count could not distinguish the original withdrawal from the note that took its place. When both stores lost the withdrawal, both rules failed.

[Follow-up design in Dutch](study/repair/Design.md) · [Runner](study/repair/run_repair.py) · [All 24 evaluations](study/repair/check.csv) · [First run](study/repair/results/) · [Repeat](study/repair/repeat/) · [Checker](study/repair/check_repair.py)

## Scope and reproducibility

The clock and network schedules were simulated. SQLite writes, lock contention, an abrupt worker exit and restoration from database backups were real. One worker exit per main run covered 122 messages. A delivery was a committed SQLite row. No external messages were sent. The receiver did not consult the separate observer that recorded acknowledgements for scoring.

These tests assume trusted intake, a single clock and established authority. The cutoff is exclusive. The receiver's read and write occur in a fixed order. K needs no new registration in the affected register. The second store is on the same machine. We did not test a crash between the two intake writes, real network partitions or throughput under load. The counts describe specific schedules. Repeats reproduced the same outcomes and are not pooled. The original plans were recorded locally before each respective run.

### Verify or repeat offline

Use the extracted ZIP folder or enter [study](study/) in a clone. Both contain the same 116 files. Open [the Dutch interactive reader](study/OW-LM-01-v0.1.html?raw=true) locally to explore all 754 histories and the follow-up table. The scripts use the Python standard library. We used Python 3.12 on Linux.

Check the saved records, manifests, predictions and repeat comparisons without running the experiments again.

```sh
python3 -B validate.py
```

To run both experiments again, choose fresh output directories. The main runner deliberately terminates its own child process once. Both runners work on their own local test data.

```sh
python3 -B run.py fresh
python3 -B verify_db.py fresh > fresh-check.json
python3 -B audit.py fresh fresh-analysis
python3 -B contrast.py fresh > fresh-contrast.json
python3 -B repair/run_repair.py fresh-b
python3 -B repair/check_repair.py fresh-b > fresh-b.csv
```

Compare the two new tables with [A](study/analysis/observations.csv) and [B](study/repair/check.csv). A successful verification means the recorded outcomes agree with the evidence, including the violations.

The public edition updates the publication status in the [Dutch guide](study/README.md) and its [manifest](study/SHA256SUMS). All code, plans and execution evidence are unchanged.

Related work · [Independent enforcement and late registration](../ow-ref-04/) · [Mission 022 on jillclimb](../mission-022-jillclimb-v0.1/)
