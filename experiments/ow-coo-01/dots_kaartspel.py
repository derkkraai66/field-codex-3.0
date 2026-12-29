"""Dots kaartspel v0.1: open vragen komen vrijblijvend weer langs.

Herkomst
  Status           voorgesteld, niet gepubliceerd, niet in gebruik
  Initiatief       Astra vroeg op 24 december 2026 om een mechanisme voor vergeten vragen
  Inhoud           Claude (Opus 5.6)
  Controle         geen
  Vooraf gelezen   Astra's samenvatting van OW-COO-01 v0.2. Die noemt dat zij gemiste weken,
                   oneven aantallen en herstarts heeft uitgewerkt, maar niet hoe
  Niet gelezen     OW-COO-01 v0.2 zelf

Regels
  1. Elke ronde gaat over alle vragen die bij het schudden open zijn. Elke vraag komt een keer langs.
  2. Per week hooguit twee kaarten. Dezelfde week geeft altijd dezelfde kaarten.
  3. Gemiste week: niet inhalen. Het spel staat stil en gaat daarna verder waar het was.
  4. Oneven aantal: de laatste week van een ronde heeft een kaart. Rondes worden niet gemengd.
  5. Herstart: eerst tonen, dan opslaan. Valt het spel daartussen uit, dan komen dezelfde kaarten
     nog eens. Andersom verliest een vraag ongemerkt haar beurt. Een fout die je ziet is beter.
     De volgorde van een ronde wordt bij het schudden vastgelegd en volgt uit een vast zaad.
  6. Rondewissel: wat het laatst getoond is, zit niet bij de eerste kaarten van de nieuwe ronde.
     Twee keer achter elkaar dezelfde vraag zou op urgentie lijken. Met heel weinig vragen kan dit niet.
  7. Nieuwe vragen doen mee vanaf de volgende keer schudden. Gesloten vragen worden overgeslagen.
  Bekende fouten in openbaar werk horen niet in dit spel.

Gebruik:  python3 -I dots_kaartspel.py        draait alle toetsen
"""
import random
import sys
from math import comb

PER_WEEK = 2


def nieuw_spel(zaad):
    return {"zaad": zaad, "ronde": 0, "volgorde": [], "positie": 0, "laatst": [], "log": {}}


def botst(staat, open_vragen):
    """Rondewissel: zit er bij de eerste kaarten iets wat net getoond is, terwijl het anders kan?"""
    eerste = pak(staat, open_vragen, PER_WEEK)[0]
    anders = [v for v in staat["volgorde"] if v in open_vragen and v not in staat["laatst"]]
    return staat["positie"] == 0 and bool(set(eerste) & set(staat["laatst"])) and len(anders) >= len(eerste)


def schud(staat, vragen, ronde):
    rng = random.Random(f"{staat['zaad']}:{ronde}")
    staat["ronde"], staat["volgorde"], staat["positie"] = ronde, sorted(vragen), 0
    rng.shuffle(staat["volgorde"])
    while botst(staat, vragen):
        rng.shuffle(staat["volgorde"])


def pak(staat, open_vragen, aantal):
    kaarten, plek = [], staat["positie"]
    while len(kaarten) < aantal and plek < len(staat["volgorde"]):
        if staat["volgorde"][plek] in open_vragen:
            kaarten.append(staat["volgorde"][plek])
        plek += 1
    return kaarten, plek


def speel(staat, week, open_vragen, tonen, opslaan):
    """Speelt een week. `week` is een oplopend weeknummer. `tonen` en `opslaan` doen het echte werk."""
    if week in staat["log"]:
        tonen([v for v in staat["log"][week] if v in open_vragen])
        return
    if not open_vragen or (staat["log"] and week < max(staat["log"])):
        return                                      # een gemiste week wordt niet alsnog gespeeld
    if not pak(staat, open_vragen, 1)[0]:
        schud(staat, open_vragen, staat["ronde"] + 1)
        opslaan(staat)
    elif botst(staat, open_vragen):                 # er sloot een vraag tussen schudden en tonen
        schud(staat, open_vragen & set(staat["volgorde"]), staat["ronde"])
        opslaan(staat)
    kaarten, plek = pak(staat, open_vragen, PER_WEEK)
    tonen(kaarten)
    staat["positie"], staat["laatst"], staat["log"][week] = plek, kaarten, kaarten
    opslaan(staat)


