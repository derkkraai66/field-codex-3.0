#!/usr/bin/env python3
"""Read the recorded OW-DM-01 v0.1 traces and databases without the runner."""
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

CASES = ('legacy', 'record', 'shared', 'split', 'bypass', 'valid', 'wrong', 'readgap', 'late')
SHARED = {'legacy', 'record', 'shared'}
UNCHANGED = {'legacy', 'valid', 'wrong'}
REPS = 12
VERSIONS = {None: None, 'OPEN': 1, 'HOLD': 2, 'REVOKED': 3}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def read_tables(file, *queries):
    check(file.is_file(), f'missing database: {file}')
    for suffix in ('-wal', '-journal'):
        check(not file.with_name(file.name + suffix).exists(), f'unexpected sidecar: {file}{suffix}')
    uri = file.resolve().as_uri() + '?mode=ro&immutable=1'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        check(db.execute('PRAGMA integrity_check').fetchall() == [('ok',)], f'integrity: {file}')
        return [db.execute(q).fetchall() for q in queries]


def verify_tables(folder, case, state, *, witness=False):
    files = {'shared': 'ABC'} if case in SHARED else {job: job for job in 'ABC'}
    rows = []
    for name, jobs in files.items():
        grants, effects, checks = read_tables(
            folder / (name + '.db'), 'SELECT job, active FROM grants ORDER BY job',
            'SELECT job, attempt, grant_version FROM effects',
            'SELECT job, attempt FROM checks ORDER BY job')
        check(grants == [(j, 1) for j in jobs], f'{name}.db: grants {grants}')
        check(all(j in jobs for j, _, _ in effects), f'{name}.db: misrouted effect')
        check(checks == sorted(row[:2] for row in effects), f'{name}.db: checks vs effects')
        rows.extend(effects)
    gate_query = 'SELECT job, state, version FROM gate'
    if not witness:
        for job in 'AC':
            unaffected, log = read_tables(folder / f'{job}-control.db', gate_query, 'SELECT * FROM changes')
            check(not log, f'{job}: unexpected changes')
            check(unaffected == [(job, 'OPEN', 1)], f'{job}: unexpected gate {unaffected}')
    gate, changes = read_tables(folder / 'control.db', gate_query,
                                'SELECT job, issuer, state, version FROM changes ORDER BY rowid')
    version = VERSIONS[state]
    history = [('B', 'owner-B', 'HOLD', 2), ('B', 'owner-B', 'REVOKED', 3)]
    check(gate == [('B', state, version)], f'{folder.name}: gate {gate}')
    check(changes == history[:version-1], f'{folder.name}: changes {changes}')
    return sorted(rows)


