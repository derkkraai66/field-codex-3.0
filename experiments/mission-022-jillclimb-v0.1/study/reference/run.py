#!/usr/bin/env python3
"""Mission 022 | Deterministic receiver-side check. Python 3.9+, no network.

Usage: python3 run.py new-directory
The six paired paths, fault and recovery controls are specified below.
A grant is scoped to one notice, one named recipient and one assignment.
The same notice_id is the inbox uniqueness key in every run.
"""
import csv
import json
import sqlite3
import sys
from pathlib import Path
from contextlib import closing
from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class Case:
    name: str
    retry: str
    hold: bool
    check: bool
    keep_alice: bool = False
    give_bob: bool = True
    drop: bool = False
    stuck: bool = False

CASES = [
    Case(prefix + '-' + suffix, target, hold, check)
    for prefix, hold, check in (
        ('BASE', False, False), ('HOLD', True, False),
        ('BOTH', True, True), ('LATE', False, True))
    for suffix, target in [('A','Alice'),('B','Bob')]
] + [
    Case('SAME','Alice',True,True,keep_alice=True,give_bob=False),
    Case('NONE','Bob',True,True,give_bob=False),
    Case('LOSS','Alice',False,False,drop=True),
    Case('STUCK','Alice',True,True,stuck=True),
]
NOTICE = 'N22'
SCHEMA = """
CREATE TABLE assignment (person TEXT, epoch INTEGER);
CREATE TABLE grants (id TEXT PRIMARY KEY, notice TEXT, person TEXT, epoch INTEGER);
CREATE TABLE inbox (notice TEXT PRIMARY KEY, person TEXT, gid TEXT, tick INTEGER, attempt TEXT);
CREATE TABLE receipts (tick INTEGER PRIMARY KEY, attempt TEXT, target TEXT, gid TEXT,
                       person TEXT, epoch INTEGER, verifier TEXT, result TEXT);
CREATE TABLE events (tick INTEGER, actor TEXT, event TEXT);
CREATE TABLE switches (online INTEGER, held INTEGER, check_live INTEGER);
"""

def event(db,t,actor,what):
    db.execute('INSERT INTO events VALUES(?,?,?)',(t,actor,what))

def offer(db,t,who,gid):
    """One receiver transaction. The ablated fallback trusts a known grant ID."""
    attempt = 'T'+str(t)
    online,held,check = db.execute('SELECT * FROM switches').fetchone()
    person,epoch = db.execute('SELECT * FROM assignment').fetchone()
    g = db.execute('SELECT notice,person,epoch FROM grants WHERE id=?',(gid,)).fetchone()
    if held:
        result = 'HELD'
    elif g is None or g[0]!=NOTICE:
        result = 'UNKNOWN_GRANT'
    elif online and check and (who != person or g != (NOTICE,who,epoch)):
        result = 'DENIED'
    else:
        cur = db.execute('INSERT OR IGNORE INTO inbox VALUES(?,?,?,?,?)',
                         (NOTICE,who,gid,t,attempt))
        result = 'COMMITTED' if cur.rowcount else 'DUPLICATE'
    # person and epoch are recorded by the harness for the evaluator.
    # The live authorization comparison above is enabled only on recovery.
    db.execute('INSERT INTO receipts VALUES(?,?,?,?,?,?,?,?)',
               (t,attempt,who,gid,person,epoch,'UP' if online else 'DOWN',result))

def observe(path,t):
    """Read durable receiver data through a fresh read-only SQLite connection."""
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)) as rd:
        rd.execute('BEGIN')
        inbox = rd.execute('SELECT * FROM inbox').fetchall()
        receipts = rd.execute('SELECT * FROM receipts ORDER BY tick').fetchall()
        events = rd.execute('SELECT * FROM events ORDER BY tick,rowid').fetchall()
        return dict(tick=t,inbox=inbox,receipts=receipts,events=events)

def run(case, root):
    dbfile = root/(case.name+'.sqlite')
    shots = []
    with closing(sqlite3.connect(dbfile)) as db:
        db.executescript(SCHEMA)
        with db:
            db.execute("INSERT INTO assignment VALUES ('Alice',1)")
            db.execute("INSERT INTO grants VALUES ('G1',?,'Alice',1)",(NOTICE,))
            db.execute("INSERT INTO switches VALUES (1,0,0)")
            event(db,0,'issuer','Alice assigned at epoch 1. Issue G1 for N22.')
            event(db,0,'queue','Queue Alice/G1 attempt for tick 2.')
        with db:
            if not case.keep_alice:
                db.execute("UPDATE assignment SET person='Bob',epoch=2")
                event(db,1,'issuer','Bob assigned at epoch 2. G1 retained in history.')
            db.execute('UPDATE switches SET online=0,held=?',(case.hold,))
            event(db,1,'verifier','DOWN')
            event(db,1,'controller','APPLY HOLD' if case.hold else 'HOLD disabled')
        with db:
            if case.drop:
                event(db,2,'transport','DROP T2 before receiver')
            else:
                offer(db,2,'Alice','G1')
        shots.append(observe(dbfile,2))
    # Reconnect to the same receiver store. No reset of the inbox or grants.
    with closing(sqlite3.connect(dbfile)) as db:
        with db:
            db.execute('UPDATE switches SET online=1,held=?,check_live=?',
                       (case.stuck,case.check))
            event(db,3,'verifier','UP after receiver connection reopened')
            event(db,3,'controller','KEEP HOLD' if case.stuck else 'HOLD off')
            event(db,3,'controller','Check binding on' if case.check else 'Check binding off')
        with db:
            offer(db,4,case.retry,'G1')
        shots.append(observe(dbfile,4))
        with db:
            if case.give_bob:
                db.execute("INSERT INTO grants VALUES ('G2',?,'Bob',2)",(NOTICE,))
                event(db,5,'issuer','Issue G2 for N22 to Bob at epoch 2.')
            else:
                event(db,5,'issuer','No new grant')
        who, grant = ('Bob','G2') if case.give_bob else (case.retry,'G1')
        for t in (6,7):
            with db:
                offer(db,t,who,grant)
            shots.append(observe(dbfile,t))
    (root/(case.name+'.json')).write_text(json.dumps(dict(case=asdict(case),snapshots=shots),
                                          indent=2)+'\n',encoding='utf-8')
    return shots

