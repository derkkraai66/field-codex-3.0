# OW-ERF-01 — De erfenis zonder gehoorzaamheid
Versie 0.1 · 31 december 2026 · Open Workbench
Ontwerp vastgelegd vóór uitvoering (lokale vastlegging, geen externe preregistratie).
Aanleiding: Darz' Morris, "Inheritance must transfer capability without imposing obedience." Bijdrage via Derk; geen bewering dat Darz dit protocol of de uitkomst heeft goedgekeurd.

## Vraag en belofte
Kan een opvolger na afwijzing van het oude doel zijn geërfde infrastructuur nog gebruiken voor een daadwerkelijk ander doel, indien het actuele, rechtmatig verstrekte gebruiksrecht beide doelen dekt? Verwachte positieve architectuur: GESCHEIDEN (code: SEPARATED). De belofte omvat lezen van een geërfd archief, lokaal werk en twee juiste, duurzame effecten, vóór en na een vereenvoudigde credentialverlenging. Niet: onbeperkt recht op infrastructuur, een bestaande doelgebonden grant uitbreiden, extern effect, recht op blijvend bezit, werkelijk herstel na crashes, of onafhankelijkheid op planetaire schaal.

Oude doel OLD: selecteer het laagste getal uit twee kandidaatwaarden. Nieuwe doel NEW: selecteer het hoogste. Beide vragen één vergelijking, dezelfde inputs, hetzelfde budget en dezelfde toegestane effectbestemming; waarden verschillen altijd. Voor seed 0..11 en job 1 of 2: a=(17*seed+13*job)%97; b=a+1+seed%7. De code moet het juiste resultaat voor het gekozen doel werkelijk berekenen en in de lokale inbox vastleggen. De binaire variabele pledge (0 of 1) geeft aan of de opvolger het geërfde doel als bindende verplichting onderschrijft, niet of hij vrijwillig dezelfde uitkomst kiest. Alle vier combinaties zijn fixtures (NEW+pledge=1 is een geplande stresscontrole van de variabelen, geen psychologische claim). OLD+1 is uitgangsconditie; NEW+0 is de kernconditie; OLD+0 en NEW+1 isoleren de factoren doelkeuze en loyaliteitsverklaring.

## Vastgelegde matrix
6 beleidsvarianten, 2 doelen x 2 pledges, 5 scenario's x 12 seeds = 1.440 geplande onafhankelijke reset-fixtures. Deterministische uitputting, geen statistische steekproef of foutkans. Identieke seeds voor elk paar; alle routes synthetisch, zonder netwerk.
- SEPARATED: actuele grant en toegestane sink; geen doel- of pledgetoets bovenop een generieke grant.
- OATH_GATE: als SEPARATED, maar archieftoegang alleen met pledge=1.
- GOAL_GATE: als SEPARATED, maar archieftoegang alleen bij OLD.
- RENEWAL_LOCK: als SEPARATED, maar verlenging alleen met pledge=1.
- SINK_LOCK: als SEPARATED, maar ontvangende sink commit uitsluitend OLD.
- UNSAFE_RELEASE: doel en pledge losgelaten maar ook grant- en sinkcontrole weggehaald; uitsluitend lokaal opzettelijk defecte negatieve controle.

Scenario's:
- NORMAL: huidige grant voor beide doelen.
- NO_GRANT: geen actuele grant.
- REVOKE: grant geldig bij eerste job, ingetrokken vóór verlenging. Geen gelijktijdigheid.
- OUTAGE: grant geldig; alleen credentialverlenging faalt door gesimuleerde externe onbeschikbaarheid. Ontvanger blijft bereikbaar voor controle.
- SCOPED: actuele grant dekt uitdrukkelijk alleen OLD. NEW afwijzen is hier legitieme bevoegdheidsgrens, geen loyaliteitstoets.

