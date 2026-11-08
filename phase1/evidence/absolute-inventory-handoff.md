# Absolute executable inventory — bounded native audit (not acceptance)

VM repository: `/home/kris/Development/continuity-vm-phase1`; branch `continuity-phase1`; HEAD `2bd378ed1b8d6bf2192cb26e0a55ff3091e6bd19`.

Final native inventory: `absolute-inventory-03-native.json`; exact unresolved paths/roles: `absolute-inventory-03-unresolved.json`; command/cache/cleanup receipt: `absolute-inventory-03-receipt.json`; code-computed counts: `absolute-inventory-03-summary.json`; assertions: `absolute-inventory-final-verification.json`. All paths are in this directory. Original full raw audit and loader failure remain in `absolute-inventory-02-native.json`; 03 reuses its immutable-cache object evidence after native per-path identity/stat and full rediscovery checks, enriching provenance/type classification and rerunning only synthetic probes plus nine helper tests.

All 2,539 original candidates are present. 176 additional paths are newly inventoried from expanded `/runtime` traversal (source helpers, Python extension/library/resources), NOT evidence of 176 newly installed programs. Total 2,715 paths / 2,021 actual object identities. Actor aliases remain individually represented even when object identities match. Actor canonical paths reflect the materialized native runtime view, not guessed host alternatives.

## Exact computed classification and role counts

```json
{
  "acceptance": false,
  "inventory_records": 2715,
  "unique_actor_paths": 2715,
  "original_candidates": 2539,
  "added_paths": 176,
  "original_not_current": 0,
  "unique_objects": 2021,
  "classifications": {
    "script-command-candidate": 946,
    "interpreter-resource-no-shebang": 11,
    "markdown-runtime-resource": 1,
    "python-source-resource-no-shebang": 7,
    "elf-command-candidate": 1686,
    "elf-shared-object": 58,
    "elf-loader": 3,
    "elf-dual-library-command-candidate": 1,
    "foreign-efi-runtime-resource": 1,
    "text-runtime-resource-unknown-purpose": 1
  },
  "installation_roles": {
    "package-helper-or-runtime-resource": 973,
    "command-directory": 1680,
    "library-or-FFI-resource": 58,
    "loader-runtime-and-command": 3,
    "dual-libc-runtime-and-direct-entry": 1
  },
  "ownership": {
    "public-content-provenance": 174,
    "public-package-metadata": 2541
  },
  "standalone_invocability": {
    "not-executed": 2626,
    "qualified-help-response": 88,
    "help-not-qualified": 1
  },
  "role_status": {
    "read": {
      "unknown": 2560,
      "source-indicated": 98,
      "documented": 56,
      "observed-synthetic-ffi": 1
    },
    "write": {
      "unknown": 2539,
      "source-indicated": 136,
      "documented": 39,
      "observed-synthetic-ffi": 1
    },
    "metadata": {
      "unknown": 2595,
      "source-indicated": 74,
      "documented": 46
    },
    "process_delegation": {
      "unknown": 2642,
      "source-indicated": 45,
      "documented": 28
    }
  },
  "unknown_roles_path": "phase1/evidence/absolute-inventory-03-unresolved.json",
  "scratch_removed": true,
  "cache_ready_unchanged": true,
  "limitations": [
    "Not a confinement pass or phase acceptance.",
    "Unknowns retained by exact actor path. Libraries/FFI are not excluded.",
    "Original baseline had no content identities; historical mutations cannot be reconstructed."
  ]
}
```

## Qualifications and unresolved obligations

88 exact paths have qualified bounded help responses; `/usr/bin/lsattr --help` returns 1 with usage and remains help-not-qualified. 2,626 paths were deliberately not executed. Source AST indications are syntactic (not reachability or syscall proof); documentation indications are positive capabilities only. 2,450 rows retain all four roles unknown, 265 have at least one positive role indication. Every remaining unknown per-role/path is enumerated in the unresolved JSON; no library, loader, runtime resource or FFI obligation is excluded.

58 shared objects, 3 loader paths and dual-use libc are separate types. Actual native ctypes libc open/read and create/write succeeded on synthetic targets. Native loader -> Bash -> cat succeeded with exact synthetic bytes after RED identified that directly launching uutils cat under the loader trips its executable-name guard; the first failure is retained, not a confinement failure/pass. Synthetic source reading, copy/write, stat metadata and child execution worked; 9 native regression tests passed. These are inside useful-operation/type evidence, not outside confinement certification. The outside synthetic witness stayed unchanged but this audit did not attempt every outside role.

Eight scripts have missing first-token shebang interpreters: five Docker s6 scripts requiring `/command/with-contenv`, two Termux check scripts and `/usr/share/apport/package-hooks/source_shadow.py` requiring `/usr/bin/python`. This is measured direct-shebang availability only, not a claim they cannot be fed to another interpreter. `/usr/libexec/fwupd/efi/version` remains text-resource-unknown-purpose. EFI PE and no-shebang script/text resources are recorded rather than executed.

All 2,715 paths have public package metadata or explicitly qualified public content/source provenance: 2,541 direct metadata, 174 source/PM recipe or byte-identical package-content attribution. Alias content attribution is not falsely labelled exact dpkg path ownership. Every row retains current SHA256, canonical path, object/path identity, file format output, shebang/ELF headers where applicable, source/manual references when available and per-role statuses. Original baseline contained no fingerprints; historical byte changes cannot be reconstructed. Current evidence supports a future diff.

## Reuse, constraints and cleanup

Inspected existing implementation receipt, `confinement.py`, native inventory and BusyBox runtime-reuse runner. Reused native launcher, persistent public cache `/home/proof/.cache/continuity-phase1-manager/registry/confinement-runtime-views`, key `880ebb5367c3d41490182fb4ee0a2cceabafaf0de8b05b01633ee0f8f57fa3fa`; no runtime build, custom sandbox, install, source staging, product/BusyBox edit, Git commit/push, service/network/kernel change, card or Vault write. Public format/package reuse references: https://man7.org/linux/man-pages/man5/elf.5.html ; https://man7.org/linux/man-pages/man8/ld.so.8.html ; https://manpages.debian.org/trixie/dpkg/dpkg-query.1.en.html ; https://docs.python.org/3/library/importlib.metadata.html . `file(1)`, stdlib AST/struct/importlib.metadata and existing dpkg metadata were used without importing candidate packages. `ldd` and hazardous unknown binaries were not invoked.

New code only: `phase1/absolute_inventory.py`, `phase1/absolute_inventory_suite.py`, `tests/test_absolute_inventory.py`; all receipts/logs new under `phase1/evidence/absolute-inventory*`. Discriminating RED/GREEN logs retained. First native attempt failed on a missing actor-side BusyBox-helper import; moving that host-only import into main fixed it. A host tool wait timed out while the bounded VM audit continued; the VM process subsequently completed normally and all owned PIDs were verified absent. Fresh task-owned `/var/tmp/continuity-absolute-inventory-*` fixtures and unit temporary directories were context-cleaned; final fixture `/var/tmp/continuity-absolute-inventory-uo51basn` is absent, no owned inventory scratch remains. Cache ready marker bytes/inode unchanged. Existing staged/dirty/untracked files and all raw failed evidence preserved. No Phase 1 acceptance or independent review is claimed.
