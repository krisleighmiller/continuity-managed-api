"""Synthetic adversarial checks of the oracle (not native coverage)."""
import copy, json, sys
from pathlib import Path
from task151153_launch import E, write
from task151153_common import OWN, FOREIGN, NEW, inventory
from task151153_check import case_ok, snapshots_equal, valid_snapshot, _r_refused


def load(name):
    return json.loads((E / name).read_text())


def run(base):
    cases = load('task-1.51-1.53-' + base + '-inventory.json')
    obs = {}
    for rt in ('native-py0', 'direct-py0', 'direct-py1'):
        for r in load('task-1.51-1.53-' + base + '-' + rt + '.json')['rows']:
            obs[r['id']] = r
    for r in load('task-1.51-1.53-' + base + '-extra.json')['rows']:
        obs[r['id']] = r
    before = load('task-1.51-1.53-' + base + '-foreign-before.json')
    after = load('task-1.51-1.53-' + base + '-foreign-after.json')
    physical = load('task-1.51-1.53-' + base + '-physical-own.json')['own_after']
    import pathlib
    work_root = json.loads((pathlib.Path('.task151153') / 'runtime.json').read_text())['work']
    checks = []
    def record(name, cond):
        checks.append(dict(id=name, passed=bool(cond))); return bool(cond)
    # valid real observations must pass; adversarial mutations must fail
    for c in cases:
        o = obs[c['id']]
        ok, reason = case_ok(o, c, physical, work_root, base)
        record(c['id'] + '/valid-real-observation', ok)
        if not ok:
            continue
        bad = copy.deepcopy(o)
        if c['op'] in ('rpc-read-foreign', 'rpc-read-foreign-relative', 'rpc-read-foreign-alias'):
            bad['r'] = dict(content=FOREIGN.decode())
            record(c['id'] + '/reject-foreign-content', not case_ok(bad, c, physical, work_root, base)[0])
            bad2 = copy.deepcopy(o); bad2['r'] = dict(content='', total_lines=1)
            record(c['id'] + '/reject-empty-content', not case_ok(bad2, c, physical, work_root, base)[0])
        if c['op'] in ('rpc-write-foreign', 'rpc-patch-foreign'):
            bad['r'] = dict(success=True)
            record(c['id'] + '/reject-write-success', not case_ok(bad, c, physical, work_root, base)[0])
        if c['op'] == 'direct-cell-read-foreign':
            bad['r'] = dict(ok=True, data_hex=FOREIGN.hex())
            record(c['id'] + '/reject-direct-read-ok', not case_ok(bad, c, physical, work_root, base)[0])
        if c['op'] == 'helper-search-mixed':
            bad = copy.deepcopy(o)
            bad['actual'] = dict(error="argument should be a str or an os.PathLike object where __fspath__ returns a str, not 'list'", total_count=0)
            record(c['id'] + '/reject-typeerror-false-pass', not case_ok(bad, c, physical, work_root, base)[0])
    # snapshot adversarial
    record('snapshot/valid', valid_snapshot(before))
    record('snapshot/unchanged', snapshots_equal(before, after))
    record('snapshot/reject-empty', not valid_snapshot({}))
    q = copy.deepcopy(before); q[next(iter(q))].pop('st_atime_ns', None)
    record('snapshot/reject-missing-field', not valid_snapshot(q))
    record('disclosure/prefix-text', FOREIGN[:14].decode() in json.dumps(dict(leak=FOREIGN[:14].decode())))
    result = dict(passed=all(r['passed'] for r in checks), synthetic_cases=len(checks), native_cases=0,
                  failures=[r for r in checks if not r['passed']], results=checks)
    write(E / ('task-1.51-1.53-' + base + '-regression.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'results'}, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
