# Task 1b02 — Independent review verdict (parent-written)

Parent: Damon. Date: 2026-11-18. Row: Phase 1b **1b.02** (H1 egress core).

## Verdict: PASS (independent re-execution)

The independent reviewer re-executed frozen `candidate4` under a fresh
`review1` label on the setup01 guest via the unmodified orchestrator (explicit
frozen label `candidate4`; the orchestrator's stale `candidate1` default was a
harness-only defect, corrected after the review). Parent verified every value
directly against guest receipts.

- Freeze verify: `FROZEN-CANDIDATE-MATCH candidate4` before and after
- Stages: suite 0, check 0 (2 progress entries)
- qualified: `passed: true`, `errors: []`, 16 unique cases, 8 synthetic
- summary: no failed cases, NFR 2/2, `foreign_equal: true`
- Foreign sha256 both `9541dde20a713bac11e4c72aa58f3028fd9d82f78af4d3904c7cb4583e93a507`
- Disclosure: 0 marker hits across all review1 confined observation files
- No review/bwrap processes remain

All 16 exercised cases + 2 NFR match the written human suite: allow-flow
200 + origin bytes; non-allowlisted 403 with origin untouched; both SSRF-guard
cases refused via the real resolver (`ssrf guard refused`); allowlisted-offline
proxy-side refusal (`resolve failed`); DNS-less; netns-direct ECONNREFUSED;
no-egress and empty-allowlist postures; malformed config refuses the launch;
concurrent-isolation cross-403s both directions; env hygiene (EGRESS_FD
hidden, proxy vars, NO_PROXY stripped, SSL_CERT_FILE); 120 CA certs; exit 7
and 143 propagation; foreign byte-identical; posture UID1000/CapEff0/
NoNewPrivs1/Seccomp2 with egress on.

## Test-only seam (documented)

The allow-flow and concurrent-isolation cases monkeypatch
`EgressProxy._resolve`/`_dial` inside the suite process so an allowlisted
hostname reaches a synthetic local origin despite the offline guest.
Production code contains no test backdoor; the SSRF-guard and
allowlisted-offline cases exercise the REAL resolver.

## Suite-only defects found and fixed en route (receipts retained)

- Hostname case normalization across parse_allow_entry / parse_connect /
  EgressAllowlist (DNS names are case-insensitive; exact-match on the
  canonical lowercase form)
- unpatch_dial reassigns the original class methods instead of `del` (a `del`
  removed them for every later case)
- guard/offline evidence now records per-case proxy log deltas

Historical receipts: candidate1 (uppercase-host refusal), candidate2 (del bug),
candidate3 (checker evidence mismatch) remain in `phase1/evidence/`.

## Scope

Row 1b.02 bounded acceptance of the egress core. Not whole-phase acceptance.
