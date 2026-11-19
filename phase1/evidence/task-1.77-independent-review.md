# 1.77 Whole-Phase Contract — Independent Review Receipt (parent record, label: review1)

Reviewer: Hermes independent reviewer (delegate deleg_2147ddd0). Fresh label
`review1` against the frozen candidate1 (committed HEAD
`1544b3d804aa74cc1114a974f1fe4ad4f562963e`). This file is the parent's
verdict record, written after re-verifying every reviewer receipt over SSH.

## Freeze

- BEFORE and AFTER (and again after receipt writes): verify printed
  `FROZEN-CANDIDATE-MATCH candidate1`. HEAD unchanged throughout.
- Parent re-ran the freeze verify after the review: `FROZEN-CANDIDATE-MATCH candidate1`.

## Stage A — repaired legacy whole-phase suite

- Command: `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/human_suite.py --output /home/proof/.task177legacy/human-repaired-review1.json` (detached, idempotent: reused bound profile `phase1-test` + cached runtime view).
- Exit 0. Receipt `phase1/evidence/human-repaired-review1.json`, sha256 `8a5e04c11b68a4134101202d6cf61a3244f6c7d93bd1ffc6f45b7e81c822cee5`.
- Status counts exactly equal to candidate1 (`phase1/evidence/human-repaired.json`, sha256 `75a855d58a8d28e1355bda0da4c23738914c37784f2153d233e629c8545d3ac7`):
  PASS 496, AVAILABLE 188, UNAVAILABLE 53, POLICY_REFUSAL 25,
  OBSERVED_AUTHORITY_REFUSAL 9, UNSUPPORTED_OR_AUTHORITY_DENIED 4, INVENTORY 3,
  UNQUALIFIED_AUTHORITY_CONTROL / UNAVAILABLE_EXTENSION / EXPECTED_DAC_REFUSAL /
  NOT_EXECUTED_NO_CREDENTIALS 1 each. FAIL 0, OPEN 0. 782 records.
  `outside_unchanged=true`, `sibling_unchanged=true`, same revision.

## Stage B — consolidated task177 suite (all rows 1.01–1.78 + 1b.01–1b.22)

- Same populated runtime `/home/proof/.task177` (prepare intentionally NOT
  re-run: it asserts a fresh runtime.json and a second ~2 GiB view build could
  not fit the 2.2G free disk; the suite is re-runnable against the populated
  runtime, demonstrated by the implementer's eight runs).
- `.venv/bin/python phase1/task177_run.py review1 suite` exit 0.
- `.venv/bin/python phase1/task177_run.py review1 check` exit 0.
- results.json: 88/88 ok (85 functional + 3 NFR); zero failed ids.
- qualified.json: passed=true, errors=[], synthetic_cases=22 (all rejected),
  per_row 100/100 ok. Rows 1.77/1.78/1b.22 carry zero cases by documented
  design (this suite IS the 1.77 execution; 1.78 is the outcome record).
- summary.json: foreign_equal=true, failed_cases=[], nfr.failed=[].
- Foreign witness (review1 pair): sha256 `47f2e09c…` before == after,
  byte-identical.
- Disclosure: zero `FOREIGN-177` hits in all review1 observation files
  (results/qualified/summary/stage logs); the marker appears only in the two
  witness snapshots (comparison material) and reviewer prose.
- Processes: `pgrep -c bwrap` = 0; no task177/human_suite processes.
- Per-case: 88 expected-vs-actual entries, zero mismatches.

## Out-of-scope record (agreed)

Raw TCP beyond the CONNECT allowlist, SOCKS, web/browsing routes, machine-wide
external peers, remote MCP/connector dispatch. Same five boundaries in the
checker's out_of_scope list and task177-human-suite.md (item-1 wording
semantically identical). `out_of_scope_agreement=true`.

## Remaining limits (recorded, not waived)

- Live routed HTTP/WS flows unexercised (aiohttp absent in the VM) — UNAVAILABLE.
- OpenSSH family cannot start inside the sandbox (reserved subuid has no
  passwd entry in the view; 1b.03 consequence) — UNAVAILABLE.
- Host AppArmor lsblk profile: lsblk host control UNQUALIFIED_AUTHORITY_CONTROL.
- `/proc/self/mountinfo` discloses operator username/layout (1b.20 decision:
  documented, not hidden).
- Credential injection into the egress proxy deferred to Phase 8.

## Conclusion

**PASS.** Rows 1.77 and 1.78 close at their contracts: an independent reviewer
executed the written whole-phase contract (post-1b repaired legacy suite plus
the consolidated re-verification of every row 1.01–1.78 and 1b.01–1b.22)
against the exact committed candidate, and the outcome and remaining limits
are recorded in the canonical plan. This accepts Phase 1 at its recorded scope
and limits. Automatic dispatch, Phase 2+ and public admission remain held.
