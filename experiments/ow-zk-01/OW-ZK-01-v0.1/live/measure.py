"""One-host wall-time race. Four actors and a separate read-only observer."""
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import platform
import random
import sqlite3
import sys
import time

now = time.monotonic_ns
ROOT = Path(__file__).resolve().parent
POLL_MS = dict(source=2, reviewer=3, relay=5, receiver=7)
OFFSET_MS = dict(source=9000, reviewer=-2300, relay=3000, receiver=-6000)
# review, effect wait, outgoing wait in ms, apply correction, original
CASES = dict(early=(3,100,0,False,26), late=(100,5,0,False,26),
             protected=(3,100,0,True,26), slow_forward=(3,60,100,True,26),
             valid=(3,100,0,True,25))


def record(log, role, name, start, end, value):
    log.append(dict(pid=os.getpid(), actor=role, action=name,
                    lo_ns=start, hi_ns=end, display_ms=end//1000000+OFFSET_MS[role],
                    value=value))


def receive(log, role, pipe, label):
    while not pipe.poll(0):
        time.sleep(POLL_MS[role]/1000)
    start = now()
    data = pipe.recv()
    end = now()
    record(log,role,label,start,end,data)
    return data


def send(log, role, pipe, label, data):
    start = now()
    pipe.send(data)
    record(log,role,label,start,now(),data)


def source(inbox, back, review, output, report):
    while (item := inbox.recv()) is not None:
        job, design = item
        review_ms, wait_ms, extra_ms, guard, value = CASES[design]
        log = []
        proposal = [job,17,8,value]
        send(log,'source',output,'order',proposal+[wait_ms,guard])
        send(log,'source',review,'ask',proposal+[review_ms])
        reply = receive(log,'source',back,'return')
        if reply[0] != job or reply[1] != 17+8:
            raise ValueError('bad reply')
        if extra_ms:
            time.sleep(extra_ms/1000)
        send(log,'source',output,'forward',reply)
        report.send(log)
    review.send(None)
    output.send(None)


def reviewer(inbox, outbox, report):
    while True:
        log = []
        data = receive(log,'reviewer',inbox,'review')
        if data is None:
            outbox.send(None)
            return
        job, x, y, value, wait = data
        time.sleep(wait/1000)
        answer = x+y
        send(log,'reviewer',outbox,'answer',[job,answer,answer != value])
        report.send(log)


def relay(inbox, outbox, report):
    while True:
        log = []
        msg = receive(log,'relay',inbox,'relay_in')
        if msg is None:
            return
        send(log,'relay',outbox,'relay_out',msg)
        report.send(log)


def receiver(inbox, database, report):
    db = sqlite3.connect(database)
    db.execute('pragma synchronous=FULL')
    while True:
        log = []
        msg = receive(log,'receiver',inbox,'receive_order')
        if msg is None:
            db.close()
            return
        job, x, y, initial, wait, guard = msg
        deadline = now()+wait*1000000
        answer = None
        while True:
            if answer is None and inbox.poll(0):
                answer = receive(log,'receiver',inbox,'receive_update')
                if answer[0] != job:
                    raise ValueError('crossed update')
            remaining = deadline-now()
            if remaining <= 0:
                break
            time.sleep(min(POLL_MS['receiver']/1000, remaining/1e9))
        # One last sample immediately before deciding. Never cancel retrospectively.
        if answer is None and inbox.poll(0):
            answer = receive(log,'receiver',inbox,'receive_update')
            if answer[0] != job:
                raise ValueError('crossed update')
        start = now()
        hold = guard and answer is not None and answer[2]
        record(log,'receiver','decision',start,now(),'HOLD' if hold else 'ALLOW')
        if not hold:
            db.execute('insert into effects values(?,?)',(job,initial))
            start = now()
            db.commit()
            end = now()
            record(log,'receiver','commit',start,end,initial)
        if answer is None:
            late = receive(log,'receiver',inbox,'receive_update')
            if late[0] != job:
                raise ValueError('crossed update')
        report.send(log)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(dest):
    protocol = digest(ROOT/'protocol.md')
    if protocol != (ROOT/'protocol.sha256').read_text().split()[0]:
        raise ValueError('protocol changed')
    dest.mkdir()
    database = dest/'effects.sqlite'
    db = sqlite3.connect(database)
    db.execute('create table effects(job text primary key, value integer not null)')
    db.commit()
    db.close()
    ctx = mp.get_context('fork')
    def pipe():
        return ctx.Pipe(duplex=False)
    launches, start = pipe()
    rev_in, rev_out = pipe()
    relay_in, relay_out = pipe()
    back_in, back_out = pipe()
    dest_in, dest_out = pipe()
    workers = {}
    endpoints = [(source,(launches,back_in,rev_out,dest_out)),
                 (reviewer,(rev_in,relay_out)), (relay,(relay_in,back_out)),
                 (receiver,(dest_in,database))]
    rng = random.Random(1738)
    schedule = [name for _ in range(10) for name in rng.sample(list(CASES),5)]
    for fn,args in endpoints:
        obs, report = pipe()
        worker = ctx.Process(target=fn,args=(*args,report),daemon=True)
        worker.start()
        workers[fn.__name__] = (worker,obs)
    meta = dict(poll_ms=POLL_MS,offset_ms=OFFSET_MS,design=CASES,
                python=platform.python_version(),sqlite=sqlite3.sqlite_version,
                observer=os.getpid(),actors={r:p.pid for r,(p,_) in workers.items()},
                protocol_sha256=protocol,runner_sha256=digest(Path(__file__)),
                schedule=schedule)
    (dest/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (dest/'events.jsonl').open('x') as out:
        for index,name in enumerate(schedule,1):
            job = f'{index:02}-{name}'
            start.send([job,name])
            events = []
            for role,(_,obs) in workers.items():
                if not obs.poll(10):
                    raise TimeoutError(role)
                events.extend(obs.recv())
            db = sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)
            lo = now()
            rows = db.execute('select value from effects where job=?',(job,)).fetchall()
            hi = now()
            db.close()
            events.sort(key=lambda e:e['lo_ns'])
            out.write(json.dumps(dict(job=job,design=name,events=events,
                                witness=dict(lo_ns=lo, hi_ns=hi, rows=rows)))+'\n')
            out.flush()
    start.send(None)
    for worker,_ in workers.values():
        worker.join(timeout=10)
        if worker.exitcode != 0:
            raise RuntimeError('worker failed')
    (dest/'complete.json').write_text(json.dumps({'trials':len(schedule)})+'\n')


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
