# Proefopzet v0.1 · Open Workbench · 21 december 2026

Dit is een lokale aanvulling op twee synthetische proeven van Ricky Jones en medewerkers. De voorspellingen voor de toevoegingen zijn bepaald na inzage in de code en de oorspronkelijke herhalingen. Geen blinde studie of publieke voorregistratie. De oorspronkelijke auteurs sluiten deze extra volgorde uit van hun conclusies.

**Vraag.** Voorkomt de laatste positieve controle in deze twee versies altijd een lokaal effect als toestemming daarna wordt ingetrokken, nog vóór verzending respectievelijk opening van de schrijfverbinding? Eén effect na een bevestigde intrekking weerlegt die sterkere aanname voor dat script. Bij de thee telt een intrekking zodra de vlag op onwaar staat. Bij de terugbetaling moeten bron en inbox beide versie 2 tonen en de effectentabel nog leeg zijn. Het normatieve tijdstip waarop intrekking behoort in te gaan blijft een ontwerpkeuze.

Eerst de ongewijzigde proeven herhalen en de bestanden vergelijken. Dan eenmaal per onderstaande volgorde in een nieuwe toestand. De volgorde wordt met een lokale Python-trace vastgezet. Geen tijdmeting of racefrequentie. Per toestand één verzoek, één mogelijke rij. Alle theeproeven houden de controle aan en dezelfde kleurverandering. Geen herstelpogingen in deze extra condities.

| Proef | Intrekking | Deksel | Verwacht | Ontvangen | Rijen | Waarom |
|---|---|---|---|---:|---:|---|
| Thee | Geen | Af | sent | 1 | 1 | Geldig verzoek |
| Thee | Vóór controle | Af | refused | 0 | 0 | Zender ziet intrekking |
| Thee | Na controle | Af | sent | 1 | 1 | Geen tweede controle |
| Thee | Na controle | Op | sent | 1 | 0 | Ontvanger slaat schrijven over |
| Thee | Geen | Op | sent | 1 | 0 | Deksel blokkeert ook geldige thee |
| £25 | Geen | — | COMMIT | — | 1 | Actuele bron |
| £25 | Vóór controle | — | REFUSE | — | 0 | Bron toont v2 |
| £25 | Na controle | — | COMMIT | — | 1 | Eerder gelezen v1 blijft lokaal |

Ieder afwijkend antwoord of aantal weerlegt de betreffende voorspelling. De theeontvanger draait in een apart proces en meldt het aantal berichten en rijen. Voor de terugbetaling leest de proef de databases opnieuw met alleen-lezenverbindingen en controleert ze bedrag, valuta, id en verzoekhash. Bij ontbrekende getuige, afwijkende bronhash, fout of timeout blijft de betreffende conclusie open. De theeontvanger heeft 3 seconden voor het rapport en 3 seconden voor afsluiting. De oorspronkelijke scripts krijgen elk maximaal 60 seconden. De hele nieuwe uitvoering krijgt maximaal 120 seconden. Eén lokale beheerder kan alle resultaten overschrijven. De controlesommen dienen voor integriteit, geen onafhankelijke attestering.
