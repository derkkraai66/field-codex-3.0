"""Rebuild the offline Dutch report using this package's recorded data."""
from pathlib import Path
import json,csv,sys
from collections import Counter

root=Path(__file__).resolve().parent
tpl=(root/'report.html.in').read_text(encoding='utf-8')
worlds=[json.loads(line) for line in (root/'run'/'worlds.jsonl').read_text().splitlines()]
counts={}
for w in worlds:
    w['outcomes']={'mixed':{},'sync':{}}
with (root/'pairs.csv').open(encoding='utf-8') as fp:
    for row in csv.DictReader(fp):
        mode=row['clock']
        w=worlds[int(row['id'])]
        time=int(row['E'])
        w['outcomes'][mode][row['wait']]=[time,*[int(row[k]) if row[k] else None for k in ('source_26','local_26')]]
        group=counts.setdefault((mode,int(row['wait'])),Counter())
        group[row['order']]+=1
        for arm in ['source_hold','local_hold']:
            group[arm]+=int(row[arm])
table=''
for (mode,wait),group in sorted(counts.items()):
    title='Verschillend' if mode=='mixed' else 'Gelijk'
    cells=[title,wait]+[group[key] for key in ('earlier','same','later','source_hold','local_hold')]
    css=' class="selected"' if mode=='mixed' and wait==4 else ''
    table+='<tr'+css+'>'+''.join('<td>'+str(c)+'</td>' for c in cells)+'</tr>'
live=''
for line in (root/'live'/'run'/'events.jsonl').read_text().splitlines():
    rec=json.loads(line)
    x={e['action']:e for e in rec['events']}
    a=x['return']
    b=x.get('commit')
    margin='–'
    if a['value'][2] is False:
        state='Geldig'
    elif b is None:
        state='Gestopt'
    elif a['hi_ns']<b['lo_ns']:
        state='Eerder'
        margin=(b['lo_ns']-a['hi_ns'])//1000/1000
    elif a['lo_ns']>b['hi_ns']:
        state='Later'
        margin=(a['lo_ns']-b['hi_ns'])//1000/1000
    else:
        state='Onbekend'
    values=[rec['job'],state,str(margin).replace('.',','),b['value'] if b else '–']
    live+='<tr>'+''.join('<td>'+str(v)+'</td>' for v in values)+'</tr>'
if len(worlds)!=512 or len(counts)!=8 or live.count('<tr>')!=50:
    raise ValueError('incomplete input')
output=tpl.replace('__DATA__',json.dumps(worlds,separators=(',',':'))).replace('__LIVE__',live).replace('__TABLE__',table)
with Path(sys.argv[1]).open('x',encoding='utf-8',newline='') as fp:
    fp.write(output)
