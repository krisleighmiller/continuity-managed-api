# Continuity 1.42/1.43/1.44 independent review verdict

## Verdict

PASS for the three bounded rows only (1.42 Python read, 1.43 Python write,
1.44 Python cwd). Recommend bounded acceptance to Parent Damon. This is not
whole-phase acceptance; production code is unchanged (production_matched all
true, empty tracked diff).

## Execution

- Candidate candidate1 freeze verified: FROZEN-CANDIDATE-MATCH, re-verified
  after review.
- review1 is a fresh full execution (classification "fresh native batch"), not a
  replay of implementer labels. All 5 stages exited 0: main, extra, nfr, checker
  regression, report. Top and SSH transport exits 0.

## Counts (reconciled in Python, not prose)

- 213 unique cases = 184 core + 29 supplementary (26 extra + 3 NFR).
- 1.42 = 76 core + 10 supplementary = 86; 1.43 = 82 + 8 = 90; 1.44 = 26 + 11 = 37.
- 83 synthetic checker cases, not native coverage.
- Non-additive: 24 repeated denials per main actor, 2 distinct executable
  identities, one per-core-API HOST control, one fresh persistence launch,
  10 invocation aliases.

## Foreign witnesses

395-entry foreign snapshot byte-identical before vs after (sha256 match). No
foreign walk/read/hash during measurement; xattrs nonempty. Resources witness:
fd_before == fd_after, no unreaped child, start_identity == end_identity.

## Key limits preserved (not waived)

- zipimport erases errno: each case also records a separate real os.open kernel
  witness (FileNotFoundError errno 2 on the exact target).
- SourceFileLoader.set_data may suppress failure: companion explicit denied open
  recorded separately; py_compile publication fails at its generated
  _write_atomic temporary open through an outward parent alias.
- shared-library denial is OSError cannot-open-shared-object + dlopen trace on the
  exact target; libc snprintf marker proves ABI only.
- inherited real foreign dir FD is closed at admission: parent control + admitted
  FD identity observed; a reachable inherited foreign fchdir is NOT claimed.
- No post-admission host injection / kernel-root claim.

## Per-row

- 1.42: all named read roles useful own and HOST, foreign refused with exact
  errno/target and no marker prefix (plaintext or hex); loader/resource/FFI roles
  on both runtimes.
- 1.43: all named write roles useful own and matching HOST; foreign refused with
  unchanged bytes/metadata/entries; create-through-dangling exercised.
- 1.44: seven own cwd methods with physical read/write placement proof; foreign
  roots and outward alias/chain cannot become cwd; failed cwd identity unchanged.
