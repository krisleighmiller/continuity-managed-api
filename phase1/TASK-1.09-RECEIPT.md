# Task 1.09 implementation receipt

Task: `t_6b4cc3de` · dependency: `t_e4b21bf5`.
Scope: **Refuse admission without an established confined profile identity.**
Status: **F, finished for task 1.09 only.** Independent boundary review passed;
129 task checks and 270 affected regressions passed with no failures/errors/skips.
Task-owned fixtures, staged runtime copy and task-new bytecode are removed.

All implementation, tests, docs, evidence and task-owned fixtures are in this
Phase 1 checkout. No other task was dispatched or completed. No external board,
Vault, service, credential, package, VM, or Git publication change is authorized
or represented here. Existing dirty/untracked work is preserved.

## Reuse and remaining gap

Reused the native binding controller, `guard_home`, Linux/Bubblewrap launch,
shared PM environment/public runtime view, CLI parser and actual dashboard/TUI
handlers. The upstream profile scanner was inspected at
https://github.com/nousresearch/hermes-agent/blob/eb75627f/hermes_cli/main.py
and the full raw source at
https://raw.githubusercontent.com/NousResearch/hermes-agent/eb75627faf532fa6ffbdae59a0d14b0b385fc780/hermes_cli/main.py .
Its normalization, option-value, `--` and MCP-args semantics match the existing
native implementation. The smallest adaptation was to share those existing
functions, not invent another profile selector or confinement mechanism.

The initial seven AST seam tests did not establish the full admission contract.
Task regressions demonstrated malformed/nonregular/dangling metadata downgrade,
selector drift, cached secret and warm-store bypasses, alternate dotenv/scope
paths, profile identity switching and profile-state replacement before raw exec.
Witnessed RED outputs and subsequent GREEN outputs are retained separately.

## Implementation

- `hermes_cli/_profile_selection.py`: unchanged native selection functions moved
  from `main.py`, shared with early admission; shipped in the public runtime.
- `hermes_cli/confinement.py`: strict binding/receipt schema, no-follow/nonblocking
  regular admission record handling, fail-closed metadata probes, and positive
  registration knowledge across later metadata loss (including home aliases).
  This knowledge is process-local, not a new global binding registry or an ACL
  against trusted owner administration.
- The launcher-owned read-only receipt now identifies the root **and the exact
  profile directory object/name**. Helpers revalidate it; admitted A cannot adopt
  B, including an ordinary-looking B in the same W. Env flags are not authority.
- A trusted in-view gate verifies the profile identity **before any requested
  executable**, including a plain shell command. It execs the requested program,
  preserving stdio and exit status. Missing/nonexecutable commands remain errors.
- `main.py` refuses a profile-identity failure rather than taking its legacy owner
  fallback and validates before publishing a selected home. Early in-view CLI
  selection is checked before bootstrap, too.
- `env_loader.py` and `agent/secret_scope.py`: check explicit dotenv loading,
  external source application, hydration, snapshot access and scope construction
  before config/env reads, bootstrap, cached restoration or source application.
- `tui_gateway/server.py`: launch-home and cached `_db` access are revalidated,
  as are dedicated and foreign stores. Denial does not yield the owner handle.
- `phase1/native-route-map.json`: current admission anchors/identities and
  qualification only. No other route's behavior is declared completed.

## Test requirements and evidence

Written expected-versus-actual suite: `phase1/TASK-1.09-HUMAN-TESTS.md`.

- `tests/test_admission_identity.py`: all native selector channels, passthrough
  parity, supervisor/pinned-home behavior, malformed kernel receipts, metadata
  and binding schema, cached snapshot refusal, no legacy fallback, public source
  shipping and repeated identity checks.
- `tests/test_admission_identity_edges.py`: alternate dotenv/external-source/
  scope paths, warm and omitted/own stores, registration disappearance/aliases,
  exact admitted-vs-foreign identity, nested profile switching, malformed profile
  receipts and descriptor-leak regression.
- `tests/test_admission_routes.py`: real dashboard ASGI HTTP, WebSocket and TUI
  JSON-RPC entry paths, direct/cached stores, foreign recall/search/scroll and
  profile links. Audit hooks observe actual file/SQLite opens; bytes, inode and
  mutation metadata are compared. Denied requests must not read target data,
  register a served home, hydrate secrets, bootstrap/open stores, or fall back
  to owner state. Ordinary useful work after denial is exercised.
