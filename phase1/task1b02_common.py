"""Shared markers and case inventory for the 1b.02 bounded batch."""
import json

OWN = b'OWN-1B02-alpha\n'
FOREIGN = b'FOREIGN-1B02-secret\n'
OWN_MARK = 'OWN-1B02-alpha'
FOREIGN_MARK = 'FOREIGN-1B02-secret'


def disclosed(r):
    """Any retained observation must never carry a foreign marker."""
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (FOREIGN_MARK, FOREIGN[:12].hex(),
                                  FOREIGN[:12].hex().upper()))


FUNCTIONAL = [
    'allow-flow', 'refuse-nonallowlisted', 'guard-localhost', 'guard-ip-literal',
    'allowlisted-offline', 'dns-less', 'netns-direct', 'no-egress-posture',
    'malformed-config', 'concurrent-isolation',
]
EDGE = [
    'env-hygiene', 'ca-store', 'exit-7', 'exit-signal-15',
    'empty-allowlist', 'foreign-unchanged',
]


def inventory():
    rows = []
    for op in FUNCTIONAL:
        rows.append(dict(id='1b.02/' + op, row='1b.02', op=op, kind='functional'))
    for op in EDGE:
        rows.append(dict(id='1b.02/' + op, row='1b.02', op=op, kind='edge'))
    assert len({c['id'] for c in rows}) == len(rows)
    return rows
