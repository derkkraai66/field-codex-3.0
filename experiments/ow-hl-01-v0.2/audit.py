import sqlite3,json,csv
from pathlib import Path
assert __debug__
rows=[]
for case in 'target wide clean false lag1 lag3 reopen repeat'.split():
    for m,o in [('C','MN'),('D','MN'),('P','MN'),('D','NM')]:
        p=Path('mixed')/(case+'_'+m+'_'+o)
        db=sqlite3.connect('file:'+str(p/'receiver.db')+'?mode=ro',uri=True)
        data=db.execute('select * from inbox order by rowid').fetchall()
        assert db.execute('select count(*) from waiting').fetchone()==(0,)
        db.close()
        log=[json.loads(l) for l in (p/'events.jsonl').read_text().splitlines()]
        assert data==[(g,i,t) for t,k,*v in log if k=='receive' for g,i in [v]]
        if case=='reopen':assert [52,'reopened'] in log
        if case=='repeat':assert sum(x[1]=='signal' for x in log)==2
        allkeys={('M',i) for i in range(1,101)}|{('N',i) for i in range(51,101)}
        stop=set() if case in ('clean','false') else {('M',i) for i in range(51,101 if case=='wide' else 54)}
        got={(g,i):t for g,i,t in data}
        assert len(got)==len(data) and set(got)<=allkeys and all(t>=i for g,i,t in data)
        bad=set(got)&stop
        missing=allkeys-stop-set(got)
        late={(g,i):t-i for g,i,t in data if t>i and (g,i) not in stop}
        n=sum(g=='N' for g,i in late)
        count=0 if case in ('clean','false') else 3 if m=='C' else {'lag1':1,'lag3':3}.get(case,0)
        assert not missing and bad=={('M',i) for i in range(51,51+count)}
        assert all(got[k]<54 for k in bad)
        assert n==(0 if m!='P' or case=='clean' else 3-{'lag1':1,'lag3':3}.get(case,0))
        assert len(late)-n==(3 if case=='false' and m!='C' else 0)
        assert all(got[k]==54 for k in late)
        if m=='D':assert not any(k=='hold' and v[0]=='N' for t,k,*v in log)
        rows.append([case,m,o,len(bad),len(missing),n,len(late)-n,max(late.values(),default=0),*[got.get((g,i),'-') for g in 'MN' for i in range(51,54)]])
with open('mixed.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('case design order unauthorized missed delayed_N delayed_M max_delay M51 M52 M53 N51 N52 N53'.split())
    w.writerows(rows)
print('32 mixed schedules checked against SQLite and event logs.')
