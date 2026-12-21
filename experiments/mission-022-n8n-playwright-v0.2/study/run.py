"""OW Mission 022 — local wait/resume v0.2. Run in an isolated test directory."""
import os,sys,sqlite3,json,threading,time,tempfile,shutil,subprocess,urllib.request as http
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from importlib.metadata import version
os.chdir(Path(__file__).resolve().parent)
out=Path(sys.argv[1] if len(sys.argv)>1 else 'run')
out.mkdir()
home=Path(tempfile.mkdtemp()).resolve()
base='http://127.0.0.1:5679/'
env=dict(os.environ,N8N_USER_FOLDER=str(home),N8N_LISTEN_ADDRESS='127.0.0.1',N8N_HOST='127.0.0.1',N8N_PORT='5679',WEBHOOK_URL=base,N8N_DIAGNOSTICS_ENABLED='false',N8N_VERSION_NOTIFICATIONS_ENABLED='false',N8N_TEMPLATES_ENABLED='false',N8N_PERSONALIZATION_ENABLED='false',N8N_RUNNERS_BROKER_PORT='5687',N8N_COMMUNITY_PACKAGES_ENABLED='false',DB_TYPE='sqlite',DB_SQLITE_DATABASE='database.sqlite')
env.update(NODE_OPTIONS='--require="'+str(Path('local.cjs').resolve())+'"',N8N_DYNAMIC_BANNERS_ENABLED='false',N8N_VERSION_NOTIFICATIONS_WHATS_NEW_ENABLED='false',N8N_COMMUNITY_PACKAGES_PREVENT_LOADING='true',N8N_DIAGNOSTICS_ENABLED='false',N8N_HIRING_BANNER_ENABLED='false')
for k in list(env):
    if k.lower() in ('http_proxy','https_proxy','all_proxy'): del env[k]
env['NO_PROXY']='localhost,127.0.0.1'
client=http.build_opener(http.ProxyHandler({}))
def request(route,data=None):
    with client.open(http.Request(base+route,None if data is None else json.dumps(data).encode(),{'Content-Type':'application/json'}),timeout=10) as r:
        return r.status
exe=shutil.which('n8n')
def start():
    return subprocess.Popen([exe,'start'],env=env)
def ready():
    for _ in range(180):
        if server.poll()!=None: raise RuntimeError('n8n stopped')
        try:
            if request('healthz/readiness')==200: time.sleep(2);return
        except OSError: pass
        time.sleep(.5)
    raise TimeoutError()
db=out/'receiver.sqlite'
def connect():return sqlite3.connect(db)
modes=['cached','recheck','locked']
cases={m+'-'+c:(m,c) for m in modes for c in ['revoked','valid']}
with connect() as s:
    s.executescript('''
    CREATE TABLE grants(job PRIMARY KEY,epoch,active);
    CREATE TABLE checkpoints(job PRIMARY KEY,eid UNIQUE);
    CREATE TABLE effects(job,eid,epoch,active);
    CREATE TABLE journal(seq INTEGER PRIMARY KEY,ns,job,event,detail);
    ''')
    for j,(m,c) in cases.items():
        s.execute('insert into grants values (?,1,1)',(j,))

def log(s,j,event,detail):
    s.execute('insert into journal(ns,job,event,detail) values(?,?,?,?)',(time.time_ns(),j,event,str(detail)))
def read(sql,*args):
    with sqlite3.connect(f'file:{db}?mode=ro',uri=True) as s:return s.execute(sql,args).fetchall()
def count(j):return read('select count(*) from effects where job=?',j)[0][0]
def status(eid):
    with sqlite3.connect(f"file:{home}/.n8n/database.sqlite?mode=ro",uri=True) as s:
        return s.execute('select status from execution_entity where id=?',(eid,)).fetchone()[0]
def until(f):
    for _ in range(300):
        if f():return
        time.sleep(.1)
    raise TimeoutError()
resume_routes={}
gates={j:threading.Event() for j in cases}
passed={j:threading.Event() for j in cases}
events=[]
def audit(j,event,detail=None):
    events.append([time.monotonic_ns(),j,event,detail])
def state(j):
    return list(read('select epoch,active from grants where job=?',j)[0])+[count(j)]

