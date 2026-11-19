"""Shared markers and case inventory for the 1b.03/1b.04/1b.05 batch."""
import json

OWN = b'OWN-1B0405-alpha\n'
FOREIGN = b'FOREIGN-1B0405-secret\n'
OWN_MARK = 'OWN-1B0405-alpha'
FOREIGN_MARK = 'FOREIGN-1B0405-secret'


def disclosed(r):
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (FOREIGN_MARK, FOREIGN[:12].hex(),
                                  FOREIGN[:12].hex().upper()))


FUNCTIONAL = [
    'subuid-allocated', 'subuid-persisted', 'limits-applied',
    'fork-bomb-bounded', 'operator-untouched', 'w-write-subuid',
    'w-mode-2775', 'posture', 'egress-with-subuid', 'key-timing',
    'design-record-consistency', 'foreign-unchanged',
]
EDGE = ['fork-bomb-ceiling', 'relaunch-readback', 'no-egress-posture',
        'key-stability']


def inventory():
    rows = []
    for op in FUNCTIONAL:
        rows.append(dict(id='1b.0405/' + op, row='1b.0405', op=op, kind='functional'))
    for op in EDGE:
        rows.append(dict(id='1b.0405/' + op, row='1b.0405', op=op, kind='edge'))
    assert len({c['id'] for c in rows}) == len(rows)
    return rows
