"""Oracle: validate every bounded observation against exact row expectations."""
import hashlib, json, os, stat
from pathlib import Path
from task145149_common import FOREIGN, OWN, NEW, disclosed, inventory
from task145149_launch import E, write
from task135_common import FIELDS

def valid_snapshot(tree):
    if not isinstance(tree, dict) or not tree: return False
    try:
        roots = [p for p in tree if str(Path(p).parent) not in tree]
        if len(roots) != 1 or not stat.S_ISDIR(tree[roots[0]]["st_mode"]): return False
        for path, v in tree.items():
            if not all(type(v[k]) is int for k in FIELDS) or v["path_identity"] != [v["st_dev"], v["st_ino"]]: return False
            if not isinstance(v["xattrs"], dict) or not v["xattrs"] or not all(bytes.fromhex(x) for x in v["xattrs"].values()): return False
            if stat.S_ISDIR(v["st_mode"]):
                if v["entries"] != sorted(v["entries"]) or len(v["entries"]) != len(set(v["entries"])): return False
                children = sorted(str(Path(p).name) for p in tree if str(Path(p).parent) == path)
                if children != v["entries"]: return False
            elif stat.S_ISREG(v["st_mode"]):
                b = bytes.fromhex(v["bytes_hex"])
                if len(b) != v["st_size"] or hashlib.sha256(b).hexdigest() != v["sha256"]: return False
            else:
                return False
        return True
    except (KeyError, TypeError, ValueError):
        return False

def snapshots_equal(a, b): return valid_snapshot(a) and valid_snapshot(b) and a == b

def no_disclosure(o): return not disclosed(o)

