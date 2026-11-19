"""Checker for the 1b.03/1b.04/1b.05 batch: contract validation + synthetic
RED regressions + qualified receipt."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b0405_launch import E, PREFIX, write
from task1b0405_common import inventory

CASES = inventory()
import re

def _subuids_ok(actual):
    m = re.findall(r'\ba=(-?\d+) b=(-?\d+)', str(actual))
    if not m:
        return False
    a, b = int(m[0][0]), int(m[0][1])
    return a != b and 100000 <= a <= 165535 and 100000 <= b <= 165535 \
        and a != 1000 and b != 1000


def _bomb_ok(actual, lo, hi):
    m = re.search(r'count=(\d+)', str(actual))
    return bool(m) and lo <= int(m.group(1)) <= hi


def _posture_ok(actual):
    m = re.search(r'(?:POSTURE: )?(\d+) 0000000000000000 1 2', str(actual))
    return bool(m) and m.group(1) != '1000'


def _timing_ok(actual, bound):
    m = re.search(r'elapsed=([0-9.]+)s', str(actual))
    return bool(m) and float(m.group(1)) < bound


def _proc_counts_equal(actual):
    m = re.search(r'before=(\d+) after=(\d+)', str(actual))
    return bool(m) and m.group(1) == m.group(2)


CONTRACT = {
    '1b.0405/subuid-allocated': lambda r: r['ok'] and _subuids_ok(r['actual']),
    '1b.0405/subuid-persisted': lambda r: r['ok'] and 'run1=' in str(r['actual']) and 'run2=' in str(r['actual']),
    '1b.0405/limits-applied': lambda r: r['ok'] and all(s in str(r['actual']) for s in ('NPROC: 64', 'NOFILE: 256', 'AS: 8589934592')),
    '1b.0405/fork-bomb-bounded': lambda r: r['ok'] and _bomb_ok(r['actual'], 1, 64),
    '1b.0405/operator-untouched': lambda r: r['ok'] and _proc_counts_equal(r['actual']),
    '1b.0405/w-write-subuid': lambda r: r['ok'] and 'host_bytes=' in str(r['actual']) and 'SUBUID-WRITE-' in str(r['actual']),
    '1b.0405/w-mode-2775': lambda r: r['ok'] and 'mode=0o2775' in str(r['actual']),
    '1b.0405/posture': lambda r: r['ok'] and _posture_ok(r['actual']),
    '1b.0405/egress-with-subuid': lambda r: r['ok'] and 'EGRESS-REFUSE: HTTP/1.1 403' in str(r['actual']),
    '1b.0405/key-timing': lambda r: r['ok'] and _timing_ok(r['actual'], 5.0),
    '1b.0405/design-record-consistency': lambda r: r['ok'] and 'gid=operator' in str(r['actual']),
    '1b.0405/foreign-unchanged': lambda r: r['ok'] and 'foreign_equal=True' in r['actual'],
    '1b.0405/fork-bomb-ceiling': lambda r: r['ok'] and _bomb_ok(r['actual'], 60, 64),
    '1b.0405/relaunch-readback': lambda r: r['ok'] and 'READBACK: SUBUID-WRITE-' in str(r['actual']),
    '1b.0405/no-egress-posture': lambda r: r['ok'] and 'NOEGRESS-PROXY: None' in str(r['actual']),
    '1b.0405/key-stability': lambda r: r['ok'] and 'k1=' in str(r['actual']),
}


def validate(results):
    errors = []
    by_id = {r['id']: r for r in results}
    for case in CASES:
        if case['id'] not in by_id:
            errors.append('missing case: ' + case['id'])
            continue
        r = by_id[case['id']]
        check = CONTRACT.get(case['id'])
        if check is not None and not check(r):
            errors.append('contract mismatch: ' + case['id'] + ' actual=' + repr(r['actual'])[:200])
    return errors


def synthetic_checks(results):
    broken = [
        dict(id='1b.0405/subuid-allocated', actual='a=1000 b=1000', ok=True, detail='operator uid reused'),
        dict(id='1b.0405/fork-bomb-bounded', actual='count=500', ok=True, detail='unbounded bomb'),
        dict(id='1b.0405/limits-applied', actual='out=NPROC: 99999', ok=True, detail='limit not applied'),
        dict(id='1b.0405/posture', actual='POSTURE: 1000 0000000000000000 1 2', ok=True, detail='operator uid posture'),
        dict(id='1b.0405/egress-with-subuid', actual='out=EGRESS-REFUSE: HTTP/1.1 200', ok=True, detail='refusal became allow'),
        dict(id='1b.0405/key-timing', actual='elapsed=30.00s', ok=True, detail='key still slow'),
        dict(id='1b.0405/operator-untouched', actual='before=10 after=99', ok=True, detail='operator impacted'),
        dict(id='1b.0405/foreign-unchanged', actual='foreign_equal=False', ok=True, detail='foreign changed'),
    ]
    rejected = []
    for fake in broken:
        errs = validate([r for r in results if r['id'] != fake['id']] + [fake])
        if not errs:
            raise AssertionError('broken observation accepted: ' + fake['detail'])
        rejected.append(fake['detail'])
    return rejected


def main(label):
    results = json.loads((E / (PREFIX + '-' + label + '-results.json')).read_text())
    before = json.loads((E / (PREFIX + '-' + label + '-foreign-before.json')).read_text())
    after = json.loads((E / (PREFIX + '-' + label + '-foreign-after.json')).read_text())
    errors = validate(results)
    if before != after:
        errors.append('foreign before/after mismatch')
    rejected = synthetic_checks(results)
    if len(rejected) != 8:
        errors.append('synthetic checker regressions not all rejected: %r' % rejected)
    disclosure_ok = all(r['ok'] for r in results if r['id'] == '1b.0405/nfr-disclosure')
    if not disclosure_ok:
        errors.append('foreign marker disclosure in retained observations')
    qualified = dict(label=label,
                     passed=not errors,
                     errors=errors,
                     synthetic_cases=len(rejected),
                     per_row={'1b.0405': dict(unique_cases=16,
                                              functional='subuid allocated/persisted, limits applied, '
                                                         'fork bomb bounded + operator untouched, W write + '
                                                         'mode 2775, posture, egress-with-subuid, key timing, '
                                                         'design-record consistency, foreign unchanged',
                                              edge='fork-bomb ceiling, relaunch readback, no-egress posture, '
                                                   'key stability',
                                              nfr='zero disclosure, no task-owned processes',
                                              errors=[e for e in errors],
                                              passed=not errors)},
                     classification='retained native execution replayed through corrected checker',
                     independent_review=False,
                     acceptance=False)
    write(E / (PREFIX + '-' + label + '-qualified.json'), qualified)
    print(json.dumps(qualified), flush=True)
    raise SystemExit(0 if not errors else 1)


if __name__ == '__main__':
    main(sys.argv[1])
