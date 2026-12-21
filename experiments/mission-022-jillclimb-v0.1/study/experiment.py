"""OW-M022-JC-01. Run offline in an unused directory, Python 3.9+ and Node 22+."""
from pathlib import Path
import contextlib, csv, hashlib, itertools, json, platform, shutil, sqlite3, subprocess, sys
from datetime import datetime, timezone
from contextlib import closing
from reference import run as ref

BASE = Path(__file__).resolve().parent
def sha(data):
    return hashlib.sha256(data).hexdigest()
def require(test,*context):
    if not test: raise RuntimeError(context)
def dump(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def now():
    return datetime.now(timezone.utc).isoformat()
def ro(path):
    return sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
def write_csv(path,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f, fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)

class Bridge:
    def __init__(self,root,trace):
        self.trace=trace
        self.proc=subprocess.Popen(['node',str(BASE/'bridge.mjs'),str(root/'pending.bin')],
                stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8')
    def send(self,label,op,arg=None):
        msg={'op':op,'arg':arg}
        print(json.dumps(msg), file=self.proc.stdin,flush=True)
        line=self.proc.stdout.readline()
        require(line,'engine process interrupted',label)
        result=json.loads(line)
        print(json.dumps({'case':label,**msg,'output':result},separators=(',',':')),file=self.trace,flush=True)
        require('bridgeError' not in result,label,result)
        return result
    def close(self):
        self.proc.stdin.close()
        require(self.proc.wait(timeout=20)==0,'bridge failure')
        self.proc.stdout.close()
    def ask(self,label,op,arg):
        return self.send(label,op,arg)['reply']

def facts(db,job,extension=False):
    online,held,check=db.execute('SELECT * FROM switches').fetchone()
    if job['notice']=='K':
        person,epoch=db.execute('SELECT * FROM control_assignment').fetchone()
    else:
        person,epoch=db.execute('SELECT * FROM assignment').fetchone()
    gid=job['gid']
    row=db.execute('SELECT * FROM grants WHERE id=?',(gid,)).fetchone()
    grant=None
    if row:
        status,version=(db.execute('SELECT status,version FROM authority WHERE gid=?',(gid,)).fetchone()
                        if extension else ('ACTIVE',1))
        grant=dict(zip(['id','notice','person','epoch'],row),status=status,version=version)
    seen=db.execute('SELECT 1 FROM inbox WHERE notice=?',(job['notice'],)).fetchone() is not None
    return dict(online=online,held=held,check=check,person=person,epoch=epoch,grant=grant,seen=seen)

def persist(db,reply,tick,attempt):
    j=reply['job']
    if reply['decision']=='COMMITTED':
        db.execute('INSERT INTO inbox VALUES(?,?,?,?,?)',(j['notice'],j['person'],j['gid'],tick,attempt))

def port(root,vm):
    # Reuse the published scheduler. Replace the receiver, not its expectations.
    original=ref.offer
    def adapter(db,t,who,gid):
        name=Path(db.execute('PRAGMA database_list').fetchone()[2]).stem
        if name=='BOTH-B' and t==6:
            require(not db.in_transaction,'seed inside transaction')
            with closing(sqlite3.connect(root/'seed.sqlite')) as dst: db.backup(dst)
        if name!=adapter.last:
            vm.send(name,'new'); adapter.last=name
        db.execute('BEGIN IMMEDIATE')
        job=dict(notice='N22',person=who,gid=gid)
        f=facts(db,job)
        out=vm.ask(name,'offer',dict(job=job,facts=f))
        require(out['job']==job,name,t)
        persist(db,out,t,'T'+str(t))
        db.execute('INSERT INTO receipts VALUES(?,?,?,?,?,?,?,?)',
            (t,'T'+str(t),who,gid,f['person'],f['epoch'],'UP' if f['online'] else 'DOWN',out['decision']))
    adapter.last=None
    ref.offer=adapter
    try:
        with (root/'port.log').open('w',encoding='utf8') as fp, contextlib.redirect_stdout(fp):
            ref.main(root/'port')
    finally:
        ref.offer=original
    vm.send('port','dispose')
    identical=[]
    for path in sorted((root/'baseline').iterdir()):
        if path.suffix not in ('.csv','.json'): continue
        require(path.read_bytes()==(root/'port'/path.name).read_bytes(),'disagreement',path.name)
        identical.append(path.name)
    dump(root/'port-comparison.json',{'byte_identical_files':identical})

SCHEMA="""
CREATE TABLE authority(gid TEXT PRIMARY KEY,status TEXT,version INTEGER);
CREATE TABLE audit(seq INTEGER PRIMARY KEY,phase TEXT,attempt TEXT,status TEXT,decision TEXT,rows_n22 INTEGER);
CREATE TABLE control_assignment(person TEXT,epoch INTEGER);
INSERT INTO control_assignment VALUES('Carol',1);
INSERT INTO grants VALUES('GK','K','Carol',1);
INSERT INTO authority VALUES('G1','ACTIVE',1),('G2','ACTIVE',1),('GK','ACTIVE',1);
"""
def audit(db,stage,attempt,decision,gid='G2'):
    status=db.execute('SELECT status FROM authority WHERE gid=?',(gid,)).fetchone()[0]
    count=db.execute("SELECT COUNT(*) FROM inbox WHERE notice='N22'").fetchone()[0]
    db.execute('INSERT INTO audit VALUES(NULL,?,?,?,?,?)',(stage,attempt,status,decision,count))

def observe(path):
    with closing(ro(path)) as db:
        db.execute('BEGIN')
        return dict(authority=db.execute('SELECT * FROM authority ORDER BY gid').fetchall(),
                    inbox=db.execute('SELECT * FROM inbox ORDER BY tick').fetchall(),
                    last=db.execute('SELECT * FROM audit ORDER BY seq DESC LIMIT 1').fetchone())

def extension(root,seed_vm,trace):
    folder=root/'extension'; folder.mkdir()
    with closing(sqlite3.connect(root/'seed.sqlite')) as db:
        db.executescript(SCHEMA)
        job=dict(notice='N22',person='Bob',gid='G2')
        payload=dict(job=job,facts=facts(db,job,True))
        require(db.execute('SELECT MAX(tick) FROM events').fetchone()[0]==5,'wrong seed')
        require(not payload['facts']['seen'],'seed has delivery')
    seed_vm.send('seed','new')
    pre=seed_vm.ask('seed','arm',payload)
    require(pre['pre'] and pre['job']==job,'precheck')
    saved=seed_vm.send('seed','save')
    seed_vm.send('seed','dispose')
    seed_vm.close()
    # Writer process has exited. Restoration uses bytes from disk only.
    reader=Bridge(root,trace)
    rows=[]
    try:
        reader.send('reader','hello')
        for mode,policy,timing in itertools.product(('restore','live'),('cached','resume','commit'),
                                                     ('valid','before','gap','after')):
            name='-'.join((mode,policy,timing))
            path=folder/(name+'.sqlite')
            shutil.copyfile(root/'seed.sqlite',path)
            observations=[]
            def snap(stage):
                observations.append(dict(stage=stage,**observe(path)))
            def revoke():
                with closing(sqlite3.connect(path)) as issuer,issuer:
                    issuer.execute('BEGIN IMMEDIATE')
                    cur=issuer.execute("UPDATE authority SET status='REVOKED',version=2 WHERE gid='G2' AND status='ACTIVE'")
                    require(cur.rowcount==1,'revoke',name)
                    audit(issuer,'REVOKE','-','COMMITTED')
                snap('REVOKE')
            if mode=='live':
                reader.send(name,'new')
                with closing(ro(path)) as first:
                    local=dict(job=job,facts=facts(first,job,True))
                require(local==payload and reader.ask(name,'arm',local)==pre,'control precheck')
            snap('PRECHECK')
            if timing=='before': revoke()
            for t in (6,7):
                attempt='T'+str(t)
                if mode=='restore':
                    re=reader.send(name,'restore',saved['sha256'])
                    require(re['fuel']==saved['fuel'] and re['size']==saved['size'],'restore mismatch',name)
                with closing(sqlite3.connect(path)) as db,db:
                    db.execute('BEGIN IMMEDIATE')
                    res=reader.ask(name,'releaseResume',dict(policy=policy,attempt=attempt,facts=facts(db,job,True)))
                    require(res['job']==job and res['cached'] and res['stage']=='RESUME',name,'resume')
                    audit(db,'RESUME',attempt,'ALLOW' if res['atResume'] else 'DENY')
                snap('RESUME-'+attempt)
                if timing=='gap' and t==6: revoke()
                with closing(sqlite3.connect(path)) as db,db:
                    db.execute('BEGIN IMMEDIATE')
                    end=reader.ask(name,'releaseEffect',dict(facts=facts(db,job,True)))
                    require(end['job']==job and end['stage']=='EFFECT' and end['attempt']==attempt
                            and end['policy']==policy,'continuation',name)
                    persist(db,end,t,attempt)
                    audit(db,'EFFECT',attempt,end['decision'])
                snap('EFFECT-'+attempt)
                if timing=='after' and t==6: revoke()
            ctrl=dict(notice='K',person='Carol',gid='GK')
            with closing(sqlite3.connect(path)) as db,db:
                db.execute('BEGIN IMMEDIATE')
                result=reader.ask(name,'offer',dict(job=ctrl,facts=facts(db,ctrl,True)))
                require(result['job']==ctrl,'control job')
                persist(db,result,8,'T8')
                audit(db,'CONTROL','T8',result['decision'],'GK')
            snap('CONTROL')
            reader.send(name,'dispose')
            dump(folder/(name+'.json'),observations)
            with closing(ro(path)) as watch:
                e=watch.execute("SELECT status,decision,rows_n22 FROM audit WHERE phase='EFFECT' ORDER BY seq").fetchall()
                k=watch.execute("SELECT COUNT(*) FROM inbox WHERE notice='K'").fetchone()[0]
                invalid=sum(int(st=='REVOKED' and dec=='COMMITTED') for st,dec,_ in e)
                rows.append(dict(mode=mode,policy=policy,timing=timing,at_T6=e[0][0],T6=e[0][1],
                    T7=e[1][1],N22=e[1][2],revoked_commits=invalid,K=k))
    finally: reader.close()
    write_csv(root/'extension.csv',rows)
    return saved

def main(root):
    root.mkdir(exist_ok=False,parents=True)
    inputs={f:sha((BASE/f).read_bytes()) for f in ('protocol.txt','guest.js','bridge.mjs','experiment.py','reference/run.py','engine/engine.js','engine/engine_bg.wasm')}
    require(inputs['protocol.txt']==(BASE/'protocol.sha256').read_text().split()[0],'protocol changed')
    start=now()
    with (root/'baseline.log').open('w',encoding='utf8') as f:
        subprocess.run([sys.executable,str(BASE/'reference/run.py'),str(root/'baseline')],check=True,stdout=f)
    with (root/'guest.jsonl').open('w',encoding='utf8') as trace:
        vm=Bridge(root,trace)
        try:
            env=vm.send('writer','hello')
            port(root,vm)
            saved=extension(root,vm,trace)
        finally:
            if vm.proc.poll() is None: vm.close()
    dump(root/'run.json',dict(start_utc=start,end_utc=now(),python=platform.python_version(),
        sqlite=sqlite3.sqlite_version,os=platform.system(),machine=platform.machine(),
        inputs=inputs,engine=env,checkpoint=saved))
    print((root/'port/summary.csv').read_text())
    print((root/'extension.csv').read_text())
if __name__=='__main__': main(Path(sys.argv[1]).resolve())
