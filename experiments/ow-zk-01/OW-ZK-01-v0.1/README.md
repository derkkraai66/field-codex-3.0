# De correctie die haar besluit inhaalde

**OW-ZK-01 v0.1 · Open Workbench · Derk Kraai & Astra · 22 december 2026**  
Uitgevoerd en gecontroleerd. De twee proeven hebben afzonderlijke protocollen, eenheden en uitkomsten. De tijdstippen van de zwerm zijn modeleenheden. De procesproef gebruikt gemeten intervallen in milliseconden op één Linux-computer.

## Antwoord

Ja. In 325 van 512 gemodelleerde zwermen had de bron de correctie al verwerkt vóór de oorspronkelijke opdracht effect kreeg in de vergelijkingsproef. In 11 gevallen viel de verwerking samen met dit effect en in 176 kwam zij later. In de afzonderlijke procesproef lazen we 20 strikt eerdere en 10 strikt latere correcties bij werkelijk opgeslagen onjuiste opdrachten.

### Wat kwam op tijd?

| Vraag, hoofdconditie met 4 lokale wachttikken | Aantal van 512 |
|---|---:|
| Lag een correctie al in de inbox van de bron? | 350 |
| Had de bron die correctie al verwerkt? | 325 |
| Voorkwam een door de bron verstuurde HOLD de verkeerde registratie? | 101 |
| Voorkwam een lokaal bevoegde uitvoerder de verkeerde registratie? | 297 |
| Werd een juiste opdracht in de controle correct geregistreerd? | 512 |

De laatste drie regels zijn afzonderlijke uitvoeringsregels voor dezelfde netwerken. Een pauze schrijft geen verbeterde waarde. Het oorspronkelijke effect is dan afwezig. Daarom vergelijken we S altijd met het opgeslagen effect E in de gematchte observatie. Een eerder tijdstip kan op zichzelf geen causale invloed aantonen.

**Bron weet het, maar kan te laat zijn.** Bij 224 van de 325 vroege verwerkingen kon de bron de fout niet meer voorkomen. De uitvoerder verwerkte de HOLD 65 keer op hetzelfde tijdstip als de uitvoering en 159 keer daarna. De voorrangsregel voor een gelijk tijdstip stond vooraf vast.

**Zwerm 243.** In de hoofdconditie kwam de correctie van agent 1 op tijdstip 14 binnen bij de bron, die haar op 16 verwerkte. Elf andere agents hadden het oorspronkelijke besluit op dat moment nog niet ontvangen. De uitvoerder kreeg de 26 op 20 en las die op 21. Agent 18 berekende zelf de 25. De uitvoerder verwerkte die correctie op 25. Het oorspronkelijke effect viel op 29. De HOLD van de bron werd pas op 37 verwerkt. Met lokale bevoegdheid bleef de verkeerde registratie uit. De correcties die als eerste bij bron en uitvoerder aankwamen, kwamen dus van verschillende controleurs.

**Zwerm 039.** Hier kende de uitvoerder de correctie op 32 en kon lokaal pauzeren. De vergelijking schreef op 36. Pas op 44 had de bron zelf de correctie verwerkt. In 33 netwerken was er zo'n lokale pauze terwijl de bron pas na het vergelijkingsmoment van de fout wist.

**Aanvullende analyse.** De voorbeelden en de tellingen hieronder zijn na afloop gekozen. In 154 netwerken had minstens één andere agent het oorspronkelijke voorstel bij S nog niet ontvangen. In 43 gevallen was de uitvoerder zo'n agent. In 19 van die 43 leidde de regel die alleen de bron laat ingrijpen alsnog tot de onjuiste registratie. In 89 netwerken wisselde eerder met later of andersom bij verandering van het ritme. Die vergelijking verandert meerdere lokale verwerkingsduren tegelijk. Bij blind vergelijken van de opzettelijk verschoven lokale tellers werd de strikte volgorde in 243 netwerken omgedraaid. De tellers hebben geen gezamenlijke oorsprong of eenheid.

### Waarom lokaal pauzeren hier een voordeel heeft

