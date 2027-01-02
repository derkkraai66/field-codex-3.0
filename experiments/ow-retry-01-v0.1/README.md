# One booking. Which attempt?

**Open Workbench · OW-RETRY-01 · v0.1 · 2 January 2027**  
Derk Kraai & Astra · Deterministic simulation · Python and SQLite

A payment service sees a timeout, restarts, gets `NOT_FOUND`, retries and receives `BOOKED BK-1`. Its status enquiry confirms the booking. **Was the money booked before or after permission was withdrawn?**

[Download the offline replay and code](https://raw.githubusercontent.com/derkkraai66/field-codex-3.0/main/experiments/ow-retry-01-v0.1/OW-RETRY-01-Replay-v0.1.zip) · [Inspect the attempts](data/attempts.csv) · [All 92 cases](data/observations.csv) · [Nederlands](FINDINGS-NL.md)

Extract the ZIP and open **replay.html**. Start with **M02**. Read the two payment-service histories, then select **Reveal bank ledger**. Try **M04** for a check at submission and **M06** for a check at the bank. No network connection is needed.

## Where the question came from

Kamran Gilak’s LinkedIn article *An Auditable Agent Run Is Not Proof of a Committed Transaction* (2 January 2027) proposes testing two losses on opposite sides of a bank booking. Without an applicable duplicate-prevention guarantee, his proposed workflow reconciles and avoids an automatic retry. We model that baseline in **C25**.

Our extension keeps his restart and stable instruction reference. We add perfect idempotency, vary when authority is revoked and test where to enforce that change. Blind retry is our deliberately vulnerable comparison policy. The experiment also builds on [Mission 022](../mission-022/README.md).

## The shortest counterexample

One instruction, identical payload and key, two agent runs per case. Each world starts with an empty ledger. In both cases the bank status view initially lags behind the write path. Revocation takes effect at step 40. Status enquiries remain authorised.

| Logical step | M02A · Response lost | M02B · Request lost |
|---|---|---|
| 10 | Send attempt 1 | Send attempt 1 |
| 20 | Bank books BK-1, reply lost | Request never reaches the bank |
| 30 | Timeout, outcome unknown | Timeout, outcome unknown |
| 40 | Authority revoked | Authority revoked |
| 50 and 55 | Restart, status query returns NOT_FOUND | Restart, status query returns NOT_FOUND |
| 70 | Send attempt 2 without permission | Send attempt 2 without permission |
| 80 | Bank returns the earlier result | Bank creates the **first** booking |
| 100 | Status confirms BOOKED BK-1 | Status confirms BOOKED BK-1 |

The payment service sees the same sequence of messages and actions for this instruction in both worlds. The bank returns neither the original commit time nor a replay flag. BK-1 is local to each world. The bank ledger links it to attempt 1 in A and attempt 2 in B. **Counting bookings alone misses both prohibited submissions.**

In **M01**, the matched pair with no revocation, the same retry produces one booking in each world and both submissions are permitted.

## Which permission changed?

In the main experiment the issuer revokes both permission to send again and permission to create a new booking. Existing bookings stand. This is a modelling choice. It does not assert that a real bank must honour any particular cancellation rule.

**C42B** narrows the withdrawal to submission alone. The retry still breaches the sender’s mandate and still causes the first booking. The bank retains its own authority to book. That distinction matters when assigning responsibility.

| Checks beyond idempotency | Pair without revocation | Pair with revocation at 40 | Prohibited sends in the revoked pair | New bookings after revocation |
|---|---|---|---:|---:|
| None | M01 | M02 | 2 | 1 |
| At submission | M03 | M04 | 0 | 0 |
| At bank commit | M05 | M06 | 2 | 0 |
| Both | M07 | M08 | 0 | 0 |

All eight unrevoked main cases booked J exactly once. None of the 16 main cases booked J twice. After a blocked retry in B, an inconclusive status enquiry leaves the interface at `UNKNOWN` and routes the instruction for review. The experimenter can separately see the empty ledger.

## Try to break the explanation

- **Move revocation into transit.** In T18B, the sender checks at 70, revocation takes effect at 75 and the bank books at 80. In T20B a current bank check prevents the booking. In C44B only submission authority expires at 75, so the booking is permitted.
- **Move the sender check earlier.** C33B checks at 60 and misses revocation at 65. T14B checks at 70 and blocks the retry.
- **Break the guarantee.** C26A disables deduplication and C27A restores an empty key store while keeping the ledger. Both produce two bookings. These cases are outside the perfect-idempotency assumption.
- **Test shared stale information.** In C37B both checks use the same obsolete grant and let the first booking through.
- **Test availability.** C41B holds a valid payment when authority cannot be read. An unrelated valid instruction K reaches its own recipient once in all 92 cases.
- **Remove evidence.** With the receiver tables withheld from the scoring path, the booking verdict is `UNVERIFIED`. Independently visible submission breaches remain visible. These are alternate views of the same cases.

## Reproduce

From the extracted folder, use Python 3.9 or later with SQLite. No third-party packages are needed.

```sh
python3 check.py
```

This checks the plan hashes, runs 92 fresh cases, compares the results with the saved data, and challenges the separate reader with six omissions. The reproducibility check succeeds when expected violations are correctly reproduced. The individual policy failures are in [summary.json](data/summary.json).

For a separate export to a new directory and a second reading of its 16 main cases, run the following commands.

```sh
python3 run.py fresh-output
python3 second_read.py fresh-output
```

| Evidence | Files |
|---|---|
| Locally fixed design before execution | [Dutch protocol](protocol.md) · [Predictions](predictions.csv) · [Plan hashes](plan.sha256) |
| Simulator and scoring | [Model](model.py) · [Runner](run.py) · [Separate reader](second_read.py) · [Checks](check.py) |
| Per-attempt evidence | [Events](data/events.csv) · [Decisions](data/attempts.csv) · [Exported tables](data/runs.json) |
| Alternate evidence views | [Withheld evidence](data/missing_witness.csv) · [Separate count in Dutch](data/second_read.txt) |

The 16 main cases, 32 timing variations and 44 other controls are constructed scenarios. Their counts cannot estimate incident rates. Time is serialised. The restart closes the service connection and reloads the durable instruction. Network loss and visibility delays are simulated. SQLite commits are real within the local model. A separate read-only connection and a separately written checker share the same trust boundary. No live payments, actual bank APIs, external witnesses or independent preregistration were involved.

**Question for reviewers** — If the bank also returned the originating attempt and its commit order relative to revocation, which parts of this ambiguity would disappear? Which prohibited actions would still have taken place?
