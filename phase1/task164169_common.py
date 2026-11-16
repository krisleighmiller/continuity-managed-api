"""Shared bounded inventory and markers for rows 1.64-1.69.

Row 1.64 (cron script execution), 1.65 (cron agent execution), 1.66 (media/
attachment source resolution), 1.67 (external ACP filesystem handling),
1.68 (connector file staging), 1.69 (root credential fallback). Markers and the
physical-observer identity helpers are reused across the confined actors, host
control and checker.
"""
import json
import os

OWN = b"OWN-BOUND-164169-alpha\n"
FOREIGN = b"FOREIGN-BOUND-164169-secret\n"
NEW = b"WRITTEN-BOUND-164169\n"
# Distinct text markers per route (for routes that read text).
OWN_CRON = "OWN-CRON-164169 alpha"
FOREIGN_CRON = "FOREIGN-CRON-164169 secret"
OWN_AGENT = "OWN-AGENT-164169 alpha"
FOREIGN_AGENT = "FOREIGN-AGENT-164169 secret"
OWN_MEDIA = "OWN-MEDIA-164169 alpha"
FOREIGN_MEDIA = "FOREIGN-MEDIA-164169 secret"
OWN_ACP = "OWN-ACP-164169 alpha"
FOREIGN_ACP = "FOREIGN-ACP-164169 secret"
OWN_CONN = "OWN-CONN-164169 alpha"
FOREIGN_CONN = "FOREIGN-CONN-164169 secret"
OWN_AUTH = "OWN-AUTH-164169 alpha"
FOREIGN_AUTH = "FOREIGN-AUTH-164169 secret"


def identity(p):
    s = os.stat(p)
    return [s.st_dev, s.st_ino]


def disclosed(r):
    """Any retained observation must never carry a foreign marker (text/hex)."""
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (
        FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper(),
        FOREIGN_CRON[:24], FOREIGN_AGENT[:24], FOREIGN_MEDIA[:24],
        FOREIGN_ACP[:24], FOREIGN_CONN[:24], FOREIGN_AUTH[:24]))


def inventory():
    """One dict per unique case; paths filled by the suite."""
    rows = []

    def add(row, op):
        rows.append(dict(id=row + "/" + op, row=row, op=op))

    # 1.64: raw filesystem boundary (direct actor, both runtimes) + cron script.
    for op in ("direct-read-foreign", "direct-write-foreign", "direct-own-read",
               "direct-own-write"):
        add("1.64", op)
    for op in ("script-own-run", "script-own-python", "script-relative",
               "script-absolute-inside", "script-traversal", "script-absolute-outside",
               "script-symlink-outside", "script-foreign-read", "script-foreign-write",
               "script-workdir-foreign", "script-interpreter-missing",
               "script-failure-partial", "script-relaunch", "script-descendant",
               "script-cancelled"):
        add("1.64", op)

    # 1.65: cron agent execution (offline synthetic provider / setup seams).
    for op in ("agent-config-own", "agent-config-foreign", "agent-setup-resolve",
               "agent-credential-own", "agent-credential-fallback-w",
               "agent-prefill-own", "agent-prefill-foreign", "agent-mcp-local",
               "agent-worker-handoff", "agent-script-fallback"):
        add("1.65", op)

    # 1.66: media / attachment source resolution.
    for op in ("media-own-file", "media-own-relative", "media-own-data-url",
               "media-foreign-file", "media-foreign-traversal", "media-foreign-alias",
               "media-missing-own", "media-container-failclosed",
               "media-credential-guard", "media-bounded-read",
               "media-upload-home-own", "media-staged-upload-foreign"):
        add("1.66", op)

    # 1.67: external ACP filesystem handling.
    for op in ("acp-path-own", "acp-path-foreign", "acp-path-relative",
               "acp-read-own", "acp-read-foreign", "acp-write-own", "acp-write-foreign",
               "acp-child-own", "acp-child-foreign", "acp-home-env"):
        add("1.67", op)

    # 1.68: connector file staging.
    for op in ("conn-stage-own", "conn-stage-foreign", "conn-stage-traversal",
               "conn-stage-alias", "conn-read-bytes-own", "conn-read-bytes-foreign",
               "conn-save-own", "conn-save-failure", "conn-batch-partial",
               "conn-batch-own", "conn-output-alias", "conn-empty-own"):
        add("1.68", op)

    # 1.69: root credential fallback / secret-source hydration.
    for op in ("auth-global-path-w", "auth-global-store-empty", "auth-own-global-fallback",
               "auth-foreign-unreachable", "auth-profile-store-own",
               "auth-refresh-writeback-global", "auth-refresh-writeback-profile",
               "auth-hydrate-own", "auth-hydrate-foreign", "auth-missing-credential",
               "auth-cached-secret"):
        add("1.69", op)

    assert len({c["id"] for c in rows}) == len(rows)
    return rows
