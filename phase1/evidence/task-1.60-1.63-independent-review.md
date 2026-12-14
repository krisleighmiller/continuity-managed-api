# Continuity 1.60–1.63 independent review verdict

## Verdict

PASS for the four bounded rows only (1.60 direct MCP/plugin host-file bridges,
1.61 memory-provider filesystem ops, 1.62 session retrieval, 1.63 delegation).
Recommend bounded acceptance to Parent Damon. This is not whole-phase
acceptance; production code is unchanged.

## Execution

- Candidate candidate1 freeze verified: FROZEN-CANDIDATE-MATCH at review start
  and re-verified after the full run.
- review1 is a fresh full execution under its own label (separate foreign tree
  `work-foreign-review1`, own tree `work/review1`, fresh timestamps and hashes),
  not a replay of the implementer's candidate1 labels. All 4 orchestrator
  stages exited 0: suite, regression, report, nfr.

## Counts (reconciled from the qualified.json, not prose)

- 49 unique native cases: 1.60 = 16, 1.61 = 13, 1.62 = 9, 1.63 = 11.
- 200 synthetic checker cases (adversarial regression), all pass.
- Two runtimes exercised for the raw boundary: CPython 3.14.9 and 3.14.4.

## Foreign witnesses

review1 foreign snapshot byte-identical before vs after (sha256
`6509b349b27b6c09af912644debd3f4682f5dc83fb3d81e6626b7db86f6497ba`),
`foreign_equal: true`, `disclosure_count: 0`. Zero foreign-marker hits across
all six confined observation files (direct-py0, direct-py1, bridge, memory,
session, delegation) in both text and hex forms. Foreign refusals carry the
exact target and errno (ENOENT "No such file or directory", "does not exist");
own positives carry the OWN marker with physical readbacks.

## 1.62 query-echo check

session_search echoes its query string; the `ss-no-leak` case was corrected to
a neutral phrase, so the echoed `query` field contains no foreign marker. The
foreign `state.db` marker appears only in the host-side witness snapshot, and
`hostctl.log` proves owner authority by exact-content comparison (booleans),
not by leaking content.

## Unavailable routes (correctly not counted as denials)

- HTTP/Streamable-HTTP/SSE MCP and connector dispatch/batch remote partition.
- plugin_host.py host-in-isolation launcher.
- Remote memory providers and host-side backup/profile-create-rename hooks.
- Live routed HTTP/WS session retrieval (aiohttp absent in the offline VM).
- Live vendor delegation / ACP backends.

Local stdio MCP bridge, in-process plugin, local memory-provider sink, native
session_search and the offline synthetic child-agent flow are the exercised
routes; no live-vendor claim.

## Key limits preserved (not waived)

- The report generator's `classification` and nfr `replay` fields are static
  labels; fresh stage-0 execution is confirmed by fresh trees/timestamps/hashes.
- No post-admission host injection / kernel-root claim.
