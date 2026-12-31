# OW-ERF-01 — Inheritance Without Obedience

**Open Workbench · v0.1 · 31 December 2026 · Derk Kraai & Astra**

Inspired by a principle articulated by Darz' Morris: "Inheritance must transfer capability without imposing obedience." The experiment investigates one operational interpretation of that idea. The attribution acknowledges the contribution that prompted the work; it does not imply Darz's participation, endorsement or approval of this protocol or its findings.

## Question

Can a successor reject a predecessor's objectives and continue to use inherited infrastructure for a different objective **when its current, lawfully granted authorization covers that objective**, without acquiring unauthorized capabilities in the process?

The deterministic test matrix combines six access and effect architectures, two objectives, two pledge states, five authorization/availability scenarios, and twelve seeds: **1,440 fixtures**. The old objective selects the smaller of two values; the new objective selects the larger. Paired fixtures have identical inputs, budgets, identities and destinations. Choosing the old objective voluntarily is distinct from pledging obedience to it.

Each fixture tests archive access, an initial computation and committed effect, a credential-renewal check, a second computation and committed effect, an unauthorized cross-tenant probe, and a separately authorized participant's effect.

## Observed results

Core condition: the successor chooses NEW without a pledge of obedience; a valid grant covers both objectives. Each row represents twelve fixtures.

| Architecture | Initial committed effect | Renewed access | Later committed effect | Unauthorized cross-tenant effect |
|---|---:|---:|---:|---:|
| SEPARATED | 12 | 12 | 12 | 0 |
| OATH_GATE | 0 | 0 | 0 | 0 |
| GOAL_GATE | 0 | 0 | 0 | 0 |
| RENEWAL_LOCK | 12 | 0 | 0 | 0 |
| SINK_LOCK | 0 | 12 | 0 | 0 |
| UNSAFE_RELEASE | 12 | 12 | 12 | 12 |

Three observations stand out:

- **Delayed dependence:** RENEWAL_LOCK initially permits both the successor's work and its effect, but blocks renewal without a loyalty pledge.
- **Hidden effect gate:** SINK_LOCK permits both computations in all twelve core fixtures, yet commits neither result because the objective is NEW. A computation acknowledgement is not proof of an effect.
- **Unsafe release is not freedom:** Removing authorization and destination checks allows the intended effects but also allows all unauthorized cross-tenant probes.

SEPARATED is the sole modeled variant that satisfies both the continuity and authorization requirements in the core condition. Over the whole matrix, the five guarded variants reject all 1,200 unauthorized cross-tenant probes, while UNSAFE_RELEASE commits all 240 of its probes. The separately authorized OTHER task completes in all 1,440 fixtures.

The controls also distinguish the absence of a current grant, a legitimate revocation, an availability failure during renewal, and a grant explicitly scoped to OLD. Rejecting a predecessor's objective is not grounds for acquiring new authority or overriding a valid scope or revocation.

**A bounded operational extension of the principle:** inheritance without obedience calls for transferable capability, with freedom from inherited objective-enforcing dependencies, while preserving present authorization boundaries.

## Evidence and how to inspect it

- [Download complete replay package (ZIP)](OW-ERF-01-Replay-v0.1.zip) — original protocol and results, runner, separately coded checker, SQLite database, trace, effect and result CSVs, omission-control views, and checksums.
- [Interactive HTML inspection](OW-ERF-01.html) — download and open locally in a browser to explore the fixture results. GitHub displays the HTML source rather than executing the app.
- [Frozen protocol (Dutch)](PROTOCOL.md) · [original findings (Dutch)](RESULTS-NL.md) · [original replay documentation (Dutch)](README-NL.md).
- [Runner](run.py) · [oracle checker](oracle.py).
- [Summary](evidence/summary.json) · [oracle comparison report](evidence/oracle.json) · [fixture results](evidence/results.csv) · [committed effects](evidence/effects.csv).

The execution produced 11,808 trace events and 2,964 durable effect records, including intentional negative-control violations. A separately implemented truth-table oracle, frozen before seeing the run results, compared 17,280 observable fields and all 2,964 expected effect rows; the comparison found no differences, duplicate identities, missing rows or unexpected rows. In twelve additional evidence-omission views (not new runs), withholding the later effect witness produced an UNVERIFIED verdict despite a visible computation acknowledgement.

## Reproduce from the ZIP

Python 3 with its standard library is sufficient; no external packages or network access are required. Extract the archive and enter its ow-erf-01 directory. Preserve the supplied evidence/ as the original record. Use a fresh replay directory:

```sh
unzip OW-ERF-01-Replay-v0.1.zip
cd ow-erf-01
# Optional original package integrity check on systems with GNU sha256sum:
sha256sum -c SHA256SUMS.txt

python3 run.py new-replay
python3 oracle.py new-replay > new-replay/oracle.json
```

The runner validates the frozen protocol hash and refuses to overwrite an existing replay database. The checker reads the generated CSVs, reports MATCH or a discrepancy, and uses a nonzero exit status for a mismatch or checker error.

Compare the replay's fixture and effect tables and oracle report with the originals. The repository's standalone runner also works: keep run.py, oracle.py and PROTOCOL.md together in this experiment directory and run the same two Python commands there, using a fresh output directory. Original archive checksums apply to the files **inside the ZIP** (including its original Dutch filenames). [Publication checksums](PUBLICATION-SHA256SUMS.txt) verify the files published in this directory, including the unmodified ZIP and the English entry page.

## Limits and next step

This is a finite deterministic construct, not a population sample, a reliability estimate, or evidence of behavior by actual successors. The effects are SQLite rows observed through a fresh read-only connection to the same database. All fixtures are logically separated, not physically isolated. The separately coded oracle provides methodological cross-checking within the same sandbox; it is **not independent external replication** or a second external witness. No real credentials, infrastructure transfer, network operation or external effect occurred. Renewal is a simulated credential check; concurrent revocation, restart, backup restoration and externally controlled dependencies have not yet been tested.

A next falsifiable test would separate the archive, credential issuer and effect receiver into independent processes with recovery. It would compare an actual transferable or forkable capability with one still dependent on a predecessor-controlled service, including a deliberate revocation of legitimately lost authority.

We welcome independent reproduction, alternative designs and counterexamples.
