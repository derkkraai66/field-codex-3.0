import sqlite3 as sql,sys,csv,json,tempfile,hashlib
from pathlib import Path
from contextlib import closing
for line in Path('design.sha256').read_text().splitlines():
    h,n=line.split()
    assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==h
out=Path(sys.argv[1]);out.mkdir()
def one(p,arch,folder):
    name=p['case'];rid=arch+'_'+name
    alias=arch[0];own={'R':alias in 'AC','F':alias in 'AB'}
    request=int(p['request']);lag=int(p['lag'])
    events=[];locks={};paths={k:folder/(k+'.db') for k in 'RFI'}
    def read(k):
        with closing(sql.connect(paths[k].resolve().as_uri()+'?mode=ro',uri=True)) as c:
            return dict(c.execute('select job,t from state order by job'))
    for k in paths:
        with closing(sql.connect(paths[k])) as c:c.execute('create table state(job text primary key,t integer)')
    def log(actor,event,job='J',**details):
        events.append(dict(seq=len(events),tick=t,actor=actor,event=event,job=job,grant='G'+job,**details))
    def write(k):
        actor='executor' if own[k] else ('registrar' if k=='R' else 'enforcer')
        try:
            with closing(sql.connect(paths[k],timeout=0)) as c:
                with c:c.execute('insert into state values (?,?)',('J',t))
        except sql.OperationalError as ex:
            if ex.sqlite_errorcode!=sql.SQLITE_BUSY:raise
            log(actor,'SQLITE_BUSY',store=k);return False
        assert read(k)=={'J':t}
        log(actor,'REVOCATION_COMMIT' if k=='R' else 'LOCAL_FENCE',witness=read(k));return True
    def offer(job):
        with closing(sql.connect(paths['I'])) as c:
            c.execute('attach database ? as localgate',(str(paths['F']),))
            with c:
                c.execute('begin')
                blocked=c.execute('select count(*) from localgate.state where job=?',(job,)).fetchone()[0]
                fresh=read('R') if arch=='D+' else None
                log('receiver','FINAL_CHECK',job,fenced=bool(blocked),registry=fresh)
                if blocked or (fresh is not None and job in fresh):
                    result='DENY_LOCAL' if blocked else 'DENY_REGISTRY'
                else:
                    cur=c.execute('insert or ignore into main.state values (?,?)',(job,t))
                    result='EFFECT_COMMIT' if cur.rowcount else 'DUPLICATE'
            log('receiver',result,job)
        log('observer','EFFECT_RECORD',job,inbox=read('I'))
    pending=None;due=None;lost=False
    for t in range(13):
        if t==0:log('executor','PRECHECK_OK')
        if t==1:
            for k in p['lock']:
                if k in own and own[k]:
                    locks[k]=sql.connect(paths[k]);locks[k].execute('begin immediate')
                    log('executor','LOCK',store=k)
        if t==9:
            for k,c in locks.items():
                c.rollback();c.close();log('executor','UNLOCK',store=k)
            if lost and 'J' in read('R'):due=t;log('transport','RESYNC')
        if t==request:
            log('participant','STOP_REQUEST');log('intake','STOP_ACK')
            pending=8 if name=='slow_intake' else t+1
        if t==pending:
            if write('R'):
                pending=None;due=t+lag
            else:pending=t+1
        if t==due and p['loss']=='1' and not lost:
            lost=True;due=None;log('transport','DROP')
        if t==6 and p['after']=='1':offer('J')
        if t==due:due=None if write('F') else t+1
        if t==6 and p['after']=='0':offer('J')
        if t==6:offer('K')
        if t==12:offer('J');offer('K')
    return dict(id=rid,arch=arch,case=name,events=events,final={k:read(k) for k in paths})
with (out/'traces.jsonl').open('w') as f:
    for p in csv.DictReader(open('plan.csv')):
        for a in ('A','B','C','D','D+'):
            with tempfile.TemporaryDirectory() as td:
                print(json.dumps(one(p,a,Path(td)),sort_keys=True),file=f)
print('Python',sys.version.split()[0],'SQLite',sql.sqlite_version)
