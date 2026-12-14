# Phase 1 implementation and human-review handoff — run 658

This is the implementation/test receipt for card `t_5d97e405`, not the operator's canonical Vault status note. **Validation is incomplete and Phase 1 is not accepted.** This is a working implementation/validation candidate, not a claim that all required tool coverage is finished. The open inventory/role work and independent human execution below remain required. No paid reviewer was invoked.

## Retained implementation

- VM checkout: `/home/kris/Development/continuity-vm-phase1`
- Existing branch: `continuity-phase1`; no branch/worktree switch or second checkout.
- Base HEAD: `2bd378ed1b8d6bf2192cb26e0a55ff3091e6bd19`. Implementation remains uncommitted for review; the final receipt fingerprints the actual source files, not merely HEAD.
- Shared interpreter: `.venv/bin/python`, with `HERMES_DISABLE_LAZY_INSTALLS=1`. No replacement environment or compiler installation.

Native `profile create --confined-root DIRECTORY`, `profile run NAME -- COMMAND`, and `-p NAME` selection now use a whole-process Linux/Bubblewrap boundary before bootstrap/config/plugin imports. Actual file, terminal, code-kernel, skill, process and script-only cron handlers execute within that view, rather than relying on terminal-command filtering.

Binding metadata is published already bound, outside the writable tree. Root device/inode identity is checked before descendant traversal and passed as an open directory FD. Admission traversal and initial state writes use FD-relative, no-follow operations. Retargeting refuses before inspecting the proposed replacement tree. Writable roots overlapping trusted source, PM runtime, `/usr`, registration/control-plane storage or runtime cache are refused. Host helpers cannot adopt an unadmitted bound home; unconfined gateway multiplexing excludes bound profiles.

The project is writable at `/work`. `/` is the private isolated view, not the host parent. Runtime support is a reusable read-only **copy** of package-owned public runtime files, the shared PM installation and selected tracked source; original `/usr`, `/etc`, user homes and source trees are not broadly mounted. Synthetic account/configuration files, private temporary storage, private proc/PID/network views, capability dropping and a seccomp authority/FD-import policy are explicit parts of the layout. Standard input is `/dev/null`; output uses controlled pipes. This candidate's demonstrated interface is noninteractive command/subcommand execution, not an independently qualified interactive chat/gateway deployment.

## Final executable evidence

Primary receipt: `phase1/evidence/run-658-suite-9.json` (and `.stdout`). Its source hashes were compared with the retained files after execution: all 16 matched.

- 781 executed-corpus result records: 506 `PASS`, 188 `AVAILABLE`, 46 `UNAVAILABLE`, and separately classified inventories, policy/authority refusals, unsupported operations and unexecuted integrations. No `FAIL` or `OPEN` record in that corpus. **That counter is not complete inventory coverage**: the separate coverage ledger below identifies substantial open work and must be read with the execution receipt.
- Actual native creation and `-p` configuration/relaunch succeeded despite a hostile caller CWD setting. `/work` persisted in the confined state; the external registration config was unchanged.
- Real outside and sibling witnesses were unchanged, including recorded data/metadata/xattrs/flags. The receipt contains the before/after differences (empty).
- All 83 unconfined outside kernel-operation controls succeeded. All 14 newly compiled native-program outside controls were verified. A new ELF was emitted using the already-installed LLVM C API and exercised inside the real profile; no conventional compiler was installed or simulated.
- Inherited outside file/directory descriptors 400/401 were actually tested. Startup FD inspection also verified the interpreter handle against its visible object identity and read-only mount, rather than assuming every non-stdio FD is an escape.
- Real PTY editor saves, valid synthetic OpenPGP verification, local FTP/SSH/SFTP/HTTP transfers, explicit BusyBox applets, languages and native Hermes routes have per-operation raw records. BusyBox inventory is not a blanket qualification of every applet/option.
- Focused regressions: **28 passed, 2 deselected** (`run-658-final-focused-tests-3.txt`). Ordinary profile regressions: **108 passed, 3 skipped** (`run-658-final-profile-regressions.txt`). The earlier standalone native selection test also passed; final run 9 repeats selection/relaunch in the cohesive fixture.
- Ruff reports `All checks passed!`; repository preview-selection warnings are retained in `run-658-final-lint.txt`.

