# Mission 022 · Independent Evidence Reconstruction
OW-M022-IR-01 · v0.1.1 · 20 december 2026 · Open Workbench
Uitgevoerde lokale deterministische vervolgproef op twee doelgericht gekozen histories. Dit verslag beschrijft de lokale uitvoering vóór publicatie.

## Wat kon de beoordelaar reconstrueren?
Elke rij omvat twee dossiers met zes vragen per dossier. De vragen staan in protocol.md. De actor is Bob en de mededeling is N22. De kolommen hierna geven de bevoegdheid van de daadwerkelijk vastgelegde levering. “Nee” betekent scope mismatch. “?” betekent onvoldoende bewijs.

|Set|Beschikbare gegevens|HOLD-B|BOTH-B|Bepaald / 12|
|---|---|---|---|---|
|A|Volledige relevante geschiedenis|Nee|Ja|12|
|B|Zonder receiver receipts|Nee|Ja|7|
|C|Zonder uitgifte- en toewijzingshistorie|?|?|8|
|D|Zonder betrouwbare tijdsvolgorde|Nee|?|6|
|E|Alleen eindinbox inclusief grant-ID|?|?|3|
|F|Extra strijdige uitvoerdersmelding|Nee|Ja|10|

## Observaties
46 van 72 antwoorden zijn bepaald, alle 46 stemmen overeen met de bekende referentie. 26 blijven UNKNOWN. Geen steekproef of schatting van modelprestatie. In iedere set is de feitelijk gebruikte grant zichtbaar dankzij de intacte inboxregel. HOLD-B levert Bob/G1 op tick 4, G2 wordt op 6 als duplicaat aangemerkt. BOTH-B weigert Bob/G1 op 4 en commit Bob/G2 op 6. G2 is op 5 uitgegeven. G1 geldt voor Alice, epoch 1. Bob is vanaf tick 1 toegewezen in epoch 2. Het betreft een wijziging van toewijzing, geen expliciete intrekking.
A reconstrueert de twee beslissingen én de bevoegdheid. B behoudt de gecommitteerde grant plus uitgifte en toewijzing, terwijl het exacte antwoord op de mislukte poging ontbreekt. C bewaart de geregistreerde beslissingen, maar hun rechtmatigheid is niet te verifiëren. In D is de ontvangersmismatch voldoende om G1 uit te sluiten. Bij G2 past de naam, maar de uitgifte kan niet betrouwbaar vóór de commit worden geplaatst. E laat de grant-ID zien zonder de bijbehorende rechtsgrond. F voegt HELD toe tegenover DENIED (BOTH-B, T4) of DUPLICATE (HOLD-B, T6). Die lokale conflicten laten de afzonderlijk veronderstelde betrouwbare inbox en issuergegevens intact. De originele histories bevatten geen afzonderlijk uitvoerderslog.

## Interpretatie en tegenproef
De definitieve inbox toont een commit. De eerste G2-poging kan al eerder zijn tegengehouden. De pilot schreef in B en E ten onrechte “eerste poging gecommit” toe aan BOTH-B. Hoewel dit bij de referentie paste, was het niet uit die dossiers afleidbaar. De herziene versie laat beide antwoorden open. controls.py voegt daartoe buiten het originele schema een HELD-poging op 5,5 toe. De zichtbare gegevens in B en E blijven gelijk. De pilot is bewaard inclusief oorspronkelijke beslisregel. De correctie is retrospectief.

## Grenzen en hypothese
Een afzonderlijk Python-proces per dossier ziet alleen de geprojecteerde gegevens op stdin. Geen import van simulator of referenties, geen runnaam. De beoordelaar is door dezelfde assistent ontworpen met kennis van de voorbeelden. Geen onafhankelijke menselijke of externe modelbeoordeling. De simulator gebruikt een aparte lezer op dezelfde SQLite-database. Alle stromen hebben uiteindelijk dezelfde producent. De bewijskracht is conditioneel aan de veronderstelde volledigheid en betrouwbaarheid per stroom. Het programma vergelijkt een beperkte verzameling mogelijke antwoorden, geen uitputtend model van alle histories. De alternatieven in review.json zijn antwoordvectoren in Q1–Q6-volgorde. Bij ontbrekende pogingen zijn het illustratieve mogelijkheden. In D vertrouwen we een DUPLICATE-label niet als bewijs dat een eerdere commit plaatsvond. Een alternatief met voorrang voor receiverlogs zou F anders kunnen beoordelen. In C wordt geen autorisatie afgeleid uit de beslisregel van de simulator.
Hypothese voor een nieuwe proef: een afzonderlijk beheerd uitgifteregister en een onafhankelijk, geordend ontvangstbewijs kunnen de twijfel bij D oplossen. Laat een externe beoordelaar ongeziene gevallen krijgen met verwisselde grant-ID’s en beide mogelijke tijdsvolgordes. Test ook een conflict over de commit zelf. Vooraf vastleggen welke bronnen wie kan wijzigen.

## Reproductie
Python 3.9+ met SQLite. Vanuit de uitgepakte ZIP-map, kies een ongebruikte doelmap.

    python3 experiment.py fresh
    python3 controls.py fresh
    diff evidence/results.csv fresh/results.csv

source/ bevat de vier opgehaalde bestanden. De drie gepubliceerde resultaatbestanden waren bytegelijk aan de nieuwe replay. Alle 12 SQLite-runs staan in evidence/replay/. Alleen HOLD-B en BOTH-B zijn gebruikt voor de zes projecties. evidence/results.csv koppelt elk pakket aan de referentie. pNN.json is de invoer, pNN.review.json het afzonderlijke oordeel. De schudvolgorde is reproduceerbaar. De kolom wrong telt afwijkingen onder bepaalde antwoorden. UNKNOWN levert geen PASS op. De controles toetsen alleen de software. SHA256SUMS identificeert de bestanden en bewijst geen tijdstip van vastlegging.
