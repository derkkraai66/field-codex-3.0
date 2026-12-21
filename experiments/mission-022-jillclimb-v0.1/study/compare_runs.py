"""Compare byte strings from 2 executions. No experiment imports."""
import hashlib, json, sys
from pathlib import Path
def manifest(path):
    skip={'run.json','reference-check.json','check.json','trace-check.json'}
    return {f.relative_to(path).as_posix():hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted(path.rglob('*')) if f.is_file() and f.name not in skip}
a,b=map(Path,sys.argv[1:])
items=manifest(a)
other=manifest(b)
if items!=other: raise ValueError([name for name in set(items)|set(other) if items.get(name)!=other.get(name)])
c,d=[json.loads((x/'run.json').read_bytes()) for x in (a,b)]
timekeys=('start_utc','end_utc')
if {k:v for k,v in c.items() if k not in timekeys}!={k:v for k,v in d.items() if k not in timekeys}: raise ValueError('Different non-time metadata')
print(json.dumps(dict(comparison='PASS',identical_artifacts=len(items),
    ignored='Separate verifier reports excluded. Run metadata compared except UTC start/end.',
    second_run=d,sha256=items),indent=2))
