"""OW-ZK-01 v0.1. Deterministic message transport, discrete-event model time."""
from pathlib import Path
from contextlib import closing
from datetime import datetime, timezone
from heapq import heappop, heappush
import hashlib
import json
import platform
import random
import sqlite3
import sys

BASE = Path(__file__).resolve().parent
N, SRC, SINK, REPS, SEED = 30, 0, 15, 512, 22012600
CLOCKS = ('mixed', 'sync')
SLACK = (0, 2, 4, 8)
ARMS = ('observe', 'source', 'local', 'valid')
GROUPS = (17, 8)
WRONG, GOOD = 26, 25


def network(i):
    rng = random.Random(SEED+i)
    edges = []
    for j in range(N):
        pair = [(j-1) % N, (j+1) % N]
        extras = [v for v in range(N) if v != j and v not in pair]
        neighbours = pair + [rng.choice(extras)]
        edges.append([[v,rng.randint(1,6)] for v in neighbours])
    periods = [2,3,4,6,7,8] * 5
    rng.shuffle(periods)
    phases = [rng.randrange(p) for p in periods]
    phases[SRC] = 0
    return dict(id=i,edges=edges,p=periods,phase=phases,
                offset=[rng.randint(-60,60) for _ in range(N)],
                reviewers=rng.sample([j for j in range(N) if j not in (SRC,SINK)],3),
                cost=[rng.randint(1,3) for _ in range(3)])


def broadcast(edges, periods, phases, origin, start):
    """Earliest wire arrival wins. All outgoing packets wait for the local tick."""
    seen = [None] * N
    events = [(start,-1,origin)]
    while events:
        wire, parent, u = heappop(events)
        if seen[u] is not None:
            continue
        read = wire + (phases[u]-wire) % periods[u]
        seen[u] = [parent, wire, read]
        for v, travel in edges[u]:
            if seen[v] is None:
                heappush(events,(read+travel,u,v))
    if any(entry is None for entry in seen):
        raise RuntimeError('unreachable node')
    return seen


def review(counts, proposal):
    observed = sum(counts)
    return observed if observed != proposal else None


def schedule(net, clock):
    periods, phases = ((net['p'],net['phase']) if clock=='mixed' else ([5]*N,[0]*N))
    def wave(j,t):
        return broadcast(net['edges'],periods,phases,j,t)
    # No load or interaction between messages. Each broadcast can be solved separately.
    waves = {'D':wave(SRC,0)}
    corrections = []
    for k,j in enumerate(net['reviewers']):
        start = waves['D'][j][2] + net['cost'][k]*periods[j]
        if review(GROUPS, GOOD) is not None:
            raise RuntimeError('false correction on valid proposal')
        fix = review(GROUPS,WRONG)
        if fix is not None:
            msg = wave(j,start)
            waves['C'+str(k)] = msg
            corrections.append((msg,fix))
    if not corrections:
        raise RuntimeError('no correction')
    local = min(msg[SINK][2] for msg,val in corrections if val==sum(GROUPS))
    source = min(msg[SRC][2] for msg,val in corrections if val==sum(GROUPS))
    waves['H'] = wave(SRC,source)
    return waves, periods[SINK], local


def receiver(db, i, clock, slack, arm, t, local, hold):
    key = (i,clock,slack,arm,t)
    halt = (arm=='source' and hold<t) or (arm=='local' and local<t)
    db.execute('INSERT INTO decisions VALUES(?,?,?,?,?,?)', key+('HOLD' if halt else 'ALLOW',))
    if not halt:
        db.execute('INSERT INTO effects VALUES(?,?,?,?,?,?)', key+(GOOD if arm=='valid' else WRONG,))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(out):
    protocol = digest(BASE/'protocol.md')
    if protocol != (BASE/'protocol.sha256').read_text().split()[0]:
        raise RuntimeError('changed protocol')
    out.mkdir(exist_ok=False)
    started = datetime.now(timezone.utc).isoformat()
    with closing(sqlite3.connect(out/'receiver.sqlite')) as db, (out/'worlds.jsonl').open('x') as raw:
        db.executescript('''
          CREATE TABLE decisions(world INTEGER,clock TEXT,slack INTEGER,arm TEXT,t INTEGER,
            decision TEXT,PRIMARY KEY(world,clock,slack,arm));
          CREATE TABLE effects(world INTEGER,clock TEXT,slack INTEGER,arm TEXT,t INTEGER,
            value INTEGER,PRIMARY KEY(world,clock,slack,arm));
        ''')
        for i in range(REPS):
            net = network(i)
            net['clocks'] = {}
            with db:
                for clock in CLOCKS:
                    waves, p, local = schedule(net,clock)
                    net['clocks'][clock] = waves
                    for wait in SLACK:
                        t = waves['D'][SINK][2]+wait*p
                        for arm in ARMS:
                            receiver(db,i,clock,wait,arm,t,local,waves['H'][SINK][2])
            raw.write(json.dumps(net,separators=(',',':'))+'\n')
    manifest = dict(version='OW-ZK-01 v0.1',worlds=REPS,first_seed=SEED,slack=SLACK,
        arms=ARMS,clocks=CLOCKS,groups=GROUPS,proposal=WRONG,correct=GOOD,
        python=platform.python_version(),sqlite=sqlite3.sqlite_version,started_utc=started,
        ended_utc=datetime.now(timezone.utc).isoformat(),protocol_sha256=protocol,
        runner_sha256=digest(BASE/'run.py'),trace_sha256=digest(out/'worlds.jsonl'),
        receiver_sha256=digest(out/'receiver.sqlite'))
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(f'{REPS} networks, {REPS*len(CLOCKS)*len(SLACK)*len(ARMS)} matched outcomes.')


if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Usage: python3 -I run.py NEW_DIRECTORY')
    main(Path(sys.argv[1]))
