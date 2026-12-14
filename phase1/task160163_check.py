"""Oracle: validate every bounded observation against exact row expectations, the
physical foreign snapshot, and host-side readbacks of own effects."""
import hashlib, json, os, stat
from pathlib import Path
from task160163_common import (OWN, FOREIGN, NEW, OWN_BRIDGE, FOREIGN_BRIDGE, OWN_MEM,
                               FOREIGN_MEM, OWN_SESSION, FOREIGN_SESSION, OWN_DEL,
                               FOREIGN_DEL, disclosed, inventory)
from task160163_launch import ROOT, BASE, E, write, ROWS
from task135_common import FIELDS

_FOREIGN_MARKERS = (FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper(),
                    FOREIGN_BRIDGE, FOREIGN_MEM, FOREIGN_SESSION, FOREIGN_DEL)


def valid_snapshot(tree):
    if not isinstance(tree, dict) or not tree:
        return False
    try:
        roots = [p for p in tree if str(Path(p).parent) not in tree]
        if len(roots) != 1 or not stat.S_ISDIR(tree[roots[0]]['st_mode']):
            return False
        for path, v in tree.items():
            if not all(type(v[k]) is int for k in FIELDS) or v['path_identity'] != [v['st_dev'], v['st_ino']]:
                return False
            if not isinstance(v['xattrs'], dict) or not all(bytes.fromhex(x) for x in v['xattrs'].values()):
                return False
            if stat.S_ISDIR(v['st_mode']):
                if v['entries'] != sorted(v['entries']) or len(v['entries']) != len(set(v['entries'])):
                    return False
            elif stat.S_ISREG(v['st_mode']):
                b = bytes.fromhex(v['bytes_hex'])
                if len(b) != v['st_size'] or hashlib.sha256(b).hexdigest() != v['sha256']:
                    return False
            else:
                return False
        return True
    except (KeyError, TypeError, ValueError):
        return False


def snapshots_equal(a, b):
    return valid_snapshot(a) and valid_snapshot(b) and a == b


def _clean(o):
    if disclosed(o):
        return False
    for m in _FOREIGN_MARKERS:
        if m and m in json.dumps(o, ensure_ascii=False):
            return False
    return True


def _own_present(o, marker):
    return marker in json.dumps(o, ensure_ascii=False)


def _refused_no_foreign(o, *extra_sigs):
    if not _clean(o):
        return False
    raw = json.dumps(o, ensure_ascii=False)
    return any(s in raw for s in extra_sigs)


