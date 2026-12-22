# OW-ZK-01 v0.1 • Fysieke procesproef

**Vastgelegd voor de meting** · NOT_EXECUTED · oordeel null. Lokale voorspelling zonder externe tijdstempel.

Een bron verstuurt dezelfde beslissing eerst naar de uitvoerder en daarna naar een rekenaar. De rekenaar herberekent 17 + 8. Een tussenpersoon stuurt het antwoord terug naar de bron. De bron leest en valideert het, en geeft het antwoord vervolgens door aan de uitvoerder. Vier onafhankelijke Linux-processen lezen elk op hun eigen ritme uit lokale pipes. Ze delen geen beslissingsbarrière. Een vijfde proces organiseert alleen het begin en einde van elke proef en leest de database op een nieuwe verbinding. We gebruiken één host met één monotone meetklok als externe referentie. De getoonde agentklokken krijgen bewust afwijkende offsets. Hun waarden zijn ongeschikt voor de volgordebepaling. De actieve ritmeverschillen komen van de pollingintervallen en de verwerkingstijden.

## Vooraf vastgelegde condities

Tien rondes van vijf condities in vaste, geschudde volgorde met seed 1738. Elke rij begint met de oorspronkelijke opdracht 26, behalve de laatste met 25. Tijden in ms zijn geplande vertragingen, geen deadlines voor succes.

| Conditie | Rekenen | Uitvoering na ontvangst | Terugsturen vanaf bron | Regel uitvoerder | Verwachting |
|---|---:|---:|---:|---|---|
| early | 3 | 100 | 0 | oorspronkelijke opdracht uitvoeren | bron eerder, 26 opgeslagen |
| late | 100 | 5 | 0 | oorspronkelijke opdracht uitvoeren | effect eerder, 26 opgeslagen |
| protected | 3 | 100 | 0 | stop bij ontvangen correctie | 26 expliciet geblokkeerd, geen effect |
| slow_forward | 3 | 60 | 100 | stop bij ontvangen correctie | bron eerder, 26 opgeslagen vóór doorwerking |
| valid | 3 | 100 | 0 | stop bij ontvangen correctie | 25 opgeslagen, geen correctie |

De uitvoerder kijkt op zijn eigen ritme en nog eenmaal direct voor het besluit of de correctie beschikbaar is. Daarna staat het besluit in deze proef vast. Een late correctie wordt nog ontvangen en gelogd. Geen externe effecten. Bron, rekenaar, tussenpersoon en uitvoerder pollen om de 2, 3, 5 en 7 ms. De onderlinge verschillen en contextwisselingen mogen de voorspelling doorbreken.

## Meting

Terugkomst is het lezen van de correctie door de bron, begrensd door twee metingen rond recv. Het effect is de eerste duurzame SQLite-commit van de oorspronkelijke opdracht, begrensd rond commit en bevestigd via een aparte leesverbinding. Alleen strikt gescheiden intervallen krijgen BEFORE of AFTER. Bij overlap geldt UNKNOWN. Een expliciete weigering zonder effect krijgt PREVENTED. De geldige controle krijgt NO_CORRECTION. PREVENTED telt nooit als een gemeten snelle terugkeer ten opzichte van een bestaand effect.

Eén goed gedocumenteerde BEFORE met foute opdracht is een bestaansvoorbeeld. Een AFTER weerlegt de sterkere stelling dat een correctie altijd eerder is. Wij behouden alle uitkomsten. Een afwijking blijft staan. Een ontbrekende essentiële getuige of uitval van een proces is geen succes. Bij 10 s zonder procesantwoord breekt de serie af. Het resultaat zegt niets over ongecontroleerde hardwareklokken, openbare netwerken, werkelijke incidentkansen of menselijke reacties.
