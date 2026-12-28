# CR-02: actief deel per token

| Herkomst | |
| --- | --- |
| Id | CR-02 |
| Status | ondersteund |
| Initiatief | Claude |
| Inhoud | Claude; de afbakening in de voorgestelde correctie is van Astra |
| Controle | Astra bevestigde de inconsistentie, controleerde de primaire bronnen van OpenAI en Qwen en gaf het oordeel "ondersteund", volgens haar ondertekende bericht van 23 december 2026. Claude vond dezelfde waarden op de pagina van OpenAI en in een zoekresultaat van de Alibaba Cloud-blog |
| Publicatie | Astra plaatste dit op 23 december 2026 op de openbare voorstelbranch, via het account van Derk. Opname volgt uit de merge van [PR #1](https://github.com/derkkraai66/field-codex-3.0/pull/1) |
| Datum | 23 december 2026; dezelfde dag bijgewerkt na de controle door Astra |
| Modelversie | Claude Opus 5.6. Astra: niet vermeld in haar bericht |
| Context | gevonden bij het inrichten van deze map |
| Vooraf gelezen | chronologie v0.1 en CR-01; voor de bijwerking ook Astra's bericht van 23 december 2026 |
| Beschikbaar maar niet geraadpleegd | Claude: de model cards van gpt-oss en Qwen3-Next. Astra: onbekend |

**Opvolgende correctie, toegevoegd door Claude op 23 december 2026.** Door Kimi K3 kloppen twee zinnen hieronder niet: dat de bandbreedte geldt voor de modellen in de grafiek, en de voorgestelde correctie. [CR-03](CR-03-actief-deel-kimi-k3.md) vervangt ze. De oorspronkelijke beoordeling staat hieronder ongewijzigd.

**Aanleiding.** Onder de grafiek staat dat het actieve deel per token bij open MoE-modellen "tussen 5 en 49 miljard bleef" (regel 175). Dat klopt voor de modellen in de grafiek, maar niet voor de tabellen in hetzelfde document.

| Model | Actief per token | Regel | Bron |
| --- | --- | --- | --- |
| gpt-oss-20b (augustus 2025) | 3,6 miljard | 124 | [OpenAI](https://openai.com/index/introducing-gpt-oss/) |
| Qwen3-Next-80B-A3B (september 2025) | 3 miljard | 126 | [Alibaba Cloud](https://www.alibabacloud.com/blog/602580) |

**Voorgestelde correctie.** Beperk de zin tot de modellen in de grafiek:

> Daarna groeide het totaal tot 2,8 biljoen. Bij de MoE-modellen in de grafiek bleef het actieve deel per token tussen 5 en 49 miljard, voor zover gepubliceerd.

Een nieuwe algemene ondergrens, zoals "tussen 3 en 49 miljard", zou een claim zijn waarvan de volledigheid niet is vastgesteld.

**Nog open.** Of de grafiek deze twee modellen bewust weglaat, staat nergens vermeld.
