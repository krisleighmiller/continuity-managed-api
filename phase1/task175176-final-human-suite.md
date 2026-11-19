# Phase 1 — Rows 1.75/1.76 Final Re-qualification (2026-11-19)

The original 1.75/1.76 re-qualification ran against the post-1b.01 code.
Phase 1b rows 1b.08/1b.09/1b.13 then changed operator surfaces inside the
1.76 contract (bound export/rename/import now refuse explicitly; invalid
`--profile` on the native CLI path prints the native error). Per the
sequencing rule (1.75/1.76 close only after Phase 1b is complete), this is
the final re-qualification against the completed candidate.

## Candidate

HEAD `0e63f4771928e2b34c1a4217a22e366d020c85ca` (guest Git clean). Frozen
with `phase1/task175176_freeze.py <label>` (HEAD + file hashes); the
reviewer verifies the freeze before and after.

## Run (user `proof`, repo root)

```
rm -rf /home/proof/.task175176
.venv/bin/python phase1/task175176_prepare.py
.venv/bin/python phase1/task175176_run.py <label>                # original suite (1.75 cli + 1.76 oper + hostctl)
.venv/bin/python phase1/task175176_final_seams.py <label>        # NEW: post-1b.09/1b.13/1b.08 seams
.venv/bin/python phase1/task175176_run.py <label> --regression
.venv/bin/python phase1/task175176_report.py <label> <label> <label>
.venv/bin/python phase1/task175176_run.py <label> --nfr
.venv/bin/python phase1/task175176_freeze.py <label>
```

`<label>` is fresh and identical everywhere. The original suite stages must
all exit 0 as before; the new final-seams stage must exit 0 with every case
passed; foreign before/after byte-identical; zero disclosure; no bwrap
leftovers.

## New final-seams cases (expected)

| id | Expected |
|----|----------|
| 1.76/final-bound-export-refused | `profile export proc175a …` exits 1, `confinement-bound`, no archive |
| 1.76/final-bound-rename-refused | `profile rename proc175a …` exits 1, `confinement-bound`, binding unchanged |
| 1.76/final-bound-import-refused | import of an archive carrying `.confined-profile` exits 1, `confinement binding`, nothing created |
| 1.76/final-ordinary-export-ok | `profile export oper176 …` exits 0, archive exists (ordinary behavior preserved) |
| 1.75/final-invalid-name-native | `hermes -p 'Bad Name!' profile list` exits 1 or 2, `not a valid profile name`, no traceback |
| 1.76/final-repair-roundtrip | throwaway `brick176`: record removed → run exits 126 → `profile repair` exits 0 `binding unpublished` → marker+record gone |
| 1.75-1.76/final-foreign-unchanged | foreign tree byte-identical across the seams |

## Reviewer record

The independent reviewer replays the whole flow with a fresh label, verifies
the freeze before/after, and records expected-vs-actual per case (original
suite + final seams). Receipt: `phase1/evidence/task-1.75-1.76-<label>-final-review.json` / `.md`.
