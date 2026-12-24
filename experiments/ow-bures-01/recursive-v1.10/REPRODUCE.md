# Reproduce the twelve-root check

Start in this folder, either in the repository or in the extracted ZIP. Python 3.11 or newer with its standard library is sufficient for the evidence audit. Use a disposable, unprivileged Linux environment for a fresh proof run. Paths below assume Bash.

## Read and test the archived evidence

```bash
python3 -I audit.py
python3 -I controls.py
xz -dc evidence/recursive.log.xz | grep -E '^Checking library: |^Modules were successfully checked$' | tail -20
```

The audit checks the evidence manifest, checker arguments, exit code, module names, build order, independent library inventories, seven named proof constants, the context summary and two assumption lists. It also recomputes the published summary files. The controls deliberately alter copies in memory. They test the audit code. A consistent set of logs alone cannot establish that the prover executed or that the checker is sound.

## Rebuild and run Rocq

Use the [recorded Debian packages](environment/README.md) to reproduce our environment. Setup uses the network unless you provide the local archive cache. An existing Rocq installation with compatible dependencies can also be used. Record any differences.

```bash
python3 -I environment/prepare.py "$PWD/lab"
unset COQLIB COQCORELIB COQPATH ROCQPATH
source "$PWD/lab/activate.sh"
rocq --version
rocqchk --version
```

Download the author's [original release archive](https://zenodo.org/records/25585108/files/Dimension_Threshold_Proof_v1.10_CANDIDATE_r3c.zip?download=1) into this directory. The script checks the archive's SHA-256 digest before reading any source. After setup and download the remaining commands work offline.

```bash
python3 -I replay.py Dimension_Threshold_Proof_v1.10_CANDIDATE_r3c.zip fresh --jobs 4
python3 -I inventory.py fresh
python3 -I audit.py fresh --export fresh-report
python3 -I controls.py fresh
```

Choose a new directory in place of `fresh` on each attempt. Reduce `--jobs` on memory-constrained machines. The script does the following.

1. Compare the 178 v1.10 source files with the 166 v1.9 files inside the same archive. Check the original manifest, verify unchanged older files and require the twelve added filenames to match [roots.txt](roots.txt).
2. Use `rocq dep` on all project sources and compute the union of transitive project imports for the twelve roots. Require the exact 84-module set identified before this run. Compile those files from source in dependency order. The only extra imports are `Stdlib.Arith.Compare_dec` and `Stdlib.ZArith.ZArith`, as in the author's earlier Rocq build.
3. Run **one** `rocqchk -Q . '' -o` command with all twelve named roots. [commands.json](evidence/commands.json) lists the exact arguments. There is no dependency exemption. Output goes to `fresh/recursive.log`. A failure leaves diagnostic files in place.
4. In three fresh Rocq sessions, use `Require` followed by `Print Libraries.` for each family and for their union. Compare these inventories with the checker's actual `Checking library` lines. The audit requires exact set equality and also checks the success marker and the context summary.

For comparison across builds, use the logical names and the context and gate reports. Directory paths, elapsed times, compiled object digests and raw logs can differ. The gate comparison uses the author's sorted SHA-256 name lists in `coq_v110/run_v110.sh` with `Uint63Axioms.` normalized to `Uint63.` as in the v1.9 Rocq record. The raw gate logs remain in [build.zip](evidence/build.zip). The name comparison does not certify identity of types across prover versions.

## Identify the upstream inputs

- G. E. Nerik, [*Beyond the Initial Energy Threshold: Basin Entry and Bures Dissipation in a Matrix Gradient Flow*, v1.10](https://doi.org/10.5281/zenodo.25585108).
- Source archive SHA-256 `c6db6977c479983b9735ae12a12d01867ddfa972da2c60a19fd149a030fbefbd`.
- Internal `coq_v110/SHA256SUMS.txt` SHA-256 `024ed8de4cd933402b598675679455a648c514efc71b47b0bfffdb13cfe475b4`.
- The historical comparison uses `recursive_check/rocq92_v19/` inside the same archive. This is a separate v1.10 run using the author's earlier compilation flags. The standard v1.10 release runner and its receipts remain in the [earlier replay](https://github.com/derkkraai66/field-codex-3.0/tree/f8a2ab2e6feec80b87fd26432426438a05ce7df0/experiments/ow-bures-01/coq-v1.10).

To reproduce the comparison of the selected library names and the context summary with the archived v1.9 records, run

```bash
python3 -I compare.py Dimension_Threshold_Proof_v1.10_CANDIDATE_r3c.zip fresh
```

On the recorded environment, all external compiled objects and the three main executables can be compared byte by byte using their fingerprints.

```bash
(cd lab/prefix && sha256sum --check --quiet ../../evidence/external-objects.sha256)
(cd lab/prefix && sha256sum --check --quiet ../../environment/binaries.sha256)
```
