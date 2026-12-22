# Can a correction reach its source before the original decision takes effect?

**Open Workbench · OW-ZK-01 v0.1 · Derk Kraai & Astra · 22 December 2026**

Yes. In 325 of 512 simulated swarms, the source processed a correction before the original decision took effect in the comparison run. In 11 cases the events shared a model time. In 176 the effect came first.

[Download the complete experiment](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-zk-01/OW-ZK-01-v0.1.zip) · [Download the interactive report in Dutch](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-zk-01/OW-ZK-01-v0.1/OW-ZK-01-v0.1.html) · [Browse code and evidence](OW-ZK-01-v0.1/) · [Nederlandse toelichting](OW-ZK-01-v0.1/README.md)

## Start with swarm 243

A source proposes recording 26 as the total of two groups of 17 and 8. Three agents independently recompute the sum. A correct answer can travel through the swarm before the source's stop instruction arrives.

| Model time | What happened |
| ---: | --- |
| 0 | Agent 0 sends the proposal to record 26. |
| 14 | A correction from agent 1 arrives in the source's inbox. |
| 16 | The source processes 25 and issues HOLD. Eleven agents have yet to receive 26. |
| 20 | Agent 15, the executor, receives 26 for the first time. |
| 25 | The executor processes a correction from a different reviewer, agent 18. |
| 29 | The original 26 is recorded in the observation and source-only runs. The locally authorised executor pauses the write in the matched local run. |
| 37 | The executor processes the source's HOLD. |

To replay the example, save the HTML file and open it in a browser. It starts at model time 16 in swarm 243. Agent 0 is the source and agent 15 the executor. Green agents know 25, orange agents have read 26, and grey agents have yet to read the proposal. The slider follows recorded events. Select swarm 39 for a case where the executor could halt the write before the source learned of the error.

## What changes when the executor can pause?

Each network has 30 rule-based agents. We compared different processing rhythms with synchronised clocks and varied the execution delay. The primary condition used mixed rhythms and four of the executor's own ticks. The observation run let the proposal take effect so that every comparison had an actual model effect time.

| Primary condition | Networks out of 512 |
| --- | ---: |
| Correction reached the source's inbox before the effect | 350 |
| Source processed the correction before the effect | 325 |
| Error prevented when only a HOLD from the source could stop the write | 101 |
| Error prevented when the executor could act on a verifiable local correction | 297 |
| Correct proposal recorded in the valid control | 512 |

The two prevention counts come from matched runs on the same networks. A HOLD pauses the incorrect write without writing a replacement. A simultaneous intervention loses under the specified tie rule. The local rule benefits from trusted messages, identical routes available to both corrections and stop instructions, and no congestion. These are counts for this model, not estimates of real-world rates.

In an [exploratory count](OW-ZK-01-v0.1/additional.json), at least one other agent had yet to receive the original proposal when the source processed the correction in **154 of 512** networks. In 43 cases that agent was the executor.

[Protocol](OW-ZK-01-v0.1/protocol.md) · [Runner](OW-ZK-01-v0.1/run.py) · [Independent checks](OW-ZK-01-v0.1/verify.py) · [All paired outcomes](OW-ZK-01-v0.1/pairs.csv) · [Results by schedule](OW-ZK-01-v0.1/results.txt) · [Raw records](OW-ZK-01-v0.1/run/)

## A separate test with four Linux processes

We also ran 50 trials on one computer with different polling intervals and controlled delays. Of 30 incorrect SQLite commits, the source read the correction before 20 and after 10. Another 10 incorrect writes were prevented and all 10 correct controls succeeded. Prevented writes have no commit time. A separate observer read the database. The shared monotonic host clock bounded receipt and commit. Display offsets were simulated.

[Process test](OW-ZK-01-v0.1/live/README.md) · [Timing intervals and outcomes](OW-ZK-01-v0.1/live/results.txt) · [Process traces and database](OW-ZK-01-v0.1/live/run/)

## Reproduce the checks

From the extracted or cloned `OW-ZK-01-v0.1` directory, use Python 3.12 on Linux. Only standard library modules are required.

```sh
sha256sum -c SHA256SUMS
python3 -I verify.py run
python3 -I analyse.py run
python3 -I live/verify.py live/run
```

For fresh runs, choose output directories that do not already exist. Physical process timings can vary.

```sh
python3 -I run.py fresh
python3 -I verify.py fresh
python3 -I live/measure.py live/fresh
python3 -I live/verify.py live/fresh
```

[Archive checksum](SHA256SUMS) · [File checksums](OW-ZK-01-v0.1/SHA256SUMS) · [Related selective HOLD experiment](../ow-dm-01/)
