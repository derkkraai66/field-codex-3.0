"""Read-only check of the baseline. Usage: python3 check.py [replay-directory]"""
import csv
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from collections import Counter
from contextlib import closing

def check(ok, *msg):
    if not ok:
        raise ValueError(msg)

base = Path(__file__).resolve().parent
folder = Path(sys.argv[1]) if len(sys.argv)>1 else base/'replay'
sources = json.loads((base/'source.json').read_text(encoding='utf-8'))
identical = []
for item in sources['files']:
    src = base/Path(item['path']).relative_to('experiments/mission-022')
    raw = src.read_bytes()
    check(len(raw)==item['size'] and hashlib.sha256(raw).hexdigest()==item['sha256'],src.name)
    check(hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==item['sha'],src.name)
    if src.name!='run.py':
        check((folder/src.name).read_bytes()==raw,src.name)
        identical.append(src.name)
with (folder/'summary.csv').open(encoding='utf-8') as fp:
    rows = list(csv.DictReader(fp))
check(len(rows)==len(set(r['run'] for r in rows))==12,'12 cases')
stats = Counter()
for row in rows:
    name = row['run']
    log = json.loads((folder/(name+'.json')).read_text(encoding='utf-8'))
    shots = log['snapshots']
    check([s['tick'] for s in shots]==[2,4,6,7],name,'ticks')
    db = (folder/(name+'.sqlite')).resolve().as_uri()+'?mode=ro'
    with closing(sqlite3.connect(db,uri=True)) as reader:
        reader.execute('BEGIN')
        check(reader.execute('PRAGMA integrity_check').fetchall()==[('ok',)],name,'db')
        for s in shots:
            stats['checkpoints'] += 1
            t = s['tick']
            for tbl in ['inbox','receipts','events']:
                actual = [list(r) for r in reader.execute(f'SELECT * FROM {tbl} WHERE tick<=? ORDER BY tick,rowid',(t,))]
                check(s[tbl]==actual,name,t,tbl)
            commits = [['N22',r[2],r[3],r[0],r[1]] for r in s['receipts'] if r[7]=='COMMITTED']
            check(commits==s['inbox'],name,t,'commits')
            result = next((r[-1] for r in s['receipts'] if r[0]==t),'NO_ARRIVAL')
            check(result==row[f't{t}'],name,t,result)
        inbox = shots[-1]['inbox']
        stats['receipts']+=len(shots[-1]['receipts'])
        stats['inbox_rows']+=len(inbox)
        marker = '%s/%s@%s' % tuple(inbox[0][1:4]) if inbox else 'empty'
        required = {'SAME':'Alice/G1@4','NONE':'empty'}.get(name,'Bob/G2@6')
        verdict = 'MET' if marker==required else 'INVALID' if inbox else 'MISSED'
        check(marker==row['inbox_after_7'] and verdict==row['delivery_goal'],name,'goal')
        stats[verdict]+=1
print(json.dumps({'pinned_commit':sources['commit'],'verified_blobs':len(sources['files']),
  'files_matched_byte_for_byte':sorted(identical),'schedules':len(rows),'counts':dict(stats),
  'scope':'Original Python and SQLite baseline. Same databases, fresh read-only connections. No jillclimb claim.'},indent=2))
