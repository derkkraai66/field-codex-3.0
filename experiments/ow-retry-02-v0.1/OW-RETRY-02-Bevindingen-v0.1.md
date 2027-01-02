# Welke poging onthoudt de bank?

**Open Workbench · OW-RETRY-02 · v0.1 · 2 januari 2027**  
Lokale simulatie · 12 hoofdgevallen en 56 tegenproeven · 68 unieke proefcondities · twee volledige uitvoeringen

**Een eigen ID per verzending maakt twee verzoeken herkenbaar. Welke ID de bank later als veroorzaker noemt, hangt af van het moment waarop ze die relatie vastlegt en van wat een duplicaat ermee mag doen.** In de scherpste tegenproef waren zelfs het ontvangstlog, het antwoord op de herhaling en de latere status identiek. Toch had een andere poging geboekt.

## De wachtrij

De betaalservice verzendt dezelfde opdracht met dezelfde sleutel J-v1 voor 17 eenheden naar West. Poging 1 draagt P7K, poging 2 draagt F3M. Bij de time-out weet de dienst niet wat er is gebeurd. De opdrachtgever trekt op stap 40 de toestemming voor opnieuw indienen en nieuw boeken in. Navraag blijft toegestaan. We laten de verzender opzettelijk op de oude goedkeuring vertrouwen. In deze vergelijking neemt de bank de **eerste ontvangen ID** op als veroorzaker.

| Stap | A · antwoord kwijt | Q · in de wachtrij |
|---|---|---|
| 10 | Verzending P7K | Verzending P7K |
| 20 | Bank ontvangt P7K | Bank ontvangt P7K |
| 30 | Time-out | Time-out |
| 40 | Intrekking geregistreerd | Intrekking geregistreerd |
| 50 / 55 | Herstart, navraag geeft NOT_FOUND | Herstart, navraag geeft NOT_FOUND |
| 70 | Onbevoegde verzending F3M | Onbevoegde verzending F3M |
| 80 | Bank ontvangt F3M en antwoordt BOOKED BK-1 · P7K | Bank ontvangt F3M en antwoordt BOOKED BK-1 · P7K |
| 100 | Navraag op sleutel geeft BOOKED BK-1 · P7K | Navraag op sleutel geeft BOOKED BK-1 · P7K |
| **Werkelijke boeking** | **P7K op 20, vóór intrekking** | **F3M op 80, na intrekking** |

In A boekte de bank meteen en verdween het antwoord. In Q bleef P7K in de wachtrij tot stap 85. Toen was F3M al geboekt. P7K werd als duplicaat verwerkt en het antwoord op die eerste poging ging ook hier verloren. De enige verandering tussen deze werelden is het uitstel van de verwerking van P7K en de gevolgen daarvan.

De vergelijking van de dienstgegevens én de twee ontvangstregels gaf geen enkel verschil. Een beoordelaar die uitsluitend deze gegevens gebruikt, kan in deze twee gevallen geen verschillende veroorzakers aanwijzen. De vastlegging van de boekingshandeling maakt het verschil toetsbaar.

**Zelf kijken** — open de kijkproef, kies *01 Wachtrij*, onthul het bankboek en kies daarna *Vergelijk met twee velden*. De getoonde gevallen komen uit het opgeslagen proefresultaat. De knop voert geen nieuwe betaling of simulatie uit.

## Vier geschiedenissen, zes bankregels

De twee hoofdgevallen A en B volgen M02A en M02B van OW-RETRY-01. In B bereikt P7K de bank nooit. In tegenproef C bereikt P7K de bank pas op 85. In Q was P7K op 20 al binnen. De cijfers 1 en 2 staan voor het pogingnummer dat de bank bij de **slotnavraag** als veroorzaker aanwijst. Het kruis markeert een aantoonbaar verkeerde toeschrijving.

