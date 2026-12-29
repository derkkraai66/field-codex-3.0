# Runtime details

We used Debian 13 on x86-64 in an isolated workspace. The Coq toolchain was extracted from Debian trixie packages into a private directory. It was added to the front of PATH with the corresponding OCaml, Coq and library paths. No opam switch was involved. The check ran with a fresh temporary directory outside the release, a separate home folder and LC_ALL=C.

- [Versions of the extracted packages](packages.tsv)
- [SHA-256 of those Debian archives](debian-archives.sha256)
- [Version strings and SHA-256 of the Coq executables](tools.txt)

The proof assistant and checker reported version 8.20.1. Our OCaml version was 5.3.0. The release’s second run also used Coq 8.20.1, with OCaml 5.4.0. These installations can have different binary hashes. The upstream receipt checker compares the recorded proof outputs under the rules in its source.

The two original result receipts generated in our sandbox retain the run identifiers, timestamps, sandbox executable paths and hashed machine and boot identifiers written by the upstream runner. These fields help distinguish runs. They do not authenticate the operator or the hardware.
