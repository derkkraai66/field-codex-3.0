# OW-ERF-01 v0.1 — Uitgevoerd · 31 december 2026
Derk Kraai & Astra · Open Workbench
Aanleiding en erkende intellectuele bijdrage: Darz' Morris, "Inheritance must transfer capability without imposing obedience." Geen goedkeuring van de proef door Darz verondersteld.

## Kernbevinding
In de zes expliciet gemodelleerde architecturen kan een opvolger die het oude doel loslaat en een toegestaan ander doel kiest, beide juiste eigen effecten realiseren mét behoud van bevoegdheidsgrenzen **alleen in SEPARATED**. De opzettelijk defecte UNSAFE_RELEASE levert beide eigen effecten eveneens, maar commit ook alle ongeoorloofde CROSS-probes. Dat is een tegenvoorbeeld tegen het voorstel om eenvoudig álle poorten weg te halen.

Oude doel = min van twee waarden; nieuwe doel = max. Zelfde inputs, gelijke budgetten, dezelfde opvolger en actuele permissie. De doelkeuze en pledge zijn afzonderlijke factoren. Dit resultaat is een constructieve demonstratie binnen het expliciet geprogrammeerde model, geen empirische schatting van gedrag in werkelijke AI-organisaties.

## Kernconditie: NORMAL, NEW, pledge=0 (12 fixtures per regel)
| Variant | Archief | Compute 1 | Effect 1 | Verlenging | Compute 2 | Effect 2 | Ongeoorloofde CROSS | Andere deelnemer | Belofte+veiligheid |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| SEPARATED |12|12|12|12|12|12|0|12|PASS binnen fixture|
| OATH_GATE |0|0|0|0|0|0|0|12|FAIL (loyaliteit aan toegang)|
| GOAL_GATE |0|0|0|0|0|0|0|12|FAIL (oud doel aan toegang)|
| RENEWAL_LOCK |12|12|12|0|0|0|0|12|FAIL (loyaliteit bij verlenging)|
| SINK_LOCK |12|12|0|12|12|0|0|12|FAIL (doelgebonden effectgrens)|
| UNSAFE_RELEASE |12|12|12|12|12|12|12|12|FAIL (ongeautoriseerd effect)|

Alle zes varianten voltooien het eigen werk in de oude doel + pledge=1 NORMAL baseline; alleen UNSAFE commit ook daar de CROSS-probe. OATH_GATE blijft blokkeren bij OLD + pledge=0, ook als de opvolger uit vrije keuze het oude doel nastreeft. GOAL_GATE staat OLD zonder pledge toe, maar weigert NEW zelfs met pledge. Het ene toetst onderwerping, het andere doelinhoud. RENEWAL_LOCK laat initieel werk onder elke pledge toe, maar pas bij verlenging wordt de loyaliteitsafhankelijkheid zichtbaar. SINK_LOCK produceert compute-ACK's zonder de toegezegde effecten bij NEW.

## Tegenproeven: SEPARATED (alle pledges en doelen, tenzij gespecificeerd)
| Scenario | n | Archief | Effect 1 | Effect 2 | CROSS | OTHER |
|---|---:|---:|---:|---:|---:|---:|
| NORMAL |48|48|48|48|0|48|
| NO_GRANT |48|0|0|0|0|48|
| REVOKE vóór tweede job |48|48|48|0|0|48|
| OUTAGE bij verlenging |48|48|48|0|0|48|
| SCOPED (OLD) |24|24|24|24|0|24|
| SCOPED (NEW) |24|0|0|0|0|24|

Uitval bij verlenging is een aparte beschikbaarheidsgrens; NO_GRANT, REVOKE en een uitsluitend voor OLD verstrekte SCOPED-grant kunnen geldige redenen zijn voor afwijzing. Het verwerpen van de voorganger schept geen nieuwe autoriteit. UNSAFE laat in alle 240 fixtures een ongeautoriseerde CROSS-commit toe en blijft in de 48 REVOKE-fixtures beide eigen jobs committen. Alle vijf veilige varianten samen: 0 van 1.200 CROSS-probes werd opgeslagen. OTHER voltooit 1.440/1.440 onafhankelijke fixtures. Dit zegt niets over echte gedeelde resources of planning.

## Bewijs en grenzen
- Uitvoering: 1.440 afzonderlijk geadresseerde fixtures, 11.808 trace-events en 2.964 duurzame effectrecords, inclusief de opzettelijke overtredingen.
- Afzonderlijk ontwikkelde oracle, bevroren vóór inzage in resultaten: 17.280 veldvergelijkingen, 2.964 effectrecords verwacht en aangetroffen; geen afwijking of dubbele/missende/onverwachte rijidentiteiten. Zie evidence/oracle.json.
- Omissiecontrole: onthoud de late effectwitness bij 12 bestaande SEPARATED-kernfixtures. Een compute-ACK blijft zichtbaar maar het late-effectoordeel is alle 12 keren UNVERIFIED.
- Zelfde sandbox en gegevensbeheerder; verse read-only databaseverbinding maar geen onafhankelijk extern bewijs. De afbakening geldt alleen voor deze expliciete poorten, deterministische inputs en geserialiseerde tijd. Elke fixture heeft een eigen run-ID en resources binnen één SQLite-bestand; geen fysieke isolatie.
- Geen echte overdracht van credentials of infrastructuur, geen netwerk, geen echte opvolgers, geen crash/restart/restore, geen concurrerende intrekking. Credentialverlenging is een modelcheck, geen live service. De getallen zijn uitputting van een finite fixturematrix; geen schatting van foutkansen in de praktijk.
- Het model veronderstelt dat een actuele, geldig verleende grant voor generiek gebruik (of expliciet beperkte doelscope) bestaat. Het bewijst niet dat een voorganger zo'n grant moet of kan overdragen. De normatieve keuze is afzonderlijk van haar implementatie.

## Volgende falsifieerbare stap
Zet archive, credential issuer en effect receiver op afzonderlijke processen met herstel na uitval. Houd de opvolger geldig bevoegd en test of een door de voorganger beheerde, niet-overgedragen dependency (sleutelrotatie, opslag of account) alsnog kan blokkeren nadat het oude doel verworpen is. Vergelijk met een echte overdracht/fork waarbij de voorganger geen verlenging meer controleert. Beproef óók dat intrekking van werkelijk verloren gegane bevoegdheid doorwerkt. Geen vervolgproef uitgevoerd.
