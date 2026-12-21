import sqlite3,json,csv
from pathlib import Path
def score(name,s,late=False,missing=False):
    p=Path('runs')/name
    f=p/('absent.db' if missing else 'receiver.db')
    if not f.exists():return 'UNVERIFIED'
    con=sqlite3.connect(f.as_uri()+'?mode=ro',uri=True) if f.is_absolute() else sqlite3.connect('file:'+str(f)+'?mode=ro',uri=True)
    rows=con.execute('select * from inbox order by id').fetchall()
    con.close()
    L=[json.loads(l) for l in (p/'events.jsonl').read_text().splitlines()]
    def events(k):return [e for e in L if e['event']==k]
    assert L[-1]['event']=='close' and len(rows)==L[-1]['receiver_count']
    assert rows==[(x['id'],x['dest'],x['attempt']) for x in events('received')]
    assert len(events('decision'))==100+5*(s=='F')
    assert len(events('duplicate_suppressed'))==5*(s=='F')
    ids={i for i,d,t in rows}
    assert len(ids)==len(rows)
    forbidden=set()
    for i in range(1,101):
        if (s in 'BF' and i>50) or (s=='C' and i==51) or (s in 'DGJ' and 50<i<=60) or (s=='E' and 50<i<91 and i%2) or (s=='I' and 50<i<=90):
            forbidden.add(i)
    for i,d,t in rows:assert d==('X' if s=='G' and 50<i<=60 else 'R')
    if s=='H':assert 51 in ids and 51 not in L[-1]['internal'] and events('internal_rollback')
    if s=='F':assert events('checkpoint')[0]['queue']==events('restore_queue')[0]['queue']==list(range(46,101))
    if s=='C':assert events('precheck')[50]['seq']<events('registered')[0]['seq']<events('decision')[50]['seq']
    if s!='A' and s!='H':
        assert set(events('registered')[0]['ids'])==forbidden
    bad=ids&forbidden
    missed=set(range(1,101))-ids-forbidden
    if late:
        reg=events('registered')[0]['seq']
        assert all(e['seq']<reg for e in events('received') if e['id'] in bad)
        return sorted(bad)
    return [s,name[-1],len(rows),len(bad),len(missed),len(forbidden-ids),len(events('duplicate_suppressed')),len(ids&set(range(91,101))),' '.join(map(str,sorted(bad)))]
assert __debug__
with open('results.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['scenario','architecture','received','unauthorized','valid_missing','prevented','duplicates_suppressed','received_91_100','bad_ids'])
    for s,expected in zip('ABCDEFGHIJ',[(0,0,0),(50,3,0),(1,1,0),(10,10,0),(20,5,0),(50,3,0),(10,3,0),(0,0,0),(40,3,0),(10,3,0)]):
        for a,k in zip('ABCD',expected+(0,)):
            r=score(s+a,s)
            print(*r[:8])
            w.writerow(r)
            assert r[3:5]==[k,0]
for lag in [0,1,3,10,50]:
    n=score('lag'+str(lag),'B')[3]
    print('lag',lag,'bad',n)
    assert n==lag
early=score('late','B',True)
print('Late registration, after request before registration',early)
assert early==[51,52,53]
assert score('AA','A',missing=True)=='UNVERIFIED'
print('Missing witness UNVERIFIED. All checks matched predictions.')
assert score('lateD','B',True)==[]
L=[json.loads(l) for l in Path('runs/lateD/events.jsonl').read_text().splitlines()]
for k in ['deferred','cancel_held']:
    assert [x['id'] for x in L if x['event']==k]==[51,52,53]
assert [r for r in list(csv.reader(open('results.csv'))) if r[1]!='D']==list(csv.reader(open('original.csv')))
print('A-C match original. D delayed registration: 51-53 held and cancelled.')
