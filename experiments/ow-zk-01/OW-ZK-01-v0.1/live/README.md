# Kan de correctie de uitvoering inhalen?

**OW-ZK-01 v0.1 · Afzonderlijke proef met echte lokale processen · Uitgevoerd**

Ja. In 20 van de 30 proeven waarin een foutieve opdracht daadwerkelijk effect kreeg, las de bron de correctie aantoonbaar eerder. In de overige 10 kwam de correctie later. Die verhouding volgt uit de gekozen opzet. Ze voorspelt geen kans voor andere netwerken.

## Kijk mee met proef 02-early

De bron stuurde eerst 17 + 8 = 26 naar de uitvoerder en daarna naar de rekenaar. Via een tussenpersoon kreeg de bron het juiste antwoord 25 terug. De tabel gebruikt de monotone klok van één Linux-host, gemeten vanaf het begin van de eerste verzending. Elk tijdvak omvat de desbetreffende aanroep.

| Gebeurtenis | Begin in ms | Einde in ms |
|---|---:|---:|
| Bron leest correctie | 6,755030 | 6,779700 |
| Uitvoerder leest doorgestuurde correctie | 11,233218 | 11,248453 |
| Uitvoerder besluit ALLOW | 104,194993 | 104,196342 |
| SQLite legt 26 vast | 104,704896 | 109,756834 |

De correctie was ten minste **97,925 ms** eerder bij de bron. Ook de uitvoerder kende de juiste uitkomst al toen hij besloot. Zijn regel in deze conditie liet de oorspronkelijke opdracht doorgaan. Een afzonderlijke leesverbinding bevestigde de opgeslagen 26.

## Alle 50 proeven

| Variant | Uitkomst per tien pogingen | Wat de uitvoerder ontving |
|---|---|---|
| early | 10 BEFORE, tienmaal 26 | 25 vóór de beslissing, correctie genegeerd |
| slow_forward | 10 BEFORE, tienmaal 26 | 25 kwam te laat door vertraagde doorzending |
| late | 10 AFTER, tienmaal 26 | De correctie bereikte de bron pas na het effect |
| protected | 10 PREVENTED, nul rijen | 25 vóór de beslissing, expliciet HOLD |
| valid | 10 NO_CORRECTION, tienmaal 25 | De juiste opdracht werd bevestigd |

In de twee BEFORE-varianten was de kleinste gemeten ondergrens respectievelijk 93,004 ms en 55,425 ms. In de AFTER-variant bedroeg de kleinste achterstand ten minste 77,740 ms. Geen meetintervallen overlapten. Bij preventie bestond er geen moment van een oorspronkelijk effect om mee te vergelijken.

## Waarom twee soorten tijd?

De vier uitvoerende processen lazen pipes op ritmes van 2, 3, 5 en 7 ms. Afwijkende weergaveklokken zijn bewust gemodelleerd via vaste verschuivingen. Wie alleen die lokale schermtijden vergelijkt, draait alle twintig BEFORE-gevallen om. De gemeenschappelijke meetklok van de host maakt de intervallen vergelijkbaar. De proef omvat geen fysieke klokdrift tussen machines. Er is evenmin sprake van een willekeurige internetverbinding of een taalmodel. De bron, rekenaar, tussenpersoon en uitvoerder zijn programma's met vaste regels.

Het vijfde proces observeert de uitkomst en plant een volgende ronde zodra alle processen klaar zijn. Tijdens de wedstrijd wacht de uitvoerder alleen op zijn eigen tijdsgrens en controleert hij de ontvangen berichten. De uitvoerder legt bij ALLOW de oorspronkelijke opdracht vast in de tabel effects, met job als unieke sleutel. Een nieuwe leesverbinding controleert eerst elke uitkomst. Daarna leest verify.py de volledige tabel nogmaals. Eén beheerder beheert alle lokale bestanden.

## Zelf controleren

Gebruik Linux en Python 3.12 met de standaardbibliotheek. Voer de opdrachten uit in de map live.

```sh
sha256sum -c protocol.sha256
python3 -I verify.py run
```

De uitvoer hoort bij de bewaarde meting in results.txt. De controle gebruikt het volledige logboek run/events.jsonl, de configuratie run/manifest.json en de database run/effects.sqlite. De marges zijn naar beneden afgerond op hele microseconden. Het controleprogramma importeert de uitvoerder niet en controleert ook de identiteit van de processen en de keten van berichten.

Een nieuwe meting schrijft naar een nog niet bestaande submap. De werkelijk gemeten tijden kunnen veranderen.

```sh
python3 -I measure.py fresh
python3 -I verify.py fresh
```
