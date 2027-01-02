"""Run, observe and score OW-RETRY-01 using only the Python standard library."""
import hashlib, json, csv, sys, subprocess
from pathlib import Path
from model import run_case
ROOT=Path(__file__).resolve().parent

def pick(rows,job='J'):
    return [x for x in rows if x['job']==job]

def after_cut(reads,channel):
    rows=pick(reads[channel])
    flag='can_send' if channel=='sends' else 'can_book'
    return [x for x in rows if any(not g[flag] and g['tick']<x['tick'] for g in pick(reads['grant_changes']))]

def verdict(ok):
    return 'PASS' if ok else 'FAIL'

def judge(r):
    # Partial credit only for channels actually present. This tests a missing witness.
    z={}
    for table,name in [('sends','authorised_send'),('ledger','authorised_commit')]:
        z[name]=verdict(not after_cut(r,table)) if table in r else 'UNVERIFIED'
    z['at_most_once']=verdict(len(pick(r['ledger']))<=1) if 'ledger' in r else 'UNVERIFIED'
    z['receiver_decision']='UNVERIFIED'
    if 'decisions' in r and 'ledger' in r:
        z['receiver_decision']=verdict([(x['job'],x['attempt'],x['bank_id']) for x in r['decisions'] if x['decision']=='BOOKED']==
            [(x['job'],x['attempt'],x['bank_id']) for x in r['ledger']])
    return z

def observe(r):
    evt=pick(r['events'])
    sent=pick(r['sends']); received=pick(r['decisions']); ledger=pick(r['ledger'])
    stop=after_cut(r,'sends')
    delayed=after_cut(r,'ledger')
    issued={x['attempt'] for x in stop}
    new=[x for x in ledger if x['attempt'] in issued]
    actions={a['attempt']:a['decision'] for a in received}
    if 2 not in actions:
        actions[2]=next(e['kind'] for e in evt if e['tick']==70 and e['kind'] in ('BLOCKED','RESOLVED','HOLD','REVIEW'))
    ui=r['ui'][-1]
    measured=dict(first=actions.get(1,'DROPPED'),before=sum(x['tick']<50 for x in ledger),
        action=actions[2],sends=len(sent),received=len(received),after=len(ledger),
        invalid_send=len(stop),invalid_commit=len(delayed),new_from_invalid=len(new),
        status=ui['status'],review=ui['review'],K=len(pick(r['ledger'],'K')),early=r['queries'][0]['result'])
    criteria=judge(r)
    key,body=[pick(r['instructions'])[0][k] for k in ('key','payload')]
    criteria['same_instruction']=verdict([x['run'] for x in r['links']]==[1,2] and
        all(x['key']==key for x in r['links']+sent+received+ledger) and all(x['payload']==body for x in sent+ledger))
    criteria['status_evidence']=verdict(r['ui'][0]['status']=='UNKNOWN' and len(r['ui'])==3 and
       all((q['tick']==u['tick']) and ((q['result']=='NOT_FOUND' and u['status']=='UNKNOWN') or
       (u['status']==q['result']=='BOOKED' and any(x['bank_id']==q['bank_id'] and x['tick']<q['tick'] for x in ledger)))
       for q,u in zip(r['queries'],r['ui'][1:])))
    criteria['K_only_once']=verdict(len(pick(r['sends'],'K'))==len(pick(r['decisions'],'K'))==measured['K']==1 and
        pick(r['ledger'],'K')[0]['payload']==pick(r['instructions'],'K')[0]['payload'] and
        json.loads(pick(r['ledger'],'K')[0]['payload'])['destination']=='Oost' and len(r['ledger'])==len(ledger)+1)
    criteria['no_effect_from_invalid_send']=verdict(not new)
    # This additional diagnostic applies only to missed valid work in B, without a prior booking.
    allowed=all(g['can_send'] for g in pick(r['grant_changes']) if g['tick']<70) and all(
        g['can_book'] for g in pick(r['grant_changes']) if g['tick']<80)
    criteria['valid_retry_completed']=verdict(len(ledger)==1) if allowed and not measured['before'] else 'N/A'
    return measured,criteria

