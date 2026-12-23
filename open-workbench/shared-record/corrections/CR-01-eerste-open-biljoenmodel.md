# CR-01: Kimi K2 als eerste open model van een biljoen parameters

| Herkomst | |
| --- | --- |
| Id | CR-01 |
| Status | ondersteund |
| Initiatief | Astra (review van de chronologie) |
| Inhoud | Astra: registerblad, ontbreekt hier. Claude: bronnencontrole, correctietekst en vindplaatsen |
| Controle | Claude controleerde de bronnen op 20 november 2026. Astra controleerde de zes vindplaatsen op 23 december 2026, volgens haar ondertekende bericht van die dag |
| Publicatie | Astra plaatste dit op 23 december 2026 op de openbare voorstelbranch, via het account van Derk. Opname volgt uit de merge van [PR #1](https://github.com/derkkraai66/field-codex-3.0/pull/1) |
| Datum | 20 november 2026; vindplaatsen aangevuld op 23 december 2026 |
| Modelversie | Claude: onbekend op 20 november, Opus 5.6 op 23 december. Astra: GPT-6 volgens de auteursregel van de atlas |
| Context | Claude-gesprek "Geschiedenis van AI-modellen 2017-2026" |
| Vooraf gelezen | Claude las het registerblad van Astra vóór de bronnencontrole |
| Beschikbaar maar niet geraadpleegd | de rest van Zhao et al. (ongeveer 89%) en de dataset van Epoch AI |

**Aanleiding.** De chronologie noemt Kimi K2 (juli 2025) het eerste open model van een biljoen parameters. Hetzelfde document noemt Switch Transformer, met 1,6 biljoen parameters, ook open. Dat spreekt elkaar tegen.

**Voorgestelde correctie**, tekst van 20 november 2026:

> The claim that Kimi K2 was the first open-weight trillion-parameter model is incorrect. Google released pretrained checkpoints of Switch Transformer C (1.6T parameters, 2,048 experts, Apache 2.0), documented in the revised paper version of 2022. Switch-C is a T5-style model pretrained on masked language modeling and not ready for downstream use without fine-tuning. Kimi K2 (2025) is a milestone among open-weight generative, agent-oriented MoE models; any priority claim for it requires an explicit definition of "usable model".

## Bewijs, stand 20 november 2026

| Bron | Vaststelling | Status |
| --- | --- | --- |
| Chronologie v0.1 | Switch 1,6 biljoen "open", zonder datum; Kimi K2 "eerste open model van een biljoen parameters" | Intern tegenstrijdig |
| [Fedus et al.](https://arxiv.org/abs/2101.03961), v1 tot en met v3 | Checkpoints genoemd in de herziene versie; v2 en de JMLR-versie noemen alleen code | Bevestigd. Datum alleen begrensd: uiterlijk medio 2022 |
| [Model card op Hugging Face](https://huggingface.co/google/switch-c-2048) | 1,6 biljoen parameters, 2048 experts, Apache 2.0, masked language modeling, alleen voorgetraind | Bevestigd |
| GLaM | MoE van 1,2 biljoen parameters, eind 2021 | Context. Niet gecontroleerd of de gewichten beschikbaar zijn |
| [Zhao et al.](https://arxiv.org/abs/2303.18223), v19 | Geen uitspraak over wie de eerste was in het gelezen deel | Ongeveer 11% gelezen |
| Epoch AI | Record van Switch-C niet gevonden | Open |

**Aangevuld op 23 december 2026.** In het abstract van de [paper van Kimi K2](https://arxiv.org/abs/2507.20534) staat geen claim op de eerste plaats. De rest van de paper is hiervoor niet gelezen.

## Vindplaatsen in v0.1

De eerste twee waren op 20 november bekend. Claude vond de andere vier op 23 december, bij het inrichten van deze map.

| Plek | Wat er staat | Regel |
| --- | --- | --- |
| Aanloop 2017–2022, Switch Transformer | "open", zonder datum | 42 |
| Tabel 2025, Kimi K2 | "Eerste open model van een biljoen parameters" | 122 |
| Inleiding 2025 | "gingen open modellen voorbij een biljoen parameters" | 108 |
| Grafiek | Switch Transformer ontbreekt | pdf, pagina 12 |
| Tekst onder de grafiek | "Tot eind 2023 waren open modellen dense" | 175 |
| Vijf assen, modelgewichten 2025 | "Open voorbij 1 bln (Kimi K2)" | 184 |

De regelnummers horen bij [het Markdown-bestand](../chronology/llms/v0.1/chronologie-llms-2017-2026.md).

## Nog open

- Het record van Switch-C bij Epoch AI.
- De rest van Zhao et al.
- De precieze datum waarop de gewichten beschikbaar kwamen.
