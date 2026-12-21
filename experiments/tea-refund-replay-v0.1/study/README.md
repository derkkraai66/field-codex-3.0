# The withdrawal arrived before the £25 entry

**Open Workbench · Local replay and timing test · 21 December 2026**

In one deliberately paused run, both the source and the receiver's inbox showed version 2, WITHDRAWN. A separate read showed an empty effects table. We resumed the original receiver and found one synthetic £25 entry for that request. Its last check had already passed against version 1. Moving the withdrawal to just before the check produced REFUSE and zero entries.

This report separates two replays of published work from a small extension. All effects are local SQLite rows. No funds moved and no GitHub account, repository or workflow was changed. The extension tests an ordering outside the published demonstrations. The original refund README disclaims atomicity across the two databases.

## Published experiments

Ricky Jones and collaborators published the two fixtures under LalaSkye. Their tea README credits Lala for proposing the fifth case. The results here were obtained from clean copies fetched at the following commits, outside the original repositories. This is a local replay, not an independently implemented receiver or a fork-based CI attestation.

| Source | Local check |
|---|---|
| [Who stopped the pour?](https://github.com/LalaSkye/sender-receiver-evidence/tree/e33fa20fefafd7d190d683dfb1f72e88a85f0dd9) | Verified all seven listed hashes. Both new CSV files matched the retained files byte for byte. Four deterministic conditions × 100 and one additional condition × 100. |
| [The £25 Refund Test](https://github.com/LalaSkye/refund-commit-evidence/tree/94efa264cbf0c54d725a555249ea8944b438447b) | The upstream verification script passed archive and payload checks, then reproduced all four checkpoint observations. |

The delayed and unavailable source yielded HOLD with zero effects. Once the source was available and the withdrawal delivered, the same request yielded REFUSE with zero effects. An active approval and a deliberately unsafe cached approval each yielded one row. HOLD is visible in the run log. The ledger stores effects, not a durable HOLD decision.

## Additional test by Open Workbench

We used a Python trace callback to impose the order of events. Neither source file was edited. This is an intervention in running state. It does not show how often a natural interruption would occur. One complete retained run per added condition, on Linux with CPython 3.12.16 and SQLite 3.55.0.

**Tea.** Every sender check was enabled. Each trial used the original sender, socket pair, separate receiver process and in-memory database. We set the sender's active flag to false either immediately before its check or immediately before its send. The same harmless colour change occurred in all trials. The observer counted received messages and committed rows.

| Withdrawal | Lid | Sender | Arrivals | Rows |
|---|---|---|---:|---:|
| None | Off | sent | 1 | 1 |
| Before check | Off | refused | 0 | 0 |
| After check, before send | Off | sent | 1 | 1 |
| After check, before send | On | sent | 1 | 0 |
| None | On | sent | 1 | 0 |

**Refund.** We used the original source read, withdrawal, delivery and receiver functions in fresh pairs of databases. For the late withdrawal we paused after the successful comparison, before the receiver opened its write connection. We committed version 2 at the source, copied it to the inbox, and reopened both databases read-only before resuming. The receiver had already saved version 1 in a local variable. No stale inbox or source outage was required. The request id, digest, amount and currency stayed fixed.

| Withdrawal | Source and inbox before action | Last source read | Result | Rows |
|---|---|---|---|---:|
| None | ACTIVE v1 | ACTIVE v1 | COMMIT | 1 |
| Before check | WITHDRAWN v2 | WITHDRAWN v2 | REFUSE | 0 |
| After check, before ledger open | WITHDRAWN v2 | ACTIVE v1 | COMMIT | 1 |

A design that treats the last successful check as its point of commitment may intentionally allow this result. A promise that a committed withdrawal stops every later write would require a stronger mechanism. The question for an engineer is which event the design promises to honour and how an observer could check its order.

## Measurement correction

Our initial instrumented attempt stopped on the active refund control with a pre-write witness count error. Its unretained extension observations are excluded. A diagnostic trace on the active path showed source line numbers 45, 46, 48, 49, 50, 52, 53, 54, 53, 52, 56. Python visits the line starting the context manager again on exit. We restricted the callback to its first arrival, then repeated the entire suite in new directories. Predictions and upstream files were unchanged. See [the observer correction](observer-fix.diff). The digest of the earlier observer was dba03f6f57a18e59ba9048c33a16e2c29ca0018f90535630458448db1e5d5845.

## Inspect or rerun

- [Protocol in Dutch](PROTOCOL.md) gives the predictions and controls written after reading the sources, before the added trials.
- [Event records](run/observations.json) include the source pins, observed and expected outcomes, and database readbacks. Search for `withdrawn_and_delivered` in the last case, then read the next snapshot. Temporary SQLite files are discarded. The logs are produced by the same local operator and can be altered by that operator.
- [Refund replay](run/refund.txt), [four tea conditions](run/four/results.csv) and [fifth condition](run/fifth/results.csv) are the local replay outputs. The original programs and evidence archive stay in the linked repositories.
- [Related Open Workbench experiment](https://github.com/derkkraai66/field-codex-3.0/tree/main/experiments/mission-022-n8n-playwright-v0.2) examines a different case where a lock blocks revocation itself. Here revocation succeeded before the refund write.

Use Linux, Python 3.12 with the default fork start method and the standard library. Run the following in a fresh extracted directory after reviewing the pinned upstream code. Git needs network access to fetch the two repositories. The tests use local files and a local socket pair only. Choose a new output directory for each run.

```sh
sha256sum -c SHA256SUMS
git clone https://github.com/LalaSkye/sender-receiver-evidence.git tea
git -C tea checkout --detach e33fa20fefafd7d190d683dfb1f72e88a85f0dd9
git clone https://github.com/LalaSkye/refund-commit-evidence.git refund
git -C refund checkout --detach 94efa264cbf0c54d725a555249ea8944b438447b
timeout 120 python3 -I -B test_gap.py tea refund new-run
cmp run/four/results.csv new-run/four/results.csv
cmp run/fifth/results.csv new-run/fifth/results.csv
```

The runner stops on a source mismatch, missing witness or replay error. On a completed run it saves the observations before checking expectations. A match for an unsafe outcome means the prediction was met. Times and runtime metadata will vary. This test makes no statement about a deployed system or about a real payment provider.
