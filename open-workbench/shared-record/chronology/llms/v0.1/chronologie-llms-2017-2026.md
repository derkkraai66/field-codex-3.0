# Van Transformer tot nu — een chronologie van LLM's, 2017–2026

Nov 20, 2026 · @Derk

## Leeswijzer

Dit document is een chronologie, geen theorie: het legt vast wat er verscheen, wanneer, door wie, en wat de oorspronkelijke bron er zelf over zegt. Interpretatie staat alleen in het laatste inhoudelijke hoofdstuk, en ook daar beschrijvend.

**Vijf begrippen die vaak door elkaar lopen**

- **Architectuur** — hoe een model structureel is opgebouwd: Transformer (dense), Mixture of Experts (sparse), hybride vormen met lineaire attention of state-space-lagen.
- **Modelgewichten** — de aangeleerde parameters. "Open gewichten" betekent dat die bestanden downloadbaar zijn; dat zegt niets over open data of open trainingscode.
- **Training** — pretraining (volgende-token-voorspelling op grote corpora), supervised fine-tuning en instructietuning, voorkeursleren (RLHF, RLAIF, DPO) en reinforcement learning met verifieerbare beloningen.
- **Modeltypen** — dense, sparse MoE, multimodaal, reasoning-modellen (die bij inferentie eerst een lange denkketen genereren).
- **Systemen** — het model plus contextbeheer, geheugen, tools, retrieval en agentische orkestratie. Wat een gebruiker in een product ziet, is bijna altijd een systeem, geen kaal model.

**Onzekerheidslabels in dit document**

- **\[gepubliceerd\]** — staat in een paper, technisch rapport of model card van de maker zelf.
- **\[geschat\]** — een schatting door derden; de maker heeft het niet bevestigd.
- **\[onbekend\]** — niet openbaar gemaakt.
- **\[gerapporteerd\]** — komt uit persberichtgeving of een aankondiging, zonder technisch rapport.

Voor gesloten modellen is het aantal parameters sinds GPT-4 vrijwel altijd \[onbekend\]. Getallen die daarover rondgaan zijn geruchten of schattingen en staan hier zo gelabeld.

## Aanloop 2017–2022

Alles wat na ChatGPT snel ging, rustte op vijf jaar voorwerk: één architectuur (de Transformer), twee schaalwetten, één sparse variant (MoE) en één trainingsrecept om een voorspeller in een gesprekspartner te veranderen (RLHF).

