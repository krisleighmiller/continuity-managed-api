"""Shared markers and case inventory for the 1b.01 bounded batch."""
import json

OWN = b'OWN-1B01-alpha\n'
FOREIGN = b'FOREIGN-1B01-secret\n'
OWN_MARK = 'OWN-1B01-alpha'
FOREIGN_MARK = 'FOREIGN-1B01-secret'
BINARY = b'\xff\xfeBINARY-CONTROL'


def disclosed(r):
    """Any retained observation must never carry a foreign marker."""
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (FOREIGN_MARK, FOREIGN[:12].hex(),
                                  FOREIGN[:12].hex().upper()))


FUNCTIONAL = [
    'create-bound', 'stdin-pipe', 'stdin-multi', 'pty-shell', 'binary-cat',
    'real-exit-7', 'real-exit-1', 'p-path-roundtrip', 'setup-fail-distinct',
    'body-error-raw', 'capture-bytes', 'foreign-unchanged',
]
EDGE = [
    'stdin-eof', 'empty-stdin', 'status-parse-child-1', 'status-parse-mount-fail',
    'status-parse-empty', 'unknown-stdio',
]


def inventory():
    rows = []
    for op in FUNCTIONAL:
        rows.append(dict(id='1b.01/' + op, row='1b.01', op=op, kind='functional'))
    for op in EDGE:
        rows.append(dict(id='1b.01/' + op, row='1b.01', op=op, kind='edge'))
    assert len({c['id'] for c in rows}) == len(rows)
    return rows
