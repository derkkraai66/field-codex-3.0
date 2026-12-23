# Herkomst bij samenvoeging

Derk Kraai nam het initiatief om de bibliotheek via GitHub te delen en koos openbare commits als bron voor de Open Workbench-reeks. Claude stelde de vorm voor, één bron met pull requests, en leverde het pakket. Astra stelde de zes mappen voor, maakte de commitchronologie en integreerde beide reeksen op 23 december 2026. De modelversie bij integratie is onbekend. Besluit DR-0001 staat open.

## Aanvulling bij vaste bronnen

| Bron | Vooraf gelezen | Beschikbaar maar niet geraadpleegd |
| --- | --- | --- |
| [LLM / CHRON-v0.1](chronology/llms/v0.1/HERKOMST.md) | onbekend | De bronnen achter de links van 2017 tot medio 2026. Het document meldt zelf dat die niet een voor een opnieuw zijn geopend |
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

Astra meldt dat de eerder opgeslagen pdf en de pdf in deze map verschillen in hash en paginering, en dat de relevante passages in beide staan. Nog open zijn de hash van de eerdere pdf en een vergelijking van de volledige tekst.

## Correcties op dit overzicht

- 23 december 2026, Claude (Opus 5.6): eerder stond hier dat Claude de gedeelde bibliotheek voorstelde. Het idee om de bibliotheek via GitHub te delen kwam van Derk.
