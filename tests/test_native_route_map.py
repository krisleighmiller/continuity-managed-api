"""Row 1.02 source-mapping checks. These do not claim behavioral confinement."""
import copy
import importlib.util
import json
from pathlib import Path
from functools import lru_cache

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('native_route_map', ROOT / 'phase1/native_route_map.py')
route_map = importlib.util.module_from_spec(spec)
spec.loader.exec_module(route_map)


# The checkout is immutable during these source-map unit checks. Reuse one real
# discovery/symbol parse, not thirteen identical full source scans under QEMU.
# Synthetic source-drift tests below still use the uncached discover() directly.
@pytest.fixture(scope='module')
def source_snapshot():
    return route_map.discover(ROOT), lru_cache(maxsize=None)(route_map._symbols)


@pytest.fixture
def mapped(monkeypatch, source_snapshot):
    discovered, symbols = source_snapshot
    original = route_map.discover
    monkeypatch.setattr(route_map, 'discover', lambda root: discovered if root == ROOT else original(root))
    monkeypatch.setattr(route_map, '_symbols', symbols)
    return json.loads((ROOT / 'phase1/native-route-map.json').read_text())


def test_native_route_map_covers_current_sources(mapped):
    result = route_map.validate(ROOT, mapped)
    assert result['mapping_complete'], result['errors']
    assert result['behavioral_confinement_accepted'] is False


def test_missing_tool_route_is_not_a_complete_map(mapped):
    row = next(r for r in mapped['routes'] if 'tools/file_tools.py' in r['tool_modules'])
    row['tool_modules'].remove('tools/file_tools.py')
    assert any('tool-module mapping differs' in e for e in route_map.validate(ROOT, mapped)['errors'])


def test_changed_registration_needs_explicit_mapping(mapped):
    mapped['inventory']['tool_modules']['tools/file_tools.py']['registrations'].pop()
    assert any('changed tool_modules' in e for e in route_map.validate(ROOT, mapped)['errors'])


def test_missing_previous_inventory_route_fails(mapped):
    mapped['previous_inventory_routes'].pop('external-ACP')
    assert 'previous route inventory not fully reconciled' in route_map.validate(ROOT, mapped)['errors']


def test_broken_enforcement_anchor_fails(mapped):
    mapped['boundaries']['process-view']['anchors'].append('hermes_cli/confinement.py::does_not_exist')
    assert any('missing source anchor' in e for e in route_map.validate(ROOT, mapped)['errors'])


def test_no_unknown_or_empty_boundary_is_accepted(mapped):
    mapped['routes'][0]['boundaries'] = ['imaginary-jail']
    assert any('unknown boundary' in e for e in route_map.validate(ROOT, mapped)['errors'])
    mapped['routes'][0]['boundaries'] = []
    assert any('no boundary' in e for e in route_map.validate(ROOT, mapped)['errors'])


def test_console_entrypoint_and_cli_parser_drift_fail(mapped):
    mapped['console_script_routes'].pop('hermes-acp')
    mapped['inventory']['cli_parsers'].pop(next(iter(mapped['inventory']['cli_parsers'])))
    errors = route_map.validate(ROOT, mapped)['errors']
    assert 'console script route coverage differs' in errors
    assert any('cli_parsers' in e for e in errors)


def test_duplicate_mapping_is_rejected(mapped):
    mapped['routes'].append(copy.deepcopy(mapped['routes'][0]))
    assert 'duplicate route IDs' in route_map.validate(ROOT, mapped)['errors']


def test_non_tool_entrypoint_cannot_be_silently_dropped(mapped):
    mapped['routes'] = [r for r in mapped['routes'] if r['id'] != 'configured-shell-hooks']
    assert any('missing reviewed non-tool routes' in e for e in route_map.validate(ROOT, mapped)['errors'])


def test_changed_enforcement_source_identity_invalidates_mapping(mapped):
    file = 'hermes_cli/confinement.py'
    mapped['boundary_source_sha256'][file] = '0' * 64
    assert f'changed boundary source: {file}' in route_map.validate(ROOT, mapped)['errors']


def _tree(tmp_path):
    (tmp_path / 'tools').mkdir()
    (tmp_path / 'hermes_cli/subcommands').mkdir(parents=True)
    (tmp_path / 'pyproject.toml').write_text('[project.scripts]\nhermes = "hermes_cli.main:main"\n')
    return tmp_path


def test_discovery_catches_new_conditional_and_package_tools(tmp_path):
    root = _tree(tmp_path)
    (root / 'tools/new_tool.py').write_text('if enabled:\n registry.register(name="new", handler=do_it)\n')
    (root / 'tools/bridge').mkdir()
    (root / 'tools/bridge/__init__.py').write_text('')
    (root / 'tools/bridge/tool.py').write_text('registry.register(name="bridge", handler=do_it)\n')
    result = route_map.discover(root)
    assert set(result['tool_modules']) == {'tools/new_tool.py', 'tools/bridge/tool.py'}


def test_table_driven_name_addition_changes_inventory(tmp_path):
    root = _tree(tmp_path)
    p = root / 'tools/table.py'
    p.write_text('_TOOLS = [("a", handler)]\nfor name, h in _TOOLS:\n registry.register(name=name, handler=h)\n')
    before = route_map.discover(root)
    p.write_text(p.read_text().replace('[("a", handler)]', '[("a", handler), ("b", handler)]'))
    after = route_map.discover(root)
    assert before['tool_modules'] != after['tool_modules']
