# Can an independently enforced refusal still arrive too late?

**Open Workbench · OW-REF-04 v0.1 · Derk Kraai & Astra · 20 December 2026**

[Evidence pack](OW-REF-04-v0.1.zip) · [Results](evidence/results.csv) · [Event traces](evidence/traces.jsonl) · [Protocol](protocol.md) · [Dutch report](REPORT-NL.md)

Darz’ Morris proposed testing whether an executor can block registration of a refusal. We separated control over registration from control over enforcement and tested what happens when the message between them arrives late. This is an Open Workbench simulation following [Mission 022](../mission-022/).

## One refusal, two outcomes

The participant withdraws permission for job J at tick 2. Intake acknowledges it immediately. The registry records it at 3. The receiver makes its final check and commits delivery at 6. The local block arrives at 7. A retry is denied at 12. The first delivery stands.

In the paired D+ run the receiver also reads the registry at tick 6 and prevents that delivery. When registration itself slips to tick 8, even D+ delivers at 6.

## Results

Each design faced the same ten scenarios with a refusal before the final receiver check, plus a no-refusal control and a late-refusal control. The counts describe selected schedules. They do not estimate failure probabilities.

|Design|Registration|Enforcement|Deliveries after timely refusal|
|---|---|---|---:|
|A|Executor|Executor|8/10|
|B|Separate|Executor|7/10|
|C|Executor|Separate|7/10|
|D|Separate|Separate|5/10|
|D+ paired control|Separate|Separate with direct registry read|1/10|

Four of the five D deliveries occurred after registration. In two runs the local block and delivery attempt shared tick 6. Their execution order decided whether J reached the inbox. The unrelated authorized job K arrived exactly once on time in all 60 runs.

## Evidence and limits

Independence means the executor cannot acquire the designated SQLite writer lock in the model. All roles run in one Python process. Locks and commits are real. Message loss, recovery and timing follow a deterministic schedule. The observer reads the same store using a separate connection. The final check and commit form a single uninterrupted simulation step. D+ assumes a reachable registry. A failed direct read would abort this implementation. Distributed atomicity, organizational independence and network partitions remain open.

The request, registration and local enforcement criteria use separate denominators. NA means the boundary had yet to occur at the first check or was absent. In the CSV, 6.10 means tick 6, sequence 10. Use sequence numbers to order events. Matching a [prediction](plan.csv) can confirm a refusal failure.

## Reproduce

Extract the ZIP and open verslag.html locally for the Dutch interactive report. Run from the extracted directory with Python 3.11+ and SQLite, assertions enabled, using a fresh output directory.

```sh
python3 run.py fresh
python3 audit.py fresh
cmp evidence/results.csv fresh/results.csv
cmp evidence/traces.jsonl fresh/traces.jsonl
```

The [repeat](evidence/repeat.txt) produced byte-identical traces and results. The ZIP preserves the original filenames. In this directory the Dutch README is REPORT-NL.md and the interactive report is OW-REF-04-v0.1.html.

## Next question

Can each participant stop their own involvement immediately without gaining the power to stop someone else's independent, authorized work? Test a narrowly scoped provisional block before acknowledgement, then delay registration, lose an acknowledgement and try an unauthorized refusal. Check both J and K.
