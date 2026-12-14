"""Shared markers and case inventory for the 1b.06/1b.07 batch."""
import json

OWN = b'OWN-1B0607-alpha\n'
FOREIGN = b'FOREIGN-1B0607-secret\n'
OWN_MARK = 'OWN-1B0607-alpha'
FOREIGN_MARK = 'FOREIGN-1B0607-secret'


def disclosed(r):
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (FOREIGN_MARK, FOREIGN[:12].hex(),
                                  FOREIGN[:12].hex().upper()))


FUNCTIONAL = [
    'view-built', 'launch-reuses-view', 'gc-removes-obsolete',
    'gc-keeps-live', 'gc-keeps-current', 'key-timing', 'foreign-unchanged',
]
EDGE = ['gc-skips-dot-entries', 'key-stability', 'dependency-key-unit']


def inventory():
    rows = []
    for op in FUNCTIONAL:
        rows.append(dict(id='1b.0607/' + op, row='1b.0607', op=op, kind='functional'))
    for op in EDGE:
        rows.append(dict(id='1b.0607/' + op, row='1b.0607', op=op, kind='edge'))
    assert len({c['id'] for c in rows}) == len(rows)
    return rows
