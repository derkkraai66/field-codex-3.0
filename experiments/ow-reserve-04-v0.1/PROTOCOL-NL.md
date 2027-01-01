# Wie heeft er twee uur? · OW-RESERVE-04 v0.1

Open Workbench · wereld 901 · 1 januari 2027 · opgesteld vóór de lokale uitvoering.
Ontwerpstatus bij vastlegging `NOT_EXECUTED`. Uitspraak open. Geen externe voorregistratie.

## Vraag

Is het aantal vrije mensuren van het team voldoende om te beslissen of een nieuwe opdracht vóór 17.00 uur past, met behoud van de bestaande dienstverlening? Eén paar roosters met hetzelfde aantal vrije uren, dezelfde geslaagde dienstverlening en een verschillende uitkomst voor dezelfde opdracht weerlegt die stelling binnen dit model.

We nemen Crissy's acht en twee uur als gedachte-experiment. De vorige proef mat geen tijd. Hier krijgt een tweede collega hetzelfde rooster. Beiden hebben acht productieve uurvakken, waarvan de eerste zes vastliggen. In de laatste twee uurvakken heeft de bestaande klant E bij een defecte overdracht twee afzonderlijke controles van een uur nodig. A en B kunnen elk beide controles uitvoeren. Ze mogen tegelijk plaatsvinden als twee verschillende medewerkers ze doen. Een werkende overdracht maakt beide overbodig. De reserve is gevuld, E komt in aanmerking en wil de aankoop doen, zonder concurrent, andere zoekactie of nieuwe aanvraag. We nemen aan dat het laatste controle- of reparatieresultaat om 17.00 uur meteen voor E werkt.

## Voorspelling per rooster

Lees eerst de twee uurvakken van A, dan die van B. M is handmatig controleren, R is repareren en F is vrij. De uitkomsten voor de drie nieuwe opdrachten zijn afzonderlijke ja/nee-beslissingen. Bij elke opdracht begint de dag opnieuw. Dezelfde opdracht mag hoogstens één keer starten. Geen overwerk, verplaatste afspraken of dubbele boeking. A is als enige bevoegd voor de beoordeling, ook als B de handmatige controles doet.

| Rooster | Vakken | Vrij | E geholpen | A twee uur | Samen één uur | Eén van beiden twee uur |
|---|---|---:|---|---|---|---|
| original | MMFF | 2 | ja | nee | nee | ja |
| handover | FFMM | 2 | ja | ja | nee | ja |
| parallel | MFMF | 2 | ja | nee | ja | nee |
| staggered | MFFM | 2 | ja | nee | nee | nee |
| repaired | FFFF | 4 | ja | ja | ja | ja |
| repair_today | RRFF | 2 | ja | nee | nee | ja |
| abandoned | FFFF | 4 | nee | nee | nee | nee |

Vergelijk original met handover voor overdracht. Vergelijk parallel met staggered voor de timing van alleen B. Vergelijk repaired met abandoned voor vier ogenschijnlijk vrije uren terwijl het bewijs voor de bestaande klant verschilt. De twee reparatieroosters zijn aparte aannamen over de dag waarop de tijd wordt betaald. Een reparatie van twee uur is hier een gekozen waarde.

## Controle

Voer alle 21 combinaties eenmaal deterministisch uit, steeds met een leeg werkrooster bovenop de vaste zes uur. Beslis op basis van een inpasbaar tijdvak én de bestaande verplichting. Leg bij een ja de gebruikte vakken vast en controleer per persoon, per uur en voor E. Toets de voorspellingen met een afzonderlijke tabel zonder import van het model. Herhaal uit de verpakte versie. Een afwijkend veld weerlegt de betreffende voorspelling. Verwijder vervolgens in een kopie één uitslag, vervals een bevoegdheid en laat een boeking de klantcontrole verdringen. De controle moet elk van die drie ingrepen afkeuren.

De twee programma's en de invoer zijn lokaal wijzigbaar. De controle is geen onafhankelijke waarneming. Ontbrekend bewijs voor een echte overdracht of levering zou de uitkomst onbekend laten. Geen frequentieclaim, schatting van werkdruk of uitspraak over de bereidheid van medewerkers.
