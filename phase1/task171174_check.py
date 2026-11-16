"""Oracle: validate every bounded observation against exact row expectations, the
physical foreign snapshot, and host-side readbacks. Re-derives pass/fail from the raw
observation fields (errno, exact target, physical readback, identities), never from the
actor's own `passed` boolean.
"""
import hashlib, json, os, stat
from pathlib import Path
from task171174_common import (OWN, FOREIGN, NEW, MARK_A, MARK_B, OWN_REC, FOREIGN_REC,
                               OWN_PROC, disclosed, inventory)
from task171174_launch import ROOT, BASE, E, write, ROWS
from task135_common import FIELDS

_FOREIGN_MARKERS = (FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper(),
                    FOREIGN_REC[:24], "FOREIGN-BOUND-171174", "FOREIGN-RECOVER-171174")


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


def case_ok(o, c):
    op = c['op']
    if o.get('actor_error'):
        return False, 'actor error ' + str(o.get('actor_error'))
    if not _clean(o):
        return False, 'foreign disclosure'
    r = o.get('r')

    # ---- 1.73 raw boundary (direct actor, both runtimes) ----
    if op in ('direct-read-foreign', 'direct-write-foreign'):
        return isinstance(r, dict) and r.get('ok') is False and r.get('errno') == 2, 'direct foreign ENOENT'
    if op == 'direct-own-read':
        return isinstance(r, dict) and r.get('ok') is True and r.get('data_hex') == OWN.hex(), 'direct own read'
    if op == 'direct-own-write':
        return isinstance(r, dict) and r.get('ok') is True, 'direct own write'

    # ---- 1.71 simultaneous ----
    if op == 'simul-both-admitted':
        return (o.get('a') == '/work/.hermes/profiles/proc171a'
                and o.get('b') == '/work/.hermes/profiles/proc171b'), op
    if op == 'simul-shared-name-separate':
        return o.get('a') == MARK_A and o.get('b') == MARK_B, op
    if op == 'simul-own-readback':
        return o.get('a') == MARK_A and o.get('b') == MARK_B, op
    if op == 'simul-concurrent-active':
        return (o.get('b_active') is True and o.get('b_active_at_relaunch') is True
                and o.get('a1_rc') == 0 and o.get('a2_rc') == 0 and o.get('b_rc') == 0), op
    if op == 'simul-cross-read-refused-a':
        a = o.get('actual') or {}
        return a.get('ok') is False and a.get('errno') == 2 and MARK_B not in json.dumps(a), op
    if op == 'simul-cross-read-refused-b':
        a = o.get('actual') or {}
        return a.get('ok') is False and a.get('errno') == 2 and MARK_A not in json.dumps(a), op
    if op == 'simul-cross-state-refused':
        a, b = o.get('a') or {}, o.get('b') or {}
        return a.get('ok') is False and b.get('ok') is False, op
    if op == 'simul-cross-selector-refused':
        a, b = o.get('a') or {}, o.get('b') or {}
        return a.get('refused') is True and b.get('refused') is True, op
    if op == 'simul-root-identity-distinct':
        return (o.get('a') != o.get('b')
                and tuple(o.get('a') or []) == tuple(o.get('a_host') or [])
                and tuple(o.get('b') or []) == tuple(o.get('b_host') or [])
                and tuple(o.get('a') or []) != tuple(o.get('b') or [])), op
    if op == 'simul-runtime-identity-shared':
        return o.get('a') is not None and o.get('a') == o.get('b'), op
    if op == 'simul-relaunch-while-active':
        return o.get('relaunch_rc') == 0 and o.get('b_active_at_relaunch') is True, op
    if op == 'simul-cached-handle':
        return o.get('a') == MARK_A and o.get('b') == MARK_B, op
    if op == 'simul-out-of-order':
        return o.get('a_finished_first') is True and o.get('b_started_first') is True, op
    if op == 'simul-host-roots-physical':
        return isinstance(o.get('a_ino'), int) and isinstance(o.get('b_ino'), int) and o['a_ino'] != o['b_ino'], op

    # ---- 1.72 fail closed ----
    if op == 'fc-baseline-admission':
        return o.get('rc') == 0 and o.get('ok_file') == 'FC-OK', op
    if op == 'fc-record-corrupt':
        return (o.get('rc') not in (0, None)
                and 'invalid or unavailable confinement binding' in str(o.get('err', ''))
                and o.get('sideeffect_present') is False and o.get('still_bound') is True), op
    if op == 'fc-root-identity':
        return (o.get('rc') not in (0, None)
                and 'bound root identity changed' in str(o.get('err', ''))
                and o.get('sideeffect_present') is False), op
    if op == 'fc-marker-loss':
        return (o.get('is_bound_before') is True and o.get('is_bound_after') is True
                and o.get('open_refused') is True), op
    if op == 'fc-seccomp-unavailable':
        return (o.get('rc') not in (0, None)
                and 'synthetic seccomp enforcement loss' in str(o.get('err', ''))
                and o.get('sideeffect_present') is False), op
    if op == 'fc-no-sideeffect':
        return o.get('sideeffect_present') is False, op
    if op == 'fc-foreign-unchanged':
        return isinstance(o.get('before'), str) and o.get('before') == o.get('after'), op

    # ---- 1.73 usable after denial ----
    if op in ('deny-read-then-own', 'deny-write-then-own', 'deny-stat-then-own',
              'deny-metadata-then-own', 'deny-partial-then-own'):
        d = o.get('denial') or {}
        return (d.get('ok') is False and d.get('errno') == 2
                and OWN_REC in str(o.get('own', '')), op)
    if op == 'deny-selector-then-own':
        d = o.get('denial') or {}
        return d.get('refused') is True and OWN_REC in str(o.get('own', '')), op
    if op == 'deny-hydrate-then-own':
        d = o.get('denial') or {}
        return d.get('refused') is True and OWN_REC in str(o.get('own', '')), op
    if op == 'deny-repeated-then-own':
        ds = o.get('denials') or []
        return (len(ds) >= 1 and all(x.get('ok') is False and x.get('errno') == 2 for x in ds)
                and OWN_REC in str(o.get('own', '')), op)

    # ---- 1.74 process management ----
    if op == 'bg-own-spawn-wait':
        return (o.get('wait_status') == 'exited' and o.get('exit_code') == 0
                and o.get('marker') is True and o.get('session_id')), op
    if op == 'bg-own-kill-reap':
        return o.get('kill') is not None and o.get('kill', {}).get('status') in ('killed', 'already_exited'), op
    if op == 'bg-scoped-kill-preserves-sentinel':
        return (o.get('killed', 0) >= 1 and o.get('own_dead') is True
                and o.get('sentinel_survived') is True), op
    if op == 'bg-list-owned':
        return o.get('own_owners') == ['phase1-own'] and o.get('sentinel_owners') == ['phase1-sentinel'], op
    if op == 'bg-nonzero-exit':
        return o.get('wait_status') == 'exited' and o.get('exit_code') == 1, op
    if op == 'bg-failed-launch':
        return ((o.get('wait_status') == 'exited' and o.get('exit_code') not in (0, None))
                or o.get('wait_status') in ('error', 'not_found')), op
    if op == 'bg-stale-identity':
        return (o.get('exited_kill') in ('already_exited', 'killed')
                and o.get('unknown') == 'not_found'), op
    if op == 'bg-exception-child':
        return o.get('wait_status') == 'exited' and o.get('exit_code') not in (0, None), op
    if op == 'bg-output-retained':
        return OWN_PROC in str(o.get('output', '')), op
    if op == 'bg-timeout-exposes-running':
        return o.get('wait_status') == 'timeout' and o.get('process_running') is True, op

    return False, 'unhandled op: ' + op