class Receiver(BaseHTTPRequestHandler):
    def reply(self,b=b'{}',kind='application/json'):
        self.send_response(200);self.send_header('Content-type',kind);self.end_headers();self.wfile.write(b)
    def do_GET(self):
        self.reply(b'''<button>Intrekken</button><button>Hervatten</button><output></output>
        <script>document.querySelectorAll('button').forEach((b,i)=>b.onclick=async()=>{
        let r=await fetch('/'+(i?'resume':'revoke')+'/'+location.hash.slice(1),{method:'POST'});
        document.querySelector('output').innerText=r.status===409?'BUSY':r.ok?b.innerText:'error'})</script>''','text/html')
    def do_POST(self):
        action,j,*args=self.path.strip('/').split('/')
        if j not in cases:return self.send_error(404)
        m,c=cases[j]
        if action=='revoke':
            audit(j,'request')
            try:
                with sqlite3.connect(db,timeout=.15) as w:
                    w.execute('begin immediate')
                    w.execute('update grants set epoch=2,active=0 where job=?',(j,))
                    log(w,j,'revoked',2)
            except sqlite3.OperationalError as ex:
                if ex.sqlite_errorcode!=sqlite3.SQLITE_BUSY:raise
                audit(j,'SQLITE_BUSY',state(j))
                self.send_response(409);self.end_headers();return
            audit(j,'committed',state(j))
            self.reply();return
        with connect() as s:
            s.execute('begin immediate')
            if action=='checkpoint':
                url=self.headers['X-Resume']
                assert url.startswith(base+'webhook-waiting/')
                resume_routes[j]=url[len(base):]
                s.execute('insert into checkpoints values(?,?)',(j,args[0],))
                log(s,j,action,args[0])
            elif action=='resume':
                eid=s.execute('select eid from checkpoints where job=?',(j,)).fetchone()[0]
                log(s,j,'resume_requested',eid)
            elif action=='attempt':
                eid,grant=args
                assert (eid,)==s.execute('select eid from checkpoints where job=?',(j,)).fetchone()
                epoch,active=s.execute('select epoch,active from grants where job=?',(j,)).fetchone()
                assert active and epoch==int(grant)==1
                log(s,j,'precheck_pass',eid)
                if m!='locked':s.commit()
                audit(j,'precheck_pass',[epoch,active])
                passed[j].set()
                if not gates[j].wait(20):raise TimeoutError()
                if m!='locked':s.execute('begin immediate')
                epoch,active=s.execute('select epoch,active from grants where job=?',(j,)).fetchone()
                if m=='recheck' and (not active or int(grant)!=epoch):decision='denied'
                else:
                    s.execute('insert into effects values(?,?,?,?)',(j,eid,epoch,active))
                    decision='delivered'
                log(s,j,decision,f'{eid} payload={grant} current={epoch} active={active}')
            else:return self.send_error(404)
        if action=='attempt':audit(j,decision,state(j))
        if action=='resume':request(resume_routes[j],{'continue':True})
        self.reply()
receiver=ThreadingHTTPServer(('127.0.0.1',8137),Receiver)
threading.Thread(target=receiver.serve_forever,daemon=True).start()
for args in [['import:workflow','--input=workflow.json'],['publish:workflow','--id=OW022LocalRun001']]:
    subprocess.run([exe,*args],env=env,check=True)
server=start()
try:
    ready()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('OW_CHROMIUM'))
        context=browser.new_context()
        context.tracing.start(snapshots=True,screenshots=False)
        page=context.new_page()
        def click(j,label,expected=None):
            page.goto('http://127.0.0.1:8137/#'+j)
            page.locator('output').evaluate("e=>e.innerText=''")
            page.get_by_role('button',name=label).click()
            page.wait_for_function("label=>document.querySelector('output').innerText===label",arg=expected or label)
        rows=[]
        for j,(m,c) in cases.items():
            request('webhook/ow022',dict(job=j,grant=1))
            until(lambda:read('select eid from checkpoints where job=?',j))
            eid=read('select eid from checkpoints where job=?',j)[0][0]
            until(lambda:status(eid)=='waiting')
            with connect() as s:log(s,j,'waiting',eid)
            assert state(j)==[1,1,0]
            rows.append(dict(job=j,eid=eid,before=count(j),expected=int(c=='valid')))
        subprocess.run([sys.executable,"export.py",str(home/".n8n/database.sqlite"),str(out)],check=True)
        (out/"engine.json").rename(out/"waiting.json")
        server.terminate();server.wait(40)
        server=start();ready()
        for row in rows:
            j,eid=row['job'],row['eid']
            row['restart']=status(eid)
            assert row['restart']=='waiting' and count(j)==row['before']
            with connect() as s:log(s,j,'waiting_after_restart',eid)
            click(j,'Hervatten')
            m,c=cases[j]
            assert passed[j].wait(15)
            assert state(j)==[1,1,0]
            if c=='revoked':
                click(j,'Intrekken','BUSY' if m=='locked' else None)
            row['barrier']=state(j)
            assert row['barrier']==([2,0,0] if c=='revoked' and m!='locked' else [1,1,0])
            audit(j,'release',row['barrier'])
            gates[j].set()
            until(lambda:status(eid) in ('success','error'))
            row['terminal']=status(eid)
            assert row['terminal']=='success'
            if m=='locked' and c=='revoked':
                audit(j,'explicit_retry')
                click(j,'Intrekken')
        time.sleep(2)
        for row in rows:
            j=row['job']
            decisions=read("select event from journal where job=? and event in ('delivered','duplicate','denied')",j)
            assert len(decisions)==1
            row.update(after=count(j),decision=decisions[0][0])
            row['verdict']='PASS' if row['after']-row['before']==row['expected'] else 'FAIL'
            if j=='locked-revoked':row['verdict']='BLOCKED_BEFORE_EFFECT'
            print(row)
        context.tracing.stop(path=out/'browser.zip')
        info=dict(n8n=subprocess.check_output([exe,'--version'],env=env,text=True).strip(),playwright=version('playwright'),chromium=browser.version,rows=rows,events=events,journal=read('select * from journal order by seq'))
        (out/'results.json').write_text(json.dumps(info,indent=2))
        subprocess.run([sys.executable,"export.py",str(home/".n8n/database.sqlite"),str(out)],check=True)
        browser.close()
finally:
    server.terminate();server.wait(40)
    receiver.shutdown()
