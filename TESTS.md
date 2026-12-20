# Prototypevalidatie — 20 december 2026

**Omvang:** softwaretest van de registerinterface; geen heruitvoering van Open Workbench-onderzoek.

- Python 3.12: bouw en validatie van het gegevensbestand, 21 unieke dossier-ID's, geldige gerelateerde ID's, categoriewaarden en statusinvarianten: PASS.
- Node.js: syntaxiscontrole app.js: PASS.
- Playwright met lokaal Chromium 158, 1440 × 1000 desktop en 390 × 844 mobiel:
  - uitgepakte multi-file website via file://: 24/24 checks geslaagd;
  - zelfstandige HTML via file://: 24/24 checks geslaagd.
- Gecontroleerd: 21 dossiers, initiële weergave, negen plannen zonder runbewijs, vindbaarheid van Bcc/684 in inhoud, lege resultaten, softwaretest-/bewijs-/versiefilters, statusmatrix en collectie, matrix- en gerelateerde dossiernavigatie, deep link, 12 bron-SHA's, JSON-export, desktop- en mobiele horizontale grenzen, mobiel detail en terugnavigatie, geen JS-fouten.
- Desktop- en mobiele screenshots van het kaartdetail visueel geïnspecteerd. Geen externe browser/device-matrix uitgevoerd.

Optionele reproductie:

```sh
python3 tools/build.py
node --check assets/app.js
# Met lokaal geïnstalleerde Playwright en Chromium:
node tools/test-ui.cjs
# Of gebruik een bekende Chromium-binary:
CHROMIUM_PATH=/path/to/chromium node tools/test-ui.cjs
```

De test controleert websitegedrag, niet wetenschappelijke juistheid, volledigheid
of live beschikbaarheid van iedere bronlink. De 12 softwaretests in de bronpublicatie
zijn andere tests en zijn niet in deze validatie gedraaid. Geen publicatie naar Pages uitgevoerd.
