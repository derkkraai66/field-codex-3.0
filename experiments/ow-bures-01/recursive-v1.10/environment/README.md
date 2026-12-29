# Recreate the Debian Rocq environment

Use an unprivileged Bash shell on a disposable Debian 13 amd64 system, with Python 3, curl, dpkg-deb, sqv, Debian archive keys and trusted TLS roots. The setup downloads about 177 MB including the two indexes. It writes to a new directory and leaves the system installation alone.

Run these commands from this directory. Choose an unused name for the environment. The prefix stays usable when changing working directories.

```bash
python3 -I prepare.py "$PWD/lab"
unset COQLIB COQCORELIB COQPATH ROCQPATH
source "$PWD/lab/activate.sh"
coqc --version
coqchk --version
```

The two version commands report Rocq 9.2, with OCaml 5.5.2 for the compiler. Debian identifies the build as 9.2.0+dfsg-4+b2. Stdlib 9.2.0, Coquelicot 3.4.4, Flocq 4.2.2, Interval 4.11.4, Bignums 9.0.0+rocq9.2 and mathcomp-ssreflect 2.6.0 are installed. This differs from the package set in the author's v1.9 Rocq logs.

[debian-packages.tsv](debian-packages.tsv) lists each package, version, Debian archive path, size in bytes and SHA-256 digest, without a header. [prepare.py](prepare.py) pins two historical Debian InRelease files, verifies their signatures with sqv, checks the package indexes against the signed digests and verifies the 27 package records and downloads. It uses archived snapshots for reproducibility. These are historical package versions, with no claim about current updates.

The [tool launcher](tool) and [worker launcher](worker) use the local glibc loader. The original rocqworker executable is retained as rocqworker.debian. The launchers pass all command arguments unchanged. The setup script reconstructs the sandbox installation. We tested the online download and the offline setup against the downloaded Debian inputs. Both reproduced the original installation tree. A small Coquelicot and Interval example also compiled.

To use local inputs, pass `--offline-cache DIRECTORY` to prepare.py. The cache must contain the 27 .deb files with their original basenames and forky-InRelease, forky-Packages.xz, sid-InRelease and sid-Packages.xz from the pinned snapshots. An online run saves those inputs in the new environment's downloads directory.

From the environment directory in this distribution, use `(cd lab/prefix && sha256sum --check ../../binaries.sha256)` to verify the compiler, checker and worker binaries. The [external object hashes](../evidence/external-objects.sha256) are relative to the same prefix.
