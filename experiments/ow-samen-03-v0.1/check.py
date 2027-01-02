"""Tweede berekening OW-SAMEN-03. Alleen de standaardbibliotheek, Python 3.10+.

Start met python3 check.py naast voorkeur.csv, uitvoering.csv en wissels.csv.
De controle leest geen simulatorcode, ingevoerde totalen of verwachte uitkomsten.
"""
import csv
from itertools import combinations, product
from pathlib import Path


REGELS = ("nu", "waarde", "oud", "blijven")
WAARDEN = tuple(map("".join, product("123", repeat=5)))
ANTWOORDEN = tuple(map("".join, product("JN?", repeat=5)))


def lees(pad, vereist):
    with pad.open(encoding="utf-8-sig", newline="") as f:
        lezer = csv.DictReader(f)
        kop = lezer.fieldnames or []
        if len(set(kop)) != len(kop) or not set(vereist).issubset(kop):
            raise ValueError(f"{pad.name} heeft ongeldige kolommen {kop}")
        for r in lezer:
            if None in r or any(r[k] is None for k in vereist):
                raise ValueError(f"{pad.name}, regel {lezer.line_num} heeft onvolledige velden")
            yield r


def neem(sleutel, over, bestand):
    if sleutel not in over:
        raise ValueError(f"{bestand} heeft een onbekende of dubbele sleutel {sleutel}")
    over.remove(sleutel)


def volledig(over, bestand):
    if over:
        raise ValueError(f"In {bestand} ontbreken {len(over)} rijen, waaronder {min(over)}")


def dagen(indices):
    return "".join("1" if dag in indices else "0" for dag in range(5))


def optimaal(v):
    # Een 3 levert één punt op. Een 1 kan een optimum uitsluitend verlagen.
    # Bij vrije ruimte mogen alle combinaties van neutrale dagen (2) erbij.
    positief = [i for i, x in enumerate(v) if x == "3"]
    neutraal = [i for i, x in enumerate(v) if x == "2"]
    score = min(3, len(positief))
    keuzes = {
        dagen(p + n)
        for p in combinations(positief, score)
        for k in range(4 - score)
        for n in combinations(neutraal, k)
    }
    return score, keuzes


def voorkeur(mapje):
    tabel = {v: optimaal(v) for v in WAARDEN}
    over = set(tabel)
    for r in lees(mapje / "voorkeur.csv", ["v", "best", "sets"]):
        v = r["v"]
        neem(v, over, "voorkeur.csv")
        score, opties = tabel[v]
        invoer = r["sets"].split("|")
        if (r["best"] != str(score) or len(invoer) != len(opties)
                or set(invoer) != opties):
            raise ValueError(f"Optimum of opties onjuist voor waardereeks {v}")
    volledig(over, "voorkeur.csv")
    print(f"{len(tabel)} waardereeksen gecontroleerd, alle optimale opties kloppen.")
    return tabel


def wissels(mapje, tabel):
    # Een lexicografisch geordend paar met één verschil heeft de lage waarde links.
    over = {
        (a, b) for a, b in combinations(WAARDEN, 2)
        if sum(x != y for x, y in zip(a, b)) == 1
    }
    aantal = len(over)
    zonder_gedeelde_keuze = 0
    for r in lees(mapje / "wissels.csv", ["low", "high", "disjoint"]):
        a, b = r["low"], r["high"]
        neem((a, b), over, "wissels.csv")
        disjunct = tabel[a][1].isdisjoint(tabel[b][1])
        if r["disjoint"] != str(int(disjunct)):
            raise ValueError(f"Onjuiste vergelijking van {a} met {b}")
        zonder_gedeelde_keuze += int(disjunct)
    volledig(over, "wissels.csv")
    print(f"{aantal} wissels gecontroleerd, {zonder_gedeelde_keuze} zonder gedeeld optimum.")


def uitvoering(mapje):
    over = set(product(WAARDEN, ANTWOORDEN))
    aantal = len(over)
    totalen = {k: dict(boekingen=0, nee=0, onbekend=0, gemist=0) for k in REGELS}
    hoog = {v: [i for i, x in enumerate(v) if x == "3"][:3] for v in WAARDEN}
    ja = {a: [i for i, x in enumerate(a) if x == "J"][:3] for a in ANTWOORDEN}
    for r in lees(mapje / "uitvoering.csv", ["v", "a", *REGELS]):
        v, a = r["v"], r["a"]
        neem((v, a), over, "uitvoering.csv")
        start = ja[a][0] if ja[a] else 5
        # Selecteer de eerste drie passende dagen. Zo wordt de budgetgrens
        # toegepast zonder een kasboek of de waargenomen uitkomsten te gebruiken.
        gepland = {
            "nu": ja[a],
            "waarde": hoog[v],
            "oud": list(range(start, min(5, start + 3))),
            "blijven": [0, 1, 2],
        }
        for k, betaald in gepland.items():
            verwacht = dagen(betaald)
            if r[k] != verwacht:
                raise ValueError(f"{v} {a} {k} geeft {r[k]!r}, tweede berekening {verwacht}")
            t = totalen[k]
            t["boekingen"] += len(betaald)
            t["nee"] += sum(a[i] == "N" for i in betaald)
            t["onbekend"] += sum(a[i] == "?" for i in betaald)
            # Het derde betaalmoment moet strikt vóór de gemiste ronde liggen.
            if len(betaald) == 3 and any(a[i] != "J" for i in betaald):
                t["gemist"] += sum(i > betaald[-1] for i in ja[a])
    volledig(over, "uitvoering.csv")
    print(f"{aantal} invoerparen en {aantal * len(REGELS)} boekingsreeksen gecontroleerd.")
    for k in REGELS:
        print(k, totalen[k])
    return totalen


def check(mapnaam=None):
    mapje = Path(__file__).resolve().parent if mapnaam is None else Path(mapnaam)
    tabel = voorkeur(mapje)
    wissels(mapje, tabel)
    return uitvoering(mapje)


if __name__ == "__main__":
    check()
