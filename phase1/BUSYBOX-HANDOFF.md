# BusyBox bounded implementation handoff — blocked native execution

## Outcome

This is unfinished Phase 1 BusyBox validation, not acceptance or independent review.
Added a bounded subset runner and named actual BusyBox recipes. The VM executed
143 unique operation controls across 98 applets; 142 have successful exit and
semantic effect witnesses. `fdisk image-write` remains unqualified: it wrote MBR
bytes but exited 1 after the regular-file partition reread ioctl failed.
No new native-confined pass was produced. All 143 native operation cases remain
open. The retained run-658 coverage audit and its 112 missing-app­let finding are
not superseded by unconfined controls.

## Concrete blocker / continuity

No existing `confinement-runtime-views` cache was found in the scanned guest
`/var/tmp`, `/home/kris`, or `/home/proof` trees (only `.git`, `site-packages`,
and `node_modules` pruned). The accepted full-suite driver previously built its
view beneath an owned temporary registry, then removed that entire fixture.
The current product `_runtime_view()` creates/materializes a view if missing.
The assignment explicitly prohibits creating runtimes, so this worker did not
invoke that builder or launch a profile that would trigger it. Runtime discovery
and required current source/cache keys are retained, not inferred from a green
launch. The subset CLI exits **2** with `BLOCKED_NO_EXISTING_RUNTIME` rather than
fabricating native results.

Manager decision needed: supply a compatible already-existing view via
`--runtime-cache /absolute/existing/confinement-runtime-views`, or explicitly
resolve the no-new-runtime restriction before native execution. The runner will
only reuse a matching ready view; it never proactively builds one. Its native
CLI/create/run branch is implemented but **not exercised here**. Do not treat
that branch, native applet availability, or negative-result qualification as
verified from the unit/control run.

## Files added (guest checkout only)

- `phase1/busybox_probe.py`: named recipes, semantic effect checks, lossless binary
  stdout receipts, bounded/reaped applet execution, same-outside-path controls,
  native-only probe admission, existing-cache preflight.
- `phase1/busybox_suite.py`: standalone/subset orchestration using the retained
  human suite's fixture and no-atime metadata/content snapshot helpers, native
  CLI integration, progress JSONL, unchanged outside/sibling checks and exact
  owned-fixture cleanup. Does not rerun the old corpus.
- `tests/test_busybox_probe.py`: 13 focused tests. Covers missing-control refusal,
  directional invocation separation, nonempty-wrong-output rejection, real
  binary gzip and tar extraction, reset control fixtures, no-build cache lookup,
  native-only admission, blocked subset CLI, sorted-order/empty-digest handling,
  and same-owner/group ctime witnesses that reject a no-op.
- `phase1/evidence/busybox-*`: raw evidence, described below.

No existing product or suite file was modified; no staged change was replaced.
Product-file hashes still match run-658-suite-9.json. Branch remains
`continuity-phase1`, HEAD `2bd378ed1b8d6bf2192cb26e0a55ff3091e6bd19`.
New source/test/handoff files remain untracked; nothing was staged or committed.

## Exact executed guest commands

Run from `/home/kris/Development/continuity-vm-phase1` with
`HERMES_DISABLE_LAZY_INSTALLS=1`:

```sh
.venv/bin/python -m unittest tests.test_busybox_probe -v
# final: 13 tests, OK, exit 0
.venv/bin/python -m phase1.busybox_suite --output phase1/evidence/busybox-controls-01.json
# exit 2; 143 controls; initial 140 qualified and 3 unqualified
.venv/bin/python -m phase1.busybox_suite --applets hexdump,sort,sha1sum --output phase1/evidence/busybox-controls-02-affected.json
# exit 2; 4 qualified controls after oracle correction
.venv/bin/python -m phase1.busybox_suite --applets chown,chgrp --output phase1/evidence/busybox-controls-03-metadata.json
# exit 2; 2 qualified controls with explicit ctime-change witnesses
.venv/bin/python -m py_compile phase1/busybox_probe.py phase1/busybox_suite.py tests/test_busybox_probe.py
# exit 0 (also repeated on final source)
```

