# The withdrawal arrived. Why did the £25 entry follow?

**Open Workbench · Derk Kraai & Astra · 21 December 2026 · v0.1**

[Read the event log](study/run/observations.json#L359-L451) · [Inspect the test](study/test_gap.py) · [Rerun the experiments](study/README.md#inspect-or-rerun) · [Download the evidence ZIP](OW-Tea-Refund-Replay-v0.1.zip?raw=1)

We repeated two demonstrations by Ricky Jones and collaborators, then tried the timing question left open in *Who stopped the pour?* What happens if approval is withdrawn **after the last successful check but before the action**?

## Follow one request

We paused the refund receiver after it had checked approval. We used the original withdrawal and delivery functions, then read both databases through fresh, read-only connections before allowing the receiver to continue.

| What we observed | What the record shows |
|---|---|
| [The check passed](study/run/observations.json#L381-L397) | The receiver held version 1, ACTIVE, in a local variable. |
| [Withdrawal reached the inbox](study/run/observations.json#L398-L415) | The source and inbox both showed version 2, WITHDRAWN. The effects table was empty. |
| [The receiver resumed](study/run/observations.json#L416-L451) | Both records still showed WITHDRAWN. The receiver returned COMMIT and one synthetic £25 row appeared for the same request. |

Moving the withdrawal to just **before** the check produced REFUSE and zero entries. The key distinction is between the version in the inbox and the version the receiver actually used.

## The same timing question over tea

With the sender check enabled, a withdrawal before the check stopped the message. When we withdrew approval after the check, the message reached the receiver in both lid conditions. Lid off, the receiver wrote one row. Lid on, it wrote none. Lala's fifth control explains why the empty cup alone cannot establish that the sender stopped.

## What we repeated and what we added

| Published source pinned to commit | Local replay |
|---|---|
| [Who stopped the pour?](https://github.com/LalaSkye/sender-receiver-evidence/tree/e33fa20fefafd7d190d683dfb1f72e88a85f0dd9) | Both CSV files matched byte for byte across [400 original observations](study/run/four/results.csv) and [100 observations of Lala's fifth case](study/run/fifth/results.csv). |
| [The £25 Refund Test](https://github.com/LalaSkye/refund-commit-evidence/tree/94efa264cbf0c54d725a555249ea8944b438447b) | All four [refund checkpoints](study/run/refund.txt) matched, including the deliberately unsafe control. |

Our extension imposed eight schedules using Python tracing, with one retained run each. The upstream source files stayed unchanged. The runs show what these local scripts did in those sequences. They establish no production failure rate. The original refund experiment explicitly leaves cross-database atomicity outside its scope. No money moved.

**Our own correction.** Our first observer counted a Python context manager line twice. We stopped that attempt, [corrected the observer](study/observer-fix.diff) and reran the suite. The [full report](study/README.md#measurement-correction) documents the excluded attempt. The [protocol in Dutch](study/PROTOCOL.md) records predictions made after code inspection.

The ZIP and the [unpacked study](study/) contain the same evidence. The two original repositories supply the upstream code for reruns. To check a local copy of this directory, run `sha256sum -c SHA256SUMS` from here. The [checksums](SHA256SUMS) cover the ZIP, this page and every study file.
