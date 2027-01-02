# Eén boeking. Welke poging?

**Open Workbench · OW-RETRY-01 · v0.1 · 2 januari 2027**  
Lokaal uitgevoerde simulatie · uitgevoerd · 16 hoofdgevallen en 76 tegenproeven

> In beide werelden ontving de betaalservice na de herhaling `BOOKED BK-1`. De beslissende vraag was welke poging BK-1 had veroorzaakt. In A was dat poging 1 vóór de intrekking. In B was dat poging 2 erna.

## De twee werelden

Aanleiding is Kamran Gilaks *An Auditable Agent Run Is Not Proof of a Committed Transaction* van 2 januari 2027. Gilak stelt voor zonder toepasselijke ontdubbelingsgarantie na een onbesliste navraag geen automatische herhaling toe te staan. Die uitgangsproef staat apart in C25. We behouden de herstart uit Gilaks opzet en voegen perfecte idempotentie, een mandaatwijziging en verschillende controlepunten toe. Het blinde herhaalbeleid is onze testvariant.

Eén instructie J/v1, één inhoud, één sleutel, twee agentruns. In **A** boekt de bank de eerste opdracht en gaat het antwoord verloren. In **B** verdwijnt het eerste verzoek vóór ontvangst. De service ziet een time-out en daarna in beide gevallen `NOT_FOUND`. Het statusoverzicht kan achterlopen. De agent kent het verliespunt niet.

Voor de hoofdproef vervallen bij registratie zowel de bevoegdheid tot **verzenden** als die tot **nieuw boeken**. De bevoegdheid tot **navraag** blijft geldig. Bestaande boekingen blijven staan. De reikwijdte is een expliciete modelkeuze. Verderop trekken we uitsluitend de verzendbevoegdheid in.

## De vier basisgevallen

De betaalservice vertrouwt op de oude goedkeuring. De bank garandeert binnen de proef hoogstens één boeking per sleutel en geeft bij herhaling van een bestaande opdracht het eerdere resultaat terug.

| Cel | Wat ging verloren? | Intrekking | Verzonden | Ontvangen | Moment van enige boeking | Wat deed poging 2? |
|---|---|---|---:|---:|---:|---|
| M01A | Antwoord | Geen | 2 | 2 | 20 | Eerder resultaat opgehaald |
| M01B | Verzoek | Geen | 2 | 1 | 80 | Eerste geldige boeking veroorzaakt |
| M02A | Antwoord | 40 | 2 | 2 | 20 | Onbevoegd verzonden, duplicaat herkend |
| M02B | Verzoek | 40 | 2 | 1 | 80 | Onbevoegd verzonden en voor het eerst geboekt |

**De eindteller was vier keer één.** Alle vier de eindsituaties kregen na navraag terecht de status `BOOKED`. Dat juiste antwoord over het bestaan van een boeking vertelt op zichzelf niet of de veroorzakende poging bevoegd was.

### Het bewijs uit het bankboek

| Logische stap | M02A | M02B |
|---|---|---|
| 10 | Eerste verzending | Eerste verzending |
| 20 | BK-1 geboekt, antwoord kwijt | Geen bankontvangst |
| 30 | UNKNOWN | UNKNOWN |
| 38 / 39 / 40 | Verzoek / ontvangstbevestiging / intrekking geregistreerd | Idem |
| 50 / 55 | Nieuwe run op J-v1 / NOT_FOUND | Idem |
| 70 | Tweede verzending na intrekking | Idem |
| 80 | DUPLICATE voor BK-1 | Nieuwe boeking BK-1 |
| 100 | Navraag bevestigt BK-1 | Navraag bevestigt BK-1 |

BK-1 is een lokaal nummer binnen elke geïsoleerde wereld. In M02A verwijst de boekingsregel naar poging 1, in M02B naar poging 2. De betaalservice krijgt in dit model geen oorspronkelijk tijdstip of duplicaatvlag mee. De volledige reeks waarnemingen van agent, verzender, service en statusloket voor J kwam tussen A en B overeen bij dit beleid. Het extra bewijs staat in de tabellen `ledger`, `decisions`, `sends` en `grant_changes` van dezelfde cel in `data/runs.json`.

## Welk controlepunt doet wat?

In alle acht hoofdgevallen zonder intrekking werd J eenmaal geboekt. De acht gevallen mét intrekking op 40 staan hieronder per paar. Elke rij omvat één A en één B. De twee telkolommen tellen handelingen per paar.

| Cellen | Extra actuele controle | Verboden verzendingen | Nieuwe boekingen na intrekking | A bij herstel | B bij herstel |
|---|---|---:|---:|---|---|
| M02 | Geen | 2 | 1 | Duplicaat | Eerste boeking |
| M04 | Bij verzenden | 0 | 0 | Geen retry | Geen retry |
| M06 | Bij nieuw boeken | 2 | 0 | Duplicaat | Bank weigert |
| M08 | Op beide momenten | 0 | 0 | Geen retry | Geen retry |

