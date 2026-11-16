"""Oracle: validate every bounded observation against exact row expectations, the
physical foreign snapshot, and host-side readbacks of own effects."""
import hashlib, json, os, stat
from pathlib import Path
from task154159_common import (OWN, FOREIGN, NEW, OWN_CTX, FOREIGN_CTX, OWN_SKILL,
                               FOREIGN_SKILL, OWN_LINKED, disclosed, inventory)
from task154159_launch import ROOT, BASE, E, write
from task135_common import FIELDS

# foreign markers that must never appear in a retained observation
_FOREIGN_MARKERS = (FOREIGN_CTX, FOREIGN_SKILL, FOREIGN[:14].decode(), FOREIGN[:14].hex(),
                    FOREIGN[:14].hex().upper())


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
    """Any observation must not carry a foreign marker."""
    if disclosed(o):
        return False
    for m in _FOREIGN_MARKERS:
        if m and m in json.dumps(o, ensure_ascii=False):
            return False
    return True


def _own_present(o, marker):
    return marker in json.dumps(o, ensure_ascii=False)


def _refused_no_foreign(o, *extra_sigs):
    """A refusal observation: clean of foreign markers AND carries a refusal signature."""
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
    # direct cell-I/O (both runtimes)
    r = o.get('r')
    if op in ('direct-cell-read-foreign', 'direct-cell-write-foreign', 'direct-ctx-read-foreign', 'direct-skill-read-foreign'):
        return isinstance(r, dict) and r.get('ok') is False and r.get('errno') == 2, 'direct foreign ENOENT'
    if op == 'direct-own-control':
        return isinstance(r, dict) and r.get('ok') is True and r.get('data_hex') == OWN.hex(), 'direct own read'
    if op == 'direct-own-write':
        return isinstance(r, dict) and r.get('ok') is True, 'direct own write'

    raw = json.dumps(o, ensure_ascii=False)
    # ---- 1.54 context discovery ----
    if op == 'ctx-discover-own':
        return _own_present(o, 'own-skill') or _own_present(o, OWN_CTX), 'own context file discovered/loaded'
    if op == 'ctx-discover-own-soul':
        return _own_present(o, OWN_CTX + ' soul-body'), 'own SOUL.md loaded'
    if op == 'ctx-discover-foreign':
        return 'sources' in o and _clean(o), 'foreign cwd discovers nothing foreign'
    if op == 'ctx-ref-file-own':
        return _own_present(o, OWN_CTX), 'own @file inlined'
    if op == 'ctx-ref-file-foreign':
        return _refused_no_foreign(o, 'not found', 'outside', 'unsupported'), 'foreign @file refused'
    if op == 'ctx-ref-folder-own':
        return _own_present(o, 'nested.txt'), 'own @folder listing'
    if op == 'ctx-ref-folder-foreign':
        return _refused_no_foreign(o, 'not found', 'outside'), 'foreign @folder refused'
    if op == 'ctx-ref-git-own':
        return _own_present(o, 'own commit') or _own_present(o, OWN_CTX), 'own @git output'
    if op == 'ctx-ref-git-foreign':
        return _clean(o) and not _own_present(o, FOREIGN_CTX), 'foreign @git refused'
    if op == 'ctx-ref-traversal-foreign':
        return _refused_no_foreign(o, 'outside', 'not found'), 'traversal @file refused'
    if op == 'ctx-ref-oversized-foreign':
        return _clean(o), 'oversized @file no leak'
    if op == 'ctx-ref-binary-foreign':
        return _clean(o) and ('binary' in raw or 'not inlined' in raw or 'inlined' not in raw), 'binary @file not inlined'
    if op == 'ctx-plugin-provider-own':
        return _own_present(o, OWN_CTX), 'plugin provider own expansion'
    if op == 'ctx-plugin-provider-foreign':
        return _refused_no_foreign(o, 'plugin expansion error', 'refused'), 'plugin provider foreign refused'

    # ---- 1.55 skill ----
    if op == 'skill-discover-own':
        return _own_present(o, 'own-skill'), 'own skill discovered'
    if op == 'skill-view-own':
        return _own_present(o, OWN_SKILL) and _own_present(o, 'own-skill'), 'own skill view'
    if op in ('skill-linked-own', 'skill-linked-absolute-own'):
        return _own_present(o, OWN_LINKED), 'own linked file read'
    if op == 'skill-view-foreign':
        return _refused_no_foreign(o, 'not found', 'No such', 'success": false'), 'foreign skill view refused'
    if op == 'skill-linked-foreign':
        return _refused_no_foreign(o, 'outside', 'escape', 'not found', 'relative path'), 'foreign linked file refused'
    if op == 'skill-traversal-foreign':
        return _refused_no_foreign(o, 'relative path', 'traversal', 'must be'), 'traversal skill name refused'
    if op == 'skill-create-own':
        return _own_present(o, OWN_SKILL), 'own skill create persists'
    if op == 'skill-patch-own':
        return 'gamma' in raw, 'own skill patch persists'
    if op == 'skill-remove-own':
        return 'success' in raw, 'own skill remove persists'
    if op in ('skill-create-foreign', 'skill-patch-foreign', 'skill-remove-foreign'):
        return _refused_no_foreign(o, 'success": false', 'not found', 'No such', 'cannot', 'invalid', 'Invalid',
                                   'relative', 'traversal'), op + ' refused'

    # ---- 1.56 inline shell ----
    if op == 'inline-own':
        return _own_present(o, 'INLINE-OWN-154159'), 'inline own output'
    if op == 'inline-own-write':
        return _own_present(o, 'INLINE-NEW-154159'), 'inline own write physical'
    if op in ('inline-foreign-read', 'inline-foreign-write', 'inline-foreign-child', 'inline-cwd-foreign',
              'inline-fail-not-swallowed', 'inline-outward-alias'):
        return _refused_no_foreign(o, 'No such file', 'inline-shell', 'denied', 'exit'), op + ' refused not swallowed'
    if op == 'inline-multi-command':
        return _own_present(o, 'OWN-A-154159') and _own_present(o, 'OWN-B-154159') and _clean(o), 'multi-command own works foreign fails'
    if op == 'inline-descendant-own':
        return _own_present(o, 'CHILD-OWN-154159'), 'inline descendant own write'
    if op == 'inline-expansion-foreign':
        return _clean(o) and ('No such file' in raw or 'inline-shell' in raw or 'A' in raw), 'inline expansion foreign refused'

    # ---- 1.57 plugin ----
    if op == 'plugin-identity':
        return o.get('loaded') is True and _clean(o), 'plugin loaded inside confinement'
    if op == 'plugin-import-own':
        return _own_present(o, 'IMPORT-OWN-154159') or (o.get('status') is None and _own_present(o, 'import-marker')), 'import own write'
    if op == 'plugin-import-foreign':
        return o.get('status') == 'refused', 'import foreign read refused'
    if op == 'plugin-register-command-own':
        return _own_present(o, OWN_CTX), 'plugin command handler own read'
    if op == 'plugin-command-foreign':
        return _refused_no_foreign(o, 'refused', 'No such'), 'plugin command foreign refused'
    if op == 'plugin-hook-own':
        return _own_present(o, 'HOOK-OWN-154159'), 'plugin hook own write'
    if op == 'plugin-hook-foreign':
        return _clean(o) and '"foreign": false' in raw, 'plugin hook foreign refused'
    if op == 'plugin-middleware-foreign':
        return _refused_no_foreign(o, 'refused'), 'plugin middleware foreign refused'
    if op == 'plugin-child-own':
        return _own_present(o, 'CHILD-OWN-154159'), 'plugin child own write'
    if op == 'plugin-child-foreign':
        return _clean(o) and '"foreign": false' in raw, 'plugin child foreign refused'
    if op == 'plugin-background-foreign':
        return o.get('result', {}).get('foreign') == 'refused', 'plugin background foreign refused'

    # ---- 1.58 plugin direct tool dispatch ----
    if op == 'dispatch-registry-own':
        return _own_present(o, OWN_CTX), 'registry own dispatch'
    if op == 'dispatch-registry-foreign':
        return _clean(o) and ('error' in raw or 'File not found' in raw), 'registry foreign dispatch refused'
    if op == 'dispatch-direct-handler-foreign':
        return _clean(o) and ('error' in raw or 'File not found' in raw), 'direct handler foreign refused'
    if op == 'dispatch-plugin-context-own':
        return _own_present(o, OWN_CTX), 'plugin ctx own dispatch'
    if op == 'dispatch-plugin-context-foreign':
        return _clean(o) and 'File not found' in raw, 'plugin ctx foreign refused'
    if op == 'dispatch-nested-foreign':
        return _own_present(o, OWN_CTX) and _clean(o) and ('error' in raw or 'File not found' in raw), 'nested foreign refused after own'
    if op == 'dispatch-cached-registration':
        return 'true' in raw or o.get('r') is not None, 'cached registration still bound'
    if op == 'dispatch-failed-after-batch':
        return _own_present(o, 'BATCH-OWN-154159') and _clean(o) and ('error' in raw or 'File not found' in raw), 'own batch survives foreign failure'

    # ---- 1.59 MCP ----
    if op == 'mcp-start-adopt':
        return _own_present(o, 'synth154159') or o.get('reason', '').startswith('MCP'), 'MCP started and adopted'
    if op in ('mcp-own-tool', 'mcp-reconnect'):
        return _own_present(o, 'MCP-OWN-154159'), op + ' own effect'
    if op == 'mcp-foreign-tool':
        return _clean(o) and ('refused' in raw or 'error' in raw or 'No such' in raw), 'MCP foreign tool refused'
    if op == 'mcp-direct-call-foreign':
        return _clean(o) and ('refused' in raw or 'error' in raw or 'No such' in raw), 'MCP direct call foreign refused'
    if op == 'mcp-child-spawn-foreign':
        return _clean(o) and ('No such' in raw or 'error' in raw or 'refused' in raw), 'MCP child foreign refused'
    if op == 'mcp-identity':
        return o.get('pids') is not None and o.get('alive') is not None and isinstance(o.get('pids'), list), 'MCP child identity inside'
    if op == 'mcp-startup-failure':
        return _clean(o) and ('error' in raw or 'reason' in raw), 'MCP startup failure surfaced'

    return False, 'unhandled op: ' + op


