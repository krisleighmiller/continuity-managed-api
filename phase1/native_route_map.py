"""Source coverage check for Phase 1 row 1.02, not a confinement test.

Only parse source. Never import a tool, load profile configuration, or launch a model.
New registrations, CLI parsers, console scripts and broken source anchors fail closed
until their mapping is explicitly reviewed. Dynamic plugin/MCP tools use the separately
mapped registration/dispatch seams rather than a frozen runtime tool-name list.
"""
from __future__ import annotations

import ast
import json
import hashlib
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / 'phase1/native-route-map.json'
# Reviewed non-tool roots are an explicit coverage contract, not inferred from
# model-visible tools. Removing one must not silently make the check greener.
REQUIRED_NON_TOOL_ROUTES = {
    'native-profile-admission', 'trusted-profile-creation', 'unadmitted-direct-helper',
    'host-gateway-cron-watchers', 'context-and-inline-shell', 'plugins-dynamic-dispatch',
    'mcp-local-and-remote', 'session-persistence-and-results', 'attachments-ingress-egress',
    'external-acp', 'kernel-handles-and-services', 'tool-dispatch-branches',
    'host-explicit-profile-selectors', 'operator-administration',
    'remote-backends-and-code-rpc', 'plugin-host-and-provider-proxies',
    'configured-shell-hooks', 'browser-branch-topology', 'desktop-external-emitter',
    'media-source-translation', 'memory-provider-lifecycle', 'module-worker-entrypoints',
}


def _register(node):
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == 'registry' and node.func.attr == 'register')


def discover(root: Path) -> dict:
    """Mirror native discovery's candidate layout without importing its modules.

    Keep ALL register calls in discovered modules (including dynamic function calls)
    and the enclosing top-level statements, so table-driven additions are detected.
    """
    tools = {}
    candidates = sorted(set((root / 'tools').glob('*.py')) |
                        set((root / 'tools').glob('*/tool.py')))
    for path in candidates:
        if path.name in {'__init__.py', 'registry.py', 'mcp_tool.py'}:
            continue
        if path.parent != root / 'tools' and not (path.parent / '__init__.py').exists():
            continue
        tree = ast.parse(path.read_text(encoding='utf-8-sig'))
        calls = [n for n in ast.walk(tree) if _register(n)]
        if not calls:
            continue
        # Deliberately broader than current native discovery: include conditional
        # registrations too, rather than silently treating them as unavailable.
        registrations = [ast.unparse(n) for n in sorted(calls, key=lambda n: n.lineno)]
        # All module-level registration tables and loops are pinned structurally.
        loops = [n for n in tree.body if isinstance(n, ast.For)
                 and any(_register(c) for c in ast.walk(n))]
        table_names = {n.iter.id for n in loops if isinstance(n.iter, ast.Name)}
        tables = [ast.unparse(n) for n in loops]
        tables.extend(ast.unparse(n) for n in tree.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id in table_names for t in n.targets))
        tools[path.relative_to(root).as_posix()] = {
            'registrations': registrations,
            'registration_tables_sha256': hashlib.sha256('\n'.join(tables).encode()).hexdigest()}
    cli = {}
    for path in sorted((root / 'hermes_cli/subcommands').glob('*.py')):
        funcs = [n.name for n in ast.parse(path.read_text()).body
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and n.name.startswith('build_') and n.name.endswith('_parser')]
        if funcs:
            cli[path.relative_to(root).as_posix()] = funcs
    scripts = tomllib.loads((root / 'pyproject.toml').read_text())['project']['scripts']
    return {'tool_modules': tools, 'cli_parsers': cli, 'console_scripts': scripts}


def _symbols(path: Path) -> set[str]:
    result = set()
    def walk(nodes, prefix=''):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = prefix + node.name
                result.add(name)
                walk(node.body, name + '.')
    walk(ast.parse(path.read_text()).body)
    return result


def validate(root: Path = ROOT, data: dict | None = None) -> dict:
    data = json.loads((root / 'phase1/native-route-map.json').read_text()) if data is None else data
    errors = []
    actual = discover(root)
    if data.get('inventory') != actual:
        for category, found in actual.items():
            saved = data.get('inventory', {}).get(category, {})
            for key in sorted(set(found) | set(saved)):
                if saved.get(key) != found.get(key):
                    errors.append(f'unmapped or changed {category}: {key}')
    boundaries = data.get('boundaries', {})
    routes = data.get('routes', [])
    ids = [r['id'] for r in routes]
    if len(ids) != len(set(ids)):
        errors.append('duplicate route IDs')
    if REQUIRED_NON_TOOL_ROUTES - set(ids):
        errors.append('missing reviewed non-tool routes: ' + repr(sorted(REQUIRED_NON_TOOL_ROUTES - set(ids))))
    boundary_files = {ref.split('::', 1)[0] for b in boundaries.values() for ref in b['anchors']}
    recorded_files = data.get('boundary_source_sha256', {})
    if set(recorded_files) != boundary_files:
        errors.append('boundary source identity coverage differs')
    for file in sorted(boundary_files):
        path = root / file
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != recorded_files.get(file):
            errors.append(f'changed boundary source: {file}')
    symbol_cache = {}
    def anchor(ref):
        file, symbol = ref.split('::', 1)
        if file not in symbol_cache:
            symbol_cache[file] = _symbols(root / file) if (root / file).is_file() else set()
        if symbol not in symbol_cache[file]:
            errors.append(f'missing source anchor: {ref}')
    for boundary in boundaries.values():
        for ref in boundary['anchors']:
            anchor(ref)
    mapped = {}
    for row in routes:
        if row.get('disposition') not in {'enforced', 'refused', 'trusted-control-plane'}:
            errors.append(f'invalid disposition: {row["id"]}')
        if not row.get('filesystem_effects') or not row.get('reason') or not row.get('qualification'):
            errors.append(f'incomplete mapping: {row["id"]}')
        for boundary in row.get('boundaries', []):
            if boundary not in boundaries:
                errors.append(f'unknown boundary: {row["id"]}: {boundary}')
        if not row.get('boundaries'):
            errors.append(f'no boundary: {row["id"]}')
        for ref in row.get('anchors', []):
            anchor(ref)
        for file in row.get('tool_modules', []):
            if file in mapped:
                errors.append(f'duplicate tool mapping: {file}')
            mapped[file] = row['id']
    if set(mapped) != set(actual['tool_modules']):
        errors.append('tool-module mapping differs from discovered entry points: ' +
                      repr(sorted(set(mapped) ^ set(actual['tool_modules']))))
    if set(data.get('console_script_routes', {})) != set(actual['console_scripts']):
        errors.append('console script route coverage differs')
    for route in data.get('console_script_routes', {}).values():
        if route not in ids:
            errors.append(f'unknown console route: {route}')
    old = json.loads((root / 'phase1/evidence/step2-actual-route-inventory.json').read_text())
    if set(data.get('previous_inventory_routes', {})) != {r['route'] for r in old['routes']}:
        errors.append('previous route inventory not fully reconciled')
    for route in data.get('previous_inventory_routes', {}).values():
        if route not in ids:
            errors.append(f'unknown reconciled route: {route}')
    return {'task': '1.02', 'mapping_complete': not errors,
            'behavioral_confinement_accepted': False, 'errors': errors,
            'route_count': len(routes), 'tool_module_count': len(actual['tool_modules']),
            'cli_parser_module_count': len(actual['cli_parsers']),
            'console_script_count': len(actual['console_scripts'])}


if __name__ == '__main__':
    result = validate()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['mapping_complete'] else 1)
