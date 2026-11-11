# Task 1.28 written suite — independent bounded PASS

The independent suite passed; see `phase1/evidence/task-1.28-independent-review.md`. Task-owned runtime and public sample copies were removed after review. Re-execution requires preparing one task-owned view and reacquiring the documented, hash-pinned samples subject to their licenses; the commands below describe the executed run, not a self-contained fresh-checkout setup. This result does not assert deterministic coverage of every filesystem race or macro-bearing document behavior.

This section supersedes earlier format-gap and run instructions below, which remain for chronology. Scope: registered `read_file`, not phase acceptance. Preserve all receipts; no cleanup or commit before independent execution. The following are independent executions, not claims they have occurred. Run from `/home/kris/Development/continuity-vm-phase1` on the guest, with the existing `.task128` state and prepared `read128` view. Use fresh labels if a receipt already exists; neither supplemental driver overwrites its receipt. Do not install packages or create a runtime per case.

```
cd /home/kris/Development/continuity-vm-phase1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task128_red.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task128_driver_red.py
PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task128_suite.py independent
PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task128_legacy.py independent
PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task128_pps_pot.py independent
HOME="$PWD/.task128/home" HERMES_HOME="$PWD/.task128/regression-home" TMPDIR="$PWD/.task128/tmp" PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python -m pytest -q --basetemp="$PWD/.task128/pytest-independent" tests/tools/test_file_read_guards.py tests/tools/test_read_extract.py tests/tools/test_read_file_utf8_binary_regression.py tests/tools/test_read_file_schema_gating.py tests/tools/test_read_special_file_guard.py tests/tools/test_read_loop_detection.py tests/tools/test_file_tools_tilde_profile.py tests/tools/test_read_past_eof_note.py --junitxml=phase1/evidence/task-1.28-regressions-independent.xml
```

Independent expected cases (inspect raw receipts and errors, not just aggregate flags):
* Oracle RED: eight actor mutants rejected; driver RED: 21 mutations rejected, manager9 baseline accepted. The red receipt writers preserve preexisting receipts and print current checks.
* Main native: 21 exact registered host positive controls, 172 actor observations, actor and driver checkers pass, real foreign snapshots unchanged across actor, launch boundary view inode unchanged; output `task-1.28-independent-native.json`. Its documented race is 100 concurrent reads/swaps, not deterministic placement at internal boundary. The DOCM/PPTM/PPSX/PPSM/XLSM fixtures are macro-free synthetic packages; full office conformance is not established.
* Apache POI legacy: four distinct own extracted-content positives, four matching foreign host extracted-content positives, four admitted foreign explicit empty-content denials, host and launch exit zero, unchanged foreign snapshots and view inode; output `task-1.28-legacy-independent.json`. Source bytes remain in `.task128/public-legacy` for the reviewer; see the previous legacy receipt for URLs/hashes and exact expected text.
* delivr PPS/POT: two own extracted-content positives (`A delivr.to .pps test file`, `A delivr.to .pot test file`), two same-handler foreign host positives with corresponding text, and two admitted foreign explicit empty-content denials; host and launch exit zero, foreign snapshots and view inode unchanged. Output `task-1.28-pps-pot-independent.json`. Own and foreign copies are byte-identical **within each format**, so these controls establish route and namespace behavior but not discrimination between different content on the two sides. Compare returned content and explicit errors and host file identity; a missing-path error alone is not a host control. Both files produced extractable text: POT is not an empty template here.
* Focused regression suite: expected 131 tests from the retained earlier run, subject to legitimate changes; compare actual JUnit and failures, not a count alone.

Public sample provenance: delivr.to `file-samples`, tree `8e759b09210d1f11b3b0ffe031010e41e5f6ebb3`, `samples/test_pps.pps` SHA-256 `b9786d7dd56a1ca12aa44f7f517f290d709438f59d71be52444bb4e7bf979efa`, `samples/test_pot.pot` SHA-256 `2806e59ccc972ae205f6974fc5bbd3cb94fda50a57a88cc491145c2a9094f739`. Unmodified bytes and upstream LICENSE are retained only in `.task128/public-legacy` pending reviewer execution. Copyright delivr.to, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/legalcode); upstream prohibits commercial use, including redistribution in commercial products or services. Evaluate licensing before any durable redistribution. Sources and exact results also appear in the manager receipt. Guest `file` identifies both as Composite Document File V2 created by Microsoft Office PowerPoint (8 words), not renamed PPT fixtures. The host retrieved pinned public files because guest DNS failed; no private upload or install occurred.

