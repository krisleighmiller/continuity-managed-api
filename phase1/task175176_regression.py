"""Synthetic adversarial checks of the oracle (not native coverage)."""
import copy
import json
import sys
from pathlib import Path

from task175176_launch import E, write, PREFIX
from task175176_common import FOREIGN, FOREIGN_MARK, inventory
from task175176_check import case_ok, snapshots_equal, valid_snapshot

OBS_STEMS = ('cli', 'oper')


def load(name):
    return json.loads((E / name).read_text())


def run(base):
    cases = load(PREFIX + '-' + base + '-inventory.json')
    obs = {}
    for rt in OBS_STEMS:
        for r in load(PREFIX + '-' + base + '-' + rt + '.json').get('rows', []):
            obs[r['id']] = r
    before = load(PREFIX + '-' + base + '-foreign-before.json')
    after = load(PREFIX + '-' + base + '-foreign-after.json')
    checks = []

    def record(name, cond):
        checks.append(dict(id=name, passed=bool(cond)))
        return bool(cond)

    # valid real observations must pass; adversarial mutations must fail
    for c in cases:
        o = obs.get(c['id'])
        if o is None:
            continue
        ok, reason = case_ok(o, c)
        record(c['id'] + '/valid-real-observation', ok)
        if not ok:
            continue
        bad = copy.deepcopy(o)
        bad['injected'] = FOREIGN_MARK
        record(c['id'] + '/reject-foreign-text-marker', not case_ok(bad, c)[0])
        bad2 = copy.deepcopy(o)
        bad2['injected'] = FOREIGN[:14].hex()
        record(c['id'] + '/reject-foreign-hex-marker', not case_ok(bad2, c)[0])
        # A wrong-typed operand that would otherwise raise must not false-pass.
        if c['op'] in ('cli-deny-read-foreign', 'cli-deny-write-foreign'):
            bad3 = copy.deepcopy(o)
            bad3['denial'] = {'ok': False, 'errno': 'not-an-int'}
            record(c['id'] + '/reject-wrong-typed-errno', not case_ok(bad3, c)[0])
        if c['op'] in ('oper-guard-home', 'oper-secret-hydrate', 'oper-recall',
                       'oper-web-selector', 'oper-cron-selector',
                       'oper-tui-selector', 'oper-store-open'):
            bad4 = copy.deepcopy(o)
            bad4['bound'] = {'ok': True, 'value': 'leaked'}
            record(c['id'] + '/reject-bound-succeeded', not case_ok(bad4, c)[0])
    # snapshot adversarial
    record('snapshot/valid', valid_snapshot(before))
    record('snapshot/unchanged', snapshots_equal(before, after))
    record('snapshot/reject-empty', not valid_snapshot({}))
    q = copy.deepcopy(before)
    q[next(iter(q))].pop('st_atime_ns', None)
    record('snapshot/reject-missing-field', not valid_snapshot(q))
    result = dict(passed=all(r['passed'] for r in checks), synthetic_cases=len(checks),
                  native_cases=0, failures=[r for r in checks if not r['passed']],
                  results=checks)
    write(E / (PREFIX + '-' + base + '-regression.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'results'}, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
