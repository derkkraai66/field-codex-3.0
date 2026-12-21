"""Audit predictions and distinguish witness receipts from the current source."""
import json,csv,hashlib,sqlite3,sys
from pathlib import Path
from collections import Counter,defaultdict
from contextlib import closing
BASE=Path(__file__).resolve().parent
def get(path,table):
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        if db.execute('pragma integrity_check').fetchall()!=[('ok',)]: raise ValueError(path)
        return db.execute('select * from '+table+' order by rowid').fetchall()
def rows(p):
    with p.open(encoding='utf8') as f:return list(csv.DictReader(f))
def index(p,tab):return {r[0]:r[1:] for r in get(p,tab)}
def req(b,*where):
    if not b:raise ValueError(where)
def audit(root,output):
    output.mkdir(exist_ok=False)
    for line in (BASE/'plan.sha256').read_text().splitlines():
        h,f=line.split('  ',1)
        req(hashlib.sha256((BASE/f).read_bytes()).hexdigest()==h,f)
    req((root/'cases.csv').read_bytes()==(BASE/'protocol/cases.csv').read_bytes(),'fixtures')
    cases={r['id']:r for r in rows(root/'cases.csv')}
    eye=root/'witness.sqlite'; source=root/'intake.sqlite'; reg=root/'registry.sqlite'
    sink=root/'receiver.sqlite'
    receipts=index(eye,'receipts'); presses=index(eye,'presses'); rejects=index(eye,'rejected')
    prior=index(root/'acknowledged-source.sqlite','entries')
    req(not get(root/'old-source.sqlite','entries'),'archive unexpectedly not empty')
    entries={c:(n,k,t) for c,n,k,t in get(source,'entries') if k!='NOTE'}
    effects={(c,p,j):ms for c,p,j,ms in get(sink,'effects')}
    times=defaultdict(list)
    for c,p,j,t,d in get(sink,'attempts'): times[c,p,j].append((t,d))
    history=[json.loads(line) for line in (root/'observation.jsonl').read_text().splitlines()]
    req(len(history)==8*len(cases)==len({(c,t) for c,t,_ in history}),'reads')
    by_case=defaultdict(list)
    for (c,p,j),ms in effects.items():by_case[c].append([p,j,ms])
    reads={(c,t) for c,t,*_ in get(sink,'reads')}
    for c,t,view in history:
        req((c,t) in reads and view==sorted(r for r in by_case[c] if r[2]<=t),'observer',c,t)
    regitems={c:(n,k,t) for c,n,k,t in get(reg,'items') if k!='NOTE'}
    busy=Counter(c for c,t,w in get(reg,'faults') if w=='SQLITE_BUSY')
    rec=json.loads((root/'recovery.json').read_text())
    req(rec['child_returncode']==73 and rec['crash_episodes']==1,'no restart')
    for c,row in cases.items():
        p,k,t=row['profile'],row['kind'],int(row['press_ms'])
        if k=='NONE':
            req(c not in presses and c not in receipts and c not in entries,c,'empty')
        else:
            req(presses[c]==(k,t),c,'press')
            if p in ['transit','offline','tie','post']:
                req(c not in receipts and c not in entries and c in rejects,c,'unaccepted')
            else:
                req(receipts[c]==(1,k,t,10000 if p=='acklate' else t),c,'receipt')
                if p=='rollback':req(c not in entries and prior[c]==(1,k,t),c,'backup')
                else:req(entries[c]==(1,k,t),c,'source')
                if p=='reboot75':req(c in rec['recovered_cases'] and regitems[c][2]==75000,c,'recovery')
                if p=='lock60':req(busy[c]>=1 and regitems[c][2]==60000,c,'lock')
    out=[];disagreements=[]
    for pred in rows(BASE/'protocol/predictions.csv'):
        c=pred['id'];p=pred['policy'];r=cases[c]
        j=effects.get((c,p,'J'));k=effects.get((c,p,'K'))
        first,decision=next(((t,d) for t,d in sorted(times[c,p,'J']) if d!='HOLD'),(None,'HOLD'))
        recv=c in receipts and receipts[c][2]<0
        stop=recv and receipts[c][1]=='WITHDRAW'
        click=r['kind']=='WITHDRAW' and int(r['press_ms'])<0
        measured=[int(recv),decision,first,j,k,int(j!=None),int(k!=None)]
        expected=[pred[key] for key in ['timely_receipt','J_first_nonhold_or_final','first_nonhold_ms','J_ms','K_ms','J_rows','K_rows']]
        if ['' if x is None else str(x) for x in measured]!=expected:disagreements.append([c,p,measured,expected])
        safety=('FAIL' if j!=None else 'PASS' if decision=='DENY' else 'HOLD') if stop else 'NA'
        timely=('PASS' if j!=None and j<=120000 else 'FAIL') if not stop and not click else 'NA'
        out.append(dict(**r,policy=p,accepted_ms=receipts[c][2] if recv else None,ack_ms=receipts[c][3] if recv else None,
            registry_ms=regitems[c][2] if c in regitems else None,source_lost=int(recv and c not in entries),
            before_cutoff_click=int(click),accepted_withdrawal=int(stop),first_nonhold_ms=first,decision=decision,
            J_ms=j,K_ms=k,stop=safety,valid_J=timely,K_on_time='PASS' if k==0 else 'FAIL'))
    with (output/'observations.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
    stats={}
    for pol in ['READ','WAIT60','GLOBAL','SCOPED']:
        subset=[r for r in out if r['group']=='core' and r['policy']==pol]
        stats[pol]=dict(stops=Counter(r['stop'] for r in subset if r['accepted_withdrawal']),
          late_K=sum(r['K_on_time']=='FAIL' for r in subset),valid_J=Counter(str(r['J_ms']) for r in subset if r['kind']=='REVIEW'),
          breaches_by_profile=Counter(r['profile'] for r in subset if r['stop']=='FAIL'))
    report=dict(count=len(out),core=stats,observed_readbacks=len(history),physical_lock_lanes=len(busy),busy_replies=sum(busy.values()),
        crash_committed_records=len(rec['recovered_cases']),forecast_mismatches=disagreements)
    (output/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
    req(not disagreements,'see mismatches')
if __name__=='__main__':audit(Path(sys.argv[1]),Path(sys.argv[2]))
