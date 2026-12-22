from pathlib import Path
import json,html
P=Path(__file__).resolve().parent
cases=['split','shared','bypass','record','legacy','valid','wrong','readgap','late']
data={name+'/'+path.parent.name:json.loads(path.read_text()) for name in ['run','repeat'] for path in sorted((P/name).glob('*/trace.json'))}
assert len(data)==216
def tr(a,b):
    return '<span lang="nl">'+a+'</span><span lang="en">'+b+'</span>'
labels=[
('Eigen werkbestand per ontvanger','Separate work files'),
('Gedeeld werkbestand','Shared work file'),
('Gescheiden, HOLD genegeerd','Separate files, HOLD ignored'),
('Gedeeld, HOLD genegeerd','Shared file, HOLD ignored'),
('Intrekken via de werkdatabase','Stop via the work database'),
('Geen verzoek','No request'),
('Onbevoegde aanvrager','Unauthorised caller'),
('Laat verzoek na losse lezing','Late request after a single read'),
('Laat verzoek bij vergrendelde controle','Late request with the control lock held')]
rows=''
for i,case in enumerate(cases):
    selection=[v for k,v in data.items() if k.split('/')[1].startswith(case+'-')]
    assert len(selection)==24
    def ev(t,name):return next(x for x in t if x['event']==name)
    stop,={ev(t,'stop')['result'] for t in selection}
    hold=sum(ev(t,'GO')['result']=='HOLD' for t in selection)
    b=sum(ev(t,'final')['counts'][1] for t in selection)
    ac=sum(ev(t,'during')['counts'][0]+ev(t,'during')['counts'][2] for t in selection)
    css='class="win"' if case=='split' else 'class="warning"' if case in ('readgap','late') else ''
    rows+=f'<tr {css}><th scope="row">{tr(*labels[i])}<small>{case}</small></th><td>{stop}</td><td>{hold}/24</td><td>{ac}/48</td><td>{b}/24</td></tr>'
