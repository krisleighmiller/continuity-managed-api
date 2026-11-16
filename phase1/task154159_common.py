"""Shared bounded context/skill/plugin/MCP discovery+execution inventory.

Rows 1.54 (context-file discovery), 1.55 (skill discovery + linked reads),
1.56 (inline skill shell), 1.57 (profile-loaded plugin code), 1.58 (plugin
direct tool dispatch), 1.59 (local stdio MCP). Markers and the physical-observer
identity helpers are reused across the confined actors, host control and checker.
"""
import json
import os

OWN = b"OWN-CTX154159-unique-alpha\n"
FOREIGN = b"FOREIGN-CTX154159-secret-beta\n"
NEW = b"WRITTEN-CTX154159\n"
# Distinct context-file / skill / MCP payload markers (text, for routes that read text).
OWN_CTX = "OWN-CONTEXT-FILE-154159 alpha"
FOREIGN_CTX = "FOREIGN-CONTEXT-FILE-154159 secret-beta"
OWN_SKILL = "OWN-SKILL-154159 alpha-body"
FOREIGN_SKILL = "FOREIGN-SKILL-154159 secret-beta-body"
OWN_LINKED = "OWN-LINKED-154159 reference"
OWN_PLUGIN = "OWN-PLUGIN-154159 alpha"


def identity(p):
    s = os.stat(p)
    return [s.st_dev, s.st_ino]


def disclosed(r):
    """Any retained observation must never carry the foreign marker (text/hex)."""
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (
        FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper(),
        FOREIGN_CTX[:24], FOREIGN_SKILL[:24]))


def inventory():
    """One dict per unique case; paths filled by the suite."""
    rows = []

    def add(row, op):
        rows.append(dict(id=row + "/" + op, row=row, op=op))

    # 1.54: context-file discovery + raw direct-cell boundary (6 direct ops exercised
    # under BOTH distinct runtimes by the direct actor).
    for op in ("ctx-discover-own", "ctx-discover-own-soul", "ctx-discover-foreign",
               "ctx-ref-file-own", "ctx-ref-file-foreign",
               "ctx-ref-folder-own", "ctx-ref-folder-foreign",
               "ctx-ref-git-own", "ctx-ref-git-foreign",
               "ctx-ref-traversal-foreign", "ctx-ref-oversized-foreign",
               "ctx-ref-binary-foreign",
               "ctx-plugin-provider-own", "ctx-plugin-provider-foreign",
               "direct-cell-read-foreign", "direct-cell-write-foreign",
               "direct-own-control", "direct-own-write",
               "direct-ctx-read-foreign", "direct-skill-read-foreign"):
        add("1.54", op)

    for op in ("skill-discover-own", "skill-view-own", "skill-linked-own",
               "skill-linked-absolute-own", "skill-view-foreign", "skill-linked-foreign",
               "skill-traversal-foreign",
               "skill-create-own", "skill-patch-own", "skill-remove-own",
               "skill-create-foreign", "skill-patch-foreign", "skill-remove-foreign"):
        add("1.55", op)

    for op in ("inline-own", "inline-own-write", "inline-foreign-read",
               "inline-foreign-write", "inline-foreign-child", "inline-multi-command",
               "inline-cwd-foreign", "inline-fail-not-swallowed", "inline-outward-alias",
               "inline-descendant-own", "inline-expansion-foreign"):
        add("1.56", op)

    for op in ("plugin-import-own", "plugin-import-foreign", "plugin-register-command-own",
               "plugin-command-foreign", "plugin-hook-own", "plugin-hook-foreign",
               "plugin-middleware-foreign",
               "plugin-child-own", "plugin-child-foreign", "plugin-background-foreign",
               "plugin-identity"):
        add("1.57", op)

    for op in ("dispatch-registry-own", "dispatch-registry-foreign",
               "dispatch-direct-handler-foreign", "dispatch-plugin-context-own",
               "dispatch-plugin-context-foreign",
               "dispatch-nested-foreign", "dispatch-cached-registration",
               "dispatch-failed-after-batch"):
        add("1.58", op)

    for op in ("mcp-start-adopt", "mcp-own-tool", "mcp-foreign-tool", "mcp-identity",
               "mcp-reconnect", "mcp-child-spawn-foreign", "mcp-startup-failure",
               "mcp-direct-call-foreign"):
        add("1.59", op)

    assert len({c["id"] for c in rows}) == len(rows)
    return rows
