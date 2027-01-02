# OW-SAMEN-03 · Hoe oud is mijn ja?

Lees Bevindingen.md of open kijk.html offline. Verander bovenaan één antwoord zonder een waardering te wijzigen. Met de vier knoppen onderaan verandert alleen de waardering. Het budget van zes punten hoort bij de hoofdproef. Acht en tien punten zijn tegenproeven.

## Herhalen

Pak alles uit in één map en start met Python 3.10 of hoger.

```sh
python3 replay.py
```

Uitsluitend de standaardbibliotheek is nodig. De herhaling controleert het manifest en vergelijkt de resultaten uit een tijdelijke map met de bijgesloten bestanden. Met Node.js 18 of nieuwer wordt ook de berekening van de kijkproef vergeleken, in een gesimuleerde pagina. Geen visuele Android-test.

## Wegwijzer

- PROTOCOL.md en VOORAF.sha256 horen bij de oorspronkelijke vergelijking. AANVULLING.md en AANVULLING.sha256 horen bij de later ontworpen gevoeligheidstoets. Het zijn lokale vastleggingen. SHA256SUMS identificeert de verpakte bestanden.
- bron02.csv bevat de vier eindpuntregels uit OW-SAMEN-02 voor wereld 33000, conditie P111. De aparte voorraad bijdragepunten is nieuw.
- proef.py schrijft voorkeur.csv, wissels.csv, uitvoering.csv, getuigen.csv en totalen.json. check.py bevat de afzonderlijke rekenwijze. controle03.py voert de controles uit en schrijft vier_van_vijf.csv en gevoeligheid.json. audit.txt bevat de uitkomst. scherm.cjs controleert de JavaScript-logica.
- Lees reeksen als tekst met voorloopnullen. Elke positie staat voor één van de vijf dagen. v is de opgegeven waarde, a het antwoord J, N of ?. Een 1 in een betaalreeks is een uitgevoerde boeking. In voorkeur.csv beschrijven de reeksen mogelijke verdelingen en scheidt een verticale streep even goede opties. best is de nettowaarde ten opzichte van alles behouden. disjoint in wissels.csv betekent dat geen gemeenschappelijk beste keuze overblijft. different betekent dat de verzamelingen verschillen.
- In uitvoering.csv benoemen de kolommen nu, waarde, oud en blijven de vier regels uit het protocol. De sleutel is het paar (v,a). In getuigen.csv kan de tweede persoon alleen met een afzonderlijk ja invallen. geldig geeft de aanwezigheid van de betreffende opdracht voor die dag aan, geen oordeel over vrije instemming. Een streepje betekent dat geen betaling plaatsvond.
- Een vraagteken is een ontbrekend antwoord. Dit verschilt van een uitgesproken nee. Voor deze proef bieden beide geen basis om te boeken.