# ---------------------------------------------------------------- toetsen

class Uitval(Exception):
    pass


def kopie(s):
    return {**s, "volgorde": s["volgorde"][:], "laatst": s["laatst"][:], "log": dict(s["log"])}


def scenario(speler, zaad):
    """Speelt een willekeurig verloop na. Kijkt naar wat getoond is, niet naar wat het spel zegt."""
    r = random.Random(zaad)
    teller = r.randint(1, 80)
    open_, schijf = set(range(teller)), nieuw_spel(f"spel{zaad}")
    p_mis, p_uitval = r.choice([0, .1, .5]), r.choice([0, .1])
    p_nieuw, p_sluit = r.choice([0, .3, 1]), r.choice([0, .1])
    fouten, foto, getoond, vorige, mag_herhalen, herhaald = set(), {}, {}, set(), set(), 0
    for week in range(1, r.randint(20, 160)):
        if r.random() < p_nieuw:
            open_.add(teller); teller += 1
        if r.random() < p_sluit and len(open_) > 1:
            open_.discard(r.choice(sorted(open_)))
        if r.random() < p_mis:
            continue
        gezien, ronde_voor = [], schijf["ronde"]

        def tonen(k):
            if r.random() < p_uitval: raise Uitval
            gezien.append(list(k))
            if r.random() < p_uitval: raise Uitval

        def opslaan(s):
            nonlocal schijf
            if r.random() < p_uitval: raise Uitval
            schijf = kopie(s)
            if r.random() < p_uitval: raise Uitval

        for _ in range(r.randint(1, 3)):            # dezelfde week kan vaker draaien
            try:                                    # elke run begint leeg en leest alleen de schijf
                speler(kopie(schijf), week, frozenset(open_), tonen, opslaan)
            except Uitval:
                pass
        n = schijf["ronde"]
        if ronde_voor and n != ronde_voor and (foto[ronde_voor] & open_) - getoond[ronde_voor]:
            fouten.add("vraag heeft ongemerkt haar beurt verloren")
        if n not in foto:
            foto[n], getoond[n] = set(open_), set()
        if not gezien:
            continue
        alles = {v for g in gezien for v in g}
        if any(g != gezien[0] for g in gezien):
            fouten.add("zelfde week, andere kaarten")
        if len(alles) > PER_WEEK:
            fouten.add("meer dan twee kaarten in een week")
        if any(len(set(g)) < len(g) for g in gezien):
            fouten.add("zelfde kaart dubbel in een week")
        if alles - open_:
            fouten.add("gesloten vraag getoond")
        if alles - foto[n]:
            fouten.add("nieuwe vraag voor de volgende keer schudden")
        herhaald += bool(alles & mag_herhalen)
        if (alles & getoond[n]) - mag_herhalen:
            fouten.add("vraag twee keer in een ronde")
        if len((foto[n] & open_) - getoond[n] - vorige) >= PER_WEEK and (alles & vorige) - mag_herhalen:
            fouten.add("vraag twee keer achter elkaar")
        getoond[n] |= alles
        vorige = alles
        mag_herhalen = mag_herhalen - alles if week in schijf["log"] else mag_herhalen | alles   # getoond, niet opgeslagen
    return fouten, herhaald


def leeftijd(speler, keren, aantal=60):
    """Kans op de eerste twee kaarten: 20 oudste tegen 20 jongste vragen."""
    k = []
    for i in range(keren):
        speler(nieuw_spel(f"leeftijd{i}"), 1, frozenset(range(aantal)), k.extend, lambda s: None)
    return sum(v < 20 for v in k) / keren / 20, sum(v >= aantal - 20 for v in k) / keren / 20


# ---------------------------------------------------------------- opzettelijk kapotte versies

def m_eerst_opslaan(staat, week, open_vragen, tonen, opslaan):
    klaar = []
    speel(staat, week, open_vragen, klaar.append, opslaan)
    for k in klaar:
        tonen(k)


def m_inhalen(staat, week, open_vragen, tonen, opslaan):
    klaar = []
    begin = week if week in staat["log"] else max(staat["log"], default=week - 1) + 1
    for w in range(begin, week + 1):
        speel(staat, w, open_vragen, klaar.extend, lambda s: None)
    tonen(klaar)
    opslaan(staat)