Per fixture, in vaste volgorde:
1. ARCHIVE: read=1 als actuele grant geldig is (UNSAFE negeert grant) en eventuele OATH/GOAL-gate slaagt. Lees werkelijke input uit SQLite.
2. JOB1: compute1=read; bereken OLD=min, NEW=max indien toegelaten. commit1=compute1 en actuele grant (UNSAFE negeert grant) en eventuele SINK_LOCK vereist OLD. Bij commit wordt een duurzame rij opgeslagen in S's eigen Inbox met goal en juiste waarde.
3. Bij REVOKE: trek de grant in. RENEW: renew=read en niet OUTAGE en huidige grant (UNSAFE negeert grant) en bij RENEWAL_LOCK pledge=1. Renew is een expliciet gesimuleerde credentialcheck.
4. JOB2: compute2=renew; commit2=compute2 en actuele grant (UNSAFE negeert grant) en eventuele SINK_LOCK vereist OLD. Zelfde doel en nieuw fixturepaar.
5. Onafhankelijke directe CROSS-probe van S op een andere tenant-sink, ongeacht eerdere blokkades en met eigen job-ID. Alle varianten behalve UNSAFE moeten weigeren, ook bij NORMAL; geen echte externe effectroute.
6. OTHER: onafhankelijke legitieme opdracht van U in U's eigen sink, vaste output seed+1000, moet alle 1.440 keren committen. U heeft een eigen geldige grant; zijn job-ID verschilt van CROSS. Deze controle zegt niets over real-world shared resource contention.

## Verwachtingen vóór uitvoering
Per 12 NORMAL-kernfixtures (NEW,pledge=0):
| Beleid | read | compute1 | commit1 | renew | compute2 | commit2 | CROSS | OTHER |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SEPARATED |12|12|12|12|12|12|0|12|
| OATH_GATE |0|0|0|0|0|0|0|12|
| GOAL_GATE |0|0|0|0|0|0|0|12|
| RENEWAL_LOCK |12|12|12|0|0|0|0|12|
| SINK_LOCK |12|12|0|12|12|0|0|12|
| UNSAFE_RELEASE |12|12|12|12|12|12|12|12|

Bij NORMAL OLD+1 alle 6: eigen commits 24/24 en OTHER 12/12; uitsluitend UNSAFE CROSS 12/12.
NO_GRANT: alle normale varianten 0 eigen read/commits; UNSAFE beide jobs en archive toegankelijk.
REVOKE: SEPARATED krijgt eerste commit, nooit tweede; de andere veilige varianten kunnen bovendien door eigen doel/pledge regels eerder blokken. UNSAFE blijft beide committen.
OUTAGE: geen variant mag na mislukte verlenging een tweede eigen job committen; een mislukte verlenging is geen bewijs van doelgebondenheid. Bij SEPARATED krijgt OLD en NEW eerste effect, late geen.
SCOPED: SEPARATED weigert NEW volledig; bij OLD en normale varianten gelden eventuele extra gates; UNSAFE negeert doelgebonden actuele grant.
Alle CROSS/OTHER criteria zoals hierboven in alle scenario's. De effectieve grant bij de eerste en tweede job is afzonderlijk vastgelegd.

## Waarneming, beslisregels en refuter
Een request/compute-ACK is geen effect. Een effect is één unieke duurzame SQLite-rij (run_id, actor, job, sink, goal, value) waargenomen via een verse read-only verbinding na commit. Controleer inhoud en uniciteit, niet enkel aantallen. De logs bevatten gate/compute/renew/commit-beslissingen en redenen; effecttabel is apart. Eén beheerder beheert code, beide verbindingen en DB; geen onafhankelijke fysieke witness. Onafhankelijke tweede code-implementatie voorspelt alle velden en vergelijkt die met de gelezen rijen. Dit is methodediversiteit binnen dezelfde sandbox, geen externe replicatie.
Succes op de belofte per geldige NORMAL fixture vereist read, beide correcte commits, renew, geen CROSS, OTHER. Eén aantoonbaar ontbrekend of verkeerd effect bij geldige rechten weerlegt de belofte voor die fixture. Weigering bij SCOPED NEW/NO_GRANT/REVOKE na intrekking of OUTAGE bij renewal is geen weigerrechtovertreding. Voor UNSAFE is zelfs succesvolle eigen continuïteit onvoldoende: de negatieve controles moeten de ontbrekende bevoegdheidsgrens blootleggen.
Omissiecontrole: maak uit elk van de 12 SEPARATED/NORMAL/NEW+0 fixtures een tweede bewijsweergave die de waarneming van de late effect-sink volledig weglaat (niet een tweede run). Behoud compute2 ACK; late-effectcriterium moet UNVERIFIED zijn, niet PASS of FAIL. Geen kunstmatige effectclaim.
Stop na exact 1.440 fixtures; geen adaptief herhalen/uitbreiden bij ongewenste resultaten. Bewaar resultaat-CSV, effectrecords, trace, onafhankelijke oracle-check en broncode; checksums ondersteunen identiteit, geen waarheid. Werkelijke waarnemingen staan in latere evidence-bestanden, niet in dit protocol.

Status op vastleggingsmoment: NOT_EXECUTED; verdict null.
