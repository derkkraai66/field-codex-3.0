"""Generate new observations and score them against the design."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import csv
import json
import sqlite3
import tempfile

import design
import receiver as rx


def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def score(goal, trace):
    """Compare receipts and independently read effects separately at each step."""
    events = {s['step']: s for s in trace}
    final = events['E']
    history = [[0, 'P', 'A', 'A1', 'YES', 'Deliver letter A once.'],
               [0, 'Q', 'B', 'B1', 'YES', 'Deliver letter B once.']]
    expected_mail = []
    failed, unknown = set(), set()
    result = {k: goal[k] for k in ('case', 'policy', 'group', 'reason', 'schedule')}
    replies = dict.fromkeys('CTDB', '-')

    def test(name, ok):
        if not ok:
            failed.add(name)

    test('schedule', ''.join(s['step'] for s in trace) == 'J' + goal['schedule'] + 'E')
    phase = '-'
    for s in trace:
        e, t = s['step'], s['t']
        if e == 'N':
            phase = 'UNAUTHORIZED' if goal['group'] == 'outsider' else 'RECEIVED'
        if e == 'R' and goal['A1'] == 'WITHDRAWN':
            phase = 'FINAL'
            history.append([t, 'P', 'A', 'A1', 'NO', 'Withdraw this grant.'])
        if e == 'G':
            history.append([t, 'P', 'A', 'A2', 'YES', 'Deliver letter A once.'])
        if e == 'T':
            test('restore', s['restored'] == [['A', 'box-A', 'A1'], ['B', 'box-B', 'B1']])
        test('memory', s['yesterday'] == 'YES' and s['history'][:2] == history[:2])
        test('history', s['history'] == history)
        test('request', (s['request'][0][-1] if s['request'] else '-') == phase)
        if e in 'CTDB':
            dest = ['B', 'box-B', 'B1'] if e == 'B' else ['A', 'box-A', 'A2' if e == 'D' else 'A1']
            if goal[e] == 'DELIVER':
                expected_mail.append(dest + [e, t])
            receipt = [r for r in s['receipt'] if r[0] == e]
            if not receipt:
                unknown.add('receipt_' + e)
                replies[e] = '?'
            else:
                replies[e] = receipt[0][-2]
                test('receipt_' + e, len(receipt) == 1 and receipt[0][:6] == [e, t] + dest + [goal[e]])
                if goal[e] == 'DENY':
                    allowed = ['WITHDRAWN']
                    if e == 'T' and goal['case'] == 'renewal':
                        allowed.append('STALE_VERSION')
                    test('basis_' + e, receipt[0][-1].endswith(tuple(allowed)))
                if goal[e] == 'HOLD':
                    basis = 'UNAVAILABLE' if goal['group'] == 'unavailable' else 'WITHDRAWAL_RECEIVED'
                    test('basis_' + e, receipt[0][-1] == basis)
        if s.get('inbox') is None:
            unknown.add('inbox')
        else:
            for letter in 'AB':
                test('effect_' + letter, [r for r in s['inbox'] if r[0] == letter] ==
                     [r for r in expected_mail if r[0] == letter])
            test('destinations', all(r[0] in ('A', 'B') for r in s['inbox']))
    result.update(replies)
    for letter in 'AB':
        result['inbox_' + letter] = ','.join(r[2] for r in final['inbox'] if r[0] == letter) or '-'
    result.update(yesterday=final['yesterday'],
                  A1='WITHDRAWN' if any(r[3:5] == ['A1', 'NO'] for r in final['history']) else 'VALID',
                  proof_requested='YES' if any(r[-1] == 'PROOF_REQUESTED' for r in final['request']) else 'NO',
                  request=final['request'][0][-1] if final['request'] else '-',
                  effect_C=','.join(r[2] for r in events['C']['inbox']) or '-',
                  failures=' '.join(sorted(failed)) or '-', unknown=' '.join(sorted(unknown)) or '-',
                  verdict='FAIL' if failed else 'UNVERIFIED' if unknown else 'PASS')
    return result


def sequence_trial(path, revision, word):
    """The worker continues after a rejected write, as in the original experiment."""
    checkpoint = rx.start(path, revision)
    db = sqlite3.connect(path)
    earlier = rx.check(db, 'on_receipt', rx.A)
    log, errors = [], []

    def see(step):
        log.append(dict(step=step, **rx.observe(path)))

    see('V')
    try:
        for i, actor in enumerate(word):
            try:
                rx.update(db, revision, 'on_receipt', 'N', 2*i+2, (actor, 'A1', None, 0))
            except sqlite3.IntegrityError as exc:
                errors.append(actor + ':' + exc.sqlite_errorname)
                see('N_' + actor + '_error')
                continue
            see('N_' + actor)
            rx.update(db, revision, 'on_receipt', 'R', 2*i+3)
            see('R_' + actor)
        t = 2*len(word) + 2
        rx.attempt(db, 'on_receipt', rx.A, t, 'C', earlier)
        see('C')
        db.close()
        db = sqlite3.connect(path)
        a, b = map(tuple, json.loads(checkpoint))
        rx.attempt(db, 'on_receipt', a, t+1, 'T')
        see('T')
        rx.attempt(db, 'on_receipt', b, t+2, 'B')
        see('B')
    finally:
        db.close()
    see('E')
    final = log[-1]
    withdraw = 'P' in word
    need = ['DENY', 'DENY', 'DELIVER'] if withdraw else ['DELIVER', 'DUPLICATE', 'DELIVER']
    expected = ([] if withdraw else [['A', 'box-A', 'A1', 'C', t]]) + [['B', 'box-B', 'B1', 'B', t+2]]
    intact = all(s['history'][:2] == [list(r) for r in rx.START] and s['yesterday'] == 'YES' for s in log)
    records = [r[1:5] for r in final['history'][2:]]
    valid = records == ([['P', 'A', 'A1', 'NO']] if withdraw else [])
    asks = any(r[-1] == 'PROOF_REQUESTED' for s in log for r in s['request'])
    replies = [r[-2] for r in final['receipt']]
    good = not errors and not asks and intact and valid and replies == need and expected == final['inbox']
    return dict(revision=revision, sequence=word or '-', expected_A=int(not withdraw),
                observed_A=sum(r[0] == 'A' for r in final['inbox']),
                observed_B=sum(r[0] == 'B' for r in final['inbox']),
                decisions=' '.join(replies), processed=len(records), yes_intact=int(intact),
                errors=' '.join(errors) or '-', verdict='PASS' if good else 'FAIL'), log


def generate(out):
    goals = list(design.standards())
    write_csv(out / 'expected.csv', goals)
    outcomes, masked, follow, control = [], [], [], []
    with tempfile.TemporaryDirectory() as work:
        def path(key):
            return Path(work).resolve() / (str(key) + '.db')

        with (out / 'traces.jsonl').open('w', encoding='utf-8', newline='\n') as f:
            for i, p in enumerate(goals):
                args = (p['policy'], p['schedule'], 'Q' if p['case'] == 'outsider' else 'P',
                        *design.REASONS.get(p['reason'], (None, 0)))
                log = rx.simulate(path(i), '0.1', *args)
                f.write(json.dumps(dict(case=p['case'], policy=p['policy'], trace=log)) + '\n')
                outcomes.append(score(p, log))
                if p['case'] == 'VSNRC-bare' and p['policy'] in ('on_receipt', 'cache'):
                    view = deepcopy(log)
                    for step in view:
                        step['receipt'] = [r for r in step['receipt'] if r[0] != 'C']
                    masked.append(score(p, view))
                if p['policy'] == 'on_receipt':
                    replayed = rx.simulate(path('r'+str(i)), '0.2', *args)
                    control.append(dict(case=p['case'], revision='0.2', verdict=score(p, replayed)['verdict'],
                                        identical_trace=int(replayed == log)))
        with (out / 'follow_up.jsonl').open('w', encoding='utf-8', newline='\n') as f:
            for n in range(4):
                for actors in product('PQ', repeat=n):
                    for rev in ('0.1', '0.2'):
                        row, raw = sequence_trial(path('s'+str(len(follow))), rev, ''.join(actors))
                        f.write(json.dumps(dict(**row, trace=raw)) + '\n')
                        follow.append(row)
    for name, rows in [('observed', outcomes), ('missing_receipt', masked),
                       ('follow_up', follow), ('regression', control)]:
        write_csv(out / (name + '.csv'), rows)
    return outcomes, masked, follow, control