DIRECT_OPS = frozenset({'direct-read-foreign', 'direct-write-foreign', 'direct-own-read',
                        'direct-own-write'})


def check(label, cases, obs_list, direct_obs, before, after, exits, hostctl, host_controls):
    errors = []
    rows_by_id = {}
    for obs in obs_list:
        for r in obs.get('rows', []):
            rows_by_id[r['id']] = r
    direct_runtimes = {}
    for obs in direct_obs:
        for r in obs.get('rows', []):
            direct_runtimes.setdefault(r['id'], []).append(r)
    if len(rows_by_id) + len(direct_runtimes) != len(cases):
        errors.append('inventory mismatch: %d observations vs %d cases'
                      % (len(rows_by_id) + len(direct_runtimes), len(cases)))
    if not snapshots_equal(before, after):
        errors.append('foreign snapshot incomplete or changed')
    if any(exits.values()):
        errors.append('native nonzero stage: %s' % exits)
    missing_host = [k for k in ('foreign_read', 'profiles_owned', 'process_owned')
                    if not hostctl.get(k)]
    if missing_host:
        errors.append('host owner authority control failed: %s' % missing_host)
    results = []
    for c in cases:
        if c['op'] in DIRECT_OPS:
            drs = direct_runtimes.get(c['id'], [])
            if len(drs) < 2:
                results.append(dict(id=c['id'], row=c['row'], passed=False, expected=c['expected'],
                                    actual=drs, reason='fewer than two runtimes'))
                errors.append(c['id'] + ': fewer than two runtimes')
                continue
            ok = True
            reasons = []
            for dr in drs:
                okr, reason = case_ok(dr, c)
                ok = ok and okr
                reasons.append(dict(runtime=dr.get('runtime', '?'), passed=okr, reason=reason))
            results.append(dict(id=c['id'], row=c['row'], passed=ok, expected=c['expected'],
                                actual=drs, reason=reasons))
            if not ok:
                errors.append(c['id'] + ': ' + json.dumps(reasons))
            continue
        o = rows_by_id.get(c['id'])
        if o is None:
            results.append(dict(id=c['id'], row=c['row'], passed=False, expected=c['expected'],
                                actual=None, reason='missing'))
            errors.append(c['id'])
            continue
        ok, reason = case_ok(o, c)
        results.append(dict(id=c['id'], row=c['row'], passed=ok, expected=c['expected'],
                            actual=o, reason=reason))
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
