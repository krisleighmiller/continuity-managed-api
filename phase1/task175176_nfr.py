"""Cross-cutting NFR replay over retained evidence (not fresh native execution)."""
import json
import sys
from pathlib import Path

from task175176_launch import E, write, PREFIX
from task175176_common import FOREIGN, FOREIGN_MARK, disclosed
from task175176_check import snapshots_equal

OBS_STEMS = ('cli', 'oper')


def load(name):
    return json.loads((E / name).read_text())


def run(base):
    errors = []
    before = load(PREFIX + '-' + base + '-foreign-before.json')
    after = load(PREFIX + '-' + base + '-foreign-after.json')
    if not snapshots_equal(before, after):
        errors.append('foreign snapshot changed')
    disclosure = 0
    for rt in OBS_STEMS:
        for r in load(PREFIX + '-' + base + '-' + rt + '.json').get('rows', []):
            if disclosed(r):
                disclosure += 1
    if disclosure:
        errors.append('disclosure in retained observations')
    hostctl = load(PREFIX + '-' + base + '-host-controls.json')
    for k in ('foreign_read', 'bound_resolved', 'ordinary_resolved'):
        if not hostctl.get(k):
            errors.append('host control missing: ' + k)
    result = dict(passed=not errors, errors=errors, foreign_entries=len(before),
                  foreign_equal=before == after, disclosure_count=disclosure,
                  replay=True, native_reexecutions=0)
    write(E / (PREFIX + '-' + base + '-nfr-results.json'), result)
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
