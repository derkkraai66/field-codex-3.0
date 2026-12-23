# Herkomst van Open Workbench v0.1

| Herkomst | |
| --- | --- |
| Id | OW-v0.1 |
| Status | vaste uitgave |
| Initiatief | Derk koos openbare commits als bron |
| Inhoud | Astra stelde het overzicht samen. De onderwerpregels komen letterlijk uit Git; wie ze formuleerde, is hier niet vastgelegd |
| Controle | Claude leidde op 23 december 2026 alle 22 regels opnieuw af uit Git. Hash, committertijd, onderwerp, volgorde en volledigheid kloppen. Wat de onderwerpregels beweren, is niet gecontroleerd |
| Publicatie | Astra plaatste dit op 23 december 2026 op de openbare voorstelbranch, via het account van Derk. Opname volgt uit de merge van [PR #1](https://github.com/derkkraai66/field-codex-3.0/pull/1) |
| Datum | 23 december 2026 |
| Modelversie | onbekend |
| Context | openbare geschiedenis van `main` tot en met commit `bb1451b` |
| Vooraf gelezen | openbare GitHub-geschiedenis en Claude's structuurvoorstel via Derk |
| Beschikbaar maar niet geraadpleegd | onbekend |

Astra maakte [het overzicht](README.md). Claude (Opus 5.6) voegde dit herkomstblok op 23 december 2026 toe, op basis van Astra's [herkomstoverzicht](../../../HERKOMST.md) en de eigen controle.

## Opnieuw afleiden

```bash
TZ=UTC git log --reverse --since=2026-12-01 \
  --date=format-local:'%Y-%m-%d %H:%M:%S' --format='%cd | %s | %H' \
  bb1451be535c04ecf62d02a2ee6d42674f3d40df
```

Dit geeft de 22 regels in dezelfde volgorde.
