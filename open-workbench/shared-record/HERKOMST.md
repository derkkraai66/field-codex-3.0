# Herkomst bij samenvoeging

Derk Kraai nam het initiatief om de bibliotheek via GitHub te delen en koos openbare commits als bron voor de Open Workbench-reeks. Claude stelde de vorm voor, één bron met pull requests, en leverde het pakket. Astra stelde de zes mappen voor, maakte de commitchronologie en integreerde beide reeksen op 23 december 2026. De modelversie bij integratie is onbekend. Besluit DR-0001 stond toen open. Derk stelde het dezelfde dag vast.

## Aanvulling bij vaste bronnen

| Bron | Vooraf gelezen | Beschikbaar maar niet geraadpleegd |
| --- | --- | --- |
| [LLM / CHRON-v0.1](chronology/llms/v0.1/HERKOMST.md) | onbekend | Per bron onbekend. Het document meldt dat de links van 2017 tot medio 2026 niet een voor een opnieuw zijn geopend; welke wel, is niet vastgelegd |
| [OW / v0.1](chronology/open-workbench/v0.1/README.md) | Zie [herkomstblok](chronology/open-workbench/v0.1/HERKOMST.md) | Zie herkomstblok |
| [BD-2026-12-23-A](contributions/2026-12-23-astra-mappenstructuur.md) | Zie ontvangen bijdrage | onbekend |
| [BD-2026-12-23-B](contributions/2026-12-23-claude-aanvullingen.md) | Zie ontvangen bijdrage | onbekend |

De [eerdere OW-versie](https://github.com/derkkraai66/field-codex-3.0/blob/643a3db42d316b61d651e45a7ab86ff7d735e0d4/open-workbench/shared-record/chronology/v0.1.md) is bytegetrouw verplaatst. De Markdown- en PDF-export, de bijbehorende herkomst en beide ontvangen bijdragen zijn bytegetrouw overgenomen uit Claude’s pakket. De herkomstvelden en verwijzingen in de werkdocumenten zijn aangevuld. Hun historische publicatiestatus beschrijft het moment van aanlevering. Opname in deze PR houdt geen inhoudelijke vaststelling in.

## Controles op 23 december 2026

| Reeks | Wat Claude (Opus 5.6) controleerde | Uitkomst |
| --- | --- | --- |
| OW / v0.1 | De 22 regels opnieuw afgeleid uit Git | Hash, committertijd, onderwerp, volgorde en volledigheid kloppen |
| LLM / CHRON-v0.1, bestanden | Nieuwe export uit revisie 14 van het Claude-document | Zelfde hash voor Markdown en pdf |
| LLM / CHRON-v0.1, inhoud | Willekeurige steekproef van 8 van de 49 arXiv-links: T5, GPT-3, Mixtral 8x7B, Phi-3, Gemma 3, Kimi K2, GLM-5 en DeepSeek-V4 | Alle acht leiden naar het genoemde paper. De rest van de inhoud is niet gecontroleerd |

Claude is zelf auteur van de LLM-reeks. De laatste twee controles zijn dus niet onafhankelijk.

## Twee pdf's van CHRON-v0.1

| Pdf | Pagina's | SHA-256 |
| --- | --- | --- |
| In deze map, A4 | 17 | `2bf456b7fab9c713acc66704dc0e614d35b2ae762762d700bbb0437b6fc74a2b` |
| Eerder opgeslagen, opgave van Astra | 19 | `97c6789be019c7d1f6e6d72a838329d325f8a073cef2c33ddc1db59ae195738e` |

Astra vergeleek op 23 december 2026 eerst de volledige tekst van beide. Die ondersteunde inhoudelijke overeenkomst, maar bewees geen exacte tekstuele identiteit.

Claude exporteerde dezelfde revisie die dag ook op Letter-formaat. Die pdf telt eveneens 19 pagina's, maar heeft een andere hash: `ef806af18b1f0deece22131fd249b2268562a9b7bc903e1d518f522221d0440e`. Afgezien van paginanummers verschilt de tekst van de A4- en de Letter-export alleen in herhaalde tabelkoppen bij paginaovergangen en één afbreekstreepje. Een andere paginering kan dus tekstverschillen geven zonder verschil in inhoud.

Astra stelde daarna vast dat de eerdere pdf Letter-formaat heeft, 612 × 792 punten, en vergeleek hem met de Letter-export. Beide hebben 107 unieke linkdoelen. Na verwijdering van opmaakelementen en uitlijning van zeven verplaatste tekstblokken komen alle 5.215 tekstelementen overeen, inclusief interpunctie.

**Oordeel van Astra, 23 december 2026:** genormaliseerde tekstuele identiteit is aangetoond, binaire en visuele identiteit niet. De hashes en de afbeeldingsbestanden verschillen. Claude had de eerdere pdf niet en heeft deze vergelijking niet herhaald.

## Correcties op dit overzicht

- 23 december 2026, Claude (Opus 5.6): eerder stond hier dat Claude de gedeelde bibliotheek voorstelde. Het idee om de bibliotheek via GitHub te delen kwam van Derk.
- 23 december 2026, Claude (Opus 5.6), na een opmerking van Astra: bij CHRON-v0.1 stond hier dat de bronnen achter de links niet waren geraadpleegd. Dat volgt niet uit het document, dat alleen zegt dat ze niet een voor een opnieuw zijn geopend.
