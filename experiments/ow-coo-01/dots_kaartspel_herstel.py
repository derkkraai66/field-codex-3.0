"""Dots kaartspel: herstelvoorstel na Astra's tegenvoorbeeld C03.

Herkomst
  Status           voorgesteld, niet gepubliceerd, niet in gebruik. Geen nieuwe versie van het protocol
  Initiatief       Astra vond C03 op 24 december 2026
  Inhoud           Claude (Opus 5.6). De richting staat al als hypothese in Astra's rapport:
                   leg de trekking duurzaam vast voordat je toont
  Controle         geen
  Vooraf gelezen   OW-COO-01-Dots-kaartspel-reproductie-v0.1.md en het runbewijs, inclusief independent_check.py
  Niet gelezen     OW-COO-01 v0.2

Wat er mis was in v0.1
  De kaarten van een week werden pas na het tonen opgeslagen. Na uitval werden ze opnieuw berekend
  uit de vragen die op dat moment open zijn. Sloot er intussen een vraag, dan schoof er een nieuwe kaart in.
  De simulatie hield de open vragen binnen een week gelijk, dus code en toets deelden dezelfde aanname.

Herstel: klaarleggen, tonen, afvinken
  1. Klaarleggen: kies de kaarten en sla ze op, met de week erbij.
  2. Tonen: laat de klaargelegde kaarten zien, zonder de gesloten vragen. Er komt nooit een andere voor terug.
  3. Afvinken: sla op wat er in die week echt getoond is. Klaargelegd is nog niet getoond.
  Valt het spel uit, dan liggen dezelfde kaarten nog klaar, ook in een latere week.
  Wat klaarlag maar niet is afgevinkt, blijft als "onzeker" in het register staan.
  Dezelfde kaart twee keer zien na uitval blijft mogelijk. Zonder bericht van de lezer is dat niet uit te sluiten.

Gevonden bij het bouwen, met de zaden 0 tot en met 19999
  Twee fouten in eerdere versies van dit herstel. Een klaargelegde kaart telde als getoond, ook als zij dat
  nooit was. En de rondewisselregel keek alleen naar de eerste trekking, die ook ongezien kan vervallen.
  De telling in de toets gebruikt daarom 20.000 nieuwe zaden, vanaf 20000.
Grens
  De simulatie laat het spel expres vaak uitvallen en sluit vaak juist getoonde vragen. De aantallen zeggen
  dus niets over de kans in het echt. Er is geen echt scherm en geen lezer.

v0.1 (dots_kaartspel.py) blijft ongewijzigd en is nodig om dit bestand te draaien.
Gebruik:  python3 -I dots_kaartspel_herstel.py
"""
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dots_kaartspel as v1  # noqa: E402

PER_WEEK = v1.PER_WEEK


def nieuw_spel(zaad):
    return {**v1.nieuw_spel(zaad), "klaar": None, "onzeker": []}


def volgende(staat, open_vragen):
    """De volgende kaarten. Wat het laatst getoond is, komt niet direct terug zolang het anders kan.
    v0.1 keek daarvoor alleen naar de eerste trekking van een ronde. Die kan ook ongezien vervallen."""
    rng = random.Random(f"{staat['zaad']}:{staat['ronde']}:{staat['positie']}")
    while True:
        kaarten, plek = v1.pak(staat, open_vragen, PER_WEEK)
        rest = staat["volgorde"][staat["positie"]:]
        anders = [v for v in rest if v in open_vragen and v not in staat["laatst"]]
        if not set(kaarten) & set(staat["laatst"]) or len(anders) < len(kaarten):
            return kaarten, plek
        rng.shuffle(rest)
        staat["volgorde"][staat["positie"]:] = rest


