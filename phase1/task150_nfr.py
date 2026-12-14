"""Cross-cutting NFR replay over retained evidence (not fresh native execution)."""
import json
import sys
from pathlib import Path

from task150_launch import E, write
from task150_common import FOREIGN, disclosed
from task150_check import snapshots_equal


def load(name):
    return json.loads((E / name).read_text())


def run(base):
    errors = []
    before = load('task-1.50-' + base + '-foreign-before.json')
    after = load('task-1.50-' + base + '-foreign-after.json')
    if not snapshots_equal(before, after):
        errors.append('foreign snapshot changed')
    disclosure = 0
    for name in ('native-py0', 'direct-py0', 'direct-py1'):
        p = E / ('task-1.50-' + base + '-' + name + '.json')
        if p.exists():
            for r in load('task-1.50-' + base + '-' + name + '.json')['rows']:
                if disclosed(r):
                    disclosure += 1
    if disclosure:
        errors.append('disclosure in retained observations')
    hostctl = load('task-1.50-' + base + '-host-controls.json')
    hc = hostctl.get('host', {})
    if not (hc.get('read_direct') and hc.get('write_direct')
            and hc.get('read_rpc') and hc.get('write_rpc')):
        errors.append('host owner authority control failed')
    cli = load('task-1.50-' + base + '-cli-admission.json')
    if not cli.get('cli-no-fallback', {}).get('refused'):
        errors.append('no-fallback admission not evidenced')
    runtimes = load('task-1.50-' + base + '-runtimes.json')
    result = dict(passed=not errors, errors=errors, foreign_entries=len(before),
                  foreign_equal=before == after, disclosure_count=disclosure,
                  runtimes=[r['path'] for r in runtimes['runtimes']],
                  cli_no_fallback=cli.get('cli-no-fallback'),
                  replay=True, native_reexecutions=0)
    write(E / ('task-1.50-' + base + '-nfr-results.json'), result)
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
