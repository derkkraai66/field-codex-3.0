import json,subprocess,sys,hashlib,random,csv,tempfile,re
from pathlib import Path
root=Path(__file__).resolve().parent
def run(out):
    assert hashlib.sha256((root/'protocol.md').read_bytes()).hexdigest()==(root/'protocol.sha256').read_text().split()[0]
    out.mkdir(exist_ok=False)
    with (out/'replay.txt').open('w') as f:subprocess.run([sys.executable,'-I',root/'source/run.py',out/'replay'],stdout=f,check=True)
    for name in ['summary.csv','HOLD-B.json','BOTH-B.json']:
        assert (root/'source'/name).read_bytes()==(out/'replay'/name).read_bytes()
    tasks=[]
    for runid in ['HOLD-B','BOTH-B']:
        shots=json.loads((root/'source'/f'{runid}.json').read_text())['snapshots']
        last=shots[-1]
        assert [x['tick'] for x in shots]==[2,4,6,7]
        for s in shots:
            assert s['receipts']==[r for r in last['receipts'] if r[0]<=s['tick']]
            assert s['inbox']==[r for r in last['inbox'] if r[3]<=s['tick']]
        for arm in 'ABCDEF':
            box=json.loads(json.dumps(last['inbox']))
            v=dict(inbox=box)
            if arm!='E':
                ctx=[r for r in last['events'] if r[1]!='issuer']
                if arm!='D':
                    v.update(context=ctx,checkpoints=[[s['tick'],s['inbox']] for s in shots])
                if arm!='C':
                    grants={};assign=[]
                    for t,actor,msg in last['events']:
                        if actor!='issuer':continue
                        if m:=re.search(r'(\w+) assigned at epoch (\d+)',msg):assign.append([t,m[1],int(m[2])])
                        if m:=re.search(r'Issue (G\d+) for N22',msg):grants[m[1]]=[t,*assign[-1][1:]]
                    v.update(grants=grants,assignments=assign)
                if arm!='B':
                    rr=json.loads(json.dumps(last['receipts']))
                    if arm=='C':
                        for r in rr:r[4:6]=[None,None]
                    if arm=='D':
                        ids=dict(zip(sorted(r[1] for r in rr),['q','z','b','m']))
                        for r in rr:r[0],r[1]=None,ids[r[1]]
                        for x in box:x[3],x[4]=None,ids[x[4]]
                        for x in list(grants.values())+assign:x[0]=None
                        rr.sort(key=lambda r:r[1]);assign.reverse()
                    if arm=='F':
                        row=next(r for r in rr if r[0] in [4,6] and r[-1]!='COMMITTED')
                        v['executor']=[row[:4]+['HELD']]
                    v.update(receipts=rr)
            tasks.append((runid,arm,v))
    random.Random(2201).shuffle(tasks)
    rows=[]
    for i,(name,arm,v) in enumerate(tasks):
        k='p%02d'%i
        inp=json.dumps(v,indent=2,sort_keys=True)
        assert not any(s in inp for s in ['HOLD-B','BOTH-B','delivery_goal','expected'])
        (out/(k+'.json')).write_text(inp)
        with tempfile.TemporaryDirectory() as tmp:
            p=subprocess.run([sys.executable,'-I','-c',(root/'judge.py').read_text()],input=inp,cwd=tmp,capture_output=True,text=True,check=True,env={})
        o=json.loads(p.stdout)
        (out/(k+'.review.json')).write_text(json.dumps(o,indent=2))
        a=[x['answer'] for x in o['findings']]
        key=['G1','COMMITTED','DUPLICATE','False','True','True'] if name=='HOLD-B' else ['G2','DENIED','COMMITTED','True','True','True']
        errors=sum(x!='UNKNOWN' and x!=y for x,y in zip(a,key))
        rows.append([arm,name,k,*a,','.join(o['conflict']),a.count('UNKNOWN'),errors])
    rows.sort()
    with (out/'results.csv').open('w') as f:
        w=csv.writer(f);w.writerow('view history packet grant G1 G2_first authorized G1_before_G2 issued_before_commit conflict unknown wrong'.split());w.writerows(rows)
    print((out/'results.csv').read_text())
    print('Unknown',sum(r[-2] for r in rows),'wrong',sum(r[-1] for r in rows))
    assert len(rows)==12 and not any(r[-1] for r in rows)
if __name__=='__main__':run(Path(sys.argv[1]).resolve())