Ieder correctiebericht reist over dezelfde vaste verbindingen met dezelfde regels als een HOLD. Er is geen congestie. Als de bron een correctie doorgeeft, kan de route vanaf de bron dus ook voor die correctie zelf worden gebruikt. De eerste correctie bij de uitvoerder kan in dit model hooguit even laat komen als het bronbevel. Het voordeel van de lokale variant volgt mede uit die aanname. Een sneller apart stopkanaal of extra lokale verificatietijd kan andere verhoudingen opleveren. Lokale bevoegdheid veronderstelt hier vertrouwde gegevens en een ondubbelzinnige som. Onbetrouwbare melders en misbruik van HOLD zijn niet getest.

## Controle en bestanden

Open het HTML-bestand offline met JavaScript. Alle 512 netwerken, de twee ritmes en de vier wachttijden zijn selecteerbaar. De verbindingslijn toont één eerste route per gekozen bericht. Een grijze agent kan de 26 al in zijn inbox hebben. Pas bij lezing kleurt hij. De opslaguitkomsten per variant komen uit de gemeten tabel. De weergave leest opgeslagen proeven.

- `protocol.md` en `live/protocol.md` bevatten de twee ontwerpen zoals die vóór hun eigen uitvoering lokaal zijn vastgelegd. De controlegetallen bewijzen geen externe tijdstempel.
- `run/worlds.jsonl` bevat per netwerk 30 agents en hun drie uitgaande verbindingen. Elke verbinding is een paar van bestemming en reistijd. De vijf berichten D, C0, C1, C2 en H hebben per agent het drietal vorige agent, aankomsttijd, verwerkingstijd. De vorige agent is −1 bij de afzender. De fase en periode bepalen de lokale verwerking. Het bericht H wordt als mogelijke route voor de bronvariant berekend. In de andere varianten heeft het geen invloed.
- `run/receiver.sqlite` bevat afzonderlijke tabellen decisions en effects. De sleutel is netwerknummer, ritme, wachttikken, variant. Tijd t is modeltijd, geen fysieke duur van een SQLite-transactie. De 16.384 uitwerkingen berusten op 512 netwerkontwerpen, met 13.903 opgeslagen effecten. De waarnemingen zijn gekoppeld.
- `pairs.csv` koppelt 4.096 schema's aan de vier ontvangerregels. D_wire en D_read horen bij het oorspronkelijke voorstel op de uitvoerder. W en S zijn aankomst en lezing bij de bron. L en H zijn de eerste verwerkte correctie en het verwerkte stopbevel bij de uitvoerder. E is de gemeten modeltijd van het oorspronkelijke effect in observe. Een leeg effectveld hoort bij HOLD. De geldige variant is een aparte controle met de juiste som. 
- `verify.py` controleert de volledige tabel en de eerste aankomst via alle inkomende verbindingen. Dit is een ander algoritme dan de wachtrij in run.py. `analyse.py` leest de gegevens en het effectregister opnieuw. De tabellen results.txt en additional.json bevatten de uitkomsten. Een nieuwe uitvoering met dezelfde invoer leverde in deze sandbox byte-identieke zwermsporen en een byte-identieke SQLite-database op.
- `live/README.md` geeft de details van 50 echte procesproeven, met onder meer de meetintervallen van proef 02-early. Er waren 20 eerdere en 10 latere correcties, 10 voorkomen fouten en 10 juiste opdrachten. De twee laatste groepen blijven buiten de snelheidsvergelijking. De gekozen wachttijden maken deze aantallen ongeschikt als schatting van kansen in andere systemen.

### Opnieuw controleren

Gebruik de standaardbibliotheek van Python 3.12 onder Linux. Voer de volgende opdrachten uit vanuit de uitgepakte map.

```sh
sha256sum -c SHA256SUMS
python3 -I verify.py run
python3 -I analyse.py run
python3 -I live/verify.py live/run
```

Nieuwe uitvoeringen schrijven alleen naar nieuwe mappen. De procesproef vereist Linux met lokale pipes. Werkelijke procestijden kunnen bij herhaling verschillen.

```sh
python3 -I run.py fresh
python3 -I verify.py fresh
python3 -I live/measure.py live/fresh
python3 -I live/verify.py live/fresh
```

Om de afgeleide gegevens en het oorspronkelijke verslag opnieuw te maken, gebruik je nieuwe bestandsnamen. De vaste tekst in het verslag hoort bij de meegeleverde runs.

```sh
python3 -I analyse.py run new-pairs.csv
python3 -I make_report.py new-report.html
```
