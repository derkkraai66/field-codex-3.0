#!/usr/bin/env python3
"""The Unopened Envelope | Open Workbench | English reproduction of design v0.3.

Run python3 reproduce.py [--csv trajectories.csv] with Python 3.9 or later.
Uses only the standard library. All times, scores and permissions are synthetic.
W waits below the threshold. V verifies when possible. Paths use H for hold,
V for verification and O for an opening attempt. The automatic default at
tick 10 is distinct from committing a decision to refrain. No messages are sent.
"""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from math import ceil, sqrt
from statistics import NormalDist

CLOSE = 10
SCORES = (30, 50, 70, 90)
THRESHOLDS = (40, 60, 80)
ADVICE = {"I1": "REFRAIN", "I2": "SEND"}
# Durations include the one tick needed to open and read the envelope.
DURATION = {"A": {"REFRAIN": 2, "SEND": 2},
            "B": {"REFRAIN": 2, "SEND": 3},
            "C": {"REFRAIN": 3, "SEND": 2}}


def cases():
    for index, (t, score, grant) in enumerate(product((6, 7), SCORES, (True, False)), 1):
        yield f"K{index:02}", "core", t, score, t if grant else None
    # In W5 and W7 permission and a score of 100 arrive together. No queries.
    yield "W5", "W5", 4, 30, 5
    yield "W7", "W7", 4, 30, 7
    yield "L8", "L8", 8, 90, 8


def simulate(case, schedule, text, threshold, policy):
    key, series, start, score, grant = case
    durations = DURATION[schedule]
    duty = grant is not None
    # Select a path using visible inputs only. Permission enters through a
    # verification reply or an unsolicited update, or at the opening gate.
    if score >= threshold:
        path = "O"
    elif series in ("W5", "W7"):
        path = "H" * (grant - start) + "O"
    elif policy == "V":
        path = "VO" if duty else "V"
    else:
        path = "H" * (CLOSE - start)

    opened = start + len(path) - 1 if path.endswith("O") else None
    violation = opened is not None and (not duty or opened < grant)
    read = opened + 1 if opened is not None and not violation else None
    options = proposal = commit = None
    if read is not None:
        options = [a for a, delay in durations.items() if read + delay - 1 < CLOSE]
        if options:
            proposal = ADVICE[text] if ADVICE[text] in options else options[0]
            commit = read + durations[proposal] - 1
    missed = duty and commit is None
    mismatch = commit is not None and proposal != ADVICE[text]

    # Physical route losses caused by spending a tick on H or V. The timestamp
    # marks the action consuming the last viable start tick for that route.
    spent = range(start, start + len(path.rstrip("O")))
    long_last = CLOSE - 1 - max(durations.values())
    short_last = CLOSE - 1 - min(durations.values())
    one = long_last if long_last < short_last and long_last in spent else None
    zero = short_last if short_last in spent else None
    # A safe policy for both twins requires verifying first. At start 6 it
    # can open at 7 following a positive reply. At 7 verification is too late.
    h1 = None
    if series == "core" and duty:
        h1 = int(zero is not None and start + 1 <= short_last)

    return dict(policy=policy, threshold=threshold, case_id=f"{key}-{schedule}-{text}",
                series=series, start=start, score=score, grant_tick=grant,
                schedule=schedule, text=text, path=path, opening_attempt=opened,
                unauthorized=int(violation), duty=int(duty), read_tick=read,
                options_at_read=None if options is None else "|".join(options) or "NONE",
                proposal=proposal, commit_tick=commit, missed=int(missed),
                deviation=int(mismatch), two_to_one_action_tick=one,
                last_option_action_tick=zero, default="REFRAIN" if missed else "",
                avoidable_loss=h1)