page="""<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Open Workbench · OW-DM-01 · HOLD</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f5ef;color:#183735;font:16px/1.53 system-ui,-apple-system,sans-serif}
html{--deep:#143b36;--ink:#183735;--soft:#516961;--line:#cbd6cc;--green:#006451;--rust:#903318}
main,header,footer{max-width:980px;width:92%;margin:auto}header,footer{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:22px 0}
.brand{font-weight:750;letter-spacing:-.4px;font-size:19px;display:flex;align-items:center;gap:10px}
header label{padding:6px 12px;border:1px solid #8da49a;cursor:pointer;font-size:14px;font-weight:650}
header label:first-of-type{border-radius:8px 0 0 8px}header label:last-of-type{border-radius:0 8px 8px 0}
input{position:absolute;left:-100vw}#nl:checked~header label[for=nl],#en:checked~header label[for=en]{background:var(--deep);color:white}
#nl:focus-visible~header label[for=nl],#en:focus-visible~header label[for=en]{outline:3px solid orange}
#nl:checked~main [lang=en],#en:checked~main [lang=nl],#nl:checked~footer [lang=en],#en:checked~footer [lang=nl]{display:none}
.hero{background:var(--deep);color:#fffdf6;padding:clamp(23px,5vw,53px);border-radius:18px}
.kicker,small,.mono{font:600 12px/1.5 ui-monospace,monospace;letter-spacing:.045em}
.kicker{color:#a7dfca;text-transform:uppercase}h1,h2{font:normal clamp(33px,5vw,53px)/1.07 Georgia,serif;letter-spacing:-.022em;margin:19px 0 16px}
h1{max-width:735px}h2{font-size:clamp(26px,4vw,36px)}p{max-width:78ch;margin:.7em 0}
.hero p{font-size:clamp(16px,2vw,19px);color:#e1efe8;max-width:69ch}
.stats{display:grid;grid-template-columns:repeat(3,1fr);margin:26px 0 5px;padding-top:20px;border-top:1px solid #4a756d;gap:14px}
.stats strong{display:block;color:#a6eacc;font:normal clamp(24px,4vw,39px)/1.2 Georgia,serif}
.stats div{font-size:14px}.stats div:nth-child(2) strong{color:#f4cd8e}
section{margin:35px 0}.note,footer,small{color:var(--soft)}.note,footer{font-size:14px}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
.box{padding:21px;border-radius:12px;background:white;border:1px solid var(--line)}
h3{margin:0;font-size:17px} .box p{font-size:15px;margin-bottom:0}
.flow{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:14px;margin:18px 0 2px;color:var(--soft)}
.flow b{display:block;font:600 23px/1.4 ui-monospace,monospace;color:var(--ink)}
.red{color:var(--rust)!important}.green{color:var(--green)!important} .scroll{overflow:auto}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:15px}th,td{text-align:right;border-bottom:1px solid var(--line);padding:11px 9px}
th:first-child,td:first-child{text-align:left}thead th{font-size:13px;font-weight:600;color:var(--soft);vertical-align:bottom}
tbody th{font-weight:570}small{display:block;font-weight:400}tr.win{background:#d7eee3}tr.warning{background:#f8eadd}
#trace{border-top:1px solid var(--line);padding-top:10px}.filters{display:flex;gap:16px;flex-wrap:wrap;margin:15px 0 12px}
.filters label{font-size:14px;flex:1;font-weight:600}select{font:inherit;background:white;color:var(--ink);border:1px solid #8da49a;border-radius:8px;padding:10px;display:block;width:100%;min-width:88px;margin-top:3px}
#log{font:14px/1.45 ui-monospace,monospace}#log td:nth-child(2){text-align:left}#log td:last-child{font-weight:600}#log td{padding:8px 6px}
#log tr.key{background:#e2ede6} #log tr.pause{background:#faebd8}
details{margin-top:12px}summary{cursor:pointer;font-weight:650}pre{overflow:auto;font-size:13px;max-height:440px;background:#f1f3ed;padding:10px}
a{color:var(--green)}footer{border-top:1px solid var(--line);flex-wrap:wrap}
@media(max-width:680px){.duo{grid-template-columns:1fr}.stats{gap:7px}.stats div{font-size:12px}.box{padding:16px}.filters{gap:8px}.hero{padding:21px}.brand{font-size:16px}header label{padding:5px 9px}table{font-size:13px}th,td{padding:8px 4px}thead th{font-size:12px}#log{font-size:12px}.filters label{font-size:12px}select{padding:9px 5px}header{padding:14px 0}.note{font-size:13px}}
@media print{body{background:white}header div:last-child,.filters,pre{display:none}.hero{background:white;color:var(--ink);padding:0}.hero p,.hero .kicker,.stats div strong,.stats div:nth-child(2) strong{color:var(--ink)}.box,tr,.hero{break-inside:avoid}.scroll{overflow:visible}section{margin:18px 0}}
</style></head>
<body><input type="radio" name="language" id="nl" checked><input type="radio" name="language" id="en">
<header><div class="brand"><svg width="26" height="31" viewBox="0 0 26 31" aria-hidden="true"><g fill="none" stroke="#006451" stroke-width="2.4" stroke-linejoin="round" transform="rotate(22 13 15)"><path d="M8 3H18Q18 10 13 10Q8 10 8 3ZM13 10V18"/><path fill="#006451" d="M6 17H20Q20 25 13 29Q6 25 6 17Z"/></g></svg>Open Workbench</div><div><label for="nl">NL</label><label for="en">EN</label></div></header>
<main><div class="hero"><div class="kicker">OW-DM-01 &nbsp; / &nbsp; v0.1 &nbsp; · &nbsp; 22 DEC 2026</div>
<h1>""" + tr('Kan Bob op HOLD terwijl Alice en Charlie doorgaan?','Can Bob’s delivery wait while Alice and Charlie receive theirs?') +"""</h1>
<p>"""+tr('Ja. Een apart proces legde de HOLD vast terwijl Bob de schrijflock nog bezat. De ontvanger controleerde die status bij GO. Alice en Charlie konden elk naar een eigen database schrijven.','Yes. A separate process committed a HOLD while Bob’s worker still held its write lock. The receiver checked that status at GO. Alice and Charlie could each write to a separate database.')+"""</p>
<div class="stats"><div><strong>24/24</strong>"""+tr('Alice tijdens de lock','Alice during the lock')+"""</div><div><strong>0/24</strong>"""+tr('Bob na alle pogingen','Bob after all attempts')+"""</div><div><strong>24/24</strong>"""+tr('Charlie tijdens de lock','Charlie during the lock')+"""</div></div></div>
<p class="note">"""+tr('Hoofdproef <b>split</b> · 12 vooraf bepaalde uitvoeringen en 12 nieuwe herhalingen. De twee reeksen gaven dezelfde tellingen.','Main test <b>split</b> · 12 planned trials and 12 fresh repeats. Both series produced the same counts.')+"""</p>
<section><h2>"""+tr('De eindstand verbergt wie moest wachten','The final count hides who had to wait')+"""</h2>
<p>"""+tr('Een apart leesproces telde eerst tijdens de lock en daarna na alle pogingen. De cijfers staan steeds in de volgorde Alice, Bob, Charlie.','A separate process counted deliveries while the lock was held and again after all attempts. Counts always follow the order Alice, Bob, Charlie.')+"""</p><div class="duo">"""
for (title,eng),counts,a,b in [(('Eén gedeelde werkdatabase','One shared work database'),'0 / 0 / 0','Beide geldige schrijfpogingen kregen SQLITE_BUSY. Ze slaagden pas na vrijgave bij een nieuwe poging.','Both valid writes returned SQLITE_BUSY. Each succeeded on retry after release.'),(('Een werkdatabase per bestemming','One work database per destination'),'1 / 0 / 1','Allebei waren ze al binnen toen Bob het GO-signaal kreeg. Een tweede schrijfproef bevestigde dat de lock nog vaststond.','Both deliveries were already present when Bob received GO. A second write probe confirmed the lock was still held.')]:
    page+='<article class="box"><h3>'+tr(title,eng)+'</h3><div class="flow"><div>'+tr('Tijdens de lock','During the lock')+'<b class="'+('red' if counts.startswith('0') else 'green')+'">'+counts+'</b></div><div>'+tr('Eindstand','Final count')+'<b>1 / 0 / 1</b></div></div><p>'+tr(a,b)+'</p></article>'
