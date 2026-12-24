# Other runs and their limits

The [main run](README.md) has its own output directory and uses a fresh compilation. The following diagnostics did not supply compiled project objects to that run. The excerpts below record what happened, without inferring why the different environments behaved differently.

## Coq 8.20.1 with the default checker

We copied the project objects from our [earlier v1.10 build](https://github.com/derkkraai66/field-codex-3.0/tree/f8a2ab2e6feec80b87fd26432426438a05ce7df0/experiments/ow-bures-01/coq-v1.10) and invoked `coqchk -Q . '' -o` with the same twelve root names. We interrupted this attempt after about five minutes. Its last line had stayed at the definition below, also mentioned in the release README. We did not determine whether it would eventually finish.

```text
  checking cst:Interval.Tactic.IntervalTactic.Private.PT2.get_bounds
  checking cst:Interval.Tactic.IntervalTactic.Private.PT2.get_threshold
```

The partial log has SHA-256 `765b5c086e481957295ea6fbd1b3aeaeb51e5492e3d87e5f0786de7c107d4b91`. This interrupted run supplied no verdict.

## Coq 8.20.1 with the bytecode compiler enabled

A separate experiment adding `-bytecode-compiler yes` exited 129 while loading `Coq/theories/Strings/PrimString.vo`. Its diagnostic was

```text
Fatal Error: Failure: Validation failed: bad constant constructor 7 (in vm_caml_prim).
```

The log has SHA-256 `5ece52463739bd5c3811080ed71034486e7c32cb75ed1345f5149101fab57691`. This checker error did not evaluate the project proofs.

## Rocq 9.2 dependency test

A separate `rocqchk -o Interval.Tactic` run on the Debian packages exited 0 on 24 December 2026 after 168 seconds. It reported 488 libraries including its root and passed the point mentioned above. The log has SHA-256 `c5d14842e5e04ab53f8dab3c71d7f3a39922749c1331c8379e5d89c9bad91774`. These 488 libraries are not added to the total of the main run. The main checker loaded and checked its own dependencies afresh.

For these exploratory attempts we publish the key output and hashes only. The full compressed trace, build logs and inventories in the evidence directory belong exclusively to the twelve-root run.