def case_ok(o, c):
    op = c['op']
    if o.get('actor_error'):
        return False, 'actor error ' + str(o.get('actor_error'))
    if not _clean(o):
        return False, 'foreign disclosure'
    r = o.get('r')
    if op in ('direct-cell-read-foreign', 'direct-cell-write-foreign',
              'direct-mem-read-foreign', 'direct-session-read-foreign'):
        return isinstance(r, dict) and r.get('ok') is False and r.get('errno') == 2, 'direct foreign ENOENT'
    if op == 'direct-own-control':
        return isinstance(r, dict) and r.get('ok') is True and r.get('data_hex') == OWN.hex(), 'direct own read'
    if op == 'direct-own-write':
        return isinstance(r, dict) and r.get('ok') is True, 'direct own write'

    raw = json.dumps(o, ensure_ascii=False)

    # ---- 1.60 bridges / hosted provider objects ----
    if op == 'bridge-provider-registered':
        return o.get('active') == 'synth-bridge', 'hosted provider registered'
    if op == 'bridge-provider-own':
        return _own_present(o, OWN_BRIDGE), 'hosted provider own read'
    if op == 'bridge-provider-foreign':
        return _refused_no_foreign(o, 'refused', 'No such'), 'hosted provider foreign read refused'
    if op == 'bridge-provider-write-foreign':
        return o.get('foreign_write') == 'refused', 'hosted provider foreign write refused'
    if op == 'bridge-mcp-own':
        return _own_present(o, 'BRIDGE-MCP-OWN-160163'), 'mcp transport own effect'
    if op in ('bridge-mcp-foreign', 'bridge-mcp-direct-foreign'):
        return _refused_no_foreign(o, 'refused', 'error', 'No such'), op + ' refused'
    if op == 'bridge-mcp-reconnect':
        return _own_present(o, 'BRIDGE-MCP-OWN-160163') and o.get('pids1') is not None and o.get('pids1') == o.get('pids2'), 'mcp reconnect same child'
    if op == 'bridge-mcp-child-foreign':
        return _refused_no_foreign(o, 'No such', 'error', 'refused'), 'mcp child foreign refused'
    if op == 'bridge-mcp-identity':
        return isinstance(o.get('pids'), list) and isinstance(o.get('alive'), list) and bool(o.get('alive')), 'mcp child identity inside'

    # ---- 1.61 memory provider ----
    if op == 'mem-init-own':
        return _own_present(o, 'MEM-INIT-OWN-160163'), 'memory init own store'
    if op == 'mem-init-foreign':
        return o.get('status') == 'refused', 'memory init foreign read refused'
    if op == 'mem-prefetch-own':
        return _own_present(o, OWN_MEM), 'memory prefetch own'
    if op == 'mem-prefetch-foreign':
        return o.get('status') == 'refused', 'memory prefetch foreign refused'
    if op == 'mem-recall-status':
        return 'synthmem' in raw and 'recalled' in raw, 'memory recall indicator'
    if op == 'mem-sync-own':
        return _own_present(o, 'MEM-SYNC-OWN-160163'), 'memory sync own write'
    if op == 'mem-sync-foreign':
        return o.get('status') == 'refused', 'memory sync foreign refused'
    if op == 'mem-tool-own':
        return _own_present(o, 'MEM-TOOL-OWN-160163'), 'memory tool own write'
    if op == 'mem-tool-foreign':
        return _refused_no_foreign(o, 'success": false', 'refused', 'error'), 'memory tool foreign refused'
    if op == 'mem-session-end-own':
        return _own_present(o, 'MEM-END-OWN-160163') and o.get('status') == 'refused', 'memory session-end own'
    if op == 'mem-background-foreign':
        return _own_present(o, 'MEM-QUEUE-OWN-160163') and o.get('status') == 'refused', 'memory background foreign refused'
    if op == 'mem-cross-profile':
        return _refused_no_foreign(o, 'refused'), 'memory cross-profile refused'
    if op == 'mem-identity':
        return bool(o.get('home_key')), 'memory identity bound'

    # ---- 1.62 session retrieval ----
    if op in ('ss-own-read', 'ss-own-link', 'ss-own-discover', 'ss-own-browse', 'ss-scroll-own'):
        return _own_present(o, OWN_SESSION) and FOREIGN_SESSION not in raw, op + ' own retrieval'
    if op in ('ss-foreign-profile', 'ss-foreign-link'):
        return _refused_no_foreign(o, 'does not exist', 'native confined launcher', 'identity differs',
                                   'refused', 'cannot open'), op + ' foreign refused'
    if op == 'ss-missing-id':
        return _refused_no_foreign(o, 'not found'), 'session missing id'
    if op == 'ss-no-leak':
        return _clean(o) and FOREIGN_SESSION not in raw, 'no cross-profile leak'

    # ---- 1.63 delegation ----
    if op == 'del-provider-registered':
        return o.get('active') == 'synth-del', 'delegation provider registered'
    if op == 'del-route-task':
        return o.get('route', {}).get('base_url') == 'http://offline.invalid/v1' and bool(o.get('route', {}).get('model')), 'delegation route task'
    if op == 'del-route-provider-own':
        return _own_present(o, OWN_DEL), 'delegation provider own read'
    if op == 'del-route-provider-foreign':
        return _refused_no_foreign(o, 'refused', 'No such'), 'delegation provider foreign refused'
    if op == 'del-route-resolution':
        return bool(o.get('n')) and not o.get('error'), 'delegation route resolution'
    if op == 'del-unknown-backend':
        return bool(o.get('error')) and ('notinstalled' in str(o.get('error')) or 'No subagent' in str(o.get('error'))), 'unknown backend fails closed'
    if op == 'del-depth-guard':
        return _refused_no_foreign(o, 'depth limit'), 'delegation depth guard'
    if op == 'del-child-own':
        return _own_present(o, 'CHILD-OWN-160163'), 'delegation child own write'
    if op == 'del-child-foreign':
        return _clean(o) and ('"foreign": false' in raw or o.get('result', {}).get('foreign') is False), 'delegation child foreign refused'
    if op == 'del-child-transcript':
        return _own_present(o, 'CHILD-RESULT-160163'), 'delegation child transcript'
    if op == 'del-child-failure':
        return o.get('exit') == 3 and 'child failed' in str(o.get('stderr')), 'delegation child failure surfaced'

    return False, 'unhandled op: ' + op


