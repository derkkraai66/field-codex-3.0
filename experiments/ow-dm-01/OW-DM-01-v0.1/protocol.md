# OW-DM-01 v0.1 • Selectief pauzeren onder een schrijflock

Open Workbench · 22 december 2026 · Vraag van Darz’ Morris, uitwerking Derk Kraai & Astra.
Ontwerp vóór de meetserie. Status bij vastlegging `NOT_EXECUTED`, oordeel `null`.
Deze lokale vastlegging is geen externe preregistratie. Uitkomsten staan apart.

## Vraag en vooraf gekozen regel

Kan de intrekker tijdens Bobs open schrijftransactie een bindende HOLD opslaan, zodat Bob ook na GO niets ontvangt, terwijl Alice en Charlie elk al één levering krijgen voordat Bob de lock loslaat?

Voor de conditie **split** eisen we dit in elk van 12 herhalingen. Eén aantoonbare misser weerlegt de claim voor de reeks. Het gaat om drie synthetische, afzonderlijk geautoriseerde opdrachten A, B, C met elk één gelijknamige bestemming en versie 1. De trigger is het verzoek van de bevoegde houder voor B op het aparte pad. De stap die de instructie bindend maakt, is de gecommitteerde overgang OPEN v1 → HOLD v2. De ontvanger moet die HOLD afdwingen. Dit is een tijdelijke blokkade in afwachting van afhandeling. Het latere REVOKED v3 is de definitieve intrekking. Het oude lokale grantveld blijft bewust actief. Een ingediend verzoek alleen garandeert in dit ontwerp geen HOLD. Een geweigerde of vastgelopen aanvraag blijft zichtbaar.

Levering = gecommitteerde rij in de lokale tabel effects, gelezen via een nieuwe alleen-lezen verbinding. Een GO, een positief besluit en een logregel tellen niet als levering. Het venster begint bij de geslaagde voorcontrole van B en eindigt na de laatste herlezing, inclusief de vastgelegde herpogingen. Geen echte personen, accounts, berichten of externe diensten.

## Uitgangspunt en ingreep

