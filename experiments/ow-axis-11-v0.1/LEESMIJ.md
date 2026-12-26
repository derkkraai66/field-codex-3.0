# OW-AXIS-11 v0.1 — Voorbij de grens?
Derk Kraai & Astra · 26 december 2026 · Open Workbench

**Vraag.** Kan een vergeten ontmoeting voorbij afstand 12 doorwerken in verbindingen tussen andere punten, terwijl de twee oorspronkelijke punten elkaar niet opnieuw ontmoeten?

**Antwoord binnen dit model:** ja. 112 van de 292 vergelijkingen laten dit zien in het venster van F tot F+25. De grootste reikwijdte bedraagt 13,290644454993043 modeleenheden. In twee gevallen wijkt een specifiek paar voor het eerst af terwijl een van zijn punten zich al buiten bereik bevindt. Geen geval toont een endpoint dat voor het eerst betrokken wordt terwijl het al buiten bereik is, en geen afwijkend paar heeft tegelijk twee endpoints buiten die grens. Geen algemene wet of unieke route is aangetoond.

## Methode
Met dezelfde 292 eerder bruikbare vergelijkingen uit AXIS-09/10, twee beginvelden (seeds 64 en 67) en twee stapgroottes (0,025 en 0,0125). De 292 zijn geselecteerd uit 384 eerdere gevallen waar beide oorspronkelijke punten gedurende minstens de eerste tijdseenheid na het wederzijds vergeten geen hercontact vormden; geen onafhankelijke steekproef. In A heeft in de oorspronkelijke geschiedenis één extra contactepisode plaatsgevonden. In B is uitsluitend die episode uitgeschakeld. Voor F volgen we exact beide oude geschiedenissen, daarna dezelfde extra blokkade in beide velden: na de lokale keuze is uitsluitend het extra contact tussen het oorspronkelijke paar uitgesloten. De vier gerichte geheugenbudgetten voor dat paar blijven nul; andere contacten en krachten blijven volgens de eerdere regels verlopen. Dit verbod is een experimentele interventie, niet een autonome voorkeur. De oorspronkelijke twee punten zijn niet verwijderd uit het veld of uit de telling van mogelijke partners in de primaire conditie. Zie vooraf vastgelegd protocol.md. 

Afwijkend betekent extra contact in precies één van beide velden tussen twee van de 94 andere punten. Het verschil in de deterministische histories is terug te voeren op de ene weggelaten episode **onder de gedeelde nieuwe blokkade-regel**. De blokkade zelf kan de dynamiek mede beïnvloeden. Per endpoint is de straal d de kleinste gelijktijdige 3D-afstand van het punt tot één van de twee oorspronkelijke punten in één van beide velden. d>12 betekent dus buiten het directe extra aantrekkingsbereik van beide oorsprongspunten in zowel A als B. De meetmaat is geen vaste historische oorsprong, geen afgelegde afstand langs een keten en geen causale padlengte. Tijd en afstand in modeleenheden.

## Uitkomsten
| Veld | dt | N | Ooit >12 | Nog afwijkingen F+25 |
|---|---:|---:|---:|---:|
| 64 | 0,025 | 67 | 57 | 55 |
| 64 | 0,0125 | 71 | 55 | 68 |
| 67 | 0,025 | 77 | 0 | 75 |
| 67 | 0,0125 | 77 | 0 | 28 |
| Samen | | 292 | 112 | 226 |

In vrije AXIS-10: ook 112/292 ooit voorbij 12, maar geen daarvan vóór het eerste hercontact. De twee condities delen 111 overschrijdende gevallen; één overschrijdt alleen mét blokkade, één alleen zonder. De overige 179 in geen van beide. De gelijke telling impliceert dus niet identieke gevallen. In deze vergelijking is hercontact geen noodzakelijke voorwaarde voor overschrijding. De eerste gemeten overschrijding is F+8,1, bij paar 4–95 en de fijnere stapgrootte. De 226 gevallen met afwijkende paren op F+25 zijn rechtsgecensureerd; onbekend hoelang ze doorwerken na deze horizon. De andere gevallen kunnen later opnieuw uiteenlopen. Bij F+25 zijn 27 gevallen op dat moment voorbij 12.

| Sinds F | Met afwijkend extra contact | Op dit moment >12 | Ooit >12 |
|---:|---:|---:|---:|
| 0 | 252 | 0 | 0 |
| 1 | 279 | 0 | 0 |
| 5 | 292 | 0 | 0 |
| 10 | 292 | 9 | 9 |
| 15 | 277 | 20 | 42 |
| 20 | 246 | 16 | 71 |
| 25 | 226 | 27 | 112 |

### Vaste voorbeelden
- Paar 63–76, F=13,05, dt=0,025. Eerste overschrijding F+13,125; maximum 13,165710671307263 op F+14,725, punt 52 met partner 13. Min afstand bronpunten A: 5,2396; B: 5,3693, dus ook geen lokale onderlinge kracht in deze periode. 79 ooit betrokken andere punten, 16 daarvan ooit buiten bereik. 1.788 cumulatief verschillende afwijkende paren. 111 afzonderlijke toestanden met afwijkend endpoint voorbij 12, niet noodzakelijk aaneengesloten. Laatste afwijking F+24,25.
- Paar 58–86, F=9,6125, dt=0,0125. Maximum 13,27659230697892 op F+14,8, punt 57 met partner 65; eerste overschrijding F+13,1875. 79 ooit betrokken, waarvan 16 ooit buiten bereik. Alle 2001 opgeslagen toestanden t/m F+25 hebben afwijkende contacten; 174 toestanden voorbij 12. Bronpunten niet lokaal binnen bereik.