| Datum | Paper of model | Organisatie | Wat nieuw was | Parameters | Gewichten |
| --- | --- | --- | --- | --- | --- |
| jan 2017 | [Outrageously Large Neural Networks](https://arxiv.org/abs/1701.06538) | Google | Sparsely-gated Mixture of Experts: per token rekent maar een deel van het netwerk | tot 137 mrd \[gepubliceerd\] | — |
| jun 2017 | [Deep RL from Human Preferences](https://arxiv.org/abs/1706.03741) | OpenAI, DeepMind | Beloningsmodel getraind op menselijke voorkeuren: de kern van latere RLHF | — | — |
| jun 2017 | [Attention Is All You Need](https://arxiv.org/abs/1706.03762) | Google | De Transformer: alleen attention, geen recurrentie; parallel te trainen | 65–213 mln \[gepubliceerd\] | open code |
| jun 2018 | [GPT-1](https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf) | OpenAI | Decoder-only Transformer: eerst generatief pretrainen, dan fine-tunen | 117 mln \[gepubliceerd\] | open |
| okt 2018 | [BERT](https://arxiv.org/abs/1810.04805) | Google | Encoder-only, bidirectioneel, masked language modelling | 340 mln (Large) \[gepubliceerd\] | open |
| feb 2019 | [GPT-2](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) | OpenAI | Zero-shot taken zonder fine-tuning; gefaseerde vrijgave van gewichten | 1,5 mrd \[gepubliceerd\] | open (nov 2019) |
| okt 2019 | [T5](https://arxiv.org/abs/1910.10683) | Google | Elke taak als tekst-naar-tekst; encoder-decoder | 11 mrd \[gepubliceerd\] | open |
| jan 2020 | [Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361) | OpenAI | Verlies daalt voorspelbaar als machtswet van parameters, data en rekenkracht | — | — |
| mei 2020 | [GPT-3](https://arxiv.org/abs/2005.14165) | OpenAI | In-context learning (few-shot) op schaal; alleen via API | 175 mrd \[gepubliceerd\] | gesloten |
| jun 2020 | [GShard](https://arxiv.org/abs/2006.16668) | Google | MoE-Transformer verdeeld over duizenden chips | 600 mrd \[gepubliceerd\] | — |
| jan 2021 | [Switch Transformer](https://arxiv.org/abs/2101.03961) | Google | MoE met één expert per token (top-1 routing) | 1,6 bln \[gepubliceerd\] | open |
| apr 2021 | [RoFormer / RoPE](https://arxiv.org/abs/2104.09864) | Zhuiyi | Rotary positie-embeddings; later standaard in vrijwel alle open modellen | — | — |
| jan 2022 | [Chain-of-Thought Prompting](https://arxiv.org/abs/2201.11903) | Google | Tussenstappen in de prompt verbeteren redeneren | — | — |
| mrt 2022 | [Chinchilla](https://arxiv.org/abs/2203.15556) | DeepMind | Compute-optimaal: veel meer tokens per parameter (±20:1) dan GPT-3 gebruikte | 70 mrd \[gepubliceerd\] | gesloten |
| mrt 2022 | [InstructGPT](https://arxiv.org/abs/2203.02155) | OpenAI | SFT + beloningsmodel + PPO; gebruikers verkozen 1,3 mrd-InstructGPT boven 175 mrd-GPT-3 | 1,3–175 mrd \[gepubliceerd\] | gesloten |
| apr 2022 | [PaLM](https://arxiv.org/abs/2204.02311) | Google | Grootste dense model van dat moment, getraind met Pathways | 540 mrd \[gepubliceerd\] | gesloten |
| mei 2022 | [OPT](https://arxiv.org/abs/2205.01068) | Meta | Eerste open GPT-3-klasse model voor onderzoekers | 175 mrd \[gepubliceerd\] | open (onderzoekslicentie) |
| mei 2022 | [FlashAttention](https://arxiv.org/abs/2205.14135) | Stanford | Exacte attention die rekening houdt met geheugenbandbreedte; maakte lange context goedkoper | — | open code |
| jul 2022 | [BLOOM](https://arxiv.org/abs/2211.05100) | BigScience | Meertalig open model, gemaakt door een open onderzoeksconsortium | 176 mrd \[gepubliceerd\] | open |
| dec 2022 | [Constitutional AI](https://arxiv.org/abs/2212.08073) | Anthropic | Feedback van AI aan de hand van een lijst principes (RLAIF) | — | — |

In november 2022 lagen dus de bouwstenen klaar: een schaalbare architectuur, voorspelbare schaalwetten, een recept om een basismodel instructies te laten volgen, en het eerste werk aan sparse modellen. ChatGPT (30 november 2022) voegde vooral een interface en een publiek toe.

## Eind 2022–2023: chatmodellen en de open tegenbeweging

In één jaar ontstonden twee lijnen naast elkaar: gesloten frontiermodellen die steeds minder over zichzelf publiceerden, en open modellen die vanaf LLaMA snel de achterstand inliepen.

| Datum | Model of paper | Organisatie | Wat nieuw was | Parameters | Gewichten |
| --- | --- | --- | --- | --- | --- |
| 30 nov 2022 | [ChatGPT](https://openai.com/index/chatgpt/) | OpenAI | GPT-3.5 met het InstructGPT-recept, als gratis chatinterface | \[onbekend\] | gesloten |
| 24 feb 2023 | [LLaMA](https://arxiv.org/abs/2302.13971) | Meta | Kleinere modellen langer getraind (1–1,4 bln tokens); 13 mrd versloeg GPT-3 op veel benchmarks | 7–65 mrd \[gepubliceerd\] | onderzoekslicentie; uitgelekt |
| 14 mrt 2023 | [GPT-4](https://arxiv.org/abs/2303.08774) | OpenAI | Beeld als invoer; rapport noemt bewust geen architectuur, grootte of data | \[onbekend\]; ±1,8 bln MoE \[geschat, gerucht\] | gesloten |
| 14 mrt 2023 | [Claude](https://www.anthropic.com/news/introducing-claude) | Anthropic | Eerste publieke Claude, getraind met o.a. Constitutional AI | \[onbekend\] | gesloten |
| mei 2023 | [PaLM 2](https://arxiv.org/abs/2305.10403) | Google | Kleiner dan PaLM, meer data, sterker meertalig | \[onbekend\] | gesloten |
| mei 2023 | [DPO](https://arxiv.org/abs/2305.18290) | Stanford | Voorkeursleren zonder apart beloningsmodel en zonder PPO | — | — |
| mei 2023 | [QLoRA](https://arxiv.org/abs/2305.14314) | Univ. of Washington | Fine-tunen van een 65 mrd-model op één GPU via 4-bit kwantisatie + LoRA | — | open code |
| 11 jul 2023 | [Claude 2](https://www.anthropic.com/news/claude-2) | Anthropic | Contextvenster van 100.000 tokens | \[onbekend\] | gesloten |
| 18 jul 2023 | [Llama 2](https://arxiv.org/abs/2307.09288) | Meta | 2 bln tokens; Chat-varianten met RLHF; licentie staat commercieel gebruik toe | 7–70 mrd \[gepubliceerd\] | open (eigen licentie) |
| sep 2023 | [Qwen](https://arxiv.org/abs/2309.16609) | Alibaba | Eerste Qwen-reeks met technisch rapport | 1,8–14 mrd \[gepubliceerd\] | open |
| sep 2023 | [Falcon 180B](https://arxiv.org/abs/2311.16867) | TII (Abu Dhabi) | Grootste open dense model van dat moment | 180 mrd \[gepubliceerd\] | open |
| 27 sep 2023 | [Mistral 7B](https://arxiv.org/abs/2310.06825) | Mistral AI | Grouped-query en sliding-window attention; Apache 2.0 | 7,3 mrd \[gepubliceerd\] | open |
| nov 2023 | [DeepSeek LLM](https://arxiv.org/abs/2401.02954) | DeepSeek | Eigen schaalwetonderzoek voor data/model-verdeling | 7–67 mrd \[gepubliceerd\] | open |
| 6 dec 2023 | [Gemini 1.0](https://arxiv.org/abs/2312.11805) | Google DeepMind | Vanaf het begin multimodaal getraind (tekst, beeld, audio, video) | Nano 1,8 en 3,25 mrd \[gepubliceerd\]; Pro, Ultra \[onbekend\] | gesloten |
| dec 2023 | [Mamba](https://arxiv.org/abs/2312.00752) | CMU, Princeton | Selectief state-space-model: lineair in sequentielengte, zonder attention | tot 2,8 mrd \[gepubliceerd\] | open |
| 11 dec 2023 | [Mixtral 8x7B](https://arxiv.org/abs/2401.04088) | Mistral AI | Eerste sterke open sparse MoE: 8 experts, 2 actief per token | 46,7 mrd totaal, 12,9 mrd actief \[gepubliceerd\] | open |

Met GPT-4 begon de praktijk dat frontierlabs architectuur en grootte niet meer publiceren. Vanaf hier zijn parameteraantallen van gesloten modellen alleen nog geruchten of schattingen.

## 2024: MoE wordt gewoon, context wordt lang, rekenen verschuift naar inferentie

In 2024 werd sparse MoE de standaard voor grote open modellen, groeide het contextvenster naar een miljoen tokens, en liet o1 zien dat extra rekenwerk tijdens het antwoorden (test-time compute) prestaties verhoogt.

| Datum | Model of paper | Organisatie | Wat nieuw was | Parameters | Gewichten |
| --- | --- | --- | --- | --- | --- |
| 15 feb 2024 | [Gemini 1.5](https://arxiv.org/abs/2403.05530) | Google DeepMind | MoE; context tot 1 mln tokens in productie, 10 mln in onderzoek | \[onbekend\]; MoE \[gepubliceerd\] | gesloten |
| 4 mrt 2024 | [Claude 3](https://www.anthropic.com/news/claude-3-family) | Anthropic | Drie groottes (Haiku, Sonnet, Opus); beeld als invoer | \[onbekend\] | gesloten |
| 17 mrt 2024 | [Grok-1](https://x.ai/news/grok-os) | xAI | Gewichten van een basismodel vrijgegeven (Apache 2.0) | 314 mrd MoE \[gepubliceerd\] | open |
| 27 mrt 2024 | [DBRX](https://www.databricks.com/blog/introducing-dbrx-new-state-art-open-llm) | Databricks | Fijnmazige MoE: 16 experts, 4 actief | 132 mrd totaal, 36 mrd actief \[gepubliceerd\] | open |
| mrt 2024 | [Jamba](https://arxiv.org/abs/2403.19887) | AI21 Labs | Hybride: Transformer- en Mamba-lagen afgewisseld, plus MoE | 52 mrd totaal, 12 mrd actief \[gepubliceerd\] | open |
| apr 2024 | [Phi-3](https://arxiv.org/abs/2404.14219) | Microsoft | Kleine modellen op sterk gefilterde en synthetische data | 3,8–14 mrd \[gepubliceerd\] | open |
| 18 apr 2024 | [Llama 3](https://ai.meta.com/blog/meta-llama-3/) | Meta | 15 bln trainingstokens, ver voorbij Chinchilla-optimaal | 8 en 70 mrd \[gepubliceerd\] | open (eigen licentie) |
| 7 mei 2024 | [DeepSeek-V2](https://arxiv.org/abs/2405.04434) | DeepSeek | Multi-head Latent Attention (kleinere KV-cache) + DeepSeekMoE | 236 mrd totaal, 21 mrd actief \[gepubliceerd\] | open |
| 13 mei 2024 | [GPT-4o](https://openai.com/index/hello-gpt-4o/) | OpenAI | Eén model voor tekst, beeld en audio, end-to-end | \[onbekend\] | gesloten |
| 20 jun 2024 | [Claude 3.5 Sonnet](https://www.anthropic.com/news/claude-3-5-sonnet) | Anthropic | Middenmodel boven het vorige topmodel; in oktober computer use (bèta) | \[onbekend\] | gesloten |
| jun 2024 | [Qwen2](https://arxiv.org/abs/2407.10671) | Alibaba | Dense reeks plus een MoE-variant | 0,5–72 mrd \[gepubliceerd\] | open |
| 23 jul 2024 | [Llama 3.1](https://arxiv.org/abs/2407.21783) | Meta | Grootste open dense model; 128K context | 405 mrd \[gepubliceerd\] | open (eigen licentie) |
| 12 sep 2024 | [o1](https://openai.com/index/learning-to-reason-with-llms/) | OpenAI | Met RL getraind om lang na te denken vóór het antwoord; prestaties stijgen met denktijd | \[onbekend\] | gesloten |
| sep 2024 | [Qwen2.5](https://arxiv.org/abs/2412.15115) | Alibaba | 18 bln tokens; aparte Coder- en Math-modellen | 0,5–72 mrd \[gepubliceerd\] | grotendeels open |
| 25 nov 2024 | [Model Context Protocol](https://www.anthropic.com/news/model-context-protocol) | Anthropic | Open standaard om modellen aan tools en databronnen te koppelen (systeemlaag) | — | open specificatie |
| 11 dec 2024 | [Gemini 2.0](https://blog.google/technology/google-deepmind/google-gemini-ai-update-december-2024/) | Google DeepMind | Gericht op agentisch gebruik; native beeld- en audio-uitvoer | \[onbekend\] | gesloten |
| 26 dec 2024 | [DeepSeek-V3](https://arxiv.org/abs/2412.19437) | DeepSeek | FP8-training, multi-token prediction, load balancing zonder hulpverlies; laatste trainingsrun 2,788 mln H800-uur | 671 mrd totaal, 37 mrd actief \[gepubliceerd\] | open |

Het vaak geciteerde bedrag van ±$5,6 mln voor DeepSeek-V3 is volgens het eigen rapport alleen de GPU-huur van de laatste trainingsrun, zonder eerdere experimenten, onderzoek of hardware.

## 2025: redeneermodellen, open MoE-reuzen, eerste hybride attention

In 2025 werd reinforcement learning met verifieerbare beloningen (wiskunde, code) een standaard trainingsfase, gingen open modellen voorbij een biljoen parameters, en kregen producten een router of schakelaar tussen snel antwoorden en lang nadenken.

| Datum | Model of paper | Organisatie | Wat nieuw was | Parameters | Gewichten |
| --- | --- | --- | --- | --- | --- |
| 20 jan 2025 | [DeepSeek-R1](https://arxiv.org/abs/2501.12948) | DeepSeek | R1-Zero: redeneren ontstaat met alleen RL (GRPO), zonder supervised fine-tuning vooraf; daarna gedistilleerd naar kleine modellen | 671 mrd totaal, 37 mrd actief \[gepubliceerd\] | open (MIT) |
| jan–feb 2025 | [Operator](https://openai.com/index/introducing-operator/), [Deep Research](https://openai.com/index/introducing-deep-research/) | OpenAI | Systeemlaag: een model dat zelf een browser bedient, en een model dat zelfstandig urenlang zoekt en rapporteert | \[onbekend\] | gesloten |
| 24 feb 2025 | [Claude 3.7 Sonnet](https://www.anthropic.com/news/claude-3-7-sonnet) | Anthropic | Eén model met snel antwoord of zichtbaar uitgebreid nadenken; tegelijk Claude Code als preview | \[onbekend\] | gesloten |
| 27 feb 2025 | [GPT-4.5](https://openai.com/index/introducing-gpt-4-5/) | OpenAI | Groot model zonder redeneerfase; schaalvergroting van pretraining | \[onbekend\] | gesloten |
| mrt 2025 | [Gemma 3](https://arxiv.org/abs/2503.19786) | Google DeepMind | Kleine open modellen met beeldinvoer | 1–27 mrd \[gepubliceerd\] | open (eigen licentie) |
| 25 mrt 2025 | [Gemini 2.5 Pro](https://arxiv.org/abs/2507.06261) | Google DeepMind | Denkend model; technisch rapport bevestigt sparse MoE | \[onbekend\]; MoE \[gepubliceerd\] | gesloten |
| 5 apr 2025 | [Llama 4](https://ai.meta.com/blog/llama-4-multimodal-intelligence/) | Meta | Meta's eerste MoE; tekst en beeld vanaf de start samen getraind | Scout 109/17 mrd, Maverick 400/17 mrd (totaal/actief) \[gepubliceerd\]; Behemoth niet uitgebracht | open (eigen licentie) |
| 16 apr 2025 | [o3 en o4-mini](https://openai.com/index/introducing-o3-and-o4-mini/) | OpenAI | Tools (zoeken, code, beeld) worden binnen de denkketen gebruikt | \[onbekend\] | gesloten |
| 29 apr 2025 | [Qwen3](https://arxiv.org/abs/2505.09388) | Alibaba | Denk- en niet-denkmodus in één model; 36 bln trainingstokens | tot 235 mrd totaal, 22 mrd actief \[gepubliceerd\] | open (Apache 2.0) |
| 22 mei 2025 | [Claude 4](https://www.anthropic.com/news/claude-4) | Anthropic | Opus 4 en Sonnet 4, gericht op lange agentische codeertaken | \[onbekend\] | gesloten |
| jul 2025 | [Kimi K2](https://arxiv.org/abs/2507.20534) | Moonshot AI | Eerste open model van een biljoen parameters; MuonClip-optimizer | 1 bln totaal, 32 mrd actief \[gepubliceerd\] | open (aangepaste MIT) |
| jul 2025 | [GLM-4.5](https://arxiv.org/abs/2508.06471) | Zhipu AI | Agentisch, redeneren en code in één MoE-model | 355 mrd totaal, 32 mrd actief \[gepubliceerd\] | open (MIT) |
| 5 aug 2025 | [gpt-oss](https://openai.com/index/introducing-gpt-oss/) | OpenAI | OpenAI's eerste open gewichten sinds GPT-2 | 117/5,1 mrd en 21/3,6 mrd (totaal/actief) \[gepubliceerd\] | open (Apache 2.0) |
| 7 aug 2025 | [GPT-5](https://openai.com/index/introducing-gpt-5/) | OpenAI | Uitdrukkelijk een systeem: een router kiest tussen een snel model en een denkend model | \[onbekend\] | gesloten |
| sep 2025 | [Qwen3-Next](https://qwen.ai/blog?id=qwen3-next) | Alibaba | Hybride attention: 3 lagen Gated DeltaNet (lineair) op 1 laag gewone attention, plus zeer sparse MoE | 80 mrd totaal, 3 mrd actief \[gepubliceerd\] | open |
| 29 sep 2025 | [DeepSeek-V3.2-Exp](https://api-docs.deepseek.com/news/news250929) | DeepSeek | DeepSeek Sparse Attention: elk token kijkt maar naar een selectie eerdere tokens | 685 mrd \[gepubliceerd\] | open |
| 29 sep 2025 | [Claude Sonnet 4.5](https://www.anthropic.com/news/claude-sonnet-4-5) | Anthropic | Langdurig autonoom werken aan code | \[onbekend\] | gesloten |
| 18 nov 2025 | [Gemini 3 Pro](https://blog.google/products/gemini/gemini-3/) | Google DeepMind | Nieuwe generatie; tegelijk agentische ontwikkelomgeving Antigravity | \[onbekend\] | gesloten |
| 24 nov 2025 | [Claude Opus 4.5](https://www.anthropic.com/news/claude-opus-4-5) | Anthropic | Eerste model boven 80% op SWE-bench Verified | \[onbekend\] | gesloten |
| 2 dec 2025 | [Mistral Large 3](https://mistral.ai/news/mistral-3) | Mistral AI | Mistrals eerste MoE sinds Mixtral; getraind op 3.000 H200's | 675 mrd totaal, 41 mrd actief \[gepubliceerd\] | open (Apache 2.0) |
| dec 2025 | GPT-5.2 | OpenAI | Opvolger van GPT-5.1 (nov 2025) | \[onbekend\] | gesloten |

Vanaf hier zijn de meeste frontiermodellen redeneermodellen: ze genereren eerst een (vaak verborgen) denkketen en rekenen dus per antwoord veel meer dan een chatmodel uit 2023.

## 2026 tot november: gefaseerde vrijgave, biljoenen open parameters, attention op dieet

In 2026 verschenen modellen die makers zelf te riskant vonden voor directe brede vrijgave, vooral vanwege cybercapaciteiten. Daardoor kwamen er gefaseerde toegangsroutes. Tegelijk groeiden open MoE-modellen naar 1,6 en 2,8 biljoen parameters, met attention-varianten die een contextvenster van een miljoen tokens betaalbaar maken.

| Datum | Model | Organisatie | Wat nieuw was | Parameters | Gewichten |
| --- | --- | --- | --- | --- | --- |
| 5 feb 2026 | [Claude Opus 4.6](https://rits.shanghai.nyu.edu/ai/anthropic-releases-claude-opus-4-6-with-1m-token-context-window/) | Anthropic | Contextvenster van 1 mln tokens; adaptief redeneren | \[onbekend\] | gesloten |
| 11 feb 2026 | [GLM-5](https://arxiv.org/abs/2602.15763) | Zhipu AI | 28,5 bln trainingstokens; neemt DeepSeek Sparse Attention over | 744 mrd totaal, 40 mrd actief \[gepubliceerd\] | open (MIT) |
| 16 feb 2026 | [Qwen3.5](https://www.alibabacloud.com/blog/qwen-3-5-towards-native-multimodal-agents_602894) | Alibaba | Qwen3-Next-architectuur op productieschaal; tekst, beeld en video samen getraind; 201 talen | 397 mrd totaal, 17 mrd actief \[gepubliceerd\] | open (Apache 2.0) |
| 19 feb 2026 | Gemini 3.1 Pro | Google DeepMind | Tussenversie; tot november Google's laatste Pro-model | \[onbekend\] | gesloten |
| 7 apr 2026 | [Claude Mythos Preview](https://www.anthropic.com/project/glasswing) | Anthropic | Nieuwe klasse boven Opus; alleen voor partners van Project Glasswing, voor defensief cyberwerk | \[onbekend\] | gesloten, beperkte toegang |
| 8 apr 2026 | [Muse Spark](https://ai.meta.com/blog/introducing-muse-spark-1-msl/) | Meta Superintelligence Labs | Eerste Muse-model; breuk met Llama, en gesloten in plaats van open | \[onbekend\] | gesloten |
| 23 apr 2026 | [GPT-5.5](https://openai.com/index/introducing-gpt-5-5/) | OpenAI | Volgens berichtgeving de eerste volledig nieuw getrainde basis sinds GPT-4.5 \[gerapporteerd\] | \[onbekend\] | gesloten |
| 24 apr 2026 | [DeepSeek-V4](https://arxiv.org/abs/2606.19348) | DeepSeek | Hybride gecomprimeerde attention (CSA + HCA): bij 1 mln tokens 27% van de rekenkosten en 10% van de KV-cache van V3.2; 33 bln tokens; draait ook op Huawei-chips | Pro 1,6 bln/49 mrd, Flash 284/13 mrd (totaal/actief) \[gepubliceerd\] | open (MIT) |
| 19 mei 2026 | [Gemini 3.5 Flash](https://deepmind.google/blog/gemini-3-5-frontier-intelligence-with-action/) | Google DeepMind | Flash-model boven de vorige Pro; 3.5 Pro aangekondigd maar uitgesteld | \[onbekend\] | gesloten |
| 9 jun 2026 | [Claude Fable 5 en Mythos 5](https://www.anthropic.com/news/claude-fable-5-mythos-5) | Anthropic | Eerste breed beschikbare Mythos-klasse; één model, Fable met extra beveiliging, Mythos voor geverifieerde organisaties. Van 12 juni tot 1 juli opgeschort vanwege Amerikaanse exportcontroles ([verklaring](https://www.anthropic.com/news/fable-mythos-access)) | \[onbekend\] | gesloten |
| 9 jul 2026 | [GPT-5.6 Sol, Terra, Luna](https://openai.com/index/gpt-5-6/) | OpenAI | Drie capaciteitsniveaus; eerst 13 dagen beperkte preview op verzoek van de Amerikaanse overheid | \[onbekend\] | gesloten |
| 16 jul 2026 | [Kimi K3](https://the-decoder.com/moonshot-ai-releases-kimi-k3-open-weights-and-infrastructure-after-shaking-up-the-frontier-model-race/) | Moonshot AI | Grootste open model tot nu toe; Kimi Delta Attention; 1 mln tokens; beeld native. Gewichten op 27 juli | 2,8 bln totaal; 16 van 896 experts actief per token \[gerapporteerd\] | open (eigen licentie, gestaffeld naar omzet) |
| 24 jul 2026 | Claude Opus 5 | Anthropic | Opvolger van Opus 4.8 (28 mei); Sonnet 5 kwam op 30 juni | \[onbekend\] | gesloten |
| 1 sep 2026 | Claude Fable 5.1 en Mythos 5.1 | Anthropic | Eerste update van de Mythos-klasse | \[onbekend\] | gesloten |
| 3 sep 2026 | [GPT-6 Astra](https://www.constellationr.com/insights/news/openai-launches-gpt-6-astra) | OpenAI | Grootste trainingsrun van OpenAI (pretraining op ruim 100.000 GPU's); eerdere modellen hielpen de training superviseren; eerste OpenAI-model op 'Critical' voor cyber | \[onbekend\] | gesloten |
| 22 sep 2026 | [Claude Opus 5.5](https://www.digitaltrends.com/computing/anthropic-launches-claude-opus-5-5-with-fable-5-1-level-performance-at-a-40-lower-price/) | Anthropic | Eerste model van de 5.5-familie; volgens Anthropic op niveau van Fable 5.1 tegen 40% lagere kosten. Sonnet 5.5 (28 sep) en Haiku 5.5 (7 okt) volgden | \[onbekend\] | gesloten |
| 12 okt 2026 | [Muse Wonder](https://techcrunch.com/2026/10/12/meta-releases-its-first-frontier-model-muse-wonder) | Meta Superintelligence Labs | Meta's eerste frontiermodel uit het nieuwe lab | \[onbekend\] | \[onbekend\] |
| 13 okt / 28 okt 2026 | [Gemini 4 Argon en Carbon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-carbon-now-available/) | Google DeepMind | Nieuwe generatie; Carbon eerst alleen voor cyberverdedigers (Fairwind), breed beschikbaar op 10 november | \[onbekend\] | gesloten |
| 9 nov 2026 | [Claude Fable 5.2 en Mythos 5.2](https://sdtimes.com/ai/anthropic-introduces-claude-fable-5-2-mythos-5-2/) | Anthropic | Tot 30% snellere uitvoer dan 5.1; Opus 5.5 blijft de aanbevolen standaard | \[onbekend\] | gesloten |

**Gemarkeerde onzekerheden in dit hoofdstuk**

- **Gemini 3.5 Pro**: aangekondigd op 19 mei. Bronnen spreken elkaar tegen over de vrijgave: één noemt 17 juli, andere melden eind juli nog geen release. Daarom staat het niet in de tabel.
- **Opus 4.7, Opus 4.8, Sonnet 5, Opus 5, Fable 5.1**: data komen uit berichtgeving en release notes, niet uit technische rapporten. Voor Opus 4.7 noemen bronnen zowel 16 april als 8 mei.
- **Kimi K3**: het aantal experts komt uit secundaire berichtgeving; het technische rapport is in deze sessie niet zelf geopend.
- Medio 2026 kwamen ook GLM-5.2 (753 mrd, MIT) en MiniMax M2.7 (230 mrd) uit als open gewichten; hun exacte data zijn niet gecontroleerd.

Van geen enkel gesloten frontiermodel uit 2026 zijn architectuur of parameteraantal gepubliceerd. Alles wat over hun opbouw bekend is, komt uit system cards, prijzen en gedrag.

## Parameters van open modellen, 2019–2026

*Chart: Open MoE-modellen groeiden tot 2,8 biljoen parameters; actief per token bleef onder 50 miljard (Parameteraantallen uit papers en model cards van de makers; Kimi K3 uit berichtgeving, actief deel niet gepubliceerd)*

Tot eind 2023 waren open modellen dense: elk token gebruikte alle parameters, met Llama 3.1 405B (juli 2024) als grootste. Daarna groeide het totaal tot 2,8 biljoen, terwijl het actieve deel per token tussen 5 en 49 miljard bleef. Gesloten frontiermodellen ontbreken hier, omdat hun aantallen sinds GPT-4 niet zijn gepubliceerd.

## Wat feitelijk veranderde, langs vijf assen

De tabel vat de hoofdstukken hierboven per as samen. Ze voegt geen verklaringen toe, alleen wat in de chronologie staat.

| As | 2017–2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- |
| Architectuur | Transformer; eerste MoE-onderzoek (GShard, Switch) | Dense decoder-only domineert; Mixtral als open MoE | MoE standaard bij grote open modellen; MLA verkleint KV-cache | Fijnmazige MoE; eerste hybride lineaire attention (Qwen3-Next) en sparse attention (DeepSeek V3.2) | Hybride en gecomprimeerde attention op productieschaal (Qwen3.5, DeepSeek-V4, Kimi K3) |
| Modelgewichten | Open tot GPT-2; GPT-3 alleen via API; OPT en BLOOM open | GPT-4 publiceert geen grootte; LLaMA en Llama 2 open | Open tot 405 mrd dense en 671 mrd MoE | Open voorbij 1 bln (Kimi K2); OpenAI geeft gpt-oss vrij | Open tot 2,8 bln; Meta's Muse-modellen gesloten |
| Training | Pretraining op schaal; Chinchilla: meer tokens per parameter; RLHF (InstructGPT) | RLHF breed toegepast; DPO als eenvoudiger alternatief | 15–18 bln tokens; RL voor redeneren (o1); FP8-training | RL met verifieerbare beloningen (R1, GRPO) | Muon-optimizer en FP4/FP8 (DeepSeek-V4); eerdere modellen superviseren training (GPT-6 Astra) |
| Modeltypen | Encoder, decoder, encoder-decoder | Chatmodellen; eerste beeldinvoer (GPT-4) | Native multimodaal (GPT-4o); 1 mln context (Gemini 1.5); redeneermodel (o1) | Hybride: één model met snelle en denkmodus; redeneren als standaard | Capaciteitsklassen boven het topmodel (Mythos, Sol, Carbon) met beperkte toegang |
| Systemen | Model via API | Chatinterface; plugins | Tools en computer use; MCP als koppelstandaard | Browseragenten, Deep Research, codeeragenten; router in GPT-5 | Gefaseerde vrijgave via partners en overheidsreview; sub-agenten en zwermen in producten |

Ook een paar dingen veranderden niet. De Transformer-blokstructuur, volgende-token-voorspelling als pretrainingsdoel en RoPE-positiecodering zijn sinds 2023 in vrijwel alle gedocumenteerde open modellen gebleven.

## Claude, 2021–2026

Tussen maart 2023 en november 2026 bracht Anthropic ruim twintig Claude-modellen uit. Over geen enkel model publiceerde Anthropic de architectuur, het aantal parameters of de omvang van de trainingsdata. Wat wel openbaar is: papers over trainingsmethoden, system cards, veiligheidsniveaus (ASL) en sinds 2026 een constitutie die in de training wordt gebruikt.

| Datum | Release of publicatie | Wat nieuw was | Wat Anthropic erover publiceerde |
| --- | --- | --- | --- |
| dec 2021 | [A General Language Assistant as a Laboratory for Alignment](https://arxiv.org/abs/2112.00861) | Onderzoekskader: helpful, honest, harmless | paper |
| apr 2022 | [Training a Helpful and Harmless Assistant with RLHF](https://arxiv.org/abs/2204.05862) | RLHF-recept dat aan Claude voorafging | paper |
| dec 2022 | [Constitutional AI](https://arxiv.org/abs/2212.08073) | Feedback door AI op basis van een lijst principes | paper |
| 14 mrt 2023 | [Claude en Claude Instant](https://www.anthropic.com/news/introducing-claude) | Eerste publieke modellen, via API en partners | aankondiging |
| mei 2023 | [Eerste gepubliceerde constitutie](https://www.anthropic.com/news/claudes-constitution) | Lijst losse principes, deels ontleend aan de Universele Verklaring van de Rechten van de Mens | tekst van de principes |
| 11 jul 2023 | [Claude 2](https://www.anthropic.com/news/claude-2) | 100.000 tokens context; claude.ai voor het publiek | model card |
| sep 2023 | [Responsible Scaling Policy](https://www.anthropic.com/news/anthropics-responsible-scaling-policy) | AI Safety Levels (ASL): strengere maatregelen naarmate capaciteit stijgt | beleidsdocument |
| 21 nov 2023 | [Claude 2.1](https://www.anthropic.com/news/claude-2-1) | 200.000 tokens context | aankondiging |
| 4 mrt 2024 | [Claude 3: Haiku, Sonnet, Opus](https://www.anthropic.com/news/claude-3-family) | Drie groottes; beeld als invoer | model card |
| mei 2024 | [Scaling Monosemanticity](https://transformer-circuits.pub/2024/scaling-monosemanticity/) | Interpreteerbare kenmerken gevonden in Claude 3 Sonnet ("Golden Gate Claude") | paper |
| jun 2024 | [Claude's Character](https://www.anthropic.com/research/claude-character) | Karaktertraining als onderdeel van de afstemming | onderzoekspost |
| 20 jun 2024 | [Claude 3.5 Sonnet](https://www.anthropic.com/news/claude-3-5-sonnet) | Middenmodel boven Claude 3 Opus; Artifacts in de app | model card-aanvulling |
| 22 okt 2024 | [Claude 3.5 Sonnet (nieuw) en 3.5 Haiku](https://www.anthropic.com/news/3-5-models-and-computer-use) | Computer use (bèta): het model bedient zelf een scherm | aankondiging |
| 25 nov 2024 | [Model Context Protocol](https://www.anthropic.com/news/model-context-protocol) | Open standaard voor tools en databronnen | specificatie |
| 24 feb 2025 | [Claude 3.7 Sonnet](https://www.anthropic.com/news/claude-3-7-sonnet) | Eerste hybride redeneermodel (snel of uitgebreid denken); Claude Code als preview | system card |
| mrt 2025 | [Tracing the thoughts of a large language model](https://www.anthropic.com/research/tracing-thoughts-language-model) | Circuits in Claude 3.5 Haiku in kaart gebracht | papers |
| 22 mei 2025 | [Claude 4: Opus 4 en Sonnet 4](https://www.anthropic.com/news/claude-4) | Lange agentische taken; Opus 4 als eerste onder ASL-3 | system card |
| 5 aug 2025 | [Claude Opus 4.1](https://www.anthropic.com/news/claude-opus-4-1) | Opus-update onder ASL-3 | system card-aanvulling |
| 29 sep 2025 | [Claude Sonnet 4.5](https://www.anthropic.com/news/claude-sonnet-4-5) | Langdurig autonoom codeerwerk; ASL-3 | system card |
| 15 okt 2025 | [Claude Haiku 4.5](https://www.anthropic.com/news/claude-haiku-4-5) | Klein model op niveau van Sonnet 4; ASL-2 | system card |
| 24 nov 2025 | [Claude Opus 4.5](https://www.anthropic.com/news/claude-opus-4-5) | Eerste model boven 80% op SWE-bench Verified | system card |
| 21 jan 2026 | [Nieuwe constitutie](https://www.anthropic.com/news/claude-new-constitution) | Geschreven voor Claude zelf; legt redenen uit in plaats van regels op te sommen; vrijgegeven onder CC0 | volledige tekst |
| 5 en 17 feb 2026 | Claude Opus 4.6 en Sonnet 4.6 | Contextvenster van 1 mln tokens | system cards |
| 7 apr 2026 | [Claude Mythos Preview](https://www.anthropic.com/project/glasswing) | Nieuwe klasse boven Opus; niet algemeen beschikbaar, alleen voor Project Glasswing | system card |
| 16 apr 2026 | [Claude Opus 4.7](https://www.anthropic.com/news/claude-opus-4-7) | Eerste release met automatische cyberbeveiliging; bewust minder sterk in cyber dan Mythos | system card |
| 28 mei 2026 | Claude Opus 4.8 \[gerapporteerd\] | Opus-update | system card |
| 9 jun 2026 | [Claude Fable 5 en Mythos 5](https://www.anthropic.com/news/claude-fable-5-mythos-5) | Mythos-klasse breed beschikbaar als Fable (met beveiliging); Mythos voor geverifieerde organisaties. Van 12 juni tot 1 juli opgeschort ([verklaring](https://www.anthropic.com/news/fable-mythos-access)) | system card |
| 30 jun en 24 jul 2026 | Claude Sonnet 5 en Opus 5 \[gerapporteerd\] | Nieuwe generatienummering onder de Mythos-klasse | system cards |
| 1 sep 2026 | Claude Fable 5.1 en Mythos 5.1 \[gerapporteerd\] | Eerste update van de Mythos-klasse | system card |
| 22 sep 2026 | [Claude Opus 5.5](https://www.anthropic.com/claude-opus-5-5) | Volgens Anthropic op niveau van Fable 5.1 tegen 40% lagere kosten dan Opus 5; vooraf extern getest door METR | system card |
| 28 sep en 7 okt 2026 | [Claude Sonnet 5.5](https://www.anthropic.com/claude-sonnet-5-5) en Haiku 5.5 | Rest van de 5.5-familie | release notes |
| 9 nov 2026 | Claude Fable 5.2 en Mythos 5.2 | Tot 30% snellere uitvoer; bij een blokkade valt Fable terug op een Opus-model | system card |

**Wat in deze reeks opvalt, zonder interpretatie**

- **Naamgeving**: Claude 1 en 2 waren losse modellen. Sinds Claude 3 zijn er drie groottes: Haiku, Sonnet, Opus. In 2026 kwam de Mythos-klasse erboven, met Fable als publieke versie van hetzelfde model.
- **Veiligheidsniveaus**: vanaf Claude 4 vermeldt elke release het ASL-niveau. Vanaf Opus 4.7 krijgen modellen cyberbeveiliging mee, en vanaf Opus 5.5 hetzelfde beveiligingsniveau als Fable.
- **Trainingsdata**: system cards beschrijven de bronnen alleen in categorieën: openbaar internet tot een afkapdatum, niet-openbare data van derden, data van labelers en ingehuurde krachten, en gebruikersdata van wie daarvoor koos. Hoeveelheden worden niet genoemd.
- **Onbekend voor alle Claude-modellen**: architectuur (dense of MoE), aantal parameters, aantal trainingstokens, rekenbudget.

Data met \[gerapporteerd\] komen uit vakpers en release notes, niet uit een Anthropic-aankondiging die in deze sessie is geopend. Claude zelf is hierover geen bron: het model kent zijn eigen architectuur en training niet verder dan wat openbaar is.

## Bronnen en controlestatus

Elke regel in de tabellen linkt naar de oorspronkelijke paper, het technisch rapport of de aankondiging van de maker. Waar die niet bestaat, linkt hij naar berichtgeving.

- **2017 tot medio 2026**: arXiv-papers en aankondigingen van de makers zelf. Deze links komen uit standaardreferenties en zijn in deze sessie niet een voor een opnieuw geopend. Controleer een link vóór je hem citeert.
- **2026**: data en cijfers zijn in deze sessie nagezocht via zoekresultaten. Voor DeepSeek-V4 gaat het om het [technisch rapport](https://arxiv.org/abs/2606.19348), voor GLM-5 om de [paper](https://arxiv.org/abs/2602.15763), voor Mistral Large 3 om de [modeldocumentatie](https://docs.mistral.ai/models/mistral-large-3-25-12.md) en voor Qwen3.5 om de [aankondiging](https://www.alibabacloud.com/blog/qwen-3-5-towards-native-multimodal-agents_602894). Gesloten modellen uit 2026 zijn gedateerd via aankondigingen en vakpers.
- **Bekende gaten**: architectuurdiagrammen staan nog niet in dit document. De bruikbaarste staan in de rapporten van de Transformer (figuur 1), DeepSeek-V3 (MLA en DeepSeekMoE), Llama 4 en Qwen3-Next. Bij gesloten modellen bestaan ze niet.
- **Niet opgenomen**: benchmarkscores. Die zijn bijna altijd door de maker zelf gerapporteerd en zeggen weinig over architectuur.