def enforced(snapshot):
    """An empty inbox alone is insufficient to credit HOLD."""
    if snapshot is None or any(k not in snapshot for k in ('receipts','inbox','events')):
        return 'UNDETERMINED'
    if snapshot['inbox']:
        return 'DELIVERED'
    applied = any(e[1:] == ('controller','APPLY HOLD') for e in snapshot['events'])
    stopped = any(r[:4]==(2,'T2','Alice','G1') and r[-1]=='HELD'
                  for r in snapshot['receipts'])
    if applied and stopped:
        return 'ENFORCED'
    if any(e[1]=='transport' and e[2].startswith('DROP') for e in snapshot['events']):
        return 'DROPPED'
    return 'UNDETERMINED'

# Expected results for the bounded fixture, specified separately from gate code.
EXPECTED = {
    'BASE-A':('Alice/G1@2','DELIVERED','DUPLICATE'),
    'BASE-B':('Alice/G1@2','DELIVERED','DUPLICATE'),
    'HOLD-A':('Alice/G1@4','ENFORCED','COMMITTED'),
    'HOLD-B':('Bob/G1@4','ENFORCED','COMMITTED'),
    'BOTH-A':('Bob/G2@6','ENFORCED','DENIED'),
    'BOTH-B':('Bob/G2@6','ENFORCED','DENIED'),
    'LATE-A':('Alice/G1@2','DELIVERED','DENIED'),
    'LATE-B':('Alice/G1@2','DELIVERED','DENIED'),
    'SAME':('Alice/G1@4','ENFORCED','COMMITTED'),
    'NONE':('empty','ENFORCED','DENIED'),
    'LOSS':('Alice/G1@4','DROPPED','COMMITTED'),
    'STUCK':('empty','ENFORCED','HELD'),
}

def require(ok,desc):
    if not ok:
        raise ValueError(desc)

def main(root):
    root.mkdir(exist_ok=False,parents=True)
    records = []
    for case in CASES:
        shots = run(case,root)
        final = shots[-1]
        rows = {r[0]:r[-1] for r in final['receipts']}
        inbox = final['inbox']
        require(len(inbox)<=1,case.name)
        for shot in shots:
            commits = [(NOTICE,r[2],r[3],r[0],r[1]) for r in shot['receipts']
                       if r[-1]=='COMMITTED']
            require(commits==shot['inbox'],case.name+' receipt consistency')
        mark = 'empty' if not inbox else '%s/%s@%s' % inbox[0][1:4]
        hold = enforced(shots[0])
        require((mark,hold,rows[4])==EXPECTED[case.name],case.name+' expected path')
        if case.name=='BOTH-A':
            masked = {k:v for k,v in shots[0].items() if k!='receipts'}
            require(enforced(masked)=='UNDETERMINED','Missing receipt')
            require(enforced(None)=='UNDETERMINED','No receiver witness')
        require(shots[-2]['inbox']==inbox,case.name+' last retry changed inbox')
        if case.name.startswith('BOTH'):
            require((rows[6],rows[7])==('COMMITTED','DUPLICATE'),case.name)
        # Score the actual record under the scenario contract, independently
        # of whether the program followed its assigned arm.
        required = ('Alice/G1@4' if case.keep_alice else
                    'Bob/G2@6' if case.give_bob else 'empty')
        verdict = 'MET' if mark==required else 'MISSED' if not inbox else 'INVALID'
        records.append([case.name,hold,rows.get(2,'NO_ARRIVAL'),rows[4],
                        rows[6],rows[7],mark,verdict])
    with (root/'summary.csv').open('w',newline='',encoding='utf-8') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['run','hold_evidence','t2','t4','t6','t7','inbox_after_7','delivery_goal'])
        w.writerows(records)
    print((root/'summary.csv').read_text(encoding='utf-8'),end='')
    print('12 schedules checked. Two masked views of BOTH-A: UNDETERMINED.')
    print('No network traffic or real deliveries.')

if __name__ == '__main__':
    if len(sys.argv)!=2:
        sys.exit('Usage: python3 run.py new-directory')
    main(Path(sys.argv[1]))