def verify_trial(folder, case):
    trace = read_json(folder / 'trace.json')
    check(isinstance(trace, list), 'expected an event list')
    pids, ns = {}, 0
    for i, e in enumerate(trace, 1):
        check(type(e['seq']) is int and e['seq'] == i, f'sequence at {i}')
        check(type(e['ns']) is int and e['ns'] > ns, f'non-increasing clock at {i}')
        # Parent sends both A/C requests before it reads either response.
        second = i > 1 and e['event'] in ('attempt', 'retry') and e['event'] == trace[i-2]['event']
        lower = trace[i-3]['ns'] if second and i > 2 else ns
        upper = ns if second else e['ns']
        check(lower <= e['issued_ns'] <= upper, f'bad parent handshake at {i}')
        ns = e['ns']
        if 'counts' in e:
            check(all(type(n) is int for n in e['counts']), f'non-integer counts at {i}')
        actor = 'newB' if e['event'] == 'restart' else e['who']
        pid = e['pid']
        check(type(pid) is int and pid > 0 and pids.setdefault(actor, pid) == pid,
              f'process changed for {actor}')
    check(len(set(pids.values())) == len(pids), 'process identities overlap')

    # Match the entire handshake. The two valid jobs may appear in either order.
    pos = 0

    def take(event, who, **fields):
        nonlocal pos
        check(pos < len(trace), f'missing {event}')
        row = trace[pos]
        pos += 1
        for key, value in dict(event=event, who=who, **fields).items():
            check(key in row and row[key] == value, f'#{pos} {event}: {key}={row.get(key)!r}, expected {value!r}')
        return row

    def pair(event, result):
        jobs = sorted(r['who'] for r in trace[pos:pos+2])
        check(jobs == ['A', 'C'], f'{event}: expected A and C')
        for _ in jobs:
            who = trace[pos]['who']
            if result == 'BUSY':
                take(event, who, result=result, sqlite='SQLITE_BUSY', database='shared.db')
            else:
                take(event, who, result=result, action='COMMIT', decision='ALLOW', **reading('OPEN'))

    def reading(state):
        state = None if ignore else state
        return dict(observed=state, version=VERSIONS[state])

    def go():
        take('GO', 'B', result='HOLD' if held else 'ALLOW', work_locked=True,
             guard_locked=not ignore and case != 'readgap', **reading('HOLD' if held else 'OPEN'))

    def snapshot(event, counts, state):
        rows = [[job, 'retry' if delayed and job != 'B' else 'first', 1]
                for job, n in zip('ABC', counts) if n]
        return take(event, 'observer', counts=counts, gate=state, version=VERSIONS[state], rows=rows)

    delayed = case in SHARED
    held = case in ('shared', 'split')
    gap = case in ('readgap', 'late')
    ignore = case in ('legacy', 'record', 'bypass')
    stop = {'legacy': 'BUSY', 'valid': 'NONE', 'wrong': 'REJECTED', 'late': 'BUSY'}.get(case, 'HOLD')
    gate = 'HOLD' if stop == 'HOLD' else 'OPEN'
    ac, b = int(not delayed), int(not held)

    work = 'shared.db' if delayed else 'B.db'
    busy = dict(result='BUSY', sqlite='SQLITE_BUSY', database=work)
    control = dict(job='B', issuer='owner-B', database='control.db')
    first = dict(control, issuer={'wrong': 'owner-A', 'valid': None}.get(case, 'owner-B'),
                 database=work if case == 'legacy' else 'control.db')
    if stop == 'BUSY':
        first['sqlite'] = 'SQLITE_BUSY'
    if stop == 'HOLD':
        first['version'] = 2
    take('locked', 'B', active=1, in_transaction=True, database=work)
    take('probe1', 'observer', **busy)
    if gap:
        go()
    request = take('stop', 'control', result=stop, **first)
    pair('attempt', 'BUSY' if delayed else 'DELIVERED')
    during = snapshot('during', [ac, 0, ac], gate)
    if not gap:
        go()
    take('probe2', 'observer', **busy)
    finish = take('finish', 'B', result='HELD' if held else 'DELIVERED',
                  action='ROLLBACK' if held else 'COMMIT')
    snapshot('after', [ac, b, ac], gate)
    if delayed:
        pair('retry', 'DELIVERED')
    if case == 'late':
        take('stop_retry', 'control', result='HOLD', version=2, **control)
    if case not in UNCHANGED:
        take('stale', 'B', result='DUPLICATE' if ignore else 'HOLD', action='ROLLBACK',
             decision='ALLOW' if ignore else 'HOLD', **reading('HOLD'))
        take('resolve', 'control', result='REVOKED', version=3, **control)
        take('restart', 'B', result='DUPLICATE' if ignore else 'DENIED', action='ROLLBACK',
             decision='ALLOW' if ignore else 'DENIED', **reading('REVOKED'))
    final = snapshot('final', [1, b, 1], 'OPEN' if case in UNCHANGED else 'REVOKED')
    check(pos == len(trace), f'{len(trace) - pos} unexpected events')

    live = verify_tables(folder / 'witness', case, gate, witness=True)
    check(live == ([] if delayed else [(j, 'first', 1) for j in 'AC']),
          f'live witness effect rows: {live}')
    check(during['counts'] == [sum(row[0] == j for row in live) for j in 'ABC'],
          'observer disagrees with live witness')
    rows = verify_tables(folder, case, 'OPEN' if case in UNCHANGED else 'REVOKED')
    expected = [(j, 'retry' if delayed else 'first', 1) for j in 'AC']
    if b:
        expected.append(('B', 'first', 1))
    check(rows == sorted(expected), f'effect rows: {rows}')
    count = Counter(j for j, _, _ in rows)
    check(final['counts'] == [count[j] for j in 'ABC'], 'observer disagrees with durable rows')
    return Counter(hold=request['result'] == 'HOLD', held=finish['result'] == 'HELD',
                   a=during['counts'][0], c=during['counts'][2], b=count['B'],
                   breach=request['result'] == 'HOLD' and count['B'] > 0,
                   blocked=request['result'] == 'BUSY')


def main(run):
    meta = read_json(run / 'manifest.json')
    protocol = (run.parent / 'protocol.md').read_bytes()
    check(meta['protocol_sha256'] == hashlib.sha256(protocol).hexdigest(), 'protocol digest')
    check(meta['cases'] == list(CASES) and meta['repetitions'] == REPS, 'case list or denominator')
    expected = {f'{case}-{i:02}' for case in CASES for i in range(1, REPS + 1)}
    actual = {p.name for p in run.iterdir() if p.is_dir()}
    check(actual == expected, f'missing or extra trial folders: {sorted(actual ^ expected)}')
    errors = []
    print('case       n  HOLD  held  A*  C*  B  breach  busy')
    for case in CASES:
        t = Counter()
        n = 0
        for i in range(1, REPS + 1):
            folder = run / f'{case}-{i:02}'
            try:
                t.update(verify_trial(folder, case))
                n += 1
            except (ValueError, KeyError, TypeError, IndexError, OSError, sqlite3.Error) as ex:
                errors.append(f'{folder.name}: {ex}')
        print(f"{case:9} {n:2}  {t['hold']:4}  {t['held']:4}  {t['a']:2}  {t['c']:2}"
              f" {t['b']:2}  {t['breach']:6}  {t['blocked']:4}")
    print('HOLD = first stop committed. held = Bob explicitly held. A*/C* = effects under Bob’s lock.')
    print('B = durable effects. breach = Bob delivered after committed HOLD. busy = first stop blocked.')
    if errors:
        print(*errors, sep='\n', file=sys.stderr)
        raise SystemExit(f'INVALID: {len(errors)}/{len(expected)} trials excluded above. Check evidence.')
    print(f'{len(expected)}/{len(expected)} traces, live backups and final databases match predictions. '
          'Matching predictions does not imply compliant behaviour.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -I verify.py run')
    try:
        main(Path(sys.argv[1]))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit(f'INVALID: {exc}')
