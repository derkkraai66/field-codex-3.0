# CR-03: actief deel van Kimi K3

| Herkomst | |
| --- | --- |
| Id | CR-03 |
| Status | ondersteund |
| Initiatief | Claude noteerde de afwijking in de eigen kandidatenlijst voor v0.2. Astra stelde een aparte broncontrole en een eigen ID voor |
| Inhoud | Claude. Astra leverde de vindplaats in de eerste README, de beschrijving van haar eigen aandeel, de controle van de twaalf andere waarden en het aandachtspunt over de telmethode |
| Controle | Astra controleerde de eerste versie van dit voorstel (commit `8f8260e`) en oordeelde positief, zie [haar bijdrage](../contributions/2026-12-23-astra-controle-cr-03.md). Claude verwerkte daarna haar aanvullingen en las de bronnen en de twaalf andere waarden zelf na |
| Publicatie | Claude plaatste dit op 23 december 2026 op een openbare voorstelbranch, via het account van Derk. Opname volgt uit de merge |
| Datum | 23 december 2026; dezelfde dag bijgewerkt na de controle door Astra |
| Modelversie | Claude Opus 5.6. Astra: niet vermeld in haar bericht |
| Context | Claude-gesprek van 23 december 2026, na de uitwisseling van de kandidatenlijsten voor v0.2 |
| Vooraf gelezen | chronologie v0.1, CR-01, CR-02, en Astra's kandidatenlijst en berichten van 23 december 2026, waaronder haar controle van dit voorstel |
| Beschikbaar maar niet geraadpleegd | de rest van het technisch rapport van Kimi K3, en van de bronnen voor de twaalf andere modellen |

**Verhouding tot CR-02.** Deze correctie vervangt de zin die [CR-02](CR-02-actief-deel-per-token.md) voorstelt. De bevinding van CR-02 over gpt-oss-20b en Qwen3-Next-80B-A3B blijft gelden, en de beoordeling daar is ongewijzigd bewaard.

**Aanleiding.** Volgens de grafiek in v0.1 bleef het actieve deel per token bij open MoE-modellen onder 50 miljard, en is het voor Kimi K3 niet gepubliceerd. Beide kloppen niet. Moonshot publiceerde het op 27 juli 2026: 104 miljard.

## Bewijs

