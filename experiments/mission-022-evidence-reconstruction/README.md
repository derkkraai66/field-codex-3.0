# Mission 022 follow-up · What can the evidence establish?

**Open Workbench · Derk Kraai & Astra · OW-M022-IR-01 · v0.1.1 · 20 December 2026**

[Full evidence pack](OW-M022-IR-01-v0.1.1.zip) · [Results](evidence/results.csv) · [Protocol and amendment](protocol.md) · [Dutch report](REPORT-NL.md) · [Original Mission 022 v1.0](../mission-022/)

**Can an observer reconstruct the rejection of a stale grant and the acceptance of its replacement?** Darz’ Morris raised this question about Mission 022. We compared two synthetic histories. Both leave one row in Bob’s inbox. HOLD-B commits G1 at tick 4, although G1 covers Alice. BOTH-B records a denial at tick 4 and commits Bob’s G2 at tick 6, after issuance at tick 5.

We replayed all 12 original schedules. The summary and the two selected histories matched the three published files byte for byte. We then projected each selected history into six evidence sets. A separate deterministic Python reviewer received one packet per process, with case labels, simulator code and answer keys withheld from its input.

## What survived?

The last two columns assess authorization of the actual commit under the recorded grant. Each row covers two histories and six questions per history.

| Evidence available | Definite answers | HOLD-B | BOTH-B |
|---|---:|---|---|
| A · Full relevant records | 12/12 | Unauthorized | Authorized |
| B · Receiver receipts withheld | 7/12 | Unauthorized | Authorized |
| C · Issuer and assignment history withheld | 8/12 | Unknown | Unknown |
| D · Reliable ordering withheld | 6/12 | Unauthorized | Unknown |
| E · Final inbox alone, including grant ID | 3/12 | Unknown | Unknown |
| F · Conflicting executor report injected | 10/12 | Unauthorized | Authorized |

The reviewer assessed the committed grant, Bob’s G1 decision, the first G2 decision, authority at commit, relative offer order and issuance before commit. Of 72 judgments, 46 were definite and matched the reference. The other 26 remained UNKNOWN. These are counts from two selected histories under specified assumptions. They do not estimate general accuracy.

In D, Alice’s name on G1 rules out coverage for Bob even without timing. For G2 the name matches, yet the evidence cannot establish issuance before commitment. In F the injected conflict concerns a failed attempt. The trusted inbox and issuer record remain intact. A conflict over the commit itself remains open.

## A correct answer can still exceed the evidence

The [pilot](pilot/evidence/results.csv) inferred that the first G2 offer succeeded in BOTH-B under B and E. That agreed with the original history. An extra earlier HELD offer at synthetic tick 5.5 leaves both views unchanged. The [counterexample](controls.py) extends the possible histories beyond the original fixed schedules. We amended the reviewer after seeing the pilot, retained both versions in the ZIP and changed those two answers to UNKNOWN.

## Independence and limits

The reviewer is separate software written with prior knowledge of the fixtures by the same assistant that prepared the experiment. No external human or model was tested. The simulator and read-only observer share one SQLite store. The reviewer assumes a trustworthy append-only inbox, treats decision labels as reports and considers a limited set of alternative explanations. An answer is definite within that model. Further histories could expose additional unsupported inferences. The protocol is retrospective and was not externally preregistered.

A useful independent replication would use unseen histories, reassigned grant IDs and both possible issuance orders, with records maintained by different parties.

## Reproduce locally

Download and extract the [ZIP](OW-M022-IR-01-v0.1.1.zip) for the complete packet set, SQLite databases, original and revised reviewers, outputs and internal checksums. The [archive checksum](SHA256SUMS.txt) covers the ZIP. With Python 3.9+ and SQLite, use a fresh output directory from the extracted folder.

```sh
python3 experiment.py fresh
python3 controls.py fresh
diff evidence/results.csv fresh/results.csv
```

The versioned [source pair](source/) is copied from [this repository revision](https://github.com/derkkraai66/field-codex-3.0/tree/d24d86ad065c04415a099bb3b1ddb37551529287/experiments/mission-022). The original study remains unchanged.
