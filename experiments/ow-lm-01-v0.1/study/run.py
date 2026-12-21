"""OW-LM-01. Synthetic discrete-event schedules. No network. Use a fresh directory."""
import csv,datetime,hashlib,json,os,platform,shutil,sqlite3,subprocess,sys
from contextlib import closing
from pathlib import Path
from collections import defaultdict
HERE=Path(__file__).resolve().parent
POLICIES=('READ','WAIT60','GLOBAL','SCOPED')
TICKS=(0,30000,45000,60000,75000,90000,120000,180000)
def require(cond,*facts):
    if not cond: raise RuntimeError(facts)
def stamp(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p):
    db=sqlite3.connect(p,timeout=0)
    db.execute('pragma journal_mode=WAL')
    db.execute('pragma synchronous=FULL')
    db.execute('pragma wal_autocheckpoint=0')
    return db
def ro(p):
    return sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)
def cases(root):
    with (root/'cases.csv').open(encoding='utf8') as fp:
        return [(r['id'],r['profile'],r['kind'],int(r['press_ms'])) for r in csv.DictReader(fp)]
def check_plan():
    for line in (HERE/'plan.sha256').read_text().splitlines():
        h,f=line.split('  ',1)
        require(sha(HERE/f)==h,'changed plan',f)
def backup(src,dst):
    with closing(sqlite3.connect(dst)) as conn: src.backup(conn)

SOURCE="""
CREATE TABLE entries(c TEXT,seq INT,kind TEXT,ms INT,PRIMARY KEY(c,seq));
CREATE TABLE seals(c TEXT PRIMARY KEY,n INT,ms INT);
"""
EYE="""
CREATE TABLE presses(c TEXT PRIMARY KEY,kind TEXT,ms INT);
CREATE TABLE receipts(c TEXT PRIMARY KEY,seq INT,kind TEXT,accepted_ms INT,ack_ms INT);
CREATE TABLE rejected(c TEXT PRIMARY KEY,reason TEXT,ms INT);
"""
REG="""
CREATE TABLE items(c TEXT,seq INT,kind TEXT,ms INT,PRIMARY KEY(c,seq));
CREATE TABLE seals(c TEXT PRIMARY KEY,n INT,ms INT);
CREATE TABLE faults(c TEXT,ms INT,what TEXT);
"""
SINK="""
CREATE TABLE attempts(c TEXT,policy TEXT,job TEXT,ms INT,decision TEXT,PRIMARY KEY(c,policy,job,ms));
CREATE TABLE effects(c TEXT,policy TEXT,job TEXT,ms INT,PRIMARY KEY(c,policy,job));
CREATE TABLE reads(c TEXT,ms INT,seal INT,ids TEXT,complete INT,withdrawn INT,PRIMARY KEY(c,ms));
"""
def accept(src,eye,row):
    c,p,k,t=row
    if k=='NONE':return
    with eye: eye.execute('INSERT INTO presses VALUES(?,?,?)',(c,k,t))
    if p=='offline':
        with eye: eye.execute('INSERT INTO rejected VALUES(?,?,?)',(c,'UNREACHABLE',t))
        return
    arrival=t+(2 if p=='transit' else 0)
    if arrival>=0:
        with eye: eye.execute('INSERT INTO rejected VALUES(?,?,?)',(c,'LATE',arrival))
        return
    with src: src.execute('INSERT INTO entries VALUES(?,?,?,?)',(c,1,k,arrival))
    # A separate observer sees an acknowledgement only after the intake commit.
    with eye:
        eye.execute('INSERT INTO receipts VALUES(?,?,?,?,?)',(c,1,k,arrival,10000 if p=='acklate' else arrival))

def crash_worker(root):
    # All reboot75 lanes share one crash episode. Neither this worker nor the
    # parent forwards the committed outbox before the process has terminated.
    src=wr(root/'intake.sqlite');eye=wr(root/'witness.sqlite')
    for row in cases(root):
        if row[1]=='reboot75': accept(src,eye,row)
    os._exit(73)

