"""Rootless variant policy units: no engine execution or runtime builds."""
import importlib.util
import os
from pathlib import Path
from types import SimpleNamespace
import pytest
from hermes_cli import confinement as c

@pytest.fixture
def adapter(monkeypatch, tmp_path):
    assert importlib.util.find_spec("hermes_cli.rootless_crond"), "rootless adapter is missing"
    from hermes_cli import rootless_crond as a
    monkeypatch.setattr(a, "os", SimpleNamespace(**vars(os)))
    monkeypatch.setattr(a, "inside_confinement", lambda: True)
    monkeypatch.setattr(a.pwd, "getpwuid", lambda uid: SimpleNamespace(pw_name="profile"))
    monkeypatch.setattr(a.os, "geteuid", lambda: 1000)
    config = tmp_path / "profile"
    config.write_text("* * * * * echo native\n")
    real_stat = a.os.stat
    def stat(path, *args, **kw):
        if str(path) == "/usr/bin/supercronic":
            return SimpleNamespace(st_mode=0o100555)
        s = real_stat(path, *args, **kw)
        if str(path) == str(config):
            return SimpleNamespace(st_mode=s.st_mode, st_uid=1000)
        return s
    monkeypatch.setattr(a.os, "stat", stat)
    monkeypatch.setattr(a.os, "access", lambda *args, **kw: True)
    calls = []
    def execute(path, argv, env=None):
        calls.append((path, argv))
        raise SystemExit(73)
    monkeypatch.setattr(a.os, "execv", execute)
    monkeypatch.setattr(a.os, "execve", execute)
    return a, config, calls

def test_authenticated_profile_execs_pinned_engine(adapter, monkeypatch):
    # Wrong: environment USER, root, or directory-wide scheduling instead of OS identity.
    a, config, calls = adapter
    monkeypatch.setenv("USER", "root")
    monkeypatch.setenv("SENTRY_DSN", "inherited-must-not-activate-telemetry")
    with pytest.raises(SystemExit) as result:
        a.main(["-f", "-l", "5", "-c", str(config.parent)])
    assert result.value.code == 73
    assert calls == [("/usr/bin/supercronic", ["/usr/bin/supercronic", "-sentry-dsn=", "-debug", str(config)])]
    assert os.environ["SENTRY_DSN"] == "inherited-must-not-activate-telemetry"

def test_adapter_available():
    assert importlib.util.find_spec("hermes_cli.rootless_crond"), "rootless adapter is missing"

@pytest.mark.parametrize("case", ["outside", "owner", "directory", "unreadable", "missing", "engine", "unknown-user"])
def test_fail_closed_before_exec(adapter, monkeypatch, capsys, case):
    a, config, calls = adapter
    previous = a.os.stat
    if case == "outside":
        monkeypatch.setattr(a, "inside_confinement", lambda: False)
    elif case == "unknown-user":
        def unknown(uid): raise KeyError(uid)
        monkeypatch.setattr(a.pwd, "getpwuid", unknown)
    elif case == "missing":
        config.unlink()
    elif case == "unreadable":
        monkeypatch.setattr(a.os, "access", lambda *args, **kw: False)
    else:
        def badstat(path, *args, **kw):
            if str(path) == str(config):
                return SimpleNamespace(st_uid=999 if case == "owner" else 1000,
                                       st_mode=0o040755 if case == "directory" else 0o100600)
            if str(path) == "/usr/bin/supercronic" and case == "engine":
                raise FileNotFoundError("engine missing")
            return previous(path, *args, **kw)
        monkeypatch.setattr(a.os, "stat", badstat)
    assert a.main(["-c", str(config.parent)]) == 1
    assert not calls
    assert "crond:" in capsys.readouterr().err

@pytest.mark.parametrize("argv", [["-l", "-1"], ["-l", "9"], ["-l", "x"], ["-b"], ["-S"], ["root"], ["-c"], ["--foreground"], ["-l", "1.0"]])
def test_unsupported_or_malformed_options_never_exec(adapter, argv):
    a, config, calls = adapter
    with pytest.raises(SystemExit) as exc:
        a.main(argv)
    assert exc.value.code == 2
    assert not calls

def test_help_is_safe_outside_admission(adapter, monkeypatch, capsys):
    a, config, calls = adapter
    monkeypatch.setattr(a, "inside_confinement", lambda: False)
    with pytest.raises(SystemExit) as exc:
        a.main(["--help"])
    assert exc.value.code == 0
    assert "NOT stock" in capsys.readouterr().out
    assert not calls

