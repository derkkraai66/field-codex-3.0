# Reproduce the Coq checks

These instructions use G. E. Nerik’s [v1.10 release](https://doi.org/10.5281/zenodo.25585108) of 24 December 2026. The PDF on Zenodo is still v1.9. The source archive and check logs identify the v1.10 results. The release intentionally keeps the name `CANDIDATE_r3c` on its source directory.

Download the two original files below into the same local directory. Keep both names unchanged. The commands below assume the directory is called `inputs` and that the current folder contains [replay.py](replay.py).

- [Proof package (5.5 MB)](https://zenodo.org/records/25585108/files/Dimension_Threshold_Proof_v1.10_CANDIDATE_r3c.zip?download=1)
- [Check logs, revision 3 (225 kB)](https://zenodo.org/records/25585108/files/Dimension_Threshold_Proof_v1.10_CHECK_LOGS.zip?download=1)

The wrapper verifies each archive against its [published SHA-256 digest](evidence/archives.sha256) before extraction and checks both before executing the bundled code. The code used for comparison comes from those archives. As with any research code, use a disposable, unprivileged environment without credentials. Once the archives and dependencies are available the checks run offline.

## Inspect the evidence without compiling

Use Linux with Python 3 and GNU coreutils. For the archived evidence check, keep the `evidence` folder next to the script.

```sh
python3 -I replay.py inputs evidence
```

This verifies the published inputs and four upstream receipts, checks the local evidence manifest, counts distinct source modules in the build log and checks the two recorded receipt hashes against the outer console. It compares our full build log to the publisher’s Coq 8.20.1 log, ignoring only the two working-directory lines. It then invokes the original receipt verifier for each new receipt on its own and against both published machines in each order. The wrapper rejects reused upstream run IDs.

A successful check ends with `ARCHIVED_EVIDENCE_PASSED (no compilation in this mode)`. This tests consistency of the records. A fresh build is the way to test reproducibility from source. To check only the two upstream archives, use `python3 -I replay.py inputs inputs`.

## Compile from scratch

The run used Debian 13 on x86-64, Python 3.13.5, Coq 8.20.1, OCaml 5.3.0, Interval 4.11.1, Coquelicot 3.4.3, Flocq 4.2.1 and Bignums 9.0.0. We extracted the Debian packages into a private prefix in the sandbox. The [package list](environment/packages.tsv), [Debian archive hashes](environment/debian-archives.sha256) and [tool hashes](environment/tools.txt) identify that installation. For a fresh Debian 13 environment, install the following packages with your package manager.

```sh
apt-get update
apt-get install --no-install-recommends bash coreutils util-linux findutils unzip gawk sed grep diffutils python3 coq libcoq-interval libcoq-coquelicot libcoq-flocq libcoq-bignums
```

Run the following as a regular user. The upstream runner requires plain executable paths without spaces. Use a temporary directory outside the release. Allow time for three separate compilation stages.

```sh
coqc --version
coqchk --version
python3 -I replay.py inputs full
```

The wrapper uses a new temporary directory and prints its location. It calls the unmodified upstream command `EXPECT_COQ=8.20.1 bash check_v110.sh` and saves the real exit status. An exit other than zero stops the wrapper. The publisher’s success marker is `V110_CHECK_PASSED`. The additional transcript and receipt comparisons end with `FRESH_BUILD_AND_COMPARISONS_PASSED`. The wrapper leaves the run in place for inspection. Use `--version 8.18.0` only with the corresponding 8.18.0 environment described in the original README.

New receipts have different timestamps, paths, identifiers and hashes. The original verifier checks the statements and assumption names across Coq versions. Within a version it also checks the gate output, kernel context axioms and dependency order. A consistent pair can have different file hashes.

## Run the publisher’s commands directly

For readers who prefer to inspect each step, the following shows the commands in a fresh directory, with the original ZIPs stored in `inputs`. The Open Workbench script adds the transcript and second-machine comparisons separately.

```sh
set -eu
manifest="$PWD/evidence/archives.sha256"
(cd inputs && sha256sum --strict -c "$manifest")
src=Dimension_Threshold_Proof_v1.10_CANDIDATE_r3c
logs=Dimension_Threshold_Proof_v1.10_CHECK_LOGS
work=$(mktemp -d)
unzip -q "inputs/$src.zip" -d "$work"
unzip -q "inputs/$logs.zip" -d "$work"
cd "$work"
(cd "$logs" && sha256sum --strict -c SHA256SUMS.txt)
python3 -I "$logs/check_inventory_strict.py" "$src"
python3 -I "$logs/receipt_comparisons/check_receipts_r3c.py" "$src/runner_v1_4" "$logs/machine1" "$logs/machine2"
cd "$src"
EXPECT_COQ=8.20.1 bash check_v110.sh
```

The stricter inventory program is in the check-logs archive. It verifies all eleven fingerprint lists and fails on unreadable directories. The two deliberately mismatched inputs in the archive’s receipt test must be rejected.

## Challenge the local wrapper

Run `python3 -I controls.py inputs`. These [four negative controls](controls.py) operate on disposable test copies. One supplies an upstream receipt in place of a fresh one. Another supplies a malformed archive. The third replaces one checked module with a duplicate, leaving the number of log entries unchanged. The fourth substitutes a different valid project module, keeping both the count and the number of distinct names unchanged. The last case tests whether the actual selection is compared with the reference transcript. These are tests of the Open Workbench wrapper, separate from the two mismatches in the publisher’s tests.

## Optional additional module checks

This separate Open Workbench step uses the compiled objects left by a successful run. In the folder printed by the `full` command, locate `check_v110_*/out/run_v110.console`. Its fifth line identifies the exact work folder. Pass that folder and the original, unedited transcript to [extra.py](extra.py).

```sh
log=/path/to/check_v110_RUN/out/run_v110.console
work=$(sed -n 's/^work folder: //p' "$log")
python3 -I extra.py "$work" "$log" --jobs 3
```

The program verifies the source manifest, checks the recorded build and selects the complement of the 109 named modules in the set of 178. It copies all compiled objects to a fresh directory, checks each copy against the original and invokes `coqchk -silent -Q . "" -norec MODULE` once for each of the 69 remaining modules. Failures and timeouts must not be interpreted as a pass. The success marker is `OW_EXTRA_69_PASSED`. The external libraries remain trusted.

## Attribution

The source and check logs are from G. E. Nerik, [*Beyond the Initial Energy Threshold: Basin Entry and Bures Dissipation in a Matrix Gradient Flow*, version 1.10](https://doi.org/10.5281/zenodo.25585108). Each unmodified receipt generated by the author's runner includes six source files. See the [original MIT license](UPSTREAM-LICENSE.txt) for those files. The reproduction wrapper, negative controls and extra module checks were written for Open Workbench.
