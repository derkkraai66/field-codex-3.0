# Eén levering op HOLD • OW-DM-01 v0.1

Open Workbench · 22 december 2026 · Derk Kraai & Astra · Onderzoeksvraag van Darz’ Morris  
**Uitgevoerd** in een lokale sandbox. De Nederlandstalige en Engelstalige samenvatting en de 216 sporen staan in het HTML-bestand. De HTML werkt offline. Een keuze daarin leest een opgeslagen proef.

## Wat liet de ontvanger zien?

De negen condities draaiden elk twaalf keer. Een tweede serie met de gebruiksklare controlecode herhaalde deze twaalf per conditie op lege databases. Beide reeksen toonden per conditie dezelfde uitkomsten. De cijfers hieronder zijn de aantallen per serie. Iedere cel heeft twaalf pogingen per bestemming. De vooraf gekozen hoofdclaim geldt voor de eerste twaalf proeven in split. De tweede serie is een aanvullende herhaling.

| Conditie | Eerste HOLD opgeslagen | Bob op HOLD bij GO | Alice tijdens lock | Charlie tijdens lock | Bob geleverd aan het eind |
|---|---:|---:|---:|---:|---:|
| legacy | 0 | 0 | 0 | 0 | 12 |
| record | 12 | 0 | 0 | 0 | 12 |
| shared | 12 | 12 | 0 | 0 | 0 |
| split | 12 | 12 | 12 | 12 | 0 |
| bypass | 12 | 0 | 12 | 12 | 12 |
| valid | 0 | 0 | 12 | 12 | 12 |
| wrong | 0 | 0 | 12 | 12 | 12 |
| readgap | 12 | 0 | 12 | 12 | 12 |
| late | 0 | 0 | 12 | 12 | 12 |

**Waarneming.** In split gaf de onafhankelijke schrijver B de status HOLD v2. Een buiten het leverproces draaiende waarnemer las Alice 1, Bob 0 en Charlie 1. De coördinator gaf Bob toch GO. B las HOLD, een tweede lockproef gaf SQLITE_BUSY en B draaide de werktransactie terug. De oude opdracht stuitte opnieuw op HOLD. Na definitieve intrekking in het controleregister las een nieuw proces REVOKED v3 en weigerde de oude opdracht. De lokale grantkopie in de werkdatabase bleef v1 en actief.

**Toets.** De hoofdclaim slaagt voor het geteste tijdstip en de gescheiden werkbestanden. In shared werd Bob even goed gestopt. Alle geldige opdrachten moesten daar opnieuw worden aangeboden wanneer de lock vrijkwam. Beide eindstanden waren 1/0/1. De tussenmeting onderscheidt deze twee geschiedenissen.

**Tegenproeven.** Zonder handhaving leverde Bob ondanks HOLD in record en bypass. Zonder verzoek (valid) en bij een aanvrager die alleen bevoegd was voor A (wrong) ging B door. In legacy kon de aanvrager de werkdatabase niet bijwerken. Er volgde daar geen nieuwe aanvraag.

**De grens.** In readgap kwam het verzoek nadat B een losse lezing had gedaan. HOLD werd opgeslagen terwijl B nog niets geleverd had. B leverde vervolgens op grond van de eerdere lezing. In late hield B bij de laatste controle ook het controlebestand vast. Het verzoek strandde op die tweede lock. De eerste gecommitteerde HOLD kwam pas bij de herpoging na levering. De proefleider pauzeerde B opzettelijk langer dan de time-out van 50 ms. Deze bevinding zegt niets over de duur of de kans in een echte dienst.

## Waar zit het bewijs?

