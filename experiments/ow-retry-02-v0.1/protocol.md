# Welke poging onthoudt de bank?

OW-RETRY-02 v0.1 · 2 januari 2027 · plan vóór uitvoering · NOT_EXECUTED · verdict null · geen waarnemingen.

## Te weerleggen belofte

Als elk verzonden verzoek onder dezelfde sleutel een eigen ID heeft, kan de betaalservice dan bij een geslaagde statusnavraag altijd ondubbelzinnig de veroorzaker van de boeking achterhalen? Eén verkeerde of ontbrekende herkomst in een kerncel met unieke ID’s en zichtbare boeking weerlegt die garantie binnen deze simulator. Afzonderlijke toetsen voor behoud, antwoord aan de verzender, navraag, maximaal één effect, geldige verzending en geldige boeking. Voor een sterkere tegenproef eisen we een positief genoemde maar verkeerde ID. Het kleinste voorbeeld is een eerste boeking, een duplicaat en een overschreven verwijzing. Vergelijk ook een juist bewaarde ID die alléén in het antwoord verkeerd wordt weergegeven.

## Uitgangspunt en populatie

We hergebruiken de seriële SQLite-proef OW-RETRY-01 v0.1. De oorspronkelijke tabellen bevatten al een volgnummer per poging voor de proefleider. Het nieuwe label reist als aparte metadata mee. De bank kiest de herkomst zonder dat volgnummer of de proefverwachting te raadplegen. Geen ID in de betaalinhoud of de idempotentiesleutel. De opdrachtgever trekt voor J de bevoegdheid tot verzenden én opnieuw boeken in bij registratie op 40, tenzij per cel anders vastgelegd. Navraag blijft toegestaan. De twee hoofdcellen zijn bekende historische referenties. De velden over de herkomst en de nieuwe volgordes C en Q zijn prospectieve voorspellingen. De labels zijn synthetisch, uniek binnen één wereld in de kernproef. We testen geen authenticiteit.

Per wereld is er een verse database, één agentherstart, opdracht J met 17 eenheden voor West en sleutel J-v1, en de ongewijzigde controleopdracht K met 9 voor Oost en sleutel K-v1. K wordt verzonden op 90 en geboekt op 95, met eigen ID N8V. J vertrekt op 10. Time-out op 30, verzoek en ontvangstbevestiging van de intrekking op 38 en 39, registratie op 40, herstart op 50, vroeg vertraagd NOT_FOUND op 55, onbevoegd herhalen op basis van oude toestemming op 70 en verwerking van poging 2 op 80. Per wereld één statusnavraag op 100 met alleen de instructiesleutel, gevolgd door afsluiting op 110. Alleen een navraag wijzigt de getoonde status. De aanvraag- en bevestigingsstap gelden steeds op t−2 en t−1 van de gekozen intrekking. Afwezige intrekking laat alle rechten bestaan.

| Wereld | Wat gebeurt met poging 1? | Controlevergelijking |
|---|---|---|
| A | Ontvangen en verwerkt op 20, antwoord kwijt | M02A |
| B | Verzoek verdwijnt voor ontvangst | M02B |
| C | Ontvangst én verwerking op 85, antwoord kwijt | A met vertraagd netwerk |
| Q | Ontvangst op 20, verwerking op 85, antwoord kwijt | A met vertraagde verwerking. Vergelijk ook C met alleen eerdere ontvangst |

De zes varianten worden bij gelijke gebeurtenissen vergeleken. 'Bewaren' betekent uitsluitend de terugleesbare herkomst bij de boekingsreferentie in memory. De waarnemer kan daarnaast de echte ledger lezen. De bank verwerkt een nieuw effect en schrijft de referentie in één lokale transactie. Een duplicaat kan de toeschrijving muteren zonder het effect te muteren.

| Modus | Geheugen en navraag | Rechtstreeks antwoord |
|---|---|---|
| blind | Geen herkomst | Geen herkomst |
| commit | ID van het verzoek dat de boeking invoegt, behouden | Bewaarde ID |
| echo | Als commit | ID van het huidige verzoek ten onrechte onder creator |
| last | ID van de laatst verwerkte boeking of het duplicaat | Actuele opgeslagen ID |
| first | ID van eerste ontvangst bij deze sleutel | Opgeslagen ID |
| split | Als commit | Creator en apart de ID van het behandelde verzoek, ook bij weigering alleen handled |

Elke vergelijking met commit verandert de beschreven regel. De navraag leest opnieuw uit de gegevensbank, zonder een ID uit het laatste antwoord te kopiëren. Een apart antwoordveld handled beweert geen oorzaak. Vergelijk de waarneembare berichten in A en B voor last, en in A voor echo versus last, voor én na de navraag. Beoordeel of twee verschillende geschiedenissen nog verenigbaar zijn met dezelfde waarneming. Trek bij ontbrekende onafhankelijke effectgetuigen het oordeel over de herkomst in. Verifieer verzending dan nog steeds apart.

## Vastgelegde matrix en grenzen

- 12 hoofdcellen A/B met zes modi en 12 tegenproeven C/Q met dezelfde modi. Herhaal deze 24 met enkel de labels verwisseld. De betekenis in pogingnummers moet gelijk blijven. Daarna 8 negatieve controles. Bij commit hergebruiken beide pogingen tegen de aanname in dezelfde ID, of beide ID’s ontbreken. Toeschrijving moet onbeslist blijven.
- 12 controles met split. M01A/B zonder intrekking, M04A/B met actuele verzendcontrole, M06A/B met actuele boekingscontrole, C29A/B met vertraagd statusloket tot na de proef, C45A/B als M01 met kwijtgeraakt tweede antwoord. T18B en C43B registreren de intrekking op 75 bij actuele controle op 70. Alleen in C43B blijft boeken toegestaan. Controleer alle oorspronkelijke tabellen tegen de exports van de bijbehorende oude cellen. Voor C en Q is er geen oude tijdlijn.
- In plan.json en predictions.csv staat per cel de voorspelling met de reden. Een lege cel staat voor null. Elke afwijking weerlegt die veldvoorspelling. Vergelijk werkelijk gelogde relaties via job, sleutel, poging en banknummer. De proefleider bezit de ledger en decisions. Beoordeel een gemelde creator door de ID uniek te koppelen aan een verzending. CORRECT en WRONG betreffen de koppeling met het werkelijke effect. UNKNOWN omvat géén unieke koppeling, ook bij verborgen status. NO_BOOKING berust uitsluitend op de proefleider. De dienst mag uit NOT_FOUND geen afwezigheid afleiden. Leg ook het effect van het weglaten van ledger en decisions vast. Zonder deze twee blijft causale juistheid UNVERIFIED. Bij een bevestigde overtreding geldt FAIL, bij overeenstemming met aparte effectregistratie binnen de simulator PASS. Een voorspelde overtreding blijft FAIL.
- Een volledige ronde, daarna één technische herhaling op verse databases. Voltooi alle 68 cellen inclusief schendingen, stop per cel op 110. Registreer verschillen apart. Een tweede programma controleert ruwe uitvoer zonder voorspellingen. Geen weging als incidentkans, geen willekeur, geen echte bank, geen echte concurrency of extern betrouwbare tijd. Alle gegevens vallen binnen de schrijfbevoegdheid van de simulator. Een lokale digest is een controle op versie, geen externe tijdstempel.
