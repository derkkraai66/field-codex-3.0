# Open Workbench — Onderzoeksregister v0.2
Lokaal statisch prototype · bronmoment 20 december 2026  
Derk Kraai & Astra · Field Codex 3.0

## Openen
Pak het archief uit. Open `index.html` in een browser: er is geen server nodig.
Alle registerfuncties werken offline. Alleen klikken op GitHub-bronnen vraagt internet.
Een los, zelfstandig HTML-bestand kan met het bouwscript worden gemaakt (zie hieronder).

Optioneel, vanuit de uitgepakte map:

```sh
python3 -m http.server 8000
```

Open http://localhost:8000. Er zijn geen externe bibliotheken, accounts, API-sleutels,
tracking, database of netwerkverzoeken voor de registerinterface.

## Inhoud
21 dossiers in vier collecties: 2 onderzoeksstudies, 9 testspecificaties, 5 skill-instructies en 5 releasechecks
(2 deterministische voorbeelden, 2 software-/reproductiechecks en 1 kwalitatieve walkthrough).
De 7 gerapporteerd uitgevoerde dossiers zijn dus niet 7 onafhankelijke experimenten.
De negen kaarten beschrijven 27 primaire verwachte gevallen, niet 27 uitgevoerde proeven.

Versies: studies v1.1 en v1.0; kaarten v0.2; skills en releasechecks v0.1.
De publicatiedag van de kaarten is volgens de opdracht 19 december; de eigen bron vermeldt alleen december 2026.

De bronbeschrijvingen zijn gelezen; achterliggende data/simulaties zijn niet opnieuw gereproduceerd of integraal gecontroleerd.
De bronlinks gaan naar `main` en kunnen wijzigen. De methodepagina bewaart de Git blob-SHA van elk geraadpleegd document.
Dit is geen live index en bevat geen automatische synchronisatie met GitHub of andere lokale onderzoeksbestanden.
De bronverwijzingen in individuele dossiers wijzen naar de documentatie en het beschikbare bewijs; een link
is geen bevestiging van volledige integriteit of onafhankelijke verificatie.

## Bestanden
- `index.html` — statische interface en Nederlandstalige navigatie
- `assets/style.css` — responsive vormgeving
- `assets/app.js` — zoekfunctie, filters, statusmatrix, dossierlinks en export
- `data/register.json` — **canoniek gegevensbestand**, UTF-8
- `data/register.js` — gegenereerde JS-spiegel; nodig om ook via file:// te werken zonder fetch/CORS
- `tools/build.py` — schema- en statusinvariantcontrole plus generator
- `tools/test-ui.cjs` — optionele Playwright-smoketest
- `TESTS.md` — resultaten en toetsgrenzen van de prototypecontrole
- `.nojekyll` — statische GitHub Pages-publicatie

## Uitbreiden
Bewerk uitsluitend `data/register.json`. Voeg een nieuw object toe aan `records`; kopieer
een passend dossier als sjabloon. Geef een unieke, stabiele ID (URL-geschikt, bijvoorbeeld
`mission-022-followup-01`), expliciete versie, collectie, type, status en bewijsbasis.
Behoud oude dossierrecords bij betekenisvolle versiewijzigingen; maak dan een nieuw uniek ID
en voeg een relatie toe. Het `schemaVersion`-veld betreft het dataformaat, niet een onderzoeksversie.

Alle velden:

| Veld | Betekenis |
| --- | --- |
| id, title, version, date | Identiteit, titel, publicatieversie en ISO-datum |
| group, type, status, quality | Sleutels in groups, types, statuses en qualities |
| summary, question | Korte omschrijving en eigenlijke onderzoeksvraag |
| expectations | Verwachtingen/criteria; label retrospectieve verwachtingen |
| observations | Feitelijke gerapporteerde waarnemingen |
| interpretations | Duiding van waarnemingen |
| hypotheses | Open hypothesen en weerleggingscriteria; vermeld herkomst in tekst |
| claims | Uitsluitend begrensde ondersteunde resultaatclaims |
| limitations, followup | Reikwijdte, lacunes, volgend onderzoek |
| code, evidence, sources | Lijsten met objecten `{"label":"...","url":"https://..."}` |
| related | ID's van andere dossiers |
| tags | Vrije trefwoorden, doorzoekbaar |
| verdict | Null als er geen algemeen verdict geldt; anders een transparant gerapporteerd oordeel |

Voor `not-executed` blijven observations, interpretations, claims, evidence leeg
en verdict null; voor skill-instructies zijn zelfstandige observations/evidence leeg
en verdict null. Zet ontwerpregels in hypotheses en expectations, niet in claims.
Specificeer observer, provenance en daadwerkelijke uitvoeringsgrens bij uitgevoerde proeven.
Nieuwe collecties, statussen en typen kunnen via de bijbehorende definities worden toegevoegd.
Het dashboard telt de drie oorspronkelijke statusgroepen plus het totale aantal; aanvullende
statusgroepen blijven beschikbaar in filters en matrix.

Voer na iedere wijziging uit:

```sh
python3 tools/build.py
```

Optioneel, genereer ook een volledig zelfstandige preview:

```sh
python3 tools/build.py ../Open-Workbench-preview.html
```

De bouwstap valideert waarden, verwijzingen en statusinvarianten. Alle geregistreerde
bronnen kunnen worden bekeken op Bewijs & methodiek. De interface toont geen ingevulde
waarneming als er geen is, en zoekt door alle velden. De JSON-export gebruikt dezelfde data.

## GitHub Pages (later, bewust publiceren)
Kopieer de bestandsstructuur naar de gewenste publicatiemap in een eigen repository of
aparte Pages-branch. Configureer GitHub Pages voor die branch/map (bijvoorbeeld de root
of `/docs`). Zorg dat `index.html` op de root van de gekozen publicatiemap staat
en de relatieve mappen `assets/` en `data/` ernaast staan. Er is geen buildservice nodig.
Open vervolgens de Pages-URL en controleer de bronlinks en mobile layout.
Dit pakket wijzigt, pusht en publiceert zelf niets. De bestaande Field Codex-repository is onaangeroerd.

## Bronnen
- https://github.com/derkkraai66/field-codex-3.0/blob/main/README.md
- https://github.com/derkkraai66/field-codex-3.0/blob/main/docs/governable-agent-teams/README.md
- https://github.com/derkkraai66/field-codex-3.0/blob/main/skills/README.md

Uitbreidende bronbestanden en hun blob-SHA staan in het dataregister.
