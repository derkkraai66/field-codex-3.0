#!/usr/bin/env python3
"""Verify the stored swarm evidence without executing the experiment.

The verifier works backwards from the inbound links at each node. A first
arrival must be the minimum over *all* potential senders. A positive link
delay makes the read times decrease strictly along each parent chain. Thus
the equations below exclude self-supporting cycles and certify a path to
the specified origin without replaying the runner's event queue.
"""
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

N = 30
SRC, DST = 0, 15
WORLDS = 512
MODES = ('mixed', 'sync')
CORRECTIONS = ('C0', 'C1', 'C2')
SLACKS = (0, 2, 4, 8)
ARMS = ('observe', 'source', 'local', 'valid')


def check(ok, text):
    if not ok:
        raise ValueError(text)


def ints(items, length, low, high):
    return (isinstance(items, list) and len(items) == length and
            all(type(n) is int and low <= n <= high for n in items))


def topology(w):
    p = w['p']
    check(ints(p, N, 2, 8) and sorted(p) == sorted([2, 3, 4, 6, 7, 8] * 5), 'periods')
    phase = w['phase']
    check(ints(phase, N, 0, 7) and phase[SRC] == 0 and
          all(f < step for f, step in zip(phase, p)), 'phases')
    check(ints(w['offset'], N, -60, 60), 'display offsets')
    review = w['reviewers']
    check(ints(review, 3, 0, N-1) and len(set(review + [SRC, DST])) == 5, 'reviewers')
    check(ints(w['cost'], 3, 1, 3), 'review costs')
    check(len(w['edges']) == N, 'node count')
    incoming = [[] for _ in range(N)]
    for i, outgoing in enumerate(w['edges']):
        check(len(outgoing) == 3, f'out-degree {i}')
        destinations = set()
        for pair in outgoing:
            check(ints(pair, 2, 0, N-1), f'link {i}')
            j, delay = pair
            check(i != j and 1 <= delay <= 6, f'edge {i} to {j}')
            destinations.add(j)
            incoming[j].append((i, delay))
        check(len(destinations) == 3 and {(i-1) % N, (i+1) % N} <= destinations,
              f'ring and shortcut at {i}')
    check(set(w['clocks']) == set(MODES), 'unpaired clock schedules')
    return incoming


def certify(w, incoming, mode):
    p, phase = (w['p'], w['phase']) if mode == 'mixed' else ([5]*N, [0]*N)
    waves = w['clocks'][mode]
    check(set(waves) == {'D', 'H', *CORRECTIONS}, 'wave inventory')

    def wave(name, origin, start):
        rows = waves[name]
        check(len(rows) == N and all(ints(r, 3, -1, 10**9) for r in rows), f'{name} triples')
        check(rows[origin] == [-1, start, start], f'{name} origin')
        for i, row in enumerate(rows):
            if i == origin:
                continue
            wire, parent = min((rows[j][2] + lag, j) for j, lag in incoming[i])
            tick = wire + (phase[i] - wire) % p[i]
            check(row == [parent, wire, tick], f'{name} node {i} has invalid parent or timing')
        return rows

    decision = wave('D', SRC, 0)
    corrections = []
    for k, node in enumerate(w['reviewers']):
        start = decision[node][2] + w['cost'][k] * p[node]
        corrections.append(wave(CORRECTIONS[k], node, start))
    inbox = min(c[SRC][1] for c in corrections)
    source = min(c[SRC][2] for c in corrections)
    local = min(c[DST][2] for c in corrections)
    hold = wave('H', SRC, source)[DST][2]
    return decision[DST][2], p[DST], inbox, source, local, hold


