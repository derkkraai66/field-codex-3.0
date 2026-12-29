#!/usr/bin/env python3
"""Check or reproduce OW-BURES-01 with the original v1.10 release. No network access required."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
PACKAGE = "Dimension_Threshold_Proof_v1.10_CANDIDATE_r3c"
LOGS = "Dimension_Threshold_Proof_v1.10_CHECK_LOGS"
PINS = {
    PACKAGE: "c6db6977c479983b9735ae12a12d01867ddfa972da2c60a19fd149a030fbefbd",
    LOGS: "cda3136b9e2651b279c1585b0598023895d1d576f7c933db3b304811a9b1742b",
}
SUCCESS = ("V110_CANDIDATE_CHAIN_PASSED (pins=127, coqdep=23, builds=178, "
           "print_gates=11, type_gates=15, axiom_gates=26, coqchk_norec=109)")
PYTHON = [sys.executable, "-I"]


def require(ok, reason):
    if not ok:
        raise SystemExit("STOP: " + reason)


def run(argv, directory, last=None):
    proc = subprocess.run(argv, cwd=directory, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT)
    lines = proc.stdout.splitlines()
    if proc.returncode or (last and (not lines or lines[-1] != last)):
        print(proc.stdout, file=sys.stderr)
        raise SystemExit(f"STOP: {argv[0]} returned {proc.returncode}, expected exit 0 and {last!r}")
    return proc.stdout


def unpack(inputs, work):
    # Validate exactly the in-memory bytes that will be unpacked before running bundled code.
    for stem, digest in PINS.items():
        data = (inputs / (stem + ".zip")).read_bytes()
        require(hashlib.sha256(data).hexdigest() == digest, stem + " SHA-256 mismatch")
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            archive.extractall(work)
        print(stem + ".zip SHA-256 OK", flush=True)
    package, logs = work / PACKAGE, work / LOGS
    run(["sha256sum", "--check", "--strict", "SHA256SUMS.txt"], logs)
    print("Check-log manifest OK")
    print(run(PYTHON + ["check_inventory_strict.py", str(package)], logs,
              "INVENTORY_STRICT_OK").strip())
    result = run(PYTHON + ["receipt_comparisons/check_receipts_r3c.py",
                           str(package / "runner_v1_4"), "machine1", "machine2"],
                 logs, "ALL_16_RECEIPT_CHECKS_PASSED_AND_2_MISMATCHES_REFUSED")
    print(result.splitlines()[-1], flush=True)
    return package, logs


def compare_receipts(runner, logs, folder, version):
    """Use the unmodified upstream verifier in both orders for each published machine."""
    prior_ids = set()
    for location in (runner / "reference_receipts", logs / "machine1", logs / "machine2"):
        for receipt in location.glob("RECEIPT_*.zip"):
            with zipfile.ZipFile(receipt) as z:
                prior_ids.add(json.loads(z.read("receipt/RECEIPT.json"))["run_id"])
    for name in ("X2T", "BURES2a"):
        ours = folder / f"RECEIPT_{name}_S1_norec_coq{version}.zip"
        command = PYTHON + ["ntcr_receipt_verify_v1_4.py", "--config",
                            f"rungs/RUNG_{name}_S1.json"]
        run(command + [str(ours)], runner, "RECEIPT_OK_PASSED")
        with zipfile.ZipFile(ours) as z:
            record = json.loads(z.read("receipt/RECEIPT.json"))
        require(record["expected_coq"] == version and record["versions"]["coqc"] ==
                "The Coq Proof Assistant, version " + version and record["versions"]["coqchk"] ==
                "The Coq Proof Checker, version " + version, "receipt version mismatch")
        require(record["mode"] == "norec" and record["verdict"] == "PASSED" and
                record["stage"] == "S1" and record["rung_id"] == name, "wrong receipt")
        require(record["run_id"] and record["run_id"] not in prior_ids, "reused run identifier")
        prior_ids.add(record["run_id"])
        print(name, "self-check passed", hashlib.sha256(ours.read_bytes()).hexdigest())
        for machine, ver in (("machine1", "8.18.0"), ("machine2", "8.20.1")):
            ref = logs / machine / f"RECEIPT_{name}_S1_norec_coq{ver}.zip"
            for label, a, b in (("local first", ours, ref), ("reference first", ref, ours)):
                run(command + [str(a), "--compare", str(b)], runner, "RECEIPT_OK_PASSED")
                print(f"{name} vs {machine} (Coq {ver}), {label}: RECEIPT_OK_PASSED")
    print("LOCAL_RECEIPTS_OK (2 standalone checks, 8 ordered comparisons)")


def check_transcript(package, top, out, version):
    """Count distinct entries in the build transcript and bind the receipt names and hashes."""
    text = top.read_text(encoding="utf-8")
    require(text.splitlines()[-1:] == ["V110_CHECK_PASSED"], "missing final verdict")
    require(text.splitlines().count("V110_CHECK_PASSED") == 1, "duplicate verdict")
    for result in ("X2T", "BURES2a"):
        f = out / f"RECEIPT_{result}_S1_norec_coq{version}.zip"
        line = f"receipt sha256: {hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}"
        require(text.splitlines().count(line) == 1, "receipt binding failed for " + result)
    lines = (out / "run_v110.console").read_text(encoding="utf-8").splitlines()
    require(lines[-2:] == ["COQCHK_ALL_109_EXIT_ZERO", SUCCESS], "incomplete build summary")
    built = [line[3:] for line in lines if line.startswith("ok ")]
    checks = [line for line in lines if line.startswith("coqchk -norec ")]
    checked = {line.split()[2] for line in checks if re.fullmatch(r"coqchk -norec \w+ EXIT 0", line)}
    current = {p.stem for p in (package / "coq_v110").glob("*.v")}
    previous = {p.stem for p in (package / "coq_v19").glob("*.v")}
    new = current - previous
    require(len(built) == len(current) == 178 and set(built) == current, "build coverage")
    require(len(checks) == len(checked) == 109 and checked <= current, "kernel recheck coverage")
    require(len(new) == 12 and new <= checked, "new modules missing")
    machine = "machine2" if version == "8.20.1" else "machine1"
    upstream = package.parent / LOGS / machine / "run_v110.console"
    reference = upstream.read_bytes().splitlines(keepends=True)
    actual = (out / "run_v110.console").read_bytes().splitlines(keepends=True)
    for i, prefix in ((3, b"source (read-only): "), (4, b"work folder: ")):
        require(actual[i].startswith(prefix) and reference[i].startswith(prefix), "unexpected log shape")
    require(actual[:3] + actual[5:] == reference[:3] + reference[5:],
            "build transcript differs from published run beyond the two directory paths")
    print("TRANSCRIPT_OK (178 source modules, 109 non-recursive rechecks, all 12 new modules)")
    return current - checked


def check_supplement(logs, out, complement):
    lines = (out / "extra.log").read_text().splitlines()
    require(len(lines) == 71 and lines[0] == "The Coq Proof Checker, version 8.20.1"
            and lines[-1] == "OW_EXTRA_69_PASSED", "supplemental transcript shape")
    require(lines[1:-1] == [f"coqchk -norec {m} EXIT 0" for m in sorted(complement)],
            "supplemental checks differ from the 69-module complement")
    records = (out / "assumptions.sha256").read_text().splitlines()
    for path, count in [(logs / "machine1", 2), (logs / "machine2" / "assumptions", 26)]:
        manifest = {hashlib.sha256(f.read_bytes()).hexdigest() + "  " + f.name
                    for f in path.glob("*_AXIOMS.txt")}
        require(len(records) == 26 and len(manifest) == count and manifest <= set(records),
                "assumption fingerprints differ")
    print("SUPPLEMENT_OK (69 distinct additional modules and 26 assumption list hashes)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="directory with both original Zenodo ZIPs")
    parser.add_argument("mode", choices=("inputs", "evidence", "full"))
    parser.add_argument("--version", choices=("8.18.0", "8.20.1"), default="8.20.1",
                        help="Coq version for a fresh build")
    args = parser.parse_args()
    base = args.inputs.resolve(strict=True)
    os.environ["LC_ALL"] = "C"
    if args.mode == "full":
        work = Path(tempfile.mkdtemp(prefix="ow-bures-")).resolve()
        print("Fresh run and logs retained at", work, flush=True)
        package, logs = unpack(base, work)
        top = work / "check_v110.console"
        env = dict(os.environ, EXPECT_COQ=args.version, TMPDIR=str(work))
        print("Running the original check_v110.sh. Follow", top, flush=True)
        with top.open("x") as f:
            p = subprocess.run(["bash", "check_v110.sh"], cwd=package, env=env,
                               stdout=f, stderr=subprocess.STDOUT)
        (work / "exit-code.txt").write_text(str(p.returncode) + "\n")
        require(p.returncode == 0, f"upstream check_v110.sh exit {p.returncode}, see {top}")
        paths = [line[10:] for line in top.read_text().splitlines() if line.startswith("evidence: ")]
        require(len(paths) == 1, "expected exactly one evidence folder")
        out = Path(paths[0]).resolve(strict=True)
        require(work in out.parents, "unexpected evidence directory")
        check_transcript(package, top, out, args.version)
        compare_receipts(package / "runner_v1_4", logs, out, args.version)
        print("FRESH_BUILD_AND_COMPARISONS_PASSED")
        return
    with tempfile.TemporaryDirectory(prefix="ow-bures-audit-") as tmp:
        package, logs = unpack(base, Path(tmp))
        if args.mode == "evidence":
            old = {f.name for f in (package / "coq_v19").glob("*.v")}
            delta = {f.name: f.read_bytes() for f in (package / "coq_v110").glob("*.v")
                     if f.name not in old}
            require(len(delta) == 12 and delta == {f.name: f.read_bytes()
                    for f in (HERE / "source").glob("*.v")}, "source copy mismatch")
            print("SOURCE_COPIES_OK (12 files)")
            out = HERE / "evidence"
            run(["sha256sum", "--check", "--strict", "SHA256SUMS.txt"], out)
            require((out / "exit-code.txt").read_text().strip() == "0", "recorded nonzero exit")
            complement = check_transcript(package, out / "check_v110.console", out, "8.20.1")
            check_supplement(logs, out, complement)
            compare_receipts(package / "runner_v1_4", logs, out, "8.20.1")
            print("ARCHIVED_EVIDENCE_PASSED (no compilation in this mode)")


if __name__ == "__main__":
    main()
