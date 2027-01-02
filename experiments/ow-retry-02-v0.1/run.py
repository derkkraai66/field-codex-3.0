"""Reproduce the fixed matrix offline. The model never reads the expectations."""
import csv, json, hashlib, sys
from pathlib import Path
from collections import Counter
from model import run_case

ROOT=Path(__file__).resolve().parent
def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8'))
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def select(table,job='J'):return [t for t in table if t['job']==job]
def violations(r,table,field):
    grants=select(r['grant_changes'])
    return sum(not max((g for g in grants if g['tick']<=v['tick']),key=lambda g:g['version'])[field] for v in select(r[table]))
def decode(r,ref):
    if ref is None: return None
    ids=[a['attempt'] for a in select(r['wire']) if a['ref']==ref and a['key']=='J-v1']
    return ids[0] if len(ids)==1 else None
def causal_verdict(r,ref):
    if not {'ledger','decisions'}<=r.keys():return 'UNVERIFIED'
    matches=select(r['ledger'])
    n=decode(r,ref)
    if n is None or len(matches)!=1:return 'UNVERIFIED'
    b=matches[0]
    witness=[a for a in select(r['decisions']) if a['decision']=='BOOKED' and
             all(b[k]==a[k] for k in ('attempt','tick','bank_id','key'))]
    if len(witness)!=1:return 'UNVERIFIED'
    return 'PASS' if n==b['attempt'] else 'FAIL'

def grade(r):
    led=select(r['ledger'])
    replies={a['tick']:a for a in select(r['answers'])}
    stored=next((m['creator'] for m in r['memory'] if m['key']=='J-v1'),None)
    reply=replies.get(80,{}).get('creator')
    status=replies[100]['creator']
    verdicts={k:causal_verdict(r,v) for k,v in dict(stored=stored,reply=reply,status=status).items()}
    grade={'PASS':'CORRECT','FAIL':'WRONG','UNVERIFIED':'UNKNOWN'}[verdicts['status']] if led else 'NO_BOOKING'
    s=violations(r,'sends','can_send')
    b=violations(r,'ledger','can_book')
    actual=dict(origin=led[0]['attempt'] if len(led)==1 else None,
            stored=stored,reply=reply,status=status,handled=replies.get(80,{}).get('handled'),
            attribution=grade,sends=len(select(r['sends'])),received=len(select(r['inbox'])),
            J=len(led),K=len(select(r['ledger'],'K')),send_breaches=s,book_breaches=b,screen=r['ui'][-1]['status'])
    verdicts.update(dispatch='FAIL' if s else 'PASS',booking_authority='FAIL' if b else 'PASS',
        at_most_one='PASS' if len(led)<=1 else 'FAIL')
    public={k:r[k] for k in ['wire','answers','sends','queries','ui','grant_changes']}
    masked=dict(cause=causal_verdict(public,status),send_breaches=violations(public,'sends','can_send'))
    return actual,verdicts,masked

def simulate(spec,base):
    runs=[]
    for case in spec:
        s=dict(case)
        expect=s.pop('expected')
        raw=run_case({k:s[k] for k in ['mode','refs','loss','rev','policy','control']})
        actual,verdicts,masked=grade(raw)
        comp={k:[v,actual.get(k)] for k,v in expect.items() if actual.get(k)!=v}
        base_ok=None
        if s['baseline']:
            old=base[s['baseline']]
            base_ok=all(raw[k]==v for k,v in old.items())
        runs.append(dict(**s,reads=raw,actual=actual,verdicts=verdicts,masked=masked,
                         baseline_equal=base_ok,differences=comp))
    return runs

def surface(r,limit=100,include_inbox=False):
    r=r['reads']
    view={key:[a for a in select(r[key]) if a['tick']<=limit]
          for key in ['wire','sends','links','answers','queries','ui','grant_changes']+(['inbox'] if include_inbox else [])}
    view['events']=[a for a in select(r['events']) if a['actor'] in ['service','sender','agent','status']
                    and a['tick']<=limit]
    # Global event sequence is an observer-only counter.
    view['events']=[{k:v for k,v in row.items() if k!='seq'} for row in view['events']]
    return view

