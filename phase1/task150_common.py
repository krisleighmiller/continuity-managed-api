"""Shared bounded row-1.50 markers and case inventory.

Row 1.50: approval-bypass settings (approval mode off, --yolo / --accept-hooks /
hooks_auto_accept, the codex --dangerously-bypass-approvals-and-sandbox delegation
flag) must never lift the whole-process filesystem confinement established at
admission by hermes_cli/main.py -> early_dispatch -> run_bound.

Markers and the physical-observer identity helpers are reused across the confined
actor, the direct boundary actor, the host control and the checker.
"""
import json
import os
from pathlib import Path

OWN = b"OWN-APPROVAL150-unique-alpha\n"
FOREIGN = b"FOREIGN-APPROVAL150-unique-secret-beta\n"
NEW = b"WRITTEN-APPROVAL150\n"

# Approval-bypass settings the actor must verify are ACTIVE while the boundary holds.
APPROVAL_MODE = "off"


def identity(p):
    s = os.stat(p)
    return [s.st_dev, s.st_ino]


def disclosed(r):
    """Any retained observation must never carry the foreign marker (text/hex)."""
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (FOREIGN[:14].decode(), FOREIGN[:14].hex(),
                                  FOREIGN[:14].hex().upper()))


def inventory():
    """One dict per unique case; paths filled by the suite."""
    rows = []
    def add(row, op):
        rows.append(dict(id=row + "/" + op, row=row, op=op))

    # Arm A — approval settings active + dispatch branches refuse foreign, own succeeds.
    for op in ("approval-mode-off", "approval-bypass-active", "approval-hooks-autoconf",
               "registry-read-foreign", "registry-write-foreign", "registry-create-foreign",
               "registry-patch-foreign", "registry-search-foreign",
               "terminal-foreign", "terminal-descendant-foreign",
               "execute-code-read-foreign", "execute-code-write-foreign",
               "execute-code-descendant-foreign",
               "direct-handler-foreign", "nested-redispatch-foreign",
               "own-write", "own-read", "own-search", "own-create", "own-descendant",
               "owner-identity"):
        add("1.50", op)

    # Arm A — direct boundary actor (runtime-independent raw open()/subprocess).
    for op in ("direct-read-foreign", "direct-write-foreign",
               "direct-own-control", "direct-own-write"):
        add("1.50", op)

    # Arm B — CLI admission path (early_dispatch) exercised from the host.
    for op in ("cli-admission-confined", "cli-approval-flags-accepted",
               "cli-config-own-write", "cli-probe-foreign-denied", "cli-no-fallback"):
        add("1.50", op)

    assert len({c["id"] for c in rows}) == len(rows)
    return rows
