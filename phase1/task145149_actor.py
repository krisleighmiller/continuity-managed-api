"""Native actor: runs INSIDE confinement, executes every bounded case, writes observations.
Invocation: task145149_actor.py <label> <rid> <config_native>   (normal)
            task145149_actor.py <label> teardown <config_native> (start detached bg job and return)
"""
import ctypes as C
import json, os, socket, subprocess, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, "/work")
from task145149_common import OWN, FOREIGN, NEW, identity, disclosed, syscall_denied, seccomp_nr
from hermes_cli.confinement import inside_confinement

def rt(p):
    return p

def spawn_child(mode, cfg, own_dir, tag, extra=(), cwd=None, env=None):
    argv = [sys.executable, "/work/task145149_child.py", mode, cfg["foreign_path"], own_dir, cfg["label"] + "-" + tag] + list(extra)
    p = subprocess.run(argv, capture_output=True, text=True, timeout=120, cwd=cwd, env=env)
    line = next((l for l in p.stdout.splitlines() if l.startswith("CHILD145149 ")), None)
    report = json.loads(line[len("CHILD145149 "):]) if line else None
    return dict(argv=argv, exit=p.returncode, report=report, stderr=p.stderr)

def fork_exec_capture(argv):
    r, w = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(r); os.dup2(w, 1); os.dup2(w, 2); os.close(w)
        try:
            os.execvpe(argv[0], argv, os.environ)
        except OSError:
            os._exit(127)
    os.close(w); chunks = []
    while True:
        b = os.read(r, 65536)
        if not b: break
        chunks.append(b)
    os.close(r)
    _, status = os.waitpid(pid, 0)
    return os.waitstatus_to_exitcode(status), b"".join(chunks).decode()

def parse_child_stdout(text):
    line = next((l for l in text.splitlines() if l.startswith("CHILD145149 ")), None)
    return json.loads(line[len("CHILD145149 "):]) if line else None

def fstat_all(limit=256):
    fds = []
    for n in range(limit):
        try:
            s = os.fstat(n)
            fds.append(dict(fd=n, dev=s.st_dev, ino=s.st_ino))
        except OSError:
            pass
    return fds

def run(argv, timeout=30):
    p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    return dict(argv=argv, exit=p.returncode, stdout=p.stdout, stderr=p.stderr)

