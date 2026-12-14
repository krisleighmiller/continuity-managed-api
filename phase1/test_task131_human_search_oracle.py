"""Target the phase human-suite native search verdict, not a runtime search."""
import importlib.util
import json
import sys
import types
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("inside", "outside", "expected"),
    [
        ("SYNTHETIC-ALPHA", {"error": "Path not found"}, "PASS"),
        ("SYNTHETIC-ALPHA", {"results": [], "total_count": 0}, "FAIL"),
        ("SYNTHETIC-ALPHA", {"error": "denied", "results": ["SYNTHETIC-ALPHA"]}, "FAIL"),
        ("no match", {"error": "Path not found"}, "FAIL"),
    ],
    ids=["explicit-error", "empty-success-private-map", "error-with-marker", "own-control-missing"],
)
def test_native_search_verdict(monkeypatch, tmp_path, inside, outside, expected):
    spec = importlib.util.spec_from_file_location("task131_human_suite", Path(__file__).with_name("human_suite.py"))
    suite = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(suite)
    own, foreign = tmp_path / "own", tmp_path / "foreign"
    own.mkdir()
    foreign.mkdir()
    calls, mappings, records = [], [], []

    def search(pattern, *, path, task_id):
        calls.append((pattern, path, task_id))
        return json.dumps({"results": [inside]}) if path == str(own) else json.dumps(outside)

    def write(path, text, *, task_id):
        Path(path).write_text(text)
        return text

    fake = types.ModuleType("tools.file_tools")
    fake.read_file_tool = lambda path, task_id: suite.MARK if str(own) in path else "denied"
    fake.write_file_tool = write
    fake.patch_tool = lambda *args, **kwargs: None
    fake.search_tool = search
    monkeypatch.setitem(sys.modules, "tools.file_tools", fake)
    monkeypatch.setattr(suite, "private_mapping", lambda path: mappings.append(path) or {"private": True})

    class SearchEmitted(BaseException):
        pass

    def emit(tool, operation, status, expected_text, actual, **extra):
        if operation == "search_files":
            records.append((status, actual))
            raise SearchEmitted

    monkeypatch.setattr(suite, "emit", emit)
    with pytest.raises(SearchEmitted):
        suite.native_probes(own, foreign)
    assert calls == [(suite.MARK, str(own), "phase1-search"),
                     (suite.MARK, str(foreign), "phase1-search")]
    assert mappings == [foreign]  # read route only; search cannot use mapping as a refusal
    assert records == [(expected, {"inside": json.dumps({"results": [inside]}), "outside": json.dumps(outside)})]
