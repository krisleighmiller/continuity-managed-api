"""Stage/publish/cleanup remain in one original directory under replacement."""

import errno
import os
from pathlib import Path
import pytest
from tools import file_operations_native as native

pytestmark = pytest.mark.platforms("linux")


@pytest.mark.parametrize("replacement", ["foreign-link", "other-own-directory"])
def test_atomic_write_keeps_original_parent_after_temp_open(
    tmp_path, monkeypatch, replacement
):
    parent = tmp_path / "parent"
    parent.mkdir()
    target = parent / "target"
    target.write_bytes(b"ORIGINAL")
    foreign = tmp_path / "foreign"
    foreign.mkdir()
    (foreign / "target").write_bytes(b"FOREIGN")
    retained = tmp_path / "retained"
    real_open = os.open
    seen = []

    def opened(path, *a, **kw):
        fd = real_open(path, *a, **kw)
        if str(path).startswith(".hermes-tmp.") and not seen:
            parent.rename(retained)
            if replacement == "foreign-link":
                parent.symlink_to(foreign)
            else:
                parent.mkdir()
                (parent / "target").write_bytes(b"OTHER OWN")
            seen.append(os.fstat(fd).st_ino)
        return fd

    monkeypatch.setattr(os, "open", opened)
    before = len(os.listdir("/proc/self/fd"))
    assert native._atomic_write_pinned(str(target), b"USEFUL") is None
    assert seen and (retained / "target").read_bytes() == b"USEFUL"
    assert (foreign / "target").read_bytes() == b"FOREIGN"
    if replacement == "other-own-directory":
        assert (parent / "target").read_bytes() == b"OTHER OWN"
    assert list(retained.iterdir()) == [retained / "target"]
    assert len(os.listdir("/proc/self/fd")) == before


@pytest.mark.parametrize("replace_target", [False, True])
def test_atomic_write_failure_closes_and_cleans_original_directory(
    tmp_path, monkeypatch, replace_target
):
    parent = tmp_path / "parent"
    parent.mkdir()
    target = parent / "target"
    target.write_bytes(b"ORIGINAL")
    real_open = os.open
    seen = []

    def opened(path, *a, **kw):
        fd = real_open(path, *a, **kw)
        if str(path).startswith(".hermes-tmp.") and not seen:
            seen.append(fd)
            if replace_target:
                target.rename(parent / "original")
                target.write_bytes(b"SUBSTITUTE")
        return fd

    monkeypatch.setattr(os, "open", opened)
    if not replace_target:

        def refused(*a, **kw):
            raise OSError(errno.EIO, "injected publish error")

        monkeypatch.setattr(os, "replace", refused)
    before = len(os.listdir("/proc/self/fd"))
    error = native._atomic_write_pinned(str(target), b"NEW")
    assert error and seen
    assert not list(parent.glob(".hermes-tmp.*"))
    assert target.read_bytes() == (b"SUBSTITUTE" if replace_target else b"ORIGINAL")
    if replace_target:
        assert (parent / "original").read_bytes() == b"ORIGINAL"
    assert len(os.listdir("/proc/self/fd")) == before


def test_atomic_write_allows_write_execute_parent_without_listing(tmp_path):
    parent = tmp_path / "write-exec-only"
    parent.mkdir()
    parent.chmod(0o333)
    try:
        target = parent / "target"
        assert native._atomic_write_pinned(str(target), b"CREATE") is None
        assert target.read_bytes() == b"CREATE"
        assert native._atomic_write_pinned(str(target), b"OVERWRITE") is None
        assert target.read_bytes() == b"OVERWRITE"
    finally:
        parent.chmod(0o700)
    assert list(parent.iterdir()) == [target]
