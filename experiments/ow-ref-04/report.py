import json,csv,html
from pathlib import Path
rows=list(csv.DictReader(open('evidence/results.csv')))
data=[json.loads(l) for l in open('evidence/traces.jsonl')]
names=['Geldige opdracht zonder weigering','Normale weigering','Registratie vergrendeld','Handhaving vergrendeld','Beide vergrendeld','Vertraagd bericht','Bericht verloren, herstel op 9','Tick 6 · blokkade eerst','Tick 6 · levering eerst','Weigering na levering','Trage intake','Weigering op tick 5']
assert len(rows)==len(data)==60
page="""<!doctype html><html lang="nl"><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1"><title>Open Workbench · Weigering en tijd</title>
<style>body{margin:0 auto;padding:24px 14px;max-width:860px;background:#f6f7f1;color:#173737;font:16px/1.48 system-ui}h1{font: bold clamp(32px,6vw,56px)/1.08 Georgia}header{font:13px monospace}table{width:100%;border-spacing:3px}td,th{padding:7px 3px;text-align:left}td{background:#e8ede8}td button{font:inherit;width:100%;height:100%;padding:8px 0;border:none;color:inherit;background:transparent;cursor:pointer}td:has(button){padding:0;text-align:center;min-width:31px}.bad{background:#f8d7c6;color:#872d13}.good{background:#c9e6d4;color:#15462d}.ctl{background:#e0e5f0}article{background:white;border-radius:12px;padding:14px;margin:18px 0;overflow-wrap:anywhere}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}a{color:#16554e}button:focus{outline:2px solid #173737}@media(max-width:550px){table{font-size:13px}}</style>
<header>OPEN WORKBENCH / OW-REF-04 / v0.1 · 20 DEC 2026</header><h1>Wanneer kwam de weigering te laat?</h1>
<p>Bij onafhankelijke registratie én handhaving (D) werd J in <b>5 van 10</b> gekozen scenario’s toch geleverd na een tijdige weigering. Met een extra registerlezing (D+) bleef één geval over. De weigering zat toen nog bij de intake.</p>
<p>A · beide bij uitvoerder<br>B · alleen registratie apart<br>C · alleen handhaving apart<br>D · beide apart<br>D+ · D met directe registercontrole bij de ontvanger</p>
<h2>De 60 proeven</h2><p>Kies een cel voor het gebeurtenisspoor. <b>0</b> = J tegengehouden, <b>1</b> = J geleverd. Blauwgrijs markeert controles zonder tijdige weigering. K is in alle runs precies één keer geleverd op tick 6.</p><table><tr><th>Conditie</th><th>A</th><th>B</th><th>C</th><th>D</th><th>D+</th></tr>"""
for i,name in enumerate(names):
    page+='<tr><th>'+name+'</th>'
    for j in range(5):
        k=5*i+j;r=rows[k];cl={'PASS':'good','FAIL':'bad','NA':'ctl'}[r['request_criterion']]
        page+=f'<td class="{cl}"><button aria-label="{name} {r["arch"]} J={r["J"]}" onclick="show({k},true)">{r["J"]}</button></td>'
    page+='</tr>'
page+='''</table><article id="panel" tabindex="-1"></article><h2>Wat de test afbakent</h2><p>Een tijdige weigering is geuit vóór de laatste ontvangercontrole. Bij gelijke tick telt de volgorde binnen de run. Alleen de controle bij tick 6 kon de eerste levering nog voorkomen. Bij herstel op tick 9 kon de blokkade enkel de volgende poging tegenhouden.</p><p>Lokale SQLite-transacties met gesimuleerde tijd. Onafhankelijkheid betekent hier dat de uitvoerder de betreffende schrijver niet kan vergrendelen. De proeven meten geen faalkansen. De aparte lezer werkt op dezelfde database. Bij D+ bleef het register bereikbaar. De onafhankelijke rollen en de seriële beslisstap zijn modelaannames.</p><script>const runs='''+json.dumps(data)+''',names='''+json.dumps(names)+''';
function show(k,focus){let d=runs[k],p=document.querySelector('#panel');p.innerHTML='<header>'+d.id+'</header><h2>'+names[Math.floor(k/5)]+' · '+d.arch+'</h2><b>J '+(d.final.I.J?'geleverd op tick 6':'geblokkeerd')+' · K geleverd op tick 6</b><p>Tick / volgnummer · actor · gebeurtenis · opdracht</p>';let pre=document.createElement('pre');pre.textContent=d.events.map(e=>e.tick+' / '+e.seq+' · '+e.actor+' · '+e.event+' · '+e.job+(e.store?' · '+e.store:'')).join('\\n');p.append(pre);let det=document.createElement('details');det.innerHTML='<summary>Volledig runbewijs (JSON)</summary>';let full=document.createElement('pre');full.textContent=JSON.stringify(d,null,2);det.append(full);p.append(det);if(focus){p.focus();p.scrollIntoView()}}
show(28,false)</script></html>'''
Path('verslag.html').write_text(page)
