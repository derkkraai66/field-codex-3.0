# OW-RETRY-01 · v0.1

Deze lokale simulatie gebruikt synthetische opdrachten. Python 3.9 of hoger met de standaardbibliotheek en SQLite volstaat. Er zijn geen netwerkverbindingen, geheimen of accounts nodig. Voer de opdrachten uit in de uitgepakte map.

## Opnieuw uitvoeren

```sh
python3 check.py
```

Dit leest het plan, controleert de vier planhashes, simuleert alle 92 gevallen opnieuw in een tijdelijke map, draait de tweede lezer en vergelijkt de resultaten met de bewaarde uitvoer. Daarna test het zes opzettelijke weglatingen in geheugen. Op Windows kan dezelfde opdracht met `py -3 check.py` worden uitgevoerd.

Voor een eigen uitvoermap en een aparte controle zijn de opdrachten hieronder beschikbaar. Kies een nieuwe map om eigen resultaten te bewaren.

```sh
python3 run.py nieuwe_ronde
python3 second_read.py nieuwe_ronde
```

## Wegwijzer

- Lees eerst het bevindingenbestand of open de zelfstandige HTML-kijkproef in een browser. De HTML toont opgenomen paren. De Python-code voert de proef uit.
- `protocol.md`, `plan.py`, `plan.json` en `predictions.csv` vormen het vooraf opgestelde ontwerp. De status NOT_EXECUTED in dat ontwerp blijft staan om de oorspronkelijke voorspellingen te bewaren. `plan.sha256` bevat de bijbehorende hashes. `data/summary.json` bevat de uitvoeringsstatus.
- `model.py` simuleert de volgorde, opslag en beslissingen. `run.py` leidt uit de teruggelezen tabellen afzonderlijk de metingen en oordelen af. `second_read.py` controleert de 16 hoofdcellen zonder de voorspellingen in te lezen.
- `data/observations.csv` bevat de gemeten uitkomsten. Vergelijk met `predictions.csv` op id. `data/attempts.csv` bevat drie beslismomenten per wereld, inclusief een eventuele geblokkeerde poging. Een lege send_tick betekent dat er op dat moment niets is verzonden. Een lege receiver_tick betekent geen ontvangst. `data/events.csv` geeft de volgorde. `data/runs.json` bevat per wereld alle uitgelezen tabellen.
- `data/missing_witness.csv` geeft per cel de beperkte beoordeling bij ontbrekend bankbewijs. `data/second_read.txt` geeft de aparte hertelling. Technische PASS betekent dat de controle slaagde. De beleidscriteria kunnen tegelijk FAIL zijn. N/A betekent dat het betreffende geldige herhaalgeval niet van toepassing is.
- M = hoofdproef, T = ander tijdstip, C = overige tegenproef. A = antwoord verloren, B = verzoek verloren. De beleidsletter B in de kolom policy betekent bankcontrole. S betekent controle bij verzenden, I alleen ontdubbeling, P een eerdere controle. SB en PB combineren twee controles. De kolom control vermeldt de uitzondering op het standaardbeleid.
- Het model houdt de externe werkelijkheid bewust klein. Elke wereld heeft eigen bank-ID’s. De twee loketten werken vanuit dezelfde geserialiseerde database. Een stilstaand statusbeeld is een ingestelde vertraging. De waarnemer leest de uiteindelijke gecommitteerde tabellen. De bediening van de kijkproef gebruikt een selectie uit de eerste uitvoer.