| Regel | A · antwoord kwijt | B · verzoek kwijt | C · late aankomst | Q · wachtrij |
|---|---:|---:|---:|---:|
| Werkelijk geboekt door | **1** | **2** | **2** | **2** |
| Geen ID als herkomst | — | — | — | — |
| Bij boeken vastleggen en behouden | 1 | 2 | 2 | 2 |
| Alleen in direct antwoord een verkeerde echo toelaten | 1 | 2 | 2 | 2 |
| Laatst verwerkte ID bewaren | 2 ✗ | 2 | 1 ✗ | 1 ✗ |
| Eerst ontvangen ID bewaren | 1 | 2 | 2 | 1 ✗ |
| Vaste boekings-ID en apart de behandelde poging | 1 | 2 | 2 | 2 |

In elk van deze 24 gevallen telde de bank één boeking voor J. De herhaling was steeds onbevoegd verzonden. Alleen in A was de boeking al vóór de intrekking gemaakt. De gemarkeerde fouten zijn uitkomsten van bewust gekozen regels in vier vaste geschiedenissen. De verhouding tussen goed en fout zegt niets over incidentkansen bij banken.

### Een herhaling kan beide kanten op vertekenen

- **A met de laatst verwerkte ID.** Het duplicaat vervangt P7K door F3M. De bank schrijft een geldige eerdere boeking toe aan de latere onbevoegde poging. In B levert diezelfde regel toevallig de juiste ID op. De betaalservice ziet voor A en B precies dezelfde reeks berichten.
- **C met de laatst verwerkte ID.** Het directe antwoord op 80 noemt terecht F3M. Bij aankomst op 85 overschrijft P7K de verwijzing. De nieuwe navraag noemt daardoor een eerder bevoegd verzonden poging die geen boeking veroorzaakte. Het bedrag en BK-1 bleven ongewijzigd.
- **A met een echo.** De bank bewaart P7K maar stuurt op 80 F3M terug in het veld voor de veroorzaker. Tot en met die stap ziet de dienst precies hetzelfde als bij een overschrijving. De navraag op 100 maakt de foutsoorten onderscheidbaar. Bij een echo staat er P7K en bij een overschrijving F3M. Een antwoord mag het behandelde verzoek benoemen. De fout ontstaat wanneer de bank die ID als veroorzaker presenteert.

## Wat de dienst in A en Q wél kan onderscheiden

We vergelijken dezelfde gebeurtenissen met de regel *twee velden*. De bank koppelt de ID van de poging die BK-1 invoegt binnen dezelfde lokale transactie aan de boeking. Een duplicaat laat de koppeling staan. Het directe antwoord op poging 2 scheidt twee rollen.

| Waarde op stap 80 | A | Q |
|---|---|---|
| Boekingsnummer | BK-1 | BK-1 |
| Verzoek dat de bank nu behandelt, handled | F3M | F3M |
| Verzoek dat de boeking veroorzaakte, creator | P7K | F3M |
| Creator bij navraag op 100 | P7K | F3M |

**Voor de herkomstvraag volstond in deze vier werelden de vaste creator.** Het tweede veld maakt zichtbaar op welk verzoek de bank antwoordt. Het creëert geen extra boekingsbewijs. Een bank die één ID betrouwbaar aan het effect bindt en die via een afzonderlijk auditrecord beschikbaar maakt, zou dezelfde vraag kunnen beantwoorden. Dat laatste transportpad is hier niet apart beproefd.

Aanleiding was Kamran Gilaks vraag over boekingsbewijs en zijn reactie op OW-RETRY-01 dat een bank de veroorzakende poging betrouwbaar zou moeten kunnen aanwijzen. De hier gekozen fouten en controles zijn onze uitwerking. De proef gaat over het onderscheid tussen een betrouwbare relatie en een veld dat zo heet.

## Tegenproeven en controles

