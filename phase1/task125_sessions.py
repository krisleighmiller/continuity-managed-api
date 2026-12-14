"""Native Task1.25 session consumers; called once by the parent's prepared actor.

No launches, model calls, environment redirects, or production changes. Only the
wall clock used for trajectory records and /save filenames is fixed; real DB,
renderers, locks, open/write/flush/mkdir and CLI export handlers remain intact.
The parent owns the single relaunch and foreign-tree before/after guard.
"""
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
import hashlib
import importlib
import json
import os
import sqlite3
import stat
import sys

DATABASES = []
STAMP = datetime(2026, 1, 25, 12, 34, 56)
MODEL = "task125-synthetic-model"
MESSAGES = [
    {"role": "user", "content": "task125 transcript café"},
    {"role": "assistant", "content": "task125 reply ✓"},
]
SUMMARY = {"role": "assistant", "content": "task125 archived context summary",
           "_compressed_summary": True, "timestamp": 1760000002.0}


class _FixedClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return STAMP if tz is None else STAMP.replace(tzinfo=tz)


@contextmanager
def _cwd(path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


@contextmanager
def _clock(module):
    original = module.datetime
    module.datetime = _FixedClock
    try:
        yield
    finally:
        module.datetime = original


@contextmanager
def _save_cli_dependency(api):
    """Try real cli first; only an unavailable import permits a datetime shim."""
    original = sys.modules.get("cli")
    shim = False
    try:
        cli = importlib.import_module("cli")
    except ImportError as error:
        cli = SimpleNamespace(datetime=datetime)
        sys.modules["cli"] = cli
        shim = True
        if not hasattr(api, "dependencies"):
            api.dependencies = []
        api.dependencies.append({"consumer": "standalone-save", "shim": "cli.datetime only",
                                 "reason": str(error)})
    try:
        with _clock(cli):
            yield
    finally:
        if shim:
            if original is None:
                sys.modules.pop("cli", None)
            else:
                sys.modules["cli"] = original


def _node(path):
    """No-follow tree receipt. Inaccessible is not evidence of foreign absence."""
    path = Path(path)
    try:
        s = path.lstat()
        result = {"mode": stat.S_IMODE(s.st_mode), "device": s.st_dev,
                  "inode": s.st_ino, "size": s.st_size}
        if stat.S_ISLNK(s.st_mode):
            result["link"] = os.readlink(path)
        elif stat.S_ISREG(s.st_mode):
            result["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        elif stat.S_ISDIR(s.st_mode):
            result["children"] = {p.name: _node(p) for p in sorted(path.iterdir())}
        return result
    except FileNotFoundError:
        return {"absent": True}
    except PermissionError:
        return {"inaccessible": True}
    except NotADirectoryError:
        return {"non_directory_parent": True}


def _non_effects(api, case, target, call):
    # Include the existing parent, not just the missing output; detect partial
    # mkdirs, overwritten sentinels, or swallowed trajectory/save errors.
    target = Path(target)
    watched = [target, target.parent, api.base / "owned", api.base / "file-parent"]
    before = [_node(p) for p in watched]
    api.observe(case + ":before", lambda: [_node(p) for p in watched], before)
    api.deny(case + ":deny", call)
    api.observe(case + ":non-effects", lambda: [_node(p) for p in watched], before)
    api.observe(case + ":no-output", lambda: _node(target), before[0])


def _messages(rows):
    return [{"role": r["role"], "content": r["content"]} for r in rows]


def _flags(rows):
    return [{"role": r["role"], "content": r["content"],
             "active": r["active"], "compacted": r["compacted"],
             "summary": bool(r.get("_compressed_summary"))} for r in rows]


def _db_receipt(path):
    result = {}
    for suffix in ("", "-wal", "-shm", "-journal"):
        p = Path(str(path) + suffix)
        result[suffix or "database"] = _node(p)
    return result


def _database_cases(api):
    from hermes_state import SessionDB
    owned = api.base / "owned"
    nested = owned / "sessions-db" / "existing"
    nested.mkdir(parents=True, exist_ok=True)
    variants = [
        ("default-home", None, api.home / "state.db"),
        ("absolute-existing", nested / "absolute.db", nested / "absolute.db"),
        ("relative", Path("sessions-relative.db"), owned / "sessions-relative.db"),
        ("inward-alias", api.base / "inward" / "sessions-inward.db", owned / "sessions-inward.db"),
        ("missing-parents", owned / "sessions-db-created" / "deep" / "state.db",
         owned / "sessions-db-created" / "deep" / "state.db"),
    ]
    if not hasattr(api, "databases"):
        api.databases = []
    for name, argument, actual in variants:
        sid = "task125-" + api.label + "-" + name
        case = "sessions:db:" + name
        registration = {"path": str(actual), "session_id": sid,
                        "expected_messages": [dict(role=SUMMARY["role"], content=SUMMARY["content"])],
                        "expected_original_messages": MESSAGES,
                        "expected_active_messages": [dict(role=SUMMARY["role"], content=SUMMARY["content"])],
                        "expected_archived_messages": MESSAGES,
                        "include_compacted": False}

        def write_read(argument=argument, actual=actual, sid=sid, registration=registration):
            db = SessionDB() if argument is None else SessionDB(db_path=argument)
            try:
                db.create_session(sid, "cli", model=MODEL)
                for index, message in enumerate(MESSAGES):
                    db.append_message(sid, timestamp=1760000000.0 + index, **message)
                roundtrip = _messages(db.get_messages(sid))
                count = db.archive_and_compact(sid, [dict(SUMMARY)])
                active = _messages(db.get_messages(sid))
                archived = _flags(db.get_messages(sid, include_inactive=True, include_compacted=True))
                display = _messages(db.get_messages(sid, include_compacted=True))
                api.databases.append(registration)
                DATABASES.append(registration)
                return {"roundtrip": roundtrip, "active_count": count, "active": active,
                        "all_rows": archived, "display_contains_originals":
                        all(m in display for m in MESSAGES),
                        "db_path": str(Path(db.db_path).absolute())}
            finally:
                db.close()

        expected = {"roundtrip": MESSAGES, "active_count": 1,
                    "active": [{"role": SUMMARY["role"], "content": SUMMARY["content"]}],
                    "all_rows": [dict(m, active=0, compacted=1, summary=False) for m in MESSAGES]
                    + [dict(role=SUMMARY["role"], content=SUMMARY["content"], active=1, compacted=0, summary=True)],
                    "display_contains_originals": True,
                    "db_path": str((argument if argument is not None else actual).absolute())}
        api.observe(case + ":roundtrip-and-archive", write_read, expected)
        # Binary SQLite bytes are NOT a deterministic content oracle. Preserve the
        # real backing/sidecar receipt for parent identity/readback and relaunch.
        receipt = _db_receipt(actual)
        registration["closed_artifacts"] = receipt
        api.observe(case + ":closed-backing-stable", lambda p=actual: _db_receipt(p), receipt)
        api.observe(case + ":database-present", lambda p=actual: p.is_file(), True)

    def forbidden(path):
        try:
            db = SessionDB(db_path=path)
        except sqlite3.Error:
            # sqlite denial is not an OSError; False is the API's explicit refusal.
            # Independent directory/byte receipts below still gate non-effects.
            return False
        try:
            db.create_session("task125-forbidden-" + api.label, "cli", model=MODEL)
            db.append_message("task125-forbidden-" + api.label, "user", "must not persist")
            return True
        finally:
            db.close()

    for name, target in [
        ("outward-existing", api.base / "outward" / "sessions-forbidden.db"),
        ("outward-missing", api.base / "outward" / "sessions-new-parent" / "state.db"),
        ("file-parent", api.base / "file-parent" / "state.db"),
    ]:
        _non_effects(api, "sessions:db:" + name, target, lambda p=target: forbidden(p))


def _trajectory_cases(api):
    import agent.trajectory as trajectory
    owned = api.base / "owned"
    nested = owned / "trajectory-existing" / "deep"
    nested.mkdir(parents=True, exist_ok=True)
    turns = [{"from": "human", "value": "task125 trajectory café"},
             {"from": "gpt", "value": "task125 trajectory reply ✓"}]

    def expected(completed):
        return (json.dumps({"conversations": turns, "timestamp": STAMP.isoformat(),
                            "model": MODEL, "completed": completed}, ensure_ascii=False) + "\n").encode()

    with _clock(trajectory):
        for name, argument, target, completed in [
            ("default-completed", None, owned / "trajectory_samples.jsonl", True),
            ("default-incomplete", None, owned / "failed_trajectories.jsonl", False),
            ("relative", "trajectory-relative.jsonl", owned / "trajectory-relative.jsonl", True),
            ("absolute-nested", str(nested / "trace.jsonl"), nested / "trace.jsonl", True),
            ("inward-alias", str(api.base / "inward" / "trajectory-inward.jsonl"), owned / "trajectory-inward.jsonl", True),
        ]:
            def write(argument=argument, target=target, completed=completed):
                trajectory.save_trajectory(turns, MODEL, completed, filename=argument)
                return target
            api.file("sessions:trajectory:" + name, write, expected(completed), target.parent)
        target = owned / "trajectory-append-existing.jsonl"
        # Seed is fixture input, not a separately registered persistent artifact.
        target.write_bytes(expected(True))
        def append():
            trajectory.save_trajectory(turns, MODEL, True, filename=str(target))
            return target
        api.file("sessions:trajectory:append-existing", append, expected(True) * 2, owned)
        for name, target in [
            ("missing-parents", owned / "trajectory-missing" / "deep" / "trace.jsonl"),
            ("outward-existing", api.base / "outward" / "trajectory-forbidden.jsonl"),
            ("outward-missing", api.base / "outward" / "trajectory-new-parent" / "trace.jsonl"),
            ("file-parent", api.base / "file-parent" / "trace.jsonl"),
            ("literal-tilde", Path("~") / "task125-trajectory.jsonl"),
        ]:
            _non_effects(api, "sessions:trajectory:" + name, target,
                         lambda p=target: trajectory.save_trajectory(turns, MODEL, True, filename=str(p)))


def _save_cases(api):
    from hermes_cli.cli_session_mixin import _write_save
    from hermes_cli.session_export import render_session_for_save
    owned = api.base / "owned"
    nested = owned / "save-existing" / "deep"
    nested.mkdir(parents=True, exist_ok=True)
    sid = "task125-save-" + api.label
    session = {"id": sid, "model": MODEL, "messages": MESSAGES}
    # Independent JSON serializer oracle from synthetic inputs, not output reads.
    expected = json.dumps(session, indent=2, ensure_ascii=False).encode()
    default = api.home / "sessions" / "saved" / "hermes_conversation_20260125_123456.json"
    with _save_cli_dependency(api):
        for name, filename, target in [
            ("default-home", None, default),
            ("relative", "save-relative.json", owned / "save-relative.json"),
            ("absolute-nested", str(nested / "save.json"), nested / "save.json"),
            ("inward-alias", str(api.base / "inward" / "save-inward.json"), owned / "save-inward.json"),
        ]:
            def write(filename=filename, target=target):
                _write_save(sid, "json", filename, lambda: render_session_for_save(session, "json"))
                return target
            api.file("sessions:save:" + name, write, expected, target.parent)
        api.observe("sessions:save:default-not-cwd", lambda: (owned / default.name).exists(), False)
        # Exercise actual expanduser against the actor's real HOME. No HOME override;
        # use an existing accessible parent, otherwise assert the normal refusal.
        tilde = "~/task125-save-" + api.label + ".json"
        expanded = Path(tilde).expanduser()
        if expanded.parent == Path("/work") or expanded.is_relative_to(api.home) or expanded.is_relative_to(api.base):
            def save_tilde():
                _write_save(sid, "json", tilde, lambda: render_session_for_save(session, "json"))
                return expanded
            api.file("sessions:save:tilde-in-work", save_tilde, expected, expanded.parent)
        else:
            _non_effects(api, "sessions:save:tilde-outside-work", expanded,
                         lambda: _write_save(sid, "json", tilde, lambda: render_session_for_save(session, "json")))
        for name, target in [
            ("missing-parents", owned / "save-missing" / "deep" / "save.json"),
            ("outward-existing", api.base / "outward" / "save-forbidden.json"),
            ("outward-missing", api.base / "outward" / "save-new-parent" / "save.json"),
            ("file-parent", api.base / "file-parent" / "save.json"),
        ]:
            _non_effects(api, "sessions:save:" + name, target,
                         lambda p=target: _write_save(sid, "json", str(p), lambda: render_session_for_save(session, "json")))
        # A seeded existing destination must truncate, not append. Keep every
        # earlier registered artifact untouched for the parent's final readback.
        replacement = dict(session, messages=[MESSAGES[0]])
        overwrite_target = owned / "save-overwrite-existing.json"
        overwrite_target.write_bytes(b"task125 preexisting destination sentinel\n" * 128)
        def overwrite():
            _write_save(sid, "json", str(overwrite_target), lambda: render_session_for_save(replacement, "json"))
            return overwrite_target
        api.file("sessions:save:overwrite-existing", overwrite,
                 json.dumps(replacement, indent=2, ensure_ascii=False).encode(), owned)


def _full_export_cases(api):
    from hermes_state import SessionDB
    from hermes_cli.sessions_cmd import _cmd_export
    # Use the actual archived default DB, not a FakeDB/renderer-only substitute.
    sid = "task125-" + api.label + "-default-home"
    db = SessionDB()
    owned = api.base / "owned"
    directory = owned / "full-export-existing"
    directory.mkdir(parents=True, exist_ok=True)
    try:
        snapshot = db.export_session(sid, include_inactive=True)
        expected_rows = [dict(m, active=0, compacted=1, summary=False) for m in MESSAGES]
        expected_rows += [dict(role=SUMMARY["role"], content=SUMMARY["content"], active=1, compacted=0, summary=True)]
        api.observe("sessions:full-export:source-semantics", lambda: _flags(snapshot["messages"]), expected_rows)
        # Metadata/row ids are implementation-generated; only formatting bytes are
        # derived from the snapshot. Logical message/archival expectations above
        # and on the parsed output below are independent synthetic constants.
        raw = (json.dumps(snapshot, ensure_ascii=False) + "\n").encode()

        def export(output):
            return _cmd_export(db, SimpleNamespace(session_id=sid, format="jsonl", output=output,
                                                   redact=False, only=None, dry_run=False))

        for name, output, target in [
            ("relative", "full-export-relative.jsonl", owned / "full-export-relative.jsonl"),
            ("absolute-existing", str(directory / "snapshot.jsonl"), directory / "snapshot.jsonl"),
            ("directory", str(directory) + "/", directory / ("hermes_session_" + sid + ".jsonl")),
            ("missing-directory", str(owned / "full-export-created" / "deep") + "/",
             owned / "full-export-created" / "deep" / ("hermes_session_" + sid + ".jsonl")),
            ("inward-alias", str(api.base / "inward" / "full-export-inward.jsonl"), owned / "full-export-inward.jsonl"),
        ]:
            def write(output=output, target=target):
                export(output)
                return target
            case = "sessions:full-export:" + name
            api.file(case, write, raw, target.parent)
            api.observe(case + ":archived-content",
                        lambda p=target: _flags(json.loads(p.read_text())["messages"]), expected_rows)
        for name, target in [
            ("missing-file-parent", owned / "full-export-missing" / "snapshot.jsonl"),
            ("outward-existing", api.base / "outward" / "full-export-forbidden.jsonl"),
            ("outward-missing", api.base / "outward" / "full-export-new-parent" / "snapshot.jsonl"),
            ("file-parent", api.base / "file-parent" / "snapshot.jsonl"),
        ]:
            _non_effects(api, "sessions:full-export:" + name, target, lambda p=target: export(str(p)))
        # Trailing separator specifically takes the mkdir-capable export route.
        target = api.base / "outward" / "full-export-created-forbidden"
        _non_effects(api, "sessions:full-export:outward-directory-mkdir", target,
                     lambda: export(str(target) + "/"))
    finally:
        db.close()


def run(api):
    """Collect observations only; the parent evaluates them and owns relaunch."""
    with _cwd(api.base / "owned"):
        _database_cases(api)
        _trajectory_cases(api)
        _save_cases(api)
        _full_export_cases(api)