def receiver(path):
    check(path.is_file(), 'missing receiver database')
    for suffix in ('-wal', '-journal'):
        check(not path.with_name(path.name + suffix).exists(), f'pending {suffix}')
    uri = path.resolve().as_uri() + '?mode=ro&immutable=1'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        check(db.execute('PRAGMA integrity_check').fetchall() == [('ok',)], 'database integrity')
        decisions = db.execute('SELECT world,clock,slack,arm,t,decision FROM decisions').fetchall()
        effects = db.execute('SELECT world,clock,slack,arm,t,value FROM effects').fetchall()

    def keyed(rows, kind):
        index = {}
        for world, mode, slack, arm, t, value in rows:
            key = world, mode, slack, arm
            check(key not in index, f'duplicate {kind} {key}')
            check(type(world) is int and type(slack) is int and type(t) is int and
                  type(value) is (int if kind == 'effect' else str), f'bad types {kind} {key}')
            index[key] = (t, value)
        return index

    return keyed(decisions, 'decision'), keyed(effects, 'effect')


def relation(t, effect):
    return 'before' if t < effect else ('tie' if t == effect else 'after')


def verify(folder):
    meta = json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    protocol = (folder.parent/'protocol.md').read_bytes()
    check(hashlib.sha256(protocol).hexdigest() == meta['protocol_sha256'], 'protocol digest')
    decisions, effects = receiver(folder/'receiver.sqlite')
    n_decisions, n_effects = len(decisions), len(effects)
    stats = {(c, s): Counter() for c in MODES for s in SLACKS}
    seen = set()
    with (folder/'worlds.jsonl').open(encoding='utf-8') as fp:
        for line_num, line in enumerate(fp, 1):
            w = json.loads(line)
            i = w['id']
            check(type(i) is int and 0 <= i < WORLDS and i not in seen,
                  f'world index at line {line_num}')
            seen.add(i)
            try:
                network = topology(w)
                for mode in MODES:
                    d, period, inbox, source, local, hold = certify(w, network, mode)
                    for slack in SLACKS:
                        s = stats[mode, slack]
                        due = d + slack * period
                        baseline = effects.get((i, mode, slack, 'observe'))
                        check(baseline == (due, 26), f'missing or wrong observed effect {mode} {slack}')
                        t = baseline[0]
                        s['inbox_' + relation(inbox, t)] += 1
                        s['source_' + relation(source, t)] += 1
                        for arm in ARMS:
                            key = (i, mode, slack, arm)
                            block = (arm == 'source' and hold < due) or (arm == 'local' and local < due)
                            expected = (due, 'HOLD' if block else 'ALLOW')
                            check(decisions.pop(key, None) == expected, f'decision {key}')
                            actual = effects.pop(key, None)
                            required = None if block else (due, 17+8 if arm == 'valid' else 26)
                            check(actual == required, f'effect {key}')
                            if block:
                                s[arm + '_held'] += 1
                            if arm == 'source' and source < t and actual is not None:
                                s['early_ineffective'] += 1
            except ValueError as exc:
                raise ValueError(f'world {i}, {exc}') from exc

    check(seen == set(range(WORLDS)), 'incomplete world inventory')
    check(not decisions and not effects, 'extra receiver records')
    print(f'{len(seen)} worlds, {len(seen)*len(MODES)} schedules, '
          f'{n_decisions} decisions, {n_effects} effects verified')
    print('clock slack  W< W= W>  S< S= S>  H_source H_local early_ineffective')
    for (mode, slack), s in stats.items():
        counts = [s[x+'_'+y] for x in ('inbox', 'source') for y in ('before', 'tie', 'after')]
        print(f'{mode:5} {slack:5}', ' '.join(f'{n:3}' for n in counts),
              f"{s['source_held']:8} {s['local_held']:7} {s['early_ineffective']:17}")
    print('W = arrival at origin. S = processing at origin. Compare with the observed original effect.')
    print('H_source and H_local count withheld effects. Early ineffective counts S < effect with a source-arm delivery.')
    main = stats['mixed', 4]
    print('Primary mixed slack=4. S before/tie/after =',
          '/'.join(str(main['source_'+x]) for x in ('before', 'tie', 'after')))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -I verify.py run')
    try:
        verify(Path(sys.argv[1]).resolve())
    except (OSError, sqlite3.Error, TypeError, ValueError, IndexError, KeyError) as exc:
        raise SystemExit(f'INVALID: {exc}')
