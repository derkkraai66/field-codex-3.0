"""Read-only validation of packaged outcomes. Run after extraction, from this folder."""
import hashlib,sys,subprocess,tempfile,json
from pathlib import Path
def req(v,tag):
    if not v:raise RuntimeError(tag)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(*a):return subprocess.check_output([sys.executable,'-B',*map(str,a)])
for line in Path('SHA256SUMS').read_text().splitlines():
    sha,name=line.split('  ',1)
    req(digest(name)==sha,name)
for prefix,exe in [('', 'run.py'),('repair/','run_repair.py')]:
    a=Path(prefix+'results')
    b=Path(prefix+'repeat')
    def data(root):return {p.relative_to(root):digest(p) for p in root.rglob('*') if p.is_file() and p.name!='run.json' and not p.name.endswith(('-shm','-wal'))}
    req(data(a)==data(b),'repeat '+prefix)
    for folder in (a,b):
        meta=json.loads((folder/'run.json').read_text())
        req(meta.get('code_sha256',meta.get('runner_sha256'))==digest(prefix+exe),'runner')
        if not prefix:req(meta['frozen_manifest_sha256']==digest('plan.sha256'),'plan manifest')
for base,path in [('','results'),('repeat-','repeat')]:
    for script,expected in [('verify_db.py',base+'check.json'),('contrast.py','contrast.json')]:
        req(json.loads(run(script,path))==json.loads(Path(expected).read_text()),script)
    with tempfile.TemporaryDirectory() as temp:
        dest=Path(temp)/'review'
        run('audit.py',path,dest)
        for f in ('observations.csv','audit.json'):req(digest(dest/f)==digest(Path('analysis')/f),f)
    out=run('repair/check_repair.py','repair/'+path).decode().splitlines()
    req(out==Path('repair/'+base+'check.csv').read_text().splitlines(),'repair')
print('OK. Both recorded rounds, replayed decisions, effects, paired controls, forecasts and rollback contrasts agree. Includes observed failures.')
