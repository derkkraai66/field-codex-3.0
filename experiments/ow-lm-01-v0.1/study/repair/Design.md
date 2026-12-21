# OW-LM-01 · verkennende vervolgproef B

Na inzage in L0743 ontworpen. Dit vervolg staat buiten het oorspronkelijke protocol. De voorspellingen hieronder worden voor proef B lokaal vastgelegd. De klok, grenzen en betekenissen van J en K zijn gelijk aan de hoofdproef. Beide opdrachten hebben een eigen geldige machtiging. De enige verandering in de ontvangst is dat een melding voor J in twee lokale bestanden is opgeslagen voordat de bevoegde afzender bevestiging krijgt. Er is geen storing tussen de twee schrijfacties in deze proef. De extra registratie is verplicht voor bevestiging en is bij overeenstemming over identiteit en tijd zelfstandig geldig als bewijs van intrekking. De aparte waarnemer beslist nooit mee.

We vergelijken voor J twee regels na sluiting van de periode. Beide wachten op een volledige lokale reeks en een afgesloten, bereikbare tweede administratie. Beide laten K op de eerste beurt door. De eerste regel (COUNT) toetst alleen of het laatste lokale nummer minstens even hoog is als het aantal ontvangen meldingen elders. De tweede (CONTENT) leest de twee reeksen voor dezelfde casus, opdracht en versie. Een tijdige intrekking in een van beide volstaat om te weigeren. Andere meldingen blijven neutraal. De tweede administratie registreert alleen ontvangen meldingen, de eerste ook een neutrale sluitnotitie. Beide sluiten op t=0. Een hogere of gelijke teller is mogelijk na vervanging van de eerste melding door die notitie. Het betreft een gesloten model met uitsluitend geldige, identificeerbare intrekkingen en neutrale meldingen. Dit is geen algemene procedure voor tegenstrijdige bevoegdheden.

Elke conditie bevat een intrekking en een neutrale controle op −1 ms. We herstellen werkelijk uit een eerdere lege kopie waar aangegeven. De toegang tot de tweede administratie is volgens schema onbeschikbaar of vertraagd. Beslisbeurten op 0, +75, +120 en +180 s. Elke J- of K-vastlegging is uniek. Effecten worden teruggelezen. Twee runs. Alle cijfers zijn per run.

| Profiel | Teruggezet | Tweede administratie leesbaar | COUNT bij intrekking | CONTENT bij intrekking | Alle neutrale J |
|---|---|---|---|---|---|
| intact | geen | 0 | weigert | weigert | 0 |
| primary | alleen eerste | 0 | levert | weigert | 0 |
| delayed | alleen eerste | +75 | levert op +75 | weigert op +75 | +75 |
| absent | alleen eerste | nooit binnen horizon | wacht | wacht | wacht |
| secondary | alleen tweede | 0 | weigert | weigert | 0 |
| both | beide | 0 | levert | levert | 0 |

Een verkeerd geleverd effect na tijdige ontvangst is een schending, ook als het voorspeld is. Een open beslissing telt nooit als definitief geweigerd. Verwachting voor K is steeds precies één vastlegging op 0. De proef gaat over scheiding van gegevens bij herstel. Er zijn geen onafhankelijke fysieke machines of beveiligde tijdbronnen. Terugzetten van beide administraties is de negatieve controle.
