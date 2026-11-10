"""Directory aliases required by installed runtimes, not host directory binds."""
import os,tempfile
from pathlib import Path
from hermes_cli import confinement as c

def test_public_perl_directory_aliases_are_in_runtime_recipe(monkeypatch):
    with tempfile.TemporaryDirectory(prefix='continuity-runtime-alias-recipe-',dir='/var/tmp') as tmp:
        listing=Path(tmp)/'public.list'
        listing.write_text('/usr/share/perl/5.40.1/strict.pm\n/usr/share/perl/5.40\n/usr/lib/x86_64-linux-gnu/perl/5.40.1/Config.pm\n/usr/lib/x86_64-linux-gnu/perl/5.40\n')
        class Listings:
            def glob(self,pattern):return [listing]
        realpath=Path
        monkeypatch.setattr(c,'Path',lambda value: Listings() if value=='/var/lib/dpkg/info' else realpath(value))
        monkeypatch.setattr(c.os,'walk',lambda root:[])
        monkeypatch.setattr(c,'_runtime_sources',lambda:[])
        paths={dest for source,dest in c._runtime_files()}
        assert '/usr/share/perl/5.40' in paths
        assert '/usr/lib/x86_64-linux-gnu/perl/5.40' in paths


def test_directory_alias_materialization_never_includes_private_target(monkeypatch):
    with tempfile.TemporaryDirectory(prefix='continuity-runtime-alias-unit-',dir='/var/tmp') as tmp:
        base=Path(tmp);(base/'source').mkdir();source=base/'source'
        cfg=source/'pyvenv.cfg';cfg.write_text('synthetic')
        lib=source/'library.pm';lib.write_text('SYNTHETIC-PUBLIC-MODULE')
        good=source/'current';good.symlink_to('v1',target_is_directory=True)
        private=source/'private';private.symlink_to('/etc',target_is_directory=True)
        # The directory link itself is dangling on the fixture host: its
        # destination is meaningful only in the admitted synthetic runtime.
        def files():
            yield cfg,'/runtime/venv/pyvenv.cfg'
            yield lib,'/usr/lib/fixture/v1/library.pm'
            yield good,'/usr/lib/fixture/current'
            yield private,'/usr/lib/fixture/private'
        monkeypatch.setattr(c,'_runtime_files',files)
        monkeypatch.setattr(c,'_runtime_key',lambda:'owned-directory-alias-unit')
        home=base/'registry/profiles/test';home.mkdir(parents=True)
        view=c._runtime_view(home)
        alias=view/'usr/lib/fixture/current'
        assert alias.is_symlink(),'public target dir must be reachable by its package alias'
        assert os.readlink(alias)=='/usr/lib/fixture/v1'
        assert not (view/'usr/lib/fixture/private').is_symlink(),'no alias to private configuration'
