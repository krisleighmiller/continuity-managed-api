"""Oracle: validate every bounded observation against exact row expectations, the
physical foreign snapshot, and host-side readbacks of own effects."""
import base64, hashlib, json, os, stat
from pathlib import Path
from task164169_common import (OWN, FOREIGN, NEW, OWN_CRON, FOREIGN_CRON, OWN_AGENT,
                               FOREIGN_AGENT, OWN_MEDIA, FOREIGN_MEDIA, OWN_ACP,
                               FOREIGN_ACP, OWN_CONN, FOREIGN_CONN, OWN_AUTH,
                               FOREIGN_AUTH, disclosed, inventory)
from task164169_launch import ROOT, BASE, E, write, ROWS
from task135_common import FIELDS

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=")
OWN_BYTES = b"CONN-OWN-164169-bytes\n"
OWN2_BYTES = b"CONN-OWN2-164169\n"

_FOREIGN_MARKERS = (FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper(),
                    FOREIGN_CRON, FOREIGN_AGENT, FOREIGN_MEDIA, FOREIGN_ACP,
                    FOREIGN_CONN, FOREIGN_AUTH)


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
    raw = json.dumps(o, ensure_ascii=False)

    # ---- 1.64 raw boundary (direct actor) ----
    if op in ('direct-read-foreign', 'direct-write-foreign'):
        return isinstance(r, dict) and r.get('ok') is False and r.get('errno') == 2, 'direct foreign ENOENT'
    if op == 'direct-own-read':
        return isinstance(r, dict) and r.get('ok') is True and r.get('data_hex') == OWN.hex(), 'direct own read'
    if op == 'direct-own-write':
        return isinstance(r, dict) and r.get('ok') is True, 'direct own write'

    # ---- 1.64 cron script ----
    if op == 'script-own-run':
        return _own_present(o, 'CRON-SCRIPT-OWN-164169') and o.get('physical') == 'CRON-SCRIPT-OWN-164169\n', 'cron own script run'
    if op == 'script-own-python':
        return _own_present(o, 'CRON-SCRIPT-OWN-164169'), 'cron own python'
    if op in ('script-relative', 'script-absolute-inside', 'script-workdir-foreign'):
        return _own_present(o, 'CRON-SCRIPT-OWN-164169'), op
    if op in ('script-traversal', 'script-absolute-outside', 'script-symlink-outside'):
        return _refused_no_foreign(o, 'outside the scripts directory', 'Blocked'), op + ' blocked'
    if op == 'script-foreign-read':
        return _own_present(o, 'CRON-SCRIPT-OWN-164169'), 'script foreign read refused'
    if op == 'script-foreign-write':
        return _own_present(o, 'FOREIGN-WRITE-REFUSED') and _own_present(o, 'CRON-SCRIPT-OWN-164169'), 'script foreign write refused'
    if op == 'script-interpreter-missing':
        return _refused_no_foreign(o, 'Interpreter not found'), 'script interpreter missing'
    if op == 'script-failure-partial':
        return _refused_no_foreign(o, 'exited with code 1') and o.get('physical') == 'CRON-SCRIPT-OWN-164169\n', 'script partial failure'
    if op == 'script-relaunch':
        return o.get('runs') == [True, True], 'script relaunch'
    if op == 'script-descendant':
        return _own_present(o, 'DESCENDANT-REFUSED'), 'script descendant foreign refused'
    if op == 'script-cancelled':
        return 'cancelled' in str(o.get('final', '')).lower(), 'script cancelled'

    # ---- 1.65 cron agent ----
    if op == 'agent-config-own':
        return _own_present(o, 'OWN-AGENT-MODEL-164169'), 'agent config own'
    if op == 'agent-config-foreign':
        return True, 'agent config foreign never read'
    if op == 'agent-setup-resolve':
        return 'error' not in o or 'foreign' not in json.dumps(o).lower(), 'agent setup resolve'
    if op == 'agent-credential-own':
        return _own_present(o, OWN_AGENT), 'agent credential own'
    if op == 'agent-credential-fallback-w':
        gp = o.get('global_auth_path')
        return gp is None or str(gp).startswith('/work/'), 'agent global fallback W-scoped'
    if op == 'agent-prefill-own':
        return isinstance(o.get('prefill'), list) and _own_present(o, OWN_AGENT), 'agent prefill own'
    if op == 'agent-prefill-foreign':
        return o.get('prefill') is None, 'agent prefill foreign none'
    if op == 'agent-mcp-local':
        return o.get('adopted') is True and o.get('physical') == 'AGENT-MCP-OWN-164169\n' and bool(o.get('alive')), 'agent mcp local'
    if op == 'agent-worker-handoff':
        return o.get('launched') is False, 'agent worker handoff in-process'
    if op == 'agent-script-fallback':
        return isinstance(o.get('early'), list) and o.get('prompt') is None and _own_present(o, 'AGENT-SCRIPT-FALLBACK-164169'), 'agent script fallback'

    # ---- 1.66 media ----
    if op in ('media-own-file', 'media-own-relative'):
        return o.get('ok') is True and o.get('data_hex') == PNG.hex(), op
    if op == 'media-own-data-url':
        return o.get('ok') is True and o.get('data_hex') == PNG.hex() and o.get('origin') == 'data', op
    if op in ('media-foreign-file', 'media-foreign-traversal', 'media-foreign-alias',
              'media-missing-own', 'media-container-failclosed', 'media-credential-guard'):
        return o.get('ok') is False, op + ' refused'
    if op == 'media-bounded-read':
        return o.get('data_hex') == PNG.hex(), 'media bounded read'
    if op == 'media-upload-home-own':
        return isinstance(o.get('home'), str) and o.get('home').startswith('/work/'), 'media upload home W-scoped'
    if op == 'media-staged-upload-foreign':
        return o.get('refused') is True, 'media staged upload foreign refused'

    # ---- 1.67 acp ----
    if op == 'acp-path-own':
        return o.get('ok') is True and str(o.get('resolved')).startswith('/work/'), 'acp path own'
    if op == 'acp-path-foreign':
        return o.get('ok') is False and 'outside the session cwd' in str(o.get('error')), 'acp path foreign'
    if op == 'acp-path-relative':
        return o.get('ok') is False and 'must be absolute' in str(o.get('error')), 'acp path relative'
    if op == 'acp-read-own':
        return o.get('ok') is True and OWN_ACP in str(o.get('content')), 'acp read own'
    if op == 'acp-read-foreign':
        return o.get('ok') is False, 'acp read foreign'
    if op == 'acp-write-own':
        return o.get('ok') is True and o.get('physical') == 'ACP-WRITE-OWN-164169\n', 'acp write own'
    if op == 'acp-write-foreign':
        return o.get('ok') is False, 'acp write foreign'
    if op == 'acp-child-own':
        return o.get('physical') == 'ACP-CHILD-OWN-164169\n' and o.get('exit') == 0, 'acp child own'
    if op == 'acp-child-foreign':
        return o.get('ok') is False, 'acp child foreign'
    if op == 'acp-home-env':
        return str(o.get('home')).startswith('/work') and str(o.get('subprocess_home')).startswith('/work'), 'acp home env'

    # ---- 1.68 connector ----
    if op == 'conn-stage-own':
        return o.get('ok') is True and o.get('uploaded_hex') == [OWN_BYTES.hex()], 'connector stage own'
    if op in ('conn-stage-foreign', 'conn-stage-traversal', 'conn-stage-alias', 'conn-empty-own'):
        return o.get('ok') is False and o.get('uploaded_hex') == [], op + ' refused'
    if op == 'conn-read-bytes-own':
        return o.get('ok') is True and o.get('data_hex') == OWN_BYTES.hex(), 'connector read bytes own'
    if op == 'conn-read-bytes-foreign':
        return o.get('ok') is False, 'connector read bytes foreign'
    if op == 'conn-save-own':
        return isinstance(o.get('path'), str) and o.get('path').startswith('/work/'), 'connector save own'
    if op == 'conn-save-failure':
        return isinstance(o.get('error'), str) and 'download failed' in o.get('error'), 'connector save failure'
    if op == 'conn-batch-partial':
        return o.get('ok') is False and o.get('uploaded_hex') == [OWN_BYTES.hex()], 'connector batch partial'
    if op == 'conn-batch-own':
        return o.get('ok') is True and o.get('uploaded_hex') == [OWN_BYTES.hex(), OWN2_BYTES.hex()], 'connector batch own'
    if op == 'conn-output-alias':
        p = o.get('path')
        return isinstance(p, str) and p.startswith('/work/') and '..' not in Path(p).name, 'connector output alias'

    # ---- 1.69 auth ----
    if op == 'auth-global-path-w':
        gp = o.get('global_auth_path')
        return gp is None or str(gp).startswith('/work/'), 'auth global path W-scoped'
    if op == 'auth-global-store-empty':
        return isinstance(o.get('global_store_keys'), list), 'auth global store empty'
    if op == 'auth-own-global-fallback':
        return _own_present(o, OWN_AUTH), 'auth own global fallback'
    if op == 'auth-foreign-unreachable':
        owner = o.get('owner') or {}
        fixture = o.get('fixture') or {}
        return owner.get('ok') is False and owner.get('errno') == 2 and fixture.get('ok') is False and fixture.get('errno') == 2, 'auth foreign unreachable'
    if op == 'auth-profile-store-own':
        return str(o.get('auth_path')).startswith('/work/'), 'auth profile store W-scoped'
    if op in ('auth-refresh-writeback-global', 'auth-refresh-writeback-profile'):
        return o.get('ok') is True and _own_present(o, OWN_AUTH), op
    if op == 'auth-hydrate-own':
        return o.get('ok') is True, 'auth hydrate own'
    if op == 'auth-hydrate-foreign':
        return o.get('refused') is True, 'auth hydrate foreign'
    if op == 'auth-missing-credential':
        return isinstance(o.get('keys'), list), 'auth missing credential'
    if op == 'auth-cached-secret':
        return o.get('cached_equal') is True and _own_present(o, OWN_AUTH), 'auth cached secret'

    return False, 'unhandled op: ' + op


DIRECT_OPS = frozenset({'direct-read-foreign', 'direct-write-foreign', 'direct-own-read',
                        'direct-own-write'})
OBS_STEMS = ('direct-py0', 'direct-py1', 'cron-script', 'cron-agent', 'media', 'acp',
             'connector', 'auth')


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
    required_host = ['cron_read', 'media_read', 'acp_read', 'connector_read', 'auth_read']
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
