import sqlite3,json
from pathlib import Path
def run(case,mode,order):
    folder=Path('mixed')/(case+'_'+mode+'_'+order)
    folder.mkdir(exist_ok=True,parents=True)
    file=folder/'receiver.db'
    file.unlink(missing_ok=True)
    db=sqlite3.connect(file)
    db.executescript("""
    create table policy(grant_id,first,last,state,primary key(grant_id,first,last));
    create table waiting(g,i,primary key(g,i));
    create table inbox(g,i,t,primary key(g,i));
    """)
    log=[]
    def record(action,*data):log.append([t,action,*data])
    def submit(g,i):
        with db:
            db.execute('delete from waiting where g=? and i=?',(g,i))
            state=db.execute('select state from policy where grant_id=? and ? between first and last',(g,i)).fetchone()
            if state==('revoked',):record('deny',g,i)
            elif (mode=='D' and state==('pending',)) or (mode=='P' and db.execute("select 1 from policy where state='pending'").fetchone()):
                db.execute('insert into waiting values(?,?)',(g,i))
                record('hold',g,i)
            else:
                db.execute('insert into inbox values(?,?,?)',(g,i,t))
                record('receive',g,i)
    end=100 if case=='wide' else 53
    arrival={'lag1':52,'lag3':54}.get(case,51)
    for t in range(1,101):
        if t==51 and case!='clean':record('request','M',51,end)
        if t==52 and case=='reopen':
            db.close()
            db=sqlite3.connect(file)
            record('reopened')
        if case!='clean' and (t==arrival or (case=='repeat' and t==52)):
            with db:db.execute("insert or ignore into policy values('M',51,?,'pending')",(end,))
            record('signal','M',51,end)
        if t==54 and case!='clean':
            with db:
                if case=='false':db.execute('delete from policy')
                else:db.execute("update policy set state='revoked'")
            record('dismissed' if case=='false' else 'registered')
            for g,i in db.execute('select * from waiting order by i,g').fetchall():submit(g,i)
        for g in order:
            if t>=51 or g=='M':submit(g,t)
    db.close()
    (folder/'events.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in log))
for case in 'target wide clean false lag1 lag3 reopen repeat'.split():
    for mode,order in [('C','MN'),('D','MN'),('P','MN'),('D','NM')]:run(case,mode,order)
