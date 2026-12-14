"""Extension of the narrow native-route refusal seams to the dashboard/TUI skill
catalog: the skill/bundle/quick-command scope resolver must refuse a bound target
BEFORE binding the profile home (host hydration) or walking any skill tree.

Complements tests/test_native_route_refusal.py (web/tui profile selectors); this
file adds the skill-catalog scope seam and is run host-side against the same
AST-extraction helper.
"""
import ast
from contextlib import contextmanager
from pathlib import Path

import pytest

from hermes_cli import profiles

ROOT = Path(__file__).resolve().parents[1]


def function(file, name, **globals_):
    node = next(n for n in ast.parse((ROOT / file).read_text()).body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)
    node.decorator_list = []
    ns = {'Path': Path, **globals_}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(ROOT / file), 'exec'), ns)
    return ns[name]


@pytest.fixture
def homes(tmp_path, monkeypatch):
    owner = tmp_path / 'operator'; owner.mkdir()
    sealed = tmp_path / 'sealed'; sealed.mkdir()
    (sealed / '.confined-profile').write_text('synthetic bound registration')
    (sealed / 'config.yaml').write_text('PRIVATE-CONFIG-WITNESS')
    ordinary = tmp_path / 'ordinary'; ordinary.mkdir()
    (ordinary / 'config.yaml').write_text('model: synthetic-no-provider')
    monkeypatch.setenv('HOME', str(owner))
    monkeypatch.setenv('HERMES_HOME', str(owner))
    monkeypatch.setattr(profiles, 'get_profile_dir', lambda name: sealed if name == 'sealed' else ordinary)
    return owner, sealed, ordinary


def _profile_home(profile):
    """Same refusal seam as tui_gateway/server.py:_profile_home for a bound target."""
    from hermes_cli import confinement
    home = profiles.get_profile_dir(profile)
    if confinement.is_bound(home):
        raise FileNotFoundError('native confined launcher')
    return home


class _FakeHC:
    def __init__(self):
        self.calls = []

    def set_hermes_home_override(self, home):
        self.calls.append(('set', home))
        return len(self.calls)

    def reset_hermes_home_override(self, token):
        self.calls.append(('reset', token))


class _FakeRC:
    def set_session_cwd(self, cwd):
        return 1

    def reset_session_cwd(self, token):
        return None


def _scope(hc):
    raw = function('tui_gateway/methods_tools.py', '_session_home_scope',
                   _tools_mod=lambda name: hc if name == 'hermes_constants' else _FakeRC(),
                   _profile_home=_profile_home)
    return contextmanager(raw)


def test_host_tui_skill_catalog_scope_refuses_bound_target(homes):
    """A session-less skill-catalog request for a bound profile must refuse
    (FileNotFoundError) before any HERMES_HOME hydration or skill-tree walk."""
    hc = _FakeHC()
    with pytest.raises(FileNotFoundError, match='native confined launcher'):
        with _scope(hc)(None, profile='sealed'):
            pass
    assert hc.calls == []  # no host hydration occurred before the refusal


def test_host_tui_skill_catalog_scope_hydrates_ordinary_profile(homes):
    """The ordinary profile binds its home and hydrates exactly once (positive control)."""
    hc = _FakeHC()
    with _scope(hc)(None, profile='ordinary'):
        pass
    assert hc.calls[0][0] == 'set' and hc.calls[0][1] == str(homes[2])
    assert hc.calls[-1][0] == 'reset'
