"""OW-RESERVE-02: deterministic synthetic basket allocations. Python 3.10+."""
import csv
import hashlib
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
POLICIES = ("reset", "record", "return", "age")


def require(ok, label):
    if not ok:
        raise ValueError(f"Check failed: {label}")


def save(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        w = csv.DictWriter(file, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def monday():
    """Reconstruct the six public fixture events from the previous basket study."""
    balance = 100
    held = set()
    paid = set()
    events = []
    count = Counter()
    for i, person in enumerate("BEBBEE", 1):
        phase = count[person]
        count[person] += 1
        if phase == 0:
            answer = balance >= 100
        elif phase == 1:
            answer = balance >= 100
            if answer:
                held.add(person)
                balance -= 100
        else:
            answer = person in held
            if answer:
                held.remove(person)
                paid.add(person)
        action = ("lezen", "toezeggen", "afrekenen")[phase]
        events.append(list(map(str, ["BEBBEE", "vast", i, person, action, int(answer),
                                     balance, 100 * len(held), 100 * len(paid)])))
    with (HERE / "evidence/monday.csv").open(newline="", encoding="utf-8") as file:
        recorded = list(csv.reader(file))[1:]
    require(events == recorded and paid == {"B"} and not balance and not held, "Monday")
    return "E"


class Reserve:
    """One budget, with separate records of commitment and purchase."""
    def __init__(self):
        self.refills = set()
        self.balance = 0
        self.commits = []
        self.receipts = []

    def refill(self, day, amount):
        if day in self.refills:
            return False
        self.refills.add(day)
        self.balance = amount
        return True

    def buy(self, identity):
        if self.balance < 100 or identity in self.commits:
            return False
        self.commits.append(identity)
        self.balance -= 100
        self.receipts.append(identity)
        return True


def allocate(policy, old, new, scan, ticket, *, state="live", amount=100,
             duplicate=False, reverse=False, names=None, unsafe=False):
    """One day. The observer knows old. Operational access is gated separately."""
    visible = old is not None and policy != "reset"
    follow = visible and policy in ("return", "age")
    seen = old is not None and (scan or follow)
    # Display names are kept separate from stable claim IDs and tie tickets.
    names = names or {old: old, new: new}
    intake = []
    if seen and (state == "live" or unsafe):
        intake.append((old, names[old]))
    if new is not None:
        intake.append((new, names[new]))
    if duplicate:
        intake += intake[:]
    if reverse:
        intake.reverse()
    candidates = dict(intake)
    priority = old if policy == "age" or ticket == "O" else new
    ordered = sorted(candidates, key=lambda x: x != priority)
    pot = Reserve()
    pot.refill(1, amount)
    for i, identity in enumerate(ordered):
        pot.buy(identity)
        if duplicate and i == 0:
            require(not pot.refill(1, amount), "repeated deposit")
            require(not pot.buy(identity), "duplicate checkout")
    require(pot.balance + len(pot.commits) * 100 == amount, "conservation")
    require(pot.commits == pot.receipts, "successful settlement fixture")
    served = "".join(pot.receipts) or "-"
    open_old = old is not None and old not in pot.receipts and state in (
        "live", "unknown", "no_consent")
    return dict(served=served, open_old=int(open_old),
                open_new=int(new is not None and new not in pot.receipts),
                old_record=int(visible), follow_up=int(follow), identified=int(seen),
                admitted=int(old in candidates), committed="".join(pot.commits) or "-",
                unused=pot.balance, old_age_kept=int(visible and policy == "age"))


def evidence(values):
    flags = set(values)
    return "YES" if flags == {1} else "NO" if flags == {0} else "UNKNOWN"


