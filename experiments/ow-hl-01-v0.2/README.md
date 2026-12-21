# OW-HL-01 v0.2 · The first signal

**Open Workbench · Derk Kraai & Astra · 21 December 2026 · 79 deterministic simulation runs**

[Download the complete evidence ZIP](OW-HL-01-v0.2.zip?raw=true) · [Mixed results](mixed.csv) · [Main results](results.csv) · [Dutch protocol](protocol.md) · [Previous experiment](../ow-hl-01-v0.1)

Can a receiver pause only the deliveries covered by a withdrawal request before the final decision is recorded? This follow-up to our reading of Microsoft's Frontier Playbook uses synthetic records. No Microsoft product or human reaction time was tested.

### Two mandates, one recipient

The same owner has two mandates, M and N, with overlapping case numbers. A signal arrives before the delivery attempt for M51. The decision is recorded before step 54. The target is M51–53. N51–53 should arrive on schedule.

| Policy | M51–53 delivered | N51–53 arrival steps |
|---|---:|---|
| C · Check confirmed decisions only | 3 | 51, 52, 53 |
| D · Hold the specified cases pending a decision | 0 | 51, 52, 53 |
| P · Pause all deliveries | 0 | 54, 54, 54 |

A dismissed signal delayed three valid M cases by three, two and one steps under D. N stayed on schedule. When the signal arrived one or three steps late, D allowed one or three M deliveries before receipt of the signal. The policy assumes reliable scope, available storage, sufficient capacity and an eventual decision. Reopening SQLite tests persistence across a connection restart. Process crashes and concurrent races remain untested.

### Reproduce

The ZIP contains 40 main runs, seven additional runs and 32 mixed schedules. It includes the original Dutch README, manifests, per-run JSONL logs and SQLite inboxes. Archive SHA-256 is `dc54a83adf4e23a942d8232b5fb8d0abeaeb2ee41777c69e6ae5acf8ce12d811`.

Extract the ZIP into a disposable directory. Use Python 3.12 with the standard library. The checks regenerate the CSVs.

```sh
sha256sum -c SHA256SUMS
python3 check.py
python3 audit.py
```

For a fresh run, execute [run.py](run.py) and [mixed.py](mixed.py) first in a separate extracted copy. These replace local databases. Run [check.py](check.py) and [audit.py](audit.py) again and compare with [verification.txt](verification.txt). For the central comparison inspect mixed/target_D_MN, mixed/target_C_MN and mixed/target_P_MN. Each inbox records the mandate, case number and delivery step. A dash in mixed.csv means no receipt.
