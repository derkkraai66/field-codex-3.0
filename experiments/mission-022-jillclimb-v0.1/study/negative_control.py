"""Post-run check: do the two verifiers detect an omitted revocation?"""
import sqlite3,subprocess,shutil,tempfile,pathlib,sys
from contextlib import closing
base=pathlib.Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as trial:
    p=pathlib.Path(trial)/'negative'
    shutil.copytree(base/'results',p)
    with closing(sqlite3.connect(p/'extension'/'restore-resume-gap.sqlite')) as db,db:
        n=db.execute("delete from audit where phase='REVOKE'").rowcount
        if n!=1: raise RuntimeError(n)
    for check,expected in [('check_results.py','phase order'),('check_traces.py','all audit rows')]:
        a=subprocess.run([sys.executable,'-B',str(base/check),str(p)],text=True,capture_output=True)
        if a.returncode==0 or expected not in a.stderr: raise RuntimeError(a.stderr)
        print(check,'detected omission in disposable copy:',expected)
