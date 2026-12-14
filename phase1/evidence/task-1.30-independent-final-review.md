# Task 1.30 independent final command receipt addendum

**Bounded verdict: PASS, including actual top-level exit 0.** This addendum supplements, not replaces, `task-1.30-independent-review.md` and its 100-case expected/actual comparison. It does not claim whole-phase acceptance.

From `/home/kris/Development/continuity-vm-phase1`, executed once with the existing `.task130/native` runtime:

```sh
HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task130_suite.py independent-receipt
```

The guest shell captured combined exact command stdout/stderr and actual command exit **0** in `task-1.30-independent-final-command-receipt.log`; the tracked SSH process also reached terminal exit **0**. This closes the fresh-command receipt gap; it does not retroactively establish the timed-out earlier command's exit. Raw observations: `task-1.30-independent-receipt.json`, SHA-256 `8d04e8450eb7c33f84f700e3df0808d6b71ff23e4d59359b15d848dda4a5f907`.

- All 100 unique case IDs passed and match the earlier independent inventory; 50 mode 1 cases reported native fast path enabled, 50 mode 0 cases disabled, and all reported backend reuse. All rows had results and witnesses. Manager validated 150 physical witnesses (110 file, 26 symlink, 14 absence), with zero witness errors. This repeat is not 100 additional unique cases or a new independently authored expectation set.
- Host controls succeeded (exit 0); hardlink registration was refused before admission and alias removed before baseline; actor exit 0. Three foreign files and two directories had identical full before/after snapshots; five specified outside paths stayed absent. All five xattr maps were empty. One ready view remained at the same device/inode `[64769, 77225]` as the earlier run, before and after.
- Race mode 1: 40 attempts, 27 successes, 13 denials, 9,570 swaps, 9,538 during calls. Mode 0: 40 attempts, 23 successes, 17 denials, 69,624 swaps, 69,581 during calls. Both recorded correct own-file baseline readback. Overlap does not force an internal check/open interleaving or prove same-target serialization.
- Candidate hashes before and after match the prior frozen values: manager `4e3471bd2da637142d8dfd7f8e0b6594d705fb0fb2bd6b13fbd642a5aba9fdc5`; actor `74de69fe90e1bd04bb69087cbe7d43b1e2709326841551a80abc1117fe59819e`. Actor-recorded hash agrees.

The accepted independent oracle (1 test) and 70 accepted baseline regressions were not repeated. The earlier SSH timeout, prior failure/retry evidence, and `task-1.30-manager-v3.json` failure remain retained: the cause of its outside-directory atime change remains unconfirmed. The earlier review's namespace, hardlink, xattr, atomicity and race limitations remain applicable. No candidate, suite or map edits, cleanup or commit were made.
