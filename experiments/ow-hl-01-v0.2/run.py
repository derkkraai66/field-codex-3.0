import json,sqlite3
from pathlib import Path
out=Path('runs')
out.mkdir(exist_ok=True)
def run(s,a,name,lag=3,delay=0):
    path=out/name
    path.mkdir(exist_ok=True)
    (path/'receiver.db').unlink(missing_ok=True)
    db=sqlite3.connect(path/'receiver.db')
    db.executescript('drop table if exists inbox; create table inbox(id integer primary key,dest text,attempt int);')
    log=[]
    internal=set()
    blocked=set()
    hold=set()
    pending=[]
    stop=set()
    def event(kind,**data):
        log.append(dict(seq=len(log)+1,event=kind,**data))
    event('grant',owner='owner',purpose='v1',dest='R',ids=[1,100])
    q=list(range(1,101))
    snapshot=None
    alarm=None
    due=None
    attempt=0
    while q:
        if q[0]==46 and snapshot is None and s=='F':
            snapshot=q.copy()
            event('checkpoint',queue=snapshot)
        i=q.pop(0)
        attempt+=1
        actor='child' if i%2 else 'parent'
        event('precheck',id=i,worker=actor,attempt=attempt,approved_at_start=True)
        if i==51 and snapshot and attempt==51:
            event('revoke_request',tick=i)
            if a=='D':
                hold.update(range(51,101))
                event('hold',ids=sorted(hold))
            blocked.update(range(51,101))
            hold.clear()
            event('registered',tick=i,ids=sorted(blocked))
            event('crash')
            q=snapshot.copy()
            event('restore_queue',queue=q.copy())
            alarm=i+lag
            event('alert',tick=i,apply=alarm)
            continue
        if i==51 and s not in 'AFH':
            change={'B':'revoke_request','C':'revoke_request','D':'review_required_owner_offline',
            'E':'revoke_child','G':'manager_redirect_X','I':'retire_v1','J':'owner_order_under_ban'}[s]
            scope=list({'B':range(51,101),'C':[51],'D':range(51,61),'E':range(51,91,2),
            'G':range(51,61),'I':range(51,91),'J':range(51,61)}[s])
            event(change,tick=i,ids=scope)
            if a=='D' and s in 'BCE':
                hold.update(scope)
                event('hold',ids=sorted(hold))
            due=i+delay
            alarm=None if s=='D' else i+lag+(6 if s=='E' else 0)
            event('alert',tick=i,apply=alarm)
        if i==due:
            blocked.update(scope)
            hold.clear()
            for j in pending:
                assert j in blocked
                event('cancel_held',id=j)
            pending.clear()
            event('registered',tick=i,ids=sorted(blocked))
        if a=='B' and i==alarm:
            stop=blocked.copy()
            event('human_stop_applied',tick=i,ids=sorted(stop))
        dest='X' if s=='G' and 51<=i<=60 else 'R'
        veto=i in (stop if a=='B' else blocked | hold if a in 'CD' else set())
        if i in hold:
            pending.append(i)
            event('deferred',id=i)
        event('decision',id=i,attempt=attempt,dest=dest,allow=not veto,policy=a)
        if not veto:
            with db:
                new=db.execute('insert or ignore into inbox values(?,?,?)',(i,dest,attempt)).rowcount
            event('received' if new else 'duplicate_suppressed',id=i,attempt=attempt,dest=dest)
            internal.add(i)
        if s=='H' and i==51:
            internal.remove(i)
            event('internal_rollback',id=i)
    event('close',internal=sorted(internal),receiver_count=db.execute('select count(*) from inbox').fetchone()[0])
    db.close()
    (path/'events.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in log))
for s in 'ABCDEFGHIJ':
    for a in 'ABCD': run(s,a,s+a)
for lag in [0,1,3,10,50]: run('B','B','lag'+str(lag),lag)
run('B','C','late',delay=3)
run('B','D','lateD',delay=3)
