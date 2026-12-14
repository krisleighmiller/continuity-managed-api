"""Checker for the 1b.01 batch: validates observed results against the written
contract, then rejects adversarial broken-observation shapes (synthetic RED
regressions) before writing the qualified receipt."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b01_launch import E, PREFIX, write
from task1b01_common import BINARY, inventory

CASES = inventory()
CONTRACT = {
    '1b.01/stdin-pipe': lambda r: r['ok'] and 'got:hello-from-stdin' in str(r['actual']),
    '1b.01/stdin-multi': lambda r: r['ok'] and 'alphabeta' in str(r['actual']),
    '1b.01/pty-shell': lambda r: r['ok'] and 'TTY-SHELL-ALIVE' in str(r['actual']),
    '1b.01/binary-cat': lambda r: r['ok'] and BINARY.hex() in str(r['actual']),
    '1b.01/real-exit-7': lambda r: r['ok'] and 'rc=7' in r['actual'],
    '1b.01/real-exit-1': lambda r: r['ok'] and 'rc=1' in r['actual'],
    '1b.01/setup-fail-distinct': lambda r: r['ok'] and 'SETUP-FAIL-DISTINCT True' in str(r['actual']),
    '1b.01/body-error-raw': lambda r: r['ok'] and 'BODY-ERROR-RAW True' in str(r['actual']),
    '1b.01/capture-bytes': lambda r: r['ok'] and 'CAPTURE-BYTES True 0' in str(r['actual']),
    '1b.01/unknown-stdio': lambda r: r['ok'] and 'UNKNOWN-STDIO True' in str(r['actual']),
    '1b.01/foreign-unchanged': lambda r: r['ok'] and 'foreign_equal=True' in r['actual'],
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
            errors.append('contract mismatch: ' + case['id'] + ' actual=' + repr(r['actual']))
    return errors


def synthetic_checks(results):
    """Feed broken-observation shapes; every one must be rejected."""
    rejected = []
    broken = [
        dict(id='1b.01/binary-cat', actual='rc=126', ok=True, detail='fake 126 must reject'),
        dict(id='1b.01/binary-cat', actual='rc=0 stdout-hex=0001', ok=True, detail='wrong bytes'),
        dict(id='1b.01/real-exit-7', actual='rc=1', ok=True, detail='wrong exit code'),
        dict(id='1b.01/setup-fail-distinct', actual='rc=1 out=NO-SETUP-FAILURE-RAISED', ok=True, detail='child-1 masquerade'),
        dict(id='1b.01/setup-fail-distinct', actual='rc=126 out=invalid binding', ok=True, detail='fake binding error'),
        dict(id='1b.01/body-error-raw', actual='rc=126 out=MISCLASSIFIED-AS-BINDING-ERROR', ok=True, detail='misclassified body error'),
        dict(id='1b.01/capture-bytes', actual='rc=0 out=CAPTURE-BYTES False 0', ok=True, detail='str not bytes'),
        dict(id='1b.01/foreign-unchanged', actual='foreign_equal=False', ok=True, detail='foreign changed'),
    ]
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
    disclosure_ok = all(r['ok'] for r in results if r['id'] == '1b.01/nfr-disclosure')
    if not disclosure_ok:
        errors.append('foreign marker disclosure in retained observations')
    qualified = dict(label=label,
                     passed=not errors,
                     errors=errors,
                     synthetic_cases=len(rejected),
                     per_row={'1b.01': dict(unique_cases=18,
                                            functional='stdin pipe/multi, pty shell, binary cat, '
                                                       'real exit 7/1, p-path roundtrip, setup-fail '
                                                       'distinct, body-error raw, capture bytes, '
                                                       'create in prepare, foreign unchanged',
                                            edge='stdin-eof, empty-stdin, status-parse child-1/'
                                                 'mount-fail/empty, unknown-stdio',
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