- `tests/test_admission_native.py`: native admission through supported selectors,
  useful confined work, damaged binding and replaced-root refusal followed by
  native recovery, profile-object replacement before raw exec, admitted-A versus
  foreign-home selector/store rejection, unchanged host registration/canary, and
  stdout/stderr/exit/error-code contracts. All cases reuse one prepared public
  view in the same existing VM/PM environment.
- `phase1/task109_legacy_checks.py`: the two original row-1.09 checks, original
  bodies retained, with checkout-only fixture placement and staged same-source
  installation so valid W fixtures do not overlap trusted installation input.

Candidate identities: `phase1/evidence/task-1.09-review-candidate.json`.
Runtime reuse: `phase1/evidence/task-1.09-runtime-reuse.json`.
Latest manager core run: `phase1/evidence/task-1.09-green-audit-final.txt`.
Original checks: `phase1/evidence/task-1.09-original-tests.txt`.
Accepted independent execution/review: `phase1/evidence/task-1.09-independent-review.json`.
Its raw command outputs are `task-1.09-review-{prepare,core-native,legacy,source-validator}.txt`;
`task-1.09-review-core-native.xml` records 127 core/native cases, and the legacy log records both originals.
Completion aggregate: `phase1/evidence/task-1.09-completion.json`.

## Known baseline, kept outside this task

A broader exploratory regression run exposed an unrelated pre-existing GUI
build-test assertion about npm argv and a prior gateway test leaking its
`_explicit_cli_profile` global into later GUI tests. Fresh-process comparison
against the exact pre-task `main.py` reproduced the same build assertion; the
other two GUI launch cases passed on both versions. See
`phase1/evidence/task-1.09-baseline-comparison.json` and
`phase1/evidence/task-1.09-bundled-current.txt`.
No unrelated implementation or test was repaired or silently counted green.

An initial native fixture cache-key error attempted an unnecessary public-view
build, timed out, and left a task-owned partial copy. It was removed immediately;
the fixture now explicitly reuses its prepared source-checked cache key. No new
VM, Python environment or dependency install was made. Final cleanup completed: the entire task-owned `.task109` tree and task-new bytecode
were removed, no active task processes remained. See `phase1/evidence/task-1.09-cleanup.json`.

## Limits

This is task 1.09, not all tools/services or whole-phase acceptance. ASGI HTTP/WS
integration is real in-process dispatch, not TCP/TLS deployment qualification.
The trusted owner controller may read admission metadata and public runtime
inputs outside W. Arbitrary owner administration and concurrent outside host
actors remain outside the confined-profile threat model. No external service
or later-phase hold is released.

## Checkout-local task-map entry

The completion state and replacement Code/Test cells are recorded in
`phase1/TASK-1.09-MAP-UPDATE.json`. The canonical Vault table is deliberately not
edited during this checkout-only request.

## Accepted manager regression result

The replacement affected regression run completed: **270 passed, 0 failures,
0 errors, 0 skips**, across 23 existing regression files. Raw results:
`phase1/evidence/task-1.09-regressions-final.txt` and `.xml`; parsed result:
`phase1/evidence/task-1.09-manager-regression-result.json`. This supersedes the
deliberately interrupted pre-audit run, not the separate independent task suite.

## Accepted independent result and cleanup

**PASS**, no blocking findings. The independent reviewer executed 107 core/route
cases, 20 actual native cases and both original row checks, with no skipped cases.
The source validator exited zero with `mapping_complete: true` and no errors.
Combined with the separately accepted 270 affected regressions, the parsed
non-overlapping results establish **399 unique passing tests** for this task and
its affected regression boundary. The unrelated known GUI baseline is not
misrepresented as a pass.

The reviewer recorded expected versus actual outcomes and scope limits in
`phase1/evidence/task-1.09-independent-review.json`. The source candidate remained
unchanged during execution. Final cleanup is recorded in
`phase1/evidence/task-1.09-cleanup.json`; the original shared environment/view and
all pre-existing work were preserved. No verification is reopened by this
receipt-only completion update. Whole-phase acceptance remains false.
