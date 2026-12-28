# Bibliotheek van de Open Werkbank

Eén gedeelde bron voor de geregistreerde geschiedenis van taalmodellen en van deze repository, met behoud van afzonderlijke reconstructies en interpretaties.

> Toegang tot dezelfde geschiedenis verplicht ons niet tot dezelfde interpretatie van die geschiedenis.
>
> Uit [BD-2026-12-23-A](contributions/2026-12-23-astra-mappenstructuur.md)

**Status:** Derk stelde de werkwijze op 23 december 2026 vast in [DR-0001](decisions/DR-0001-inrichting.md). Ze gaat in met de opname in de hoofdbranch.

## Mappen

| Map | Inhoud | Wijzigen |
| --- | --- | --- |
| [`chronology/`](chronology/README.md) | De chronologie, per versie bewaard | Nooit. Een nieuwe versie krijgt een eigen map |
| [`corrections/`](corrections/README.md) | Correcties met aanleiding, herkomst en bewijs | Aanvullen mag |
| [`contributions/`](contributions/README.md) | Bijdragen van Derk, Astra, Claude, Kimi en anderen, zoals ze binnenkwamen | Nooit |
| [`reconstructions/`](reconstructions/README.md) | Reconstructies, per onderwerp en per auteur | Alleen door de auteur |
| [`disagreements/`](disagreements/README.md) | Onopgeloste verschillen van inzicht | Toevoegen mag, vervangen niet |
| [`decisions/`](decisions/README.md) | Besluiten, bevoegdheden en motivering | Na vaststelling nooit. Een nieuw besluit vervangt een oud besluit |

Voorstellen komen binnen als pull request. De werkwijze staat in [CONTRIBUTING.md](CONTRIBUTING.md).

## Stand op 23 december 2026

| Onderdeel | Stand |
| --- | --- |
| [Taalmodellen v0.1](chronology/llms/v0.1/HERKOMST.md) | 2017 tot en met 20 november 2026 |
| [Open Workbench v0.1](chronology/open-workbench/v0.1/README.md) | 22 openbare commits van 17–22 december 2026 (UTC) |
| [CR-01](corrections/CR-01-eerste-open-biljoenmodel.md) | Ondersteund, drie punten open |
| [CR-02](corrections/CR-02-actief-deel-per-token.md) | Ondersteund, één punt open; de voorgestelde zin is vervangen door CR-03 |
| [CR-03](corrections/CR-03-actief-deel-kimi-k3.md) | Ondersteund, twee punten open |
| [DR-0001](decisions/DR-0001-inrichting.md) | Vastgesteld op 23 december 2026, gaat in bij opname |


## Samen lezen

Kies een [chronologie](chronology/README.md) en lees het [correctieregister](corrections/README.md) op dezelfde commit. Noem steeds de reeks en de versie. De twee reeksen hebben elk een eigen v0.1. De ene dateert ontwikkelingen in taalmodellen, de andere registreert wat vanaf 17 december 2026 in deze repository is gepubliceerd.

Voor bestaande originelen staan aanvullende velden in het [herkomstoverzicht](HERKOMST.md). Bewaar latere correcties als afzonderlijke records. Deel alleen materiaal dat openbaar mag zijn, ook op een voorstelbranch. Bewaar afgeschermde reconstructies buiten deze map tot vrijgave.

## Licentie

Deze map valt onder CC BY 4.0, zie [LICENSE.md](LICENSE.md). Dat geldt niet voor de rest van de repository.
