"""Compare exactly what was visible before and after rollback vs an empty run."""
import json,sqlite3,sys
from contextlib import closing
from pathlib import Path
p=Path(sys.argv[1])
def read(a,b,c):
    with closing(sqlite3.connect((p/(a+'.sqlite')).resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        return [r[1:] for r in db.execute('select * from '+b+' where c=? order by rowid',(c,))]
def trace(c):
    return {f+'.'+t:read(f,t,c) for f,t in [('witness','receipts'),('acknowledged-source','entries'),('intake','entries'),('registry','items'),('registry','seals'),('receiver','reads'),('receiver','attempts'),('receiver','effects')]}
a,b=trace('L0733'),trace('L0743')
if a['witness.receipts'] or b['witness.receipts']!=[(1,'WITHDRAW',-1,-1)] or b['acknowledged-source.entries']!=[(1,'WITHDRAW',-1)]:
    raise ValueError('receipt evidence')
keys=[k for k in a if k.split('.')[0] in ('intake','registry','receiver')]
if not all(a[k] and a[k]==b[k] for k in keys):raise ValueError('distinguishable')
print(json.dumps(dict(empty=a,rollback=b,equal_after_removing_case_id=keys),indent=2))
