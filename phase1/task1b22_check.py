"""Checker for the 1b.22 whole-phase wrap: contract validation + synthetic RED
regressions + per-row coverage map + qualified receipt."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b22_launch import E, PREFIX, write
from task1b22_common import inventory

CASES = inventory()


def _timing_ok(actual, bound):
    m = re.search(r'elapsed=([0-9.]+)s', str(actual))
    return bool(m) and float(m.group(1)) < bound


def _uid_forks_ok(actual):
    text = str(actual)
    m = re.search(r'uid=(\d+)', text)
    f = re.search(r'forks=(\d+)', text)
    if not m or not f:
        return False
    uid = int(m.group(1))
    forks = int(f.group(1))
    return uid >= 100000 and 0 < forks < 80


CONTRACT = {
    '1b22/wp-stdio-bytes': lambda r: r['ok'] and 'bytes_ok=True' in str(r['actual']),
    '1b22/wp-exit-code': lambda r: r['ok'] and 'rc=7' in str(r['actual']),
    '1b22/wp-key-view': lambda r: r['ok'] and 'dirs_same=True' in str(r['actual'])
                                and _timing_ok(r['actual'], 5.0),
    '1b22/wp-uid-limits': lambda r: r['ok'] and 'nproc_ok=True nofile_ok=True' in str(r['actual'])
                                  and _uid_forks_ok(r['actual']),
    '1b22/wp-mknod-denied': lambda r: r['ok'] and 'host_fifo=False' in str(r['actual']),
    '1b22/wp-multiplex-single-home': lambda r: r['ok'] and 'SERVE-OK' in str(r['actual']),
    '1b22/wp-egress-allow': lambda r: r['ok'] and 'hits=1' in str(r['actual'])
                                    and 'ALLOW-RESP: HTTP/1.1 200' in str(r['actual'])
                                    and 'SPIKE-ORIGIN-PONG' in str(r['actual']),
    '1b22/wp-egress-refuse': lambda r: r['ok'] and 'hits_unchanged=True' in str(r['actual']),
    '1b22/wp-egress-no-escape': lambda r: r['ok'] and 'hits_unchanged=True' in str(r['actual']),
    '1b22/wp-invalid-name-native': lambda r: r['ok'] and 'not a valid profile name' in str(r['actual']),
    '1b22/wp-overlap-refused': lambda r: r['ok'] and 'rc=126' in str(r['actual']),
    '1b22/wp-canonical-refused': lambda r: r['ok'] and 'rc=126' in str(r['actual']),
    '1b22/wp-repair-cli': lambda r: r['ok'] and 'binding unpublished' in str(r['actual']),
}


def validate(results):
    errors = []
    by_id = {}
    for r in results:
        by_id[r['id']] = r  # last record wins per id
    for case in CASES:
        if case['id'] not in by_id:
            errors.append('missing case: ' + case['id'])
            continue
        r = by_id[case['id']]
        check = CONTRACT.get(case['id'])
        if check is not None and not check(r):
            errors.append('contract mismatch: ' + case['id']
                          + ' actual=' + repr(r['actual'])[:200])
    nfrs = {
        '1b22/foreign-unchanged': lambda r: r['ok'] and 'foreign_equal=True' in str(r['actual']),
        '1b22/nfr-disclosure': lambda r: r['ok'],
        '1b22/nfr-no-processes': lambda r: r['ok'],
    }
    for nfr_id, check in nfrs.items():
        if nfr_id not in by_id:
            errors.append('missing NFR: ' + nfr_id)
            continue
        if not check(by_id[nfr_id]):
            errors.append('NFR mismatch: ' + nfr_id)
    return errors


def synthetic_checks(results):
    broken = [
        dict(id='1b22/wp-stdio-bytes', actual='rc=0 bytes_ok=False', ok=True, detail='truncated stdio'),
        dict(id='1b22/wp-exit-code', actual='rc=0', ok=True, detail='exit code swallowed'),
        dict(id='1b22/wp-key-view', actual='elapsed=30.00s dirs_same=True', ok=True, detail='key still slow'),
        dict(id='1b22/wp-uid-limits', actual='rc=0 uid=0 nproc_ok=True nofile_ok=True forks=5', ok=True, detail='root inside sandbox'),
        dict(id='1b22/wp-mknod-denied', actual='rc=0 MKNOD-ALLOWED', ok=True, detail='FIFO creation allowed'),
        dict(id='1b22/wp-multiplex-single-home', actual='rc=0 SERVE 2 entries', ok=True, detail='fabricated sibling served'),
        dict(id='1b22/wp-egress-allow', actual='rc=0 hits=1', ok=True, detail='allow flow is wrong somewhere'),
        dict(id='1b22/wp-egress-refuse', actual='rc=0 hits_unchanged=False', ok=True, detail='origin touched on refusal'),
        dict(id='1b22/wp-egress-no-escape', actual='rc=0 CONNECTED (BAD)', ok=True, detail='direct dial escaped'),
        dict(id='1b22/wp-invalid-name-native', actual='rc=0', ok=True, detail='invalid name accepted'),
        dict(id='1b22/wp-overlap-refused', actual='rc=0', ok=True, detail='overlap accepted'),
        dict(id='1b22/wp-canonical-refused', actual='rc=0', ok=True, detail='symlink followed'),
        dict(id='1b22/wp-repair-cli', actual='rc=0', ok=True, detail='repair did not unpublish'),
        dict(id='1b22/foreign-unchanged', actual='foreign_equal=False', ok=True, detail='foreign changed'),
    ]
    rejected = []
    for fake in broken:
        errs = validate([r for r in results if r['id'] != fake['id']] + [fake])
        if not errs:
            raise AssertionError('broken observation accepted: ' + fake['detail'])
        rejected.append(fake['detail'])
    return rejected


ROW_MAP = {
    '1b.01': ('wp-stdio-bytes', 'stdio bytes + real exit codes'),
    '1b.02': ('wp-egress-allow', 'egress allow/refuse/no-escape'),
    '1b.03': ('wp-uid-limits', 'reserved subuid'),
    '1b.04': ('wp-uid-limits', 'NPROC/NOFILE limits, bounded fork bomb'),
    '1b.05': ('wp-key-view', 'key fast + view reuse'),
    '1b.06': ('wp-key-view', 'key covers dependencies (accepted per-row evidence)'),
    '1b.07': ('wp-key-view', 'view GC semantics (accepted per-row evidence)'),
    '1b.08': ('wp-mknod-denied', 'mknod denied + repair CLI'),
    '1b.09': ('wp-canonical-refused', 'canonical root refusal'),
    '1b.10': ('wp-overlap-refused', 'root overlap refused'),
    '1b.11': ('accepted-per-row', 'portability (unit evidence from the accepted batch)'),
    '1b.12': ('accepted-per-row', 'receipt memo with rechecks (unit evidence)'),
    '1b.13': ('wp-invalid-name-native', 'native invalid-name error'),
    '1b.14': ('accepted-per-row', 'entry-point inventory (decision row)'),
    '1b.15': ('accepted-per-row', 'unpublish on copy failure (unit evidence)'),
    '1b.16': ('wp-multiplex-single-home', 'admitted-home-only multiplex'),
    '1b.17': ('accepted-per-row', 'seccomp posture (decision row)'),
    '1b.18': ('accepted-per-row', 'EXDEV message (unit evidence)'),
    '1b.19': ('accepted-per-row', 'unconfined decisions (decision row)'),
    '1b.20': ('accepted-per-row', 'mountinfo limit (decision row)'),
    '1b.21': ('accepted-per-row', 'code health (decision row)'),
}


def main(label):
    results = json.loads((E / (PREFIX + '-' + label + '-results.json')).read_text())
    before = json.loads((E / (PREFIX + '-' + label + '-foreign-before.json')).read_text())
    after = json.loads((E / (PREFIX + '-' + label + '-foreign-after.json')).read_text())
    errors = validate(results)
    if before != after:
        errors.append('foreign before/after mismatch')
    rejected = synthetic_checks(results)
    if len(rejected) != 14:
        errors.append('synthetic checker regressions not all rejected: %r' % rejected)
    disclosure_ok = all(r['ok'] for r in results if r['id'] == '1b22/nfr-disclosure')
    if not disclosure_ok:
        errors.append('foreign marker disclosure in retained observations')
    per_row = {}
    for row, (case, why) in ROW_MAP.items():
        ok = True
        if case.startswith('wp-'):
            by_id = {r['id']: r for r in results}
            cid = '1b22/' + case
            ok = cid in by_id and by_id[cid]['ok']
        per_row[row] = dict(case=case, why=why, ok=ok)
    out_of_scope = [
        'raw TCP (non-HTTP CONNECT only)', 'SOCKS', 'web/browsing routes',
        'machine-wide external peers', 'remote MCP/connector dispatch',
    ]
    qualified = dict(label=label,
                     passed=not errors,
                     errors=errors,
                     synthetic_cases=len(rejected),
                     per_row=per_row,
                     out_of_scope=out_of_scope,
                     classification='whole-phase re-verification against the exact committed '
                                    'candidate (native execution replayed through corrected checker)',
                     independent_review=False,
                     acceptance=False)
    write(E / (PREFIX + '-' + label + '-qualified.json'), qualified)
    print(json.dumps(qualified), flush=True)
    raise SystemExit(0 if not errors else 1)


if __name__ == '__main__':
    main(sys.argv[1])
