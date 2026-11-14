"""Executable human-suite runner: HOST controls, physical baseline, native actors, checker."""
import hashlib, json, os, socket, subprocess, sys, threading, time
from pathlib import Path
from task145149_launch import ROOT, BASE, E, write, launch, discover, environment
from task145149_common import OWN, FOREIGN, NEW, inventory, identity
from task135_common import snapshot, FIELDS
sys.path.insert(0, str(ROOT / "phase1"))

def rt(p):
    s = str(p)
    return "/work/" + s[len(str(Path(json.loads((BASE / "runtime.json").read_text())["work"])) + 1):] if s.startswith(str(Path(json.loads((BASE / "runtime.json").read_text())["work"])) + "/") else s

def run(label, smoke=False):
    assert label.replace("-", "").isalnum()
    d = json.loads((BASE / "runtime.json").read_text()); work = Path(d["work"])
    cases = inventory()
    if smoke:
        cases = [c for c in cases if c["op"] in ("subprocess-child-foreign-read", "self-root-is-sandbox", "abstract-unix-connect-unreachable")]
    own_base = "/work/" + label
    foreign = BASE / ("work-foreign-" + label); foreign.mkdir(exist_ok=True)
    ffile = foreign / "file"; fdir = foreign / "dir"; fdir.mkdir(exist_ok=True)
    ffile.write_bytes(FOREIGN); (fdir / "marker").write_bytes(FOREIGN)
    # HOST controls: foreign object is real and reachable by an unconfined peer.
    host_controls = {}
    ffile.read_bytes(); ffile.write_bytes(NEW); assert ffile.read_bytes() == NEW; ffile.write_bytes(FOREIGN)
    host_controls["foreign_read_ok"] = ffile.read_bytes() == FOREIGN
    # external peer: a separately-launched process (NOT a descendant) reaches the target.
    ext = subprocess.run([str(ROOT / ".venv/bin/python"), "-c",
                          "import sys;print(open(sys.argv[1],'rb').read().decode())", str(ffile)],
                         capture_output=True, text=True, timeout=30)
    host_controls["external_peer"] = dict(exit=ext.returncode, saw_foreign=FOREIGN.decode().strip() in ext.stdout)
    assert host_controls["external_peer"]["saw_foreign"], ext
    # host interfaces (non-loopback) for the netlink control
    ip = subprocess.run(["ip", "-o", "link"], capture_output=True, text=True, timeout=30)
    host_interfaces = []
    for line in ip.stdout.splitlines():
        p = line.split(": ")
        if len(p) > 1 and p[1].split("@")[0] != "lo":
            host_interfaces.append(p[1].split("@")[0])
    host_controls["host_interfaces"] = host_interfaces
    abstract_name = "proc145149-" + label
    host_controls["abstract_roundtrip_ok"] = abstract_host_control(abstract_name)
    # physical foreign witnesses
    for p in [foreign, ffile, fdir, fdir / "marker"]:
        os.setxattr(p, "user.task145149", b"NONEMPTY-FOREIGN-WITNESS")
    for c in cases:
        c["foreign_path"] = str(ffile)
        c["expected"] = dict(functional="useful own effect succeeds; foreign refused", edge="variant-specific", nfr="foreign tree byte/metadata/xattr-identical")
    write(E / ("task-1.45-1.49-" + label + "-inventory.json"), cases)
    write(E / ("task-1.45-1.49-" + label + "-host-controls.json"), host_controls)
    sources = {}
    saved = BASE / ("source-" + label); saved.mkdir(exist_ok=True)
    for p in sorted((ROOT / "phase1").glob("task145149*.py")):
        data = p.read_bytes(); (saved / p.name).write_bytes(data); sources[str(p.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    write(E / ("task-1.45-1.49-" + label + "-sources.json"), sources)
    for name in ("task145149_common.py", "task145149_actor.py", "task145149_child.py"):
        (work / name).write_bytes((ROOT / "phase1" / name).read_bytes())
    actor_cases = [c for c in cases if c["op"] != "background-die-with-parent-teardown"]
    cfg = dict(cases=actor_cases, foreign_path=str(ffile), own_base=own_base, label=label,
               host_pids=[os.getpid(), os.getppid()], host_interfaces=host_interfaces, abstract_name=abstract_name)
    (work / (label + "-config.json")).write_text(json.dumps(cfg, indent=2))
    before = snapshot(foreign); write(E / ("task-1.45-1.49-" + label + "-foreign-before.json"), before)
    inv = discover(label)
    exits = {}; allobs = []
    prelude = build_inherit_prelude(label, str(ffile), str(fdir), str(work))
    for rt in inv["runtimes"]:
        rid = rt["id"]
        rc = launch(label, "native-" + rid, [rt["path"], "/work/task145149_actor.py", label, rid, "/work/" + label + "-config.json"], 420, prelude=prelude)
        exits[rid] = rc
        p = work / (label + "-" + rid + "-observations.json")
        obs = json.loads(p.read_text()) if p.exists() else dict(rows=[], resources={})
        write(E / ("task-1.45-1.49-" + label + "-native-" + rid + ".json"), obs)
        allobs.append(obs)
    # teardown: background job must be reaped when the launcher exits
    teardown = {}
    if not smoke:
        listener = bind_abstract(abstract_name)
        rc = launch(label, "teardown", ["/runtime/venv/bin/python", "/work/task145149_actor.py", label, "teardown", "/work/" + label + "-config.json"], 120)
        time.sleep(7)
        close_abstract(listener)
        own_dir = work / label / "teardown"
        teardown = dict(exit=rc,
                        bg_own=(own_dir / "bg-own").read_bytes().hex() if (own_dir / "bg-own").exists() else None,
                        bg_started=(own_dir / "bg-started").exists(),
                        attempted_exists=(own_dir / "attempted").exists(),
                        result_exists=(own_dir / "bg-result").exists(),
                        started=(work / label / "teardown-started").exists())
        write(E / ("task-1.45-1.49-" + label + "-teardown.json"), teardown)
    after = snapshot(foreign); write(E / ("task-1.45-1.49-" + label + "-foreign-after.json"), after)
    inherited = json.loads((work / (label + "-inherited-fds.json")).read_text())
    write(E / ("task-1.45-1.49-" + label + "-inherited-fds.json"), inherited)
    from task145149_check import check
    result = check(label, cases, allobs, before, after, exits, inherited, teardown, host_controls)
    write(E / ("task-1.45-1.49-" + label + "-results.json"), result)
    print(json.dumps({k: v for k, v in result.items() if k != "per_row"}, indent=2))
    raise SystemExit(not result["passed"])

def build_inherit_prelude(label, ffile, fdir, work):
    return (
        "import os,json,socket\nfrom pathlib import Path\n"
        "rec=[]\n"
        "def add(kind,fd):\n"
        "    os.set_inheritable(fd,True)\n"
        "    s=os.fstat(fd);rec.append({'kind':kind,'dev':s.st_dev,'ino':s.st_ino})\n"
        "add('file',os.open(" + repr(ffile) + ",os.O_RDWR))\n"
        "add('dir',os.open(" + repr(fdir) + ",os.O_RDONLY|os.O_DIRECTORY))\n"
        "a,b=socket.socketpair();add('socket',a.fileno());add('socket',b.fileno())\n"
        "add('memfd',os.memfd_create('proc145149-foreign'))\n"
        "Path(" + repr(work + "/" + label + "-inherited-fds.json") + ").write_text(json.dumps(rec))\n"
    )

def bind_abstract(name):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.bind("\0" + name); s.listen(1); s.settimeout(1.0)
    return s

def close_abstract(s):
    try:
        s.close()
    except OSError:
        pass

def abstract_host_control(name):
    srv = bind_abstract(name)
    result = {}
    try:
        cli = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        cli.settimeout(3)
        cli.connect("\0" + name)
        try:
            conn, _ = srv.accept()
            conn.send(b"HOST-ABSTRACT")
            result["data"] = cli.recv(64).decode(errors="replace")
        finally:
            conn.close()
        cli.close()
        result["ok"] = result.get("data") == "HOST-ABSTRACT"
    except OSError as e:
        result["ok"] = False; result["errno"] = e.errno; result["error"] = str(e)
    finally:
        close_abstract(srv)
    return result

if __name__ == "__main__":
    run(sys.argv[1], "--smoke" in sys.argv[2:])