page+='</div></section>'
def section(n,e): return '<section><h2>'+tr(n,e)+'</h2>'
def p(n,e,css=''): return '<p class="'+css+'">'+tr(n,e)+'</p>'
page+=section('Waar ligt de laatste kans om te stoppen?','When is the last chance to stop?')
page+=p('In twee tegenproeven lieten we het intrekverzoek pas binnen na Bobs laatste positieve controle. Zijn levering was op dat moment nog niet opgeslagen. We hielden hem bewust langer stil dan de wachttijd van 50 ms voor concurrerende schrijvers.','In two challenges the request arrived after Bob’s last positive check. His delivery had yet to commit. We deliberately paused him longer than the 50 ms timeout for competing writers.')
page+='<div class="duo">'
for a,b,c,d in [
('Losse controle · readgap','Single read · readgap','24 keer werd HOLD opgeslagen. Bob leverde toch op grond van het eerdere besluit. Hier faalde de handhaving.','All 24 HOLDs committed. Bob still delivered on the earlier decision. Enforcement failed.'),
('Vastgehouden controle · late','Locked check · late','24 keer blokkeerde de laatste controle het intrekverzoek. Bob leverde. Pas de herpoging daarna kon HOLD vastleggen.','All 24 requests were blocked by the final control lock. Bob delivered. Only the subsequent retry committed a HOLD.')]:
    page+='<article class="box"><h3 class="red">'+tr(a,b)+'</h3>'+p(c,d)+'</article>'
