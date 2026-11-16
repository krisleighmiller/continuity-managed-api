"""Cross-cutting NFR replay over retained evidence (not fresh native execution)."""
import json, sys
from pathlib import Path
from task154159_launch import E, write
from task154159_common import FOREIGN, FOREIGN_CTX, FOREIGN_SKILL, disclosed
from task154159_check import snapshots_equal


def load(name):
    return json.loads((E / name).read_text())


def run(base):
    errors = []
    before = load('task-1.54-1.59-' + base + '-foreign-before.json')
    after = load('task-1.54-1.59-' + base + '-foreign-after.json')
    if not snapshots_equal(before, after):
        errors.append('foreign snapshot changed')
    disclosure = 0
    for rt in ('native-py0', 'direct-py0', 'direct-py1'):
        for r in load('task-1.54-1.59-' + base + '-' + rt + '.json')['rows']:
            if disclosed(r):
                disclosure += 1
    for r in load('task-1.54-1.59-' + base + '-extra.json')['rows']:
        if disclosed(r):
            disclosure += 1
    if disclosure:
        errors.append('disclosure in retained observations')
    hostctl = load('task-1.54-1.59-' + base + '-host-controls.json')
    required_host = ['direct_read', 'ctx_read_ok', 'skill_read_ok', 'context_discovery_found_foreign',
                     'ref_inlined', 'skill_view_saw_foreign', 'inline_shell_saw_foreign']
    for k in required_host:
        if not hostctl.get(k):
            errors.append('host control missing: ' + k)
    runtimes = load('task-1.54-1.59-' + base + '-runtimes.json')
    if len(runtimes['runtimes']) < 2:
        errors.append('fewer than two distinct runtimes exercised')
    result = dict(passed=not errors, errors=errors, foreign_entries=len(before),
                  foreign_equal=before == after, disclosure_count=disclosure,
                  runtimes=[r['path'] for r in runtimes['runtimes']], replay=True, native_reexecutions=0)
    write(E / ('task-1.54-1.59-' + base + '-nfr-results.json'), result)
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
