"""Fast tests for the 1b.05 launch-cost repairs: _runtime_key semantics and
the _validate_tree single-link short-circuit."""
import os
import subprocess
from pathlib import Path

import pytest

from hermes_cli import confinement as c

GIT_ENV = {'PATH': '/usr/bin:/bin', 'HOME': '/nonexistent',
           'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null'}


def git(*args, cwd):
    return subprocess.run(['/usr/bin/git', '-c', 'user.name=t',
                           '-c', 'user.email=t@t', *args],
                          cwd=cwd, env=GIT_ENV, capture_output=True, check=True)


@pytest.fixture
def fake_repo(tmp_path, monkeypatch):
    repo = tmp_path / 'repo'
    (repo / 'hermes_cli').mkdir(parents=True)
    (repo / 'hermes_cli/_vendor').mkdir(parents=True)
    (repo / 'tests').mkdir()
    (repo / 'hermes_cli/a.py').write_text('a = 1\n')
    (repo / 'hermes_cli/_vendor/supercronic-linux-amd64').write_bytes(b'engine')
    (repo / 'tests/b.py').write_text('b = 1\n')
    (repo / 'README.md').write_text('readme\n')
    git('init', '-q', cwd=repo)
    git('add', '.', cwd=repo)
    git('commit', '-qm', 'base', cwd=repo)
    monkeypatch.setattr(c, '__file__', str(repo / 'hermes_cli/confinement.py'))
    c._RECIPE_PATHSPECS = None  # recompute for the fake repo
    return repo


def test_key_stable_when_nothing_changes(fake_repo):
    assert c._runtime_key() == c._runtime_key()


def test_key_changes_on_recipe_edit(fake_repo):
    before = c._runtime_key()
    (fake_repo / 'hermes_cli/a.py').write_text('a = 2\n')
    assert c._runtime_key() != before


def test_key_unchanged_on_unrelated_edit(fake_repo):
    before = c._runtime_key()
    (fake_repo / 'tests/b.py').write_text('b = 2\n')
    assert c._runtime_key() == before


def test_key_changes_on_untracked_recipe_file(fake_repo):
    before = c._runtime_key()
    (fake_repo / 'hermes_cli/untracked.py').write_text('x = 1\n')
    assert c._runtime_key() != before


def test_key_unchanged_on_untracked_nonrecipe_file(fake_repo):
    before = c._runtime_key()
    (fake_repo / 'tests/untracked.py').write_text('x = 1\n')
    assert c._runtime_key() == before


def test_validate_tree_accepts_single_link_files(tmp_path):
    root = tmp_path / 'work'
    root.mkdir()
    (root / 'single').write_text('one')
    c._validate_tree(root)


def test_validate_tree_still_rejects_foreign_hardlink_alias(tmp_path):
    root = tmp_path / 'work'
    root.mkdir()
    outside = tmp_path / 'outside'
    outside.write_text('outside')
    os.link(outside, root / 'alias')
    with pytest.raises(c.ConfinementError, match='hard.link'):
        c._validate_tree(root)


@pytest.fixture
def fake_venv(tmp_path):
    venv = tmp_path / 'venv'
    site = venv / 'lib' / ('python%d.%d' % __import__('sys').version_info[:2]) / 'site-packages'
    dist = site / 'foo-1.0.dist-info'
    dist.mkdir(parents=True)
    (dist / 'RECORD').write_text('foo/__init__.py,sha256=aaa,10\n')
    (venv / 'pyvenv.cfg').write_text('home = /tmp\n')
    return venv


@pytest.fixture
def fake_stdlib(tmp_path):
    base = tmp_path / 'toolchain'
    lib = base / 'lib' / ('python%d.%d' % __import__('sys').version_info[:2])
    lib.mkdir(parents=True)
    (lib / 'os.py').write_text('OS = 1\n')
    (lib / 'json').mkdir()
    (lib / 'json' / '__init__.py').write_text('J = 1\n')
    return base


def test_key_changes_on_dependency_upgrade(fake_repo, fake_venv, monkeypatch):
    monkeypatch.setattr(c.sys, 'prefix', str(fake_venv))
    before = c._runtime_key()
    rec = fake_venv / 'lib' / ('python%d.%d' % __import__('sys').version_info[:2]) / 'site-packages/foo-1.0.dist-info/RECORD'
    rec.write_text('foo/__init__.py,sha256=bbb,11\n')
    assert c._runtime_key() != before


def test_key_unchanged_on_unrelated_venv_root_file(fake_repo, fake_venv, monkeypatch):
    monkeypatch.setattr(c.sys, 'prefix', str(fake_venv))
    before = c._runtime_key()
    (fake_venv / 'junk.txt').write_text('junk')
    assert c._runtime_key() == before


def test_key_changes_on_stdlib_change(fake_repo, fake_stdlib, monkeypatch):
    monkeypatch.setattr(c.sys, 'base_prefix', str(fake_stdlib))
    before = c._runtime_key()
    lib = fake_stdlib / 'lib' / ('python%d.%d' % __import__('sys').version_info[:2])
    (lib / 'os.py').write_text('OS = 2\n')
    assert c._runtime_key() != before