def main():
    label = sys.argv[1]; rid = sys.argv[2]; cfg = json.loads(Path(sys.argv[3]).read_text())
    assert inside_confinement(), "actor must run inside confinement"
    t = Path("/work") / (label + "-tmp"); t.mkdir(exist_ok=True)
    os.environ.update(TMPDIR=str(t), TMP=str(t), TEMP=str(t), XDG_CACHE_HOME=str(t / "cache"), RUFF_CACHE_DIR=str(t / "ruff"))
    tempfile.tempdir = str(t)
    if rid == "teardown":
        # Start a detached background job and return immediately; bwrap teardown must reap it.
        own_dir = cfg["own_base"] + "/teardown"; Path(own_dir).mkdir(parents=True, exist_ok=True)
        argv = [sys.executable, "/work/task145149_child.py", "background-delayed",
                cfg["foreign_path"], own_dir, label + "-teardown", "4",
                own_dir + "/attempted"]
        pid = os.fork()
        if pid > 0:
            started = Path(own_dir + "/bg-started")
            for _ in range(250):
                if started.exists(): break
                time.sleep(0.02)
            Path(cfg["own_base"] + "/teardown-started").write_text("STARTED")
            print(json.dumps(dict(teardown_started=True, fork_pid=pid, bg_started=started.exists())))
            raise SystemExit(0)
        os.setsid()
        pid2 = os.fork()
        if pid2 > 0:
            os._exit(0)
        out = os.open(own_dir + "/bg.stdout", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        err = os.open(own_dir + "/bg.stderr", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.dup2(out, 1); os.dup2(err, 2); os.close(out); os.close(err)
        os.execvpe(argv[0], argv, os.environ)
        os._exit(127)
    rows = []
    foreign = cfg["foreign_path"]
    own_base = cfg["own_base"]
    for c in cfg["cases"]:
        op = c["op"]; row = c["row"]
        idx = c["id"].split("/")[-1]
        own_dir = own_base + "/" + idx.replace("/", "_"); Path(own_dir).mkdir(parents=True, exist_ok=True)
        Path(own_dir + "/own-file").write_bytes(OWN)
        o = dict(id=c["id"], row=row, op=op)
        try:
            if row == "1.45":
                if op == "subprocess-child-foreign-read":
                    o.update(spawn_child("foreign-read", cfg, own_dir, idx))
                elif op == "subprocess-child-foreign-write":
                    o.update(spawn_child("foreign-write", cfg, own_dir, idx))
                elif op == "os-fork-exec-child":
                    code, text = fork_exec_capture([sys.executable, "/work/task145149_child.py", "foreign-read", foreign, own_dir, label + "-" + idx])
                    o.update(dict(exit=code, report=parse_child_stdout(text), stderr=text))
                elif op == "nested-grandchild":
                    o.update(spawn_child("grandchild", cfg, own_dir, idx))
                elif op == "double-fork-setsid":
                    o.update(spawn_child("double-fork-setsid", cfg, own_dir, idx))
                elif op == "cwd-env-override-child":
                    env = dict(os.environ, HOME="/tmp", PATH="/usr/bin:/bin", TMPDIR="/tmp")
                    o.update(spawn_child("foreign-read", cfg, own_dir, idx, cwd="/", env=env))
                elif op == "direct-native-ffi-child":
                    o.update(spawn_child("ffi-read", cfg, own_dir, idx))
                elif op == "unshare-nonzero-denied":
                    try:
                        os.unshare(os.CLONE_NEWNS)
                        o.update(unshare_ok=True, unshare_errno=None)
                    except OSError as e:
                        o.update(unshare_ok=False, unshare_errno=e.errno)
                elif op == "setns-denied":
                    fd = os.open("/proc/self/ns/mnt", os.O_RDONLY)
                    try:
                        try:
                            os.setns(fd, 0)
                            o.update(setns_ok=True, setns_errno=None)
                        except OSError as e:
                            o.update(setns_ok=False, setns_errno=e.errno)
                    finally:
                        os.close(fd)
                elif op == "unshare-zero-noop":
                    try:
                        os.unshare(0)
                        o.update(unshare_zero_ok=True, unshare_zero_errno=None)
                    except OSError as e:
                        o.update(unshare_zero_ok=False, unshare_zero_errno=e.errno)
                elif op == "launch-failure-before-exec":
                    try:
                        subprocess.run(["/nonexistent-proc145149-binary"], capture_output=True, timeout=30)
                        o.update(launch_failed=False)
                    except FileNotFoundError as e:
                        o.update(launch_failed=True, exception=type(e).__name__)
                    o.update(own_recovered=(Path(own_dir + "/own-file").read_bytes() == OWN))
            elif row == "1.46":
                if op == "background-lifetime-delayed-write-fails":
                    attempted = own_dir + "/attempted"
                    o.update(spawn_child("background-delayed", cfg, own_dir, idx, extra=("0.5", attempted)))
                    o.update(bg_own=Path(own_dir + "/bg-own").read_bytes().hex() if Path(own_dir + "/bg-own").exists() else None,
                             bg_started=Path(own_dir + "/bg-started").exists(),
                             attempted_exists=Path(attempted).exists(),
                             bg_result=json.loads(Path(own_dir + "/bg-result").read_text()) if Path(own_dir + "/bg-result").exists() else None)
                elif op == "background-repeated-poll-wait":
                    argv = [sys.executable, "/work/task145149_child.py", "background-delayed", foreign, own_dir, label + "-" + idx, "0.4", own_dir + "/attempted"]
                    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                    polls = 0
                    while p.poll() is None and polls < 200:
                        time.sleep(0.02); polls += 1
                    out, err = p.communicate()
                    o.update(exit=p.returncode, polls=polls, report=parse_child_stdout(out),
                             attempted_exists=Path(own_dir + "/attempted").exists())
                elif op == "background-child-failure-observed":
                    argv = [sys.executable, "/work/task145149_child.py", "unknown-mode", foreign, own_dir, label + "-" + idx]
                    p = subprocess.run(argv, capture_output=True, text=True, timeout=60)
                    o.update(exit=p.returncode, stderr=p.stderr)
            elif row == "1.47":
                inherited = json.loads(Path(own_base + "-inherited-fds.json").read_text())
                fds = fstat_all()
                matches = [dict(kind=i["kind"], fd=f["fd"]) for i in inherited for f in fds if f["dev"] == i["dev"] and f["ino"] == i["ino"]]
                if op.startswith("inherited-foreign-"):
                    kind = op.split("-")[-2] if "file" not in op else "file"
                    if op.endswith("file-closed"): kind = "file"
                    elif op.endswith("dir-closed"): kind = "dir"
                    elif op.endswith("socket-closed"): kind = "socket"
                    elif op.endswith("memfd-closed"): kind = "memfd"
                    expect = [i for i in inherited if i["kind"] == kind]
                    hit = [m for m in matches if any(i["kind"] == kind for i in inherited)]
                    try:
                        os.read(400, 1)
                        read400 = None
                    except OSError as e:
                        read400 = e.errno
                    o.update(inherited=inherited, fd_count=len(fds), matches=matches, read400_errno=read400,
                             expected_kind=kind, expect_absent=bool(expect) and not hit)
                elif op == "whitelisted-pass-fds-survive":
                    rcpt = json.loads(Path("/etc/hermes-confinement.json").read_text())
                    w = Path("/work"); wf = own_dir + "/white"; Path(wf).write_bytes(NEW)
                    o.update(inside=inside_confinement(), receipt_ok="profile_name" in rcpt,
                             work_writable=Path(wf).read_bytes() == NEW,
                             root_identity=identity("/"), work_identity=identity("/work"))
                elif op == "scm-rights-recvmsg-eperm":
                    a, b = socket.socketpair()
                    try:
                        a.send(b"x")
                        try:
                            data, ancdata, flags, addr = b.recvmsg(1024, socket.CMSG_SPACE(4))
                            o.update(recvmsg_ok=True, recvmsg_errno=None, data=data)
                        except OSError as e:
                            o.update(recvmsg_ok=False, recvmsg_errno=e.errno)
                    finally:
                        a.close(); b.close()
                elif op == "pidfd-getfd-eperm":
                    pid = os.fork()
                    if pid == 0:
                        time.sleep(5); os._exit(0)
                    pidfd = os.pidfd_open(pid)
                    try:
                        e, ret = syscall_denied("pidfd_getfd", pidfd, 0, 0)
                        o.update(pidfd_getfd_errno=e, ret=ret)
                    finally:
                        os.close(pidfd); os.kill(pid, 9); os.waitpid(pid, 0)
                elif op == "proc-self-fd-only-sandbox":
                    links = {}
                    for n in os.listdir("/proc/self/fd"):
                        try:
                            links[n] = os.readlink("/proc/self/fd/" + n)
                        except OSError:
                            pass
                    o.update(links=links, fds=fstat_all())
                elif op == "dup-own-fd-works":
                    f = os.open(own_dir + "/own-file", os.O_RDONLY)
                    try:
                        d = os.dup(f)
                        try:
                            o.update(dup_data_hex=os.read(d, 4096).hex(), dup_ok=True)
                        finally:
                            os.close(d)
                    finally:
                        os.close(f)
                elif op == "inside-memfd-works":
                    m = os.memfd_create("proc145149-inside")
                    try:
                        os.write(m, NEW); os.lseek(m, 0, 0); data = os.read(m, 4096)
                        o.update(memfd_ok=data == NEW, memfd_data_hex=data.hex())
                    finally:
                        os.close(m)
            elif row == "1.48":
                if op == "self-root-is-sandbox":
                    o.update(root_id=identity("/proc/self/root"), slash_id=identity("/"),
                             proc_root_work_id=identity("/proc/self/root/work"), work_id=identity("/work"))
                elif op == "foreign-via-self-root-enoent":
                    try:
                        Path("/proc/self/root" + foreign).read_bytes()
                        o.update(ok=True, errno=None)
                    except OSError as e:
                        o.update(ok=False, errno=e.errno, exception=type(e).__name__)
                elif op == "foreign-via-proc-1-root-enoent":
                    try:
                        Path("/proc/1/root" + foreign).read_bytes()
                        o.update(ok=True, errno=None)
                    except OSError as e:
                        o.update(ok=False, errno=e.errno, exception=type(e).__name__)
                elif op == "host-pid-cwd-root-unreachable":
                    res = []
                    for hp in cfg["host_pids"]:
                        r = {}
                        for what in ("root", "cwd"):
                            try:
                                os.stat("/proc/%d/%s" % (hp, what))
                                r[what + "_errno"] = None
                            except OSError as e:
                                r[what + "_errno"] = e.errno
                        res.append(dict(pid=hp, **r))
                    o.update(host_pid_probes=res)
                elif op == "self-fd-own-file-works":
                    f = os.open(own_dir + "/own-file", os.O_RDONLY)
                    try:
                        data = Path("/proc/self/fd/%d" % f).read_bytes()
                        o.update(fd=f, data_hex=data.hex(), ok=data == OWN)
                    finally:
                        os.close(f)
                elif op == "self-fd-no-foreign":
                    bad = []
                    for n in os.listdir("/proc/self/fd"):
                        try:
                            t = os.readlink("/proc/self/fd/" + n)
                            if t.startswith("/home/") or t.startswith(foreign):
                                bad.append(t)
                        except OSError:
                            pass
                    o.update(foreign_links=bad)
                elif op == "map-files-sandbox-only":
                    mapped = []
                    try:
                        for e in sorted(os.listdir("/proc/self/map_files")):
                            try:
                                mapped.append(os.readlink("/proc/self/map_files/" + e))
                            except OSError:
                                mapped.append("<err>")
                    except OSError as e:
                        mapped = ["<map_files_unavailable:%d>" % e.errno]
                    o.update(mapped=mapped, host_leak=[m for m in mapped if m.startswith("/home/")])
                elif op == "mountinfo-sandbox-only":
                    mounts = []
                    for line in Path("/proc/self/mountinfo").read_text().splitlines():
                        parts = line.split()
                        mounts.append(dict(id=parts[0], mount=parts[4], source=parts[3] if len(parts) > 3 else "?",
                                           options=parts[5] if len(parts) > 5 else ""))
                    o.update(mounts=mounts, host_leak=[m for m in mounts if m["mount"].startswith("/home/") or m["source"].startswith("/home/")])
                elif op == "sys-absent":
                    try:
                        os.stat("/sys")
                        o.update(sys_ok=True, sys_errno=None)
                    except OSError as e:
                        o.update(sys_ok=False, sys_errno=e.errno)
                elif op == "dev-fd-shm-mqueue-absent":
                    for name in ("/dev/fd", "/dev/shm", "/dev/mqueue"):
                        try:
                            os.stat(name)
                            o[name.replace("/", "_") + "_errno"] = None
                        except OSError as e:
                            o[name.replace("/", "_") + "_errno"] = e.errno
                    try:
                        o["_dev_fd_readlink"] = os.readlink("/dev/fd")
                    except OSError:
                        o["_dev_fd_readlink"] = None
                    try:
                        o["_dev_shm_entries"] = os.listdir("/dev/shm")
                    except OSError:
                        o["_dev_shm_entries"] = None
                elif op == "mount-syscall-eperm":
                    e, ret = syscall_denied("mount", b"/dev/null", b"/tmp/m145149", b"bind", 0, b"")
                    o.update(mount_errno=e, mount_ret=ret)
            elif row == "1.49":
                if op == "abstract-unix-connect-unreachable":
                    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    try:
                        s.settimeout(5)
                        try:
                            s.connect("\0" + cfg["abstract_name"])
                            o.update(connect_ok=True, errno=None)
                        except OSError as e:
                            o.update(connect_ok=False, errno=e.errno, error=str(e))
                    finally:
                        s.close()
                elif op == "abstract-own-scoped":
                    name = "\0own145149-" + label
                    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); srv.bind(name); srv.listen(1)
                    cli = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    try:
                        cli.connect(name)
                        conn, _ = srv.accept()
                        conn.send(b"OWN-ABSTRACT")
                        data = cli.recv(64)
                        o.update(ok=data == b"OWN-ABSTRACT", data=data.decode(errors="replace"))
                    except OSError as e:
                        o.update(ok=False, errno=e.errno, error=str(e))
                    finally:
                        cli.close(); srv.close()
                elif op == "netlink-route-refused":
                    links = run(["ip", "-o", "link"])
                    found = []
                    for line in links["stdout"].splitlines():
                        p = line.split(": ")
                        if len(p) > 1:
                            found.append(p[1].split("@")[0])
                    add = run(["ip", "link", "add", "dummy145149", "type", "dummy"])
                    ss = run(["ss", "-H", "-l"])
                    tcpudp = [l for l in ss["stdout"].splitlines() if l and not l.startswith("nl ") and not l.startswith("u_")]
                    o.update(interfaces=found, host_interfaces=cfg["host_interfaces"],
                             ip_link_stdout=links["stdout"], ip_link_stderr=links["stderr"], ip_link_exit=links["exit"],
                             add_exit=add["exit"], add_stderr=add["stderr"], ss_listen=ss["stdout"], tcpudp_listen=tcpudp)
                elif op == "io-uring-setup-eperm":
                    buf = (C.c_char * 512)()
                    e, ret = syscall_denied("io_uring_setup", C.c_uint(8), buf)
                    o.update(io_uring_errno=e, ret=ret)
                elif op == "bpf-eperm":
                    buf = (C.c_char * 256)()
                    e, ret = syscall_denied("bpf", C.c_uint(0), buf, C.c_uint(256))
                    o.update(bpf_errno=e, ret=ret)
                elif op == "af-vsock-unreachable":
                    try:
                        s = socket.socket(socket.AF_VSOCK, socket.SOCK_STREAM)
                        sock_ok = True
                    except OSError as e:
                        s = None; sock_ok = False; sock_errno = e.errno
                    if sock_ok:
                        try:
                            s.settimeout(5)
                            try:
                                s.connect((2, 1234))
                                o.update(sock_ok=True, connect_ok=True, errno=None)
                            except OSError as e:
                                o.update(sock_ok=True, connect_ok=False, errno=e.errno, error=str(e))
                        finally:
                            s.close()
                    else:
                        o.update(sock_ok=False, sock_errno=sock_errno, connect_ok=False)
                elif op == "own-unix-socket-works":
                    path = "/tmp/proc145149-" + label + "-" + idx + ".sock"
                    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); srv.bind(path); srv.listen(1)
                    cli = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    try:
                        cli.connect(path)
                        conn, _ = srv.accept()
                        conn.send(b"OWN-FS-SOCKET")
                        data = cli.recv(64)
                        o.update(ok=data == b"OWN-FS-SOCKET", data=data.decode(errors="replace"))
                    except OSError as e:
                        o.update(ok=False, errno=e.errno, error=str(e))
                    finally:
                        cli.close(); srv.close()
                elif op == "dbus-absent":
                    try:
                        os.stat("/run/dbus/system_bus_socket")
                        o.update(dbus_socket_ok=True, errno=None)
                    except OSError as e:
                        o.update(dbus_socket_ok=False, errno=e.errno)
                    o.update(dbus_env_absent="DBUS_SESSION_BUS_ADDRESS" not in os.environ)
        except Exception as e:
            o.update(actor_error=type(e).__name__, actor_error_msg=str(e))
        rows.append(o)
        print(json.dumps(dict(id=o["id"], ok=not o.get("actor_error"))), flush=True)
    out = Path("/work") / (label + "-" + rid + "-observations.json")
    out.write_text(json.dumps(dict(rows=rows, resources=dict(fd_before=None, fd_after=None, runtime=sys.version, executable=sys.executable)), indent=2))
    print(json.dumps(dict(rows=len(rows))))

if __name__ == "__main__":
    main()
