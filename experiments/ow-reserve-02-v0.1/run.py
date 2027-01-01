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


def tuesday(out, old):
    rows, checks, controls = [], Counter(), []

    def verify(tag, ok):
        require(ok, tag)
        checks[tag] += 1

    for scan, arrival, ticket in itertools.product((0, 1), (0, 1), "ON"):
        new = "F" if arrival else None
        same_cell = {}
        for policy in POLICIES:
            fields = dict(policy=policy, scan=scan, arrival=arrival, ticket=ticket)
            args = (policy, old, new, scan, ticket)
            r = allocate(*args)
            rows.append(dict(**fields, **r))
            same_cell[policy] = r["served"]
            verify("at_most_one", len(r["served"]) == 1)
            for label, change in (
                ("duplicate", dict(duplicate=True)), ("reverse_input", dict(reverse=True)),
                ("swap_names", dict(names={old: "F", new: "E"}))):
                result = allocate(*args, **change)
                verify(label, r == result)
                controls.append(dict(test=label, **fields, **result))
            for amount in (0, 50, 200):
                result = allocate(*args, amount=amount)
                want = (r["admitted"] + arrival) if amount == 200 else 0
                verify(f"capacity_{amount}", amount - result["unused"] == 100 * want)
                controls.append(dict(test=f"capacity_{amount}", **fields, **result))
            for state in ("recovered", "withdrawn", "satisfied", "unknown", "no_consent"):
                result = allocate(*args, state=state)
                verify(state, old not in result["served"] and
                       result["open_old"] == int(state in ("unknown", "no_consent")))
                controls.append(dict(test=state, **fields, **result))
                if policy == "age":
                    broken = allocate(*args, state=state, unsafe=True)
                    verify("detect_stale_payment", old in broken["served"])
                    controls.append(dict(test="unsafe_" + state, **fields, **broken))
            for identity in ("E", "F"):
                yes = int(identity in r["served"])
                verify("missing_receipt", evidence([]) == "UNKNOWN")
                verify("conflicting_receipt", evidence([yes, 1-yes]) == "UNKNOWN")
                verify("duplicate_receipt", evidence([yes, yes]) == evidence([yes]))
        verify("record_alone", same_cell["reset"] == same_cell["record"])
        if scan:
            verify("scan_substitution", same_cell["reset"] == same_cell["return"])
        elif not arrival:
            verify("quiet_day", list(same_cell.values()) == ["-", "-", "E", "E"])
        elif ticket == "N":
            verify("new_ticket", list(same_cell.values()) == ["F", "F", "F", "E"])
    save(out / "day.csv", rows)
    save(out / "controls.csv", controls)
    totals = {}
    for p in POLICIES:
        selected = [r for r in rows if r["policy"] == p]
        totals[p] = {person: sum(r["served"] == person for r in selected)
                     for person in ("E", "F", "-")}
    return totals, checks


def follow(policy, arrivals, tickets):
    """Unpaid claims stay in the observer ledger even if the bank has lost them."""
    pending = {"E": 0}
    history = []
    misses = longest = 1  # Monday's missed basket
    for day, (a, t) in enumerate(zip(arrivals, tickets), 1):
        old = next(iter(pending), None)
        new = str(day) if a == "1" else None
        if new:
            pending[new] = day
        row = allocate(policy, old, new, 0, t)
        paid = row["served"]
        history.append(paid)
        if paid != "-":
            del pending[paid]
        require(len(pending) <= 1, "arrival bound")
        if pending:
            misses += 1
            longest = max(longest, day - next(iter(pending.values())) + 1)
    return "".join(history), next(iter(pending), "-"), longest, misses


def extension(out):
    totals = {p: Counter() for p in POLICIES}
    arrivals = ["".join(w) for w in itertools.product("01", repeat=8)]
    tickets = ["".join(w) for w in itertools.product("ON", repeat=8)]
    # Only the equal-rank policy uses tickets in this no-scan extension.
    with (out / "week.csv").open("w", newline="", encoding="utf-8") as file:
        table = csv.writer(file, lineterminator="\n")
        table.writerow(["policy", "arrivals", "tickets", "served", "pending", "oldest", "misses"])
        for a in arrivals:
            fixed = {p: follow(p, a, tickets[0]) for p in ("reset", "record", "age")}
            for t in tickets:
                for p in POLICIES:
                    result = follow(p, a, t) if p == "return" else fixed[p]
                    served, waiting, longest, misses = result
                    table.writerow([p, a, t, *result])
                    summary = totals[p]
                    summary["rows"] += 1
                    summary["cleared"] += waiting == "-"
                    summary["E_paid"] += "E" in served
                    summary["purchases"] += 8 - served.count("-")
                    summary["maximum_misses_one_person"] = max(
                        summary["maximum_misses_one_person"], longest)
                    if p in ("return", "age") and "0" in a:
                        require(waiting == "-", "first quiet day")
                    if p == "age":
                        require(longest == 1, "one-evening bound")
                    if a == "11111111":
                        require(misses == 9 and "-" not in served, "saturated record")
                        if p in ("age", "reset"):
                            require(waiting == ("8" if p == "age" else "E"), "last open")
                        summary["full_E_still_waiting"] += waiting == "E"
    return totals


def overload(out):
    # Outside the one-new-arrival assumption. A fixed tie between F and G.
    rows = []
    for order in ("FG", "GF"):
        queue = ["E"]
        for d, arrivals in enumerate((order, "H"), 1):
            queue.extend(arrivals)
            pot = Reserve()
            pot.refill(d, 100)
            pot.buy(queue.pop(0))
            rows.append(dict(day=d, order=order, new=arrivals, paid=pot.receipts[0],
                             remaining="".join(queue)))
        require(order[1] in queue, "overload must break the one-evening bound")
    save(out / "overload.csv", rows)


def main(out):
    protocol = (HERE / "PROTOCOL.md").read_bytes()
    require(hashlib.sha256(protocol).hexdigest() == (HERE / "PROTOCOL.sha256").read_text().split()[0],
            "protocol integrity")
    out.mkdir(parents=True, exist_ok=True)
    old = monday()
    day, checks = tuesday(out, old)
    week = extension(out)
    overload(out)
    result = dict(day=day, extension=week, checks=checks)
    (out / "summary.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n",
                                      encoding="utf-8")
    print("B settled Monday. E missed. Tuesday (E, F, unused):")
    for p, counts in day.items():
        print(f"{p:8}", *counts.values())
    print("Full intake: 8 Tuesday-onward baskets, 9 missed person-days.")
    print("All built-in checks passed.")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output"))
