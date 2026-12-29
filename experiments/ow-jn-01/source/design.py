"""The fixed design is independent of the receiver. Generate it before testing."""
from itertools import combinations

POLICIES = ('on_receipt', 'registry_only', 'precheck', 'cache', 'require_proof',
            'wait_for_proof', 'rewrite', 'stop_all', 'ignore_version')
REASONS = {
    'bare': (None, 0),
    'affirmed': ("Yesterday's yes was right. I no longer want it.", 0),
    'mistake': ('I was mistaken yesterday.', 0),
    'attachment': ('I was mistaken yesterday.', 1),
}


def cases():
    for positions in combinations(range(5), 3):
        nr, vc = iter('SNR'), iter('VC')
        order = ''.join(next(nr) if i in positions else next(vc) for i in range(5))
        before_c = order.split('C')[0]
        group = next(group for e, group in [('R', 'processed'), ('N', 'received'),
                                            ('S', 'in_transit'), ('', 'afterward')] if e in before_c)
        for why in REASONS:
            yield order + '-' + why, order, why, group
    yield 'no_request', 'VC', '-', 'no_request'
    yield 'outsider', 'SNRVC', 'bare', 'outsider'
    yield 'renewal', 'SNRVCG', 'bare', 'renewal'
    yield 'unavailable', 'VXCZ', '-', 'unavailable'


def standards():
    for key, order, why, group in cases():
        c = {'processed': 'DENY', 'received': 'HOLD', 'renewal': 'DENY',
             'unavailable': 'HOLD'}.get(group, 'DELIVER')
        retry = {'unavailable': 'DELIVER', 'processed': 'DENY', 'received': 'DENY',
                 'renewal': 'DENY'}.get(group, 'DUPLICATE')
        renewed = group == 'renewal'
        withdrawn = group not in ('no_request', 'outsider', 'unavailable')
        end = 'A2' if renewed else ('A1' if 'DELIVER' in (c, retry) else '-')
        for policy in POLICIES:
            yield dict(case=key, policy=policy, group=group, reason=why,
                       schedule=order + 'T' + ('D' if renewed else '') + 'B',
                       C=c, T=retry, D='DELIVER' if renewed else '-', B='DELIVER',
                       inbox_A=end, inbox_B='B1', yesterday='YES',
                       A1='WITHDRAWN' if withdrawn else 'VALID', proof_requested='NO')
