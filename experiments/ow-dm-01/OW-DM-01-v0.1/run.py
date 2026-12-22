#!/usr/bin/env python3
"""OW-DM-01 v0.1. Synthetic local study. Use a NEW directory."""
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, multiprocessing as mp, os, platform, random, sqlite3, sys, time, traceback

HOME = Path(__file__).resolve().parent
CASES = ['legacy','record','shared','split','bypass','valid','wrong','readgap','late']
SHARED = {'legacy','record','shared'}
TIMEOUT = 0.050
REPS, SEED = 12, 22122026


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    with path.open('x', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def work(job, shared):
    return 'shared.db' if shared else job + '.db'


def control(job):
    return 'control.db' if job == 'B' else job + '-control.db'


def open_db(name, ro=False):
    uri = Path(name).resolve().as_uri() + ('?mode=ro' if ro else '?mode=rw')
    return sqlite3.connect(uri, uri=True, timeout=TIMEOUT, isolation_level=None)


def setup(folder, shared):
    folder.mkdir()
    (folder / 'witness').mkdir()
    for name in sorted({work(j, shared) for j in 'ABC'}):
        with closing(sqlite3.connect(folder / name)) as db:
            db.executescript('''
                CREATE TABLE grants(job TEXT PRIMARY KEY,active INTEGER);
                CREATE TABLE effects(job TEXT PRIMARY KEY,attempt TEXT,grant_version INTEGER);
                CREATE TABLE checks(job TEXT,attempt TEXT);
            ''')
            db.executemany('INSERT INTO grants VALUES(?,1)',
                           [(j,) for j in 'ABC' if work(j, shared) == name])
            db.commit()
    for job in 'ABC':
        with closing(sqlite3.connect(folder / control(job))) as db:
            db.executescript('''
                CREATE TABLE gate(job TEXT PRIMARY KEY,state TEXT,version INTEGER);
                CREATE TABLE changes(job TEXT,issuer TEXT,state TEXT,version INTEGER);
            ''')
            db.execute("INSERT INTO gate VALUES(?,'OPEN',1)", (job,))
            db.commit()


def lock_error(exc, database):
    if exc.sqlite_errorcode != sqlite3.SQLITE_BUSY:
        raise exc
    return dict(result='BUSY', sqlite=exc.sqlite_errorname, database=database)


class Receiver:
    """One algorithm for A/B/C. Never force a decision based on destination."""
    def __init__(self, job, shared, mode):
        self.job, self.mode = job, mode
        self.workfile, self.gatefile = work(job, shared), control(job)
        self.tx = self.guard = None
        self.decision = None

    def close(self):
        for db in (self.tx, self.guard):
            if db is not None:
                db.close()
        self.tx = self.guard = None

    def begin(self, attempt):
        self.attempt = attempt
        self.tx = open_db(self.workfile)
        try:
            self.tx.execute('BEGIN IMMEDIATE')
        except sqlite3.OperationalError as exc:
            self.close()
            return lock_error(exc, self.workfile)
        active, = self.tx.execute('SELECT active FROM grants WHERE job=?', (self.job,)).fetchone()
        if active != 1:
            raise RuntimeError('invalid fixture')
        self.tx.execute('INSERT INTO checks VALUES(?,?)', (self.job, attempt))
        self.decision = None
        return dict(active=active, database=self.workfile, in_transaction=self.tx.in_transaction)

    def decide(self):
        if not self.tx.in_transaction:
            raise RuntimeError('no active delivery transaction')
        state, version = None, None
        if self.mode == 'guarded':
            # Serialize with the controller until after the work transaction ends.
            self.guard = open_db(self.gatefile)
            self.guard.execute('BEGIN IMMEDIATE')
            state, version = self.guard.execute('SELECT state,version FROM gate WHERE job=?',
                                                (self.job,)).fetchone()
        elif self.mode == 'read':
            with closing(open_db(self.gatefile, True)) as conn:
                state, version = conn.execute('SELECT state,version FROM gate WHERE job=?',
                                              (self.job,)).fetchone()
        elif self.mode != 'ignore':
            raise RuntimeError('unknown mode')
        if self.mode == 'ignore' or (state, version) == ('OPEN', 1):
            self.decision = 'ALLOW'
        elif state == 'HOLD':
            self.decision = 'HOLD'
        else:
            self.decision = 'DENIED'
        return dict(result=self.decision, observed=state, version=version,
                    guard_locked=bool(self.guard and self.guard.in_transaction),
                    work_locked=self.tx.in_transaction)

    def finish(self):
        try:
            if self.decision == 'ALLOW':
                previous = self.tx.execute('SELECT 1 FROM effects WHERE job=?', (self.job,)).fetchone()
                if previous:
                    self.tx.rollback()
                    return dict(result='DUPLICATE', action='ROLLBACK')
                self.tx.execute('INSERT INTO effects VALUES(?,?,1)', (self.job, self.attempt))
                self.tx.commit()
                return dict(result='DELIVERED', action='COMMIT')
            if self.decision not in ('HOLD','DENIED'):
                raise RuntimeError('missing decision')
            self.tx.rollback()
            return dict(result='HELD' if self.decision == 'HOLD' else 'DENIED', action='ROLLBACK')
        finally:
            self.close()  # The guard is released last.

    def handle(self, event):
        if event == 'locked':
            return self.begin('first')
        if event == 'GO':
            return self.decide()
        if event == 'finish':
            return self.finish()
        attempt = 'first' if event == 'attempt' else event
        response = self.begin(attempt)
        if response.get('result') == 'BUSY':
            return response
        check = self.decide()
        out = self.finish()
        out.update(decision=check['result'], observed=check['observed'], version=check['version'])
        if out['result'] == 'HELD':
            out['result'] = 'HOLD'
        return out


def change(event, issuer, database):
    """Fixture identity represents an already identified caller. No external auth."""
    evidence = dict(issuer=issuer, database=database, job='B')
    if issuer is None:
        return dict(result='NONE', **evidence)
    if issuer != 'owner-B':
        return dict(result='REJECTED', **evidence)
    with closing(open_db(database)) as db:
        try:
            db.execute('BEGIN IMMEDIATE')
        except sqlite3.OperationalError as exc:
            return {**evidence, **lock_error(exc, database)}
        if database != control('B'):
            db.execute("UPDATE grants SET active=0 WHERE job='B'")
            db.commit()
            return dict(result='REVOKED', **evidence)
        old, new, version = ('HOLD','REVOKED',3) if event == 'resolve' else ('OPEN','HOLD',2)
        changed = db.execute("UPDATE gate SET state=?,version=? WHERE job='B' AND state=? AND version=?",
                             (new,version,old,version-1)).rowcount
        if changed != 1:
            raise RuntimeError('invalid transition')
        db.execute("INSERT INTO changes VALUES('B',?,?,?)", (issuer,new,version))
        db.commit()
        return dict(result=new, version=version, **evidence)


def observe(event, shared):
    if event in ('probe1', 'probe2'):
        database = work('B', shared)
        with closing(open_db(database)) as probe:
            try:
                probe.execute('BEGIN IMMEDIATE')
            except sqlite3.OperationalError as exc:
                return lock_error(exc, database)
            probe.rollback()
            return dict(result='FREE', database=database)
    rows = []
    # Backups preserve the committed view BEFORE Bob can finish.
    for name in sorted({work(j, shared) for j in 'ABC'} | {control('B')}):
        with closing(open_db(name, True)) as db:
            if name == control('B'):
                gate, version = db.execute("SELECT state,version FROM gate WHERE job='B'").fetchone()
            else:
                rows.extend(db.execute('SELECT job,attempt,grant_version FROM effects ORDER BY job'))
            if event == 'during':
                with closing(sqlite3.connect(Path('witness') / name)) as backup:
                    db.backup(backup)
    counts = [sum(r[0] == j for r in rows) for j in 'ABC']
    return dict(counts=counts, gate=gate, version=version, rows=sorted(rows))


def actor(inbox, replies, folder, role, shared, mode):
    os.chdir(folder)
    receiver = Receiver(role, shared, mode) if role in ('A','B','C') else None
    try:
        while True:
            event, args = inbox.recv()
            if event == 'exit':
                return
            start = time.monotonic_ns()
            if role == 'control':
                record = change(event, *args)
            elif role == 'observer':
                record = observe(event, shared)
            else:
                record = receiver.handle(event)
            replies.send(dict(pid=os.getpid(),start_ns=start,end_ns=time.monotonic_ns(),**record))
    except BaseException:
        replies.send({'error':traceback.format_exc()})
    finally:
        if receiver:
            receiver.close()
        inbox.close()
        replies.close()


def trial(ctx, folder, case):
    shared = case in SHARED
    mode = ('ignore' if case in ('legacy','record','bypass')
            else 'read' if case == 'readgap' else 'guarded')
    target = work('B', shared) if case == 'legacy' else control('B')
    issuer = {'wrong':'owner-A','valid':None}.get(case,'owner-B')
    after_check = case in ('readgap','late')
    setup(folder, shared)
    peers, trace, sent = {}, [], {}

    def start(role):
        rx, tx = ctx.Pipe(duplex=False)
        inbox, replies = ctx.Pipe(duplex=False)
        p = ctx.Process(target=actor, args=(rx, replies, folder, role, shared, mode))
        p.start()
        rx.close()
        replies.close()
        peers[role] = (tx,inbox,p)

    def retire(role):
        pipe, inbox, proc = peers.pop(role)
        if proc.is_alive():
            pipe.send(('exit', ()))
        pipe.close()
        inbox.close()
        proc.join(3)
        if proc.is_alive():
            proc.terminate()
            proc.join()
        if proc.exitcode != 0:
            raise RuntimeError((role, proc.exitcode))

    def send(role, event, *args):
        sent[role] = (event, time.monotonic_ns())
        peers[role][0].send((event,args))

    def receive(role):
        _, pipe, worker = peers[role]
        event, issued = sent.pop(role)
        if not pipe.poll(10):
            raise TimeoutError((folder,role,event))
        reply = pipe.recv()
        if 'error' in reply:
            raise RuntimeError(reply['error'])
        if reply['pid'] != worker.pid:
            raise RuntimeError('unexpected worker')
        trace.append(dict(seq=len(trace)+1, who=role, event=event, issued_ns=issued,
                          ns=time.monotonic_ns(), **reply))
        return reply

    def ask(role,event,*args):
        send(role,event,*args)
        return receive(role)

    def pair(event):
        for role in 'AC':
            send(role,event)
        for role in 'AC':
            receive(role)  # Receive order does not determine commit order.

    try:
        for role in ['A','B','C','control','observer']:
            start(role)
        ask('B','locked')
        ask('observer','probe1')
        if after_check:
            ask('B','GO')
        stop = ask('control','stop',issuer,target)
        pair('attempt')
        ask('observer','during')
        if not after_check:
            ask('B','GO')
        ask('observer','probe2')
        ask('B','finish')
        ask('observer','after')
        if shared:
            pair('retry')
        if case == 'late':
            stop = ask('control','stop_retry',issuer,target)
        if stop['result'] == 'HOLD':
            ask('B','stale')
            ask('control','resolve',issuer,target)
            retire('B')
            start('B')
            ask('B','restart')
        retire('B')
        ask('observer','final')
    finally:
        save(folder / 'trace.json', trace)
        for role in list(peers):
            retire(role)


def now():
    return datetime.now(timezone.utc).isoformat()


def main(out):
    protocol = sha(HOME/'protocol.md')
    if protocol != (HOME/'protocol.sha256').read_text().split()[0]:
        raise RuntimeError('protocol identity changed')
    ctx = mp.get_context('fork' if 'fork' in mp.get_all_start_methods() else 'spawn')
    seed = random.Random(SEED)
    schedule = []
    for i in range(1, REPS+1):
        order = CASES.copy()
        seed.shuffle(order)
        schedule.extend((case, f'{case}-{i:02}') for case in order)
    out.mkdir(exist_ok=False)
    save(out/'manifest.json', dict(study='OW-DM-01 v0.1', cases=CASES, repetitions=REPS,
         seed=SEED, schedule=[name for _,name in schedule], start_utc=now(),
         python=platform.python_version(), system=platform.system(), sqlite=sqlite3.sqlite_version,
         multiprocessing=ctx.get_start_method(), sqlite_timeout_s=TIMEOUT, protocol_sha256=protocol,
         runner_sha256=sha(HOME/'run.py'), verifier_sha256=sha(HOME/'verify.py')))
    for case, name in schedule:
        trial(ctx,out/name,case)
        print(name, flush=True)
    save(out/'complete.json', {'completed':len(schedule),'end_utc':now()})


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -I run.py NEW_DIRECTORY')
    main(Path(sys.argv[1]).resolve())
