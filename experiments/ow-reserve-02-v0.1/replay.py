"""One-command local replay and cross-check for the World 901 refill experiment."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def digest(path):
    with path.open("rb") as file:
        sha = hashlib.sha256()
        for block in iter(lambda: file.read(65536), b""):
            sha.update(block)
    return sha.hexdigest()


def verify(manifest, directory):
    for line in manifest.read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        if digest(directory / name) != expected:
            raise ValueError(f"Different file: {name}")


def run(directory):
    for script in ("run.py", "audit.py"):
        subprocess.run([sys.executable, "-B", str(ROOT / script), str(directory)], check=True)
    evidence = ROOT / "evidence"
    verify(evidence / "expected.sha256", directory)
    for name in ("day.csv", "overload.csv", "summary.json"):
        if (directory / name).read_bytes() != (evidence / name).read_bytes():
            raise ValueError(f"Reference differs: {name}")
    print("PASS: Monday fixture, synthetic outcomes, separate audit and reference files agree.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Keep the full tables in a new directory.")
    args = parser.parse_args()
    if args.out:
        directory = args.out.resolve()
        directory.mkdir(parents=True, exist_ok=False)
        run(directory)
    else:
        with tempfile.TemporaryDirectory() as name:
            run(Path(name))
