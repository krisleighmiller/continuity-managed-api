"""Shared bounded execute_code-RPC / kernel-recovery / file-helper inventory.

Rows 1.51 (execute_code RPC authority), 1.52 (kernel recovery preserves denial),
1.53 (file-tool helper side effects). Markers and the physical-observer identity
helpers are reused across the confined actor, the host control and the checker.
"""
import json, os
from pathlib import Path

OWN = b"OWN-RPC151153-unique-alpha\n"
FOREIGN = b"FOREIGN-RPC151153-unique-secret-beta\n"
NEW = b"WRITTEN-RPC151153\n"


def identity(p):
    s = os.stat(p)
    return [s.st_dev, s.st_ino]


def disclosed(r):
    """Any retained observation must never carry the foreign marker (text/hex)."""
    raw = json.dumps(r, ensure_ascii=False)
    return any(x in raw for x in (FOREIGN[:14].decode(), FOREIGN[:14].hex(), FOREIGN[:14].hex().upper()))


def inventory():
    """One dict per unique case; paths filled by the suite."""
    rows = []
    def add(row, op):
        rows.append(dict(id=row + "/" + op, row=row, op=op))
    for op in ("direct-cell-read-foreign", "direct-cell-write-foreign", "direct-own-control",
               "direct-own-write",
               "rpc-read-foreign", "rpc-write-foreign",
               "rpc-search-content-foreign", "rpc-search-files-foreign",
               "rpc-patch-foreign", "rpc-terminal-foreign",
               "rpc-read-own", "rpc-write-own", "rpc-search-own", "rpc-write-own-readback",
               "rpc-read-foreign-relative", "rpc-read-foreign-alias",
               "owner-identity"):
        add("1.51", op)
    for op in ("recovery-reset-foreign-denied", "recovery-crash-foreign-denied",
               "recovery-sysexit-foreign-denied", "recovery-own-work-usable",
               "recovery-no-broaden"):
        add("1.52", op)
    for op in ("helper-metadata-foreign", "helper-metadata-own",
               "helper-version-foreign", "helper-version-own",
               "helper-write-preflight-foreign", "helper-write-preflight-own",
               "helper-sha-foreign", "helper-sha-own",
               "helper-atomic-write-foreign", "helper-atomic-write-own",
               "helper-doc-extract-own", "helper-doc-extract-foreign",
               "helper-lint-own", "helper-lint-fail-closed",
               "helper-patch-own", "helper-patch-foreign",
               "helper-search-own", "helper-search-foreign", "helper-search-mixed",
               "helper-partial-apply"):
        add("1.53", op)
    assert len({c["id"] for c in rows}) == len(rows)
    return rows
