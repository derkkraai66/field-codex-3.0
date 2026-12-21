# Mission 022 on jillclimb

Open Workbench · Derk Kraai & Astra (ChatGPT) · OW-M022-JC-01 v0.1 · 21 December 2026  
**Executed locally and repeated.** All identities, grants, notices and effects are synthetic.

Open [the Dutch evidence reader](Mission-022-jillclimb-v0.1.html) in a browser. It displays the recorded results offline. All experiment code and engine assets needed for a new run are in this archive.

## What changed the outcome?

After a successful check, a grant can change while a job is waiting. The strongest comparison here uses the same saved job, the same recipient and the same policy. In [one run](results/extension/restore-resume-gap.json) the receiver used its successful resume check after a revocation had committed. In [another](results/extension/restore-resume-after.json) revocation committed after delivery. Both ended with exactly one N22 row, Bob/G2 at T6, an inactive G2 and a denied T7 retry. All eight non-audit SQLite tables had identical logical rows. Only the audit table within those databases distinguished the event order. The raw guest traces and intermediate observations also show it. This comparison was identified after execution. Final rows alone cannot settle authorization at delivery.

## A · Reproducing the original experiment

The [v1.0 source](https://github.com/derkkraai66/field-codex-3.0/tree/d24d86ad065c04415a099bb3b1ddb37551529287/experiments/mission-022) is preserved in reference/. We ran it unchanged for the baseline. For the port we used the original scheduler, schema, SQLite transaction and observation machinery, and scoring. We replaced its offer function in memory. An adapter injects facts into guest.js using the official jillclimb WebAssembly demo. The interpreted JavaScript decides HELD, UNKNOWN_GRANT, DENIED, DUPLICATE or COMMITTED. The last label is an instruction until the host commits. Python writes the actual row in a transaction and reopens the store after tick 2. A fresh SQLite connection checks what persisted. The port reads the existing unique key to decide duplicates and the SQLite constraint remains in force. The reference uses INSERT OR IGNORE.

All 12 schedules, 48 checkpoints and 47 receipt records agreed. The 12 histories and summary were byte-identical between the fresh baseline and port. The summary and two previously published histories were also byte-identical to their published counterparts. The reference verdicts are 4 MET, 7 INVALID, 1 MISSED. In NONE, no delivery is correct. The synthetic schedules include deliberately inadequate policies. These counts do not estimate operational failure rates.

## B · Real checkpoint recovery and matched waiting controls

We copied the BOTH-B receiver at the end of tick 5, after the issuer granted G2 for N22 to Bob at epoch 2. The inbox was empty. A new guest checked the active grant, held the job and approval in the continuation of an unresolved Promise and called no external service. We saved that session once with Session.save(), freed it and closed its Node host process. The next process restored the binary checkpoint with Session.restore() before T6 and again before T7 for each restored path. The continuation received only current facts, a policy identifier and the attempt label on resume. It recovered the pending job and cached approval from the snapshot. Live controls kept an equivalent guest waiting in memory through both attempts. The assignment, grant store and receiver inbox always remained outside the restored state. Each of the 24 trials used a separate copy of the same seed DB.

Each entry below is the number of N22 rows committed on the first attempt, summed over two executions (restored and live).

| Which approval governs delivery | No withdrawal | Revoked before resume | Revoked after resume before write | Revoked after write |
|---|---:|---:|---:|---:|
| Original precheck | 2/2 | 2/2 invalid | 2/2 invalid | 2/2 |
| At resume | 2/2 | 0/2 | 2/2 invalid | 2/2 |
| At commit | 2/2 | 0/2 | 0/2 | 2/2 |

All policies saw the same facts. The guest selected which check governed the decision. In the commit policy the grant read, decision and receiver write were inside one BEGIN IMMEDIATE transaction. A different SQLite connection committed the withdrawal at a defined boundary. This protocol serializes writers. It cannot establish that an attempted withdrawal would get the lock in time. No external send, real wallet, queue backend, distributed clock, original application restart or full host rollback was tested. The checkpoint was taken between guest turns, not mid-instruction.

All 12 paired results agreed. Six out of 12 timely withdrawals were followed by a delivery in the deliberately mixed policies, three with and three without restoration. All 12 first deliveries with a valid G2 succeeded. No retry added a row. The independent job K for Carol was accepted in all 24 trials. The controls support a policy-timing explanation. They do not establish an engine defect or a universal guarantee of safety.

## Evidence map

- protocol.txt, protocol.sha256 and protocol-time-utc.txt record the local plan before the study run. No external preregistration. The original expectations were known.
- results/run.json records versions, code fingerprints and saved checkpoint statistics. The official demo reports build 21d8675eb9e29cb35c0b04968eae1e340e507b25. The separately inspected GitHub HEAD is different. We used the actual demo binaries, with no independent source-to-binary attestation.
- results/baseline/ and results/port/ contain histories, summaries and receiver databases. results/seed.sqlite is the extended BOTH-B prefix through tick 5. The seed retains original receipts through tick 4. In the extension the audit table records later attempts.
- results/guest.jsonl contains all bridge requests and outputs including the raw engine strings. Its COMMITTED response precedes persistence. Check against the post-commit reads and databases.
- results/pending.bin is the saved guest. results/extension.csv summarizes the 24 paths. Their databases and fresh reads are in results/extension/. The audit's status describes G2 except in CONTROL, which describes GK. The decision on RESUME reports the probe, even if a different check governs EFFECT.
- results/check.json, results/reference-check.json and results/trace-check.json are read-only checks. PASS means consistency with the experiment, including the policy violations. The checkers and harness share the evidence source. There was no independent external replication.
- repeat.json holds the second run metadata and byte hashes for the 105 common outputs. Its only run metadata differences were timestamps. repeat-check.json contains the second record check. Identical artifacts are included only once.
- engine/ contains the original [OpenAI demo](https://jillclimb.openai.chatgpt.site/) JS bridge, WASM, conformance metadata and notices. See engine/NOTICES.txt and engine/LICENSE. [Upstream](https://github.com/openai/jillclimb). The demo's conformance.json describes an upstream build and its own tests. It is not a Mission 022 result.

## Check and repeat locally

Unpack the complete archive. Use Python 3.9+ with sqlite3, Node 22+ on PATH and an unused output directory. We tested on Linux with Python 3.12.16 and Node 24.24.0. No package install, API access or Internet connection is required. On Windows, substitute python for python3 as appropriate.

```sh
python3 -B verify_files.py
python3 -B reference/check.py results/baseline
python3 -B check_results.py results
python3 -B check_traces.py results
python3 -B experiment.py replay
python3 -B check_results.py replay
python3 -B check_traces.py replay
```

With identical software and platform versions, optionally run `python3 -B compare_runs.py results replay`. This intentionally strict check compares metadata and binary databases. Different platforms or versions may change binary output even when logical tables agree.

The optional post-run control `python3 -B negative_control.py` removes one revocation from a disposable copy. Both verifiers detected the omission. The original databases stay unchanged.
