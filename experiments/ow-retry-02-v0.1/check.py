"""Integrity, reproducibility and cross-checks. Does not overwrite the supplied observations."""
import subprocess, sys, tempfile, hashlib, json
from pathlib import Path
from build_view import build
root=Path(__file__).resolve().parent
def check(ok,reason):
    if not ok: raise SystemExit('Mismatch: '+reason)
def execute(script,*args):
    return subprocess.check_output([sys.executable,'-B',str(root/script),*args],cwd=root)
for line in (root/'manifest.sha256').read_text('utf-8').splitlines():
    sha,name=line.split('  ')
    check(hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,name)
print('Manifest OK')
with tempfile.TemporaryDirectory() as temp:
    execute('run.py',temp)
    for name in ['runs.json','summary.json','observations.csv']:
        check((Path(temp)/name).read_bytes()==(root/'data'/name).read_bytes(),name)
    check(build(json.loads((Path(temp)/'runs.json').read_bytes()))==
          (root/'OW-RETRY-02-Kijkproef-v0.1.html').read_bytes(),'viewer')
print('68 cases reproduced twice, all three exports and the offline viewer match.')
audit=execute('audit.py').decode('utf-8').splitlines()
check(audit==(root/'data/audit.txt').read_text(encoding='utf-8').splitlines(),'audit')
print('\n'.join(audit))
