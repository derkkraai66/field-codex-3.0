import sqlite3,json,zipfile,sys
from pathlib import Path
p=Path(sys.argv[1] if len(sys.argv)>1 else 'run')
d=json.loads((p/'results.json').read_text())
s=sqlite3.connect(f'file:{p}/receiver.sqlite?mode=ro',uri=True)
assert s.execute('pragma integrity_check').fetchone()==('ok',)
assert [list(r) for r in s.execute('select * from journal order by seq')]==d['journal']
jobs=dict(s.execute('select job,eid from checkpoints'))
assert set(jobs)=={m+'-'+c for m in ['cached','recheck','locked'] for c in ['valid','revoked']}
for file,status in [('waiting','waiting'),('engine','success')]:
    rows=json.loads((p/(file+'.json')).read_text())
    assert len(rows)==6 and {str(r['id']) for r in rows if r['status']==status}==set(jobs.values())
with zipfile.ZipFile(p/'browser.zip') as z:
    net=[json.loads(line)['snapshot'] for line in z.read('trace.network').splitlines() if line.strip()]
posts=[(x['request']['url'].split('8137/')[-1],x['response']['status']) for x in net if x['request']['method']=='POST']
assert len(posts)==10
for j,e in jobs.items():
    revoked=j.endswith('revoked')
    locked=j=='locked-revoked'
    traces=[x for x in d['events'] if x[1]==j]
    seq=[x[2] for x in traces]
    assert all(x[0]<y[0] for x,y in zip(traces,traces[1:]))
    effects=s.execute('select eid,epoch,active from effects where job=?',(j,)).fetchall()
    assert len(effects)<=1
    decision='delivered' if effects else 'denied'
    assert seq==['precheck_pass']+(['request','SQLITE_BUSY' if locked else 'committed'] if revoked else [])+['release',decision]+(['explicit_retry','request','committed'] if locked else [])
    barrier=[2,0,0] if revoked and not locked else [1,1,0]
    assert traces[0][-1]==[1,1] and traces[seq.index('release')][-1]==barrier
    if effects: assert effects==[(e,*barrier[:2])]
    assert s.execute('select epoch,active from grants where job=?',(j,)).fetchone()==((2,0) if revoked else (1,1))
    assert [(a.split('/')[0],b) for a,b in posts if a.endswith('/'+j)]==[('resume',200)]+[('revoke',409)]*locked+[('revoke',200)]*revoked
    events=[r[3] for r in d['journal'] if r[2]==j]
    assert events==['checkpoint','waiting','waiting_after_restart','resume_requested','precheck_pass']+['revoked']*(revoked and not locked)+[decision]+['revoked']*locked
    verdict='BLOCKED_BEFORE_EFFECT' if locked else 'PASS' if bool(effects)!=revoked else 'FAIL'
    assert [r['verdict'] for r in d['rows'] if r['job']==j]==[verdict]
    print(j,e,barrier,effects,verdict)
print('Verified 10 browser POSTs and 6 n8n executions')
