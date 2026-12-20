import json,sys,subprocess,csv
from pathlib import Path
p=Path(sys.argv[1])
def judge(v):
    return [x['answer'] for x in json.loads(subprocess.check_output([sys.executable,'-I','judge.py'],input=json.dumps(v),text=True))['findings']]
for r in csv.DictReader((p/'results.csv').open()):
    v=json.loads((p/(r['packet']+'.json')).read_text())
    a=judge(v)
    for k in ('receipts','assignments','context','checkpoints'):
        if k in v:v[k].reverse()
    assert a==judge(v)
    if r['view']=='F':
        v.pop('executor')
        assert 'UNKNOWN' not in judge(v)
    if r['view']=='A' and r['grant']=='G2':
        v['grants']['G2'][0]=8
        assert judge(v)[3:6:2]==['False','False']
        v['grants']['G2'][0]=5
        v['grants']['G2'][1]='Alice'
        assert judge(v)[3]=='False'
    if r['view'] in 'BE' and r['grant']=='G2':
        assert a[2]=='UNKNOWN'
        # Two histories agree on every visible row. Earlier noncommit leaves inbox unchanged.
        h=json.loads((p/'p10.json').read_text())
        assert h['inbox']==v['inbox'] and judge(h)[2]=='COMMITTED'
        h['receipts'].append([5.5,'extra','Bob','G2','Bob',2,'UP','HELD'])
        assert judge(h)[2]=='HELD' and all(h[k]==v[k] for k in v if k not in ('context','checkpoints','assignments'))
        for k in ('context','checkpoints','assignments'):
            if k in v:assert h[k]==v[k][::-1]
print('PASS: 12 order reversals, 2 conflict removals, late issuance, wrong recipient, 2 hidden earlier-offer comparisons. Extra offer uses a synthetic intermediate time outside the original schedules.')