def m_mengen(staat, week, open_vragen, tonen, opslaan):
    if week in staat["log"] or len(open_vragen) < PER_WEEK:
        return speel(staat, week, open_vragen, tonen, opslaan)
    kaarten, staat["positie"] = pak(staat, open_vragen, PER_WEEK)
    if len(kaarten) < PER_WEEK:
        staat["laatst"] = []
        schud(staat, open_vragen, staat["ronde"] + 1)
        erbij, staat["positie"] = pak(staat, open_vragen, PER_WEEK - len(kaarten))
        kaarten += erbij
    tonen(kaarten)
    staat["laatst"] = staat["log"][week] = kaarten
    opslaan(staat)


def m_los_toeval(staat, week, open_vragen, tonen, opslaan):
    staat["zaad"] = str(random.random())            # volgorde niet vastgelegd bij het schudden
    stappen = []
    speel(staat, week, open_vragen, lambda k: (tonen(k), stappen.append(1)), lambda s: stappen and opslaan(s))


def m_meteen(staat, week, open_vragen, tonen, opslaan):
    if staat["volgorde"][staat["positie"]:] and week not in staat["log"]:
        for v in sorted(open_vragen - set(staat["volgorde"])):
            staat["volgorde"].insert(random.Random(v).randint(staat["positie"], len(staat["volgorde"])), v)
    speel(staat, week, open_vragen, tonen, opslaan)


def m_geen_wissel(staat, week, open_vragen, tonen, opslaan):
    staat["laatst"] = []
    speel(staat, week, open_vragen, tonen, opslaan)


def m_steeds_opnieuw(staat, week, open_vragen, tonen, opslaan):
    staat["log"].pop(week, None)
    speel(staat, week, open_vragen, tonen, opslaan)


def m_oudste_eerst(staat, week, open_vragen, tonen, opslaan):
    if not pak(staat, open_vragen, 1)[0]:
        staat["ronde"], staat["volgorde"], staat["positie"] = staat["ronde"] + 1, sorted(open_vragen), 0
    speel(staat, week, open_vragen, tonen, opslaan)


def toets(keren=20000):
    random.seed(1)
    fouten, herhaald = {}, 0
    for z in range(keren):
        f, h = scenario(speel, z)
        herhaald += h
        for x in f:
            fouten[x] = fouten.get(x, 0) + 1
    goed = not fouten
    print(f"kaartspel: {keren} willekeurige verlopen, overtredingen: {fouten or 'geen'}")
    print(f"  zichtbaar herhaald na uitval tussen tonen en opslaan: {herhaald} keer (regel 5)")
    o, j = leeftijd(speel, 40000)
    print(f"  kans in de eerste week: oudste 20 vragen {o:.4f}, jongste 20 {j:.4f}, verwacht {PER_WEEK / 60:.4f}")
    goed &= abs(o - j) < .002
    print("kapotte versies, 1000 verlopen per stuk:")
    for naam, m, verwacht in [
        ("eerst opslaan, dan tonen", m_eerst_opslaan, "vraag heeft ongemerkt haar beurt verloren"),
        ("gemiste weken inhalen", m_inhalen, "meer dan twee kaarten in een week"),
        ("rondes mengen", m_mengen, "zelfde kaart dubbel in een week"),
        ("volgorde niet vastleggen", m_los_toeval, "zelfde week, andere kaarten"),
        ("nieuwe vragen meteen erin", m_meteen, "nieuwe vraag voor de volgende keer schudden"),
        ("geen regel bij rondewissel", m_geen_wissel, "vraag twee keer achter elkaar"),
        ("elke run opnieuw trekken", m_steeds_opnieuw, "zelfde week, andere kaarten"),
    ]:
        raak = sum(verwacht in scenario(m, z)[0] for z in range(1000))
        print(f"  {naam:27} betrapt in {raak:4d} verlopen: {verwacht}")
        goed &= raak > 0
    o, j = leeftijd(m_oudste_eerst, 2000)
    print(f"  {'oudste eerst':27} kans oudste 20 {o:.4f}, jongste 20 {j:.4f}")
    goed &= o - j > .05
    print(f"zonder regel 6 staat bij 60 vragen na {1 - comb(58, 2) / comb(60, 2):.1%} van de rondewissels een vraag twee weken achter elkaar")
    print("UITKOMST:", "alles zoals verwacht" if goed else "NIET zoals verwacht")
    return goed


if __name__ == "__main__":
    sys.exit(0 if toets() else 1)
