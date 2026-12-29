#!/usr/bin/env python3
"""Optional Open Workbench extension. Check the 69 compiled project modules outside the 109."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def must(ok, why):
    if not ok:
        raise SystemExit("STOP: " + why)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="work folder of the 178-file build")
    parser.add_argument("console", type=Path, help="completed run_v110.console")
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=2)
    args = parser.parse_args()
    work = args.work.resolve(strict=True)
    lines = args.console.read_text().splitlines()
    must(lines[-2:] == ["COQCHK_ALL_109_EXIT_ZERO",
        "V110_CANDIDATE_CHAIN_PASSED (pins=127, coqdep=23, builds=178, print_gates=11, "
        "type_gates=15, axiom_gates=26, coqchk_norec=109)"], "incomplete build")
    must("work folder: " + str(work) in lines, "work folder does not match console")
    manifest = work / "SHA256SUMS.txt"
    must(sha(manifest) == "024ed8de4cd933402b598675679455a648c514efc71b47b0bfffdb13cfe475b4",
         "wrong v1.10 build manifest")
    subprocess.run(["sha256sum", "--check", "--strict", "--quiet", manifest.name],
                   cwd=work, check=True)
    modules = {Path(line.split()[1]).stem for line in manifest.read_text().splitlines()
               if line.endswith(".v")}
    built = [v[3:] for v in lines if v.startswith("ok ")]
    checked = [v.split()[2] for v in lines if re.fullmatch(r"coqchk -norec \w+ EXIT 0", v)]
    must(len(built) == len(modules) == 178 and set(built) == modules, "wrong build set")
    must(len(checked) == len(set(checked)) == 109 and set(checked) <= modules,
         "unexpected original rechecks")
    extra = sorted(modules - set(checked))
    must(len(extra) == 69, "unexpected size of complement")
    version = subprocess.check_output(["coqchk", "--version"], text=True).splitlines()[0]
    print(version, flush=True)
    must(version.replace("Proof Checker", "Proof Assistant") in lines, "version mismatch")
    with tempfile.TemporaryDirectory(prefix="ow-bures-extra-") as tmp:
        folder = Path(tmp)
        # Keep the original build unchanged. Copy only the 178 compiled objects.
        for mod in sorted(modules):
            src = work / (mod + ".vo")
            dest = folder / src.name
            shutil.copyfile(src, dest)
            must(sha(src) == sha(dest), "copy mismatch: " + mod)

        def one(mod):
            check = subprocess.run(["coqchk", "-silent", "-Q", ".", "", "-norec", mod],
                                   cwd=folder, capture_output=True, timeout=3600)
            return mod, check.returncode, check.stdout, check.stderr

        passed = 0
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            for mod, rc, stdout, stderr in pool.map(one, extra):
                print(f"coqchk -norec {mod} EXIT {rc}", flush=True)
                if stdout or stderr:
                    print((stdout + stderr).decode(errors="replace"))
                passed += int(rc == 0)
        must(passed == 69, f"only {passed} of 69 passed")
    print("OW_EXTRA_69_PASSED")


if __name__ == "__main__":
    main()
