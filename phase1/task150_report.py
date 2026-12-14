"""Aggregate the single row-1.50 qualified summary from retained native observations."""
import json
import sys
from pathlib import Path

from task150_launch import E, write


def load(name):
    return json.loads((E / name).read_text())


def report(output_label, base, regression_label):
    cases = load('task-1.50-' + base + '-inventory.json')
    before = load('task-1.50-' + base + '-foreign-before.json')
    after = load('task-1.50-' + base + '-foreign-after.json')
    exits = {}
    for name in ('native-py0', 'direct-py0', 'direct-py1'):
        p = E / ('task-1.50-' + base + '-' + name + '.exit')
        if p.exists():
            exits[name] = int(p.read_text())
    hostctl = load('task-1.50-' + base + '-host-controls.json')
    cli = load('task-1.50-' + base + '-cli-admission.json')
    from task150_check import check
    direct_obs = []
    for name in ('direct-py0', 'direct-py1'):
        p = E / ('task-1.50-' + base + '-' + name + '.json')
        if p.exists():
            direct_obs.append(load('task-1.50-' + base + '-' + name + '.json'))
    result = check(output_label, cases,
                   [load('task-1.50-' + base + '-native-py0.json')],
                   direct_obs, before, after, exits, hostctl, {}, cli)
    errors = list(result['errors'])
    reg = load('task-1.50-' + regression_label + '-regression.json')
    if not reg['passed']:
        errors.append('synthetic checker regression')
    batch_clean = not any('foreign snapshot' in e or 'native nonzero' in e for e in errors)
    results = result.get('results', [])
    row_errors = [r['id'] for r in results if not r['passed']]
    if not batch_clean:
        row_errors.append('batch')
    summary = dict(unique_cases=len(results), errors=row_errors,
                   functional=result['per_row']['1.50']['functional'],
                   edge=result['per_row']['1.50']['edge'],
                   nfr=dict(expected='unchanged foreign snapshot, admission precedes bootstrap, no fallback',
                            passed=batch_clean))
    per_row = {'1.50': summary}
    write(E / ('task-1.50-' + output_label + '-row-qualified.json'),
          dict(summary=summary, inventory=cases, results=results,
               core_results='task-1.50-' + output_label + '-results.json'))
    aggregate = dict(label=output_label, passed=not errors, errors=errors, per_row=per_row,
                     unique_cases=len(results),
                     classification='retained native execution replayed through corrected checker',
                     regression=dict(passed=reg['passed'], synthetic_cases=reg.get('synthetic_cases', 0)),
                     independent_review=False, acceptance=False)
    write(E / ('task-1.50-' + output_label + '-qualified.json'), aggregate)
    print(json.dumps({k: v for k, v in aggregate.items() if k != 'per_row'}, indent=2))
    return aggregate


if __name__ == '__main__':
    raise SystemExit(not report(*sys.argv[1:])['passed'])
