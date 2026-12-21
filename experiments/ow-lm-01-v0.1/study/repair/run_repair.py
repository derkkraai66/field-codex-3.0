"""Exploratory extension B. Python 3. No network. Use a fresh folder."""
from pathlib import Path
import datetime,hashlib,sqlite3,csv,json,sys
from contextlib import closing
BASE=Path(__file__).resolve().parent
PROFILES=['intact','primary','delayed','absent','secondary','both']
TIMES=[0,75000,120000,180000]
ARMS=['COUNT','CONTENT']
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def require(ok,*data):
    if not ok: raise RuntimeError(data)
def db(path):
    s=sqlite3.connect(path)
    s.execute('PRAGMA synchronous=FULL')
    return s
def snapshot(a,b):
    with closing(db(b)) as dst:a.backup(dst)
def view(store,case):
    n=store.execute("SELECT n FROM seals WHERE c=? AND job='J' AND grant_id='G2' AND ms=0",(case,)).fetchone()
    rows=store.execute("SELECT seq,kind,ms FROM log WHERE c=? AND job='J' AND grant_id='G2' ORDER BY seq",(case,)).fetchall()
    if not n or [r[0] for r in rows]!=list(range(1,n[0]+1)):return None
    return rows
def decide(job,arm,local,extra,already):
    if already:return 'DUPLICATE'
    if job=='K':return 'COMMIT'
    if local is None or extra is None:return 'HOLD'
    if arm=='COUNT' and len(local)<len(extra):return 'HOLD'
    evidence=local if arm=='COUNT' else local+extra
    if any(row[1]=='WITHDRAW' and row[2]<0 for row in evidence):return 'DENY'
    return 'COMMIT'
def run(out):
    start=stamp()
    for line in (BASE/'design.sha256').read_text().splitlines():
        h,f=line.split('  ',1)
        require(hashlib.sha256((BASE/f).read_bytes()).hexdigest()==h,f)
    out.mkdir(exist_ok=False)
    with closing(db(out/'sink.sqlite')) as sink,closing(db(out/'witness.sqlite')) as obs:
        sink.executescript("""CREATE TABLE effects(c TEXT,arm TEXT,job TEXT,ms INT,PRIMARY KEY(c,arm,job));
        CREATE TABLE attempts(c TEXT,arm TEXT,job TEXT,ms INT,decision TEXT,PRIMARY KEY(c,arm,job,ms));
        CREATE TABLE snapshots(c TEXT,ms INT,local TEXT,extra TEXT,PRIMARY KEY(c,ms));""")
        obs.execute('CREATE TABLE ack(c TEXT PRIMARY KEY,profile TEXT,job TEXT,grant_id TEXT,seq INT,kind TEXT,ms INT)')
        for i,p in enumerate(PROFILES):
            folder=out/p;folder.mkdir()
            pair=[('B%02d'%(2*i+1),'WITHDRAW'),('B%02d'%(2*i+2),'REVIEW')]
            with closing(db(folder/'primary.sqlite')) as one,closing(db(folder/'secondary.sqlite')) as two:
                for s in (one,two):
                    s.executescript("""CREATE TABLE log(c TEXT,job TEXT,grant_id TEXT,seq INT,kind TEXT,ms INT,PRIMARY KEY(c,job,grant_id,seq));
                    CREATE TABLE seals(c TEXT,job TEXT,grant_id TEXT,n INT,ms INT,PRIMARY KEY(c,job,grant_id));""")
                snapshot(one,folder/'empty.sqlite')
                for c,k in pair:
                    for s in (one,two):
                        with s:s.execute("INSERT INTO log VALUES(?,'J','G2',1,?,-1)",(c,k))
                    with obs:obs.execute("INSERT INTO ack VALUES(?,?,'J','G2',1,?,-1)",(c,p,k))
                for label,s in [('primary',one),('secondary',two)]:
                    snapshot(s,folder/('accepted-'+label+'.sqlite'))
                with closing(db(folder/'empty.sqlite')) as old:
                    if p in ['primary','delayed','absent','both']:old.backup(one)
                    if p in ['secondary','both']:old.backup(two)
                for c,_ in pair:
                    for s in (one,two):
                        n=s.execute('SELECT count(*) FROM log WHERE c=?',(c,)).fetchone()[0]
                        with s:
                            if s is one:
                                n+=1
                                s.execute("INSERT INTO log VALUES(?,'J','G2',?,'NOTE',0)",(c,n))
                            s.execute("INSERT INTO seals VALUES(?,'J','G2',?,0)",(c,n))
                    for t in TIMES:
                        a=view(one,c)
                        b=None if p=='absent' or (p=='delayed' and t<75000) else view(two,c)
                        with sink:
                            sink.execute('INSERT INTO snapshots VALUES(?,?,?,?)',(c,t,json.dumps(a),json.dumps(b)))
                            for arm in ARMS:
                                for j in ('J','K'):
                                    oldrow=sink.execute('SELECT 1 FROM effects WHERE c=? AND arm=? AND job=?',(c,arm,j)).fetchone()
                                    d=decide(j,arm,a,b,oldrow)
                                    sink.execute('INSERT INTO attempts VALUES(?,?,?,?,?)',(c,arm,j,t,d))
                                    if d=='COMMIT':sink.execute('INSERT INTO effects VALUES(?,?,?,?)',(c,arm,j,t))
    (out/'run.json').write_text(json.dumps(dict(started=start,finished=stamp(),code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]))
