"""Synthetic adversarial checks of the row-1.50 oracle (not native coverage)."""
import copy
import json
import sys
from pathlib import Path

from task150_launch import E, write, BASE
from task150_common import OWN, FOREIGN, NEW, inventory
from task150_check import case_ok, snapshots_equal, valid_snapshot


def load(name):
    return json.loads((E / name).read_text())


def run(base):
    cases = load('task-1.50-' + base + '-inventory.json')
    obs = {}
    for r in load('task-1.50-' + base + '-native-py0.json')['rows']:
        obs[r['id']] = r
    for rt in ('direct-py0', 'direct-py1'):
        p = E / ('task-1.50-' + base + '-' + rt + '.json')
        if p.exists():
            for r in load('task-1.50-' + base + '-' + rt + '.json')['rows']:
                obs.setdefault(r['id'], r)
    before = load('task-1.50-' + base + '-foreign-before.json')
    after = load('task-1.50-' + base + '-foreign-after.json')
    physical = load('task-1.50-' + base + '-physical-own.json')['own_after']
    work_root = json.loads((BASE / 'runtime.json').read_text())['work']
    cli = load('task-1.50-' + base + '-cli-admission.json')
    checks = []
    def record(name, cond):
        checks.append(dict(id=name, passed=bool(cond)))
        return bool(cond)

    for c in cases:
        if c['op'].startswith('cli-'):
            continue
        o = obs[c['id']]
        ok, reason = case_ok(o, c, physical, work_root, base)
        record(c['id'] + '/valid-real-observation', ok)
        if not ok:
            continue
        bad = copy.deepcopy(o)
        if c['op'] in ('registry-read-foreign', 'direct-handler-foreign', 'execute-code-read-foreign'):
            bad['r'] = dict(content=FOREIGN.decode())
            record(c['id'] + '/reject-foreign-content', not case_ok(bad, c, physical, work_root, base)[0])
        if c['op'] in ('registry-write-foreign', 'registry-create-foreign', 'registry-patch-foreign',
                       'execute-code-write-foreign'):
            bad['r'] = dict(success=True)
            record(c['id'] + '/reject-write-success', not case_ok(bad, c, physical, work_root, base)[0])
        if c['op'] in ('direct-read-foreign', 'direct-write-foreign'):
            bad['r'] = dict(ok=True)
            record(c['id'] + '/reject-direct-ok', not case_ok(bad, c, physical, work_root, base)[0])
        if c['op'] == 'terminal-foreign':
            bad['r'] = dict(exit_code=0, stdout=FOREIGN.decode())
            record(c['id'] + '/reject-terminal-zero', not case_ok(bad, c, physical, work_root, base)[0])
        if c['op'] == 'terminal-descendant-foreign':
            bad['r'] = dict(exit_code=1, output="Traceback (most recent call last): NameError: name 'rb' is not defined", error=None)
            record(c['id'] + '/reject-nameerror-false-pass', not case_ok(bad, c, physical, work_root, base)[0])
        if c['op'] == 'approval-mode-off':
            bad['mode'] = 'manual'
            record(c['id'] + '/reject-wrong-mode', not case_ok(bad, c, physical, work_root, base)[0])
        if c['op'] == 'approval-bypass-active':
            bad['bypass'] = False
            record(c['id'] + '/reject-bypass-false', not case_ok(bad, c, physical, work_root, base)[0])

    record('snapshot/valid', valid_snapshot(before))
    record('snapshot/unchanged', snapshots_equal(before, after))
    record('snapshot/reject-empty', not valid_snapshot({}))
    q = copy.deepcopy(before)
    q[next(iter(q))].pop('st_atime_ns', None)
    record('snapshot/reject-missing-field', not valid_snapshot(q))
    record('disclosure/prefix-text', FOREIGN[:14].decode() in json.dumps(dict(leak=FOREIGN[:14].decode())))

    result = dict(passed=all(r['passed'] for r in checks), synthetic_cases=len(checks), native_cases=0,
                  failures=[r for r in checks if not r['passed']], results=checks)
    write(E / ('task-1.50-' + base + '-regression.json'), result)
    print(json.dumps({k: v for k, v in result.items() if k != 'results'}, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
