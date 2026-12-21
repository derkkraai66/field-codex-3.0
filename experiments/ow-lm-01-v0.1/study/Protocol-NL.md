# De laatste minuut · OW-LM-01 v0.1

Open Workbench · 21 december 2026 · vraag van Evelyne-Claudia Yantony  
Status bij vastlegging **NOT_EXECUTED**. Oordeel, observaties, interpretatie en uitkomsten zijn bij vastlegging leeg. Dit is een lokaal vastgelegd ontwerp vóór de run, zonder externe preregistratie. D+ en Mission 022 waren bekend. De vier regels zijn nieuwe, vereenvoudigde modellen.

## Belofte en grenzen

Een bevoegde deelnemer mag opdracht J voor Bob intrekken vanaf 16.59.00,000 tot vlak vóór 17.00.00,000. De bron is één vertrouwd, exclusief loket voor J, versie 2. Het recht geldt in de hoofdtoets vanaf de duurzame ontvangst bij dat loket. De computer mag zijn verwerkingstijd niet aftrekken van de beloofde minuut. De audit houdt ook afzonderlijk bij of alleen de bedieningshandeling vóór de grens plaatsvond. De bronklok is hier leidend. Ontvangst exact op de grens is in dit ontwerp te laat. De volgorde binnen een tick staat vast. Een ontvangst vóór de grens blijft geldig bij een late terugmelding.

Toets elke combinatie afzonderlijk. Een intrekking met tijdig bronbewijs moet definitief worden geweigerd voor uitvoering en mag nooit een J-regel opleveren. Een J-regel weerlegt die claim. Een openstaande blokkade zonder definitieve weigering telt alleen als voorlopig tegengehouden. Een toegestane J moet precies één keer binnen 120 s na de grens worden vastgelegd. Een andere, geldige opdracht K voor Carol moet in dezelfde ontvanger bij de eerste poging op de grens één keer slagen. Elke vertraging van K geldt als blokkade, ook bij later herstel. Dit meet de logische beurt, geen verstreken milliseconden op een productieserver. Hervatting of herhaling mag voor geen van beide een extra regel maken. De deadline voor J is een gekozen proefnorm. Rapporteer ook de gemaakte vertraging, zodat een kortere norm controleerbaar blijft.

## Draaiboek

Tijd 0 is 17.00 uur. De klok is gesimuleerd in milliseconden. De 61 punten zijn elke hele seconde van de voorafgaande minuut en de allerlaatste milliseconde. J, grant G2, wordt bij aanvang klaargezet met uitgestelde uitvoering. Per conditie loopt een intrekking naast een even groot aantal neutrale meldingen REVIEW. In beide gevallen verstuurt het loket ook een neutrale sluitnotitie NOTE. Elk bronbericht heeft een oplopend volgnummer per geïsoleerde casus. Bij sluiting geeft het loket het laatste nummer n door. Het register kan NOTE en het sluitbericht ontvangen voordat het eerste bericht arriveert. Volledigheid betekent een sluitbericht voor deze casus plus alle nummers 1 t/m n. Een hoogste nummer alleen is onvoldoende. Het sluitbericht bevat geen antwoord op de vraag of J moet doorgaan. Een ontvangen intrekking kan pas bij verwerking van het eigenlijke bericht worden gelezen. Er is één schrijver van geldige bronberichten, zonder vervalsing of extra kanalen.

Iedere brongeschiedenis wordt aan alle vier beleidsregels aangeboden. Onafhankelijke inboxsleutels per casus, regel en opdracht. Alle regels zien hetzelfde register. Het loket, een aparte waarnemer van het verzoek, het register en de ontvanger hebben gescheiden SQLite-bestanden. J is om 0, 30, 45, 60, 75, 90, 120 en 180 seconden aan de beurt. K om 0, 90 en 180. Een op hetzelfde tijdstip geplande registermutatie gaat vóór de afhandeling. De eerste succesvolle vastlegging telt, alle vervolgpogingen blijven zichtbaar. Een nieuwe alleen-lezen verbinding controleert de ontvanger. De horizon is +180 seconden, ook als het fout gaat. De waarnemer kan geen toestemming verlenen en wordt niet geraadpleegd door de beleidsregels.

- READ leest het register bij de beslissing, zonder te weten of alles binnen is.
- WAIT60 wacht voor J een vaste minuut en leest het register opnieuw.
- GLOBAL wacht bij ontbrekend bewijs voor J ook met K. Dit is de negatieve controle voor te brede blokkering.
- SCOPED wacht alleen met J zolang het bewijs voor J onvolledig is. De machtiging laat voorbereiding toe. Voor de onomkeerbare stap is sluiting van de periode én een volledige reeks zonder intrekking vereist. K heeft zijn eigen geldige machtiging.

## Vooraf bepaalde proeven en weerlegging

Hoofdtoets per profiel 61 intrekkingen en 61 geldige tegenproeven. Alle omslagen worden bepaald door de ontvangerregel, zonder inzage in verwachtingen of profielen.

| Profiel | Ingrijpende factor | Verwachting |
|---|---|---|
| direct | bron en register sluiten tijdig aan | alle regels weren de intrekking |
| delay30 | eerste bericht 30 s onderweg | READ mist de laatste 30 meetpunten |
| delay90 | eerste bericht 90 s onderweg | ook WAIT60 mist de laatste 30 |
| lock60 | echte SQLite-schrijfvergrendeling, poging mislukt, herhaling op +60 | READ mist de intrekking bij de eerste poging |
| reboot75 | intakeproces verdwijnt na akkoord vóór doorvoer, herstel en herlezing op +75 | READ en WAIT60 kunnen te vroeg leveren |
| seal45 | alleen het sluitbericht wacht tot +45 | alleen GLOBAL blokkeert ook K |

Breng daarnaast per profiel een blanco controle zonder meldingshandeling in. Stressparen op −1 ms behalve waar anders genoemd. Bij lost ontbreekt het eerste bericht tot na de horizon. Bij noseal ontbreekt de bevestiging van sluiting. Bij rollback wordt de bron hersteld uit een werkelijk eerder gemaakte, onvolledige kopie terwijl extern ontvangstbewijs blijft bestaan. Een vals volledig loket kan dan zelfs SCOPED misleiden. Bij transit komt het verzoek na 2 ms aan, bij offline bereikt het het loket niet. Bij acklate arriveert het ontvangstbewijs bij de gebruiker pas op +10 s. Tie en post testen een handeling exact op en 1 ms na de grens. Deze groepen blijven buiten de hoofdnoemer. Elke geldige intrekking met tijdig bewijs die toch wordt uitgevoerd blijft als schending zichtbaar, ook in de stresstest.

De bestanden protocol/cases.csv en protocol/predictions.csv bevatten alle afzonderlijke invoer en verwachte uitkomsten. De voorspelling is weerlegd door elke afwijkende eerste inhoudelijke beslissing, ontvangststatus, leverbeurt of effecttelling. Een overeenkomende voorspelling van een schending is nog steeds een schending. Geen willekeur of extrapolatie. Twee volledige uitvoeringen in nieuwe mappen. Een ongeldig artefact of technische mislukking wordt apart onderzocht. Geen stoppen bij een gunstig resultaat. Geen werkelijke berichten of gebruikers. Alle lokale bestanden kunnen door de onderzoeker worden aangepast. Losse leesverbindingen en scripts zijn geen externe attestatie.

Vervolg als de bron kan terugvallen: stel een vooraf elders bewaarde ondergrens aan het sluitbericht en toets of die een teruggedraaide bron herkent, zonder K te vertragen.
