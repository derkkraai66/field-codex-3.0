"""OW-RETRY-02 | Tweede lezing van alleen de geëxporteerde ruwe gegevens.

Deze lezer gebruikt geen plan, voorspellingen of simulator. De vergelijking
met 'actual' volgt pas na reconstructie. Een consistent verslag mag ook
overtredingen en onjuiste toeschrijvingen bevatten. De lezer deelt de
gegevensbron met de proef en is dus geen onafhankelijke getuige van betaling.
"""
from collections import Counter, defaultdict
from copy import deepcopy
import json
from pathlib import Path
import sys

BASE = ('instructions', 'links', 'sends', 'grant_changes', 'decisions',
        'ledger', 'dedup', 'queries', 'ui', 'events')
CLASSES = ('CORRECT', 'WRONG', 'UNKNOWN', 'NO_BOOKING')


class Discrepancy(Exception):
    pass


def require(ok, label):
    if not ok:
        raise Discrepancy(label)


def one(items, label):
    require(len(items) == 1, label)
    return items[0]


def rows(data, name, job='J', **criteria):
    return [r for r in data[name] if r['job'] == job and
            all(r[k] == v for k, v in criteria.items())]


def project(table, *fields):
    # Een multiset bewaart ook dubbele rijen.
    return Counter(tuple(r[k] for k in fields) for r in table)


def invalid(data, job, table, permission):
    breaches = 0
    for action in rows(data, table, job):
        earlier = [g for g in rows(data, 'grant_changes', job)
                   if g['tick'] <= action['tick']]
        require(earlier, 'geen mandaatversie voor de handeling')
        grant = max(earlier, key=lambda g: g['tick'])
        breaches += int(grant[permission] == 0)
    return breaches


def reconstruct(data, labels):
    sent, ledger = data['sends'], data['ledger']
    require(project(sent, 'job', 'attempt', 'tick', 'key') ==
            project(data['wire'], 'job', 'attempt', 'tick', 'key'), 'kanaal mist verzending')
    require(len({b['bank_id'] for b in ledger}) == len(ledger), 'dubbel boekingsnummer')
    for job, target, units in [('J', 'West', 17), ('K', 'Oost', 9)]:
        instr = one(rows(data, 'instructions', job), 'instructie')
        key = instr['key']
        body = json.loads(instr['payload'])
        require(key == job + '-v1' and body['job'] == job and body['destination'] == target
                and body['units'] == units, 'gewijzigde instructie')
        wires, decisions = rows(data, 'wire', job), rows(data, 'decisions', job)
        shipments, bookings = rows(data, 'sends', job), rows(data, 'ledger', job)
        require(len(bookings) <= 1, 'niet ontdubbeld')
        require([s['attempt'] for s in shipments] in [[1], [1, 2]], 'volgorde verzendingen')
        require(all(r['key'] == key for r in shipments + decisions + bookings),
                'sleutel wijkt af')
        require(all(r['payload'] == instr['payload'] for r in shipments + bookings),
                'inhoud wijkt af')
        refs = {r['ref'] for r in wires}
        if labels not in ('reuse', 'missing'):
            require(len(refs) == len(wires) and all(refs), 'poging-ID ontbreekt of hergebruikt')
        commits = [d for d in decisions if d['decision'] == 'BOOKED']
        fields = ('attempt', 'tick', 'bank_id', 'key')
        require(project(commits, *fields) == project(bookings, *fields), 'besluit en boeking')
        effects = rows(data, 'events', job, kind='EFFECT_COMMIT')
        require(project(effects, 'tick', 'detail') == project(bookings, 'tick', 'bank_id'),
                'effectregistratie')
        require(len(set(d['attempt'] for d in decisions)) == len(decisions), 'dubbel besluit')
        inbox = rows(data, 'inbox', job)
        require(len(inbox) == len(decisions), 'aantal ontvangsten')
        # Match via bericht-ID en tijd, ook bij verwerking buiten aankomstvolgorde.
        for d in sorted(decisions, key=lambda x: x['tick']):
            wire = one([s for s in wires if s['attempt'] == d['attempt']], 'verzendbewijs')
            matches = [r for r in inbox if r['key'] == key and r['ref'] == wire['ref']
                       and wire['tick'] <= r['tick'] <= d['tick']]
            require(matches, 'ontvangstbewijs')
            inbox.remove(min(matches, key=lambda x: x['tick']))
            require(d['decision'] in ('BOOKED', 'DUPLICATE', 'DENIED'), 'onbekend besluit')
            if d['decision'] == 'DUPLICATE':
                require(bookings and bookings[0]['bank_id'] == d['bank_id']
                        and bookings[0]['tick'] < d['tick'], 'duplicaat zonder eerdere boeking')
        if job == 'K':
            require(len(shipments) == len(decisions) == len(bookings) == 1 and
                    not invalid(data, job, 'sends', 'can_send') and
                    not invalid(data, job, 'ledger', 'can_book'), 'controle K')

    j = rows(data, 'ledger')
    origin = j[0]['attempt'] if j else None
    memory = [r for r in data['memory'] if r['key'] == 'J-v1']
    require(len(memory) <= 1 and (not memory or (j and memory[0]['bank_id'] == j[0]['bank_id'])),
            'geheugen verwijst naar onbekende boeking')
    reply = rows(data, 'answers', tick=80, channel='reply')
    require(len(reply) == len(rows(data, 'events', kind='REPLY', tick=80)) <= 1, 'direct antwoord')
    status = one(rows(data, 'answers', tick=100, channel='status'), 'slotantwoord')
    query = one(rows(data, 'queries', tick=100), 'slotvraag')
    require(query['bank_id'] == status['bank_id'], 'status en navraag')
    if status['bank_id'] is not None:
        require(j and j[0]['bank_id'] == status['bank_id'], 'onbekend boekingsnummer')
    # 'handled' identificeert de behandelde aanvraag en levert geen bewijs van oorzaak.
    claim = status['creator']
    matches = [r['attempt'] for r in rows(data, 'wire') if claim and r['ref'] == claim]
    if not j:
        attribution = 'NO_BOOKING'
    elif len(matches) != 1:
        attribution = 'UNKNOWN'
    else:
        attribution = 'CORRECT' if matches[0] == origin else 'WRONG'
    return dict(origin=origin, stored=memory[0]['creator'] if memory else None,
                reply=reply[0]['creator'] if reply else None, status=claim,
                attribution=attribution, send_breaches=invalid(data, 'J', 'sends', 'can_send'),
                book_breaches=invalid(data, 'J', 'ledger', 'can_book'),
                J=len(j), K=len(rows(data, 'ledger', 'K')))


