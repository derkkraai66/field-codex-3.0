"""Reproduce the planned data in a new directory. Check six intentional observation errors."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,json,subprocess,sys,contextlib,copy,io
import second_read
root=Path(__file__).resolve().parent

def require(test,detail):
    if not test:raise RuntimeError(detail)
def main():
    with TemporaryDirectory() as work:
        new=Path(work)/'out'
        subprocess.run([sys.executable,str(root/'run.py'),str(new)],check=True)
        for saved in sorted((root/'data').iterdir()):
            if saved.is_file():
                path=new/saved.name
                if path.suffix=='.json':
                    require(json.loads(path.read_text('utf-8'))==json.loads(saved.read_text('utf-8')),saved.name)
                else:require(path.read_text('utf-8')==saved.read_text('utf-8'),saved.name)
        print('Reproductie komt overeen met alle bewaarde tabellen en verslagen.')
        records=json.loads((new/'runs.json').read_text('utf-8'))
    for table in ('sends','ledger','queries','grant_changes','decisions','cell'):
        alt=copy.deepcopy(records[:16])
        if table=='cell':alt.pop(3)
        else:
            r=alt[3]['reads'][table]
            r.pop(next(i for i,x in enumerate(r) if x['job']=='J'))
        try:
            with contextlib.redirect_stdout(io.StringIO()):second_read.verify(alt)
        except ValueError: print('Ontbrekend gegeven ontdekt in',table)
        else: raise RuntimeError('Ontbrekend gegeven bleef onopgemerkt in '+table)
    print('6 van 6 weglatingen ontdekt. Deze controles gebruiken bewerkte kopieën van de hoofdproef.')
if __name__=='__main__':main()
