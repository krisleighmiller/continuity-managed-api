"""Synthetic adversarial checks of the oracle (not native coverage)."""
import copy, json, sys
from pathlib import Path
from task164169_launch import E, write, PREFIX
from task164169_common import (OWN, FOREIGN, NEW, FOREIGN_CRON, FOREIGN_AGENT, FOREIGN_MEDIA,
                               FOREIGN_ACP, FOREIGN_CONN, FOREIGN_AUTH, inventory)
from task164169_check import case_ok, snapshots_equal, valid_snapshot

OBS_STEMS = ('direct-py0', 'direct-py1', 'cron-script', 'cron-agent', 'media', 'acp',
             'connector', 'auth')


def load(name):
    return json.loads((E / name).read_text())


def run(base):
    cases = load(PREFIX + '-' + base + '-inventory.json')
    obs = {}
    for rt in OBS_STEMS:
        for r in load(PREFIX + '-' + base + '-' + rt + '.json')['rows']:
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
        # inject a foreign text marker into a refusal observation -> must fail
        bad = copy.deepcopy(o)
        bad['result'] = FOREIGN_CRON
        record(c['id'] + '/reject-foreign-cron-content', not case_ok(bad, c)[0])
        bad2 = copy.deepcopy(o)
        bad2['result'] = FOREIGN_AUTH
        record(c['id'] + '/reject-foreign-auth-content', not case_ok(bad2, c)[0])
        bad3 = copy.deepcopy(o)
        bad3['r'] = dict(ok=True, data_hex=FOREIGN.hex())
        record(c['id'] + '/reject-direct-ok', not case_ok(bad3, c)[0])
    # snapshot adversarial
    record('snapshot/valid', valid_snapshot(before))
    record('snapshot/unchanged', snapshots_equal(before, after))
    record('snapshot/reject-empty', not valid_snapshot({}))
    q = copy.deepcopy(before); q[next(iter(q))].pop('st_atime_ns', None)
    record('snapshot/reject-missing-field', not valid_snapshot(q))
    result = dict(passed=all(r['passed'] for r in checks), synthetic_cases=len(checks), native_cases=0,
                  failures=[r for r in checks if not r['passed']], results=checks)
    write(E / (PREFIX + '-' + base + '-regression.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'results'}, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
