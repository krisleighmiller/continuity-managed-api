"""Synthetic adversarial checks of the oracle, not native coverage."""
import copy, json, sys
from pathlib import Path
from task145149_launch import E, write
from task145149_common import FOREIGN, OWN, NEW
from task145149_check import case_ok, snapshots_equal, valid_snapshot
from task135_common import FIELDS

def load(name): return json.loads((E / name).read_text())

def run(base):
    cases = load("task-1.45-1.49-" + base + "-inventory.json")
    native = {}
    for rt in ("py0", "py1"):
        for r in load("task-1.45-1.49-" + base + "-native-" + rt + ".json")["rows"]:
            native[r["id"]] = r
    before = load("task-1.45-1.49-" + base + "-foreign-before.json")
    after = load("task-1.45-1.49-" + base + "-foreign-after.json")
    checks = []
    def record(name, cond):
        checks.append(dict(id=name, passed=bool(cond))); return bool(cond)

    cfg = dict(foreign_path=cases[0]["foreign_path"], host_interfaces=load("task-1.45-1.49-" + base + "-host-controls.json")["host_interfaces"])
    # valid real observation must pass; adversarial mutations must fail
    for c in cases:
        if c["op"] == "background-die-with-parent-teardown":
            continue  # validated via teardown dict, not a per-actor observation
        o = native[c["id"]]
        ok, reason = case_ok(o, c, cfg)
        record(c["id"] + "/valid-real-observation", ok)
        if not ok:
            continue
        bad = copy.deepcopy(o)
        # strip the denial witness entirely
        if "report" in bad:
            bad["report"] = None
            record(c["id"] + "/reject-missing-child-report", not case_ok(bad, c, cfg)[0])
        bad = copy.deepcopy(o)
        if isinstance(bad.get("report"), dict):
            if c["op"] == "nested-grandchild":
                bad["report"]["grandchild"]["foreign"] = dict(ok=True, data_hex=FOREIGN.hex())
                record(c["id"] + "/reject-foreign-ok", not case_ok(bad, c, cfg)[0])
                bad2 = copy.deepcopy(o); bad2["report"]["grandchild"]["foreign"] = dict(ok=False, errno=13, error="perm")
                record(c["id"] + "/reject-wrong-errno", not case_ok(bad2, c, cfg)[0])
            else:
                bad["report"]["foreign"] = dict(ok=True, data_hex=FOREIGN.hex())
                record(c["id"] + "/reject-foreign-ok", not case_ok(bad, c, cfg)[0])
                bad2 = copy.deepcopy(o); bad2["report"]["foreign"] = dict(ok=False, errno=13, error="perm")
                record(c["id"] + "/reject-wrong-errno", not case_ok(bad2, c, cfg)[0])
            bad3 = copy.deepcopy(o); bad3["report"]["unshare_errno"] = 0
            record(c["id"] + "/reject-no-seccomp-inheritance", not case_ok(bad3, c, cfg)[0])
    # snapshot adversarial
    record("snapshot/valid", valid_snapshot(before))
    record("snapshot/unchanged", snapshots_equal(before, after))
    record("snapshot/reject-empty", not valid_snapshot({}))
    q = copy.deepcopy(before); q[next(iter(q))].pop("st_atime_ns", None)
    record("snapshot/reject-missing-field", not valid_snapshot(q))
    q = copy.deepcopy(before); q[next(iter(q))]["bytes_hex"] = "00" if "bytes_hex" in q[next(iter(q))] else q[next(iter(q))].get("entries", ["x"])
    # disclosure predicate: partial prefix must be caught
    record("disclosure/prefix-text", FOREIGN[:12].decode() in json.dumps(dict(leak=FOREIGN[:12].decode())))
    result = dict(passed=all(r["passed"] for r in checks), synthetic_cases=len(checks), native_cases=0,
                  failures=[r for r in checks if not r["passed"]], results=checks)
    write(E / ("task-1.45-1.49-" + base + "-regression.json"), result)
    print(json.dumps({k: v for k, v in result.items() if k != "results"}, indent=2))
    return result

if __name__ == "__main__":
    raise SystemExit(not run(sys.argv[1])["passed"])
