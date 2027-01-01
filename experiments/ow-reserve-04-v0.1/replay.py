"""OW-RESERVE-04. Run with Python 3.10+ and the standard library only."""
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SLOTS = ("A15", "A16", "B15", "B16")
# Two already-committed manual checks, or an automated path.
# If the transfer needs repair today, A must dedicate both hours to it.
CASES = {
    "original":     ("MMFF", "broken"),
    "handover":     ("FFMM", "broken"),
    "parallel":     ("MFMF", "broken"),
    "staggered":    ("MFFM", "broken"),
    "repaired":     ("FFFF", "working"),
    "repair_today": ("RRFF", "repair"),
    "abandoned":    ("FFFF", "broken"),
}
# New jobs are alternatives, each tested on a fresh copy of the same shift.
OPTIONS = {
    "review": (("A15", "A16"),),
    "pair": (("A15", "B15"), ("A16", "B16")),
    "either": (("A15", "A16"), ("B15", "B16")),
}


def simulate(case, probe):
    pattern, mode = CASES[case]
    schedule = dict(zip(SLOTS, pattern, strict=True))
    free = {slot for slot in schedule if schedule[slot] == "F"}
    working = mode == "working" or (mode == "repair" and pattern[:2] == "RR")
    served = working or pattern.count("M") == 2
    possible = next((choice for choice in OPTIONS[probe] if free.issuperset(choice)), ())
    assignment = possible if served else ()
    for slot in assignment:
        if schedule[slot] != "F":
            raise ValueError(f"{slot} already in use")
        schedule[slot] = "J"
    return dict(case=case, probe=probe, plan=pattern, free_A=pattern[:2].count("F"),
                free_B=pattern[2:].count("F"), free=len(free), E_served=int(served),
                fits=int(bool(possible)), accept=int(bool(assignment)),
                booked=" ".join(assignment) or "-", after="".join(schedule.values()))


def replay(out):
    if sha256((ROOT/"PROTOCOL-NL.md").read_bytes()).hexdigest() != (ROOT/"PROTOCOL.sha256").read_text().split()[0]:
        raise ValueError("Check protocol integrity")
    rows = [simulate(c, p) for c in CASES for p in OPTIONS]
    with out.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    subprocess.run([sys.executable, "-B", str(ROOT/"audit.py"), str(out)], check=True)
    reference = ROOT/"cases.csv"
    if out.resolve() != reference.resolve() and out.read_bytes() != reference.read_bytes():
        raise ValueError("Reference CSV mismatch")
    print("Schedule       | Free hours | E served | Review | Pair | Either")
    for case in CASES:
        group = [r for r in rows if r["case"] == case]
        head = group[0]
        print(f'{case:14} | {head["free"]:^10} | {head["E_served"]:^8} |',
              " | ".join("yes" if r["accept"] else "no" for r in group))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        replay(Path(sys.argv[1]))
    else:
        with TemporaryDirectory() as folder:
            replay(Path(folder)/"result.csv")
