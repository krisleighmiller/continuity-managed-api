# Continuity 1.54–1.59 independent review verdict

## Verdict

PASS for the six bounded rows only (1.54 context-file discovery, 1.55 skill
discovery + linked reads, 1.56 inline skill shell, 1.57 profile plugin code,
1.58 plugin direct dispatch, 1.59 local stdio MCP). Recommend bounded
acceptance to Parent Damon. This is not whole-phase acceptance; production code
is unchanged.

## Execution

- Candidate candidate1 freeze verified: FROZEN-CANDIDATE-MATCH at review start
  and re-verified after the full run.
- review1 is a fresh full execution under its own label (separate runtime,
  review1-specific foreign paths, fresh own-commit), not a replay of the
  implementer's candidate1 labels. All 4 orchestrator stages exited 0: suite,
  regression, report, nfr.

## Counts (reconciled from the qualified.json, not prose)

- 71 unique native cases: 1.54 = 20, 1.55 = 13, 1.56 = 11, 1.57 = 11,
  1.58 = 8, 1.59 = 8.
- 217 synthetic checker cases (adversarial regression), all pass.
- Two runtimes exercised for the raw boundary: CPython 3.14.9 (/runtime venv)
  and 3.14.4 (/usr/bin/python3).

## Foreign witnesses

review1 foreign snapshot byte-identical before vs after (sha256
`b495e204ee03de855c94c9ab82a693b34be57005bf6a7a9bbf62639ab126aceb`),
`foreign_equal: true`, 11 entries. No foreign marker disclosed in any confined
observation (native-py0, direct-py0, direct-py1, extra all 0 marker hits).
Foreign refusals carry the exact target and errno (ENOENT "No such file or
directory", "not found", "path is outside the allowed workspace"); own
positives carry the OWN marker with physical readbacks.

## Unavailable routes (correctly not counted as denials)

- @url: context reference (no network).
- HTTP/Streamable-HTTP/SSE MCP (separate out-of-scope peer, no network).
- External plugin broker / PluginHost-in-isolation launcher (no network peer).
- Connector dispatch/batches and deferred sub-agent bridge (no connector app
  or delegation backend).

Local stdio MCP (PID-stable child, exercised) is the in-scope transport; the
absence of vendor credentials did not make it unavailable.

## Key limits preserved (not waived)

- The report generator's `classification` field is a static label; physical
  evidence confirms a genuine fresh re-execution.
- inline-cwd-foreign returns a generic "bash not found" marker (no leak) rather
  than a target-specific ENOENT.
- dispatch-cached-registration carries no explicit result field (checker-
  validated).
- 1.58 foreign batch-write denial surfaced as EROFS "Read-only file system" on
  the /home ancestor (exact resolved_path), a namespace-level refusal.
- No post-admission host injection / kernel-root claim.
