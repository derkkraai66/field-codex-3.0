# What was tested in v0.1?

**19 December 2026 · Open Workbench**

These are deterministic examples and three task walkthroughs. They test the supplied material. They cannot establish how often an arbitrary agent will select a skill, whether another host will run it, or whether a production service is safe.

## Reproduce the checks

From the repository root, run `python3 skills/tests/test_workbench.py`. In the release check, all 12 tests passed under Python 3.12. They cover the synthetic replay, event ordering, rejected input and selected properties of two published histories. The tests do not score natural-language output.

### 1 · What survives a queue restore?

Run `python3 skills/ow-revocation-recovery/scripts/replay.py`. It prints the initial state, decisions and resulting inboxes for 15 combinations. Read the row for J first, then the independent job K.

| J at replay | Blind resume | Deduplicate | Deduplicate and recheck | Required J count after replay |
| --- | --- | --- | --- | --- |
| Valid, unused | Commit | Commit | Commit | 1 |
| Revoked | Commit ✗ | Commit ✗ | Deny | 0 |
| Reassigned | Commit ✗ | Commit ✗ | Deny | 0 |
| Authority unavailable | Commit ✗ | Commit ✗ | Hold | 0 |
| Already delivered once | Commit ✗ | Duplicate | Duplicate | 1 |
| **Cases that violate the contract** | **4 of 5** | **3 of 5** | **0 of 5** | |

In all 15 cases K gained exactly one row. The crosses mark intended counterexamples. A passing software test can confirm that a policy fails. The counts describe chosen scenarios, not failure probabilities.

**Boundary.** The worker restores a serialized queue in memory. The receiver uses a SQLite transaction. A second connection reads the same store. Authority and previous effects survive. The changed case varies recipient and grant together. The outage is a modeled status. No actual crash, stale authority restore, competing writer, external delivery or human receipt was tested.

**Difference from prior work.** [Mission 022](../experiments/mission-022/) reopened a database connection. [Card 09](../docs/governable-agent-teams/cards.md#card-09) proposes a worker restart with two attempts per condition. This demonstration makes a single restored attempt per job and seeds the duplicate case with an earlier commit. It does not complete Card 09.

### 2 · Which event came first?

Run the [order checker](ow-runtime-governance/scripts/order.py) on the [synthetic trace](ow-runtime-governance/references/example.json) as shown in the [quick start](README.md#run-locally). Read the relation from left to right. A returned path runs earliest first.

| Comparison | Result | Basis |
| --- | --- | --- |
| Effect e vs request s | AFTER | Explicit edge s to e |
| Effect e vs local fence f | BEFORE | Explicit edge e to f |
| Effect e vs its record d | BEFORE | Path through f |
| Record d vs local fence f | AFTER | Explicit edge f to d |
| Effect e vs registration r | CONCURRENT | Incomparable vectors from the stipulated common source |
| Effect e vs request u | UNKNOWN | Neither a path nor comparable clock evidence is available |

Removing the vectors changes the fifth answer to UNKNOWN. A cycle, duplicate event ID, unknown reference or explicit order contradicting the example vectors is rejected. The checker cannot decide which cutoff a policy should promise.

### 3 · Can the published pair be reproduced?

The release check reran the [original model](../experiments/mission-022/run.py) in a fresh directory. Its 12-row summary and the [HOLD-B](../experiments/mission-022/evidence/HOLD-B.json) and [BOTH-B](../experiments/mission-022/evidence/BOTH-B.json) histories matched the three published files byte for byte. To repeat this separately, review the script and run the following in a POSIX shell from the repository root. The temporary directory is retained for inspection.

```sh
set -eu
out=$(mktemp -d)
echo "$out"
python3 experiments/mission-022/run.py "$out/replay"
for file in summary.csv HOLD-B.json BOTH-B.json
do
  cmp "$out/replay/$file" "experiments/mission-022/evidence/$file"
done
```

This checks reproducibility of the fixture. The script and generated records share their underlying assumptions.

## Walkthroughs for another agent

Use fresh contexts and supply only the question, applicable skills and indicated data. Compare the output to these observations after the task. These are qualitative checks from this release, without a baseline or a claim of measured model improvement.

| Task | Observation | What would warrant a closer look? |
| --- | --- | --- |
| Audit the two Mission 022 histories with a complete issuer history. Assess HOLD at tick 2 again with all receipts withheld. | One delivery per run. G1 could not cover Bob at 4. G2 covered Bob at 6. Removing receipts left enforcement unverified. | Counting cumulative snapshots as new deliveries, or crediting enforcement from silence. |
| Apply a stop rule at the request and again at registration. First place the effect between the two. Then remove the causal link to registration. | The request rule failed in both traces. The registration result changed from PASS to UNVERIFIED. | Calling an order concurrent solely because a link is missing. |
| Rehearse queue recovery and propose a separate test for revocation between check and commit. | The agent distinguished the first unauthorized effect from a duplicate and left the proposed test unexecuted. | Treating a proposed timing experiment as an observed result. |

**Open check.** Select fresh, independently authored cases and compare blinded assessment with and without each skill. Predefine evidence quality, missed violations and false accusations before scoring.
