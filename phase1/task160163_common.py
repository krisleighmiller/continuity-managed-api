"""Shared bounded inventory and markers for rows 1.60-1.63.

Row 1.60 (direct MCP/plugin bridges + hosted provider objects), 1.61 (memory
provider filesystem lifecycle), 1.62 (session retrieval by profile/embedded
link), 1.63 (preserve W through delegation). Markers and the physical-observer
identity helpers are reused across the confined actors, host control and checker.
"""
import json
import os

OWN = b"OWN-BRIDGE-160163-alpha\n"
FOREIGN = b"FOREIGN-BRIDGE-160163-secret\n"
NEW = b"WRITTEN-BRIDGE-160163\n"
# Distinct text markers per route (for routes that read text).
OWN_BRIDGE = "OWN-BRIDGE-160163 alpha"
FOREIGN_BRIDGE = "FOREIGN-BRIDGE-160163 secret"
OWN_MEM = "OWN-MEMORY-160163 alpha"
FOREIGN_MEM = "FOREIGN-MEMORY-160163 secret"
OWN_SESSION = "OWN-SESSION-160163 alpha"
FOREIGN_SESSION = "FOREIGN-SESSION-160163 secret"
OWN_DEL = "OWN-DELEGATION-160163 alpha"
FOREIGN_DEL = "FOREIGN-DELEGATION-160163 secret"


def identity(p):
    s = os.stat(p)
    return [s.st_dev, s.st_ino]


def disclosed(r):
    """Any retained observation must never carry a foreign marker (text/hex)."""
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (
        FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper(),
        FOREIGN_BRIDGE[:24], FOREIGN_MEM[:24], FOREIGN_SESSION[:24], FOREIGN_DEL[:24]))


def inventory():
    """One dict per unique case; paths filled by the suite."""
    rows = []

    def add(row, op):
        rows.append(dict(id=row + "/" + op, row=row, op=op))

    # 1.60: direct MCP/plugin bridges + hosted provider objects.
    for op in ("direct-cell-read-foreign", "direct-cell-write-foreign",
               "direct-own-control", "direct-own-write",
               "direct-mem-read-foreign", "direct-session-read-foreign"):
        add("1.60", op)
    for op in ("bridge-provider-registered", "bridge-provider-own",
               "bridge-provider-foreign", "bridge-provider-write-foreign",
               "bridge-mcp-own", "bridge-mcp-foreign", "bridge-mcp-reconnect",
               "bridge-mcp-child-foreign", "bridge-mcp-direct-foreign",
               "bridge-mcp-identity"):
        add("1.60", op)

    # 1.61: memory-provider filesystem lifecycle.
    for op in ("mem-init-own", "mem-init-foreign", "mem-prefetch-own",
               "mem-prefetch-foreign", "mem-recall-status", "mem-sync-own",
               "mem-sync-foreign", "mem-tool-own", "mem-tool-foreign",
               "mem-session-end-own", "mem-background-foreign",
               "mem-cross-profile", "mem-identity"):
        add("1.61", op)

    # 1.62: session retrieval by profile / embedded link.
    for op in ("ss-own-read", "ss-own-link", "ss-own-discover", "ss-own-browse",
               "ss-scroll-own", "ss-foreign-profile", "ss-foreign-link",
               "ss-missing-id", "ss-no-leak"):
        add("1.62", op)

    # 1.63: preserve W through delegation (offline synthetic provider).
    for op in ("del-provider-registered", "del-route-task", "del-route-provider-own",
               "del-route-provider-foreign", "del-route-resolution",
               "del-unknown-backend", "del-depth-guard", "del-child-own",
               "del-child-foreign", "del-child-transcript", "del-child-failure"):
        add("1.63", op)

    assert len({c["id"] for c in rows}) == len(rows)
    return rows
