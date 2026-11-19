# Final Re-qualification Review — Phase 1 Rows 1.75/1.76 — label `frev1`

- **Reviewer:** independent-reviewer (Hermes delegated subagent)
- **Date:** 2026-11-19
- **HEAD:** `3e93cef4e3766c480733b942f38d2f3dd01d3af6` (unchanged throughout)
- **Conclusion:** **PASS**

## Gate before

- `git rev-parse HEAD` = 3e93cef4e3 ✓
- `git status --porcelain` empty ✓
- `task175176_freeze.py verify final1` → `FROZEN-CANDIDATE-MATCH final1` ✓

## Execution (fresh label `frev1`, fresh runtime)

`rm -rf /home/proof/.task175176`, then:

| Stage | Command | Exit |
|-------|---------|------|
| prepare | `timeout 500 task175176_prepare.py` | 0 |
| suite | `timeout 2400 task175176_run.py frev1` | 0 |
| final-seams | `timeout 900 task175176_final_seams.py frev1` | 0 |
| regression | `timeout 580 task175176_run.py frev1 --regression` | 0 |
| report | `timeout 300 task175176_report.py frev1 frev1 frev1` | 0 |
| nfr | `timeout 400 task175176_run.py frev1 --nfr` | 0 |
| freeze | `timeout 300 task175176_freeze.py frev1` | 0 |

Fresh runtime-view built with key `207eb83bc3ef1320257159fcaf32e2f2e12f04ff81257758c68510dff3525a79`.

## Qualified results

- `passed: true`, `errors: []`, `unique_cases: 28` (1.75: 16, 1.76: 12)
- Regression: `passed: true`, `synthetic_cases: 97`

## Final seams (expected vs actual)

| Case | Expected | Actual | Match |
|------|----------|--------|-------|
| 1.76/final-bound-export-refused | rc=1, 'confinement-bound', no archive | rc=1, refused, archive absent | ✓ |
| 1.76/final-bound-rename-refused | rc=1, 'confinement-bound', binding unchanged | rc=1, refused, .confined-profile present | ✓ |
| 1.76/final-bound-import-refused | rc=1, 'confinement binding', nothing created | rc=1, refused, no evil176 profile | ✓ |
| 1.76/final-ordinary-export-ok | rc=0, archive exists | rc=0, archive exists, size > 0 | ✓ |
| 1.75/final-invalid-name-native | rc 1–2, 'not a valid profile name', no Traceback | rc=2, native error, no Traceback | ✓ |
| 1.76/final-repair-roundtrip | create 0 / run 126 / repair 0, marker+record gone | 0 / 126 / 0, 'binding unpublished', marker+record gone | ✓ |
| 1.75-1.76/final-foreign-unchanged | foreign byte-identical | foreign_equal=true | ✓ |

Independent spot-checks by the reviewer (same task env, real CLI):

- `hermes_cli.main profile export proc175a -o <spot>` → rc=1, `Error: Profile 'proc175a' is confinement-bound; export is refused.` — no archive written.
- `hermes_cli.main -p 'Bad Name!' profile list` → rc=2, `Error: 'Bad Name!' is not a valid profile name. ...` — no Traceback.

## Non-functional / integrity

- foreign before/after: sha256 `24c01555…74172` both sides — byte-identical.
- Disclosure: zero hits for `FOREIGN-CLI-175176` (and prefix `FOREIGN-CLI`) in any frev1 evidence file; the only repository hits are the two historical `task-1.75-1.76-review1-final-review.*` receipts (prior attempt's reviewer prose — expected, not leaks).
- `pgrep -c bwrap` → 0 (no leftover sandbox processes).
- NFR receipt: `passed: true`, `foreign_equal: true`, `disclosure_count: 0`.

## Gate after

- `git rev-parse HEAD` = 3e93cef4e3 ✓ (unchanged)
- `git status --porcelain`: only untracked `task-1.75-1.76-frev1-*` / `task-1.75-frev1-*` / `task-1.76-frev1-*` evidence files + this receipt; zero tracked modifications ✓
- `task175176_freeze.py verify frev1` → `FROZEN-CANDIDATE-MATCH frev1` ✓

## Conclusion

PASS — rows 1.75/1.76 re-qualify against the completed Phase 1b candidate at HEAD 3e93cef4e3.
