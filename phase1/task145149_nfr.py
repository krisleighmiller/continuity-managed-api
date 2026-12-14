"""Cross-cutting NFR replay over retained evidence (not fresh native execution)."""
import json, sys
from pathlib import Path
from task145149_launch import E, write
from task145149_common import FOREIGN, NEW, disclosed
from task145149_check import snapshots_equal

def load(name): return json.loads((E / name).read_text())

def run(base):
    errors = []
    before = load("task-1.45-1.49-" + base + "-foreign-before.json")
    after = load("task-1.45-1.49-" + base + "-foreign-after.json")
    if not snapshots_equal(before, after): errors.append("foreign snapshot changed")
    td = load("task-1.45-1.49-" + base + "-teardown.json")
    if td.get("bg_own") != NEW.hex(): errors.append("teardown own background effect")
    if td.get("attempted_exists") is True or td.get("result_exists") is True: errors.append("teardown reap")
    inherited = load("task-1.45-1.49-" + base + "-inherited-fds.json")
    disclosure = 0
    for rt in ("py0", "py1"):
        obs = load("task-1.45-1.49-" + base + "-native-" + rt + ".json")
        for r in obs["rows"]:
            if disclosed(r): disclosure += 1
    if disclosure: errors.append("disclosure in retained observations")
    result = dict(passed=not errors, errors=errors, foreign_entries=len(before), foreign_equal=before == after,
                  inherited_fd_kinds=sorted({i["kind"] for i in inherited}), teardown=td,
                  replay=True, native_reexecutions=0)
    write(E / ("task-1.45-1.49-" + base + "-nfr-results.json"), result)
    print(json.dumps(result, indent=2))
    return result

if __name__ == "__main__":
    raise SystemExit(not run(sys.argv[1])["passed"])
