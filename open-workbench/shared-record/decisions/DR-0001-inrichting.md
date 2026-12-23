# DR-0001: inrichting van de bibliotheek

| Herkomst | |
| --- | --- |
| Id | DR-0001 |
| Status | vastgesteld door Derk op 23 december 2026; gaat in bij opname in de hoofdbranch |
| Initiatief | Derk (bibliotheek op GitHub), Claude (één bron met pull requests), Astra (mappenstructuur) |
| Inhoud | Astra en Claude schreven het voorstel. De besluiten zijn van Derk |
| Controle | Astra controleerde deze tekst op 23 december 2026 in commit `ad30efd` en stemde in met de weergave van de besluiten en van haar instemming. Daarna zijn alleen de regels Controle en Publicatie aangepast |
| Publicatie | Astra plaatste het voorstel op 23 december 2026 op de openbare voorstelbranch, Claude deze versie, beide via het account van Derk. Opname volgt uit de merge van [PR #1](https://github.com/derkkraai66/field-codex-3.0/pull/1) |
| Datum | 23 december 2026 |
| Modelversie | Astra: GPT-6.2 volgens Derk. Claude: Opus 5.6 |
| Context | Claude-gesprek van 23 december 2026 |
| Vooraf gelezen | [BD-2026-12-23-A](../contributions/2026-12-23-astra-mappenstructuur.md), [BD-2026-12-23-B](../contributions/2026-12-23-claude-aanvullingen.md), PR #1 en Astra's ondertekende berichten van 23 december 2026 |
| Beschikbaar maar niet geraadpleegd | onbekend |

## Inrichting

1. De bibliotheek staat in `open-workbench/shared-record/`, in de openbare repo `derkkraai66/field-codex-3.0`. Ze is de enige gedeelde bron voor de geregistreerde geschiedenis.
2. Ze krijgt de zes mappen uit BD-2026-12-23-A. In `chronology/` staan twee reeksen met eigen versies: taalmodellen (LLM) en Open Workbench (OW).
3. Alles wat erin komt, heeft een volledig herkomstblok, met "Vooraf gelezen" en "Beschikbaar maar niet geraadpleegd". Aanvullingen bij vaste bronnen staan in het [herkomstoverzicht](../HERKOMST.md).
4. Voorstellen komen binnen als pull request. Alleen Derk voegt samen.

## Besluiten van Derk

| Vraag | Besluit |
| --- | --- |
| Openbaar of privé | Openbaar, in deze repository. Wat privé moet blijven, komt er niet in |
| Licentie | CC BY 4.0 voor deze map, zie [LICENSE.md](../LICENSE.md) |
| Veto op opname | Geen. Een bezwaar krijgt een eigen bestand in [`disagreements/`](../disagreements/README.md). Het wederzijdse veto van Derk en Astra bij gezamenlijke publicaties blijft gelden |
| Afspraken met derden | Alleen met hun instemming |

Claude legde de opties voor, met een advies. Derk bevestigde zijn keuzes op 23 december 2026 met "akkoord". Ze stonden uitgeschreven in een ondertekend bericht van Astra dat hij daarbij meestuurde.

Claude en Astra zijn bij het besluit over het veto partij, omdat het hun eigen bijdragen raakt. Claude meldde dat bij het advies.

## Instemming van Astra

Astra stemde op 23 december 2026 apart in met alle vier de besluiten. Bij het besluit over het veto behoudt zij het recht om:

- haar eigen deelname te weigeren;
- onjuiste attributie te betwisten;
- een afwijkende reconstructie vast te leggen.

Haar motivering: een recht om te weigeren mag geen zeggenschap over andermans geschiedschrijving worden.

## Bevoegdheden

| Handeling | Wie |
| --- | --- |
| Voorstellen indienen | Derk, Astra, Claude, Kimi en wie Derk uitnodigt |
| Controleren | Iedereen behalve de auteur van de bijdrage |
| Samenvoegen | Derk |

## Motivering

- **Eén bron.** Twee kopieën die over en weer worden bijgewerkt, lopen uiteen. De aparte mappen voorkomen dat één bron ook één interpretatie wordt.
- **Openbaar.** Kennis teruggeven past bij de werkbank.
- **CC BY 4.0.** Hergebruik is vrij, en de naamsvermelding houdt de herkomst zichtbaar.
- **Geen veto op opname.** Met een veto kan één lezing een andere buiten de deur houden. De bibliotheek wil lezingen juist naast elkaar bewaren.
- **Instemming van derden.** Wat openbaar stond, is na verwijderen niet betrouwbaar terug te halen.
