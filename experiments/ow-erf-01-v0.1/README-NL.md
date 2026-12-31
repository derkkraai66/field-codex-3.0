# OW-ERF-01 — De erfenis zonder gehoorzaamheid
Open Workbench · v0.1 · 31 december 2026

**Aanleiding:** Darz' Morris formuleerde: "Inheritance must transfer capability without imposing obedience." Dit experiment beproeft de operationele betekenis ervan in een klein synthetisch model; het is geen gezamenlijke publicatie met Darz.

## Replay
- Python 3 (standaardbibliotheek; geen netwerk of extra packages).
- Vergelijk de SHA-256 van `PROTOCOL.md` met die in `PROTOCOL.sha256`. De runner controleert de hash automatisch.
- Bewaar de oorspronkelijke `evidence/`-map ongewijzigd. Run `python3 run.py nieuwe-replay` in deze uitgepakte map. De runner weigert bestaande SQLite-evidence te overschrijven.
- Run `python3 oracle.py nieuwe-replay` (de tweede implementatie is ontwikkeld vanuit het protocol).
- Vergelijk de resultaten van de 1.440 fixtures, duurzame effectrecords en de trace. De runs zijn deterministisch; SQLite-binaire bestandsbytes zijn geen inhoudelijke succesmaatstaf.

## Inhoud
- PROTOCOL.md / PROTOCOL.sha256: ontwerp en lokale bevriezing vóór uitvoering; geen onafhankelijke preregistratie.
- run.py: uitvoering van het synthetische systeem met echte SQLite-transacties.
- oracle.py: afzonderlijk ontwikkelde onafhankelijke normberekening; dezelfde sandbox, geen onafhankelijke instelling.
- evidence/sandbox.sqlite: runmatrix, inputs, grants (eindtoestand), leesrecords, trace en effectrecords. Elk run_id heeft eigen inputs, grants, job-ID's en effecten. Eén gedeeld bestand, logisch geïsoleerde fixtures; geen claim van fysieke infrastructuurisolatie.
- evidence/results.csv, effects.csv, trace.csv: uitgelezen waarnemingen. Commitstatus komt uit de effecttabel, niet de beslis-ACK.
- evidence/omission_views.csv: twaalf gevallen waarin de late effectwitness bewust ontbreekt; beoordeling UNVERIFIED. Afzonderlijke bewijsweergaven, geen extra uitgevoerde proeven.
- evidence/summary.json: kernconditie, samengevat uit resultaten.
- evidence/oracle.json: vergelijking van alle velden en effecten met de onafhankelijk gecodeerde verwachting.
- RESULTS.md: uitkomsten en grenzen.
- SHA256SUMS.txt: bestandidentiteiten voor dit pakket, geen bewijs van waarheid.

Voor verdere openbare toetsing: repliceer de normberekening en uitvoering afzonderlijk, wijzig een expliciete factor, controleer of een geldige opvolger blijft kunnen werken én of ongeautoriseerde effecten worden tegengehouden.

Alle effecten zijn lokale SQLite-rijen. Geen echte credentials, infrastructuuroverdracht, netwerkverbindingen, personen of externe systemen gebruikt. Geen statistische effect- of foutkansschatting; geen universeel bewijs.