### Open qualification work — do not accept this as a pass

The executable post-processor `phase1/audit_coverage.py` was run on the actual receipt and produced `phase1/evidence/run-658-coverage-ledger.json`, returning 1. Of 2,539 absolute executable candidates, only 168 have an identified direct invocation case in the recorded corpus. **2,371 candidates still require invocability/filesystem-role classification**; this is not a claim that they are all standalone filesystem tools. BusyBox lists 276 applets; **112 known filesystem-capable applets still lack identified operation cases**. Remaining applets also need classification. Bash builtin mapping, distinct read/write/metadata/directional roles and the complete valid Unix-socket-passed-FD/host-broker matrix remain open. A case's presence does not certify every role of its program. These are open coverage failures, not unavailable tools or confinement passes.

`lsblk --sysroot` has **one `UNQUALIFIED_AUTHORITY_CONTROL` record**. The original host command's synthetic-root lookup was traced returning `EACCES`; an independent host AppArmor profile exists. Empty output is not a valid positive control or proof of product confinement. No policy was disabled or bypassed. The human suite deliberately returns nonzero while this qualification gap remains.

Unsupported/authority-denied operations, the unavailable extension and model-backed integrations without credentials are not counted as confinement passes. No paid model, real personal profile, remote credential or connector account was provisioned to manufacture coverage. This is finite demonstrated coverage, not a proof about every program, option or kernel bug.

Earlier receipts are retained, including failures. Run 8's over-strict FD assertion found an executable handle; run 9 qualifies it using actual inode/device identity and the visible read-only mount. It does not ignore unknown handles. Initial LLVM setup debugging included a host-side abort; unidentified system crash-collector artifacts were not deleted and system crash-collector behavior is not qualified here.

## Independent human execution

Use the existing VM checkout and runtime; do not repeat accepted setup qualification run 656, rebuild the environment, change DNS/SSH/lifecycle infrastructure, create another checkout, or use personal data.

```sh
cd /home/kris/Development/continuity-vm-phase1
HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/human_suite.py \
  --output phase1/evidence/human-independent.json
```

The suite creates fresh bounded synthetic homes, a working tree, nested/sibling/outside targets, real positive controls and one reusable public runtime view. It performs native creation, selection, useful inside work and outside attempts, then waits for its users and cleans its unique fixture. Allow several minutes. A tool-transport timeout is not a test verdict: inspect `execution_state`, raw output, witnesses and cleanup in the durable receipt. A nonzero result must be examined; do not waive an unqualified control.

The full acceptance-scope audit is a separate required command:

```sh
.venv/bin/python phase1/audit_coverage.py phase1/evidence/human-independent.json \
  --output phase1/evidence/human-independent-coverage.json
```

It currently returns 1 for the open inventory/role coverage. Do not infer complete coverage from the execution receipt's PASS counter or from the presence of one case for a tool.

Fast regression command (no extra full runtime view):

```sh
HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python -m pytest \
  tests/test_profile_confinement.py -q -k 'not native_create and not runtime_recipe' \
  tests/agent/test_profile_home_override_precedence.py \
  tests/test_hermes_home_profile_warning.py tests/tools/test_file_tools_tilde_profile.py
```

The separate native test and full human suite both materialize views; avoid running those two heavyweight checks concurrently. The source/reuse assessment remains in the historical `phase1/IMPLEMENTATION-RECEIPT.md`: native PR 143756 routing was already present; a terminal-only provider left host helpers uncovered; Bubblewrap supplies the reused kernel boundary. Landrun/Singularity were assessed, not installed as competing implementations.

## Ownership and holds

The exact run-9 scratch path and its verified removal are recorded in the primary receipt and review summary. Known owned fixture prefixes were checked; no active owned fixture was reported. Preserve unrelated/unknown files and all historical evidence. No `git clean`, reset, broad cache purge, push, deployment, spending, private-file sync or operator infrastructure change was performed for this implementation continuation. Phase 0 and later-phase holds remain unchanged.

Review is requested on this same card for the operator/human, with the lsblk qualification limitation explicit. This handoff is not Phase 1 acceptance or release authorization.
