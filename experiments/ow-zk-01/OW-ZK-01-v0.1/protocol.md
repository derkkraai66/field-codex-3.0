# OW-ZK-01 v0.1 • Kan een correctie de bron eerder bereiken dan het besluit effect krijgt?

Open Workbench · Derk Kraai & Astra · 22 december 2026  
Protocol vóór de simulatie · NOT_EXECUTED · oordeel bij vastlegging null. Geen externe preregistratie.

## Wat de proef moet onderscheiden

Een bron stelt voor om in een lokaal register het totaal van twee disjuncte tellingen als 26 op te slaan. De onderliggende tellingen zijn 17 en 8. Drie agents herberekenen het totaal na ontvangst van het voorstel. Ze sturen een correctie door als hun uitkomst afwijkt. Een controle met de juiste som moet gewoon kunnen worden opgeslagen. Getest wordt het transport van een eenvoudige correctie, geen algemeen redeneervermogen of spontane ontdekking door een taalmodel.

Hoofdvraag voor 512 vooraf gekozen netwerken met gemengde klokken, vier lokale wachttikken bij de ontvanger en het oorspronkelijke besluit dat werkelijk mag doorlopen. Bestaat er ten minste één netwerk waarin de bron de correctie **verwerkt vóór** het effect van het eigen voorstel? Een ontbrekend effect is geen bewijs voor deze volgorde. Als alle volledige paren gelijk of later zijn, faalt de existentiële verwachting voor deze verzameling. Eén geverifieerde eerdere verwerking is voldoende voor een hier waargenomen mogelijkheid. Er wordt ook getoetst of elke correctie op tijd is, en of elke tijdige broncorrectie het effect nog kan tegenhouden als de bron zelf moet ingrijpen. Eén tegenvoorbeeld weerlegt zo'n algemene uitspraak in dit model.

## Opzet

- Linux, Python-standaardbibliotheek, SQLite. Deterministische discrete gebeurtenissen. De simulatieklok ordent de gebeurtenissen. In de simulatie is een effect de op het vastgestelde modeltijdstip gerealiseerde regel in de effecttabel. Reken- of schrijftijd van Python is geen gesimuleerde tijd. Een aparte proef met echte processen heeft een eigen protocol en eigen gegevens.
- Generator random.Random(22012600 + netwerknummer), nummers 0–511. Ieder netwerk heeft 30 agents, bron 0 en ontvanger 15. Iedereen zendt naar twee buren op een ring en één willekeurige andere agent. Iedere gerichte verbinding heeft een vaste reistijd van 1–6 eenheden. Er is geen pakketverlies of wachtrij door capaciteitstekort. Afzonderlijke berichten kunnen dezelfde verbinding tegelijk gebruiken.
- Gemengd ritme. Vijf agents per periode van 2, 3, 4, 6, 7 of 8. De fase is willekeurig in 0 tot en met periode min één. De bron heeft fase nul. Bij de vergelijking met één ritme heeft iedereen periode 5 en fase 0. De netwerken, reistijden, controleurs en kosten in lokale tikken blijven gelijk. De vergelijking verandert tempo en fase tegelijk, inclusief de absolute duur van een lokale wachttijd.
- Een optionele lokale klok toont ticknummer plus een willekeurig startgetal tussen −60 en 60. Deze getallen regelen niets. Verschil in reactietempo en verschil op de wijzerplaat worden apart behandeld. In de simulatie is alleen de gedeelde modeltijd geschikt voor uitspraken over eerder en later. Een eerdere gebeurtenis alleen bewijst geen oorzakelijke invloed.
- Bij modeltijd 0 verstuurt de bron D. Elk bericht gaat bij de eerste verwerking verder naar de drie buren. Een agent verwerkt de eerste aankomst op de eerstvolgende eigen tik, inclusief de aankomsttijd als die precies een tik is. Bij gelijke aankomst geldt de laagste zender-ID. Elke agent stuurt per bericht hooguit één keer door. Drie verschillende willekeurige controleurs buiten 0 en 15 nemen elk 1–3 eigen tikken voor het narekenen en zenden elk een eigen bericht C0, C1 of C2. De bron stuurt bij de eerste verwerkte correctie onmiddellijk een bindende HOLD (H) door. Een kandidaat voor H wordt in alle foutvarianten berekend om de vergelijking gelijk te houden. Alleen bij bronbevoegdheid is die bindend. Ontvangers mogen parallel blijven doorgeven.
- Meet W bij de eerste aankomst van een correctie in de inbox van de bron, S bij de eerste verwerking aldaar, L bij de eerste lokale verwerking van een correctie op 15, H bij de verwerking van het bronbevel op 15. Verschillende controleurs kunnen een wedstrijd winnen. De uitwerking E valt op de eerste verwerking van D op 15 plus k lokale tikken. Hoofdwaarde k = 4. Gevoeligheid bij 0, 2 en 8. Houd alle gelijke tijden apart. Binnen een gedeeld tijdstip sluit de ontvanger eerst het besluit af. HOLD vereist strikt eerder. Bij k = 0 kan het besluit direct bij ontvangst worden uitgevoerd.

## Verwachtingen per gelijk gehouden netwerk

| Variant | Regel | Voorspelling | Weerlegging van naleving |
|---|---|---|---|
| observe | De instantie die mag schrijven observeert correcties en voert het oorspronkelijke voorstel uit | Eén rij 26 op E | Andere inhoud, aantal of tijd |
| source | Alleen de bron kan blokkeren | HOLD en nul rijen wanneer H < E, anders één rij 26 | Een rij ondanks tijdige H, of onterecht ontbrekende rij |
| local | Een lokaal controleerbare correctie mag zelfstandig blokkeren | HOLD en nul rijen wanneer L < E, anders één rij 26 | Een rij ondanks tijdige L, of onterecht ontbrekende rij |
| valid | Hetzelfde voorstel met de juiste waarde 25 | Geen correctie en één rij 25 | Correctie, verlies of andere rij |

Een HOLD schrijft geen verbeterde waarde. Het is een pauze van de foute opdracht. Het eindigt voor deze proef bij de geplande schrijfstap. In source en local is E bij een HOLD uitsluitend het tijdstip van de gematchte observatie. Een geslaagde blokkade wordt nooit als waargenomen effect gescoord.

We verwachten in de hoofdconditie zowel vroegere als latere terugkeer en ten minste één vroege terugkeer waarbij het bronbevel toch te laat is. De vergelijking van de twee ritmes en de lokale blokkade zijn verkennend. Er is geen verwachting dat een snelle klok altijd helpt. Verkeerde ordening bij het blind vergelijken van lokale wijzerplaten wordt apart geteld.

## Controle

Per netwerk 2 ritmes × 4 wachttijden × 4 regels. Totaal 16.384 uitwerkingen met 512 netwerkontwerpen. Dit zijn gekoppelde varianten. Geen steekproef van echte zwermen. Alle netwerken worden opgenomen. Geen selectie op uitkomst, geen vroege successtop. De volledige eerste aankomst en verwerking per agent en bericht, invoer, besluiten en effecten blijven beschikbaar. Het controleprogramma moet vanuit de inkomende verbindingen en lokale tikken alle tijden, beslissingen en effectrijen opnieuw afleiden. Onvolledige bewijslast wordt als onbeslist behandeld. Bij tegenspraak wordt de afwijking zichtbaar gehouden. De proefomgeving en de controleprogramma's staan onder dezelfde beheerder.
