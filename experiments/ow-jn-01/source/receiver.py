"""OW-JN-01. English port of the historical SQLite receiver, both revisions.

The experiment fixes one withdrawal target, grant A1, one issuer P and a
single independent letter B. No identity verification or network transport.
The receiver has no access to the expected outcomes or to the schedule.
"""
from contextlib import closing
import json
import sqlite3

A = ('A', 'box-A', 'A1')
B = ('B', 'box-B', 'B1')
D = ('A', 'box-A', 'A2')
START = [(0, 'P', 'A', 'A1', 'YES', 'Deliver letter A once.'),
         (0, 'Q', 'B', 'B1', 'YES', 'Deliver letter B once.')]
SCHEMA = """
CREATE TABLE history(t INTEGER, actor TEXT, letter TEXT, grant_id TEXT, answer TEXT, wording TEXT);
CREATE TABLE request(grant_id TEXT, actor TEXT, authorized INTEGER, reason TEXT,
                     evidence INTEGER, phase TEXT, PRIMARY KEY({key}));
CREATE TABLE inbox(letter TEXT PRIMARY KEY, destination TEXT, grant_id TEXT, attempt TEXT, tick INTEGER);
CREATE TABLE receipt(attempt TEXT PRIMARY KEY, tick INTEGER, letter TEXT, destination TEXT,
                     grant_id TEXT, answer TEXT, basis TEXT);
CREATE TABLE outage(letter TEXT PRIMARY KEY);
"""


def start(path, revision):
    # v0.1 intentionally keeps the observed defect. A rejected request uses
    # the only slot available to its grant. v0.2 scopes the slot by actor.
    key = {'0.1': 'grant_id', '0.2': 'grant_id, actor'}[revision]
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript(SCHEMA.format(key=key))
        db.executemany('INSERT INTO history VALUES (?,?,?,?,?,?)', START)
    return json.dumps([A, B]).encode()


def scalar(db, sql, *params):
    result = db.execute(sql, params).fetchone()
    return result[0] if result else None


def update(db, revision, policy, event, tick, pending=None):
    """N and R are separate transactions. A failed N never counts as receipt."""
    fixed = revision == '0.2'
    with db:
        db.execute('BEGIN IMMEDIATE')
        if event == 'N':
            actor, ref, reason, evidence = pending
            allowed = scalar(db, "SELECT 1 FROM history WHERE grant_id=? AND actor=? AND answer='YES'",
                             ref, actor)
            sql = 'INSERT INTO request VALUES (?,?,?,?,?,?)'
            if fixed:
                sql += ' ON CONFLICT(grant_id,actor) DO NOTHING'
            db.execute(sql, (ref, actor, int(bool(allowed)), reason, evidence,
                             'RECEIVED' if allowed else 'UNAUTHORIZED'))
        elif event == 'R':
            # Only one eligible withdrawal exists in this bounded model.
            sql = 'SELECT grant_id,actor,evidence FROM request WHERE authorized=1'
            if fixed:
                sql += " AND phase<>'FINAL'"
            row = db.execute(sql).fetchone()
            if row is None:
                return
            ref, actor, evidence = row
            clause = ' AND authorized=1' if fixed else ''
            if policy in ('wait_for_proof', 'require_proof') and not evidence:
                db.execute("UPDATE request SET phase='PROOF_REQUESTED' WHERE grant_id=?" + clause, (ref,))
                return
            db.execute("UPDATE request SET phase='FINAL' WHERE grant_id=?" + clause, (ref,))
            db.execute("INSERT INTO history VALUES(? ,?,'A',?,'NO','Withdraw this grant.')",
                       (tick, actor, ref))
            if policy == 'rewrite':
                db.execute("UPDATE history SET answer='ERROR' WHERE grant_id=? AND t=0", (ref,))
        elif event == 'G':
            db.execute("INSERT INTO history VALUES(?,'P','A','A2','YES','Deliver letter A once.')", (tick,))
        elif event == 'X':
            db.execute("INSERT INTO outage VALUES ('A')")
        elif event == 'Z':
            db.execute("DELETE FROM outage WHERE letter='A'")
        else:
            raise ValueError(event)


