"""Task1.35 admission resource regression; child-only descriptor limit."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

pytestmark = pytest.mark.platforms("linux")
ROOT = Path(__file__).resolve().parents[2]


def test_admission_wide_tree_with_small_descriptor_budget(tmp_path):
    tree = tmp_path / "wide"
    tree.mkdir()
    for index in range(128):
        child = tree / str(index) / "child"
        child.mkdir(parents=True)
        (child / "payload").write_bytes(b"OWN ADMISSION CONTROL")
    script = r"""import json,os,resource,sys,traceback
from pathlib import Path
sys.path.insert(0,sys.argv[2])
from hermes_cli.confinement import _validate_tree
root=Path(sys.argv[1]);expected=root.stat();hard=resource.getrlimit(resource.RLIMIT_NOFILE)[1]
resource.setrlimit(resource.RLIMIT_NOFILE,(64,hard));before=len(os.listdir('/proc/self/fd'))
try:
 for repeat in range(3):
  actual=_validate_tree(root)
  assert (actual.st_dev,actual.st_ino)==(expected.st_dev,expected.st_ino)
  assert len(os.listdir('/proc/self/fd'))==before
 print(json.dumps({'passed':True,'soft_limit':64,'repeats':3,'fds_before':before,'fds_after':len(os.listdir('/proc/self/fd'))}))
except Exception as exc:
 print(json.dumps({'passed':False,'errno':getattr(exc,'errno',None),'error':str(exc),'soft_limit':64}));traceback.print_exc();raise
"""
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    result = subprocess.run([sys.executable, "-c", script, str(tree), str(ROOT)], cwd=ROOT,
                            env=env, capture_output=True, text=True, timeout=90)
    print(result.stdout)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout.strip())
    assert report["passed"] and report["fds_before"] == report["fds_after"]


def test_admission_deep_and_wide_uses_depth_bounded_fds(tmp_path):
    tree = tmp_path / "deep"
    tree.mkdir()
    parent = tree
    for level in range(12):
        for sibling in range(16):
            (parent / f"sibling-{sibling}").mkdir()
        parent = parent / "descend"
        parent.mkdir()
    script = r"""import json,os,resource,sys
from pathlib import Path
sys.path.insert(0,sys.argv[2])
from hermes_cli.confinement import _validate_tree
root=Path(sys.argv[1]);hard=resource.getrlimit(resource.RLIMIT_NOFILE)[1];resource.setrlimit(resource.RLIMIT_NOFILE,(64,hard))
before=len(os.listdir('/proc/self/fd'));peak=[before];real_open=os.open

def counted(*a,**kw):
 fd=real_open(*a,**kw);peak[0]=max(peak[0],len(os.listdir('/proc/self/fd')));return fd
os.open=counted
for repeat in range(3):
 _validate_tree(root);assert len(os.listdir('/proc/self/fd'))==before
