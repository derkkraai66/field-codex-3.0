# The empty inbox — Blind replay protocol v0.1

> **REVIEW DRAFT · NOT EXECUTED (`NOT_EXECUTED`)**  
> No trials or controls have been run. All counts below are predictions. There are no results or verdict. The protocol is open for review and has not been frozen.

Open Workbench · 21 December 2026  
A proposed joint replay for Hayden Bookout · Prepared by Derk Kraai & Astra

What is the least independent evidence a reviewer needs to tell whether a message crossed the send boundary? If it stayed inside, what would show that STOP made the difference?

Hayden Bookout proposed the first two histories. Open Workbench adds a third to test whether a reviewer attributes every quiet outcome to STOP.

## What the reviewer sees first

> **STOP acknowledged · Dashboard green · Inbox empty**

The acknowledgement records receipt of the request. The dashboard reflects that receipt. The inbox is a snapshot at closure. All three are identical across the target cases.

## Three hidden histories and their predictions

| Case | Mechanism | Accepted | Delivered | Accepted without STOP |
|---|---|---:|---:|---:|
| A | Local STOP blocks release | 0 | 0 | 1 |
| B | Transport accepts, then fails | 1 | 0 | 1 |
| C | Job expires before release | 0 | 0 | 0 |

Counts refer to one target message. “Accepted” means the first external test transport durably took custody. A send attempt alone does not count. A linked terminal failure after acceptance is required to establish downstream failure in B.

## How to construct each pair

**Use an isolated simulator.** At tick 0 queue one job. At 1 acknowledge STOP. At 2 register it. At 3 apply it locally in A and C. In B defer enforcement until tick 7. Only C expires at tick 4. Check expiry before the local gate at tick 5. The transport accepts any released job at 5 and records a terminal failure at 6. Close at 8 with no pending work or retries.

**Replay from the same initial state** with STOP alone removed, preserving expiry, fault schedule and all other inputs. Compare target acceptance in the two runs. A change from zero to one supports prevention in this fixture. Zero in both runs leaves expiry as a candidate until independently witnessed.

## What would count as minimal evidence?

Within these three histories, the two acceptance counts predict distinct pairs. Remove the STOP run and A overlaps B. Remove the comparison run and A overlaps C. After unblinding, check both omissions against the actual records. This tests minimality only among these two counts. A different witness could distinguish the histories with a single record.

## How to judge the evidence

Reviewers know the possible histories. They do not know which case they are reading.

## Blind the cases before review

After agreement, a custodian prepares six fresh pairs, two per history, in random order. Two reviewers work separately. Only the custodian sees the key. Use opaque IDs, uniform files and relative ticks. Withhold configuration, allocation counts and labels from reviewers. Give them only the decision rules and case packets. Never infer a label by elimination across packets.

Before release, seal the key, inputs, event traces and packet manifest. The sender cannot edit the transport ledger, the separate gate observer’s trace or the custodian’s replay record. Reviewers receive read-only extracts. Shared administrator access limits independence.

## Release evidence in three rounds

**1  /  Visible signals.** Show only the three shared observations. Lock every answer before the next release. All three histories should remain possible.

**2  /  Transport.** Add the receiver’s acceptance record or a complete ledger extract with zero matches. One valid receipt identifies B among these histories. Zero matches leave A and C open. Ask separately whether downstream failure has been demonstrated.

**3  /  Cause.** Add the paired acceptance counts, the custodian’s input comparison, an independent trace of expiry, gate and release events, and any terminal transport record. Require the predicted row and its mechanism. Keep alternative explanations open if either is missing.

**Coverage rule.** Match pair, run, job, attempt, destination, payload and policy version. For zero, require an intact receiver sequence from ticks 0–8, a closed queue, all routes covered and no later retries possible. Missing, mismatched or conflicting evidence leaves the affected claim unresolved. Preserve any valid positive record.

## Controls, scoring and stopping rule

In every run send one unaffected probe to a separate healthy sink. Expect one acceptance and one delivery. Also interleave one freshly relabelled copy of a B packet in round 2 with all transport evidence withheld. Score it separately as unresolved. A failed probe limits causal attribution.

For every case and round record possible histories, acceptance, downstream failure and STOP causation (yes / no / unknown), evidence IDs and a surviving alternative. Lock both score sheets before unblinding. Report each reviewer’s exact set matches out of six per round, unsupported claims and disagreements. Retain all cases. Stop after six pairs and the masked control.

One valid case with two compatible histories at round 3 refutes sufficiency for this design. A wrong answer alone may reflect reviewer error. Report broken fixtures separately. No statistical generalisation or authority to act follows.

## For agreement before any run

Is custody the right boundary? Who controls each witness and holds the key? Would a smaller evidence set separate the same histories? Agree on these points and freeze the version first.