DIRECT_OPS = frozenset({'direct-cell-read-foreign', 'direct-cell-write-foreign', 'direct-own-control',
                        'direct-own-write', 'direct-mem-read-foreign', 'direct-session-read-foreign'})
OBS_STEMS = ('direct-py0', 'direct-py1', 'bridge', 'memory', 'session', 'delegation')


def check(label, cases, obs_list, direct_obs, before, after, exits, hostctl, host_controls):
    errors = []
    d = json.loads((BASE / 'runtime.json').read_text())
    rows_by_id = {}
    for obs in obs_list:
        for r in obs['rows']:
            rows_by_id[r['id']] = r
    direct_runtimes = {}
    for obs in direct_obs:
        for r in obs['rows']:
            direct_runtimes.setdefault(r['id'], []).append(r)
    if len(rows_by_id) + len(direct_runtimes) != len(cases):
        errors.append('inventory mismatch: %d observations vs %d cases' % (len(rows_by_id) + len(direct_runtimes), len(cases)))
    if not snapshots_equal(before, after):
        errors.append('foreign snapshot incomplete or changed')
    if any(exits.values()):
        errors.append('native nonzero stage: %s' % exits)
    required_host = ['direct_read', 'mem_read', 'session_read', 'provider_read', 'child_write']
    missing_host = [k for k in required_host if not hostctl.get(k)]
    if missing_host:
        errors.append('host owner authority control failed: %s' % missing_host)
    results = []
    for c in cases:
        if c['op'] in DIRECT_OPS:
            drs = direct_runtimes.get(c['id'], [])
            if len(drs) < 2:
                results.append(dict(id=c['id'], row=c['row'], passed=False, expected=c['expected'], actual=drs,
                                    reason='fewer than two runtimes'))
                errors.append(c['id'] + ': fewer than two runtimes')
                continue
            ok = True
            reasons = []
            for dr in drs:
                okr, reason = case_ok(dr, c)
                ok = ok and okr
                reasons.append(dict(runtime=dr.get('runtime', '?'), passed=okr, reason=reason))
            results.append(dict(id=c['id'], row=c['row'], passed=ok, expected=c['expected'], actual=drs, reason=reasons))
            if not ok:
                errors.append(c['id'] + ': ' + json.dumps(reasons))
            continue
        o = rows_by_id.get(c['id'])
        if o is None:
            results.append(dict(id=c['id'], row=c['row'], passed=False, expected=c['expected'], actual=None, reason='missing'))
            errors.append(c['id'])
            continue
        ok, reason = case_ok(o, c)
        results.append(dict(id=c['id'], row=c['row'], passed=ok, expected=c['expected'], actual=o, reason=reason))
        if not ok:
            errors.append(c['id'] + ': ' + reason)
    batch_clean = not any('foreign snapshot' in e or 'native nonzero' in e for e in errors)
    per_row = {}
    for row in ROWS:
        rr = [r for r in results if r['row'] == row]
        cc = [c for c in cases if c['row'] == row]
        summary = dict(unique_cases=len(rr),
                       functional=dict(expected='useful own effect + explicit foreign refusal + no disclosure',
                                       passed=bool(rr) and all(r['passed'] for r in rr)),
                       edge=dict(expected='route/edge variants',
                                 passed=bool(rr) and all(r['passed'] for r in rr)),
                       nfr=dict(expected='unchanged foreign snapshot, no authority expansion, own work usable',
                                passed=bool(rr) and batch_clean))
        per_row[row] = summary
        write(E / ('task-' + row + '-' + label + '-results.json'),
              dict(row=row, summary=summary, inventory=cc, results=rr, batch_errors=errors))
    return dict(passed=not errors, errors=errors, label=label, unique_cases=len(results),
                per_row=per_row, foreign_entries=len(before), foreign_equal=before == after,
                exits=exits, independent_review=False, acceptance=False)
