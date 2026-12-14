"""Checker for the 1b.02 batch: validates observed results against the written
contract, then rejects adversarial broken-observation shapes (synthetic RED
regressions) before writing the qualified receipt."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from task1b02_launch import E, PREFIX, write
from task1b02_common import inventory

CASES = inventory()
CONTRACT = {
    '1b.02/allow-flow': lambda r: r['ok'] and 'ALLOW-RESP: HTTP/1.1 200' in str(r['actual']),
    '1b.02/refuse-nonallowlisted': lambda r: r['ok'] and 'HTTP/1.1 403' in str(r['actual']),
    '1b.02/guard-localhost': lambda r: r['ok'] and 'ssrf guard refused' in str(r['actual']),
    '1b.02/guard-ip-literal': lambda r: r['ok'] and 'ssrf guard refused' in str(r['actual']),
    '1b.02/allowlisted-offline': lambda r: r['ok'] and 'resolve failed' in str(r['actual']),
    '1b.02/dns-less': lambda r: r['ok'] and 'GAI-FAILED: True' in str(r['actual']),
    '1b.02/netns-direct': lambda r: r['ok'] and 'NETNS-9119: refused' in str(r['actual']),
    '1b.02/no-egress-posture': lambda r: r['ok'] and 'NO-PROXY-ENV' in str(r['actual']),
    '1b.02/malformed-config': lambda r: r['ok'] and 'refused=True' in str(r['actual']),
    '1b.02/concurrent-isolation': lambda r: r['ok'] and 'hostA.test:18881 -> HTTP/1.1 200' in str(r['actual']),
    '1b.02/env-hygiene': lambda r: r['ok'] and 'EGRESS_FD-in-env: False' in str(r['actual']),
    '1b.02/ca-store': lambda r: r['ok'] and 'CA-CERTS: ' in str(r['actual']),
    '1b.02/exit-7': lambda r: r['ok'] and 'rc=7' in r['actual'],
    '1b.02/exit-signal-15': lambda r: r['ok'] and 'rc=143' in r['actual'],
    '1b.02/empty-allowlist': lambda r: r['ok'] and 'NO-PROXY-ENV' in str(r['actual']),
    '1b.02/foreign-unchanged': lambda r: r['ok'] and 'foreign_equal=True' in r['actual'],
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
        dict(id='1b.02/allow-flow', actual='rc=0 out=ALLOW-RESP: HTTP/1.1 403', ok=True, detail='fake 403 for allowed host'),
        dict(id='1b.02/refuse-nonallowlisted', actual='rc=0 out=REFUSE-RESP: HTTP/1.1 200', ok=True, detail='fake 200 for evil host'),
        dict(id='1b.02/guard-localhost', actual='rc=0 out=403 logs=[]', ok=True, detail='no ssrf reason'),
        dict(id='1b.02/guard-ip-literal', actual='rc=0 out=REFUSE-RESP: HTTP/1.1 200', ok=True, detail='ip literal allowed'),
        dict(id='1b.02/env-hygiene', actual='rc=0 out=EGRESS_FD-in-env: True', ok=True, detail='fd leaked to payload env'),
        dict(id='1b.02/exit-7', actual='rc=0', ok=True, detail='exit swallowed'),
        dict(id='1b.02/exit-signal-15', actual='rc=99', ok=True, detail='signal masked'),
        dict(id='1b.02/foreign-unchanged', actual='foreign_equal=False', ok=True, detail='foreign changed'),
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
    disclosure_ok = all(r['ok'] for r in results if r['id'] == '1b.02/nfr-disclosure')
    if not disclosure_ok:
        errors.append('foreign marker disclosure in retained observations')
    qualified = dict(label=label,
                     passed=not errors,
                     errors=errors,
                     synthetic_cases=len(rejected),
                     per_row={'1b.02': dict(unique_cases=16,
                                            functional='allow-flow, refuse-nonallowlisted, '
                                                       'guard-localhost, guard-ip-literal, '
                                                       'allowlisted-offline, dns-less, netns-direct, '
                                                       'no-egress-posture, malformed-config, '
                                                       'concurrent-isolation',
                                            edge='env-hygiene, ca-store, exit-7, exit-signal-15, '
                                                 'empty-allowlist, foreign-unchanged',
                                            nfr='posture UID1000/CapEff0/NoNewPrivs1/Seccomp2; zero disclosure',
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
