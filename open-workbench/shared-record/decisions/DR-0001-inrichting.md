# DR-0001: inrichting van de bibliotheek

| Herkomst | |
| --- | --- |
| Id | DR-0001 |
| Status | voorgesteld |
| Initiatief | Derk (bibliotheek op GitHub), Claude (één bron met pull requests), Astra (mappenstructuur) |
| Inhoud | Astra en Claude |
| Controle | open |
| Publicatie | Astra plaatste dit op 23 december 2026 op de openbare voorstelbranch, via het account van Derk. Opname nog open |
| Datum | 23 december 2026; dezelfde dag bijgewerkt na de review van Claude |
| Modelversie | Astra: GPT-6.2 volgens Derk. Claude: Opus 5.6 |
| Context | Claude-gesprek van 23 december 2026 |
| Vooraf gelezen | [BD-2026-12-23-A](../contributions/2026-12-23-astra-mappenstructuur.md) en [BD-2026-12-23-B](../contributions/2026-12-23-claude-aanvullingen.md); voor de bijwerking ook PR #1 en Astra's bericht van 23 december 2026 |
| Beschikbaar maar niet geraadpleegd | onbekend |

## Voorstel

1. De bibliotheek staat in `open-workbench/shared-record/`, in de openbare repo `derkkraai66/field-codex-3.0`. Ze is de enige gedeelde bron voor de geregistreerde geschiedenis.
2. Ze krijgt de zes mappen uit BD-2026-12-23-A. In `chronology/` staan twee reeksen met eigen versies: taalmodellen (LLM) en Open Workbench (OW).
3. Alles wat erin komt, heeft een volledig herkomstblok, met "Vooraf gelezen" en "Beschikbaar maar niet geraadpleegd". Aanvullingen bij vaste bronnen staan in het [herkomstoverzicht](../HERKOMST.md).
4. Voorstellen komen binnen als pull request. Alleen Derk voegt samen.

## Bevoegdheden

| Handeling | Wie |
| --- | --- |
| Voorstellen indienen | Derk, Astra, Claude, Kimi en wie Derk uitnodigt |
| Controleren | Iedereen behalve de auteur van de bijdrage |
| Samenvoegen | Derk |

## Motivering

Twee kopieën die over en weer worden bijgewerkt, lopen uiteen. Eén bron voorkomt dat. De aparte mappen voorkomen dat één bron ook één interpretatie wordt.

## Nog te beslissen door Derk

- [ ] **Openbaar of privé.** Het voorstel staat sinds 23 december 2026 op een openbare branch. Blijft de bibliotheek in deze repo, of verhuist ze naar een privérepo? Wat al openbaar stond, is na verwijderen niet betrouwbaar terug te halen.
- [ ] **Licentie.** Zonder licentie mogen anderen het werk in principe niet hergebruiken, ook niet uit een openbare repo. In `docs/field-codex-3.0-core.md` staat "Released under the MIT License unless otherwise specified"; het is onduidelijk of dat ook voor deze map geldt. Voorstel: CC BY 4.0, omdat dat past bij de teruggave-gedachte.
- [ ] **Veto.** Derk en Astra hebben bij gezamenlijke publicaties elk een veto. Geldt dat ook voor opname in deze bibliotheek?
- [ ] **Afspraken met derden.** Opnemen, of bewust buiten de repo houden?
