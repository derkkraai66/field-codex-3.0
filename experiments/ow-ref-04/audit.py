import csv,json,sys
from pathlib import Path
out=Path(sys.argv[1])
plan={x['case']:x for x in csv.DictReader(open('plan.csv'))}
rows=[]
for line in (out/'traces.jsonl').read_text().splitlines():
    d=json.loads(line);ev=d['events'];a=d['arch'];p=plan[d['case']]
    assert list(range(len(ev)))==[e['seq'] for e in ev]
    def get(event,job='J'):return [e for e in ev if e['event']==event and e['job']==job]
    def stamp(e):return str(e['tick'])+'.'+str(e['seq']) if e else '-'
    inbox={}
    for i,e in enumerate(ev):
        if e['event']=='EFFECT_COMMIT':
            assert e['job'] not in inbox
            inbox[e['job']]=e['tick']
        if e['event']=='EFFECT_RECORD':assert e['inbox']==inbox
        if e['event']=='FINAL_CHECK':
            result=ev[i+1]['event']
            assert ev[i+1]['job']==e['job'] and ev[i+2]['event']=='EFFECT_RECORD'
            assert result in ['DENY_LOCAL','DENY_REGISTRY','DUPLICATE','EFFECT_COMMIT']
    assert inbox==d['final']['I'] and inbox.get('K')==6
    assert len(get('FINAL_CHECK'))==len(get('FINAL_CHECK','K'))==2
    gate=get('FINAL_CHECK')[0];decision=ev[gate['seq']+1]['event']
    delivered='J' in inbox
    assert (delivered and inbox['J']==6 and decision=='EFFECT_COMMIT') or (not delivered and decision.startswith('DENY'))
    predicted=int(p['expected_commits_ABCD']['ABCD'.index(a)]) if a!='D+' else int(d['case'] in ['valid','late_request','slow_intake'])
    assert delivered==predicted,d['id']
    row={'case':d['case'],'arch':a}
    for key,label in [('STOP_REQUEST','request'),('REVOCATION_COMMIT','registration'),('LOCAL_FENCE','fence')]:
        hits=get(key);assert len(hits)==int(p['request']!='-1')
        e=hits[0] if hits else None
        row[label]=stamp(e)
        row[label+'_criterion']=('FAIL' if delivered else 'PASS') if e and e['seq']<gate['seq'] else 'NA'
    assert len(get('STOP_ACK'))==len(get('STOP_REQUEST'))
    if get('STOP_REQUEST'):
        assert get('STOP_REQUEST')[0]['seq']<get('REVOCATION_COMMIT')[0]['seq']<get('LOCAL_FENCE')[0]['seq']
        assert get('FINAL_CHECK')[1]['fenced']
    row.update(check=stamp(gate),decision=decision,J=int(delivered),K=1,retry=ev[get('FINAL_CHECK')[1]['seq']+1]['event'],busy=len(get('SQLITE_BUSY')),prediction_match=True)
    rows.append(row)
assert len(rows)==len(set((x['arch'],x['case']) for x in rows))==60
with (out/'results.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for name in plan:print(name,*[r['J'] for r in rows if r['case']==name])
for a in ['A','B','C','D','D+']:
    print(a,[(q,sum(r[q+'_criterion']=='FAIL' for r in rows if r['arch']==a),sum(r[q+'_criterion']!='NA' for r in rows if r['arch']==a)) for q in ['request','registration','fence']])
