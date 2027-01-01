"""Independent table check for the 21 declared outcomes. No simulator imports."""
import csv
from pathlib import Path
import sys

# Plan, free A, free B, E served, 3 fits, 3 allowed bookings, earliest legal slots.
# The order in each triple is review, pair, either.
TABLE = {
    "original":     ("MMFF",0,2,1,"001","001",("-","-","B15 B16")),
    "handover":     ("FFMM",2,0,1,"101","101",("A15 A16","-","A15 A16")),
    "parallel":     ("MFMF",1,1,1,"010","010",("-","A16 B16","-")),
    "staggered":    ("MFFM",1,1,1,"000","000",("-","-","-")),
    "repaired":     ("FFFF",2,2,1,"111","111",("A15 A16","A15 B15","A15 A16")),
    "repair_today": ("RRFF",0,2,1,"001","001",("-","-","B15 B16")),
    "abandoned":    ("FFFF",2,2,0,"111","000",("-","-","-")),
}
PROBES = ("review","pair","either")
SLOTS = ("A15","A16","B15","B16")


def verify(file):
    left = {(s,p) for s in TABLE for p in PROBES}
    with Path(file).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["case"], row["probe"]
            if key not in left:
                raise ValueError(f"Unknown or repeated row {key}")
            left.remove(key)
            plan,a,b,e,fits,accept,booked = TABLE[key[0]]
            k = PROBES.index(key[1])
            slots = booked[k].split()
            after = "".join("J" if t in slots else plan[i] for i,t in enumerate(SLOTS))
            want = dict(case=key[0], probe=key[1], plan=plan, free_A=str(a), free_B=str(b),
                        free=str(a+b), E_served=str(e), fits=fits[k], accept=accept[k],
                        booked=booked[k], after=after)
            if row != want:
                raise ValueError(f"Mismatch in {key}: {row} vs {want}")
    if left:
        raise ValueError(f"Missing {len(left)} rows")
    print("PASS — 21 distinct decisions, booking slots and existing service checked.")


if __name__ == "__main__":
    verify(sys.argv[1])
