# Prototypevalidatie — 20 december 2026

| Controle | Uitkomst |
|---|---|
| Datasetbuild: 21 unieke IDs, geldige relaties, statussen, datums, bronlinks, scheiding van plan en observatie | PASS |
| JSON Schema (Draft 2020-12) op volledig register | PASS |
| JavaScript syntaxcheck met Node.js | PASS |
| Logic.cjs (gesimuleerde DOM): aantallen, type/status/tekstfilters, lege selectie, JSON-export, matrix, bewijskader, bronmanifest, directe dossierlinks, ongeldige hash, collectiefilters, mobiele detailstate, JSON/JS-identiteit | PASS |
| Volledige Chromium-smoke-test | NOT EXECUTED: de lokale Chromium-launcher verwees naar een ontbrekend browserbinary. Testscript meegeleverd voor een omgeving met Playwright en Chromium. |
| Visuele inspectie in echte desktop- of mobiele browser | NOT EXECUTED: zelfde beperking. Responsive CSS aanwezig, maar niet visueel bevestigd. |
| Bronexperimenten heruitvoeren | NOT EXECUTED: niet onderdeel van het bouwen van het register. |
| GitHub Pages-publicatie | NOT EXECUTED: repository niet gewijzigd. |

De logische test gebruikt een gesimuleerde DOM en kan geen rendering, toegankelijkheid, native browsergedrag of echte touch-interactie bewijzen.
