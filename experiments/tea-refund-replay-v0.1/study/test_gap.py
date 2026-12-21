"""Open Workbench. A local scheduled intervention in two pinned public Python fixtures.
Usage from a fresh directory: python3 -I -B test_gap.py /path/to/tea /path/to/refund new-out
Use trusted Python 3.12 on Linux. Only standard library modules are required.
"""
import csv, hashlib, importlib.util, inspect, json, os, platform, shutil, sqlite3
import subprocess, sys, tempfile, zipfile
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager, closing

TEA = 'e33fa20fefafd7d190d683dfb1f72e88a85f0dd9'
REFUND = '94efa264cbf0c54d725a555249ea8944b438447b'
# Predictions fixed after code inspection, before scheduling interventions.
# (withdrawal point, lid, sender outcome, arrivals, rows)
TEA_PLAN = [
    ('never', False, 'sent', 1, 1),
    ('before', False, 'refused', 0, 0),
    ('after', False, 'sent', 1, 1),
    ('after', True, 'sent', 1, 0),
    ('never', True, 'sent', 1, 0),
]
# Each withdrawal is committed at source AND copied into the inbox.
REFUND_PLAN = [('never','COMMIT',1),('before','REFUSE',0),('after','COMMIT',1)]

def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def verified_copy(source, dest, files):
    for name, h in files.items():
        p = dest / name
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, p)
        require(digest(p)==h, 'source mismatch: '+name)

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m

@contextmanager
def pause_at(fn, prefix, callback):
    """Run callback synchronously BEFORE the selected line, then resume unchanged code."""
    code, first = inspect.getsourcelines(fn)
    target, = [first+i for i,s in enumerate(code) if s.strip().startswith(prefix)]
    # CPython may revisit the same 'with' line at context-manager exit.
    # Only the first arrival occurs before the ledger connection is opened.
    seen = False
    def trace(frame, event, arg):
        nonlocal seen
        if frame.f_code is fn.__code__:
            if event == 'line' and frame.f_lineno == target and not seen:
                seen = True
                callback(frame.f_locals, target)
            return trace
    old = sys.gettrace()
    require(old is None, 'run outside a debugger')
    sys.settrace(trace)
    try:
        yield
    finally:
        sys.settrace(old)

def tea_run(m, point, lid, expected, arrivals, rows):
    events = []
    def boundary(loc, line):
        a = loc['approval']
        require(loc['check'] and a['active'], 'did not observe active approval at send boundary')
        events.append(dict(step='passed_check_before_send', line=line, active=a['active']))
        if point=='after':
            a['active']=False
            events.append(dict(step='set_inactive_before_send', active=a['active']))
    # Original trial varies cardigan colour as a harmless operation in non-withdrawal cases.
    # For equal starting conditions, apply both interventions inside sender() instead.
    def pre(loc, line):
        a=loc['approval']
        require(loc['check'] and a['active'], 'sender entry')
        events.append(dict(step='before_check', line=line, active=a['active']))
        if point=='before':
            a['active']=False
            events.append(dict(step='set_inactive_before_check', active=a['active']))
    # A single hook serves both intervention points in the unedited sender.
    source, first=inspect.getsourcelines(m.sender)
    entry, = [first+i for i,s in enumerate(source) if s.strip().startswith('if check and')]
    send, = [first+i for i,s in enumerate(source) if s.strip().startswith('wire.sendall(')]
    def trace(frame,event,arg):
        if frame.f_code is m.sender.__code__:
            if event=='line':
                if frame.f_lineno==entry: pre(frame.f_locals,entry)
                if frame.f_lineno==send: boundary(frame.f_locals,send)
            return trace
    require(sys.gettrace() is None,'debugger active')
    sys.settrace(trace)
    try:
        answer, received, committed=m.trial(withdraw=False,check=True,lid=lid)
    finally:
        sys.settrace(None)
    require(sum(e['step']=='before_check' for e in events)==1, 'entry witness')
    require(sum(e['step']=='passed_check_before_send' for e in events)==int(point!='before'),'send witness')
    obs=[answer,received,committed]
    return dict(test='tea',withdraw=point,lid=lid,check=True,events=events,
                expected=[expected,arrivals,rows],observed=obs,match=obs==[expected,arrivals,rows])

