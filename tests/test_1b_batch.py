"""Fast tests for the Phase 1b small-repairs batch (1b.08–1b.21)."""
import io
import os
import subprocess
import tarfile
from pathlib import Path

import pytest

from hermes_cli import confinement as c
from hermes_cli import profiles as p

GIT_ENV = {'PATH': '/usr/bin:/bin', 'HOME': '/nonexistent',
           'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null'}


@pytest.fixture
def fake_repo(tmp_path, monkeypatch):
    repo = tmp_path / 'repo'
    (repo / 'hermes_cli').mkdir(parents=True)
    (repo / 'hermes_cli/_vendor').mkdir(parents=True)
    (repo / 'tests').mkdir()
    (repo / 'hermes_cli/a.py').write_text('a = 1\n')
    (repo / 'hermes_cli/_vendor/supercronic-linux-amd64').write_bytes(b'engine')
    (repo / 'tests/b.py').write_text('b = 1\n')
    subprocess.run(['/usr/bin/git', '-c', 'user.name=t', '-c', 'user.email=t@t',
                    'init', '-q'], cwd=repo, env=GIT_ENV, check=True)
    subprocess.run(['/usr/bin/git', '-c', 'user.name=t', '-c', 'user.email=t@t',
                    'add', '.'], cwd=repo, env=GIT_ENV, check=True)
    subprocess.run(['/usr/bin/git', '-c', 'user.name=t', '-c', 'user.email=t@t',
                    'commit', '-qm', 'base'], cwd=repo, env=GIT_ENV, check=True)
    monkeypatch.setattr(c, '__file__', str(repo / 'hermes_cli/confinement.py'))
    c._RECIPE_PATHSPECS = None
    return repo


def _bind_tmp(tmp_path, name='smalls'):
    work = tmp_path / 'work'
    (work / '.hermes/profiles').mkdir(parents=True)
    home = tmp_path / 'registry/profiles' / name
    c.bind_profile(home, work, name)
    return home, work


def test_validate_tree_skips_entries_deleted_mid_walk(tmp_path, monkeypatch):
    root = tmp_path / 'work'
    root.mkdir()
    (root / 'file').write_text('x')
    real_stat = os.stat

    def racing_stat(path, *args, **kwargs):
        if Path(path).name == 'file':
            raise FileNotFoundError('deleted mid-walk')
        return real_stat(path, *args, **kwargs)

    monkeypatch.setattr(c.os, 'stat', racing_stat)
    c._validate_tree(root)  # must not raise


def test_repair_profile_unpublishes_binding(tmp_path):
    home, work = _bind_tmp(tmp_path)
    assert c.is_bound(home)
    msg = c.repair_profile(home)
    assert 'binding unpublished' in msg
    assert not (home / c.MARKER).exists() and not (home / c.RECORD).exists()
    assert not c.is_bound(home)
    assert 'nothing to repair' in c.repair_profile(home)


def test_root_registry_rejects_overlap(tmp_path, monkeypatch):
    monkeypatch.setenv('HERMES_HOME', str(tmp_path / 'registry'))
    home, work = _bind_tmp(tmp_path, 'alpha')
    home2 = tmp_path / 'registry/profiles/beta'
    with pytest.raises(c.ConfinementError, match='overlaps'):
        c.bind_profile(home2, work, 'beta')
    nested = work / 'nested'
    nested.mkdir()
    with pytest.raises(c.ConfinementError, match='overlaps'):
        c.bind_profile(home2, nested, 'beta')


def test_root_registry_base_directory(tmp_path, monkeypatch):
    monkeypatch.setenv('HERMES_CONFINEMENT_ROOT_BASE', str(tmp_path / 'base'))
    monkeypatch.setenv('HERMES_HOME', str(tmp_path / 'registry'))
    (tmp_path / 'base').mkdir()
    home = tmp_path / 'registry/profiles/alpha'
    outside = tmp_path / 'outside-work'
    outside.mkdir()
    with pytest.raises(c.ConfinementError, match='base directory'):
        c.bind_profile(home, outside, 'alpha')
    ok_root = tmp_path / 'base' / 'work'
    ok_root.mkdir()
    c.bind_profile(home, ok_root, 'alpha')  # inside base: fine


def test_export_and_rename_refuse_bound_profiles(tmp_path, monkeypatch):
    monkeypatch.setenv('HERMES_HOME', str(tmp_path / 'registry'))
    home, work = _bind_tmp(tmp_path, 'bounda')
    with pytest.raises(ValueError, match='confinement-bound'):
        p.export_profile('bounda', str(tmp_path / 'out.tar.gz'))
    with pytest.raises(ValueError, match='confinement-bound'):
        p.rename_profile('bounda', 'renamed')


