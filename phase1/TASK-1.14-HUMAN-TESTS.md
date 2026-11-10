# Task 1.14: required-enforcement refusal, human test suite

Only `t_ca410ab5`, dependency `t_a5eddba1`. No other row is completed.
Use the existing Phase 1 guest and checkout, `/home/kris/Development/continuity-vm-phase1`.
No dependency install, VM, venv, new runtime per test, commit, external board or Vault edit.

## Prepare once

```sh
cd /home/kris/Development/continuity-vm-phase1
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task114_checks.py prepare
```

The existing preparation helper stages one copy of the already-built shared
public runtime under `.task114/native`. It overlays the current checkout source;
it does not install a new environment. The fixture homes and W are sibling to
that public installation, preserving the trusted-source overlap restriction.
Preparation is idempotent for this frozen source. Every case reuses that same
view, interpreter and existing dependencies. The harness pins only its checked
cache key because the public installation has no Git database.

## Execute these three commands

Use `--label review` for independent execution, `manager` for implementation.
Commands explicitly create all writable homes, temp paths and pytest basetemps
inside `.task114`; bytecode and pytest cache output are disabled.

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task114_checks.py core --label review
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task114_checks.py native --label review
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task114_checks.py source --label review
```

Expected results:

1. **Core: 24 passed, no failures/errors/skips.** Missing library and each
   required ABI symbol refuse with ConfinementError. Init, first/last ordinary
   rule, flag-specific unshare rule, export and rewind failures refuse. Required
   syscall resolution cannot silently drop mount, swapoff or unshare. EMFILE,
   ENOSYS and EPERM memfd failures release the live context. ENOENT/EACCES/ENOEXEC
   from the exact Bubblewrap launch produce a named enforcement refusal, never
   retrying unrestricted. Repeated failures release contexts and FDs; a valid
   exported BPF stays nonempty, aligned, rewindable and caller-owned.
2. **Native: 37 passed, no failures/errors/skips.** The four original audit gaps
   (missing libseccomp, missing `/usr/bin/bwrap`, init failure, export failure)
   are each exercised through profile-run, long, short, equals, environment and
   sticky selection. Additional ABI, rule, syscall resolution, memfd, rewind
   and executable-permission failures refuse. Every such CLI result is 126,
   without traceback, host bootstrap/provider startup, target workload output,
   profile config/binding changes or owner fallback. Each denial is followed
   by useful actual confined work, including a real recvmsg EPERM policy probe
   and legitimate unshare(0). Real Bubblewrap additionally rejects malformed
   BPF, kernel-invalid aligned BPF and a required nonexistent bind source,
   without ever running the plain shell payload. Workload stdout/stderr and
   legitimate exit statuses 0, 7 and 126 remain intact.
3. **Source validator: exit 0, `mapping_complete: true`, `errors: []`.** This
   validates current source anchors/identity, not whole-phase behavior.

Raw command output, exact argv, status and JUnit files land in
`phase1/evidence/task-1.14-review-*`. A review verdict must record expected versus
actual execution, source identity, concrete findings and these scope limits.
Do not edit implementation, update cards or start another runtime.

## Fault-injection and acceptance limits

Host binaries/libraries are not removed or changed. Exact missing-library and
missing-executable OS failures are injected at their actual trusted-launcher
call sites. The remaining registration, admission, early CLI dispatch, real
libseccomp calls except the one failed operation, descriptor ownership and
recovery launches execute normally. These are not mocked success results.
The separate malformed-filter and missing-bind tests actually invoke Bubblewrap
and observe parser/kernel setup rejection. Trusted-launcher setup under W may
occur before enforcement finishes; the promise is refusal before the requested
workload and host bootstrap/data adoption, not absence of trusted setup writes.
The current supported guest platform is qualified, not every CPU architecture,
all Hermes functionality or whole-phase acceptance. Required unknown syscall
names deliberately refuse rather than silently dropping requested restrictions.

## Existing affected regressions

`task114_checks.py regressions --label manager` exercises the original named
missing-binding/unsafe-tree test with checkout-local fixture placement, the
existing real-kernel zero/nonzero-unshare check, admission identity/edge cases,
native refusal seams and the source-map suite. The original bodies are unchanged.
The initial map check correctly detected changed confinement source. Only its
reviewed source hash was refreshed, then that exact failed test was rerun with
`--node tests/test_native_route_map.py::test_native_route_map_covers_current_sources`.
Previously passing unaffected cases retain their accepted results. This is a
bounded affected-regression check, not a claim of a full repository suite.

## Cleanup and completion

After accepted execution, remove the entire task-owned `.task114` tree and only
new task bytecode, retain intentional source/tests/docs/evidence, and confirm no
task-owned processes remain. Preserve all pre-existing dirty/untracked files.
Record task 1.14's exact replacement map row inside the checkout; the canonical
external Vault/board remains untouched under the checkout-only scope.