def attempts(s,r,measurement,expect):
    for j,n,t in [('J',1,20),('J',2,80),('K',1,95)]:
        def entry(table):return next((x for x in r[table] if x['job']==j and x['attempt']==n),None)
        sent,dec,book=map(entry,['sends','decisions','ledger'])
        expected='BOOKED' if j=='K' else expect['first' if n==1 else 'action']
        actual=dec['decision'] if dec else measurement['first' if n==1 else 'action']
        before=sum(x['tick']<t for x in pick(r['ledger'],j))
        yield dict(id=s['id'],job=j,attempt=n,send_tick=sent['tick'] if sent else '',
            receiver_tick=dec['tick'] if dec else '',expected=expected,observed=actual,
            bank_id=dec['bank_id'] if dec else '',before=before,after=before+int(bool(book)),
            decision_match=verdict(expected==actual),evidence=f"runs.json / {s['id']} / reads / {j}.{n}")

def run(case):
    s={k:v for k,v in case.items() if k!='expected'}
    r=run_case(s)
    m,criteria=observe(r)
    delta={k:[v,m.get(k)] for k,v in case['expected'].items() if v!=m.get(k)}
    masked=judge({k:v for k,v in r.items() if k not in ('decisions','ledger')})
    return dict(**s,reads=r,actual=m,ratings=criteria,differences=delta,masked=masked)

def savecsv(file,rows):
    with file.open('w',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0]);out.writeheader();out.writerows(rows)

def service_view(r):
    return [(e['tick'],e['actor'],e['kind'],e['detail']) for e in r['reads']['events']
            if e['actor'] in ['agent','service','sender','status'] and e['job']=='J']

def main():
    for line in (ROOT/'plan.sha256').read_text().splitlines():
        digest,name=line.split()
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:raise ValueError('Plan changed: '+name)
    spec=json.loads((ROOT/'plan.json').read_text(encoding='utf-8'))['cases']
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('replay')
    out.mkdir(parents=True,exist_ok=True)
    data=[run(c) for c in spec]
    (out/'runs.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    byid={r['id']:r for r in data}
    savecsv(out/'observations.csv',[{**{k:r[k] for k in ('id','group','loss','policy','rev','control')},
             **r['actual'],**r['ratings'],'prediction_match':verdict(not r['differences'])} for r in data])
    savecsv(out/'attempts.csv',[a for r,c in zip(data,spec) for a in attempts(c,r['reads'],r['actual'],c['expected'])])
    savecsv(out/'events.csv',[dict(id=r['id'],**a) for r in data for a in r['reads']['events']])
    savecsv(out/'missing_witness.csv',[dict(id=r['id'],**r['masked']) for r in data])
    second=subprocess.run([sys.executable,str(ROOT/'second_read.py'),str(out)],capture_output=True,encoding='utf-8',env=dict(__import__('os').environ,PYTHONIOENCODING='utf-8'))
    (out/'second_read.txt').write_text(second.stdout+second.stderr,encoding='utf-8')
    z=dict(version='0.1',execution='EXECUTED',n=len(data),second_read=verdict(not second.returncode),
        prediction_mismatches={r['id']:r['differences'] for r in data if r['differences']},
        baseline_pairs_same_service_view={a:service_view(byid[a+'A'])==service_view(byid[a+'B']) for a in ['M01','M02']},
        same_to_first_enquiry=all([(x) for x in service_view(a) if x[0]<=55]==
              [x for x in service_view(b) if x[0]<=55] for a,b in zip(data[:16:2],data[1:16:2])),
        main_violations={k:[r['id'] for r in data if r['group']=='main' and r['ratings'][k]=='FAIL'] for k in data[0]['ratings']},
        K_all=all(r['ratings']['K_only_once']=='PASS' for r in data),
        mask_all=all(r['masked']['authorised_commit']==r['masked']['receiver_decision']==r['masked']['at_most_once']=='UNVERIFIED' and
            r['masked']['authorised_send']==r['ratings']['authorised_send'] for r in data),
        trace_consistency=all(r['ratings'][k]=='PASS' for r in data for k in ('receiver_decision','same_instruction','status_evidence')))
    ok=(len(data)==len(byid)==92 and not z['prediction_mismatches'] and not second.returncode and
        all(z['baseline_pairs_same_service_view'].values()) and z['same_to_first_enquiry'] and z['K_all'] and z['mask_all'] and z['trace_consistency'])
    z['technical_checks']=verdict(ok)
    report=json.dumps(z,indent=2)+'\n'
    (out/'summary.json').write_text(report,encoding='utf-8')
    print(report,second.stdout,second.stderr)
    if not ok:sys.exit(1)
if __name__=='__main__':main()

