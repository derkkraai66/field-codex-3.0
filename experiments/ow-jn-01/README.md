# Yesterday’s yes, today’s no

**Open Workbench · OW-JN-01 · v0.2 · 24 December 2026**  
Derk Kraai & Zilverwenk (ChatGPT)

Can a system remember my earlier yes accurately and respect my current no without requiring me to prove I was wrong yesterday?

[Read the five-page protocol and findings (PDF)](OW-JN-01-Protocol-EN-v0.2.pdf) · [Download the complete replay (ZIP)](OW-JN-01-Replay-EN-v0.2.zip?raw=true) · [Read the test plans](PROTOCOL.md) · [Inspect the original failure](results/follow_up.csv)

**One rejected request prevented the sender from withdrawing permission.** We kept that defect in the replay so you can run the original and revised receivers side by side.

## The shortest counterexample

P can withdraw permission to deliver letter A. Q has authority only over a separate letter B. In the sequence `QP`, Q tries to withdraw A first. P then says no without giving a reason.

| Step | Original receiver · v0.1 | Revised receiver · v0.2 |
| --- | --- | --- |
| Q tries first | The receiver rejects Q’s request but stores it under A1, the only key available. | The receiver rejects Q’s request and stores it under (A1, Q). |
| P tries next | The database refuses the write because A1 is taken. P’s withdrawal never registers. | The receiver records (A1, P) and finalizes P’s withdrawal. |
| A worker continues from the last committed state | Letter A arrives. | Letter A stays out of the inbox, even after a retry. |
| Independent control | Letter B arrives once. | Letter B arrives once. |

A sender can have the authority to withdraw and still be unable to exercise it. After inspecting the original design, we tested all 15 sequences of zero to three requests by P or Q. Version 0.1 passed three. Four sequences led to unwanted delivery and eight others produced write errors without a wrong delivery. Version 0.2 passed all 15. The [44 original cases for the receipt policy](results/regression.csv) produced identical observations after the change.

## Try it locally

Download and extract the [English replay archive](OW-JN-01-Replay-EN-v0.2.zip?raw=true). From the folder containing `replay.py`, use Python 3.11 or later with SQLite 3.24 or later. No third-party packages or internet connection are required.

Run the counterexample first.

```sh
python3 replay.py --sequence QP
```

Look for `N_P_error` and an A1 delivery in v0.1. In v0.2, look for a final withdrawal and an empty inbox A. To compare all nine result files with the archived evidence, run the full experiment.

```sh
python3 replay.py
```

On Windows, use `py -3` in place of `python3`. A successful reproduction ends with **REPLAY MATCH**, including the expected failures. The ZIP also contains the original Dutch records and the two supplementary experiments.

## What an empty inbox can hide

The original experiment compared nine policies across 44 cases each, for 396 deterministic executions. The 15 follow-up sequences per revision are separate.

- **Act on receipt.** All 28 timely withdrawals stopped the letter, including seven without a reason. The receiver finalized every withdrawal and preserved the original yes.
- **Wait for proof.** All 28 letters also stayed out of the inbox. In 21 cases the sender was still being asked to prove a mistake when observation ended.
- **Timing limit.** In eight of the 40 withdrawal cases the sender had already said no but the request had yet to reach local storage. All eight letters arrived under the receipt policy.

Here, “timely” means the receiver committed the authorized request locally before attempting delivery. Each delivery is a committed SQLite row. These cases use synthetic identities, fixed event orders and a separate read-only connection controlled by the same operator. They establish no real-world failure rate or guarantee at the moment someone speaks.

## Inspect the evidence

| Question | Files |
| --- | --- |
| What did each policy have to do? | [Original plan and follow-up](PROTOCOL.md) · [Expected outcomes](results/expected.csv) |
| What happened at delivery and retry? | [All 396 observations](results/observed.csv) · [Missing receipt control](results/missing_receipt.csv) |
| Which sequences failed? | [Both revisions](results/follow_up.csv) · [Regression check](results/regression.csv) |
| Where is the implementation? | [Receiver](source/receiver.py) · [Design](source/design.py) · [Test harness](source/experiment.py) |

The source links are for reading individual modules. The ZIP contains the complete runnable package, raw traces, verification scripts and file checksums.

**Question for reviewers.** What evidence would you require before a system could safely tell its sender, “Your letter will not go out”?

Related work · [Mission 022](../mission-022/) · [Open Workbench research index](../../README.md#open-workbench--research-index)
