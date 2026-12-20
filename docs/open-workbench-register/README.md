# Open Workbench — Onderzoeksregister v0.1

**Momentopname 20 december 2026 · Derk Kraai & Astra**

Statisch, Nederlandstalig onderzoeksregister van de drie opgegeven GitHub-indexen en de direct gelinkte dossiers. Geen server, account, API-sleutel of package manager nodig om de website te gebruiken. Bij de oorspronkelijke lokale prototypebouw is de repository niet gewijzigd. Deze map is daarna toegevoegd als zelfstandige publicatie; bestaande studies, kaarten en skills zijn niet aangepast.

## Lokaal openen

1. Pak de ZIP uit.
2. Open `index.html` in een moderne browser, ook via `file://`.
3. Zoek op vrije tekst (ook in hypothesen, beperkingen en bronnen) of filter type, uitvoering en bewijskwaliteit. De collectietegels werken als aanvullende filter.
4. Open een dossier, gebruik directe links zoals `index.html#dossier/card-09`, bekijk de statusmatrix en exporteer een selectie naar JSON.

Optioneel kan een lokale server worden gebruikt:

```sh
python3 -m http.server 8000
```

Open dan http://localhost:8000. De browser heeft internet alleen nodig wanneer je een externe GitHub-bron opent.

De los geleverde HTML-versie heeft dezelfde gegevens en interface in één bestand; de ZIP is de bewerkbare bronversie.

## Publiceren op GitHub Pages (later, bewust en handmatig)

Kopieer **de inhoud** van deze uitgepakte map naar de gewenste publicatiemap in een eigen repository of aparte branch. Behoud `index.html`, `assets/`, `data/` en `.nojekyll` op dezelfde relatieve locaties. Kies vervolgens die branch en toegestane map (root of /docs) in GitHub Pages. Er is geen buildserver vereist; de JS-databundel is meegeleverd. Publiceer nooit per ongeluk niet-openbare onderzoeksdossiers. Deze bronmap wordt op GitHub bewaard. GitHub Pages-configuratie of live deployment is niet onderdeel van deze toevoeging.

## Dossiers en betekenis

| Collectie | Aantal | Afbakening |
|---|---:|---|
| Onderzoeksstudies | 2 | Uitgevoerde deterministische studies: The Unopened Envelope v1.1 en Mission 022 v1.0 |
| Onderzoekskaarten | 9 | v0.2; 27 primaire verwachte gevallen, niet uitgevoerd in die release |
| Agent-skills | 5 | v0.1; gepubliceerde instrumenten. Uitvoeringsstatus betreft de nog niet uitgevoerde gecontroleerde gedragsevaluatie, niet de beschikbaarheid van de instrumenten |
| Releasevalidatie | 5 | Vier softwarevalidatiedossiers + drie beschreven walkthroughs in één kwalitatief dossier |

De vijf validatiedossiers overlappen qua fixtures en tests; optellen als onafhankelijke onderzoekseenheden is onjuist.
De replay-demo met 15 gevallen is niet hetzelfde als kaart 09. De 12/12 regressietests zijn geen modelveiligheidsscore. De website rapporteert bronresultaten en heeft die niet opnieuw uitgevoerd. De bronindexen en 20 direct geraadpleegde documenten zijn geïdentificeerd met blob-SHA's; andere links zijn overgenomen uit deze bronnen. De links op main kunnen wijzigen. De exacte publicatiedag van de kaarten is overgenomen uit de opdracht; de kaart-README geeft alleen december 2026.

## Uitbreiden

- `data/register.json`: canoniek gegevensbestand, één item per publicatie, test of validatiedossier. Gebruik een stabiele `id`; `version` verandert bij een nieuwe versie. Behoud oude versies via `versions` en bewaar oude gegevensbestanden als afzonderlijke snapshots. Gebruik voor afzonderlijk uitgevoerde vervolgproeven een nieuwe ID; overschrijf een onuitgevoerde specificatie niet stilzwijgend.
- `data/register.schema.json`: machineleesbare structuur en voorwaarden voor onuitgevoerde dossiers.
- `data/register.js`: gegenereerde representatie voor lokaal openen zonder fetch/CORS. Niet handmatig bewerken.
- `tools/build_data.py`: valideert relaties, velden, uitvoering en links, bouwt `register.js`.
- `tools/build_standalone.py`: maakt uit de statische bestanden één HTML-bestand.
- `assets/app.js` en `assets/style.css`: interface, zoeken, filteren, exporteren, stijl.

Na het toevoegen of wijzigen van een dossier:

```sh
python3 tools/build_data.py
node tests/logic.cjs
python3 tools/build_standalone.py ../Open-Workbench-Onderzoeksregister-v0.1.html
```

Pas het JSON-schema aan wanneer nieuwe typen of bewijscategorieën worden toegevoegd. Het buildscript vereist alleen standaard-Python. De logische test vereist Node.js; de optionele browsertest vereist Playwright en geïnstalleerd Chromium (eventueel `CHROMIUM_PATH` instellen).

### Onderzoeksvelden

`expectations`, `observations`, `interpretations`, `hypotheses`, `claims`, `limitations`, `code`, `evidence`, `followup`, `versions`, `sources`, `related`, `tags`.

- Gebruik NOT_EXECUTED met null-verdict en lege observaties/interpretaties/claims/runbewijs voor plannen. Geen invulling vanuit de verwachtingstabel.
- Gebruik UNKNOWN als uitvoering niet vastgesteld kan worden.
- PASS/FAIL/UNVERIFIED zijn criteria van het onderzoek, geen synoniem voor EXECUTED. Bij dossiers met gemengde resultaten is verdict null; neem specifieke oordelen op bij de observaties.
- Voeg resultaatbronnen toe met omschrijving en HTTPS-link. Een voorbeeld, protocol of leeg formulier gaat bij primaire bronnen, niet als resultaatbewijs.
- Kwaliteit is een beschrijvende categorie, geen numerieke rangscore of oordeel over externe validiteit.
- Scheid ontbrekende evidence van ontbrekende uitvoering. Maak expliciet welke waarnemer toegang had en welke gegevens nog ontbreken.

## Controles op dit prototype

Zie `tests/VALIDATION.md` voor wat getest is en wat niet. De bronexperimenten zelf zijn niet opnieuw uitgevoerd. De website bevat geen tracker, live API, externe fonts of automatische mutatie van een repository. Een gebruiker kan zelf publieke bronlinks openen. Een lokaal gefilterde export betekent alleen een export van de selectie, niet een nieuwe run.