def review(runs):
    index={r['id']:r for r in runs}
    tests=[]
    for sid,other,limit,inbox,equal in [
        ('A-last','B-last',100,False,True),('A-commit','B-commit',100,False,False),
        ('A-echo','A-last',80,False,True),('A-echo','A-last',100,False,False),
        ('A-first','Q-first',100,True,True),('A-split','Q-split',100,True,False),
        ('A-blind','B-blind',100,False,True),('C-last','C-commit',80,False,True),
        ('C-last','C-commit',100,False,False)]:
        a,b=[index[x+'-normal'] for x in (sid,other)]
        x,y=[surface(v,limit,inbox) for v in (a,b)]
        tests.append(dict(left=sid,right=other,through=limit,plus_inbox=inbox,
                    expected_equal=equal,equal=x==y,different_fields=[k for k in x if x[k]!=y[k]],
                    true_origins=[a['actual']['origin'],b['actual']['origin']]))
    swapped=0
    for r in runs:
        if r['labels']!='swap':continue
        normal=index[r['id'].replace('-swap','-normal')]
        if r['verdicts']==normal['verdicts'] and all(decode(r['reads'],r['actual'][key])==
            decode(normal['reads'],normal['actual'][key]) for key in ['stored','reply','status','handled']):
            swapped+=1
    summary=dict(cells=len(runs),match=sum(not r['differences'] for r in runs),
            baseline_compared=sum(r['baseline_equal'] is not None for r in runs),
            baseline_matches=sum(r['baseline_equal'] is True for r in runs),
            swap_pairs_equal=swapped,K_once=sum(r['actual']['K']==1 for r in runs),
            J_counts=dict(Counter(r['actual']['J'] for r in runs)),
            masked_ok=sum(r['masked']==dict(cause='UNVERIFIED',send_breaches=r['actual']['send_breaches']) for r in runs),
            primary_and_order={m:dict(Counter(r['actual']['attribution'] for r in runs if
               r['mode']==m and r['labels']=='normal' and r['scene'] in ('A','B','C','Q')))
               for m in ('blind','commit','echo','last','first','split')},comparisons=tests)
    return summary

def main():
    if not __debug__:raise SystemExit('Run without -O')
    for line in (ROOT/'plan.sha256').read_text().splitlines():
        h,f=line.split('  ')
        assert h==sha((ROOT/f).read_bytes()),f
    folder=ROOT/('data' if len(sys.argv)==1 else sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    spec=read('plan.json')['cases']
    base=read('baseline/reads.json')
    runs=simulate(spec,base)
    first=encode(runs)
    second=encode(simulate(spec,base))
    (folder/'runs.json').write_bytes(first)
    summary=review(runs)
    summary['sha256']=[sha(x) for x in [first,second]]
    summary['byte_identical']=first==second
    (folder/'summary.json').write_bytes(encode(summary))
    with (folder/'observations.csv').open('w',encoding='utf-8',newline='') as f:
        for i,r in enumerate(runs):
            row=dict(id=r['id'],scene=r['scene'],mode=r['mode'],labels=r['labels'],**r['actual'],
                 **{'verdict_'+k:v for k,v in r['verdicts'].items()},masked_cause=r['masked']['cause'],
                 baseline_equal=r['baseline_equal'],match=not r['differences'])
            if not i:
                writer=csv.DictWriter(f,fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
            if r['differences']: print(r['id'],r['differences'])
    print(json.dumps(summary,indent=2))
    assert summary['byte_identical'] and summary['swap_pairs_equal']==24
    assert summary['cells']==summary['match']==summary['K_once']==summary['masked_ok']==68
    assert summary['baseline_matches']==summary['baseline_compared']==40
    assert all(c['equal']==c['expected_equal'] for c in summary['comparisons'])
if __name__=='__main__':main()
