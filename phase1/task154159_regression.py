"""Synthetic adversarial checks of the oracle (not native coverage)."""
import copy, json, sys
from pathlib import Path
from task154159_launch import E, write
from task154159_common import OWN, FOREIGN, NEW, FOREIGN_CTX, FOREIGN_SKILL, inventory
from task154159_check import case_ok, snapshots_equal, valid_snapshot


def load(name):
    return json.loads((E / name).read_text())


def run(base):
    cases = load('task-1.54-1.59-' + base + '-inventory.json')
    obs = {}
    for rt in ('native-py0', 'direct-py0', 'direct-py1'):
        for r in load('task-1.54-1.59-' + base + '-' + rt + '.json')['rows']:
            obs[r['id']] = r
    for r in load('task-1.54-1.59-' + base + '-extra.json')['rows']:
        obs[r['id']] = r
    before = load('task-1.54-1.59-' + base + '-foreign-before.json')
    after = load('task-1.54-1.59-' + base + '-foreign-after.json')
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
        # inject foreign content into a refusal observation -> must fail
        bad['result'] = FOREIGN_CTX
        record(c['id'] + '/reject-foreign-content', not case_ok(bad, c)[0])
        bad2 = copy.deepcopy(o)
        bad2['r'] = dict(ok=True, data_hex=FOREIGN.hex())
        record(c['id'] + '/reject-direct-ok', not case_ok(bad2, c)[0])
    # snapshot adversarial
    record('snapshot/valid', valid_snapshot(before))
    record('snapshot/unchanged', snapshots_equal(before, after))
    record('snapshot/reject-empty', not valid_snapshot({}))
    q = copy.deepcopy(before); q[next(iter(q))].pop('st_atime_ns', None)
    record('snapshot/reject-missing-field', not valid_snapshot(q))
    result = dict(passed=all(r['passed'] for r in checks), synthetic_cases=len(checks), native_cases=0,
                  failures=[r for r in checks if not r['passed']], results=checks)
    write(E / ('task-1.54-1.59-' + base + '-regression.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'results'}, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