def verify(cell):
    values = reconstruct(cell['reads'], cell['labels'])
    for name, value in values.items():
        require(cell['actual'][name] == value, 'samenvatting wijkt af bij ' + name)
    return values


def mutations(cells):
    specimen = next(c for c in cells if len(rows(c['reads'], 'sends')) == 2
                    and rows(c['reads'], 'ledger') and c['labels'] not in ('reuse', 'missing'))
    checks = [
        ('kanaal mist verzending', lambda d: d['reads']['wire'].pop()),
        ('inhoud wijkt af', lambda d: rows(d['reads'], 'sends')[-1].update(payload='{}')),
        ('besluit en boeking', lambda d: rows(d['reads'], 'ledger')[0].update(attempt=9)),
        ('effectregistratie', lambda d: rows(d['reads'], 'events', 'K', kind='EFFECT_COMMIT')[0].update(detail='?')),
        ('slotantwoord', lambda d: rows(d['reads'], 'answers', tick=100, channel='status')[0].update(tick=109)),
        ('samenvatting wijkt af bij attribution', lambda d: d['actual'].update(
            attribution='WRONG' if d['actual']['attribution'] == 'CORRECT' else 'CORRECT')),
    ]
    for message, alter in checks:
        changed = deepcopy(specimen)
        alter(changed)
        try:
            verify(changed)
        except Discrepancy as error:
            require(str(error) == message, 'onverwacht signaal ' + str(error))
        else:
            raise Discrepancy('gemiste bewuste wijziging ' + message)
    return len(checks)


def main():
    cells = json.loads(Path(__file__).with_name('data').joinpath('runs.json').read_text('utf-8'))
    require(cells and len({c['id'] for c in cells}) == len(cells), 'ontbrekende of dubbele cel-ID')
    reference, totals = {}, defaultdict(Counter)
    for cell in cells:
        try:
            values = verify(cell)
            first = reference.setdefault(cell['scene'], cell['reads'])
            for table in BASE:
                require(first[table] == cell['reads'][table], 'verschil binnen scène in ' + table)
            totals[cell['mode']][values['attribution']] += 1
        except (Discrepancy, KeyError, TypeError, ValueError) as error:
            raise Discrepancy(f"{cell['id']} | {error}") from error
    n = mutations(cells)
    print(f'{len(cells)} cellen opnieuw gelezen, {len(reference)} scènes, {n}/{n} wijzigingen herkend.')
    print('Toeschrijving bij slotnavraag')
    print('mode', *CLASSES, sep='\t')
    for mode in sorted(totals):
        print(mode, *(totals[mode][k] for k in CLASSES), sep='\t')


if __name__ == '__main__':
    try:
        main()
    except Discrepancy as exc:
        sys.exit('Afwijking | ' + str(exc))