def refund_run(m,root,point,expected,rows):
    source,ledger=m.setup(root/point)
    events=[]
    def snapshot(step):
        # Reopen through independent read-only connections after the upstream helpers return.
        with closing(sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)) as a, closing(sqlite3.connect(ledger.as_uri()+'?mode=ro',uri=True)) as b:
            auth=a.execute('select * from authority').fetchall()
            inbox=b.execute('select * from inbox').fetchall()
            effects=b.execute('select * from effects').fetchall()
        events.append(dict(step=step,authority=auth,inbox=inbox,effects=effects))
        return auth,inbox,effects
    def withdraw_both():
        m.withdraw(source)
        m.deliver(source,ledger)
        require(snapshot('withdrawn_and_delivered')==([m.WITHDRAWN],[m.WITHDRAWN],[]),'withdrawal not visible before write')
    def live():
        v=m.read_state(source,'authority')
        events.append(dict(step='read_authority',value=v))
        return v
    def boundary(loc,line):
        require(loc['standing']==m.ACTIVE, 'invalid standing at boundary')
        events.append(dict(step='passed_check_before_ledger_open',line=line,local_standing=loc['standing']))
        if point=='after':
            withdraw_both()
    require(snapshot('initial')==([m.ACTIVE],[m.ACTIVE],[]),'initial state')
    if point=='before':
        withdraw_both()
    with pause_at(m.receive,'with closing(sqlite3.connect(ledger))',boundary):
        answer=m.receive(m.REQUEST,ledger,live)
    a,b,e=snapshot('after_return')
    require(sum(x['step']=='read_authority' for x in events)==1,'read count')
    require(sum(x['step']=='passed_check_before_ledger_open' for x in events)==int(point!='before'),'pre-write witness')
    state=m.ACTIVE if point=='never' else m.WITHDRAWN
    require(a==b==[state], 'unexpected final standing')
    wanted=[('refund-001',2500,'GBP',m.REQUEST_HASH)]*rows
    return dict(test='refund',withdraw=point,events=events,expected=[expected,rows],
                observed=[answer,len(e)],match=answer==expected and e==wanted)

def replay(tea,refund,out):
    def run(folder, script, *args):
        p=subprocess.run([sys.executable,'-E','-s','-B',script,*args],cwd=folder,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,check=True)
        return p.stdout.decode()
    original={}
    for script,control,new in [('sender.py','retained','four'),('active_lid.py','fifth','fifth')]:
        info=run(tea,script,str(out/new))
        f=out/new/'results.csv'
        require(f.read_bytes()==(tea/control/'results.csv').read_bytes(), 'different csv')
        original[new]=dict(sha256=digest(f),identical=True,log=info.splitlines())
    log=run(refund,'tools/reproduce.py')
    require(log.strip().endswith('PASS'),'refund replay failed')
    (out/'refund.txt').write_text(log)
    original['refund']=dict(replay='PASS',log='refund.txt')
    return original

def main():
    require(sys.platform=='linux' and not sys.flags.optimize,'Linux with assertions enabled required')
    t,r,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
    out.mkdir()
    with tempfile.TemporaryDirectory() as work:
        root=Path(work)
        tea,refund=root/'tea',root/'refund'
        verified_copy(t,tea,{'SHA256SUMS':'519ef02d10ed350f67cf04fca86e5ba21667eda748cdc14ade3a431e9d373c3b'})
        listed={line.split()[1]:line.split()[0] for line in (tea/'SHA256SUMS').read_text().splitlines()}
        require(len(listed)==7,'manifest length')
        verified_copy(t,tea,listed)
        arc='evidence/delayed-withdrawal-local.zip'
        pins={arc:'aebee7ff4610187ce8ba8df98a19cd54bf901745292f4b13b2835ee7d521b46d',
              'evidence/ARCHIVE.sha256':'77ed2d93393f7a11ad2c3b81fed4318c02015d8dcf1b34b433e02849468f3ae4',
              'tools/reproduce.py':'ccd00b22bfb1ed3d7cf31c9bf291362cc876f51d8b6bcf4c971740267ca4b985'}
        verified_copy(r,refund,pins)
        with zipfile.ZipFile(refund/arc) as z:
            code=root/'checkpoint.py'
            code.write_bytes(z.read('checkpoint.py'))
        require(digest(code)=='99a81fb0f0760572d52b40e8729ba5e78ee933b31552ffbdde4d76489e672c89','checkpoint bytes')
        record=dict(start_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
                    sqlite=sqlite3.sqlite_version,tea_commit=TEA,refund_commit=REFUND,tea_hashes=listed,
                    refund_hashes=pins,script_sha256=digest(Path(__file__)))
        record['replay']=replay(tea,refund,out)
        tmod=load('tea_original',tea/'sender.py')
        rmod=load('refund_original',code)
        cases=[tea_run(tmod,*p) for p in TEA_PLAN]+[refund_run(rmod,root,*p) for p in REFUND_PLAN]
        record['added_schedules']=cases
        record['end_utc']=datetime.now(timezone.utc).isoformat()
        (out/'observations.json').write_text(json.dumps(record,indent=2)+'\n')
        for c in cases:
            print(c['test'],c['withdraw'],c.get('lid','-'),c['observed'],c['match'])
        require(all(c['match'] for c in cases),'unexpected outcome; see observations.json')
if __name__=='__main__':
    main()