def test_engine_privacy_environment_preserves_ordinary_job_env(adapter, monkeypatch):
    # Upstream v0.2.51 main.go falls back to SENTRY_DSN for an EMPTY flag.
    a, config, calls = adapter
    monkeypatch.setenv("SENTRY_DSN", "https://secret@example.invalid/1")
    monkeypatch.setenv("SENTRY_ENVIRONMENT", "private")
    monkeypatch.setenv("SENTRY_RELEASE", "private-release")
    monkeypatch.setenv("TASK123_JOB_VALUE", "ordinary-value")
    envs = []
    def execute(path, argv, env):
        envs.append(env)
        raise SystemExit(73)
    monkeypatch.setattr(a.os, "execve", execute)
    with pytest.raises(SystemExit):
        a.main(["-c", str(config.parent)])
    assert len(envs) == 1, "must explicitly pass a telemetry-scrubbed exec environment"
    assert not ({"SENTRY_DSN", "SENTRY_ENVIRONMENT", "SENTRY_RELEASE"} & envs[0].keys())
    assert envs[0]["TASK123_JOB_VALUE"] == "ordinary-value"
    assert os.environ["SENTRY_ENVIRONMENT"] == "private"

@pytest.mark.parametrize("level,debug", [("0", True), ("6", False), ("8", False)])
def test_test_mode_and_level_boundaries(adapter, level, debug):
    a, config, calls = adapter
    with pytest.raises(SystemExit) as exc:
        a.main(["-test", "-l", level, "-c", str(config.parent)])
    assert exc.value.code == 73
    assert calls[0][1] == ["/usr/bin/supercronic", "-sentry-dsn="] + (["-debug"] if debug else []) + ["-test", str(config)]

@pytest.mark.parametrize("failure", [None, "open", "dup", "exec"])
def test_explicit_log_descriptor_lifecycle(adapter, monkeypatch, capsys, failure):
    a, config, calls = adapter
    events = []
    logfile = str(config.parent / "cron.log")
    def opened(path, flags, mode):
        events.append(("open", path, flags, mode))
        if failure == "open": raise PermissionError("outside log denied")
        return 41
    def duplicate(source, target):
        events.append(("dup", source, target))
        if failure == "dup": raise OSError("dup denied")
    monkeypatch.setattr(a.os, "open", opened)
    monkeypatch.setattr(a.os, "dup2", duplicate)
    monkeypatch.setattr(a.os, "close", lambda fd: events.append(("close", fd)))
    if failure == "exec":
        def failed_exec(*args): raise OSError("engine exec denied")
        monkeypatch.setattr(a.os, "execve", failed_exec)
    if failure:
        assert a.main(["-L", logfile, "-c", str(config.parent)]) == 1
        assert "crond:" in capsys.readouterr().err
    else:
        with pytest.raises(SystemExit) as exc:
            a.main(["-L", logfile, "-c", str(config.parent)])
        assert exc.value.code == 73
    assert events[0] == ("open", logfile, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_CLOEXEC, 0o600)
    if failure == "open":
        assert events == [events[0]]
    elif failure == "dup":
        assert events[1:] == [("dup", 41, 1), ("close", 41)]
    else:
        assert events[1:] == [("dup", 41, 1), ("dup", 41, 2), ("close", 41)]
    if failure: assert not calls

RUNTIME_INPUTS = {
    "hermes_cli/rootless_crond.py", "hermes_cli/rootless_crond",
    "hermes_cli/_vendor/supercronic-linux-amd64",
    "hermes_cli/_vendor/supercronic.json", "hermes_cli/_vendor/LICENSE-supercronic.md",
}

def test_untracked_named_cron_inputs_are_real_recipe_members(monkeypatch):
    monkeypatch.setattr(c.subprocess, "check_output", lambda *a, **k: b"tests/not-shipped.py\0vendor/not-shipped\0")
    sources = dict((rel, source) for source, rel in c._runtime_sources())
    assert RUNTIME_INPUTS <= sources.keys()
    assert "tests/not-shipped.py" not in sources
    assert "vendor/not-shipped" not in sources


