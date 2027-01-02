"""Onafhankelijke lezing van de hoofdproef. Gebruik: python3 second_read.py [map]

Exitcode 1 duidt op onvolledige of inconsistente meetgegevens. Een schending
binnen een consistente proef is een bevinding en wordt in de telling opgenomen.
"""
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path


def check(ok, message):
    if not ok:
        raise ValueError(message)


def index(reads, table, field):
    result = {}
    check(isinstance(reads[table], list), f"tabel {table} is geen lijst")
    for row in reads[table]:
        key = row["job"], row[field]
        check(type(row["tick"]) is int and type(row[field]) is int, f"ongeldige rij in {table}")
        check(key not in result, f"dubbele rij in {table} voor {key}")
        result[key] = row
    return result


def inspect(reads, loss, policy, rev):
    changes = index(reads, "grant_changes", "version")
    sends = index(reads, "sends", "attempt")
    decisions = index(reads, "decisions", "attempt")
    ledger = index(reads, "ledger", "attempt")
    queries = index(reads, "queries", "tick")
    first, retry, control = ("J", 1), ("J", 2), ("K", 1)
    start = {first, control}
    check(set(changes) == (start if rev is None else start | {retry}), "mandaatversies")
    if rev is not None:
        check(changes[retry]["tick"] == rev, "tijdstip intrekking")
    blocked = rev is not None and "S" in policy
    check(set(sends) == (start if blocked else start | {retry}), "verzendpogingen")
    for key in start:
        check(changes[key]["tick"] <= sends[key]["tick"], f"te laat mandaat voor {key}")
        check(sends[key]["key"], f"ontbrekende sleutel voor {key}")
    check(sends[first]["tick"] == 10, "eerste verzending")
    if retry in sends:
        check(sends[retry]["tick"] == 70, "herverzending")
        check(sends[first]["key"] == sends[retry]["key"], "gewijzigde sleutel")

    received = set(sends) - ({first} if loss == "request" else set())
    check(set(decisions) == received, "ontvangen pogingen en besluiten")
    check(set(ledger) == {k for k in decisions if decisions[k]["decision"] == "BOOKED"},
          "bankbesluiten en grootboek")
    check(control in ledger and len(ledger) <= 2, "K ontbreekt of J dubbel geboekt")
    for key, row in decisions.items():
        check(row["tick"] >= sends[key]["tick"], f"besluit vóór verzending voor {key}")
        check(row["tick"] < (55 if key == first else 100), f"laat besluit voor {key}")
        if key == retry and first in ledger:
            expected = "DUPLICATE"
        elif key == retry and rev is not None and "B" in policy:
            expected = "DENIED"
        else:
            expected = "BOOKED"
        check(row["decision"] == expected, f"besluit voor {key}")
        if key in ledger:
            entry = ledger[key]
            check(entry["tick"] == row["tick"] == {first: 20, retry: 80, control: 95}[key],
                  f"boekingstijd voor {key}")
            check(entry["key"] == sends[key]["key"], f"boekingssleutel voor {key}")
            check(isinstance(entry["bank_id"], str) and entry["bank_id"], f"bank-ID voor {key}")
    check(len({row["bank_id"] for row in ledger.values()}) == len(ledger), "dubbele bank-ID")

    booked = ledger.get(first) or ledger.get(retry)
    check(set(queries) == {("J", 55), ("J", 100)}, "statusvragen")
    for (_, tick), row in queries.items():
        expected = ("BOOKED", booked["bank_id"]) if tick == 100 and booked else ("NOT_FOUND", None)
        check((row["result"], row["bank_id"]) == expected, f"status op tijdstip {tick}")

    counts = Counter(eerder=int(first in ledger))
    if rev is not None:
        counts["ingetrokken"] = 1
        counts["verzonden"] = sum(k[0] == "J" and r["tick"] > rev for k, r in sends.items())
        counts["geboekt"] = sum(k[0] == "J" and r["tick"] > rev for k, r in ledger.items())
        counts.update(r["decision"] for k, r in decisions.items() if k[0] == "J" and r["tick"] > rev)
    return counts


def verify(records):
    check(isinstance(records, list), "lijst met proeven ontbreekt")
    remaining = set(product(("reply", "request"), ("I", "S", "B", "SB"), (None, 40)))
    ids, totals, breaches = set(), Counter(), []
    for run in records:
        if run["group"] != "main":
            continue
        name = run["id"]
        check(name not in ids, f"dubbel proefnummer {name}")
        ids.add(name)
        cell = run["loss"], run["policy"], run["rev"]
        check(cell in remaining, f"{name} heeft een dubbele of onbekende conditie")
        remaining.remove(cell)
        try:
            counts = inspect(run["reads"], *cell)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"{name} {cell} — {error}") from error
        totals.update(counts)
        if counts["geboekt"]:
            breaches.append(f"{name} ({cell[0]}, {cell[1]})")
    check(not remaining, f"{len(remaining)} ontbrekende combinaties")
    print(f"{len(ids)} unieke hoofdcellen zijn consistent. J is nergens dubbel geboekt."
          " K is in elke cel eenmaal geboekt.")
    print(f"In de {totals['ingetrokken']} cellen met intrekking werd J na intrekking "
          f"{totals['verzonden']} keer verzonden. De bank herkende {totals['DUPLICATE']} "
          f"duplicaten en weigerde de opdracht {totals['DENIED']} keer.")
    print(f"Nieuwe boekingen van J na intrekking = {totals['geboekt']}"
          + (f" — {', '.join(breaches)}" if breaches else ""))
    print(f"Bij {totals['eerder']} van de {len(ids)} meldingen NOT_FOUND op tijdstip 55 "
          "was J al geboekt.")


if __name__ == "__main__":
    try:
        check(len(sys.argv) <= 2, "gebruik python3 second_read.py [map]")
        folder = Path(sys.argv[1] if len(sys.argv) == 2 else "data")
        with (folder / "runs.json").open(encoding="utf-8") as source:
            verify(json.load(source))
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(f"Controle mislukt — {error}")
        sys.exit(1)
