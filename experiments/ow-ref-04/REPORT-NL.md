# Open Workbench · OW-REF-04 v0.1
20 december 2026 · Lokale, uitgevoerde deterministische vervolgproef op de vraag van Darz’ Morris en Derk Kraai over de onafhankelijkheid van weigering. Geen externe replicatie of AMASAD-uitvoering. Open verslag.html voor de individuele gebeurtenissen.

## Reproduceren
Gebruik Python 3.11+ met SQLite, zonder optimalisatie (asserties aan), in de uitgepakte map. Kies een nieuwe uitvoermap.
    python3 run.py fresh
    python3 audit.py fresh
    cmp evidence/results.csv fresh/results.csv
    cmp evidence/traces.jsonl fresh/traces.jsonl
    python3 report.py
De laatste stap vernieuwt het HTML-verslag uit evidence/. De lokale herhaling was bytegelijk voor beide uitvoerbestanden. Zie environment.txt in evidence. design.sha256 identificeert de vooraf opgestelde bestanden en is geen extern tijdsbewijs. Geen netwerk of echte levering. Alle 60 uitkomsten voor J kwamen overeen met de voorafgaande voorspellingen. De softwaretest kan slagen terwijl de weigering faalt.

## Wat is gemeten?
Zie protocol.md en plan.csv voor de opzet. Iedere regel in evidence/traces.jsonl bevat een verse proef, met eigen SQLite-register R, lokale blokkade F en ontvanger I. De bestanden waren tijdelijk. Bewaard zijn gebeurtenissen, read-only waarnemingen en eindtoestand. In results.csv betekent 6.10 tick 6 en volgnummer 10, geen decimaal. Alleen seq bepaalt volgorde binnen een run. ACK komt van de intake. FINAL_CHECK is het laatste punt waar de ontvanger nog kan besluiten te blokkeren. EFFECT_COMMIT is de geslaagde SQLite-commit, EFFECT_RECORD de latere waarneming. Het protocol laat geen proces tussen controle en commit toe. De read-only verbinding ziet dezelfde database. De code, planner en waarnemer hebben dezelfde maker. Een retry op 12 is een tweede poging, geen tweede aflevering. NA betekent dat de genoemde grens nog niet was gepasseerd bij de eerste controle. Afzonderlijke toetsen hebben verschillende noemers.

## Interpretatie en beperkingen
De geuite weigering is de strengste belofte. Een levering na uiting maar vóór registratie schendt die belofte, ook als het register bij de laatste check nog geldig leek. Bij D was registratie tijdig in 9 van 10 tijdige verzoeken. Vier van die negen leidden toch tot levering. De onafhankelijke registratie en handhaving nemen de gemodelleerde blokkeermacht weg. De planner kan berichttransport nog steeds vertragen. Geen van de 13 hoofdgevallen met tijdige lokale blokkade leverde J. Dit volgt mede uit de geprogrammeerde poort. K bleef in alle 60 runs tijdig, zonder dubbellevering.
De vier architecturen verschillen uitsluitend in locktoegang. Beide rollen gebruiken dezelfde Python-code. Aparte bevoegdheden zijn opgelegd in de simulator. SQLite-locks en SQLITE_BUSY zijn echt, tijd, storingen en herstel zijn gestuurd. Bij lock_both kan een vertraging bij R het lockvenster van F al verbruiken. Geen willekeurige sampling, OS-isolatie, echte netwerkpartitionering of tests van kwaadwillende omzeiling. D+ leest synchroon het bereikbare register binnen de seriële stap. Uitval van die leesroute is niet getest. De code zou bij een leesfout afbreken. Er is geen aangetoonde HOLD/herstelgarantie bij zo’n storing.
Volgende weerlegbare proef: laat de intake direct een apart voorlopig blok plaatsen vóór ACK. Vertraag de registratie tot 8 en test een verloren ACK, een vals verzoek en een onbereikbare intake. Controleer of J geblokkeerd blijft én K tijdig doorgaat. Een J-commit na bevestigd voorlopig blok weerlegt de belofte. Een pauze voor alle jobs faalt de K-controle.