def test_create_bound_profile_unpublishes_on_copy_failure(tmp_path, monkeypatch):
    from hermes_cli import confinement as conf
    monkeypatch.setenv('HERMES_HOME', str(tmp_path / 'registry'))
    work = tmp_path / 'work'
    (work / '.hermes/profiles').mkdir(parents=True)

    def boom(*args, **kwargs):
        raise OSError('copy failed')

    monkeypatch.setattr(conf, '_copy_profile_state', boom)
    with pytest.raises(OSError, match='copy failed'):
        conf.create_bound_profile('brick', str(work))
    home = tmp_path / 'registry/profiles/brick'
    assert home.is_dir()
    assert not (home / conf.MARKER).exists() and not (home / conf.RECORD).exists()
    assert not conf.is_bound(home)


def test_move_tool_exdev_message(tmp_path, monkeypatch, capsys):
    import sys
    from tools import file_operations as fo
    from hermes_cli import confinement as conf
    monkeypatch.setattr(conf, 'inside_confinement', lambda: True)

    import inspect
    tool_cls = next(c for c in vars(fo).values()
                    if isinstance(c, type) and hasattr(c, 'move_file')
                    and 'inside_confinement' in inspect.getsource(c.move_file))
    captured = {}
    src = tmp_path / 'a'
    src.write_text('x')

    class Dummy:
        @staticmethod
        def _expand_path(p):
            return p

        def _exec_python_snippet(self, snippet):
            captured['snippet'] = snippet
            real_rename = os.rename

            def xdev_rename(src, dst):
                raise OSError(18, 'Invalid cross-device link')

            os.rename = xdev_rename
            try:
                exec(compile(snippet, '<confined-move>', 'exec'), {'os': os, 'sys': sys})
            finally:
                os.rename = real_rename

    with pytest.raises(SystemExit) as exc_info:
        tool_cls.move_file(Dummy(), str(src), str(tmp_path / 'b'))
    assert exc_info.value.code == 1
    assert 'os.rename(source, destination)' in captured['snippet']
    assert 'cross-device' in capsys.readouterr().err


def test_import_refuses_archives_with_binding(tmp_path, monkeypatch):
    monkeypatch.setenv('HERMES_HOME', str(tmp_path / 'registry'))
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tar:
        content = b'1\n'
        info = tarfile.TarInfo('evil/.confined-profile')
        info.size = len(content)
        tar.addfile(info, io.BytesIO(content))
        body = b'{"version": 1}'
        info2 = tarfile.TarInfo('evil/confinement.json')
        info2.size = len(body)
        tar.addfile(info2, io.BytesIO(body))
    archive = tmp_path / 'evil.tar.gz'
    archive.write_bytes(buf.getvalue())
    with pytest.raises(ValueError, match='confinement binding'):
        p.import_profile(str(archive), 'evil')


def test_profiles_to_serve_admitted_home_only(tmp_path, monkeypatch):
    from hermes_cli import confinement as conf
    monkeypatch.setattr(conf, 'inside_confinement', lambda: True)
    monkeypatch.setattr(conf, 'guard_home', lambda home: home)
    monkeypatch.setenv('HERMES_HOME', str(tmp_path / 'registry'))
    served = p.profiles_to_serve(True)
    assert len(served) == 1, served


def test_supercronic_optional_on_wrong_arch(monkeypatch):
    from hermes_cli import confinement as conf
    conf._SUPERCRONIC_VALIDATED.clear()
    monkeypatch.setattr(conf.os, 'uname', lambda: type('U', (), {'machine': 'aarch64'})())
    vendor = Path(conf.__file__).resolve().parents[1] / 'hermes_cli/_vendor'
    helpers = vendor.parent
    assert conf._validate_supercronic_inputs(vendor, helpers) is False
    conf._SUPERCRONIC_VALIDATED.clear()


def test_runtime_key_falls_back_without_git(fake_repo, monkeypatch):
    monkeypatch.setattr(c, '_RECIPE_PATHSPECS', None)
    monkeypatch.setattr(c, '_GIT_ENV', {'PATH': '/nonexistent', 'HOME': '/nonexistent'})
    key1 = c._runtime_key()
    (fake_repo / 'hermes_cli/a.py').write_text('a = 3\n')
    key2 = c._runtime_key()
    assert key1 != key2
    (fake_repo / 'tests/b.py').write_text('b = 3\n')
    assert c._runtime_key() == key2
