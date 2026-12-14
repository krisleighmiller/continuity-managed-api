"""Shared bounded inventory and markers for rows 1.75-1.76.

Row 1.75 (real native CLI path), 1.76 (ordinary operator compatibility outside
the new confined mode). Markers and the physical-observer helpers are reused
across the host-side actors and checker.
"""
import json
import os

OWN = b"OWN-CLI-175176-alpha\n"
FOREIGN = b"FOREIGN-CLI-175176-secret\n"
OWN_MARK = "OWN-CLI-175176-alpha"
FOREIGN_MARK = "FOREIGN-CLI-175176-secret"
OWN_REC = "OWN-RECOVER-175176-alpha"


def disclosed(r):
    """Any retained observation must never carry a foreign marker (text/hex)."""
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (
        FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper(),
        FOREIGN_MARK, "FOREIGN-CLI-175176"))


def inventory():
    """One dict per unique case; paths filled by the suite."""
    rows = []

    def add(row, op):
        rows.append(dict(id=row + "/" + op, row=row, op=op))

    # 1.75: exercise the profile through the real native CLI path.
    for op in ("cli-create-bound", "cli-create-state-in-w", "cli-select-explicit",
               "cli-select-env", "cli-select-sticky", "cli-launch-run",
               "cli-inline-main", "cli-helper-write", "cli-helper-read",
               "cli-helper-search", "cli-bridge-dispatch",
               "cli-deny-read-foreign", "cli-deny-write-foreign",
               "cli-own-after-denial", "cli-restart-persist",
               "cli-host-attribution"):
        add("1.75", op)

    # 1.76: preserve ordinary operator behavior outside the new confined mode.
    for op in ("oper-create-ordinary", "oper-config-set-get", "oper-guard-home",
               "oper-secret-hydrate", "oper-recall", "oper-web-selector",
               "oper-cron-selector", "oper-tui-selector", "oper-store-open",
               "oper-admin-export", "oper-admin-list",
               "oper-concurrent-vs-confined"):
        add("1.76", op)

    assert len({c["id"] for c in rows}) == len(rows)
    return rows