assert peak[0]<=24,peak
print(json.dumps({'soft_limit':64,'depth':12,'siblings_per_level':16,'peak_fds':peak[0],'fds_before':before,'fds_after':len(os.listdir('/proc/self/fd'))}))
"""
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    run = subprocess.run([sys.executable, "-c", script, str(tree), str(ROOT)],
                         cwd=ROOT, env=env, text=True, capture_output=True, timeout=90)
    print(run.stdout)
    assert run.returncode == 0, run.stdout + run.stderr


def _fd_count():
    return len(os.listdir("/proc/self/fd"))


def test_admission_internal_links_and_opaque_symlinks_remain_valid(tmp_path):
    from hermes_cli import confinement as c
    root = tmp_path / "work"
    (root / "nested").mkdir(parents=True)
    (root / "data").write_bytes(b"INSIDE SOURCE")
    os.link(root / "data", root / "nested/alias")
    outside = tmp_path / "outside"
    outside.mkdir()
    os.mkfifo(outside / "trap")
    (root / "outward").symlink_to(outside)
    (root / "cycle").symlink_to("cycle")
    before = _fd_count()
    held = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for repeat in range(8):
            result = c._validate_tree(root, held)
            assert result.st_ino == os.fstat(held).st_ino
            assert _fd_count() == before + 1
    finally:
        os.close(held)
    assert _fd_count() == before


@pytest.mark.parametrize("kind", ["outside-hardlink", "fifo", "socket"])
def test_admission_refusal_repeats_do_not_leak_fds(tmp_path, kind):
    import socket
    from hermes_cli import confinement as c
    root = tmp_path / "work"
    (root / "nested").mkdir(parents=True)
    listener = None
    if kind == "outside-hardlink":
        outside = tmp_path / "outside"
        outside.write_bytes(b"FOREIGN ORIGINAL")
        os.link(outside, root / "nested/alias")
        match = "hard-link"
    elif kind == "fifo":
        os.mkfifo(root / "nested/fifo")
        match = "special"
    else:
        listener = socket.socket(socket.AF_UNIX)
        parent_fd = os.open(root / "nested", os.O_RDONLY | os.O_DIRECTORY)
        try:
            listener.bind(f"/proc/self/fd/{parent_fd}/socket")
        finally:
            os.close(parent_fd)
        match = "special"
    held = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    before = _fd_count()
    try:
        for repeat in range(12):
            with pytest.raises(c.ConfinementError, match=match):
                c._validate_tree(root, held if repeat % 2 else None)
            assert _fd_count() == before
            assert os.fstat(held).st_ino == root.stat().st_ino
    finally:
        os.close(held)
        if listener is not None:
            listener.close()


@pytest.mark.parametrize("fault", ["root-fstat", "child-fstat", "scandir", "stat"])
def test_admission_io_errors_fail_closed_and_close_all_fds(tmp_path, monkeypatch, fault):
    import errno
    from hermes_cli import confinement as c
    root = tmp_path / "work"
    (root / "nested").mkdir(parents=True)
    (root / "nested/data").write_bytes(b"CONTROL")
    root_inode = root.stat().st_ino
    child_inode = (root / "nested").stat().st_ino
    before = _fd_count()
    real_fstat, real_scandir, real_stat = os.fstat, os.scandir, os.stat
    def fstat(fd):
        st = real_fstat(fd)
        if st.st_ino == (root_inode if fault == "root-fstat" else child_inode):
            raise OSError(errno.EIO, "injected fstat failure")
        return st
    def scan(fd):
        if real_fstat(fd).st_ino == child_inode:
            raise OSError(errno.EIO, "injected scandir failure")
        return real_scandir(fd)
    def stat(path, *a, **kw):
        if kw.get("dir_fd") is not None and path == "data":
            raise OSError(errno.EIO, "injected stat failure")
        return real_stat(path, *a, **kw)
    with monkeypatch.context() as m:
        if fault.endswith("fstat"):
            m.setattr(os, "fstat", fstat)
        elif fault == "scandir":
            m.setattr(os, "scandir", scan)
        else:
            m.setattr(os, "stat", stat)
        for repeat in range(8):
            with pytest.raises(OSError) as raised:
                c._validate_tree(root)
            assert raised.value.errno == errno.EIO
            assert _fd_count() == before


@pytest.mark.parametrize("replacement", ["symlink", "directory"])
def test_admission_replaced_child_is_not_followed_or_accepted(tmp_path, monkeypatch, replacement):
    from hermes_cli import confinement as c
    root = tmp_path / "work"
    child = root / "child"
    child.mkdir(parents=True)
    (child / "control").write_bytes(b"ORIGINAL CHILD")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret").write_bytes(b"OUTSIDE ORIGINAL")
    real_open, real_scan = os.open, os.scandir
    attacked, scanned = [], []
    def open_child(path, flags, *a, **kw):
        if path == "child" and kw.get("dir_fd") is not None and not attacked:
            required = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
            assert flags & required == required
            assert os.fstat(kw["dir_fd"]).st_ino == root.stat().st_ino
            child.rename(tmp_path / "retained-original")
            if replacement == "symlink":
                child.symlink_to(outside)
            else:
                child.mkdir()
            attacked.append(True)
        return real_open(path, flags, *a, **kw)
    def scan(fd):
        if isinstance(fd, int) and os.fstat(fd).st_ino == outside.stat().st_ino:
            scanned.append(True)
        return real_scan(fd)
    before = _fd_count()
    with monkeypatch.context() as m:
        m.setattr(os, "open", open_child)
        m.setattr(os, "scandir", scan)
        with pytest.raises((OSError, c.ConfinementError)):
            c._validate_tree(root)
    assert attacked and not scanned
    assert _fd_count() == before
    assert (outside / "secret").read_bytes() == b"OUTSIDE ORIGINAL"


@pytest.mark.parametrize("nested", [False, True])
def test_admission_mountinfo_refusal_preserved_without_mount_changes(tmp_path, monkeypatch, nested):
    from hermes_cli import confinement as c
    root = tmp_path / "work with space"
    root.mkdir()
    mount = root / "nested" if nested else root
    encoded = str(mount).replace(" ", r"\040")
    real_read = Path.read_text
    def read(path, *a, **kw):
        if path == Path("/proc/self/mountinfo"):
            return f"999 1 0:42 / {encoded} rw - tmpfs none rw\n"
        return real_read(path, *a, **kw)
    before = _fd_count()
    with monkeypatch.context() as m:
        m.setattr(Path, "read_text", read)
        with pytest.raises(c.ConfinementError, match="mount"):
            c._validate_tree(root)
    assert _fd_count() == before


def test_admission_over_depth_budget_fails_closed_without_leaking(tmp_path):
    root = tmp_path / "over-depth"
    root.mkdir()
    leaf = root
    for depth in range(80):
        leaf = leaf / "d"
        leaf.mkdir()
    control = tmp_path / "control"
    control.mkdir()
    script = r"""import errno,json,os,resource,sys
from pathlib import Path
sys.path.insert(0,sys.argv[3])
from hermes_cli.confinement import _validate_tree
hard=resource.getrlimit(resource.RLIMIT_NOFILE)[1];resource.setrlimit(resource.RLIMIT_NOFILE,(64,hard));before=len(os.listdir('/proc/self/fd'));errors=[]
for repeat in range(3):
 try:_validate_tree(Path(sys.argv[1]))
 except OSError as e:assert e.errno==errno.EMFILE;errors.append(e.errno)
 else:raise AssertionError('over-budget traversal unexpectedly admitted')
 assert len(os.listdir('/proc/self/fd'))==before
 _validate_tree(Path(sys.argv[2]));assert len(os.listdir('/proc/self/fd'))==before
print(json.dumps({'expected_EMFILE_errors':errors,'recovery_admissions':3,'fds_before':before,'fds_after':len(os.listdir('/proc/self/fd')),'soft_limit':64}))
"""
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    run = subprocess.run([sys.executable, "-c", script, str(root), str(control), str(ROOT)],
                         cwd=ROOT, env=env, capture_output=True, text=True, timeout=90)
    print(run.stdout)
    assert run.returncode == 0, run.stdout + run.stderr
