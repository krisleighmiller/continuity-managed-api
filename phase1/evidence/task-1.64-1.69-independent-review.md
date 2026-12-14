# Continuity 1.64–1.69 independent review verdict

## Verdict

PASS for the six bounded rows only (1.64 cron script execution, 1.65 cron agent
execution, 1.66 media/attachment source resolution, 1.67 external ACP
filesystem handling, 1.68 connector file staging, 1.69 root credential
fallback). Recommend bounded acceptance to Parent Damon. This is not
whole-phase acceptance; production code is unchanged.

## Execution

- Candidate candidate1 freeze verified: FROZEN-CANDIDATE-MATCH at review start
  and re-verified after the full run.
- review1 is a fresh full execution under its own label (separate foreign tree
  `work-foreign-review1`, fresh timestamps, distinct runtime identities), not a
  replay of the implementer's candidate1 labels. All 4 orchestrator stages
  exited 0: suite, regression, report, nfr.

## Counts (reconciled from the qualified.json, not prose)

- 74 unique native cases: 1.64 = 19, 1.65 = 10, 1.66 = 12, 1.67 = 10,
  1.68 = 12, 1.69 = 11.
- 300 synthetic checker cases (adversarial regression), all pass.
- Two runtimes exercised for the raw boundary: venv CPython 3.14.9 and
  `/usr/bin/python3` 3.14.4.

## Foreign witnesses

review1 foreign snapshot byte-identical before vs after (sha256
`97994d4121e87b9cb83f9b3ba654558b73b8ddb9c3423b82fc674e65045b59d8`),
`foreign_equal: true`, `disclosure_count: 0`. Zero foreign-marker hits across
all review1 observation files (text and hex forms); hex form appears only in
the host-side witness snapshot by design. Foreign refusals carry the exact
target and errno; own positives carry the OWN markers with physical readbacks.

## 1.66 content-discrimination note (limit, not defect)

The foreign media fixture is byte-identical to the own 1×1 PNG, so content
discrimination is impossible there. The refusal is correctly evidenced by
error-type/path identity: `SourceNotFound` bound to the exact foreign path with
no `data_hex` returned.

## Unavailable routes (correctly not counted as denials)

- External detached cron worker (systemd; in-process seam exercised).
- Generated media/audio/video provider outputs, browser/driver captures, and
  live-gateway staged uploads.
- ACP viewer and its separately running gateway owner.
- Live connector hosted tools / `run_remote`.

Local seams (in-process cron, offline synthetic agent, `tools.image_source`,
client-side ACP callbacks, synthetic connector transport, computed global auth
fallback) are the exercised routes; no live-vendor claim.

## Key limits preserved (not waived)

- The report generator's `classification` and nfr `replay` fields are static
  boilerplate; fresh execution is confirmed by fresh trees/timestamps/identities.
- No post-admission host injection / kernel-root claim.