def speel(staat, week, open_vragen, tonen, opslaan):
    """Speelt een week: klaarleggen, tonen, afvinken."""
    if week in staat["log"]:
        nog = [v for v in staat["log"][week] if v in open_vragen]
        if nog:
            tonen(nog)
        return
    klaar = staat["klaar"]
    laatste = max([*staat["log"], klaar["week"] if klaar else 0], default=0)
    if not open_vragen or week < laatste:
        return
    if klaar is None or klaar["week"] != week:
        kaarten = []
        if klaar:                                   # klaargelegd in een eerdere week, nooit afgevinkt
            staat["onzeker"].append(klaar)
            kaarten = [v for v in klaar["kaarten"] if v in open_vragen]
        if not kaarten:
            if not v1.pak(staat, open_vragen, 1)[0]:
                v1.schud(staat, open_vragen, staat["ronde"] + 1)
            kaarten, staat["positie"] = volgende(staat, open_vragen)
        klaar = staat["klaar"] = {"week": week, "kaarten": kaarten}
        opslaan(staat)
    nog = [v for v in klaar["kaarten"] if v in open_vragen]
    if nog:
        tonen(nog)
        staat["laatst"] = nog
    rest = [v for v in klaar["kaarten"] if v not in nog]
    if rest:                                        # gesloten voor het afvinken: misschien wel, misschien niet gezien
        staat["onzeker"].append({"week": week, "kaarten": rest})
    staat["log"][week], staat["klaar"] = nog, None
    opslaan(staat)


# ---------------------------------------------------------------- toetsen

def kopie(s):
    k = v1.kopie(s)
    if "klaar" in s:
        k["klaar"], k["onzeker"] = s["klaar"] and dict(s["klaar"]), list(s["onzeker"])
    return k


def verloop(speler, spel, zaad):
    """Als de simulatie van v0.1, maar vragen kunnen nu ook tussen twee herstarts openen en sluiten."""
    r = random.Random(zaad)
    teller = r.randint(1, 80)
    open_, schijf = set(range(teller)), spel(f"spel{zaad}")
    p_mis, p_uitval = r.choice([0, .1, .5]), r.choice([0, .1, .3])
    p_nieuw, p_sluit = r.choice([0, .3, 1]), r.choice([0, .1, .4])
    fouten, foto, getoond, vorige, mag, meeste = set(), {}, defaultdict(set), set(), set(), 0
    for week in range(1, r.randint(20, 160)):
        gemist, gezien = r.random() < p_mis, []
        for _ in range(1 if gemist else r.randint(1, 4)):
            if r.random() < p_nieuw:
                open_.add(teller); teller += 1
            if r.random() < p_sluit and len(open_) > 1:
                net = sorted({v for g in gezien for v in g} & open_)      # vaak juist een net getoonde vraag
                open_.discard(r.choice(net if net and r.random() < .5 else sorted(open_)))
            if gemist:
                continue
            nu = frozenset(open_)

            def tonen(k):
                nonlocal meeste
                if r.random() < p_uitval: raise v1.Uitval
                n, s = schijf["ronde"], set(k)
                if s - nu: fouten.add("gesloten vraag getoond")
                if s - foto.get(n, s): fouten.add("nieuwe vraag voor de volgende keer schudden")
                if len(s) < len(k): fouten.add("zelfde kaart dubbel in een week")
                if not gezien:
                    if (s & getoond[n]) - mag: fouten.add("vraag twee keer in een ronde")
                    if len((foto.get(n, set()) & nu) - getoond[n] - vorige) >= PER_WEEK and (s & vorige) - mag:
                        fouten.add("vraag twee keer achter elkaar")
                elif k != [v for v in gezien[0] if v in nu]:
                    fouten.add("zelfde week, andere kaarten")
                gezien.append(list(k))
                getoond[n] |= s
                uniek = len({v for g in gezien for v in g})
                meeste = max(meeste, uniek)
                if uniek > PER_WEEK: fouten.add("meer dan twee verschillende kaarten in een week")
                if r.random() < p_uitval: raise v1.Uitval

            def opslaan(s):
                nonlocal schijf
                if r.random() < p_uitval: raise v1.Uitval
                n = s["ronde"]
                if n and n not in foto:
                    if n - 1 in foto and (foto[n - 1] & nu) - getoond[n - 1]:
                        fouten.add("vraag heeft ongemerkt haar beurt verloren")
                    foto[n] = set(nu)
                schijf = kopie(s)
                if r.random() < p_uitval: raise v1.Uitval

            try:
                speler(kopie(schijf), week, nu, tonen, opslaan)
            except v1.Uitval:
                pass
        alles = {v for g in gezien for v in g}
        if set(schijf["log"].get(week, [])) - alles:
            fouten.add("afgevinkt, maar nooit getoond")
        if gezien:
            register = set(schijf["log"].get(week, []))
            for t in [schijf.get("klaar"), *schijf.get("onzeker", [])]:
                register |= set(t["kaarten"]) if t and t["week"] == week else set()
            if alles - register:
                fouten.add("getoond, maar niet in het register")
            vorige, mag = alles, (mag - alles if week in schijf["log"] else mag | alles)
    return fouten, meeste


