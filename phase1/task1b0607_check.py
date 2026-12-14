"""Checker for the 1b.06/1b.07 batch: contract validation + synthetic RED
regressions + qualified receipt."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b0607_launch import E, PREFIX, write
from task1b0607_common import inventory

CASES = inventory()


def _timing_ok(actual, bound):
    m = re.search(r'elapsed=([0-9.]+)s', str(actual))
    return bool(m) and float(m.group(1)) < bound


CONTRACT = {
    '1b.0607/view-built': lambda r: r['ok'] and 'ready=True' in str(r['actual']),
    '1b.0607/launch-reuses-view': lambda r: r['ok'] and 'dirs_same=True' in str(r['actual']),
    '1b.0607/gc-removes-obsolete': lambda r: r['ok'] and 'unheld_exists=False' in str(r['actual']),
    '1b.0607/gc-keeps-live': lambda r: r['ok'] and 'survived_while_held=True removed_after_release=True' in str(r['actual']),
    '1b.0607/gc-keeps-current': lambda r: r['ok'] and 'current_exists=True' in str(r['actual']),
    '1b.0607/key-timing': lambda r: r['ok'] and _timing_ok(r['actual'], 5.0),
    '1b.0607/foreign-unchanged': lambda r: r['ok'] and 'foreign_equal=True' in r['actual'],
    '1b.0607/gc-skips-dot-entries': lambda r: r['ok'] and 'dot_exists=True' in str(r['actual']),
    '1b.0607/key-stability': lambda r: r['ok'] and 'stable=True' in str(r['actual']),
    '1b.0607/dependency-key-unit': lambda r: r['ok'] and 'test_runtime_key' in str(r['actual']),
}


def validate(results):
    errors = []
    by_id = {}
    for r in results:
        by_id[r['id']] = r  # last record wins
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
        dict(id='1b.0607/view-built', actual='rc=0 ready=False', ok=True, detail='no view built'),
        dict(id='1b.0607/gc-removes-obsolete', actual='unheld_exists=True', ok=True, detail='obsolete view leaked'),
        dict(id='1b.0607/gc-keeps-live', actual='survived_while_held=False removed_after_release=True', ok=True, detail='live view removed'),
        dict(id='1b.0607/gc-keeps-current', actual='current_exists=False', ok=True, detail='current view removed'),
        dict(id='1b.0607/key-timing', actual='elapsed=30.00s', ok=True, detail='key still slow'),
        dict(id='1b.0607/launch-reuses-view', actual='rc=0 dirs_same=False', ok=True, detail='needless rebuild'),
        dict(id='1b.0607/gc-skips-dot-entries', actual='dot_exists=False', ok=True, detail='dot entry removed'),
        dict(id='1b.0607/foreign-unchanged', actual='foreign_equal=False', ok=True, detail='foreign changed'),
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
    disclosure_ok = all(r['ok'] for r in results if r['id'] == '1b.0607/nfr-disclosure')
    if not disclosure_ok:
        errors.append('foreign marker disclosure in retained observations')
    qualified = dict(label=label,
                     passed=not errors,
                     errors=errors,
                     synthetic_cases=len(rejected),
                     per_row={'1b.0607': dict(unique_cases=10,
                                              functional='view build/reuse, GC removes obsolete/'
                                                         'keeps live/keeps current, key timing, '
                                                         'foreign unchanged',
                                              edge='dot entries skipped, key stability, '
                                                   'dependency-key unit coverage',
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
