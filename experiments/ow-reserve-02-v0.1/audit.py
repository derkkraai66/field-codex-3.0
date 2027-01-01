#!/usr/bin/env python3
"""Audit OW-RESERVE-02 by splitting the observation window into intervals.

Usage: python3 audit.py PATH_TO_OUTPUT_DIRECTORY
Only the Python 3.10+ standard library is needed. No simulator imports.
"""

import argparse
import csv
from collections import Counter
from itertools import pairwise, product
from pathlib import Path
from typing import Iterator, NamedTuple


POLICIES = ("reset", "record", "return", "age")
DAYS = 8
MIRROR = str.maketrans("ON", "NO")
ARRIVALS = {"".join(s): i for i, s in enumerate(product("01", repeat=DAYS))}
TICKETS = {"".join(s): i for i, s in enumerate(product("ON", repeat=DAYS))}
HISTORIES = len(ARRIVALS) * len(TICKETS)


def rows(path: Path, fields: tuple[str, ...]) -> Iterator[tuple[int, tuple[str, ...]]]:
    """Keep leading zeroes, permit extra columns and reject ambiguous headers."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if any(header.count(k) != 1 for k in fields):
            raise ValueError(f"{path}: expected exactly one of each column {fields}")
        positions = [header.index(k) for k in fields]
        for row in reader:
            if len(row) != len(header):
                raise ValueError(f"{path}:{reader.line_num}: unexpected number of columns")
            yield reader.line_num, tuple(row[i] for i in positions)


def audit_day(path: Path) -> Counter:
    keys = set(product(POLICIES, "01", "01", "ON"))
    counts = Counter()
    fields = ("policy", "scan", "arrival", "ticket", "served", "open_old", "open_new")
    for line, row in rows(path, fields):
        key = row[:4]
        if key not in keys:
            raise ValueError(f"{path}:{line}: duplicate or invalid key {key}")
        keys.remove(key)
        policy, scan, arrival, ticket = key
        old = scan == "1" or policy in ("return", "age")
        new = arrival == "1"
        if old and (not new or policy == "age" or ticket == "O"):
            payment = "E"
        else:
            payment = "F" if new else "-"
        expected = (payment, str(int(payment != "E")), str(int(new and payment != "F")))
        if row[4:] != expected:
            raise ValueError(f"{path}:{line}: {key} expected {expected}, found {row[4:]}")
        counts[policy, row[4]] += 1
    if keys:
        raise ValueError(f"{path}: {len(keys)} missing keys, including {min(keys)}")
    return counts


class Week(NamedTuple):
    served: str
    pending: str
    oldest: int
    misses: int


def intervals(policy: str, arrivals: str, tickets: str) -> Week:
    """Calculate all eight payments by cutting the run at wins by the old claim."""
    paid = [str(d) if a == "1" else "-" for d, a in enumerate(arrivals, 1)]
    if policy in ("reset", "record"):
        # Without a fresh scan the Monday claim remains invisible to allocation.
        return Week("".join(paid), "E", DAYS + 1, DAYS + 1)

    # Exactly one claim waits each night until the first day without an arrival.
    # A virtual cut on day 9 closes the counting interval without issuing a payment.
    stop = (arrivals + "0").index("0") + 1
    cuts = [0] + [d for d in range(1, stop) if policy == "age" or tickets[d - 1] == "O"] + [stop]
    pending = "-"
    for begin, end in pairwise(cuts):
        # [begin, end) is one person's uninterrupted sequence of missed evenings.
        person = "E" if begin == 0 else str(begin)
        if end <= DAYS:
            paid[end - 1] = person
        else:
            pending = person
    longest = max(end - begin for begin, end in pairwise(cuts))
    return Week("".join(paid), pending, longest, stop)


def compare(counts: Counter, left: Week, right: Week) -> None:
    """Compare two complete outcomes for the same arrival sequence."""
    counts["pairs"] += 1
    counts["payments"] += left.served != right.served
    counts["pending"] += left.pending != right.pending
    counts["E"] += ("E" in left.served) != ("E" in right.served)
    counts["shorter"] += right.oldest < left.oldest
    counts["longer"] += right.oldest > left.oldest
    counts["misses"] += right.misses != left.misses


def audit_week(path: Path) -> tuple[dict, dict]:
    # One byte per key. Rows can arrive in any order.
    seen = {p: bytearray(HISTORIES) for p in POLICIES}
    groups = ("all", "all arrivals", "4 O and 4 N")
    totals = {(g, p): Counter() for g in groups for p in POLICIES}
    successor = dict(pairwise(POLICIES))
    contrasts = {f"{p} -> {q}": Counter() for p, q in successor.items()}
    contrasts.update({f"{p} mirror": Counter() for p in POLICIES})
    fields = ("policy", "arrivals", "tickets", "served", "pending", "oldest", "misses")
    for line, row in rows(path, fields):
        p, a, t = row[:3]
        if p not in seen or a not in ARRIVALS or t not in TICKETS:
            raise ValueError(f"{path}:{line}: invalid key {row[:3]}")
        key = ARRIVALS[a] * len(TICKETS) + TICKETS[t]
        if seen[p][key]:
            raise ValueError(f"{path}:{line}: duplicate key {row[:3]}")
        seen[p][key] = 1
        expected = intervals(p, a, t)
        if row[3:] != tuple(map(str, expected)):
            raise ValueError(f"{path}:{line}: {row[:3]} expected {expected}, found {row[3:]}")
        for group, include in zip(groups, (True, "0" not in a, t.count("O") == 4)):
            if include:
                c = totals[group, p]
                c["rows"] += 1
                c["E"] += "E" in row[3]
                c["pending"] += row[4] != "-"
                c["oldest"] += int(row[5])
                c["misses"] += int(row[6])
                c["nine"] += row[5] == "9"
        # Every counterpart is also required to pass the row check before reporting.
        if p in successor:
            q = successor[p]
            compare(contrasts[f"{p} -> {q}"], expected, intervals(q, a, t))
        if t[0] == "O":  # Count each complementary pair once, O-first to N-first.
            compare(contrasts[f"{p} mirror"], expected, intervals(p, a, t.translate(MIRROR)))
    for p, flags in seen.items():
        if 0 in flags:
            i, j = divmod(flags.index(0), len(TICKETS))
            raise ValueError(f"{path}: missing key {(p, tuple(ARRIVALS)[i], tuple(TICKETS)[j])}")
    return totals, contrasts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        day = audit_day(args.directory / "day.csv")
        totals, contrasts = audit_week(args.directory / "week.csv")
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"Audit failed: {exc}\n")
    print(f"Verified {day.total()} day rows and {HISTORIES * len(POLICIES)} week rows.")
    print("Day         E paid   F paid   unused")
    for p in POLICIES:
        print(f"{p:10} {day[p, 'E']:7} {day[p, 'F']:8} {day[p, '-']:8}")
    print("Week          policy      rows  E paid   pending  sum oldest  sum misses  oldest=9")
    for (group, p), c in totals.items():
        print(f"{group:13} {p:8} {c['rows']:7} {c['E']:7} {c['pending']:9}"
              f" {c['oldest']:11} {c['misses']:11} {c['nine']:9}")
    print("Matched histories and ticket mirrors (O-first to N-first, same arrivals).")
    print("Pair counts        pairs  served≠  pending≠  E paid≠  oldest↓  oldest=  oldest↑  misses≠")
    for label, c in contrasts.items():
        same = c["pairs"] - c["shorter"] - c["longer"]
        print(f"{label:17} {c['pairs']:6} {c['payments']:8} {c['pending']:9} {c['E']:8}"
              f" {c['shorter']:8} {same:8} {c['longer']:8} {c['misses']:8}")


if __name__ == "__main__":
    main()