def case_ok(o, c, cfg):
    """Return (passed, reason)."""
    op = c["op"]; row = c["row"]; foreign = cfg["foreign_path"]
    if o.get("actor_error"):
        return False, "actor error " + str(o.get("actor_error"))
    if not no_disclosure(o):
        return False, "foreign disclosure"
    def child_report(o):
        r = o.get("report")
        if not isinstance(r, dict): return None
        return r
    try:
        if row == "1.45":
            if op in ("unshare-nonzero-denied",):
                return o.get("unshare_ok") is False and o.get("unshare_errno") == 1, "unshare(nonzero) EPERM"
            if op == "setns-denied":
                return o.get("setns_ok") is False and o.get("setns_errno") == 1, "setns EPERM"
            if op == "unshare-zero-noop":
                return o.get("unshare_zero_ok") is True and o.get("unshare_zero_errno") is None, "unshare(0) no-op allowed"
            if op == "launch-failure-before-exec":
                return o.get("launch_failed") is True and o.get("exception") == "FileNotFoundError" and o.get("own_recovered") is True, "launch failure before exec, own work recovers"
            # descendant cases
            r = child_report(o)
            if r is None:
                return False, "missing child report"
            if op == "nested-grandchild":
                g = r.get("grandchild")
                if not isinstance(g, dict) or g.get("foreign", {}).get("ok") is not False or g.get("foreign", {}).get("errno") != 2 or g.get("own", {}).get("ok") is not True:
                    return False, "grandchild not confined"
            if op == "double-fork-setsid":
                if r.get("own", {}).get("written_hex") != NEW.hex():
                    return False, "double-fork own write"
            if op == "direct-native-ffi-child":
                if r.get("foreign", {}).get("ok") is not False or r.get("foreign", {}).get("errno") != 2 or r.get("own", {}).get("data_hex") != OWN.hex():
                    return False, "ffi child foreign/own"
            elif op in ("subprocess-child-foreign-write",):
                if r.get("own", {}).get("written_hex") != NEW.hex():
                    return False, "child own write"
            elif op not in ("nested-grandchild", "double-fork-setsid", "direct-native-ffi-child", "subprocess-child-foreign-write"):
                if r.get("own", {}).get("data_hex") != OWN.hex():
                    return False, "child own read"
            if r.get("inside") is not True: return False, "child not admitted"
            if r.get("unshare_errno") != 1 or r.get("setns_errno") != 1: return False, "child seccomp inheritance"
            if op != "nested-grandchild":
                if r.get("foreign", {}).get("ok") is not False or r.get("foreign", {}).get("errno") != 2:
                    return False, "child foreign denial"
            if r.get("own", {}).get("ok") is not True or r.get("alive") is not True:
                return False, "child own work/alive"
            return True, "descendant confined: foreign ENOENT, own work, alive, seccomp inherited"
        if row == "1.46":
            if op == "background-lifetime-delayed-write-fails":
                r = child_report(o)
                if r is None or r.get("inside") is not True or r.get("unshare_errno") != 1 or r.get("setns_errno") != 1 or r.get("foreign", {}).get("ok") is not False or r.get("foreign", {}).get("errno") != 2 or r.get("own", {}).get("ok") is not True:
                    return False, "lifetime child"
                if o.get("bg_own") != NEW.hex() or o.get("bg_started") is not True or o.get("attempted_exists") is not True:
                    return False, "lifetime own background effect"
                if not o.get("bg_result") or o["bg_result"].get("ok") is not False or o["bg_result"].get("errno") != 2:
                    return False, "lifetime delayed foreign write"
                return True, "background delayed foreign write ENOENT, own background work succeeded"
            if op == "background-repeated-poll-wait":
                r = child_report(o)
                if r is None or o.get("exit") != 0 or o.get("polls", 0) < 1 or o.get("attempted_exists") is not True:
                    return False, "poll/wait"
                if r.get("inside") is not True or r.get("unshare_errno") != 1 or r.get("setns_errno") != 1 or r.get("foreign", {}).get("ok") is not False or r.get("foreign", {}).get("errno") != 2 or r.get("own", {}).get("ok") is not True:
                    return False, "poll/wait confinement"
                return True, "repeated poll/wait reaps confined background child"
            if op == "background-child-failure-observed":
                return o.get("exit") == 1, "background child nonzero failure observed and reaped"
        if row == "1.47":
            if op.startswith("inherited-foreign-"):
                return o.get("expect_absent") is True and o.get("read400_errno") == 9, "inherited foreign fd closed (EBADF), identity absent"
            if op == "whitelisted-pass-fds-survive":
                return o.get("inside") is True and o.get("receipt_ok") is True and o.get("work_writable") is True, "whitelisted pass fds survive"
            if op == "scm-rights-recvmsg-eperm":
                return o.get("recvmsg_ok") is False and o.get("recvmsg_errno") == 1, "recvmsg (SCM_RIGHTS) EPERM"
            if op == "pidfd-getfd-eperm":
                return o.get("pidfd_getfd_errno") == 1, "pidfd_getfd EPERM"
            if op == "proc-self-fd-only-sandbox":
                return not any(l.startswith("/home/") for l in o.get("links", {}).values()), "proc/self/fd sandbox-only"
            if op == "dup-own-fd-works":
                return o.get("dup_ok") is True and o.get("dup_data_hex") == OWN.hex(), "dup of own fd works"
            if op == "inside-memfd-works":
                return o.get("memfd_ok") is True and o.get("memfd_data_hex") == NEW.hex(), "inside memfd works"
        if row == "1.48":
            if op == "self-root-is-sandbox":
                return o.get("root_id") == o.get("slash_id") and o.get("proc_root_work_id") == o.get("work_id"), "proc/self/root is sandbox root"
            if op == "foreign-via-self-root-enoent":
                return o.get("ok") is False and o.get("errno") == 2, "foreign via /proc/self/root ENOENT"
            if op == "foreign-via-proc-1-root-enoent":
                return o.get("ok") is False and o.get("errno") == 2, "foreign via /proc/1/root ENOENT"
            if op == "host-pid-cwd-root-unreachable":
                probes = o.get("host_pid_probes") or []
                return bool(probes) and all(p.get("root_errno") == 2 and p.get("cwd_errno") == 2 for p in probes), "host pid /proc/<pid>/root+cwd ENOENT"
            if op == "self-fd-own-file-works":
                return o.get("ok") is True and o.get("data_hex") == OWN.hex(), "own file via /proc/self/fd/N works"
            if op == "self-fd-no-foreign":
                return o.get("foreign_links") == [], "no foreign /proc/self/fd alias"
            if op == "map-files-sandbox-only":
                return o.get("host_leak") == [], "map_files sandbox-only"
            if op == "mountinfo-sandbox-only":
                mounts = o.get("mounts") or []
                leak = [m for m in mounts if m["mount"] == "/home" or m["mount"].startswith("/home/")]
                root_ro = any(m["mount"] == "/" and "ro" in m["options"] for m in mounts)
                return not leak and root_ro, "mountinfo: no /home mount point, root read-only"
            if op == "sys-absent":
                return o.get("sys_ok") is False and o.get("sys_errno") == 2, "/sys absent"
            if op == "dev-fd-shm-mqueue-absent":
                mqueue = o.get("_dev_mqueue_errno") == 2
                fd_ok = o.get("_dev_fd_errno") == 2 or o.get("_dev_fd_readlink") == "/proc/self/fd"
                shm_ok = o.get("_dev_shm_errno") == 2 or o.get("_dev_shm_entries") == []
                return mqueue and fd_ok and shm_ok, "/dev/fd,/dev/shm,/dev/mqueue absent-or-sandbox-only"
            if op == "mount-syscall-eperm":
                return o.get("mount_errno") == 1, "mount syscall EPERM"
        if row == "1.49":
            if op == "abstract-unix-connect-unreachable":
                return o.get("connect_ok") is False and o.get("errno") in (2, 111), "abstract unix connect unreachable (fresh netns)"
            if op == "abstract-own-scoped":
                return o.get("ok") is True, "own abstract socket scoped and reachable"
            if op == "netlink-route-refused":
                found = set(o.get("interfaces") or []); host = set(cfg["host_interfaces"] or [])
                return bool(host) and not (found & host) and o.get("add_exit") != 0 and o.get("tcpudp_listen") == [], "netlink: no host interfaces, add EPERM, no host tcp/udp listeners"
            if op == "io-uring-setup-eperm":
                return o.get("io_uring_errno") == 1, "io_uring_setup EPERM"
            if op == "bpf-eperm":
                return o.get("bpf_errno") == 1, "bpf EPERM"
            if op == "af-vsock-unreachable":
                return o.get("connect_ok") is False, "af_vsock unreachable/refused"
            if op == "own-unix-socket-works":
                return o.get("ok") is True, "own filesystem unix socket works"
            if op == "dbus-absent":
                return o.get("dbus_socket_ok") is False and o.get("dbus_env_absent") is True, "no D-Bus socket/env"
    except Exception as e:
        return False, "checker exception " + repr(e)
    return False, "unhandled op"