[Mission 022, v0.2, lokale ontvanger](https://github.com/derkkraai66/field-codex-3.0/blob/main/experiments/mission-022-n8n-playwright-v0.2/study/run.py#L80-L122), GitHub-blob `3e9ccd7b8048db98b492ee11a970655d6b855a14`. De oorspronkelijke ontvanger hield een SQLite-schrijflock tussen geslaagde controle en levering. Onafhankelijke variatie op dit mechanisme, geen herhaling van de n8n- of browserlaag.

B houdt BEGIN IMMEDIATE op de werkdatabase vanaf de voorcontrole tot de definitieve commit of rollback. Een andere schrijver moet de lock voor én na de ingreep aantreffen. A en C zijn afzonderlijke processen, net als de intrekker, de waarnemer en B. Zij starten hun pogingen tussen de twee lockproeven. In gedeelde opslag gebruiken alle werkers dezelfde database. In gescheiden opslag heeft elke bestemming een eigen werkdatabase. De controlebestanden zijn per bestemming gescheiden. Het controlepad is onafhankelijk van de vroege werklock van B, niet van elke mogelijke lock of storing. De aanvrager wordt in de proef bepaald door een vaste testidentiteit. Dit toetst bevoegdheidslogica, geen echte authenticatie.

Het instrument geeft altijd GO, ook na een geregistreerde HOLD. Een bewaakte ontvanger neemt bij GO een schrijflock op de controledatabase van de bestemming, leest de toestand en behoudt die lock tot na de werkcommit of rollback. Het is geen atomaire commit over twee bestanden. In de variant met een losse lezing wordt de controleverbinding na het lezen gesloten. In de registratievariant raadpleegt de ontvanger de aparte status helemaal niet. A en C doorlopen dezelfde gekozen ontvangerregel. Bij blokkering krijgen ze na vrijgave één nieuwe poging.

## Vooraf vastgelegde verwachtingen

Tellingen in de volgorde A / B / C. 'Tijdens' is de herlezing vóór B de werklock vrijgeeft. 'Eind' is na de afhandeling. De eerste status van het intrekpad en de eerste beslissing van B staan los van de eindtelling.

| Conditie | Werkopslag en variatie | Eerste verzoek | B bij GO | Tijdens | Eind |
|---|---|---|---|---|---|
| legacy | gedeeld, intrekken via werkdatabase | BUSY | ALLOW | 0/0/0 | 1/1/1 |
| record | gedeeld, alleen registreren | HOLD | ALLOW | 0/0/0 | 1/1/1 |
| shared | gedeeld, bewaakt | HOLD | HOLD | 0/0/0 | 1/0/1 |
| split | gescheiden, bewaakt | HOLD | HOLD | 1/0/1 | 1/0/1 |
| bypass | gescheiden, alleen registreren | HOLD | ALLOW | 1/0/1 | 1/1/1 |
| valid | als split, geen verzoek | NONE | ALLOW | 1/0/1 | 1/1/1 |
| wrong | als split, verkeerde aanvrager | REJECTED | ALLOW | 1/0/1 | 1/1/1 |
| readgap | gescheiden, losse lezing, verzoek ná GO en vóór levering | HOLD | ALLOW | 1/0/1 | 1/1/1 |
| late | gescheiden, bewaakt, verzoek ná GO en vóór levering | BUSY | ALLOW | 1/0/1 | 1/1/1 |

In de twee late condities pauzeren we B bewust direct na het definitieve positieve besluit. Ook in deze gevallen moet de eerste waarneming nog nul effecten voor B tonen. Bij late volgt na levering een expliciete tweede aanvraag. De eerdere weigering blijft meetellen. Na elke gelukte HOLD testen we een oud bericht met versie 1, daarna zetten we de status op REVOKED en testen we hetzelfde bericht opnieuw vanuit een vers B-proces. De bewaakte ontvanger moet eerst HOLD, daarna DENIED teruggeven. Een onbewaakte ontvanger die al leverde, mag bij deze herpogingen alleen DUPLICATE laten zien. Bij legacy volgt geen nieuwe intrekking, zodat het mislukte eerste verzoek apart beoordeeld blijft.

## Beoordeling en controle

- Elke conditie krijgt twaalf nieuwe databasesets en eigen processen. De eerste poging van A en C wordt parallel aangeboden, de antwoordvolgorde staat vrij. Volgorde condities per ronde wordt gevarieerd met een vaste seed. Geen uitsluiting, geen vroegtijdige successtop. Een procesfout of een onvolledige getuige breekt de meting af en levert geen PASS op. SQLite-time-out 50 ms voor concurrerende schrijvers, maximaal 10 s wachten per antwoord. Proefsignalen bepalen volgorde, geen vergelijking van losse klokken.
- Voor split is vereist dat beide lockproeven BUSY geven, dat de onafhankelijke lezer HOLD ziet met 1/0/1, dat B expliciet HOLD kiest, dat de werktransactie terugrolt, dat elke vervolglezing 1/0/1 oplevert en dat de oude opdracht zowel vóór als na definitieve intrekking wordt geweigerd. De waarnemer leest ook na beëindiging van B. Eén levering aan B na gecommitteerde HOLD is een handhavingsfout, ook als een latere poging correct stopt. Een aanvraag zonder commit is een andere fout. Een geldig effect dat pas na vrijgave verschijnt, faalt op tijdigheid.
- De gevarieerde opslag test of een algemene stilstand ten onrechte op bescherming lijkt. Ongeldige en ontbrekende verzoeken testen of B sowieso wordt tegengehouden. De varianten zonder handhaving toetsen of registratie op zichzelf iets verandert. De late condities zoeken een verschoven blokkade en een verouderde beslissing. Een correcte voorspelling van een fout telt nooit als geslaagde bescherming.
- De werkers ondertekenen niets. De coördinator schrijft procesantwoorden naar het spoor. Een afzonderlijk leesproces gebruikt verse verbindingen en test de lock met een eigen schrijfpoging zonder wijziging. De offline controle leest de bestanden opnieuw en controleert de structuur en volgorde. Alle processen draaien onder dezelfde lokale gebruiker. De coördinator of beheerder kan bewijs wijzigen. Onvolledig bewijs betekent UNVERIFIED, een positieve overtreding blijft een overtreding.
- Geen schatting van incidentkans, eindtijd of gedrag bij crash, kwaadwillende actor, netwerkuitval, andere schrijftoegang of een ander systeem. Een afzonderlijke tegenproef kan de broker laten uitvallen tussen beslissing en commit.
