"""Herbereken alle proeven vanuit een tijdelijke kopie, inclusief de tweede uitvoering."""
import tempfile, hashlib, shutil, subprocess, sys, os
from pathlib import Path
src=Path(__file__).resolve().parent
def run():
    if not __debug__: raise RuntimeError('Start zonder -O.')
    for line in (src/'SHA256SUMS').read_text().splitlines():
        h,f=line.split('  ',1)
        if hashlib.sha256((src/f).read_bytes()).hexdigest()!=h:raise RuntimeError('Bestand wijkt af: '+f)
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)
        for f in src.iterdir():
            if f.suffix in ('.py','.html','.sha256','.cjs','.md') or f.name=='bron02.csv':shutil.copy(f,path)
        for name in ['proef','controle03']:
            r=subprocess.run([sys.executable,'-B',name+'.py'],cwd=d,stdout=subprocess.PIPE,text=True,encoding='utf-8',env={**os.environ,'PYTHONUTF8':'1'})
            r.check_returncode()
            if name=='controle03':
                print(r.stdout.strip())
                assert r.stdout.strip()==(src/'audit.txt').read_text(encoding='utf-8').strip()
        for f in ('voorkeur.csv','uitvoering.csv','wissels.csv','getuigen.csv','vier_van_vijf.csv','totalen.json','gevoeligheid.json'):
            assert (src/f).read_bytes().replace(b'\r\n',b'\n')==(path/f).read_bytes().replace(b'\r\n',b'\n'),f
            print('Gelijk na normalisatie regeleinden',f)
        if shutil.which('node'):
            for app in ('scherm.cjs','screen.cjs'):subprocess.run(['node',app],cwd=d,check=True)
        else: print('Node niet gevonden. Alleen de extra schermcontrole is overgeslagen.')
if __name__=='__main__':run()