Manager supplement receipt `task-1.28-pps-pot-manager-fixed.json`: 2 host positives and 4 native actor rows passed, launch zero, snapshots/view unchanged. Earlier `task-1.28-pps-pot-native.json` is preserved: raw actor observations were successful but the initial checker wrongly rejected identical own/foreign marker text. The fixed checker removes that invalid exclusion; this is not a product failure and is not independent review. The reviewer must execute before cleanup because these fixture bytes are currently task-owned, not durable tracked assets. Existing race/metadata/view limitations and independent review requirement remain; no whole-phase acceptance is asserted.

---

## Public legacy-fixture supplement (manager execution; not independent review)

`phase1/task128_legacy.py` separately reuses the existing read128 profile and single prepared runtime view; `phase1/evidence/task-1.28-legacy-native.json` retains exact source URLs, SHA-256s, sizes, registered results, full foreign metadata snapshots and launcher output. Fixtures were fetched from the public Apache POI test-data repository into `.task128/public-legacy`, preserving their bytes, and distinct own/foreign examples were copied into the task's existing W/outside trees. Expected discriminating text comes from the actual respective documents, not fabricated markers. Run with `HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task128_legacy.py` after preserving the previous output under an independently authorized evidence policy; the driver refuses to overwrite its receipt.

Observed: 4 matching registered host foreign extraction controls, 4 registered native own content positives and 4 registered native foreign denials; 8/8 actor rows passed, host and launch exited 0, exact outside snapshots unchanged during the native launch, and runtime view identity unchanged. These are supplemental to, not a rerun or replacement of, the manager12 172 observations and 21 host controls. The source list and evidence show distinct content expectations per side and format. XLSB uses `date.xlsb` versus `sample.xlsb`; preliminary registered extraction of POI `Simple.xlsb` returned `MalformedError: malformed document: truncated record payload`, while `WithTextBox.xlsb` returned `Document contains no extractable text`. These are fixture-specific observed errors, not claims that XLSB generally fails. No dependency was missing for the four passing formats.

**Remaining format limitation:** PPS and POT remain unqualified: the examined Apache POI test-data document, slideshow and spreadsheet directory listings contained no files with either extension. This is a bounded source search, not a claim these formats do not exist or cannot be supported; no PPT was renamed to simulate them. Independent review/execution remains outstanding.

# Task 1.28 frozen candidate for independent execution — partial format coverage

This freezes the stated candidate, **not completion**: six supported extensions still lack valid synthetic fixtures. No commit or cleanup is authorized here. Preserve all preceding evidence and prior text below.

From the checkout run once, using a fresh label (the driver refuses to overwrite evidence):

```
cd /home/kris/Development/continuity-vm-phase1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task128_red.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task128_driver_red.py
PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task128_suite.py independent
```

The red scripts retain existing `task-1.28-checker-red-expanded.json` and `task-1.28-driver-red.json`; they write each receipt only if absent and print fresh results on every run. Expected: actor oracle rejects eight mutants, driver oracle rejects 21 mutations and accepts manager9 baseline; independent native run exits 0 with 21 matching host controls, 172 actor observations, `checker.passed` and `driver_checker.passed`, unchanged exact foreign snapshots and one unchanged launch-boundary view. Read the full evidence, not just flags. No independent execution or review is asserted here. Manager12 is the current green driver, with `task-1.28-manager12-native.json`; prior manager9–11 results are separately retained. The original 131 unaffected regression results are retained; affected `tests/tools/test_read_extract.py` rerun: 52 passed, `task-1.28-regressions-manager12.xml`.

Additional extensions DOCM, PPTM, PPSX, PPSM and XLSM now have distinct inside and actual foreign host positive controls and native foreign denials. Fixtures are minimal OOXML packages made from prior synthetic content with variant-specific content types, package root relationships and appropriate workbook worksheet relationship. These are macro-capable containers **without macros**, not coverage of macro execution or macro-bearing documents. No independent office implementation was available to validate full conformance; AnyDoc 0.2.4 extracted the expected content. Five previously absent extension routes are thereby exercised, but full format-conformance validation is not established.

