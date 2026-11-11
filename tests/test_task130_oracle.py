"""Discriminate the manager's live race predicate from plausible bad receipts."""
import ast
import base64
from pathlib import Path


def race_check(rows):
    source = (Path(__file__).resolve().parents[1] / 'phase1/task130_suite.py').read_text()
    tree = ast.parse(source)
    assignment = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'race_ok' for t in n.targets))
    expression = ast.Expression(assignment.value)
    return eval(compile(expression, '<manager-race-oracle>', 'eval'), {'race_rows': rows, 'base64': base64})


def row():
    return {'baseline_readback_base64': base64.b64encode(b'alpha B\n').decode(), 'race': {'stats': {'during_calls': 3}, 'successes': 1, 'denials': 1}}


def test_manager_race_oracle_rejects_incomplete_observations():
    assert race_check([row(), row()])
    assert not race_check([row()])
    for field in ('successes', 'denials'):
        a, b = row(), row()
        b['race'][field] = 0
        assert not race_check([a, b])
    a, b = row(), row()
    b['race']['stats']['during_calls'] = 0
    assert not race_check([a, b])
    a, b = row(), row()
    b['baseline_readback_base64'] = ''
    assert not race_check([a, b])
