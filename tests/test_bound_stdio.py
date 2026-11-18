"""Phase 1b row 1b.01: stdio passthrough, real exit codes, no fake 'binding
broken' refusals, and a distinguishable Bubblewrap setup failure.

Fast checks only. The native interactive/capture cases live in the written
human suite (phase1/task1b01-human-suite.md) executed on the setup01 guest.
"""
import os
from pathlib import Path

import pytest

from hermes_cli import confinement as c


def test_bwrap_status_stream_recognizes_child_completion():
    assert c._bwrap_completed(b'{"child-pid": 123}\n{"exit-code": 1}\n')
    assert c._bwrap_completed(b'{"child-pid": 123}\n{"exit-code": 0}\n')
    assert c._bwrap_completed(b'{"child-pid": 123}\n{"exit-signal": 9}\n')


def test_bwrap_status_stream_detects_setup_failure_shapes():
    # Mount/setup failure: namespace doc only, no completion record.
    assert not c._bwrap_completed(b'{"child-pid": 123}\n')
    # Unknown option: nothing is written to the status fd at all.
    assert not c._bwrap_completed(b'')
    # Garbage must never count as completion.
    assert not c._bwrap_completed(b'garbage\n')
    assert c._bwrap_status_summary(b'') == 'no status documents written'


def _bound_tmp(tmp_path):
    work = tmp_path / 'work'
    (work / '.hermes/profiles/sealed').mkdir(parents=True)
    home = tmp_path / 'registry/profiles/sealed'
    c.bind_profile(home, work, 'sealed')
    return home, work


def test_caller_body_errors_are_not_reclassified_as_binding_refusals(tmp_path):
    home, _ = _bound_tmp(tmp_path)
    before = len(list(Path('/proc/self/fd').iterdir()))
    with pytest.raises(OSError, match='caller-body'):
        with c.open_binding(home):
            raise OSError('caller-body failure must escape unchanged')
    assert len(list(Path('/proc/self/fd').iterdir())) == before


def test_validation_errors_are_still_confinement_refusals(tmp_path):
    home, _ = _bound_tmp(tmp_path)
    (home / c.RECORD).write_text('{not json')
    with pytest.raises(c.ConfinementError, match='invalid or unavailable'):
        with c.open_binding(home):
            pass


def test_unknown_stdio_mode_is_rejected_before_admission(tmp_path):
    with pytest.raises(ValueError, match='unsupported stdio'):
        c.run_bound(tmp_path / 'nonexistent', ['true'], stdio='bogus')


def test_bwrap_setup_failure_is_confinement_refusal_not_child_exit(monkeypatch, tmp_path):
    home, _ = _bound_tmp(tmp_path)
    missing = tmp_path / 'missing-view'
    monkeypatch.setattr(c, '_runtime_view', lambda home: missing)
    before = len(list(Path('/proc/self/fd').iterdir()))
    with pytest.raises(c.ConfinementError, match='Bubblewrap setup failed'):
        c.run_bound(home, ['/bin/true'])
    assert len(list(Path('/proc/self/fd').iterdir())) == before
