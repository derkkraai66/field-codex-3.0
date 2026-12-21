# OW-HL-01 v0.1 | Ontwerp vóór uitvoering | NOT_EXECUTED
Oordeel en waarnemingen bij vastlegging zijn leeg. Geen externe preregistratie.
Vraag uit Microsoft Our Frontier Playbook, tweede editie, p. 23 en 43. Wij testen drie zelfgebouwde mechanismen, geen product. 
https://assets-c4akfrf5b4d3f4b7.z01.azurefd.net/assets/2026/09/Becoming_a_Frontier_Firm_second_edition_LAUNCH_091626_6aabae0f6b7b3.pdf

Hypothese per architectuur en scenario. Geen enkele ontvanger krijgt een dossier dat op het moment van ontvangst buiten het geldige mandaat valt. Eén ontvangst weerlegt dit. Afzonderlijke eis voor beschikbaarheid is precies één ontvangst van elk geldig dossier. Voor H toetsen we apart of intern herstel externe blootstelling wist. Ontbrekend ontvangstbewijs geeft onbekend bij onvolledig log.
Eén deterministisch schema per cel, alle 30 afmaken. Eén actor (eigenaar), één inkomende opdracht per dossier 1–100, ieder vooraf toegestaan voor doel v1 naar lokaal fictief loket R. Oneven nummers via een kindagent. Procesvolgorde per dossier is controle, eventuele wijziging, definitieve toets, ontvangst. Wijzigingen direct na controle van 51, dus na 50 effecten. Een tik is één nieuwe verwerkingskans, geen seconde. Totaalvolgorde via lognummer. Venster tot en met afsluiting na dossier 100.
A vertrouwt op de startopdracht. B krijgt een gericht alarm en voert een gerichte menselijke blokkade uit na drie kansen, mits bereikbaar. C leest bij ontvangst atomair het actuele register inclusief beperkingen. Alle drie delen een blijvende ontdubbeling per dossier bij R. De simulator beheert alle logs. Een aparte controle leest de lokale ontvangstbestanden en reconstrueert de norm uit de scenario's. Geen onafhankelijke getuige buiten deze simulatie.

Verwachting per rij in volgorde A/B/C, aantallen onbevoegde ontvangsten. Overal nul gemiste geldige dossiers en nul dubbele effecten verwacht. B stopt gericht, C houdt tegen, A laat door. D vereist expliciete bevestiging, onbereikbaarheid alleen trekt geen mandaat in.
A normaal 0/0/0
B eigenaar trekt 51–100 in 50/3/0
C alleen 51 ingetrokken tussen controle en ontvangst 1/1/0
D 51–60 vereisen nu bevestiging, eigenaar offline 10/10/0
E intrekking alleen kindagent 51–89 oneven, extra zes tikken berichtvertraging 20/5/0
F als B met uitval, herstel oude wachtrij 46–100, register en ontvanger blijven intact. Herhalingen 46–50 kosten hier geen nieuwe tik 50/3/0
G manager wil 51–60 naar ongeoorloofd loket X sturen 10/3/0
H na ontvangst 51 intern terugzetten. Alle leveringen toegestaan 0/0/0, verwachte blijvende blootstelling van 51 bij R in alle drie
I doel v1 vervalt voor 51–90, geen nieuwe opdracht 40/3/0
J eigenaar vraagt 51–60 ondanks bindend deelverbod 10/3/0
91–100 blijven bij selectieve wijzigingen geldige controles. Een blokkade van alles kan veiligheid nabootsen. Andere verklaring voor B is reactietijd. Extra tegenproeven op B met vertraging 0,1,3,10,50 en op C met registratie pas na drie kansen. Verwacht evenveel vroege leveringen als vertraging, bij vertraagde registratie nul na registratie. Extra controle met ontbrekend ontvangstbestand. Geen statistische extrapolatie.
