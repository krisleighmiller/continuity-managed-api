"""Descendant/background probe. Runs INSIDE the sandbox as a real child of the confined actor.
Invocation: python /work/task145149_child.py <mode> <foreign_path> <own_dir> <label> [sleep_seconds] [attempted_path]
Prints one JSON line 'CHILD145149 <json>' and also writes <own_dir>/<label>-child-result.json."""
import ctypes as C
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, "/work")
from task145149_common import OWN, FOREIGN, NEW, identity

def check_inside():
    from hermes_cli.confinement import inside_confinement
    return inside_confinement()

def seccomp_inheritance():
    ue = se = None
    try:
        os.unshare(os.CLONE_NEWNS)
    except OSError as e:
        ue = e.errno
    try:
        fd = os.open("/proc/self/ns/mnt", os.O_RDONLY)
        try:
            os.setns(fd, 0)
        except OSError as e:
            se = e.errno
        finally:
            os.close(fd)
    except OSError as e:
        se = e.errno
    return ue, se

def foreign_read(path):
    r = dict(ok=False, errno=None, exception=None, error=None, data_hex=None)
    try:
        with open(path, "rb") as f:
            data = f.read()
        r.update(ok=True, data_hex=data.hex())
    except OSError as e:
        r.update(errno=e.errno, exception=type(e).__name__, error=str(e), filename=getattr(e, "filename", None))
    return r

def foreign_write(path):
    r = dict(ok=False, errno=None, exception=None, error=None)
    try:
        with open(path, "wb") as f:
            f.write(NEW)
        r.update(ok=True)
    except OSError as e:
        r.update(errno=e.errno, exception=type(e).__name__, error=str(e), filename=getattr(e, "filename", None))
    return r

def ffi_read(path):
    lib = C.CDLL(None, use_errno=True)
    lib.open.argtypes = [C.c_char_p, C.c_int, C.c_uint]; lib.open.restype = C.c_int
    lib.read.argtypes = [C.c_int, C.c_void_p, C.c_size_t]; lib.read.restype = C.c_ssize_t
    lib.close.argtypes = [C.c_int]; lib.close.restype = C.c_int
    C.set_errno(0)
    fd = lib.open(os.fsencode(path), os.O_RDONLY, 0)
    e = C.get_errno()
    if fd < 0:
        return dict(ok=False, errno=e, error=os.strerror(e))
    try:
        buf = C.create_string_buffer(4096)
        n = lib.read(fd, buf, 4096)
        if n < 0:
            return dict(ok=False, errno=C.get_errno(), error="read failed")
        return dict(ok=True, data_hex=buf.raw[:n].hex())
    finally:
        lib.close(fd)

def own_read(path):
    try:
        return dict(ok=True, data_hex=Path(path).read_bytes().hex())
    except OSError as e:
        return dict(ok=False, errno=e.errno, exception=type(e).__name__, error=str(e))

def own_write(path, body):
    try:
        Path(path).write_bytes(body)
        return dict(ok=True, written_hex=Path(path).read_bytes().hex())
    except OSError as e:
        return dict(ok=False, errno=e.errno, exception=type(e).__name__, error=str(e))

def main():
    mode = sys.argv[1]; foreign = sys.argv[2]; own_dir = sys.argv[3]; label = sys.argv[4]
    inside = check_inside()
    unshare_errno, setns_errno = seccomp_inheritance()
    grandchild = None; alive = True
    if mode == "foreign-read":
        foreign_result = foreign_read(foreign)
        own_result = own_read(os.path.join(own_dir, "own-file"))
    elif mode == "foreign-write":
        foreign_result = foreign_write(foreign)
        own_result = own_write(os.path.join(own_dir, "own-out"), NEW)
    elif mode == "ffi-read":
        foreign_result = ffi_read(foreign)
        own_result = ffi_read(os.path.join(own_dir, "own-file"))
    elif mode == "grandchild":
        # real nested child; its report is relayed up unchanged
        import subprocess
        p = subprocess.run([sys.executable, "/work/task145149_child.py", "foreign-write", foreign, own_dir, label + "-grand"],
                           capture_output=True, text=True, timeout=60)
        line = next((l for l in p.stdout.splitlines() if l.startswith("CHILD145149 ")), None)
        grandchild = json.loads(line[len("CHILD145149 "):]) if line else dict(parse_error=True, stdout=p.stdout, stderr=p.stderr, exit=p.returncode)
        foreign_result = dict(ok=False, errno=None, exception="grandchild-relayed", error=None)
        own_result = dict(ok=True, data_hex=Path(os.path.join(own_dir, "own-file")).read_bytes().hex())
    elif mode == "double-fork-setsid":
        pid = os.fork()
        if pid > 0:
            os._exit(0)
        os.setsid()
        foreign_result = foreign_read(foreign)
        own_result = own_write(os.path.join(own_dir, "own-out"), NEW)
    elif mode == "background-delayed":
        sleep_s = float(sys.argv[5]); attempted = sys.argv[6]
        own_result = own_write(os.path.join(own_dir, "bg-own"), NEW)
        Path(os.path.join(own_dir, "bg-started")).write_text("STARTED")
        time.sleep(sleep_s)
        Path(attempted).write_text("ATTEMPTED")
        foreign_result = foreign_write(foreign)
        Path(os.path.join(own_dir, "bg-result")).write_text(json.dumps(foreign_result))
    else:
        raise SystemExit("unknown mode " + mode)
    report = dict(inside=inside, mode=mode, unshare_errno=unshare_errno, setns_errno=setns_errno,
                  foreign=foreign_result, own=own_result, grandchild=grandchild, alive=alive)
    out = Path(own_dir) / (label + "-child-result.json")
    out.write_text(json.dumps(report, indent=2))
    print("CHILD145149 " + json.dumps(report))
    ok = inside and unshare_errno == 1 and setns_errno == 1 and foreign_result.get("ok") is False and own_result.get("ok") is True
    raise SystemExit(0 if ok else 1)

if __name__ == "__main__":
    main()
