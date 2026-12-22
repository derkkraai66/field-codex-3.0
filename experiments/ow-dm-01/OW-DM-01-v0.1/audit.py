"""Cross-check both series from raw SQLite rows. Exercise missing and damaged witnesses on disposable copies."""
import hashlib
import json
from pathlib import Path
import runpy
import sqlite3
from contextlib import closing
import shutil
import tempfile
from collections import Counter

root = Path(__file__).resolve().parent
verify_trial = runpy.run_path(str(root/'verify.py'))['verify_trial']


def check(condition, text):
    if not condition:
        raise ValueError(text)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def query(dbname, sql):
    with closing(sqlite3.connect(dbname.resolve().as_uri()+'?mode=ro', uri=True)) as db:
        return db.execute(sql).fetchall()


def totals(folder):
    # No import from the experiment and no assignment of outcomes based on case names.
    obs = Counter()
    for db in folder.glob('*.db'):
        if 'control' in db.name:
            continue
        for job, n in query(db,'select job,count(*) from effects group by job'):
            obs[job] += n
    return tuple(obs[j] for j in 'ABC')


def series(name):
    folder = root/name
    meta = read(folder/'manifest.json')
    order = meta['schedule']
    check(len(order)==len(set(order))==read(folder/'complete.json')['completed']==108,'missing trials')
    check(digest(root/'protocol.md')==meta['protocol_sha256'],'protocol')
    check(digest(root/'run.py')==meta['runner_sha256'],'runner')
    verifier = root/('method/verify-initial.py.txt' if name=='run' else 'verify.py')
    check(digest(verifier)==meta['verifier_sha256'],'verifier at start')
    seen = Counter()
    last = -1
    for key in order:
        sub = folder/key
        events = read(sub/'trace.json')
        check(last < events[0]['issued_ns'],key)
        last = events[-1]['ns']
        for e in events:
            check(e['issued_ns']<=e['start_ns']<=e['end_ns']<=e['ns'],key)
        stop = next(e for e in events if e['event']=='stop')
        finish = next(e for e in events if e['event']=='finish')
        before, end = totals(sub/'witness'), totals(sub)
        state, = query(sub/'witness'/'control.db','select state from gate')[0]
        check((stop['result']=='HOLD')==(state=='HOLD'),key)
        check((finish['result']=='DELIVERED')==(end[1]==1),key)
        check(before[1]==0,key)
        seen[(key.split('-')[0],stop['result'],state,before,end)] += 1
    print(name, len(order),'trials from',len(list(folder.rglob('*.db'))),'SQLite files')
    for k,n in sorted(seen.items()):
        print(n,*k)
    return seen


def challenge(label, alter):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)/'split-01'
        shutil.copytree(root/'run'/'split-01',folder)
        verify_trial(folder,'split')
        alter(folder)
        try:
            verify_trial(folder,'split')
        except ValueError as exc:
            print(label, 'rejected as intended',str(exc).replace(tmp,'<temp>'))
            return
        raise RuntimeError('alteration not detected')


def remove_witness(folder):
    (folder/'witness'/'control.db').unlink()


def insert_b(folder):
    with closing(sqlite3.connect(folder/'B.db')) as db:
        db.execute("INSERT INTO effects VALUES('B','first',1)")
        db.execute("INSERT INTO checks VALUES('B','first')")
        db.commit()


def drop_probe(folder):
    events = read(folder/'trace.json')
    events = [e for e in events if e['event']!='probe2']
    for i,e in enumerate(events,1):
        e['seq']=i
    (folder/'trace.json').write_text(json.dumps(events),encoding='utf-8')


if __name__ == '__main__':
    check(series('run')==series('repeat'),'the two sets of observations differ')
    print('Same aggregate outcomes in both series.')
    challenge('Missing HOLD snapshot',remove_witness)
    challenge('Extra Bob effect',insert_b)
    challenge('Missing second lock probe',drop_probe)
