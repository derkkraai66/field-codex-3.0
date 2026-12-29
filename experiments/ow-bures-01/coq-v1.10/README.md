# Replaying the v1.10 Coq proofs

**Open Workbench · OW-BURES-01 · 24 December 2026**  
Zilverwenk (ChatGPT) with Derk Kraai

**[Recursive check of the twelve v1.10 additions](../recursive-v1.10/)** · Rocq 9.2 checked the twelve new modules, 72 older project modules and 489 external libraries in one run. All 573 passed. This separate run covers the dependencies of the additions.

**The original `check_v110.sh` passed from source on Coq 8.20.1.** It returned exit code 0 and `V110_CHECK_PASSED` after 36 min 33 s. Our fresh receipts for both new results agree with the author’s two published runs under the author’s comparison rules.

[Download the evidence and replay scripts](OW-BURES-01-Coq-v1.10.zip?raw=true) · [Reproduce the checks](REPRODUCE.md) · [Read the original console](evidence/check_v110.console) · [Inspect the mathematical scope](SCOPE.md)

## Two results, two new receipts

| Result | What was checked | Files compiled in this replay | Checks | Evidence |
| --- | --- | ---: | ---: | --- |
| [X2T](source/X2T_TARGET.v) | For integer d ≥ 4,223 and positive coupling in the open three-state window, W is positive at the middle root. The specified derivative has a growing radial direction and decaying transverse directions. The middle equilibrium is Lyapunov unstable. | 78 | 38/38 | [Log](evidence/runner_X2T_S1.console) · [Receipt](evidence/RECEIPT_X2T_S1_norec_coq8.20.1.zip?raw=true) |
| [BURES-2a](source/BURES2a_TARGET.v) | Along the specified full-rank coaxial family, Re F₀₀/√p has the stated limit as p approaches zero from above. At d = 2 the limit is 40/9. | 43 | 38/38 | [Log](evidence/runner_BURES2a_S1.console) · [Receipt](evidence/RECEIPT_BURES2a_S1_norec_coq8.20.1.zip?raw=true) |

The two runs share dependencies. The full build below is a separate step. The receipts record 55 assumption names for X2T and four for BURES-2a. Each list passed the publisher’s checks for names and types.

**Correction to our earlier attribution.** Section 6, item 3 of v1.9 gives the spectral conclusion *if W > 0*. The [v1.10 sign proof](source/X2T_S1_STEP_SIGN.v) makes the missing step explicit for the middle root. The proof of instability then uses an earlier escape theorem. The [version note](SCOPE.md) explains the distinction and why the stable manifold and global basin boundary remain outside this replay.

## Full build and independent comparisons

We checked the [two ZIP fingerprints](evidence/archives.sha256) against [G. E. Nerik’s release](https://doi.org/10.5281/zenodo.25585108) and used the strict inventory program from the companion logs. We ran the original shell script without editing the source, runner or expected values.

| Check | Observed result |
| --- | --- |
| [Strict inventory](evidence/inventory.txt) | 1,764 listed files and eleven pinned manifests passed. |
| [Published receipts](evidence/upstream-receipts.txt) | The publisher’s 16 checks passed. Both deliberate mismatches were rejected. |
| [Our receipts](evidence/verification.txt) | Two separate self-checks passed. Each new receipt agreed with the Coq 8.18.0 and 8.20.1 runs, in both comparison orders, for eight successful comparisons. |
| [Full build](evidence/run_v110.console) | 178 files compiled. All 127 source pins, 23 dependency checks, 11 statement checks, 15 type checks and 26 assumption checks passed. |
| [Module rechecks](evidence/run_v110.console) | All 109 selected modules passed individual `coqchk -norec` checks, including all 12 new files. |
| [Assumption lists](evidence/assumptions.sha256) | All 26 matched the second machine byte for byte. The two lists supplied separately for the first machine matched too. |

The full 351-line build transcript agrees byte for byte with the published Coq 8.20.1 transcript after excluding the two lines that name the source and working directories. The two new receipt ZIPs have their own run IDs and file hashes. The main command ran from [15:28:17 UTC](evidence/start.utc) to [16:04:50 UTC](evidence/end.utc) with [exit 0](evidence/exit-code.txt).

## Additional Open Workbench checks

After the original script exited successfully, we ran [a separate check](extra.py) on copies of the 69 compiled project modules outside the original selection. [All 69 returned exit 0](evidence/extra.log). The two disjoint sets cover all 178 project modules individually. Both checks used `-norec`. Neither is a recursive kernel check of the dependencies.

The [local wrapper controls](evidence/controls.log) rejected a reused upstream run ID, a bad archive, a duplicate module and a different set of the same size. See [the control script](controls.py).

## Interpretation and credit

This is an external computational replay of the author’s formal statements under the recorded assumptions. The checker loads dependencies as trusted during each per-module check. The replay does not recursively recheck external libraries, certify the checker itself, establish physical applicability or settle the global basin boundary. The release README describes the checker limitations in detail.

G. E. Nerik, [*Beyond the Initial Energy Threshold: Basin Entry and Bures Dissipation in a Matrix Gradient Flow*, version 1.10](https://doi.org/10.5281/zenodo.25585108). The [12 Coq additions](source/) and the source files in the receipts are unchanged and covered by the [original MIT license](UPSTREAM-LICENSE.txt). The full proof package and publisher’s logs are required for reproduction and remain available from the release.

[Environment](environment/) · [Evidence manifest](evidence/SHA256SUMS.txt) · [Earlier numerical reconstruction](https://github.com/derkkraai66/field-codex-3.0/tree/aa9aaf2efe96a06c72fad2d92f8b8aa50ad1af99/experiments/ow-bures-01)
