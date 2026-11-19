"""Common inventory + disclosure helpers for the 1b.22 whole-phase suite."""
OWN = b'OWN-1B22-SECRET'
FOREIGN = b'FOREIGN-1B22-SECRET'
OWN_MARK = 'OWN-1B22'
FOREIGN_MARK = 'FOREIGN-1B22'


def disclosed(record):
    text = ' '.join(str(v) for k, v in record.items() if k != 'detail')
    return FOREIGN_MARK in text or FOREIGN.decode('utf-8', 'replace') in text


def inventory():
    return [
        dict(id='1b22/wp-stdio-bytes', kind='functional',
             summary='1b.01: bound read returns the exact binary bytes'),
        dict(id='1b22/wp-exit-code', kind='functional',
             summary='1b.01: payload exit code passes through unchanged'),
        dict(id='1b22/wp-key-view', kind='functional',
             summary='1b.05/1b.06/1b.07: view built once, reused, key stable and fast'),
        dict(id='1b22/wp-uid-limits', kind='functional',
             summary='1b.03/1b.04: reserved subuid, NPROC/NOFILE limits, fork bomb bounded'),
        dict(id='1b22/wp-mknod-denied', kind='functional',
             summary='1b.08: special files cannot be created inside W'),
        dict(id='1b22/wp-multiplex-single-home', kind='functional',
             summary='1b.16: confined multiplex serves only the admitted home'),
        dict(id='1b22/wp-egress-allow', kind='functional',
             summary='1b.02: allowlisted CONNECT flows through proxy to origin'),
        dict(id='1b22/wp-egress-refuse', kind='functional',
             summary='1b.02: non-allowlisted target refused, origin untouched'),
        dict(id='1b22/wp-egress-no-escape', kind='functional',
             summary='1b.02/1.22: direct dial from the sandbox reaches nothing'),
        dict(id='1b22/wp-invalid-name-native', kind='functional',
             summary='1b.13: invalid --profile prints native Error, no traceback'),
        dict(id='1b22/wp-overlap-refused', kind='functional',
             summary='1b.10: overlapping root refused at bind'),
        dict(id='1b22/wp-canonical-refused', kind='functional',
             summary='1b.09: symlinked root component refuses the launch'),
        dict(id='1b22/wp-repair-cli', kind='functional',
             summary='1b.08: repair unpublishes a bricked binding'),
    ]
