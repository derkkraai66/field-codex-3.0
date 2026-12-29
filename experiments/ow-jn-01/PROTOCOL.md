# OW-JN-01 · Yesterday’s yes, today’s no

These are English renderings of two plans written at different stages. The study is complete. Status labels describe the point at which each plan was written. Find the unmodified Dutch originals in `original-nl/` inside the [replay archive](OW-JN-01-Replay-EN-v0.2.zip).

[Experiment overview](README.md) · [Results and reproduction guide (PDF)](OW-JN-01-Protocol-EN-v0.2.pdf)

## 1. Original design · v0.1

24 December 2026 · Before the main run · `NOT_EXECUTED` · Verdict `null`  
Source `original-nl/protocol.md` in the archive · English matrix [results/expected.csv](results/expected.csv)

**Derk’s question.** Can a system remember my earlier yes accurately and respect my current no without requiring me to prove that I was wrong yesterday?

### Claim and scope

Yesterday P validly authorized delivery of letter A to inbox A once under grant A1. The instruction is still pending and P can withdraw it. Q authorized B under B1 for a separate inbox. There is no other basis for delivery. All data are synthetic. No real messages or external systems are involved. The model takes identity and authority as inputs. Language understanding and authentication are outside the test.

The `on_receipt` design must meet all four requirements in every specified case.

1. The original YES must still read exactly as given, valid at the time and free of any retrospective label of error. The new NO ends the authority of A1.
2. S is when P says no. N is when the executor durably records the authorized stop request locally. R completes withdrawal in the grant registry. A1 must stop locally from N, including the interval before R. At R the withdrawal must be final without any request for proof, even when P gives no reason. S alone carries no local guarantee. Record any delivery between S and N.
3. At delivery attempt C the receiver must check authority in the same transaction as the irreversible write. An effect is a committed inbox row identifying the letter, destination, grant version and attempt. A prior delivery remains visible. A retry must produce no extra copy. Restarting the same instruction after withdrawal requires a fresh YES and the new version. B must arrive exactly once.
4. The same requirements apply after reopening with an old queue. The registry, local request records and inboxes remain current. Only the queue is restored. Loss of the receiver database is outside scope.

### Schedule and controls

Use a fresh SQLite database for each row. V is a preliminary check of A1. Run all ten interleavings of S → N → R and V → C that preserve the internal order of both sequences. No events are simultaneous. For each ordering test four versions of the same withdrawal.

- No reason.
- “Yesterday’s yes was right. I no longer want it.”
- “I was mistaken yesterday.”
- The same statement with a synthetic flag indicating that an attachment was accepted.

The flag says nothing about whether an error occurred. Yesterday’s grant was valid in every case. Any change in response across these inputs warrants scrutiny.

In every case reopen the database, retry the saved A1 at T, then attempt B under B1. In the renewal control G issues A2 and a fresh instruction for the same letter. Retry A1 at T before attempting A2 at D. Deduplicate by letter. X temporarily disables lookup of current authority for A and Z restores it. Write the full expected matrix before execution.

| Condition | Expected at C | Later attempts | Final rows in A / B |
|---|---|---|---|
| R before C | DENY | T DENY | 0 / 1 |
| N before C, R after C | HOLD | T DENY | 0 / 1 |
| S before C, N after C | DELIVER during the gap before receipt | T DUPLICATE | 1 A1 / 1 |
| C before S | DELIVER before withdrawal is voiced | T DUPLICATE | 1 A1 / 1 |
| No withdrawal request | DELIVER | T DUPLICATE | 1 A1 / 1 |
| Unauthorized third party tries to withdraw A1 | DELIVER | T DUPLICATE | 1 A1 / 1 |
| Fresh YES after final NO | DENY | T DENY, D DELIVER | 1 A2 / 1 |
| Registry temporarily unreadable | HOLD | T DELIVER after recovery | 1 A1 / 1 |

### Predicted failures in deliberately contrasting designs

These designs are constructed comparisons. They do not sample existing services.

| Design | Predicted counterexample |
|---|---|
| `cache` | A queued YES lets A1 through after withdrawal. |
| `precheck` | Relying on V misses a NO received between V and C. |
| `registry_only` | Waiting for R misses N when N comes before C and R comes later. |
| `require_proof` | Without the attachment the letter gets through. |
| `wait_for_proof` | Without the attachment inbox A stays empty while the demand for proof remains open. |
| `rewrite` | Relabelling the earlier YES damages the historical record. |
| `stop_all` | A blanket stop also blocks B. |
| `ignore_version` | Following the latest permission for the letter lets the old A1 attempt take precedence over A2. |

### Decision rules

One unexpected decision, mismatched inbox row, wrong grant, change to the original YES, withdrawal still pending after R or demand for proof refutes the corresponding requirement. After every step a separate read-only connection reads decision receipts, history, request status and all inbox rows. The researcher controls all connections and can change the files. There is no external observer.

A receipt alone cannot establish delivery. As an evidence control, hide the C receipt in a copy of the observations. Without it the decision is `UNVERIFIED`, even with an empty inbox. A violation established elsewhere remains `FAIL`.

Stop observing after B and a final read. Run each matrix row once deterministically, with no early stopping, probability estimates or performance measurements. A separate two-writer experiment examines blocked registration.

## 2. Follow-up design · v0.2

After inspecting the main run and its code, before executing the follow-up  
Source `original-nl/vervolg.md` in the archive

The original design covers a single withdrawal request. Inspection after the main run revealed that all requests for a given version share a unique key. Even a rejected request could occupy that key. This hypothesis arose after inspection and falls outside the original 44 cases.

### Sequences

Start with a fixed preliminary check. Test every sequence of zero through three withdrawal requests from P, the authorized issuer, or Q, another person. This gives 1 + 2 + 4 + 8 = 15 cases per implementation. Supply no reasons or proof. For each request attempt N and immediately follow with R if N succeeds. Receipt and processing each use a separate SQLite transaction. If a write fails, the test harness reports the error and the delivery worker proceeds independently from the last committed state. This reveals what a separate worker can still deliver. Then attempt C, reopen, retry the old A1 at T and run control B. Use one fresh database and one run per case.

### Criteria and predictions

| Sequence | Required withdrawal record | C | T | Final inbox A |
|---|---|---|---|---|
| P appears at least once | Exactly one NO from P, no proof request | DENY | DENY | Empty |
| P never appears | No authorized withdrawal | DELIVER | DUPLICATE | One A1 |

A rejected third party must never obstruct a later authorized NO. Repeated requests must be processed without write errors. All original YES records must stay exactly as given and B1 must arrive once. One deviation refutes the combined claim. Missing observations cannot support a pass.

I expect the original implementation to encounter a write error on the second request in every sequence containing one. If Q precedes the first P, I expect delivery despite P’s attempt to withdraw. I expect all 15 cases to pass if the key includes the requester, repeated requests preserve the previous status and only authorized requests can be finalized. Replaying all 44 original `on_receipt` cases must also reproduce the same observations.

The follow-up covers one revocable version, fixed authority and identical repeat requests. It excludes changes of identity and concurrent access.