def tel(speler, spel, keren, vanaf=20000):
    uit, meeste = defaultdict(int), 0
    for z in range(vanaf, vanaf + keren):
        f, m = verloop(speler, spel, z)
        meeste = max(meeste, m)
        for x in f:
            uit[x] += 1
    return dict(uit), meeste


# Astra's gerichte proeven, nagebouwd. Elke poging: (week, open vragen, waar het uitvalt)
def proef(speler, staat, pogingen):
    schijf, gezien = kopie(staat), []
    for week, open_, uitval in pogingen:
        bewaard = [0]

        def tonen(k):
            if uitval == "voor tonen": raise v1.Uitval
            gezien.append((week, list(k)))
            if uitval == "na tonen": raise v1.Uitval

        def opslaan(s):
            nonlocal schijf
            schijf = kopie(s)
            bewaard[0] += 1
            if uitval == "na klaarleggen" and bewaard[0] == 1: raise v1.Uitval
            if uitval == "na afvinken" and s.get("klaar") is None: raise v1.Uitval
        try:
            speler(kopie(schijf), week, frozenset(open_), tonen, opslaan)
        except v1.Uitval:
            pass
    return gezien


def gerichte_proeven():
    def begin(n=8, positie=2):
        return {**nieuw_spel("audit"), "ronde": 1, "volgorde": list(range(n)), "positie": positie,
                "laatst": [positie - 2, positie - 1], "log": {1: [positie - 2, positie - 1]}}
    a = set(range(8))
    return [
        ("C01 uitval na tonen, zelfde week", begin(), [(2, a, "na tonen"), (2, a, None)], [(2, [2, 3]), (2, [2, 3])]),
        ("C03 uitval, vraag 2 sluit", begin(), [(2, a, "na tonen"), (2, a - {2}, None)], [(2, [2, 3]), (2, [3])]),
        ("C03 herhaald, 2 en 3 sluiten", begin(), [(2, a, "na tonen"), (2, a - {2}, "na tonen"), (2, a - {2, 3}, None),
                                                   (3, a - {2, 3}, None)], [(2, [2, 3]), (2, [3]), (3, [4, 5])]),
        ("C03 bij het einde van een ronde", begin(positie=6), [(2, a, "na tonen"), (2, a - {6, 7}, None)], [(2, [6, 7])]),
        ("C04 herstart in latere week", begin(), [(2, a, "na tonen"), (4, a, None)], [(2, [2, 3]), (4, [2, 3])]),
        ("C05 vraag sluit na afvinken", begin(), [(2, a, None), (2, a - {2}, None)], [(2, [2, 3]), (2, [3])]),
        ("C06 uitval voor tonen", begin(), [(2, a, "voor tonen"), (2, a, None)], [(2, [2, 3])]),
        ("C06 uitval na klaarleggen, latere week", begin(), [(2, a, "na klaarleggen"), (4, a, None)], [(4, [2, 3])]),
        ("C07 uitval na afvinken", begin(), [(2, a, "na afvinken"), (2, a, None)], [(2, [2, 3]), (2, [2, 3])]),
        ("eerste trekking van een ronde vervalt ongezien",
         {**begin(positie=0), "volgorde": [0, 1, 7, 2, 3, 4, 5, 6], "laatst": [7], "log": {1: [7]}},
         [(2, a, "voor tonen"), (3, a - {0, 1}, None)], "zonder 7"),
        ("C08 oneven aantal, gemiste weken", begin(5), [(4, range(5), None), (6, range(5), None)], [(4, [2, 3]), (6, [4])]),
    ]


# ---------------------------------------------------------------- opzettelijk kapotte versies

def m_eerst_afvinken(staat, week, open_vragen, tonen, opslaan):
    klaar = []
    speel(staat, week, open_vragen, klaar.append, opslaan)
    for k in klaar:
        tonen(k)


