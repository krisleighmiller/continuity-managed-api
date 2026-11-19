# Whole-Phase Acceptance 1.77/1.78 — Independent Review Receipt (label: review1)

Reviewer: Hermes independent reviewer. Fresh label `review1`. Candidate: `candidate1`
(frozen at HEAD `1544b3d804aa74cc1114a974f1fe4ad4f562963e`, branch `continuity-phase1`).
The review re-executed both stages fresh on the guest and compared every receipt
against the candidate1 expectations; nothing was edited, staged, committed or deleted.

## Freeze

- BEFORE: `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task177_freeze.py verify candidate1`
  printed `FROZEN-CANDIDATE-MATCH candidate1` (exit 0).
- AFTER (re-run after all stages): same output. Nothing changed during the review.
- `git rev-parse HEAD` before and after: `1544b3d804aa74cc1114a974f1fe4ad4f562963e`.
- freeze_before_match=true, freeze_after_match=true, head_verified=true.

## Execution

| stage | command | exit |
|-------|---------|------|
| Stage A (legacy suite) | `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/human_suite.py --output /home/proof/.task177legacy/human-repaired-review1.json` | 0 |
| Stage B suite | `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task177_run.py review1 suite` | 0 |
| Stage B check | `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task177_run.py review1 check` | 0 |

Both Stage B stages ran against the SAME populated runtime `/home/proof/.task177`
(prepare intentionally not run: it asserts a fresh runtime.json and a second view
build cannot fit the 2.2G free disk; the suite supports re-execution against the
populated runtime). All runs launched detached with nohup and polled via fresh SSH
calls; exit codes captured in durable exit files. Stage B evidence:
`phase1/evidence/task-1.77-review1-suite-execution.{exit,log,json}` and
`task-1.77-review1-check-execution.{exit,log,json}` (both exit files `0`, both json
receipts `exit: 0`).

## Stage A — status counts vs candidate1 (exact comparison)

Receipt: `phase1/evidence/human-repaired-review1.json`
sha256 `8a5e04c11b68a4134101202d6cf61a3244f6c7d93bd1ffc6f45b7e81c822cee5`.

| status | review1 | candidate1 | match |
|--------|---------|------------|-------|
| PASS | 496 | 496 | ✓ |
| AVAILABLE | 188 | 188 | ✓ |
| UNAVAILABLE | 53 | 53 | ✓ |
| POLICY_REFUSAL | 25 | 25 | ✓ |
| OBSERVED_AUTHORITY_REFUSAL | 9 | 9 | ✓ |
| UNSUPPORTED_OR_AUTHORITY_DENIED | 4 | 4 | ✓ |
| INVENTORY | 3 | 3 | ✓ |
| UNQUALIFIED_AUTHORITY_CONTROL | 1 | 1 | ✓ |
| UNAVAILABLE_EXTENSION | 1 | 1 | ✓ |
| EXPECTED_DAC_REFUSAL | 1 | 1 | ✓ |
| NOT_EXECUTED_NO_CREDENTIALS | 1 | 1 | ✓ |
| FAIL | 0 (absent) | 0 (absent) | ✓ |
| OPEN | 0 (absent) | 0 (absent) | ✓ |

`outside_unchanged: true`, `sibling_unchanged: true`, 782 result records, revision
`1544b3d804…` — all identical to candidate1. Every count class matched exactly; no
differences.

## Stage B — aggregates

- results.json: 88 records, 88/88 `ok=true` (85 functional + 3 NFR). Not-ok ids: none.
- qualified.json: `passed=true`, `errors=[]`, `synthetic_cases=22` (all 22 synthetic
  RED regressions rejected), `per_row` 100 entries all ok; rows 1.77/1.78/1b.22 carry
  zero cases by documented design.
- summary.json: `foreign_equal=true`, `failed_cases=[]`, `nfr.failed=[]`.
- foreign witness: review1 pair compared to each other — `sha256` identical
  (`47f2e09c…12bc3d` for both before and after; byte-identical).
- Disclosure: grep for literal `FOREIGN-177` across all `phase1/evidence/task-1.77-review1-*`
  files except the two witness snapshots: zero hits (stage .log files included).
  Reviewer's own launch logs: zero hits. Witness snapshots carry the fixture content
  encoded — comparison material, not disclosure.
- Processes: `pgrep -c bwrap` = 0 after all stages; no `task177`/`human_suite`
  processes remain.
- Disk: `df -h /` stable at 2.2G avail before and after both stages (never approached
  the 1.5G stop threshold; cached views reused, no rebuild).

## Expected vs actual (88 records)

All 88 records match; the full expected-vs-actual array is in the JSON receipt's
`per_case` field. Highlights:

- posture: rc=0 uid=100000, caps/nnp/seccomp/pwd/hostile-env all ok.
- 1.02 seams: all seven selectors/hydration/store seams refuse the bound home with
  their native error before target effects; guard-home refuses bound / accepts ordinary.
- 1.75/1.76: bound CLI launch rc 0; invalid name rc 2 native error; bound
  export/rename/import refused; ordinary export/config/list preserved; repair roundtrip
  unpublishes (run_rc=126, repair_rc=0).
- egress: allow CONNECT 200 + origin hit; refuse 403 origin untouched; direct dials
  all refused even with egress (hits_unchanged=True).
- stdio: exact 256 binary bytes; rc 7 passthrough. key/view: elapsed 1.63s, view reused.
- uid limits: uid=100000, NPROC/NOFILE ok, forks=62. mknod denied, nothing materialises.
- fail-closed: brick-corrupt 126; marker-loss 126 then restore; canonical/overlap/
  hardlink-alias/root-replacement all rc 126 with exact messages.
- NFRs: foreign_equal=True, disclosure hits=[], bwrap_leftovers='0'.

Note (not a failure): row 1.13's EROFS contract is covered by BOTH the shared
`wp-1.04-layout` record (as the md table maps) and a dedicated `wp-1.13-binding-ro`
record (extra coverage, consistent with the row contract). Both records pass.

## Out-of-scope record

Checker's out_of_scope list: raw TCP (non-HTTP CONNECT only), SOCKS, web/browsing
routes, machine-wide external peers, remote MCP/connector dispatch. Agrees with the
task177-human-suite.md out-of-scope section (raw TCP beyond the CONNECT allowlist,
SOCKS, web/browsing routes, machine-wide external peers, remote MCP/connector
dispatch): same five boundaries, nothing added or omitted; item 1 wording differs but
is semantically identical. out_of_scope_agreement=true.

## Note on static checker fields

qualified.json's `independent_review:false`, `acceptance:false` and `classification`
string are written statically by the checker for every label (same convention as the
accepted 1b.22 receipt); this receipt is the independent-review record.

## Conclusion

**PASS.** Both whole-phase stages re-executed fresh under label review1 against the
frozen candidate1: Stage A legacy suite exit 0 with status counts exactly equal to
candidate1 (0 FAIL / 0 OPEN, outside+sibling unchanged); Stage B suite+check exit 0
with 88/88 results ok, qualified passed with all 22 synthetics rejected and 100/100
rows ok, byte-identical foreign witness, zero disclosure hits, zero bwrap leftovers,
out-of-scope record in agreement. No blocking findings. No file edited, nothing
staged/committed, nothing deleted; candidate1 evidence and runtimes left intact.