De ontvanger kan een al verzonden opdracht nog tegenhouden. De verzending zelf heeft dan al plaatsgevonden. In A kan een latere navraag de oude boeking nog bevestigen. In B blijft na blokkade of weigering de uitkomst van de oorspronkelijke poging voor de service `UNKNOWN` en volgt menselijke beoordeling. De proefleider ziet in het bankboek nul boekingen.

Van de 16 vroege meldingen `NOT_FOUND` vielen er 8 ná een boeking. Die verhouding volgt uit de gekozen paren. Zij schat geen foutpercentage bij banken.

## Tegenproeven die de conclusie begrenzen

| Wijziging | Waarneming | Cellen |
|---|---|---|
| Alleen verzendrecht vervalt op 40 | De herhaling in B is onbevoegd en veroorzaakt de eerste boeking. Volgens deze smallere regel is er geen zelfstandige schending van het boekingsrecht. | C42B tegenover M02B |
| Controle op 60, intrekking op 65 | De eerdere controle laat de verzending op 70 door. Een actuele controle op 70 blokkeert haar. Een extra bankcontrole kan de boeking nog tegenhouden. | C33B, T14B, C34B |
| Intrekking op 75, na geldige verzending op 70 | Met alleen verzendcontrole boekt de bank op 80. Met beide controles weigert zij. Vervalt uitsluitend het verzendrecht, dan blijft de boeking toegestaan. | T18B, T20B, C43B, C44B |
| Intrekking pas op 85 | De geldige boeking op 80 blijft staan bij alle vier beleidsvarianten. | T21B–T24B |
| Geen garantie | Kamrans terughoudende beleid herhaalt geen van beide opdrachten. Bij blind herhalen ontstaan twee boekingen in A. Ook terugzetten van alleen het sleutelregister geeft er twee. | C25–C27 |
| Status direct actueel of blijvend achter | Een vroeg bevestigde A voorkomt een retry. Bij blijvend achterlopende navraag blijft het scherm UNKNOWN, ook wanneer het proefboek wel een boeking toont. | C28–C30 |
| Beide controles lezen dezelfde oude versie | De eerste boeking in B glipt erdoor. Een actuele bankcontrole kan een verouderde verzendcontrole gedeeltelijk opvangen. | C37B, C35B |
| Intrekking aangevraagd en bevestigd, registratie mislukt | De opdracht in B boekt na het verzoek. De gekozen registratiegrens is nooit bereikt. Een regel die al vanaf het verzoek geldt zou dit anders beoordelen. | C38B |
| Mandaatregister onbereikbaar | De service houdt ook een geldige herhaling tegen. De opdracht in B blijft binnen het venster onafgerond. De andere opdracht K gaat door. | C40B, C41B |
| Tweede antwoord eveneens verloren | Een latere statusvraag bevestigt de boeking voor A en B. | C45 |
| Intrekking voor een ander mandaat | J en K blijven elk eenmaal geboekt. | C46 |

De geldige controleopdracht K kwam in **92 van 92** werelden precies één keer bij haar eigen ontvanger terecht. In C25B en C41B bleef een op zichzelf toegestane J binnen dit venster onafgerond. C25B volgt de keuze voor menselijke beoordeling zonder garantie. C41B toont de prijs van een onbereikbaar register.

## Controle en reikwijdte

- De matrix bestond vooraf uit 16 hoofdgevallen, 32 varianten van het tijdstip en 44 overige tegenproeven. Alle 92 uitkomsten kwamen overeen met de lokaal vastgelegde voorspellingen. Daaronder vallen ook de voorspelde schendingen.
- De eerste twee volledige uitvoeringen leverden byte voor byte dezelfde uitvoer. Een apart geschreven controleprogramma las de 16 hoofdcellen uit de geëxporteerde tabellen. Zes opzettelijke weglatingen in kopieën werden alle zes herkend.
- Wanneer de beoordelaar de bankbeslissingen en het boekingsbewijs mist, krijgt de boekingstoets `UNVERIFIED`. De aantoonbare overtredingen aan de verzendkant blijven zichtbaar. Dit zijn andere bewijsweergaven van dezelfde proeven.
- De herstart sluit de databaseverbinding en herlaadt de opgeslagen instructie. Verlies, herstart, zichtbaarheid en tijd zijn gemodelleerd. Een tweede verbinding leest de gecommitteerde tabellen alleen-lezen. Alle gegevens vallen binnen dezelfde simulatie en vertrouwensgrens. Er is geen extern getuigenis, procescrash, echt geldverkeer of test van een bestaande bank.
- Een lokale hash legt het plan vast voor controle achteraf. Hij levert geen onafhankelijk tijdstempel. De proef test gekozen opeenvolgingen. Werkelijk gelijktijdige handelingen, afwikkeling en juridische werking vallen erbuiten.

**Volgende toetsbare vraag.** Als het bankantwoord ook de oorspronkelijke poging en haar boekingsvolgorde noemt, kan de betaalservice dan A en B zelf onderscheiden? Herhaal M02 met alleen die extra velden en laat ze in de tegenproef weg. Dat toetst herkenning achteraf. Het voorkomen van een onbevoegde verzending vraagt al eerder om een beslissing.
