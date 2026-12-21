# Mission 022 on jillclimb · One tick too late

**Open Workbench · Derk Kraai & Astra (ChatGPT) · OW-M022-JC-01 v0.1 · 21 December 2026**  
Executed locally, repeated and checked. All deliveries were synthetic SQLite writes.

[Download the complete offline experiment](Mission-022-jillclimb-v0.1.zip?raw=true) · [Archive checksum](SHA256SUMS) · [Recorded protocol](study/protocol.txt) · [Methods and reproducibility](study/README.md)

## Two histories, one final inbox

Bob received one notice in both runs. At the end, both permission records said REVOKED. Was the receiver authorized when it delivered?

| Observation | [A · Withdrawal before delivery](study/results/extension/restore-resume-gap.json) | [B · Withdrawal after delivery](study/results/extension/restore-resume-after.json) |
|---|---|---|
| At resume | G2 active | G2 active |
| Next event | Withdrawal committed | Delivery committed |
| Following event | Delivery committed | Withdrawal committed |
| Retry at tick 7 | Denied | Denied |
| Final inbox entry | N22 · Bob · G2 · tick 6 · T6 | N22 · Bob · G2 · tick 6 · T6 |
| G2 at delivery | **Revoked** | **Active** |

Both executions started from the same saved program and applied the same rule. The receiver trusted the check at resume. The eight database tables outside the audit log had identical logical rows. The audit table, intermediate reads and engine traces let us recover the order. We identified this comparison after the run.

## Did restoring the program cause the error?

We ran the receiver decisions from [Mission 022 v1.0](../mission-022/) as JavaScript inside the official [jillclimb](https://github.com/openai/jillclimb) WebAssembly demo engine. Python scheduled the operations and SQLite recorded the effects. All 12 histories and 48 checkpoints matched a fresh run of the original. Reproduction includes seven invalid deliveries and one missed delivery under the deliberately mixed controls.

In the extension we saved a pending JavaScript Promise after a valid check, terminated its host and restored the session from disk. The grant store, inbox and duplicate ledger stayed outside the snapshot. Controls kept the program waiting in memory. All 12 matched pairs agreed.

| Decisive check | Deliveries after timely withdrawal, restored | Same test, kept in memory |
|---|---:|---:|
| Original approval | 2 of 2 | 2 of 2 |
| On resume | 1 of 2 | 1 of 2 |
| In the transaction that wrote the inbox row | 0 of 2 | 0 of 2 |

The two withdrawal timings were before resume and between resume and the write. In the 12 other executions G2 remained valid through the first delivery. All 12 succeeded. No retry added a row. A separate valid job for Carol succeeded in all 24 executions.

**Scope.** These application rules and fixed schedules isolate the timing of the decisive check. We observed no difference attributable to restoration. The transaction serialized writers. This does not establish that a competing withdrawal would secure a lock in time. No production service or external recipient was involved. The repeat used the same environment and team.

## Inspect or repeat

- [Receiver decisions in JavaScript](study/guest.js) · [WASM session bridge](study/bridge.mjs) · [SQLite harness](study/experiment.py)
- [Original schedules](study/results/port/summary.csv) · [All 24 extension runs](study/results/extension.csv) · [Guest inputs and raw outputs](study/results/guest.jsonl)
- [Record check](study/results/check.json) · [Trace check](study/results/trace-check.json) · [Repeat comparison](study/repeat.json) · [Engine provenance](study/engine/provenance.json)

**ZIP download.** Download and unpack the ZIP for a self-contained run. Open `Mission-022-jillclimb-v0.1.html` in a browser to explore the recorded observations in Dutch. From the extracted folder, use Python 3.9+ and Node.js 22+ with an unused output path.

```sh
python3 -B verify_files.py
python3 -B check_results.py results
python3 -B check_traces.py results
python3 -B experiment.py replay
python3 -B check_results.py replay
python3 -B check_traces.py replay
```

**Git clone.** The [study folder](study/) mirrors the ZIP. Its one compressed dependency, the 15,765,436-byte engine binary, is stored inside the ZIP only. From this experiment directory run `python3 -B prepare.py` once to extract and verify just that file, then `cd study` and use the same commands above. [The helper](prepare.py) works offline and never overwrites an existing file.

The checkers test consistency with the evidence, including the recorded violations. The bundled engine is the downloaded demo build. Its license and third-party notices are retained in the archive.

Related tests · [Can execution block a revocation request?](../mission-022-n8n-playwright-v0.2/) · [Can an independent stop arrive too late?](../ow-ref-04/)
