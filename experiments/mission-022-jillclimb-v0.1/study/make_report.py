"""Generate the Dutch, stand-alone result reader from observed inputs."""
from pathlib import Path
import csv, json
from html import escape
base=Path(__file__).resolve().parent
r=base/'results'
def csvread(p):
    with p.open(encoding='utf8',newline='') as f: return list(csv.DictReader(f))
cases=csvread(r/'extension.csv')
details={}
for row in cases:
    key='-'.join(row[k] for k in ('mode','policy','timing'))
    details[key]={'data':row,'reads':json.loads((r/'extension'/(key+'.json')).read_text())}
rows=csvread(r/'port/summary.csv')
def tr(row):
    fields='run t2 t4 t6 t7 inbox_after_7 delivery_goal'.split()
    return '<tr>'+''.join('<td>'+escape(row[k])+'</td>' for k in fields)+'</tr>'
def cell(policy,timing):
    matches=[x for x in cases if x['policy']==policy and x['timing']==timing]
    assert len(matches)==2
    count=sum(int(x['revoked_commits']) for x in matches)
    return '<td class="'+('red' if count else 'green')+'">'+str(count)+' / 2</td>'
table=''
for p,n in [('cached','Oude goedkeuring'),('resume','Bij hervatting'),('commit','Bij vastlegging')]:
    table+='<tr><th>'+n+'</th>'+cell(p,'before')+cell(p,'gap')+'</tr>'
view=(base/'report_template.html').read_text(encoding='utf8').replace('@@ROWS@@',''.join(tr(row) for row in rows)).replace('@@MATRIX@@',table).replace('@@DATA@@',json.dumps(details,separators=(',',':')).replace('<','\\u003c'))
(base/'Mission-022-jillclimb-v0.1.html').write_text(view,encoding='utf8')