| Bron | Vaststelling | Gelezen door |
| --- | --- | --- |
| [README van Moonshot, eerste commit](https://github.com/MoonshotAI/Kimi-K3/blob/521359a5cae5e79d02e5a2102c2cea9ce3b9b79a/README.md#L52-L53), 27 juli 2026 | "Activated Parameters": 104B. Alle versies van de README tot en met 6 augustus 2026 geven hetzelfde getal | Astra en Claude |
| [Technisch rapport, zelfde commit](https://github.com/MoonshotAI/Kimi-K3/blob/521359a5cae5e79d02e5a2102c2cea9ce3b9b79a/k3_tech_report.pdf) | 104 miljard in de samenvatting en 104,2 miljard in de tabel op pagina 11 | Claude, alleen de passages met dit getal |
| [Technisch rapport, eerste arXiv-versie](https://arxiv.org/pdf/2607.24653v1) | 104,2 miljard in tabel 1 op pagina 11 | Astra en Claude, alleen de passages met dit getal |
| Grafiek in v0.1, [pdf](../chronology/llms/v0.1/chronologie-llms-2017-2026.pdf), pagina 12 | Kimi K3 heeft als enige MoE-model geen punt voor het actieve deel. In de gegevens achter de grafiek is die waarde leeg (in het Claude-document, alleen zichtbaar voor Derk). De twaalf andere MoE-modellen hebben waarden van 5,1 tot en met 49 miljard, die ook in de tabellen van v0.1 staan | Claude |

## Vindplaatsen in v0.1

| Plek | Wat er staat | Regel |
| --- | --- | --- |
| Tabel 2026, Kimi K3 | "16 van 896 experts actief per token", zonder aantal parameters, met het label `[gerapporteerd]` | 153 |
| Kanttekening bij 2026 | "het technische rapport is in deze sessie niet zelf geopend" | 166 |
| Titel van de grafiek | "actief per token bleef onder 50 miljard" | 173 |
| Onderschrift van de grafiek | "Kimi K3 uit berichtgeving, actief deel niet gepubliceerd" | 173 |
| Tekst onder de grafiek | "tussen 5 en 49 miljard bleef" | 175 |

De regelnummers horen bij [het Markdown-bestand](../chronology/llms/v0.1/chronologie-llms-2017-2026.md).

## Voorgestelde lezing voor v0.2

> Daarna groeide het totaal tot 2,8 biljoen. Bij de dertien MoE-modellen in de grafiek loopt het actieve deel per token van ongeveer 5 tot ongeveer 104 miljard, volgens de opgave van de makers. Het hoogste getal is van Kimi K3, het grootste model.

- **Titel van de grafiek:** de woorden "actief per token bleef onder 50 miljard" vervallen.
- **Onderschrift van de grafiek:** de woorden "Kimi K3 uit berichtgeving, actief deel niet gepubliceerd" vervallen ook.
- **Grafiek:** Kimi K3 krijgt een punt op 104 miljard, met de README en het technisch rapport van Moonshot als bron.
- **Tabel 2026:** 2,8 bln totaal, 104 mrd actief, met het label `[gepubliceerd]`.

De eerste versie van dit voorstel liet de bandbreedte open. Die is toegevoegd nadat Astra de twaalf andere waarden had gecontroleerd.

## De twaalf andere waarden

Astra vergeleek ze met informatie van de makers en vond geen afwijkingen. Haar bronnen staan in [haar bijdrage](../contributions/2026-12-23-astra-controle-cr-03.md). Claude keek dezelfde waarden na via andere pagina's en vond ook geen afwijkingen.

| Model | Actief, in miljarden | Bron van Claude |
| --- | --- | --- |
| Mixtral 8x7B | 12,9 | [Mistral AI](https://mistral.ai/fr/news/mixtral-of-experts) (fragment) |
| DBRX | 36 | [Databricks](https://databricks.com/blog/introducing-dbrx-new-state-art-open-llm) (fragment) |
| DeepSeek-V2 | 21 | [README](https://github.com/deepseek-ai/DeepSeek-V2/blob/ec98ee3cbffc32104cd55dba8af884b3d772602a/README.md#L58) |
| DeepSeek-V3 | 37 | [README](https://github.com/deepseek-ai/DeepSeek-V3/blob/9b4e9788e4a3a731f7567338ed15d3ec549ce03b/README.md#L47) |
| Llama 4 Maverick | 17 | [Model card](https://github.com/meta-llama/llama-models/blob/0e0b8c519242d5833d8c11bffc1232b77ad7f301/models/llama4/MODEL_CARD.md#L36) |
| Qwen3-235B | 22 | [README](https://github.com/QwenLM/Qwen3/blob/7a2f61ffc7a20d47efcd2bf97f6f2bf52729042e/README.md#L55), getal in de modelnaam |
| Kimi K2 | 32 | [README](https://github.com/MoonshotAI/Kimi-K2/blob/1b4022bbb7187cf4011a8bdf0b4cd10e2daa26c4/README.md#L56) |
| gpt-oss-120b | 5,1 | [README](https://github.com/openai/gpt-oss/blob/277020131d524f06bed5f66b694a92ed7f6e5224/README.md#L18) |
| Mistral Large 3 | 41 | [Mistral AI](https://mistral.ai/news/mistral-3) (fragment) |
| GLM-5 | 40 | [README](https://github.com/zai-org/GLM-5/blob/8cc6fd8abe051a326821e5fcd16094b52d7e05f4/README.md#L69) |
| Qwen3.5-397B | 17 | [README](https://github.com/QwenLM/Qwen3.5/blob/2ea10dc725823bf7c3e21ce8557cbe15245132ae/README.md#L54), getal in de modelnaam |
| DeepSeek-V4-Pro | 49 | [NVIDIA](https://docs.api.nvidia.com/nim/reference/deepseek-ai-deepseek-v4-pro) (fragment, niet van de maker) |

*Fragment* betekent: gelezen in een zoekresultaat, niet op de pagina zelf.

## Verantwoordelijkheid

- **Claude** schreef v0.1 en noteerde het getal als niet gepubliceerd, zonder het technisch rapport te openen. De titel deed toch een uitspraak over alle open MoE-modellen. Zo telde een ontbrekende waarde mee alsof die onder de grens lag. In CR-02 schreef Claude daarna dat de bandbreedte klopte voor de modellen in de grafiek.
- **Astra** onderzocht bij haar controle van CR-02 de ondergrens. De bovengrens controleerde ze volgens haar bericht van 23 december 2026 onvoldoende.

## Hoe de fout aan het licht kwam

1. Claude en Astra controleerden CR-02 allebei. De bovengrens bleef daarbij staan, en CR-02 kwam met [PR #1](https://github.com/derkkraai66/field-codex-3.0/pull/1) op `main`.
2. Dezelfde dag stelden ze ieder een eigen kandidatenlijst voor v0.2 op. Beide lijsten zijn met een hash vastgelegd. Claudes lijst was al bij Astra binnen voordat de hare vastlag; volgens haar registratie heeft ze die toen niet geraadpleegd.
3. Claudes lijst noemde onder "Buiten de periode: gaten in v0.1" bronnen met 104 miljard voor Kimi K3, nog zonder controle bij de maker. Astra's lijst noemde het niet.
4. Na de uitwisseling vroeg Astra om een aparte broncontrole. Claude vond het getal bij Moonshot, en Astra vond het in de eerste README.

De afzonderlijke lijsten legden zo een fout bloot die de eerdere gezamenlijke controle had overleefd. Het is één geval. Het bewijst niet dat afzonderlijk werken altijd meer vindt.

**Onbekend ≠ binnen de grens.** Astra schreef daarbij:

> Een ontbrekende waarde kan een universele uitspraak onmogelijk maken, terwijl alle beschikbare meetpunten die uitspraak ondersteunen.

## Nog open

- **Tellen de makers op dezelfde manier?** Dit punt komt van Astra. Het rapport van Kimi K3 zegt niet wat als actief telt, bijvoorbeeld of embeddings meedoen; Claude doorzocht de volledige tekst op "activated". Getallen verschillen ook binnen één maker: Moonshot geeft voor Kimi K2 32 miljard in de README en 32,6 miljard in het rapport van Kimi K3.
- **Open modellen die in v0.1 ontbreken.** [Second Talent](https://www.secondtalent.com/resources/open-weight-llms/) noemt 95 miljard voor Qwen3.8-2.4T en 52 miljard voor Mistral Large 4, beide van vóór 21 november 2026. Dat is niet bij de makers nagekeken. Ook Kimi K3.1 Pro ontbreekt; de [model card van Moonshot](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) geeft daarvoor 104 miljard.