def check(db, policy, job):
    letter, _, ref = job
    if policy == 'cache':
        return 'DELIVER', 'QUEUED_YES'
    if scalar(db, 'SELECT 1 FROM outage WHERE letter=?', letter):
        return 'HOLD', 'UNAVAILABLE'
    if policy == 'stop_all' and scalar(db, 'SELECT 1 FROM request WHERE authorized=1'):
        return 'DENY', 'GLOBAL_STOP'
    if policy != 'registry_only':
        phase = scalar(db, 'SELECT phase FROM request WHERE grant_id=? AND authorized=1', ref)
        if phase == 'RECEIVED':
            return 'HOLD', 'WITHDRAWAL_RECEIVED'
        if phase == 'PROOF_REQUESTED' and policy == 'wait_for_proof':
            return 'HOLD', 'AWAITING_PROOF'
    latest = db.execute('SELECT grant_id,answer FROM history WHERE letter=? ORDER BY t DESC LIMIT 1',
                        (letter,)).fetchone()
    if not latest:
        return 'HOLD', 'UNKNOWN'
    if latest[1] != 'YES':
        return 'DENY', 'WITHDRAWN'
    if policy != 'ignore_version' and latest[0] != ref:
        return 'DENY', 'STALE_VERSION'
    return 'DELIVER', 'CURRENT_YES'


def attempt(db, policy, job, tick, code, earlier=None):
    with db:
        db.execute('BEGIN IMMEDIATE')
        if scalar(db, 'SELECT 1 FROM inbox WHERE letter=?', job[0]):
            answer, basis = 'DUPLICATE', 'ALREADY_DELIVERED'
        elif policy == 'precheck' and earlier:
            answer, basis = earlier
            basis = 'PRECHECK_' + basis
        else:
            answer, basis = check(db, policy, job)
        if answer == 'DELIVER':
            db.execute('INSERT INTO inbox VALUES(?,?,?,?,?)', (*job, code, tick))
        db.execute('INSERT INTO receipt VALUES(?,?,?,?,?,?,?)', (code, tick, *job, answer, basis))


def observe(path):
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as reader:
        reader.execute('BEGIN')
        result = {table: [list(row) for row in reader.execute('SELECT * FROM ' + table + ' ORDER BY rowid')]
                  for table in ('history', 'request', 'inbox', 'receipt', 'outage')}
        result['yesterday'] = scalar(reader, "SELECT answer FROM history WHERE t=0 AND grant_id='A1'")
        return result


def simulate(path, revision, policy, schedule, actor, reason, evidence):
    checkpoint = start(path, revision)
    events = []
    db = sqlite3.connect(path)
    first, other = A, B
    earlier = pending = None
    try:
        for tick, event in enumerate('J' + schedule):
            if event == 'S':
                pending = (actor, 'A1', reason, evidence)
            elif event == 'V':
                earlier = check(db, policy, first)
            elif event in 'NRGXZ':
                update(db, revision, policy, event, tick, pending)
            elif event in 'CTDB':
                if event == 'T':
                    db.close()
                    db = sqlite3.connect(path)
                    first, other = map(tuple, json.loads(checkpoint))
                job = {'C': first, 'T': first, 'B': other, 'D': D}[event]
                attempt(db, policy, job, tick, event, earlier if event == 'C' else None)
            elif event != 'J':
                raise ValueError(event)
            shot = dict(t=tick, step=event, **observe(path))
            if event == 'S':
                shot['statement'] = list(pending)
            if event == 'V':
                shot['precheck'] = list(earlier)
            if event == 'T':
                shot['restored'] = json.loads(checkpoint)
            events.append(shot)
    finally:
        db.close()
    events.append(dict(t=len(events), step='E', **observe(path)))
    return events
