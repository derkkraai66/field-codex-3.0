"""Small synthetic test of a year-end carry-forward. Python 3.10+, standard library."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import sys
import subprocess
from reserve02 import allocate, monday, require, save

ROOT = Path(__file__).resolve().parent


def simulate(office, first, colleague, scan, arrival, state):
    normal = office == "Routine"
    extra = "-"
    if not normal and not scan:
        if first:
            extra = "employee"
        elif office == "Cover" and colleague:
            extra = "colleague"
    policy = "return" if normal else "record"
    args = (policy, "E", None if arrival == "-" else "F", scan or extra != "-", arrival)
    result = allocate(*args, state=state)
    require(result == allocate(*args, state=state, duplicate=True), "duplicate intake")
    return dict(office=office, first=first, colleague=colleague, scan=scan, tie=arrival,
                state=state, extra=extra, routine_return=result["follow_up"],
                reviewed=result["identified"], paid=result["served"], spent=100-result["unused"],
                still_open_E=result["open_old"])


def run(folder):
    require(hashlib.sha256((ROOT/"PROTOCOL.md").read_bytes()).hexdigest() ==
            (ROOT/"PROTOCOL.sha256").read_text().split()[0], "protocol")
    require(monday() == "E", "Monday fixture")
    cases = product(("Routine", "Solo", "Cover"), (1, 0), (1, 0), (0, 1),
                    ("-", "O", "N"), ("live", "recovered", "unknown", "no_consent"))
    rows = [simulate(*c) for c in cases]
    main = [r for r in rows if not r["scan"] and r["tie"] == "-" and r["state"] == "live"]
    for name, items in [("cases", rows), ("main", main)]:
        path = folder / (name+".csv")
        save(path, items)
        target = ROOT / "expected" / path.name
        if target.is_file():
            require(target.read_bytes() == path.read_bytes(), "reference " + name)
    subprocess.run([sys.executable, "-B", str(ROOT / "audit.py"), str(folder / "cases.csv")], check=True)
    for x in main:
        print(x["office"], "first", x["first"], "backup", x["colleague"], "extra", x["extra"], "paid", x["paid"])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        path = Path(sys.argv[1]).resolve()
        path.mkdir()
        run(path)
    else:
        with TemporaryDirectory() as tmp:
            run(Path(tmp))
