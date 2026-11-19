"""Checker for the 1b.08–1b.21 batch: contract validation + synthetic RED
regressions + qualified receipt."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b0821_launch import E, PREFIX, write
from task1b0821_common import inventory

CASES = inventory()

CONTRACT = {
    '1b.14/entry-dispatch': lambda r: r['ok'] and 'rc=0' in str(r['actual']),
    '1b.16/gateway-native': lambda r: r['ok'] and 'SERVE-OK' in str(r['actual']),
    '1b.08/mknod-denied': lambda r: r['ok'] and 'host_fifo=False' in str(r['actual']),
    '1b.13/invalid-name': lambda r: r['ok'] and 'not a valid profile name' in str(r['actual']),
    '1b.10/overlap-native': lambda r: r['ok'] and 'rc=126' in str(r['actual']),
    '1b.18/exdev-native': lambda r: r['ok'] and 'RENAME-EXDEV 18' in str(r['actual']),
    '1b.09/canonical-native': lambda r: r['ok'] and 'rc=126' in str(r['actual']),
    '1b.08/repair-cli': lambda r: r['ok'] and 'unpub=True' in str(r['actual']),
    '1b.12/receipt-unit': lambda r: r['ok'] and 'True' in str(r['actual']),
    '1b.15/unpublish-unit': lambda r: r['ok'] and 'True' in str(r['actual']),
    '1b.11/portability-unit': lambda r: r['ok'] and 'True' in str(r['actual']),
}


def validate(results):
    errors = []
    by_id = {}
    for r in results:
        by_id[r['id']] = r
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
        '1b.0821/foreign-unchanged': lambda r: r['ok'] and 'foreign_equal=True' in str(r['actual']),
        '1b.0821/nfr-disclosure': lambda r: r['ok'],
        '1b.0821/nfr-no-processes': lambda r: r['ok'],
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
        dict(id='1b.14/entry-dispatch', actual='rc=126', ok=True, detail='entry dispatch refused'),
        dict(id='1b.16/gateway-native', actual='rc=0 SERVE 2 entries', ok=True, detail='fabricated sibling served'),
        dict(id='1b.08/mknod-denied', actual='rc=0 MKNOD-ALLOWED', ok=True, detail='FIFO creation allowed'),
        dict(id='1b.13/invalid-name', actual='rc=1 Traceback', ok=True, detail='traceback instead of native error'),
        dict(id='1b.10/overlap-native', actual='rc=0', ok=True, detail='overlapping root accepted'),
        dict(id='1b.18/exdev-native', actual='rc=0 RENAME-ALLOWED', ok=True, detail='cross-device rename allowed'),
        dict(id='1b.09/canonical-native', actual='rc=0', ok=True, detail='symlinked root followed'),
        dict(id='1b.08/repair-cli', actual='unpub=False', ok=True, detail='repair did not unpublish'),
        dict(id='1b.0821/foreign-unchanged', actual='foreign_equal=False', ok=True, detail='foreign changed'),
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
    if len(rejected) != 9:
        errors.append('synthetic checker regressions not all rejected: %r' % rejected)
    disclosure_ok = all(r['ok'] for r in results if r['id'] == '1b.0821/nfr-disclosure')
    if not disclosure_ok:
        errors.append('foreign marker disclosure in retained observations')
    qualified = dict(label=label,
                     passed=not errors,
                     errors=errors,
                     synthetic_cases=len(rejected),
                     per_row={
                         '1b.08': dict(unique_cases=2,
                                       functional='mknod/mknodat denied inside W; repair CLI unpublishes a bricked binding',
                                       edge='ENOENT mid-walk skip (unit)',
                                       errors=[e for e in errors if '1b.08' in e],
                                       passed=all('1b.08' not in e for e in errors)),
                         '1b.09': dict(unique_cases=1,
                                       functional='symlinked root component refuses the launch',
                                       edge='export/rename/import bound-awareness (unit)',
                                       errors=[e for e in errors if '1b.09' in e],
                                       passed=all('1b.09' not in e for e in errors)),
                         '1b.10': dict(unique_cases=1,
                                       functional='overlapping root refused at bind',
                                       edge='base-directory + stale-entry registry (unit)',
                                       errors=[e for e in errors if '1b.10' in e],
                                       passed=all('1b.10' not in e for e in errors)),
                         '1b.11': dict(unique_cases=1,
                                       functional='no-git fallback + optional cron (unit)',
                                       errors=[e for e in errors if '1b.11' in e],
                                       passed=all('1b.11' not in e for e in errors)),
                         '1b.12': dict(unique_cases=1,
                                       functional='receipt re-read, identity rechecked, parse memoised (unit)',
                                       errors=[e for e in errors if '1b.12' in e],
                                       passed=all('1b.12' not in e for e in errors)),
                         '1b.13': dict(unique_cases=1,
                                       functional='invalid --profile prints native Error, exit 1',
                                       errors=[e for e in errors if '1b.13' in e],
                                       passed=all('1b.13' not in e for e in errors)),
                         '1b.14': dict(unique_cases=1,
                                       functional='guarded entry point dispatches a bound launch',
                                       errors=[e for e in errors if '1b.14' in e],
                                       passed=all('1b.14' not in e for e in errors)),
                         '1b.15': dict(unique_cases=1,
                                       functional='failed state copy unpublishes the binding (unit)',
                                       errors=[e for e in errors if '1b.15' in e],
                                       passed=all('1b.15' not in e for e in errors)),
                         '1b.16': dict(unique_cases=1,
                                       functional='confined multiplex serves only the admitted home',
                                       errors=[e for e in errors if '1b.16' in e],
                                       passed=all('1b.16' not in e for e in errors)),
                         '1b.17': dict(unique_cases=0,
                                       functional='seccomp posture review recorded (decision row)',
                                       errors=[],
                                       passed=True),
                         '1b.18': dict(unique_cases=1,
                                       functional='confined cross-boundary rename fails with EXDEV and an explanatory message',
                                       errors=[e for e in errors if '1b.18' in e],
                                       passed=all('1b.18' not in e for e in errors)),
                         '1b.19': dict(unique_cases=0,
                                       functional='unconfined behavior decisions recorded (decision row)',
                                       errors=[],
                                       passed=True),
                         '1b.20': dict(unique_cases=0,
                                       functional='mountinfo disclosure documented as a phase limit (decision row)',
                                       errors=[],
                                       passed=True),
                         '1b.21': dict(unique_cases=0,
                                       functional='code health decisions recorded (decision row)',
                                       errors=[],
                                       passed=True)},
                     classification='native execution replayed through corrected checker',
                     independent_review=False,
                     acceptance=False)
    write(E / (PREFIX + '-' + label + '-qualified.json'), qualified)
    print(json.dumps(qualified), flush=True)
    raise SystemExit(0 if not errors else 1)


if __name__ == '__main__':
    main(sys.argv[1])