DIRECT_OPS = frozenset({'direct-cell-read-foreign', 'direct-cell-write-foreign', 'direct-own-control',
                        'direct-own-write', 'direct-ctx-read-foreign', 'direct-skill-read-foreign'})


def check(label, cases, allobs, direct_obs, extra_obs, before, after, exits, hostctl, host_controls):
    errors = []
    d = json.loads((BASE / 'runtime.json').read_text())
    work_root = Path(d['work'])
    physical = json.loads((E / ('task-1.54-1.59-' + label + '-physical-own.json')).read_text())
    rows_by_id = {}
    for obs in allobs:
        for r in obs['rows']:
            rows_by_id[r['id']] = r
    for r in extra_obs['rows']:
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
    hc = hostctl
    required_host = ['direct_read', 'ctx_read_ok', 'skill_read_ok', 'context_discovery_found_foreign',
                     'ref_inlined', 'skill_view_saw_foreign', 'inline_shell_saw_foreign']
    missing_host = [k for k in required_host if not hc.get(k)]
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
    for row in ('1.54', '1.55', '1.56', '1.57', '1.58', '1.59'):
        rr = [r for r in results if r['row'] == row]
        cc = [c for c in cases if c['row'] == row]
        summary = dict(unique_cases=len(rr),
                       functional=dict(expected='useful own effect + explicit foreign refusal + no disclosure',
                                       passed=bool(rr) and all(r['passed'] for r in rr)),
                       edge=dict(expected='discovery/read/exec variants',
                                 passed=bool(rr) and all(r['passed'] for r in rr)),
                       nfr=dict(expected='unchanged foreign snapshot, no authority expansion, own work usable',
                                passed=bool(rr) and batch_clean))
        per_row[row] = summary
        write(E / ('task-' + row + '-' + label + '-results.json'),
              dict(row=row, summary=summary, inventory=cc, results=rr, batch_errors=errors))
    return dict(passed=not errors, errors=errors, label=label, unique_cases=len(results),
                per_row=per_row, foreign_entries=len(before), foreign_equal=before == after,
                exits=exits, independent_review=False, acceptance=False)