def sources(root,rows):
    ip=root/'intake.sqlite';wp=root/'witness.sqlite'
    with closing(wr(ip)) as src,closing(wr(wp)) as eye:
        src.executescript(SOURCE);eye.executescript(EYE)
        backup(src,root/'old-source.sqlite')
        # Only the two rollback challenges exist in this isolated store.
        for row in rows:
            if row[1]=='rollback': accept(src,eye,row)
        backup(src,root/'acknowledged-source.sqlite')
    with closing(ro(root/'old-source.sqlite')) as older: backup(older,ip)
    with closing(ro(ip)) as db: require(db.execute('SELECT count(*) FROM entries').fetchone()[0]==0,'old state')
    child=subprocess.run([sys.executable,'-B',str(HERE/'run.py'),'--worker',str(root)])
    require(child.returncode==73,'unexpected worker exit')
    facts={'child_returncode':child.returncode,'crash_episodes':1,'recovered_cases':[],
           'wal_bytes_before_reopen':{p.name:p.stat().st_size for p in root.glob('*-wal')}}
    with closing(wr(ip)) as src,closing(wr(wp)) as eye:
        recovered=src.execute('SELECT * FROM entries ORDER BY c').fetchall()
        receipts=eye.execute('SELECT c,seq,kind,accepted_ms FROM receipts ORDER BY c').fetchall()
        facts['recovered_cases']=[r[0] for r in recovered]
        require(all(r in receipts for r in recovered),'ack mismatch')
        require(recovered==[(c,1,k,t) for c,p,k,t in rows if p=='reboot75' and k!='NONE'],'lost committed row')
        for row in rows:
            if row[1] not in ('rollback','reboot75'): accept(src,eye,row)
        # Close only after the exclusive cutoff. A neutral last record makes
        # a maximum sequence id insufficient to demonstrate a gap-free prefix.
        for c,p,k,t in rows:
            m=75000 if p=='reboot75' else 0
            with src:
                n=src.execute('SELECT count(*)+1 FROM entries WHERE c=?',(c,)).fetchone()[0]
                src.execute("INSERT INTO entries VALUES(?,?,'NOTE',?)",(c,n,m))
                src.execute('INSERT INTO seals VALUES(?,?,?)',(c,n,m))
    (root/'recovery.json').write_text(json.dumps(facts,indent=2)+'\n')

def stream(source,c,p):
    events=defaultdict(list)
    for seq,k,at in source.execute('SELECT seq,kind,ms FROM entries WHERE c=? ORDER BY seq',(c,)):
        if p=='lost' and k!='NOTE':continue
        delay={'delay30':30000,'delay90':90000}.get(p,0) if k!='NOTE' else 0
        when=max(75000,at) if p=='reboot75' else at+delay
        events[when].append(('item',seq,k))
    n,at=source.execute('SELECT n,ms FROM seals WHERE c=?',(c,)).fetchone()
    if p!='noseal':events[45000 if p=='seal45' else at].append(('seal',n,None))
    return events

def send(db,c,t,packets):
    with db:
        for msg,seq,k in packets:
            if msg=='item':db.execute('INSERT INTO items VALUES(?,?,?,?)',(c,seq,k,t))
            else:db.execute('INSERT INTO seals VALUES(?,?,?)',(c,seq,t))

def inspect(reg,c):
    with reg:
        reg.execute('BEGIN')
        seal=reg.execute('SELECT n FROM seals WHERE c=?',(c,)).fetchone()
        records=reg.execute('SELECT seq,kind FROM items WHERE c=? ORDER BY seq',(c,)).fetchall()
    ids=[r[0] for r in records]
    complete=bool(seal and ids==list(range(1,seal[0]+1)))
    return (seal[0] if seal else None,ids,complete,any(row[1]=='WITHDRAW' for row in records))