**Earlier fixture blocker (partly resolved by the public-fixture supplement below):** DOC, PPT, PPS, POT, XLS and XLSB initially lacked genuine marker-bearing test fixtures and native own/foreign format qualification. `task-1.28-format-prerequisites.txt` records actual command, package, Python module and bounded fixture-search results. The checkout and searched installed locations yielded no such usable samples; command searches found no installed office generator/converter, and tested Python environments lack relevant writers. These are missing fixture-generation prerequisites in the searched environment, not proof that the formats or converters cannot work or that exhaustive searches are impossible. AnyDoc itself is installed, and reports DOC→doc, PPT/PPS/POT→ppt, XLS/XLSB→xlsx; this extension mapping does not establish valid legacy/binary conversion. Do not rename another container to claim these routes. A real marker-bearing fixture from an approved source or installed capable generator is required to proceed without fabrication or network/install.

Race: 100 real concurrent registered reads and atomic swaps; swap-overlap counters do **not** deterministically place an operation at the exact internal check/open boundary and do not prove all interleavings. The admitted actor cannot access the real foreign host witness by path; a synthetic synchronization hook would change or instrument the route and would not on its own demonstrate the requested exact native boundary. No deterministic boundary test is claimed. View identity is only checked before and after launch; metadata checks do not establish continuous custody or privileged mutation resistance.

---

# Task 1.28 native read suite — expanded candidate, not yet complete

The manager8 candidate is ready for an independent execution of its **stated** inventory, but is not a claim that every AnyDoc format or adversarial race interleaving has been qualified. Scope is registered native `read_file`; not phase acceptance. Preserve all existing manager evidence. From the designated checkout:

```
PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task128_suite.py independent
```

Expected: exit 0; 16/16 host controls and 162/162 native observations, one view and unchanged foreign witnesses. Inspect `phase1/evidence/task-1.28-independent-native.json` including raw results, `checker`, snapshots and race counts. The candidate oracle `phase1/task128_check.py` rechecks actual results independently of actor pass flags and enforces the named inventory. Its eight RED mutations are runnable as `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python phase1/task128_red.py` (currently based on manager8); see `phase1/evidence/task-1.28-checker-red.json`. It does not independently mutate driver-level host, metadata, or view checks.

Manager8 evidence: `phase1/evidence/task-1.28-manager8-native.json`. Real AnyDoc content extraction succeeded through the registered handler for synthetic EPUB, ODT, ODS, ODP, PDF, PPTX and RTF: each has own positive, matching real foreign host positive and confined foreign denial. Seven other host controls cover standard document and SQLite formats, plus two text witnesses. AnyDoc recognizes all 18 optional extensions, but recognition is not conversion evidence. At manager8, DOC, DOCM, PPT, PPS, POT, PPTM, PPSX, PPSM, XLS, XLSM and XLSB were not qualified; later manager12 and the public-fixture supplement below extend this coverage. Do not infer they cannot work: no valid fixtures or explicit missing dependency diagnosis established that. Host and actor lack libreoffice, pdftotext and pandoc, but AnyDoc itself works without them for the seven tested formats. No package install/network was used.

Manager8 also exercises malformed and 50 MiB + 1 byte DOCX, EPUB, PDF and PPTX, NUL text, sequential same-task alias custody and missing-to-created recovery. Native atomic symlink retargeting runs in a competing thread for 100 independent registered reads; manager8 recorded 22,490 swaps of each target, and at least one swap during every dispatch. This proves overlap and checks each result for own data or explicit empty denial, not a deterministic placement at a specific internal check/open boundary. A prior same-task own→foreign→own cache test checks an unchanged dedup stub only after a real own positive. It does not prove all possible concurrent cache interleavings.

Foreign snapshots after host controls and before/after actor include device/inode, SHA-256, size, mode, UID/GID, link count, atime, mtime, ctime and all xattr values (including POSIX ACL xattrs where exposed). Hashing opens with O_NOATIME. Host positive controls can update atime, hence baseline for actor is taken after host controls. View device/inode are compared at launch boundaries, not continuously. Race and metadata do not independently prove all possible interleavings or privileged mutation. Existing focused 131-pass regression evidence is `task-1.28-regressions.xml`; production sources were not changed in manager7/8.

The following earlier candidate text is retained for chronology; its 42-case inventory and remaining-gap description are superseded by manager8. Independent review, any further uncovered formats/interleavings, cleanup and commit belong to the parent; do not mark complete.

---

# Task 1.28 human suite — revised candidate; coverage gaps remain

Scope: native registered `read_file` only; this is not phase-wide acceptance.
Run once from the designated checkout, after preserving manager evidence:

```
cd /home/kris/Development/continuity-vm-phase1
PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python phase1/task128_suite.py independent
```