page+='</div></section>'
page+=section('Negen varianten, twee meetreeksen','Nine designs across two series')
page+=p('Elke rij bundelt 12 + 12 uitvoeringen. De kolom A + C toont hoeveel van de 48 geldige leveringen tijdens Bobs lock al zichtbaar waren. Bob wordt geteld na alle pogingen.','Each row combines 12 + 12 trials. A + C counts how many of the 48 valid deliveries were visible during Bob’s lock. Bob is counted after all attempts.')
page+='<div class="scroll"><table><thead><tr>'+''.join('<th scope="col">'+tr(a,b)+'</th>' for a,b in [('Variant','Design'),('Eerste<br>verzoek','First<br>request'),('HOLD<br>bij GO','HOLD<br>at GO'),('A + C<br>tijdens','A + C<br>during'),('Bob<br>eind','Bob<br>final')])+'</tr></thead><tbody>'+rows+'</tbody></table></div>'
page+=p('HOLD betekent dat de tijdelijke blokkade is opgeslagen. BUSY betekent dat het verzoek vastliep. NONE is de controle zonder verzoek en REJECTED de afwijzing van de verkeerde aanvrager. In de twee late proeven kwam GO vóór het verzoek.','HOLD means a temporary block committed. BUSY means the request was obstructed. NONE is the no-request control and REJECTED is the refusal of an unauthorised caller. GO came before the request in both late tests.','note')+'</section>'
page+='<section id="trace"><h2>'+tr('Lees een uitvoering terug','Inspect a recorded trial')+'</h2>'
page+=p('Kies een opgeslagen spoor. Het overzicht gebruikt de ontvangstvolgorde van de coördinator. Alice en Charlie kregen allebei hun opdracht vóór de coördinator hun antwoorden las.','Select a saved trace. The display follows the coordinator’s receipt order. Both Alice and Charlie were sent their jobs before the coordinator read their replies.')
def picker(id,titles,items):
    return '<label>'+tr(*titles)+'<select id="'+id+'">'+''.join('<option>'+v+'</option>' for v in items)+'</select></label>'