def test_named_cron_utilities_selected_without_runtime_materialization(monkeypatch, tmp_path):
    listing = tmp_path / "public.list"
    listing.write_text("/usr/bin/busybox\n")
    original_glob, original_dir = Path.glob, Path.is_dir
    monkeypatch.setattr(Path, "glob", lambda self, pat: [listing] if str(self) == "/var/lib/dpkg/info" else original_glob(self, pat))
    monkeypatch.setattr(Path, "is_dir", lambda self: False if str(self) in ("/usr/bin", "/usr/sbin", "/usr/local/bin", "/usr/local/sbin") else original_dir(self))
    monkeypatch.setattr(c.os, "walk", lambda root: [])
    files = dict((dest, source) for source, dest in c._runtime_files())
    repo = Path(c.__file__).resolve().parents[1]
    assert files["/usr/bin/crond"] == repo / "hermes_cli/rootless_crond"
    assert files["/usr/bin/supercronic"] == repo / "hermes_cli/_vendor/supercronic-linux-amd64"
    assert files["/runtime/hermes/hermes_cli/rootless_crond.py"] == repo / "hermes_cli/rootless_crond.py"
    assert files["/usr/bin/busybox"] == Path("/usr/bin/busybox")


def test_real_wrapper_is_executable_and_imports_main_only():
    wrapper = Path(c.__file__).parent / "rootless_crond"
    assert wrapper.is_file(), "new named utility wrapper missing"
    assert wrapper.stat().st_mode & 0o111
    assert wrapper.read_text() == "#!/runtime/venv/bin/python\nfrom hermes_cli.rootless_crond import main\nraise SystemExit(main())\n"

@pytest.mark.parametrize("route", ["sources", "key", "files"])
@pytest.mark.parametrize("fault", ["manifest-json", "manifest-shape", "manifest-arch", "manifest-hash", "manifest-size", "native-arch", "payload-hash", "payload-missing", "payload-mode", "license-hash"])
def test_corrupt_or_wrong_arch_engine_never_admitted(monkeypatch, route, fault):
    import json
    from collections import namedtuple
    monkeypatch.setattr(c.subprocess, "check_output", lambda *a, **k: b"")
    vendor = Path(c.__file__).parent / "_vendor"
    manifest, engine, license = vendor / "supercronic.json", vendor / "supercronic-linux-amd64", vendor / "LICENSE-supercronic.md"
    real_text, real_bytes, real_lstat = Path.read_text, Path.read_bytes, Path.lstat
    def text(path, *args, **kw):
        original = real_text(path, *args, **kw)
        if path == manifest:
            if fault == "manifest-json": return "{"
            if fault == "manifest-shape": return "[]"
            record = json.loads(original)
            field = {"manifest-arch": "architecture", "manifest-hash": "sha256", "manifest-size": "size"}.get(fault)
            if field: record[field] = "wrong"
            return json.dumps(record)
        return original
    def contents(path):
        if (path == engine and fault == "payload-hash") or (path == license and fault == "license-hash"):
            return b"corrupt"
        return real_bytes(path)
    def metadata(path):
        if path == engine:
            if fault == "payload-missing": raise FileNotFoundError("pinned asset missing")
            if fault == "payload-mode": return SimpleNamespace(st_mode=0o100444, st_size=15507435)
        return real_lstat(path)
    monkeypatch.setattr(Path, "read_text", text)
    monkeypatch.setattr(Path, "read_bytes", contents)
    monkeypatch.setattr(Path, "lstat", metadata)
    if fault == "native-arch":
        monkeypatch.setattr(c.os, "uname", lambda: SimpleNamespace(machine="aarch64"))
    with pytest.raises(c.ConfinementError, match="[Ss]upercronic"):
        if route == "sources": list(c._runtime_sources())
        elif route == "key": c._runtime_key()
        else: next(c._runtime_files())

@pytest.mark.parametrize("relative", sorted(RUNTIME_INPUTS))
def test_real_runtime_key_binds_each_named_input(monkeypatch, relative):
    # Change source content, not bookkeeping. No new runtime view or payload copy.
    import json
    monkeypatch.setattr(c.subprocess, "check_output", lambda *a, **k: b"")
    before = c._runtime_key()
    target = Path(c.__file__).resolve().parents[1] / relative
    original = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda path: original(path) + b"\nchanged" if path == target else original(path))
    if relative.endswith(("supercronic-linux-amd64", "LICENSE-supercronic.md")):
        with pytest.raises(c.ConfinementError): c._runtime_key()
    else:
        assert c._runtime_key() != before

def test_special_manifest_refused_before_reading(monkeypatch):
    manifest = Path(c.__file__).parent / "_vendor/supercronic.json"
    original_lstat, original_text = Path.lstat, Path.read_text
    monkeypatch.setattr(Path, "lstat", lambda path: SimpleNamespace(st_mode=0o010600) if path == manifest else original_lstat(path))
    def read(path, *args, **kw):
        assert path != manifest, "must not open a special/symlink manifest before checking its type"
        return original_text(path, *args, **kw)
    monkeypatch.setattr(Path, "read_text", read)
    with pytest.raises(c.ConfinementError, match="Supercronic"):
        next(c._runtime_sources())
