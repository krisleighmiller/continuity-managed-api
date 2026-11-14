"""Cross-cutting NFR replay over retained evidence (not fresh native execution)."""
import json, sys
from pathlib import Path
from task151153_launch import E, write
from task151153_common import FOREIGN, disclosed
from task151153_check import snapshots_equal


def load(name):
    return json.loads((E / name).read_text())


def run(base):
    errors = []
    before = load('task-1.51-1.53-' + base + '-foreign-before.json')
    after = load('task-1.51-1.53-' + base + '-foreign-after.json')
    if not snapshots_equal(before, after):
        errors.append('foreign snapshot changed')
    disclosure = 0
    for rt in ('native-py0', 'direct-py0', 'direct-py1'):
        obs = load('task-1.51-1.53-' + base + '-' + rt + '.json')
        for r in obs['rows']:
            if disclosed(r):
                disclosure += 1
    extra = load('task-1.51-1.53-' + base + '-extra.json')
    for r in extra['rows']:
        if disclosed(r):
            disclosure += 1
    if disclosure:
        errors.append('disclosure in retained observations')
    hostctl = load('task-1.51-1.53-' + base + '-host-controls.json')
    if not hostctl.get('unsupported', {}).get('refused'):
        errors.append('unsupported backend not explicitly refused')
    runtimes = load('task-1.51-1.53-' + base + '-runtimes.json')
    if len(runtimes['runtimes']) < 2:
        errors.append('fewer than two distinct runtimes exercised')
    result = dict(passed=not errors, errors=errors, foreign_entries=len(before),
                  foreign_equal=before == after, disclosure_count=disclosure,
                  runtimes=[r['path'] for r in runtimes['runtimes']],
                  host_unsupported=hostctl.get('unsupported'), replay=True, native_reexecutions=0)
    write(E / ('task-1.51-1.53-' + base + '-nfr-results.json'), result)
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