def m_aanvullen(staat, week, open_vragen, tonen, opslaan):
    k = staat["klaar"]
    if k and k["week"] == week and set(k["kaarten"]) - open_vragen:
        nog = [v for v in k["kaarten"] if v in open_vragen]
        erbij, staat["positie"] = v1.pak(staat, open_vragen, PER_WEEK - len(nog))
        k["kaarten"] = nog + erbij
    speel(staat, week, open_vragen, tonen, opslaan)


def m_klaargelegd_vergeten(staat, week, open_vragen, tonen, opslaan):
    if staat["klaar"] and staat["klaar"]["week"] < week:
        staat["klaar"] = None
    speel(staat, week, open_vragen, tonen, opslaan)


def m_klaargelegd_telt_als_getoond(staat, week, open_vragen, tonen, opslaan):
    klaar = staat["klaar"]

    def alles_afvinken(s):
        k = klaar or s["klaar"]
        if k and s["klaar"] is None and k["week"] == week and week in s["log"]:
            s["log"][week] = s["laatst"] = k["kaarten"]
        opslaan(s)
    speel(staat, week, open_vragen, tonen, alles_afvinken)


def m_onzeker_weggooien(staat, week, open_vragen, tonen, opslaan):
    def kaal(s):
        s["onzeker"] = []
        opslaan(s)
    oud = staat["klaar"]
    if oud and oud["week"] < week:
        staat["klaar"] = {**oud, "week": week}
    speel(staat, week, open_vragen, tonen, kaal)


def toets(keren=20000):
    goed = True
    print("gerichte proeven op het herstel:")
    for naam, staat, pogingen, verwacht in gerichte_proeven():
        uit = proef(speel, staat, pogingen)
        klopt = uit == verwacht if verwacht != "zonder 7" else len(uit) == 1 and len(uit[0][1]) == 2 and 7 not in uit[0][1]
        print(f"  {'goed' if klopt else 'FOUT'}  {naam:47} {uit}")
        goed &= klopt
    fouten, meeste = tel(speel, nieuw_spel, keren)
    print(f"herstel: {keren} verlopen, overtredingen: {fouten or 'geen'}, meeste kaarten in een week: {meeste}")
    goed &= not fouten
    k = []
    for i in range(40000):
        speel(nieuw_spel(f"leeftijd{i}"), 1, frozenset(range(60)), k.extend, lambda s: None)
    o, j = sum(x < 20 for x in k) / 800000, sum(x >= 40 for x in k) / 800000
    print(f"  kans in de eerste week: oudste 20 vragen {o:.4f}, jongste 20 {j:.4f}, verwacht {PER_WEEK / 60:.4f}")
    goed &= abs(o - j) < .002
    fouten, meeste = tel(v1.speel, v1.nieuw_spel, keren)
    print(f"v0.1 in dezelfde simulatie, meeste kaarten in een week: {meeste}")
    for f, n in sorted(fouten.items(), key=lambda x: -x[1]):
        print(f"  {n:6d} van {keren}  {f}")
    goed &= "meer dan twee verschillende kaarten in een week" in fouten
    print("kapotte versies van het herstel, 2000 verlopen per stuk:")
    for naam, m, verwacht in [
        ("eerst afvinken, dan tonen", m_eerst_afvinken, "vraag heeft ongemerkt haar beurt verloren"),
        ("gesloten kaart aanvullen", m_aanvullen, "meer dan twee verschillende kaarten in een week"),
        ("klaargelegde trekking vergeten", m_klaargelegd_vergeten, "vraag heeft ongemerkt haar beurt verloren"),
        ("klaargelegd telt als getoond", m_klaargelegd_telt_als_getoond, "afgevinkt, maar nooit getoond"),
        ("onzekere trekking weggooien", m_onzeker_weggooien, "getoond, maar niet in het register"),
    ]:
        raak = tel(m, nieuw_spel, 2000)[0].get(verwacht, 0)
        print(f"  {naam:31} betrapt in {raak:4d} verlopen: {verwacht}")
        goed &= raak > 0
    print("UITKOMST:", "alles zoals verwacht" if goed else "NIET zoals verwacht")
    return goed


if __name__ == "__main__":
    sys.exit(0 if toets(int(sys.argv[1]) if len(sys.argv) > 1 else 20000) else 1)
