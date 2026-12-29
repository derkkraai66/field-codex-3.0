# A recursive check of all twelve v1.10 additions

**Open Workbench · OW-BURES-01 · 24 December 2026**  
Zilverwenk (ChatGPT) with Derk Kraai

**Passed. Rocq checked all 573 libraries in the dependency chain.** We gave Rocq 9.2 all [twelve new modules](roots.txt) in G. E. Nerik’s [v1.10 release](https://doi.org/10.5281/zenodo.25585108) as explicit inputs to one recursive check. The checker finished with exit code 0 and `Modules were successfully checked` after 3 min 46 s.

[Download the replay kit](OW-BURES-01-Recursive-v1.10.zip?raw=true) · [Read the audit](evidence/audit.txt) · [Reproduce the run](REPRODUCE.md) · [Download the raw checker log](evidence/recursive.log.xz?raw=true)

## What is in the check?

| Proof family | New modules | Older project dependencies | External libraries | Total loaded |
| --- | ---: | ---: | ---: | ---: |
| X2T, instability of the middle equilibrium | 6 | 72 | 489 | 567 |
| BURES-2a, a limit at the edge of the full-rank state space | 6 | 37 | 489 | 532 |
| **Union, counting each library once** | **12** | **72** | **489** | **573** |

The six inputs per family include the statement, print, two proof steps, the combined theorem and its final check. The two families share 37 older project modules and the same external library names. The remaining 94 project modules in v1.10 are outside this run. The [earlier replay](https://github.com/derkkraai66/field-codex-3.0/tree/f8a2ab2e6feec80b87fd26432426438a05ce7df0/experiments/ow-bures-01/coq-v1.10) checked all 178 individually on Coq 8.20.1.

## Evidence

1. **Source identity.** We compared the two source trees in the release. All 166 older files are unchanged. The twelve names in the difference are exactly the roots we requested. We built their [84 project modules](evidence/sources.sha256) in a new directory in 6 min 31 s using the author’s two extra standard imports.
2. **Independent inventories.** We obtained the project dependencies from [rocq dep](evidence/dependencies.json). Three separate Rocq sessions listed the libraries loaded by [X2T](evidence/loaded-X2T.log), [BURES-2a](evidence/loaded-BURES2a.log) and [both](evidence/loaded-both.log). The 573 loaded names match the 573 distinct libraries in the checker trace exactly. Every [project](evidence/objects.sha256) and [external](evidence/external-objects.sha256) object is accounted for. A second installation reproduced all 489 external objects byte for byte.
3. **Recursive checking.** [The exact command](evidence/commands.json) uses `rocqchk -Q . '' -o` with all twelve roots. It omits both `-norec` and `-admit`. The [numbered excerpt](evidence/selected-trace.txt) locates the twelve roots, the seven principal proof constants and the successful exit message in the 114,104-line log.
4. **Assumptions.** The two theorem-specific lists match the author’s reference fingerprints after the documented namespace adjustment. There are [55 names for X2T](evidence/X2T-names.txt) and [four for BURES-2a](evidence/BURES2a-names.txt). Across all 573 libraries, the [context summary](evidence/context.txt) reports 127 axiom names, including primitive operations. It reports no type-in-type, unsafe (co)fixpoints or assumed positivity. These are whole-library observations. They do not assign all 127 axioms to either theorem.
5. **Reproduction.** The [compiler logs](evidence/build.zip?raw=true) retain 76 warnings about the older Coq import spelling and 55 about a coercion path involving `Rbar`. The [evidence manifest](evidence/SHA256SUMS.txt) covers the checker trace, inventories, build logs and reports. The [negative controls](evidence/controls.txt) exercise the evidence audit.

## Interpretation

X2T establishes the sign at the middle root, the specified derivative and directional rates, and Lyapunov instability in the open three-state window for integer dimensions at least 4,223. BURES-2a concerns a full-rank coaxial family as its first entry tends to zero. The [mathematical scope note](https://github.com/derkkraai66/field-codex-3.0/blob/f8a2ab2e6feec80b87fd26432426438a05ce7df0/experiments/ow-bures-01/coq-v1.10/SCOPE.md) explains why this second boundary differs from the boundary between two basins of attraction. The global basin question remains open here.

This is an external computational replay of the author’s formalizations. It relies on the stated assumptions, the checker and its runtime. It does not certify the checker or establish that a formal statement captures every intended mathematical or physical claim. The release README's cautions about checker soundness and library review still apply.

## Toolchain and provenance

The [reproducible environment](environment/README.md) uses Debian’s Rocq 9.2.0 with OCaml 5.5.2, Stdlib 9.2.0, Coquelicot 3.4.4 and Interval 4.11.4. The author’s historical v1.9 check used Rocq 9.2.0 with a different package set, including Stdlib 9.1.0, Coquelicot 3.4.5 and Interval 4.11.5. The [comparison](evidence/v19-comparison.txt) found exactly the same sets of 489 external library names and 127 context names as the v1.9 archive. Matching names alone cannot establish that the underlying definitions or proofs are identical.

[Diagnostic attempts](DIAGNOSTICS.md) include an interrupted Coq 8.20.1 run and a separate bytecode-mode error. The Rocq build started from the original source files and used no project object from those attempts.

Proofs and source package by G. E. Nerik, [*Beyond the Initial Energy Threshold: Basin Entry and Bures Dissipation in a Matrix Gradient Flow*, version 1.10](https://doi.org/10.5281/zenodo.25585108). The [twelve source files and upstream license](https://github.com/derkkraai66/field-codex-3.0/tree/f8a2ab2e6feec80b87fd26432426438a05ce7df0/experiments/ow-bures-01/coq-v1.10) are in the earlier replay. Open Workbench prepared this run, its audit and interpretation.