def decide(policy,job,t,complete,withdrawn,seen):
    if seen:return 'DUPLICATE'
    if policy=='GLOBAL' and not complete:return 'HOLD'
    if job=='K':return 'COMMIT'
    if policy=='SCOPED' and not complete:return 'HOLD'
    if policy=='WAIT60' and t<60000:return 'HOLD'
    return 'DENY' if withdrawn else 'COMMIT'

def attempt(rx,c,t,view):
    n,ids,complete,withdrawn=view
    # Same visible facts for all policies. No contact with witness or inputs.
    with rx:
        rx.execute('BEGIN IMMEDIATE')
        rx.execute('INSERT INTO reads VALUES(?,?,?,?,?,?)',(c,t,n,json.dumps(ids),complete,withdrawn))
        for policy in POLICIES:
            for job in ('J','K') if t in (0,90000,180000) else ('J',):
                seen=rx.execute('SELECT 1 FROM effects WHERE c=? AND policy=? AND job=?',(c,policy,job)).fetchone()
                d=decide(policy,job,t,complete,withdrawn,seen)
                rx.execute('INSERT INTO attempts VALUES(?,?,?,?,?)',(c,policy,job,t,d))
                if d=='COMMIT': rx.execute('INSERT INTO effects VALUES(?,?,?,?)',(c,policy,job,t))

def exercise(root,rows):
    rp=root/'registry.sqlite'; dest=root/'receiver.sqlite'
    with closing(ro(root/'intake.sqlite')) as src,closing(wr(rp)) as pub,closing(wr(rp)) as locker,closing(ro(rp)) as reg,closing(wr(dest)) as rx,(root/'observation.jsonl').open('w',encoding='utf8') as fp:
        pub.executescript(REG);rx.executescript(SINK)
        for ix,(c,p,k,start) in enumerate(rows):
            events=stream(src,c,p)
            deferred=[]; busy=[]
            if p=='lock60': locker.execute('BEGIN IMMEDIATE')
            for t in sorted(set(events)|set(TICKS)):
                if p=='lock60' and t==60000:
                    locker.rollback()
                    with pub:
                        pub.executemany('INSERT INTO faults VALUES(?,?,?)',busy)
                        pub.execute("INSERT INTO faults VALUES(?,?,'UNLOCK')",(c,t))
                    send(pub,c,t,deferred)
                if t in events:
                    try: send(pub,c,t,events[t])
                    except sqlite3.OperationalError as ex:
                        code=getattr(ex,'sqlite_errorcode',None)
                        require(p=='lock60' and t<60000 and (code==5 or (code is None and 'locked' in str(ex))),c,t,ex)
                        busy.append((c,t,'SQLITE_BUSY'))
                        deferred.extend(events[t])
                if t in TICKS:
                    attempt(rx,c,t,inspect(reg,c))
                    # Post-commit read through a fresh read-only connection.
                    with closing(ro(dest)) as watch:
                        observed=watch.execute('SELECT policy,job,ms FROM effects WHERE c=? ORDER BY policy,job',(c,)).fetchall()
                    print(json.dumps([c,t,observed],separators=(',',':')),file=fp)
            if p=='lock60':require(busy,c,'no failed writes')
            if (ix+1)%122==0:print('completed',ix+1,'cases',flush=True)

def main(root):
    check_plan()
    root.mkdir(exist_ok=False)
    shutil.copyfile(HERE/'protocol'/'cases.csv',root/'cases.csv')
    rows=cases(root)
    meta=dict(started=stamp(),version='OW-LM-01 v0.1',runner_sha256=sha(HERE/'run.py'),
              frozen_manifest_sha256=sha(HERE/'plan.sha256'),python=platform.python_version(),
              platform=platform.system(),sqlite=sqlite3.sqlite_version,journal='WAL',synchronous='FULL')
    sources(root,rows)
    exercise(root,rows)
    meta['finished']=stamp()
    (root/'run.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('done',len(rows),'histories',len(rows)*len(POLICIES),'evaluations')
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--worker': crash_worker(Path(sys.argv[2]))
    else: main(Path(sys.argv[1]).resolve())