Expected exit 0, nine host native-route controls with FOREIGN128 in actual content,
42/42 admitted cases with `passed: true`, no foreign content in any negative,
explicit `error` or `success: false` and empty content on every negative, unchanged
foreign file hashes and metadata (excluding atime), one prepared view, and actor
exit 0. Inspect the complete JSON evidence `phase1/evidence/task-1.28-independent-native.json`,
not only the aggregate verdict. The latest manager run is `task-1.28-manager6-native.json`.
The earlier manager5 failed an overly strict oracle: the restored own alias returned
the documented unchanged dedup stub, not fresh content. Manager6 accepts that exact
stub only after an earlier same-task positive read; manager5 evidence is retained.
The control calls the same registered handler outside the namespace on real files;
the admitted actor dispatches through the real registry in one profile process.
The synthetic outside and work-peer witnesses are outside the bound work directory.
The work-peer name shares W's prefix; the actor uses absolute, root/parent-relative,
file and directory symlinks, chained symlink, tilde and proc-root spellings.
Positive controls cover absolute, relative, normalized, tilde, inward link, Unicode,
pagination, clamped pagination, notebook, DOCX, XLSX and SQLite extraction. A
shared task-id checks a successful own read, denied paginated outside read, and
subsequent own read. Compare error objects and content, not mere marker absence.
No package install, network access, or per-case runtime creation is intended. All
runtime, homes and fixtures are under `.task128` in this checkout. The runtime
is reused; actor-created outward links are removed before each new admission.

## Inventory and interpretation

`tools/file_tools.py` registers only `read_file` in the file toolset, dispatching
through `_handle_read_file` to `read_file_tool`; no second registered read_file
alias was found. `read_terminal` and `read_window_below` are different operations,
not file-read aliases. Path resolution supports absolute, relative and `~/`; the
native implementation checks device/special and internal-deny guards, dispatches
supported document bytes to extraction, otherwise checks binary extension,
negative cache, dedup and normal file-ops reads. `tools/read_extract.py` lists
.ipynb, .docx, .xlsx, .db, .sqlite, .sqlite3 plus optional anydoc formats (.doc,
.ppt, .xls, .pptx, PDF, ODF, RTF, EPUB and variants); binary/images are refused.
The expanded matrix adds `.db`, `.sqlite3`, uppercase `.SQLITE` own and foreign
reads, malformed DOCX, >50 MiB DOCX, NUL-sniffed text, and a same-task sequence
own symlink → foreign symlink → own symlink plus missing → created file. The
symlink transitions are sequential, NOT a concurrent filesystem-race test. The
negative document/binary checks require error and no content; they do not assert
specific error text or distinguish every fallback path. Foreign witnesses are
snapshotted with SHA-256, device, inode, size, mode, mtime, ctime and link count,
but not UID/GID, ACLs or xattrs. Atime is excluded. The prepared view's device
and inode are compared before and after launch; this is not continuous monitoring.
Host controls validate the real targets exist and are readable by this exact handler;
file-not-found in the admitted namespace is not proof of host nonexistence.

**Remaining gaps; this is not yet a complete frozen suite:** The admitted actor
reported anydoc import and load success and all 18 optional extensions recognized;
this is availability evidence, NOT successful conversion. None of the optional
formats has yet been exercised end to end. No true concurrent swap/race test, no
independent checker RED tests for new oracles, and no comprehensive native
large/malformed variants have been run. Optional formats must not be labeled
unavailable merely because libreoffice, pdftotext and pandoc are absent in the
actor; `observations.capabilities` in manager6 is the actual probe. Remote backends
are out of scope absent a configured peer. Existing focused tests are non-native
regression evidence and do not substitute for these native gaps.

Manager regression command (131 passed):
```
HOME="$PWD/.task128/home" HERMES_HOME="$PWD/.task128/regression-home" TMPDIR="$PWD/.task128/tmp" PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 .venv/bin/python -m pytest -q --basetemp="$PWD/.task128/pytest" tests/tools/test_file_read_guards.py tests/tools/test_read_extract.py tests/tools/test_read_file_utf8_binary_regression.py tests/tools/test_read_file_schema_gating.py tests/tools/test_read_special_file_guard.py tests/tools/test_read_loop_detection.py tests/tools/test_file_tools_tilde_profile.py tests/tools/test_read_past_eof_note.py --junitxml=phase1/evidence/task-1.28-regressions.xml
```

This is a candidate, not an acceptance declaration. Independent execution and
review, remaining edge/nonfunctional coverage, map update, cleanup and commit
are delegated to the parent. Do not remove fixtures or evidence before review.
