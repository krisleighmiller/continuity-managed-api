"""Bound-target refusal at otherwise host-side native profile selectors.

Execute the exact selected function ASTs to avoid starting/importing the desktop
server (aiohttp is not installed in the offline VM). Dependencies for profile
lookup and confinement are real; only unrelated presentation/session scaffolding
is supplied. This is a seam test, not HTTP/WS end-to-end qualification.
"""
import ast
from contextlib import contextmanager
from pathlib import Path

import pytest
from fastapi import HTTPException
from hermes_cli import profiles
from hermes_cli.confinement import ConfinementError

ROOT = Path(__file__).resolve().parents[1]


def function(file, name, **globals_):
    node = next(n for n in ast.parse((ROOT / file).read_text()).body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)
    node.decorator_list = []
    ns = {'Path': Path, 'HTTPException': HTTPException, **globals_}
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


def test_host_web_selector_refuses_bound_target(homes):
    resolve = function('hermes_cli/web_server_profiles.py', '_resolve_profile_dir')
    with pytest.raises(HTTPException) as error:
        resolve('sealed')
    assert error.value.status_code == 403
    assert 'native confined launcher' in str(error.value.detail)
    assert resolve('ordinary') == homes[2]


def test_host_tui_selector_refuses_before_serving_or_db(homes):
    served = set()
    resolve = function('tui_gateway/server.py', '_profile_home',
                       _canonical_profile_request=lambda name: name,
                       _hermes_home=homes[0], _served_profile_homes=served,
                       ProfileUnavailableError=FileNotFoundError)
    with pytest.raises(FileNotFoundError, match='native confined launcher'):
        resolve('sealed')
    assert not served


def test_host_tui_profile_management_selector_refuses_bound_target(homes):
    resolve = function('tui_gateway/methods_profiles.py', '_resolve_profile',
                       _err=lambda rid, code, message: {'id': rid, 'code': code, 'message': message})
    name, path, error = resolve(7, {'name': 'sealed'})
    assert name == 'sealed' and path is None
    assert error['code'] == 4064 and 'native confined launcher' in error['message']
    assert resolve(7, {'name': 'ordinary'}) == ('ordinary', homes[2], None)


def test_secret_hydration_refuses_explicit_bound_home_before_config_read(homes, monkeypatch):
    from hermes_cli import env_loader
    seen = []
    monkeypatch.setattr(env_loader, '_load_secrets_config', lambda home: seen.append(home) or {})
    with pytest.raises(ConfinementError, match='native confined launcher'):
        env_loader.hydrate_profile_secret_sources(homes[1])
    assert not seen
    env_loader.hydrate_profile_secret_sources(homes[2])
    assert seen == [homes[2]]


def test_foreign_profile_recall_refuses_host_bound_target_before_opening_db(homes):
    resolve = function('tools/session_search_tool.py', '_resolve_profile_db')
    with pytest.raises(ConfinementError, match='native confined launcher'):
        resolve('sealed')
    assert not (homes[1] / 'state.db').exists()


def test_host_cron_selector_refuses_bound_target(homes):
    resolve = function('hermes_cli/web_server_cron.py', '_cron_profile_home',
                       _cron_default_profile=lambda: 'ordinary')
    with pytest.raises(HTTPException) as error:
        resolve('sealed')
    assert error.value.status_code == 403
    assert 'native confined launcher' in str(error.value.detail)
    assert resolve('ordinary') == ('ordinary', homes[2])


def test_explicit_profile_store_open_refuses_bound_target_before_creation(homes):
    open_db = function('tui_gateway/server.py', '_open_profile_session_db')
    with pytest.raises(ConfinementError, match='native confined launcher'):
        open_db(homes[1])
    assert not (homes[1] / 'state.db').exists()
