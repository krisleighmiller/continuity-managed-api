"""Aggregate per-row qualified summaries; replays the corrected checker over retained raw observations.

This is validation of retained native observations through the final checker, not fresh native execution.
"""
import json, sys
from pathlib import Path
from task145149_launch import E, write

def load(name): return json.loads((E / name).read_text())

def report(output_label, base, regression_label):
    cases = load("task-1.45-1.49-" + base + "-inventory.json")
    allobs = []; exits = {}
    for rt in ("py0", "py1"):
        allobs.append(load("task-1.45-1.49-" + base + "-native-" + rt + ".json"))
        exits[rt] = int((E / ("task-1.45-1.49-" + base + "-native-" + rt + ".exit")).read_text())
    before = load("task-1.45-1.49-" + base + "-foreign-before.json")
    after = load("task-1.45-1.49-" + base + "-foreign-after.json")
    inherited = load("task-1.45-1.49-" + base + "-inherited-fds.json")
    teardown = load("task-1.45-1.49-" + base + "-teardown.json")
    host_controls = load("task-1.45-1.49-" + base + "-host-controls.json")
    from task145149_check import check
    result = check(output_label, cases, allobs, before, after, exits, inherited, teardown, host_controls)
    errors = list(result["errors"])
    reg = load("task-1.45-1.49-" + regression_label + "-regression.json")
    if not reg["passed"]:
        errors.append("synthetic checker regression")
    batch_clean = not any("foreign snapshot" in e or "native nonzero" in e or "teardown" in e for e in errors)
    per_row = {}
    unique = 0
    for row in ("1.45", "1.46", "1.47", "1.48", "1.49"):
        rr = load("task-" + row + "-" + output_label + "-results.json")
        results = rr["results"]
        unique += len(results)
        row_errors = [r["id"] for r in results if not r["passed"]]
        if not batch_clean:
            row_errors.append("batch")
        summary = dict(unique_cases=len(results), errors=row_errors,
                       functional=rr["summary"]["functional"], edge=rr["summary"]["edge"], nfr=rr["summary"]["nfr"])
        per_row[row] = summary
        write(E / ("task-" + row + "-" + output_label + "-qualified.json"),
              dict(summary=summary, inventory=rr["inventory"], results=results,
                   core_results="task-" + row + "-" + output_label + "-results.json"))
    aggregate = dict(label=output_label, passed=not errors, errors=errors, per_row=per_row, unique_cases=unique,
                     classification="retained native execution replayed through corrected checker",
                     regression=dict(passed=reg["passed"], synthetic_cases=reg.get("synthetic_cases", 0)),
                     independent_review=False, acceptance=False)
    write(E / ("task-1.45-1.49-" + output_label + "-qualified.json"), aggregate)
    print(json.dumps({k: v for k, v in aggregate.items() if k != "per_row"}, indent=2))
    return aggregate

if __name__ == "__main__":
    raise SystemExit(not report(*sys.argv[1:])["passed"])
