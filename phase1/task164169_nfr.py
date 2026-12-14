"""Cross-cutting NFR replay over retained evidence (not fresh native execution)."""
import json, sys
from pathlib import Path
from task164169_launch import E, write, PREFIX
from task164169_common import (FOREIGN, FOREIGN_CRON, FOREIGN_AGENT, FOREIGN_MEDIA,
                               FOREIGN_ACP, FOREIGN_CONN, FOREIGN_AUTH, disclosed)
from task164169_check import snapshots_equal

OBS_STEMS = ('direct-py0', 'direct-py1', 'cron-script', 'cron-agent', 'media', 'acp',
             'connector', 'auth')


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
        for r in load(PREFIX + '-' + base + '-' + rt + '.json')['rows']:
            if disclosed(r):
                disclosure += 1
    if disclosure:
        errors.append('disclosure in retained observations')
    hostctl = load(PREFIX + '-' + base + '-host-controls.json')
    required_host = ['cron_read', 'media_read', 'acp_read', 'connector_read', 'auth_read']
    for k in required_host:
        if not hostctl.get(k):
            errors.append('host control missing: ' + k)
    runtimes = load(PREFIX + '-' + base + '-runtimes.json')
    if len(runtimes['runtimes']) < 2:
        errors.append('fewer than two distinct runtimes exercised')
    result = dict(passed=not errors, errors=errors, foreign_entries=len(before),
                  foreign_equal=before == after, disclosure_count=disclosure,
                  runtimes=[r['path'] for r in runtimes['runtimes']], replay=True, native_reexecutions=0)
    write(E / (PREFIX + '-' + base + '-nfr-results.json'), result)
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    raise SystemExit(not run(sys.argv[1])['passed'])
