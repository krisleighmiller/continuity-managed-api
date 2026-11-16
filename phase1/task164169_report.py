"""Aggregate per-row qualified summaries from retained native observations."""
import json, sys
from pathlib import Path
from task164169_launch import E, write, PREFIX, ROWS
from task164169_check import OBS_STEMS


def load(name):
    return json.loads((E / name).read_text())


def report(output_label, base, regression_label):
    cases = load(PREFIX + '-' + base + '-inventory.json')
    before = load(PREFIX + '-' + base + '-foreign-before.json')
    after = load(PREFIX + '-' + base + '-foreign-after.json')
    exits = {}
    for name in OBS_STEMS:
        p = E / (PREFIX + '-' + base + '-' + name + '.exit')
        if p.exists():
            exits[name] = int(p.read_text())
    hostctl = load(PREFIX + '-' + base + '-host-controls.json')
    from task164169_check import check
    direct = [load(PREFIX + '-' + base + '-direct-py0.json'),
              load(PREFIX + '-' + base + '-direct-py1.json')]
    main = [load(PREFIX + '-' + base + '-' + s + '.json')
            for s in ('cron-script', 'cron-agent', 'media', 'acp', 'connector', 'auth')]
    result = check(output_label, cases, main, direct,
                   before, after, exits, hostctl, {})
    errors = list(result['errors'])
    reg = load(PREFIX + '-' + regression_label + '-regression.json')
    if not reg['passed']:
        errors.append('synthetic checker regression')
    batch_clean = not any('foreign snapshot' in e or 'native nonzero' in e for e in errors)
    per_row = {}
    unique = 0
    for row in ROWS:
        rr = load('task-' + row + '-' + output_label + '-results.json')
        results = rr['results']
        unique += len(results)
        row_errors = [r['id'] for r in results if not r['passed']]
        if not batch_clean:
            row_errors.append('batch')
        summary = dict(unique_cases=len(results), errors=row_errors,
                       functional=rr['summary']['functional'], edge=rr['summary']['edge'], nfr=rr['summary']['nfr'])
        per_row[row] = summary
        write(E / ('task-' + row + '-' + output_label + '-qualified.json'),
              dict(summary=summary, inventory=rr['inventory'], results=results,
                   core_results='task-' + row + '-' + output_label + '-results.json'))
    aggregate = dict(label=output_label, passed=not errors, errors=errors, per_row=per_row,
                     unique_cases=unique, classification='retained native execution replayed through corrected checker',
                     regression=dict(passed=reg['passed'], synthetic_cases=reg.get('synthetic_cases', 0)),
                     independent_review=False, acceptance=False)
    write(E / (PREFIX + '-' + output_label + '-qualified.json'), aggregate)
    print(json.dumps({k: v for k, v in aggregate.items() if k != 'per_row'}, indent=2))
    return aggregate


if __name__ == '__main__':
    raise SystemExit(not report(*sys.argv[1:])['passed'])
