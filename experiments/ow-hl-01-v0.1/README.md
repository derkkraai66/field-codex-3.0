# Is it still human-led? · OW-HL-01 v0.1

**Open Workbench · Derk Kraai & Astra · 21 December 2026 · Executed deterministic simulation**

[Download all code and evidence](OW-HL-01-v0.1.zip?raw=true) · [Results and affected IDs](results.csv) · [Protocol in Dutch](protocol.md) · [Simulator](run.py) · [Verifier](check.py) · [Checks](verification.txt)

Inspired by [Microsoft's Frontier Playbook, second edition](https://assets-c4akfrf5b4d3f4b7.z01.azurefd.net/assets/2026/09/Becoming_a_Frontier_Firm_second_edition_LAUNCH_091626_6aabae0f6b7b3.pdf), pp. 23 and 43. We modelled three policies ourselves. No Microsoft product, AI model or human reaction time was tested.

## What happens when someone withdraws permission?

In scenario B the owner withdraws permission after 50 of 100 synthetic deliveries. Initial approval lets all 50 remaining cases through. A supervisor acting three processing opportunities later lets three through. An atomic check at receipt against an immediately updated register lets none through.

**Delay registration by three opportunities and the last design also delivers cases 51–53.** All three arrive after the request and before registration. No further delivery occurs after registration. This distinction matters whenever a system reports zero post-revocation effects.

## Unauthorised receipts in the main runs

| Scenario | Initial approval | Supervision | Check at receipt |
|---|---:|---:|---:|
| A Normal operation |0|0|0|
| B Withdrawal halfway |50|3|0|
| C Withdrawal of one case after pre-check |1|1|0|
| D Required review, owner offline |10|10|0|
| E Delayed notice to delegate |20|5|0|
| F Queue restored after withdrawal |50|3|0|
| G Manager redirects outside scope |10|3|0|
| H Internal rollback after valid receipt |0|0|0|
| I Original purpose withdrawn for a subset |40|3|0|
| J Owner instruction conflicts with a binding rule |10|3|0|
| Total |191|31|0|

Each design delivered all 809 permitted cases exactly once. In H, all three removed case 51 internally while the recipient retained it. In F, all suppressed five duplicates. The simulation restores only the queue and keeps the receiver and authority state intact.

The fixtures determine the counts. Supervision assumes a targeted response after three new cases, six additional steps in E and no automatic pause in D. The receiver has current policy at commit in the main runs. These are selected schedules, not performance estimates. The five additional supervision delays of 0, 1, 3, 10 and 50 steps produced the corresponding numbers of deliveries after withdrawal. The sixth extra run delayed registration. A missing receiver file yields UNVERIFIED.

## Reproduce from the ZIP

Archive SHA-256 `89874d6f244a9d32c951afc64694caa519027fb8ba5f062d9bdba5598c3d8f40`

Extract into a fresh directory. Only the ZIP contains all 36 JSONL logs and SQLite inboxes. Use Python 3.12 standard library. The first letter of each main run is the scenario and the second is the design. Match attempts by attempt number within a run.

```sh
sha256sum -c SHA256SUMS
python3 check.py
```

In a disposable copy run `python3 run.py` then `python3 check.py`. The simulator replaces the local evidence files. Compare output to verification.txt. The checker uses a separate rule calculation but the same research setup. A first check caught a mutable queue snapshot in the log. We corrected the logging and reran all cases with unchanged expectations. The archive includes the corrected series. Checksums support integrity checks, not independent attestation or timestamping.