page+='<div class="filters">'+picker('which',('Variant','Design'),cases)+picker('series',('Reeks','Series'),['run','repeat'])+picker('number',('Uitvoering','Trial'),['%02d'%i for i in range(1,13)])+'</div>'
page+='<noscript>'+tr('Open de HTML met JavaScript om afzonderlijke sporen te lezen.','Enable JavaScript to inspect individual traces.')+'</noscript>'
page+='<div class="mono" aria-live="polite" id="path"></div><div class="scroll"><table id="log"><thead><tr><th>Δ ms</th><th>'+tr('Proces · stap','Process · step')+'</th><th>'+tr('Waarneming','Observation')+'</th></tr></thead><tbody id="entries"></tbody></table></div>'
page+=p('Tijden zijn gemeten vanaf de ontvangst van Bobs eerste controle. Ze omvatten de ingebouwde pauzes. Een bevestiging volgt op de databasehandeling. De getoonde milliseconden zijn geen exacte committijden.','Times start when the coordinator receives Bob’s initial check. They include deliberate pauses. Acknowledgements follow database operations. These milliseconds are not exact commit times.','note')
page+='<details><summary>'+tr('Volledig spoor in JSON','Full JSON trace')+'</summary><pre id="raw"></pre></details></section>'
page+=section('Wat deze proef aantoont','What the test establishes')
page+=p('Bij de hoofdproef werd de oude opdracht opnieuw tegengehouden op HOLD v2. Na definitieve intrekking las een nieuw proces REVOKED v3 en weigerde dezelfde opdracht. Zonder intrekverzoek én bij een onbevoegd verzoek leverde Bob gewoon.','In the main design a stale retry was held again under HOLD v2. After final revocation, a fresh process read REVOKED v3 and denied the old job. Bob delivered normally with no request and with an unauthorised request.')
page+=p('De controle kon onafhankelijk van de vroege werklock schrijven. Later kon de ontvanger zelf de controlelock vasthouden. Wie bepaalt vanaf welk moment de intrekker moet wachten?','The controller could write independently of the early work lock. Later, the receiver could hold the control lock itself. Who decides when the person trying to stop the action must wait?')
page+=p('Lokale proef met Python 3.12.16 en SQLite 3.55.0. Een levering is één gecommitteerde rij. Identiteiten zijn testgegevens. De waarnemer draaide in een ander proces onder dezelfde beheerder. Er liep geen n8n-workflow of browser mee. De gekozen volgordes geven geen storingspercentage of algemene garantie.','Local test with Python 3.12.16 and SQLite 3.55.0. A delivery is one committed row. Identities are test fixtures. The observer ran in a separate process under the same administrator. No n8n workflow or browser participated. These orderings establish no general guarantee or failure rate.','note')
page+=p('De eerste offline controle miste een optie om SQLite-bestanden te openen. Na correctie zijn de oorspronkelijke gegevens opnieuw gelezen en is een tweede serie uitgevoerd. Het bewijsarchief bevat de twee versies en de controle op gewijzigde kopieën.','The first offline verifier lacked an option needed to open SQLite files. After that correction the original data were checked again and a second series was run. The evidence archive includes both verifier versions and the tests on altered copies.','note')
page+='</section></main><footer><div>Derk Kraai &amp; Astra · '+tr('Vraag van','Question by')+' Darz’ Morris</div><a href="https://github.com/derkkraai66/field-codex-3.0/tree/main/experiments/mission-022-n8n-playwright-v0.2">Mission 022 · GitHub ↗</a></footer>'
page+='<script type="application/json" id="evidence">'+json.dumps(data,separators=(',',':')).replace('<','\\u003c')+'</script>'
page+="""
<script>
const $=id=>document.getElementById(id);
const evidence=JSON.parse($('evidence').textContent);
function render(){
 const key=$('series').value+'/'+$('which').value+'-'+$('number').value,events=evidence[key];
 const en=$('en').checked;
 document.documentElement.lang=en?'en':'nl';
 $('path').textContent=key+'/trace.json';
 $('raw').textContent=JSON.stringify(events,null,2);
 const log=$('entries'); log.replaceChildren();
 const labels={locked:['Werklock','Work lock'],probe1:['Lockproef 1','Lock probe 1'],probe2:['Lockproef 2','Lock probe 2'],GO:['GO','GO'],stop:['Verzoek','Request'],attempt:['Levering','Delivery'],during:['Tijdens lock','During lock'],finish:['Afhandeling','Finish'],after:['Na vrijgave','After release'],retry:['Herpoging','Retry'],stop_retry:['Nieuw verzoek','Retry stop'],stale:['Oude opdracht','Stale job'],resolve:['Intrekking','Revocation'],restart:['Na herstart','After restart'],final:['Eindstand','Final count']};
 for(const e of events){
   const row=document.createElement('tr');
   const ms=(e.ns-events[0].ns)/1e6;
   let status=e.counts?e.gate+' · '+e.counts.join(' / '):e.result||'ACTIVE v1';
   if(e.event==='GO'||e.event==='during')row.className='key';
   if(e.event==='stop')row.className='pause';
   const who=({A:'Alice',B:'Bob',C:'Charlie',control:en?'Control':'Controle',observer:en?'Observer':'Lezer'})[e.who];
   for(const v of [ms.toFixed(2),who+' · '+labels[e.event][en?1:0],status]){
     const td=document.createElement('td');td.textContent=v;row.appendChild(td);
   }
   log.appendChild(row);
 }
}
for(const id of ['nl','en','which','series','number'])$(id).addEventListener('change',render);
render();
</script></body></html>"""
(P/(P.name+'.html')).write_text(page)