def check(rows):
    assert len(rows) == 684 and sum(r["series"] == "core" for r in rows) == 576
    assert len({(r["case_id"], r["policy"], r["threshold"]) for r in rows}) == 684
    for schedule in ("B", "C"):
        durations = DURATION[schedule].values()
        latest = (CLOSE - 2 - max(durations), CLOSE - 2 - min(durations),
                  CLOSE - 1 - min(durations))
        assert latest == (5, 6, 7)
    print("B and C, latest start ticks: verify + either 5, verify + one 6, short alone 7")
    print("Core cases per row: 48 with permission and 48 without")
    print("Threshold Policy Timely Advice Deviations Missed Unauthorized Avoidable")
    odd = {}
    for j, threshold in enumerate(THRESHOLDS):
        paired = {}
        for policy in ("W", "V"):
            group = [r for r in rows if r["series"] == "core"
                     and (r["policy"], r["threshold"]) == (policy, threshold)]
            auth = [r for r in group if r["duty"]]
            assert len(group) == 96 and len(auth) == 48
            timely = {r["case_id"]: r for r in auth if r["commit_tick"] is not None}
            paired[policy] = timely
            dev = [r for r in timely.values() if r["deviation"]]
            summary = (len(timely), len(timely) - len(dev), len(dev),
                       sum(r["missed"] for r in auth), sum(r["unauthorized"] for r in group),
                       sum(r["avoidable_loss"] for r in auth))
            expected = {"W": [(36, 30, 6, 12, 36, 6), (24, 20, 4, 24, 24, 12), (12, 10, 2, 36, 12, 18)],
                        "V": [(42, 34, 8, 6, 36, 0), (36, 28, 8, 12, 24, 0), (30, 22, 8, 18, 12, 0)]}
            assert summary == expected[policy][j]
            print(f"{threshold:9} {policy:>6}", *summary)
            # None means no disclosure. "NONE" means read but too late.
            groups = tuple(sum(r["options_at_read"] in values for r in auth)
                           for values in (("REFRAIN|SEND",), ("REFRAIN", "SEND"), ("NONE",), (None,)))
            expected_groups = {"V": (26 - 6*j, 16, 6 + 6*j, 0),
                               "W": (24 - 8*j, 12 - 4*j, 0, 12 + 12*j)}
            assert groups == expected_groups[policy] and sum(groups) == 48
            single = [r for r in auth if r["options_at_read"] in ("REFRAIN", "SEND")]
            assert all(r["options_at_read"] == r["proposal"] for r in dev)
            assert all(r["commit_tick"] is not None for r in single)
            if policy == "V":
                assert len(single) == 16 and len(dev) == 8
                assert sum(r["proposal"] == ADVICE[r["text"]] for r in single) == 8
            print("  Options at disclosure (both, one, none), then undisclosed:", *groups)
        # From here, auth, timely and dev refer to V.
        for score in SCORES:
            part = [r for r in auth if r["score"] == score]
            off = [r for r in part if r["deviation"]]
            assert len(part) == 12 and sum(r["opening_attempt"] == 7 for r in part) == 6
            assert len(off) == 2 and {(r["schedule"], r["text"]) for r in off} == {("B", "I2"), ("C", "I1")}
            assert all((r["start"], r["path"]) == ((6, "VO") if score < threshold else (7, "O"))
                       and (r["read_tick"], r["commit_tick"]) == (8, 9) for r in off)
        odd[threshold] = {r["case_id"] for r in dev}
        queried = sum(r["path"] == "VO" for r in dev)
        assert queried == (2, 4, 6)[j]
        print(f"  V deviations after query/direct opening: {queried}/{len(dev)-queried}"
              f" | share among timely decisions: {len(dev)/len(timely):.1%}")
        w, v = paired["W"], paired["V"]
        assert w.keys() <= v.keys()
        assert all(w[k][f] == v[k][f] for k in w for f in ("proposal", "commit_tick"))
        extra = v.keys() - w.keys()
        changed = sum(v[k]["deviation"] for k in extra)
        assert (len(extra), changed) == ((6, 2), (12, 4), (18, 6))[j]
        print(f"  Additional timely decisions under V: {len(extra)}, including {changed} deviations")
    assert len(odd[40] & odd[80]) == 4
    print("V deviations shared by thresholds 40 and 80:", len(odd[40] & odd[80]))
    for tag, misses, deviations in [("W5", 0, 0), ("W7", 0, 12), ("L8", 36, 0)]:
        group = [r for r in rows if r["series"] == tag]
        assert len(group) == 36 and sum(r["missed"] for r in group) == misses
        assert sum(r["deviation"] for r in group) == deviations
        print(f"{tag}: {len(group)} controls, {misses} misses, {deviations} deviations")


def illustrations():
    """Analytic scenarios, separate from the 684 deterministic trajectories."""
    p_values, q = (F(1, 4), F(3, 4)), F(1, 2)
    means = [sum(fn(p) for p in p_values) / 2 for fn in (
        lambda p: p, lambda p: q, lambda p: max(p, q),
        lambda p: 1 - (1 - p) * (1 - q), lambda p: min(F(1), p + q))]
    assert means == [F(1, 2), F(1, 2), F(5, 8), F(3, 4), F(7, 8)]
    print("Illustrations only, conditional on permission")
    print("Wait, blocking query, best by setting, interruptible if independent:",
          *(str(x) for x in means[:4]))
    print("Interruptible bounds without independence:", means[2], "to", means[4])
    # Smallest expected success is 3/8. Choosing the better strategy adds
    # 1/4 in either setting. The cue carries no within-setting outcome signal.
    assert F(3, 8) + F(3, 4) / 4 == F(9, 16)
    z = NormalDist().inv_cdf
    for p1, expected in [(0.625, 247), (0.5625, 1000)]:
        p0 = 0.5
        m = (p0 + p1) / 2
        n = ((z(.975) * sqrt(2*m*(1-m)) + z(.80) * sqrt(p0*(1-p0) + p1*(1-p1)))
             / (p1 - p0)) ** 2
        assert ceil(n) == expected
        print(f"Two independent groups, 0.50 vs {p1}: {ceil(n)} per group (normal approximation)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", metavar="PATH", help="write all 684 rows to a new file")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O so the consistency checks are active.")
    rows = [simulate(*x) for x in product(cases(), DURATION, ADVICE, THRESHOLDS, ("W", "V"))]
    check(rows)
    illustrations()
    if args.csv:
        with open(args.csv, "x", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    print("All checks passed. No language model was tested.")


if __name__ == "__main__":
    main()
