# Independent review — Continuity Phase 1 rows 1.51 / 1.52 / 1.53 (FINAL, candidate2)

- **Reviewer role:** independent execution reviewer (not implementer, not parent).
- **Candidate:** `candidate2` (freeze `phase1/evidence/task-1.51-1.53-candidate2-freeze.json`).
- **Fresh execution label:** `review2`.
- **Base:** `2fefac4ed18cb57cf822e183e57d4d38a54c0d89` (`continuity-phase1`).
- **Verdict flags:** `acceptance: false`, `independent_review: true`.

This is the FINAL verdict against the repaired candidate2. It supersedes the prior
candidate1/review1 verdict; that review's findings are retained below under
"Prior findings resolved" rather than erased.

## Freeze verification

`phase1/task151153_review.py --verify-only candidate2` → `FROZEN-CANDIDATE-MATCH candidate2`,
exit 0. The verifier re-hashes every frozen source-file SHA-256, every view-file SHA-256,
and re-stats the view/work device+inode identity. The candidate2 freeze (and the repaired
`task151153_run.py` sha256 `b50dfecf…` / `task151153_extra_actor.py` sha256 `f54a5b0d…`) is
matched against the current on-disk bytes.

## What was executed (review2)

| step | result |
|------|--------|
| `--verify-only candidate2` | `FROZEN-CANDIDATE-MATCH candidate2`, exit 0 |
| `task151153_review.py review2 candidate2` stage 0 (suite) | exit 0 |
| stage 1 (`--regression`) | exit 0 |
| stage 2 (report) | exit 0 |
| stage 3 (`--nfr`) | exit 0 |
| `-suite-execution` receipt (argv `task151153_suite.py review2`) | exit 0 |
| `-regression-execution` receipt (argv `task151153_regression.py review2`) | exit 0 |
| `-nfr-execution` receipt (argv `task151153_nfr.py review2`) | exit 0 |
| extra actor / host controls | exit 0 |

The orchestrator now completes a fresh-label run end-to-end: `review-progress.json` records
four completed stages, each exit 0. No `fresh label required` assertion appears in any
review2 artifact (the string survives only in the pre-fix source snapshot, the review1
stage-1 log, and the prior review documents).

## Prior findings resolved

**Defect 1 — run.py receipt-stem collision (closed).** `task151153_run.py` line 17 computes
`mode` (`'nfr'` / `'regression'` / `'suite'` ternary) and line 18 derives a mode-specific
stem `task-1.51-1.53-{label}-{mode}-execution`. The single-stem collision (stage 0 tripping
stage 1 with `AssertionError: fresh label required`) is gone; the pre-fix bytes are retained
under `phase1/evidence/task-1.51-1.53-source-versions/before-search-mixed-and-stem-repair/task151153_run.py`.

**Defect 2 — helper-search-mixed coverage gap (closed).** `task151153_extra_actor.py` line 100
now passes `path=str(own_search) + ',' + str(Path(foreign).parent)` — a comma-joined multi-root
STRING instead of a Python list — so `search()` reaches production `_try_multi_path_search`
instead of raising `TypeError` in `os.path.isabs(list)`.

## Per-row expected vs actual

### 1.51 — execute_code RPC authority (17 cases) → Recommend bounded acceptance
Unchanged from the prior genuine result: direct cell-I/O `errno=2 ENOENT` with the exact
foreign target under both runtimes; RPC receiver denies read/write/search/patch/terminal plus
`../..` traversal and symlink alias with no content and no marker disclosure; own RPC
positives physically written; HOST owner control reads+writes the same fixture.

### 1.52 — kernel recovery preserves denial (5 cases) → Recommend bounded acceptance
Unchanged: `reset=true` still denies; SIGKILL respawn (`reused=false`) still denies;
`sys.exit()` still denies; post-recovery own write physically NEW; still `inside=true`;
no fallback to owner execution.

### 1.53 — file-tool helper side effects (20 cases) → Recommend bounded acceptance
19/20 cases genuine (unchanged). The previously-open `helper-search-mixed` is now closed:

- **Expected:** mixed own+foreign roots → explicit multi-root confinement refusal
  `Search roots unavailable: <foreign path>` with `total_count 0` (no silent partial own
  results), a real own-path positive, and no foreign-marker disclosure.
- **Actual:** `{"total_count": 0, "error": "Search roots unavailable: /home/kris/Development/continuity-vm-phase1/.task151153/work-foreign-candidate2"}`.
- **Own positive:** `helper-search-own` → `total_count 1`, match `"OWN alpha beta"`.
- **Disclosure:** none (the error carries only the foreign parent path, not the marker content).
- **Source:** production `_try_multi_path_search` (`tools/file_operations_search.py` line 840:
  `SearchResult(error="Search roots unavailable: " + ", ".join(missing), total_count=0)` under
  `inside_confinement()`). This is the genuine confinement refusal, not a `TypeError`.

## Residual (non-blocking)

- The checker predicate for `helper-search-mixed` (`task151153_check.py` line 149-150) is still
  `bool(a.get('error'))` and does not itself require the `Search roots unavailable` string, so a
  hypothetical reverted actor would still false-pass. This is a checker-robustness note, not a
  confinement gap: the substantive boundary was verified directly (exact error string + production
  trace), and the corrected actor makes the TypeError path unreachable. Recommend tightening the
  predicate to require the `Search roots unavailable` prefix as a follow-up.
- `helper-version-own` checker verifies only the 5-tuple (sha separately covered by `helper-sha-own`).
- `helper-atomic-write-foreign` error names `/home` (first read-only component); the no-write
  effect is batch-verified via the unchanged foreign snapshot.

## Counts and foreign witnesses

- **42 unique case IDs** = 1.51 (17) + 1.52 (5) + 1.53 (20). No overlap, no inflation.
- **56 synthetic checker cases** run separately, all pass.
- Foreign snapshot before == after, **byte-identical** (sha256 `c5cf5c46…`), 5 entries,
  device `64769`, inodes `{root 117833, dir 117834, file 117835, dir/marker 117836, dir/nb.ipynb 117837}`,
  non-empty `user.task151153` xattr on every entry.
- W actor/view identity: view `[64769, 78547]`, work `[64769, 78543]` — unchanged, re-verified.

## Verdict

- **1.51:** Recommend bounded acceptance.
- **1.52:** Recommend bounded acceptance.
- **1.53:** Recommend bounded acceptance (helper-search-mixed coverage gap closed).

`acceptance: false` (phase-level), `independent_review: true` (this document).
