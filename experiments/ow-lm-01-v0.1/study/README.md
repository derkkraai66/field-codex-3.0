# De laatste minuut · OW-LM-01 v0.1

Derk Kraai & Astra (ChatGPT) · Open Workbench · 21 december 2026  
Uitgevoerd. Beide proeven zijn twee keer lokaal gedraaid. Dit is de openbare GitHub-uitgave. Deze bundel bevat synthetische gegevens.

Open **OW-LM-01-v0.1.html** in een gewone browser. Het bestand werkt offline. De keuzelijst toont de 754 opgeslagen invoersituaties, inclusief de blanco controles. De eerste uitvoering levert de gegevens. De herhaling dient ter controle.

## Uitkomst en afbakening

De vraag van Evelyne-Claudia Yantony was hoe de mogelijkheid tot latere correctie al bij het verlenen van toestemming een voorwaarde kan zijn. In dit model mag men een levering voorbereiden. De regel SCOPED laat de onomkeerbare stap voor die opdracht pas toe als het loket de periode heeft afgesloten, elke melding aanwezig is en er geen geldige intrekking is. K beschikt over een eigen geldige machtiging.

Per ronde telde de hoofdproef 6 profielen × 61 momenten × 2 soorten meldingen. Bij 366 tijdige intrekkingen leverde READ nog 213 keer, WAIT60 91 keer, GLOBAL en SCOPED geen enkele keer. GLOBAL vertraagde K in 548 van de 732 gevallen. SCOPED hield alle 366 intrekkingen definitief tegen, leverde K 732 keer meteen en leverde elke geldige J eenmalig binnen 90 s. Hiervan gingen 92 direct door en 274 later. De vooraf gekozen norm was 120 s. Dit zijn deterministische uitkomsten op een gekozen rooster. De aantallen geven geen risico in de praktijk.

Afzonderlijk zijn 6 blanco controles en 16 grensgevallen uitgevoerd. In L0739 tot en met L0742 blijft SCOPED op HOLD tot en met +180 s. Twee geldige controles missen hun deadline. In L0743 vervangt een sluitnotitie de eerder bevestigde intrekking op nummer 1 na herstel van een oude kopie. Alle regels leveren J. Vergelijk met L0733 via contrast.json. Ook een vroege klik die geen tijdig ontvangen verzoek oplevert is onbeschermd. Een late terugmelding bij een tijdige ontvangst is wel gedekt.

Vervolg B is verkennend en na de eerste uitkomst ontworpen. Met een apart bewaarde inhoud hield CONTENT de intrekking tegen bij herstel van alleen de eerste registratie, ook bij toegang tot de tweede op +75 s. COUNT miste die intrekkingen. Bij twee teruggezette administraties faalden beide regels (B11). Bij onbereikbaarheid bleef ook een geldige J wachten (B08). K ging voor beide regels 12 van de 12 keer direct door.

## Controle

Gebruik Python 3.12 met SQLite, zonder extra pakketten, bij voorkeur Linux. Werk vanuit de uitgepakte map. Een controle schrijft alleen naar een tijdelijke map en draait de proef zelf niet opnieuw.

```sh
python3 -B validate.py
```

De controle vergelijkt SHA-256, herleest beide uitvoeringen, reconstrueert de beslissingen, vergelijkt de ontvanger met de teruglezingen en toetst de voorspellingen. Voorspelde schendingen blijven schendingen. De lokale vastlegging en controle zijn geen externe attestatie.

## Zelf herhalen

Kies nieuwe, nog niet bestaande uitvoermappen. run.py sluit doelbewust één eigen kindproces af met code 73 en zet uitsluitend eigen testdatabases in de nieuwe map terug. Een onverwachte afsluitcode of onvolledige herlezing stopt de proef.

```sh
python3 -B run.py fresh
python3 -B verify_db.py fresh > fresh-check.json
python3 -B audit.py fresh fresh-analysis
python3 -B contrast.py fresh > fresh-contrast.json
python3 -B repair/run_repair.py fresh-b
python3 -B repair/check_repair.py fresh-b > fresh-b.csv
```

Vergelijk fresh-analysis/observations.csv met analysis/observations.csv en fresh-b.csv met repair/check.csv. De versies, looptijden en opslagbytes kunnen per computer verschillen. De hoofdproef gebruikt de reeds aanwezige protocol/cases.csv. Het losse plan.py genereert een nieuw protocol in een lege werkmap. report.py bouwt de lezer opnieuw vanuit de meegeleverde data en reader.template.

## Wegwijzer

- Protocol-NL.md en plan.sha256 bevatten de ongewijzigde stand vooraf. NOT_EXECUTED is de status op het moment van vastleggen. protocol/ bevat tijdstip, invoer en 3.016 voorspellingen. Het programma leest de voorspellingen uitsluitend voor integriteitscontrole. De beslisregels krijgen geen voorspelde uitkomsten.
- results/ en repeat/ bevatten het intakebestand, de waarnemer, de twee bronkopieën, het register, de ontvanger, de invoer, de verse teruglezingen, herstelgegevens en metadata. Beide uitvoeringen zijn bytegelijk afgezien van run.json. Tijdelijke SQLite-hulpbestanden zijn weggelaten na sluiting.
- analysis/observations.csv geeft de gemeten uitkomsten per casus en regel. Alle tijden zijn milliseconden ten opzichte van 17.00 uur. Lege tijdvelden betekenen geen waarneming. Bij NONE is press_ms een invoerplaatsaanduiding, er is geen klik. stop=HOLD is onbeslist. NA betekent buiten die maat. analysis/audit.json bevat de hoofdtellingen. check.json en repeat-check.json scoren de hoofdgroep met een tweede lezer. audit.py beoordeelt ook de herstel- en grensgevallen tegen de afzonderlijk opgeslagen ontvangstgegevens.
- repair/ bevat Design.md, een lokaal vastgelegde voorspelling, code, twee reeksen met elk 12 invoersituaties en twee CSV-controles. In geval van verlies van één registratie mag een tijdige, geldige intrekking in de andere zelfstandig gelden. De beslisregel raadpleegt de waarnemer nooit.
- L0365 en L0366 vormen een paar bij 90 s vertraging. L0609 en L0610 vormen het paar bij herstart. L0745 en L0747 tonen het verschil tussen bediening en ontvangst. L0749 toont een late bevestiging.

## Grenzen

Eén vertrouwd loket, een gesimuleerde klok en reeds vaststaande bevoegdheden. Geen validatie van de identiteit van mensen. In de hoofdproef is de versie impliciet per casus. Bij gelijke tijd gaat een registermutatie voor. Lees- en schrijfstappen zijn serieel gepland. Het effect is een duurzame SQLite-rij. Er is geen echte netwerklevering of tijdmeting van gelijktijdige belasting. Per ronde is er één echte procesuitval met 122 meldingen. K heeft geen nieuwe inschrijving in het getroffen register nodig. De dubbele registratie van B gebruikt twee bestanden op één machine en test geen uitval tussen beide schrijfacties. Er is geen garantie voor ieder mogelijk tijdstip, herstelmechanisme of ander systeem.

Een volgende toets zou de intake tussen de twee schrijfacties afbreken en K zelf een nieuwe registratie laten vereisen. Dan worden ook de afhankelijkheid van het loket vóór de ontvangstbevestiging en de gevolgen voor ander werk onder gedeelde belasting zichtbaar.