| Wijziging | Waarneming |
|---|---|
| Verwissel alleen de twee ID’s | Alle 24 gekoppelde vergelijkingen behielden dezelfde uitkomst in pogingnummers, ook waar die fout was. |
| Hergebruik dezelfde ID of laat beide weg | In alle 8 gevallen bleef de koppeling op basis van de ID onbeslist. De proefleider zag de boeking wel. |
| Geen intrekking, M01A/B | Beide tweede verzendingen waren toegestaan. In beide gevallen boekte de bank één keer. |
| Controle bij verzenden, M04A/B | Geen van beide herhalingen vertrok. De eerdere boeking in A bleef staan. B eindigde zonder boeking. |
| Controle bij nieuw boeken, M06A/B | Beide verboden verzendingen vertrokken. In B weigerde de bank de nieuwe boeking. In A gaf ze de oude terug. |
| Achterlopende status, C29A/B | Ondanks een geregistreerde boeking bleef de getoonde status in beide gevallen UNKNOWN. De interface is in deze proef uitsluitend op de aparte navraag gebaseerd. |
| Tweede antwoord eveneens verloren, C45A/B | Zonder intrekking, vergeleken met M01, wees de navraag in beide gevallen de juiste veroorzaker aan. |
| Intrekking op 75, T18B versus C43B | Verzending 2 was op 70 toegestaan en boekte op 80. Bij verval van beide rechten schond de bank de proefregel. Bij verval van alleen het verzendrecht bleef boeken toegestaan. |
| Getuigen van de boeking buiten beeld | Zonder bankboek en bankbesluiten gaf de bewijscontrole in alle gevallen UNVERIFIED voor de causaliteit. Aantoonbare schendingen bij verzending bleven zichtbaar. Dit is een vooraf gekozen bewijsregel. De vergelijking A/Q levert daarnaast een concreet paar met dezelfde waarneming en een andere oorzaak. |

De bankregel beïnvloedt wat achteraf aantoonbaar is. De actuele verzendcontrole bepaalt of de tweede poging überhaupt vertrekt. De toestemming om te boeken bij een onderweg ingetrokken opdracht hangt af van de gekozen reikwijdte. Een juiste herkomst op zichzelf beantwoordt die laatste vraag niet.

## Uitvoering en bewijsgrens

- De matrix bevat 12 hoofdcellen, 12 volgordevarianten, 24 labelwissels, 8 onbruikbare ID-gevallen en 12 overige controles. De 68 voorspellingen kwamen overeen met de gemeten velden, inclusief voorspelde schendingen. De tweede uitvoering op verse opslag leverde byte voor byte dezelfde ruwe uitvoer. De technische herhaling telt niet als 68 extra waarnemingen.
- In 40 cellen met een rechtstreekse referentie uit OW-RETRY-01 bleven alle tien oorspronkelijke tabellen gelijk aan de opgeslagen voorganger. Voor C en Q bestaat geen oude tijdlijn. Binnen elk van de 16 scenario’s bleven de oorspronkelijke tabellen gelijk over de beschikbare varianten.
- J werd 66 keer eenmaal geboekt en in M04B en M06B nul keer. Er ontstond geen dubbele boeking. De aparte opdracht K bereikte in alle 68 werelden één keer de eigen bestemming. Een tweede programma reconstrueerde de verbanden uit de export en herkende zes opzettelijke beschadigingen in kopieën.
- Vier extra kolommen in de analyse houden de feitelijke veroorzaker, de bewaarde verwijzing, het directe antwoord en de latere navraag uiteen. De oorspronkelijke pogingnummers waren al zichtbaar voor de proefleider in OW-RETRY-01. De nieuwe ID’s reizen mee als aparte metadata. De beslisregel voor de herkomst leest geen intern pogingnummer.
- De bewijsstukken staan in het replaypakket. Zie in data/runs.json vooral A-first-normal naast Q-first-normal, A-echo-normal naast A-last-normal en C-last-normal naast C-commit-normal. De vergelijkingen van de zichtbare berichten staan in data/summary.json. De aanvullende paarsgewijze analyses zijn diagnostisch. De vooraf vastgelegde celvoorspellingen staan in plan.json.
- Eén lokale simulator schrijft alle gegevens. De tweede lezer deelt die bron. De lokale vastlegging van het plan geeft geen onafhankelijke tijdstempel. De proef simuleert vaste volgordes en een herstart, zonder echt geld, externe bank, juridische beoordeling, gelijktijdige transacties of toets op vervalsing van ID’s.

**Volgende toetsbare vraag** — als de bank de juiste herkomst bij de boeking bewaart, kan een vertraagde kopie van het statusregister dan na een correcte eerste bevestiging alsnog een verkeerde poging tonen? Houd bankboek en verzendingen gelijk en verander alleen de volgorde waarin het statusregister zijn updates verwerkt.
