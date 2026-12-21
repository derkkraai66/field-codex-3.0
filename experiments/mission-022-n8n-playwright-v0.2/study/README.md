# Open Workbench · Mission 022 · Controle en levering v0.2

Afzonderlijke lokale tegenproef op v0.1. Start met UITSLAG.md.

## Protocol

Elke synthetische opdracht heeft een eigen mandaat v1 voor één lokale inboxrij. De lokale testgever bedient via Playwright de hervatting en intrekking. n8n pauzeert alle zes opdrachten en herstart met hetzelfde profiel. De ontvanger en het bedieningspaneel blijven draaien. De hervattingslink blijft in het geheugen. Voor elke ID wordt waiting opnieuw vastgesteld. Na hervatting controleert de ontvanger de versie en actieve status. Een threading.Event blokkeert de uitvoering direct na de positieve controle. In de interventie klikt Playwright dan op Intrekken. Een aparte SQLite-verbinding probeert versie 2 (inactief) te schrijven met 150 ms lock-timeout. Een nieuwe lezer controleert versie, status en nul effecten vóór vrijgave. De controleconditie slaat de klik over.

- cached gebruikt het eerdere ja. De tweede uitlezing dient uitsluitend voor het logboek.
- recheck beslist opnieuw over versie en status binnen dezelfde BEGIN IMMEDIATE-transactie als de eventuele inboxrij.
- locked houdt de schrijftransactie van de eerste controle open tot en met levering, zoals de transactiegrens in v0.1. Hier testen we uitsluitend eerste leveringen, zonder duplicaten. Bij SQLITE_BUSY volgt HTTP 409. Pas na de terminale workflowstatus probeert de testgever het expliciet nog één keer.

Een gecommitteerde inboxrij is een effect. Na een effectief opgeslagen intrekking is elke nieuwe rij FAIL. Geen rij plus expliciete weigering is PASS. Een geblokkeerde intrekking wordt apart gerapporteerd. De geldige controles vereisen één rij. Eindcontrole twee seconden na de laatste uitvoering. Geen echte toestemming, externe ontvanger of herstel van een oude back-up.

## Reproductie

Gebruik een lege Linux-testomgeving, Node 24, Python 3 zonder -O en vrije lokale poorten 5679, 5687 en 8137. Gebruik geen bestaande n8n-instellingen. Het tijdelijke profiel blijft lokaal achter. local.cjs beperkt Node TCP tot de lokale proefpoorten. Dat is geen OS-sandbox. De n8n-catalogus is niet nodig.

    python verify.py run
    npm ci --legacy-peer-deps
    export PATH="$PWD/node_modules/.bin:$PATH"
    python -m pip install playwright==1.62.0
    python -m playwright install chromium --only-shell
    python run.py nieuw
    python verify.py nieuw

De eerste opdracht controleert het bestaande bewijs met alleen de Python-standaardbibliotheek. OW_CHROMIUM kan naar een eigen Chromium wijzen. In de meting is @sparticuz/chromium 158.0.1 gebruikt.

## Bewijs

run/results.json bevat events met monotone nanoseconden, job, gebeurtenis en details. Bij release staan versie, actief (1 of 0) en aantal effecten. journal gebruikt SQLite-volgorde binnen de database. Bij locked wordt precheck_pass pas samen met het effect gecommit. Het afzonderlijke events-log en de browsertrace tonen ook de tussentijdse poging. Bekijk run/browser.zip met playwright show-trace. run/receiver.sqlite bevat grants, effects, checkpoints en journal. waiting.json en engine.json zijn statusselecties uit n8n. De controle is een tweede lezing binnen dezelfde proefomgeving.