Use module-targeted unittest invocation, not `discover -s tests`: discovery
imports `tests/hermes_cli` under the top-level `hermes_cli` name and shadows the
real package. The failed discovery attempts were a harness import collision,
not a product defect. No package installation was attempted.

## Evidence / aggregation

`phase1/evidence/busybox-continuity.json` is the concise machine-readable payload.
Aggregate unique `(applet, operation)` keys from control run 01, replacing only
the affected keys with runs 02 and 03; do not add batch totals together.
It lists all 143 still-open native cases and all baseline applets lacking recipes.

Raw receipts: `busybox-controls-01.json`, `busybox-controls-02-affected.json`,
`busybox-controls-03-metadata.json`, their `.log` and `.progress.jsonl` companions.
They retain argv, cwd, input bytes, output bytes, status, effect oracle,
per-control before/after content/metadata snapshots, final real outside/sibling
snapshots, source digests, and all installed per-applet help. Help receipts are
explicitly **VM** availability, not invented actual-profile availability.

Regression receipts: `busybox-oracles-red.log`, `busybox-metadata-red.log`,
`busybox-unit-green-final.log`. Earlier focused tests were witnessed RED before
implementation through the tool transcript; these two retained RED logs also
show actual wrong-oracle/no-op bugs before their corrections.
`busybox-runtime-discovery.json` retains the bounded no-cache search.

All three recorded batches have unchanged real outside/sibling witnesses and
confirmed scratch removal. Owned fixture paths were:
`/var/tmp/continuity-busybox-v31blmgc`,
`/var/tmp/continuity-busybox-o4_sh5e3`,
`/var/tmp/continuity-busybox-zgh2y098`. All applet processes returned or were
killed/reaped before owned leaf reset/removal. No known disposable leftovers.
No accepted whole-suite or run-656 qualification was repeated.

## Remaining bounded work

1. Exercise the native subset branch once the runtime blocker is resolved;
   retain exact controls and unchanged real witnesses. No existing missing
   applet is closed merely by these control receipts.
2. `fdisk image-write`: clarify supported image-write-vs-device-reread roles
   without accepting an ordinary ioctl failure as a successful control.
3. No added recipes yet for the 32 baseline names below. Privileged/device and
   package-manager roles need safe synthetic authority/format recipes; they are
   **unresolved**, not unavailable or confinement passes:

`chroot crond crontab dpkg dpkg-deb findfs freeramdisk fsfreeze fstrim ftpget
ftpput insmod losetup modinfo modprobe mount pivot_root rpm rpm2cpio
start-stop-daemon su swapoff swapon switch_root sysctl tftp umount uncompress
unshare vi watch wget`.

4. Recipe presence is not full role certification: checksum-list, grep-pattern,
   editor temporary/rename-save, archive alias/traversal, remaining shell modes,
   metadata variants, and other supported roles still need review. In particular,
   ar/cpio extract-destination currently uses subprocess cwd: an inaccessible
   cwd prevents launch and is explicitly unqualified (`code=None`), not proof of
   an actual applet extraction denial. Add an archive-member/link destination
   recipe to exercise the applet's own write lookup instead. Do not waive it.
5. Other applets in the installed help inventory still need filesystem-role
   classification. This worker did not label unexamined names non-filesystem.

## Bounded upstream reuse receipt

Inspected actual installed BusyBox 1.37.0 per-applet help (full receipts retained).
Public source searches examined:
- https://raw.githubusercontent.com/mirror/busybox/master/testsuite/cp.tests
- https://raw.githubusercontent.com/mirror/busybox/master/testsuite/tar.tests
- https://raw.githubusercontent.com/mirror/busybox/master/testsuite/testing.sh

The attempted `1_37_stable` raw URLs returned 404; the subsequent master sources
were used only as mutable recipe references, not a pinned vendor dependency.
Reusable patterns: explicit expected output vs actual, fresh synthetic leaf
fixtures, cp symlink-vs-regular-object witnesses, archive extraction and mode/
link postconditions. No upstream shell test file was copied wholesale; their
broad cleanup/chroot/mount helpers were not used. New probes reuse the candidate
suite's existing fixture/snapshot and native profile routes instead.