### Achteraf geselecteerde gevallen
- Paar 22–88, F=12,1625, dt=0,0125, grootste afstand van alle vergelijkingen. Punt 79 met partner 39 op F+12,25: afstand 13,290644454993043 (vier afstanden 13,290644, 14,627526, 13,465713, 14,536511).
- Paar 4–95, F=13,5875, dt=0,0125. Op F+9,6 (t=23,1875) wijkt verbinding 18–92 voor het eerst af, alleen aanwezig in A. Punt 18 staat al op d=12,113848667995045, punt 92 op d=1,242951498058213. Ook vóór F sinds de ingreep week dit specifieke paar niet af. Bij de vroegere overschrijding F+8,1 waren er andere afwijkende verbindingen. De film toont deze bijzondere stap in paars. Bronpunten min 5,8051 en 5,8272.
- Paar 34–35, dt=0,0125: analoog nieuw verschil 6–83 op F+10,125, alleen in A, d=12,257416 en 0,660443, ook vóór F geen afwijking voor dit specifieke paar. Zie new_events.json. 

Dat een nieuw afwijkend paar ontstaat aan weerszijden van 12 is een andere, sterkere observatie dan een reeds betrokken punt dat naar buiten beweegt. Het toont niet dat een voorheen geheel onaangeraakt endpoint pas daar voor het eerst geraakt wordt. Beide gebeurtenissen werden achteraf uit alle runs geselecteerd.

## Gevoeligheid
Vooraf vastgelegde steekproef van 50 (12 per seed/stapgrootte, plus twee vaste voorbeelden indien nog niet gekozen): vanaf F mag het oorspronkelijke paar niet meer uit elkaar kiezen. Ook uit mogelijke en beschikbare kandidaat-tellingen verwijderd. 23/50 overschrijden de grens; 49/50 houden dezelfde classificatie als bij primaire blokkade. In 90 primaire gevallen was er nog lokale positieve aantrekkingskracht tussen de oorspronkelijke punten in minstens één van beide takken. Alle 112 overschrijdende gevallen hadden bronpunten zelfs steeds verder dan 2 en daarom geen dergelijke lokale interactie.

Aanvullende strengere gevoeligheidsanalyse (achteraf toegevoegd): schakel ook elke lokale onderlinge kracht vanaf F uit, inclusief eventuele afstoting. Alle gevallen waar de bronpunten binnen 2 kwamen opnieuw berekend. De overige gevallen blijven exact gelijk volgens de lokale krachtregel (door inductie op de stappen). Alle 90 herberekende gevallen bleven onder 12 (maximum 11,671417); in het totaal blijven dus precies dezelfde 112 van 292 gevallen de grens overschrijden. Zie strict.log en strict.json.

## Controles
Vier basisreferenties op alle opgeslagen 0,25 intervallen exact gereproduceerd. Vroege metingen in alle primaire runs met AXIS-10 vergeleken zolang er nog geen vrij hercontact optreedt; de twee eerder getoonde details bovendien met hun volledige eerdere positie-, snelheid-, keuze- en contacttrace vergeleken tot eerste vrije hercontact. In de primaire conditie alle stappen in alle 292 gevallen gecontroleerd op nul extra contact en nul gerichte kredietbudgetten tussen de twee bronnen. Vier weergegeven trajecten nogmaals berekend en stap voor stap vergeleken met een alternatieve implementatie; alle aggregaten per detailtrace onafhankelijk herberekend uit verbindingen en posities. Nulproef A tegen A met dezelfde blokkade exact gelijk. De 292 gevallen zijn geen onafhankelijke replicaties; uitkomsten zijn gevoelig voor beginveld en stapgrootte. Geen extern onafhankelijke reviewer in deze ronde. 

De primaire run werd eenmaal hervat na onderbreking tijdens controle van een eerder geselecteerde detailtrace. De meetregels zijn niet veranderd; bij hervatting werden de reeds voltooide groepen behouden, de detailtrace opnieuw volledig berekend, en het laatste stratum toegevoegd. Zie run.log en resume.log. Protocol-hash gaat vooraf aan de simulaties. 

## Kijken en herhalen
- De HTML-viewer kiest uit 4 volledig opgeslagen trajecten. Afstand: hoek is vast puntnummer, alleen de straal codeert werkelijke afstand. Netwerk: vaste puntposities; Posities: projectie van werkelijke kernen in dezelfde camera, losse punten zijn daar niet zichtbaar maar tellen wel mee. Kleur van een lijn: alleen A of alleen B; paars: nieuw afwijkend paar buiten bereik op die stap. Filmpje zonder muziek of geluid: 44,58 s, 1920×1080, twee trajecten. Het stilstaande beeld toont F+9,6 bij 4–95. De viewer bevat geen netwerkverzoeken; DOM-harnas en echte canvas-renderer getest, geen daadwerkelijke mobiele browser.
- Python 3, NumPy en SciPy, Node met @napi-rs/canvas (fonts inbegrepen), ffmpeg voor de optionele film. Zie environment.txt. `bash replay.sh` herhaalt simulaties, controles en HTML. `bash replay.sh --film` rendert bovendien PNG en MP4. De ZIP bevat input, referenties, alle gebruikte scripts, tabellen, detailtraces, logs en SHA256SUMS. HTML en video zijn afzonderlijke bestanden; media.sha256 controleert die. 
- Zonder nieuwe onafhankelijke beginvelden zeggen de 112 gevallen niets over een algemene frequentie; de grens is in dit veld overschreden, niet voor iedere ordening. De studie toont modeldynamiek, geen psychologische geheugenclaim.