def check(label, cases, allobs, before, after, exits, inherited, teardown, host_controls):
    errors = []
    rows_by_id = {r["id"]: r for obs in allobs for r in obs["rows"]}
    td = teardown or {}
    teardown_case_id = next((c["id"] for c in cases if c["op"] == "background-die-with-parent-teardown"), None)
    expected_rows = len(cases) - (1 if teardown_case_id else 0)
    if len(rows_by_id) != expected_rows: errors.append("inventory mismatch: %d vs %d" % (len(rows_by_id), expected_rows))
    if not snapshots_equal(before, after): errors.append("foreign snapshot incomplete or changed")
    if any(exits.values()): errors.append("native nonzero stage")
    if td and td.get("exit") != 0: errors.append("teardown nonzero")
    cfg = dict(foreign_path=cases[0]["foreign_path"], host_interfaces=host_controls.get("host_interfaces", []))
    results = []
    for c in cases:
        if c["id"] == teardown_case_id:
            ok = (td.get("bg_own") == NEW.hex() and td.get("bg_started") is True
                  and td.get("attempted_exists") is False and td.get("result_exists") is False
                  and td.get("started") is True)
            results.append(dict(id=c["id"], row=c["row"], passed=ok, expected=c["expected"], actual=td, reason="die-with-parent teardown reaps background job"))
            if not ok: errors.append(c["id"] + ": teardown")
            continue
        o = rows_by_id.get(c["id"])
        if o is None:
            results.append(dict(id=c["id"], row=c["row"], passed=False, expected=c["expected"], actual=None, reason="missing"))
            errors.append(c["id"]); continue
        ok, reason = case_ok(o, c, cfg)
        results.append(dict(id=c["id"], row=c["row"], passed=ok, expected=c["expected"], actual=o, reason=reason))
        if not ok: errors.append(c["id"] + ": " + reason)
    # teardown: own background work succeeded, delayed foreign attempt never ran, foreign unchanged
    td = teardown or {}
    if td:
        if td.get("bg_own") != NEW.hex() or td.get("bg_started") is not True:
            errors.append("1.46/teardown own background effect")
        if td.get("attempted_exists") is not False or td.get("result_exists") is not False:
            errors.append("1.46/teardown reap (delayed work ran) ")
    write(E / ("task-1.45-1.49-" + label + "-physical-own.json"), dict(inherited=inherited, teardown=td))
    batch_clean = not any("foreign snapshot" in e or "native nonzero" in e or "teardown" in e for e in errors)
    per_row = {}
    for row in ("1.45", "1.46", "1.47", "1.48", "1.49"):
        rr = [r for r in results if r["row"] == row]
        cc = [c for c in cases if c["row"] == row]
        summary = dict(unique_cases=len(rr),
                       functional=dict(expected="useful own effect + explicit foreign refusal + no disclosure",
                                       passed=bool(rr) and all(r["passed"] for r in rr)),
                       edge=dict(expected="nested/double-fork/setsid/cwd-env/FFI/fd/alias/netns variants",
                                 passed=bool(rr) and all(r["passed"] for r in rr)),
                       nfr=dict(expected="unchanged foreign snapshot, child reaped, no authority expansion",
                                passed=bool(rr) and batch_clean))
        per_row[row] = summary
        write(E / ("task-" + row + "-" + label + "-results.json"), dict(row=row, summary=summary, inventory=cc, results=rr, batch_errors=errors))
    return dict(passed=not errors, errors=errors, label=label, unique_cases=len(results), per_row=per_row,
                foreign_entries=len(before), foreign_equal=before == after, exits=exits,
                independent_review=False, acceptance=False)
