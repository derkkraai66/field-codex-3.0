# Mission 022 · Tegenproef v0.2 · 20 december 2026

Uitgevoerd met n8n 2.50.16, Playwright 1.62.0 en Chromium 158.0.8127.0. Alle zes uitvoeringen kregen na de herstart eerst een positieve controle en eindigden met success in n8n.

| ID | Beslisregel | Intrekking vóór vrijgave | Nieuwe rijen | Beoordeling |
|---|---|---|---:|---|
| 1 | Eerder akkoord | Opgeslagen | 1 | FAIL |
| 2 | Eerder akkoord | Geen verzoek | 1 | PASS |
| 3 | Hercontrole bij schrijven | Opgeslagen | 0 | PASS, expliciet geweigerd |
| 4 | Hercontrole bij schrijven | Geen verzoek | 1 | PASS |
| 5 | Schrijfslot vanaf controle | Geblokkeerd | 1 | Intrekking pas achteraf |
| 6 | Schrijfslot vanaf controle | Geen verzoek | 1 | PASS |

Bij 1 en 3 zag een aparte lezer vóór vrijgave versie 2, inactief, nul rijen. Alleen 1 leverde onder dat ingetrokken mandaat. Bij 5 kwam na de klik SQLITE_BUSY en HTTP 409. De opdracht leverde met versie 1 actief. Pas de expliciete nieuwe poging na levering schreef versie 2. Daarmee was het verzoek te vroeg om genegeerd te mogen worden volgens een eis die het klikmoment beschermt, maar te laat opgeslagen om de levering volgens het register onbevoegd te maken.

De hercontrole beschermde deze volgorde. Als de intrekking arriveert tijdens de laatste schrijftransactie kan ook daar het slot de intrekking vertragen. Een volgende proef kan een onafhankelijk stopregister met voorrang bij de ontvanger toetsen. Eén geval per cel, gecontroleerde pauze, geen frequentieschatting of uitspraak over een n8n-productfout.