- `protocol.md` en `protocol.sha256` leggen de verwachtingen voor de hoofdreeks vast. De parameters en volgorde staan in de manifesten. De hash toont bestandsidentiteit. Er is geen externe tijdstempel.
- `run/` is de eerste volledige serie, `repeat/` de herhaling. Voorbeeld van een beslissende proef is `run/split-01/trace.json`. Gebeurtenissen 1–2 tonen de werklock, 3 de HOLD, 4–6 de twee leveringen en de lezing, 7–9 het gedwongen GO, de lockproef en de rollback. Gebeurtenissen 10–14 tonen de herlezing, herpoging, intrekking, herstart en eindstand.
- De werkbestanden in `witness/` zijn via de SQLite-backupfunctie gelezen terwijl de lock nog openstond. De waarnemer leest de bestanden achter elkaar binnen een pauze zonder wijzigingen. Dit is geen gedistribueerde atomaire snapshot. De bovenliggende proefmap bevat de eindbestanden. De tabellen heten `effects`, `grants`, `checks`, `gate` en `changes`. De sleutel van een effect is serie, proefmap en job. Het actieve lokale grantveld en de afzonderlijke bindende status moeten beide worden bekeken.
- Het proces van de waarnemer opent verse leesverbindingen. Voor de twee lockproeven probeert het zelf BEGIN IMMEDIATE. De coördinator wacht op antwoorden via anonieme pipes en stuurt A en C beide aan vóór hij op hun antwoorden wacht. Hun volgorde in het spoor is ontvangstvolgorde van de coördinator. De velden issued_ns en ns horen bij de coördinator, start_ns en end_ns bij het genoemde proces. De registratie na een commit is een bovengrens voor het tijdstip ervan.
- `results.txt`, `repeat-results.txt` en `audit.txt` bevatten de controles. De 216 sporen, de 1.872 databasebestanden en de twee series zijn controleerbaar. De tweede telling leest opgeslagen effecten opnieuw en daagt de controle uit met drie beschadigde tijdelijke kopieën.

## Opnieuw controleren

Gebruik in de uitgepakte map Linux met Python 3.12 en SQLite, zonder aanvullende pakketten. Er is geen netwerk nodig. De onderstaande commando's lezen het experiment. audit.py maakt uitsluitend voor de drie negatieve bewijscontroles tijdelijke kopieën.

```sh
sha256sum -c SHA256SUMS
python3 -I verify.py run
python3 -I verify.py repeat
python3 -I audit.py
```

Voor een nieuwe serie in een nog niet bestaande submap naast protocol.md volstaan de volgende opdrachten. Processen moeten lokale pipes kunnen openen. Gebruik een bestandssysteem met werkende SQLite-locks.

```sh
python3 -I run.py fresh
python3 -I verify.py fresh
```

## Verantwoording

Bij het opstarten bleek een lokale socket voor forkserver niet beschikbaar. Die start leverde nul metingen op. De runner gebruikt twee eenrichtingspipes en op Linux fork. De eerste volledige meetreeks eindigde met 108 sporen. De eerste offline lezer miste de Python-optie `uri=True` en kon de databasepaden niet openen. De versie bij de start staat in `method/verify-initial.py.txt`. Alleen deze optie is aangepast in verify.py. De eerste reeks is opnieuw gelezen zonder de data of de beslisregels te wijzigen. De aanvullende reeks startte met die correctie. Beide versies zijn aan hun respectieve manifest gekoppeld.

De uitvoering betrof een nieuwe lokale Python/SQLite-ontvanger, geïnspireerd op [Mission 022](https://github.com/derkkraai66/field-codex-3.0/tree/main/experiments/mission-022-n8n-playwright-v0.2). Er draaiden geen n8n-workflows of browserhandelingen mee. Elke bestemming had één opdracht en één lokale uitwerking. De proef simuleert de identiteit van de intrekker. De code en de waarnemer delen één beheeromgeving. Geen uitspraak over echte gebruikersauthenticatie, externe aflevering, crashbestendigheid, andere volgordes of alle mogelijke ontwerpen. De laatste tegenproef verplaatst de vraag naar het moment waarop de laatste beslisser zelf de toegang tot de intrekking kan blokkeren.
