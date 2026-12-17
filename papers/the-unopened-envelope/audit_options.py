#!/usr/bin/env python3
"""Check the v0.3 export against the rules in The Unopened Envelope, v1.1.

Use: python3 audit_options.py [my-run.csv]
This check reads no simulator code. Its inputs describe synthetic event paths.
It tests internal consistency, not the truthfulness of an external event log.
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

# Latest disclosure tick for each route. Subtract the time still required
# AFTER reading from tick 9. Table 2 includes one tick already spent reading.
LATEST = {"A": (8, 8), "B": (8, 7), "C": (7, 8)}
ROUTES = ("REFRAIN", "SEND")
ADVICE = {"I1": "REFRAIN", "I2": "SEND"}
PAIR_FIELDS = ("series", "policy", "threshold", "start", "score", "grant_tick",
               "text", "path", "read_tick", "proposal", "commit_tick")


def reconstruct(start, path, grant, schedule):
    """Use only the four trace inputs and fixed timing/permission rules."""
    if path not in {"O", "VO", "V", "HHH", "HHHH", "HO", "HHHO"}:
        raise ValueError(f"Unknown v0.3 path {path!r}")
    if "O" not in path or grant == "":
        return "", ""
    opening = int(start) + path.index("O")
    if int(grant) > opening:
        return "", ""
    read = opening + 1
    timely = [r for r, last in zip(ROUTES, LATEST[schedule]) if read <= last]
    return str(read), "|".join(timely) or "NONE"


def verify(rows):
    counts, ids, pairs = Counter(), set(), defaultdict(list)
    for i, row in enumerate(rows, start=2):
        key = (row["case_id"], row["policy"], row["threshold"])
        if key in ids:
            raise ValueError(f"Row {i} duplicates {key}")
        ids.add(key)
        read, options = reconstruct(row["start"], row["path"], row["grant_tick"],
                                    row["schedule"])
        if (row["read_tick"], row["options_at_read"]) != (read, options):
            raise ValueError(f"Row {i} {key} expected disclosure {read!r}, options {options!r}")
        counts[options] += 1
        # The selection uses advice, chosen route and the two times only.
        if (read == "8" and row["commit_tick"] == "9" and
                row["proposal"] == ADVICE[row["text"]]):
            observed = tuple(row[k] for k in PAIR_FIELDS)
            pairs[observed].append((row["proposal"], row["schedule"], options))
    if counts != Counter({"": 360, "NONE": 72, "REFRAIN": 48, "SEND": 48,
                          "REFRAIN|SEND": 156}):
        raise ValueError(f"Unexpected option totals in v0.3: {counts}")
    evidence = Counter()
    for observed, pair in pairs.items():
        choice = pair[0][0]
        other = "B" if choice == "REFRAIN" else "C"
        if sorted(pair) != [(choice, "A", "REFRAIN|SEND"), (choice, other, choice)]:
            raise ValueError(f"Bad matched pair {observed}: {pair}")
        evidence[choice] += 1
    if evidence != Counter({"REFRAIN": 24, "SEND": 24}):
        raise ValueError(f"Unexpected matched-pair counts: {evidence}")
    print(f"Checked disclosure and feasibility in {len(ids)} trajectories.")
    print("Undisclosed | no option | REFRAIN only | SEND only | both")
    print(" | ".join(str(counts[k]) for k in ("", "NONE", "REFRAIN", "SEND", "REFRAIN|SEND")))
    print(f"Matched pairs at read 8 and commit 9 with agreement: {len(pairs)}")
    print(f"REFRAIN pairs: {evidence['REFRAIN']}. SEND pairs: {evidence['SEND']}.")
    print("Each pair includes one record with two options and one with a single option.")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit("Usage: python3 audit_options.py [my-run.csv]")
    data = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name("trajectories.csv")
    with data.open(encoding="utf-8", newline="") as stream:
        verify(csv.DictReader(stream))
