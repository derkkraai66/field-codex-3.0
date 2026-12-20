#!/usr/bin/env python3
"""Validate the data and create a local-file compatible JS mirror and optional standalone HTML."""
import json, pathlib, sys
from urllib.parse import urlparse
root=pathlib.Path(__file__).resolve().parents[1]
d=json.loads((root/'data/register.json').read_text(encoding='utf-8'))
keys={'id','title','version','date','group','type','status','quality','summary','question','expectations','observations','interpretations','hypotheses','claims','limitations','code','evidence','followup','sources','related','tags','verdict'}
ids=[r['id'] for r in d['records']]
assert len(ids)==len(set(ids)), 'Duplicate dossier IDs'
for r in d['records']:
    assert keys <= r.keys(), r['id']
    for k,m in [('group','groups'),('type','types'),('status','statuses'),('quality','qualities')]:
        assert r[k] in d[m], (r['id'],k)
    for k in ['expectations','observations','interpretations','hypotheses','claims','limitations','followup','related','tags']:
        assert isinstance(r[k],list) and all(isinstance(x,str) for x in r[k]),(r['id'],k)
    for k in ['sources','code','evidence']:
        assert isinstance(r[k],list)
        for link in r[k]:
            assert link['label'] and urlparse(link['url']).scheme=='https', (r['id'],link)
    assert all(x in ids for x in r['related']),r['id']
    if r['status']=='not-executed':
        assert not(r['observations'] or r['interpretations'] or r['claims'] or r['evidence'] or r['verdict']),r['id']
    if r['status']=='not-applicable':
        assert not(r['observations'] or r['evidence'] or r['verdict']),r['id']
data='window.OW_REGISTER = '+json.dumps(d,ensure_ascii=False,indent=2).replace('</','<\\/')+';\n'
(root/'data/register.js').write_text(data,encoding='utf-8')
if len(sys.argv)>1:
    html=(root/'index.html').read_text(encoding='utf-8')
    html=html.replace('<link rel="stylesheet" href="assets/style.css">','<style>\n'+(root/'assets/style.css').read_text(encoding='utf-8')+'\n</style>')
    html=html.replace('<script src="data/register.js"></script>','<script>\n'+data+'\n</script>')
    html=html.replace('<script src="assets/app.js"></script>','<script>\n'+(root/'assets/app.js').read_text(encoding='utf-8')+'\n</script>')
    pathlib.Path(sys.argv[1]).write_text(html,encoding='utf-8')
print(f"OK: {len(ids)} unieke dossiers, geldige referenties en statusinvarianten.")
