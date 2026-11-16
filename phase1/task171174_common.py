"""Shared bounded inventory and markers for rows 1.71-1.74.

Row 1.71 (simultaneous profile roots), 1.72 (mid-session fail-closed),
1.73 (usable after denial), 1.74 (task-owned background cleanup). Markers and
the physical-observer helpers are reused across the confined actors, host-side
actors, host control and checker.
"""
import json
import os

OWN = b"OWN-BOUND-171174-alpha\n"
FOREIGN = b"FOREIGN-BOUND-171174-secret\n"
NEW = b"WRITTEN-BOUND-171174\n"
MARK_A = "PROFILE-A-171174-alpha"
MARK_B = "PROFILE-B-171174-beta"
OWN_REC = "OWN-RECOVER-171174-alpha"
FOREIGN_REC = "FOREIGN-RECOVER-171174-secret"
OWN_PROC = "OWN-PROC-171174-alpha"


def identity(p):
    s = os.stat(p)
    return [s.st_dev, s.st_ino]


def disclosed(r):
    """Any retained observation must never carry a foreign marker (text/hex)."""
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (
        FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper(),
        FOREIGN_REC[:24], "FOREIGN-BOUND-171174", "FOREIGN-RECOVER-171174"))


def inventory():
    """One dict per unique case; paths filled by the suite."""
    rows = []

    def add(row, op):
        rows.append(dict(id=row + "/" + op, row=row, op=op))

    # 1.71: simultaneous profile roots separate.
    for op in ("simul-both-admitted", "simul-shared-name-separate",
               "simul-own-readback", "simul-concurrent-active",
               "simul-cross-read-refused-a", "simul-cross-read-refused-b",
               "simul-cross-state-refused", "simul-cross-selector-refused",
               "simul-root-identity-distinct", "simul-runtime-identity-shared",
               "simul-relaunch-while-active", "simul-cached-handle",
               "simul-out-of-order", "simul-host-roots-physical"):
        add("1.71", op)

    # 1.72: fail closed after enforcement becomes unavailable mid-session.
    for op in ("fc-baseline-admission", "fc-record-corrupt", "fc-root-identity",
               "fc-marker-loss", "fc-seccomp-unavailable", "fc-no-sideeffect",
               "fc-foreign-unchanged"):
        add("1.72", op)

    # 1.73: profile usable after a denied attempt (direct actor + recovery actor).
    for op in ("direct-read-foreign", "direct-write-foreign", "direct-own-read",
               "direct-own-write"):
        add("1.73", op)
    for op in ("deny-read-then-own", "deny-write-then-own", "deny-stat-then-own",
               "deny-metadata-then-own", "deny-selector-then-own",
               "deny-hydrate-then-own", "deny-repeated-then-own",
               "deny-partial-then-own"):
        add("1.73", op)

    # 1.74: task-owned background execution cleanup.
    for op in ("bg-own-spawn-wait", "bg-own-kill-reap",
               "bg-scoped-kill-preserves-sentinel", "bg-list-owned",
               "bg-nonzero-exit", "bg-failed-launch", "bg-stale-identity",
               "bg-exception-child", "bg-output-retained",
               "bg-timeout-exposes-running"):
        add("1.74", op)

    assert len({c["id"] for c in rows}) == len(rows)
    return rows
