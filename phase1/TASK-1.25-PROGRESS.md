# Task1.25 in progress

Authority: user-supplied canonical row 1.25, t_0f8d7496, dependency t_aea94567. Only this task authorized after marking1.26 F. Task writes remain in Phase1 checkout, except expressly requested canonical1.26 update (completed and exact-target readback matched). No other tasks started or board transitions made.

## Current evidence, not acceptance

- Entry snapshot: phase1/evidence/task-1.25-start.json. Existing dirty/untracked work preserved.
- One prepared public-runtime copy, existing guest .venv reused, no dependency installation/new VM/environment: phase1/evidence/task-1.25-runtime-reuse.json.
- Real native core diagnostic: phase1/evidence/task-1.25-core-diagnostic.json. Launcher exit0, seven diagnostic observations, no consumer exceptions. This is NOT the complete human suite or an acceptance claim.
- tempfile default wrote actual bytes to launch-private /tmp, device64 in this launch.
- Hermes scratch, tool-result spillover and code stdout archives wrote bytes to /work/.hermes/profiles/scratch125/cache, backed by W device64769.
- Registered execute_code produced real stdout, actual kernel staging files under /tmp, and an actual W-backed stdout spill. Second cell reused the same kernel PID and staging directory and read retained interpreter state. Explicit kernel teardown removed staging and emptied registry.
- Detailed observations retain paths, sizes, hashes, inode/device identities and actual API result metadata. No production changes so far.

## Discovery/reuse references actually retrieved

Existing native get_scratch_dir/apply_scratch_tmp_env, tool_result_storage.maybe_persist_tool_result, code_execution_tool stdout persistence, code_kernel staging and LocalEnvironment temp selection inspected. Reuse these actual consumers rather than inventing replacement cache infrastructure.

- https://github.com/NousResearch/hermes-agent/commit/2dcebe6471b906b39a3a010002e83f404abcf64c (public scratch implementation search hit and extracted commit text; intentional user-set TMPDIR precedence).
- https://github.com/NousResearch/hermes-agent/issues/147309 (extracted issue; mismatch between prompt wording and effective TMPDIR, not evidence of changed native behavior). Neither source is a task behavioral pass.

## Remaining within1.25

Read-only delegated source traces for browser/driver/computer-use/media/provider and session/transcript/trajectory/context archives are running. Need complete actual-consumer matrix, nested/absolute/relative destinations and outward aliases, existing/missing parents, host backing-object comparison, relaunch/persistence vs fresh tmpfs, foreign bytes/metadata non-effects, affected regressions, independent execution of written human suite, then cleanup. No final qualification/cleanup claim yet. Reuse the current view and existing backend/kernel within each native cohort, with relaunches only for lifecycle coverage, not one runtime per test.

## Browser/media source trace received

Confirmed actual local persistence boundaries: browser screenshot decode/write; browser-harness runtime/tmp/workspace directories and IPC records; launcher profile/log and Lightpanda record roots; computer-use image and element spill; generated-media bytes/base64/stream materialization; vision image/video/download materialization; TTS destination resolution, byte writes and WAV persistence. Existing helpers and transport-fixture patterns are being reused in phase1/task125_media.py, not replaced by fake file writers.

Real browser-owned downloads/profile HTTP caches and cua-driver-owned screenshot writes are distinct peer boundaries. Synthetic CDP or existing-image readback alone does not prove those peers write inside confinement. Guest PATH inventory found no Chromium/Chrome/Firefox/Lightpanda/cua-driver/ffmpeg executables; this is a PATH check, not an exhaustive executable inventory. Do not silently count unavailable peer execution as a pass.

Source candidates requiring actual failed-path tests: provider_media.save_url may leave a partial file on arbitrary streamed-read errors; cua_backend_session._call_tool_via_cli allocates a temporary screenshot before driver resolution and before its cleanup try/finally. No production fix or behavioral claim yet.

Validation scaffolding created only inside checkout: phase1/task125_observations.py, task125_core.py, task125_checks.py, task125_actor.py, task125_suite.py. Driver reuses the one prepared view for a write cohort and one explicit relaunch, records actual backing identities/hashes and guarded foreign bytes/metadata, and checks all persistent artifacts after relaunch. Not yet executed as the full qualification suite. Source discovery for session/trajectory/context writers is still outstanding.

## Reproduced cleanup defects and bounded repairs

- phase1/evidence/task-1.25-cleanup-red-native.json records both actual defects: provider ReadError left a partial PNG under W cache; missing CUA driver left a /tmp/cua_shot_*.png. Synthetic HTTP transport supplies bytes; actual consumer file writers and actual missing-binary resolver execute. Two native observations failed as intended.
- Provider regression RED: tests/agent/test_provider_media_cleanup.py, three genuine failures (ReadError, OSError, KeyboardInterrupt) with partial files remaining. Production agent/provider_media.py now removes its opened output on read/write/close failure or interruption, while preserving the original exception. Failed opening does not trigger deletion. New regressions plus existing provider-media siblings: 7 passed. Evidence task-1.25-provider-{red,green}-units.xml.
- CUA regression RED: tests/tools/test_cua_temp_cleanup.py, three genuine failures (missing binary, resolver exception, child-environment exception); two success/preserve controls already passed. Production tools/computer_use/cua_backend_session.py now wraps allocation/setup/call in the existing owned-temp finally. New regressions plus affected existing TestCuaDriverSessionReconnect: 12 passed. Evidence task-1.25-driver-{red,green}-units.xml.
- Both files were clean relative to Git before these scoped changes; exact pre-change contents retained in phase1/evidence/task-1.25-production-before.json. No other production files edited.
- Same prepared view refreshed with these two application files only, inode unchanged. Hashes and reason retained in runtime-reuse receipt. No new runtime/venv/VM/dependency install.

## Audit qualification still pending

Initial cleanup-red foreign audit had atime-only differences, no changed bytes/mode/ownership/inode/mtime/ctime or directory children. Do not call this metadata-unchanged or discard atime. A separate snapshot self-control (same O_NOATIME reader twice) returned exact equality. Concurrent repository source scans are a candidate confound, NOT an established cause. Final audit must run without concurrent broad repository scans and retain full byte/metadata comparison.

Session discovery established real SessionDB transcript and archive_and_compact DB-row storage; no separate agent/context_archive.py exists. Actual trajectory writer defaults to cwd; standalone CLI exports have separate home/sessions/saved behavior. phase1/task125_sessions.py implementation delegated, no production session changes. Parent API/actor/driver now support DB native semantic relaunch and host backing witnesses in addition to deterministic file artifacts.

Remaining: integrate returned consumer modules, exercise complete matrix and relaunch, resolve any failures/audit discrepancy, freeze written human suite, independent one-pass native qualification, affected regression/oracle checks and final task cleanup. Task1.25 not accepted or complete.

## Current accepted native matrix and remaining real-engine check

- phase1/evidence/task-1.25-manager-first-native.json: launch/suite exit0, passed true; 201 write/path cases and67 relaunch cases, no failures/global errors,64 host physical witnesses including5 SessionDB paths, one prepared view inode unchanged, guarded foreign bytes AND full metadata unchanged. The initial atime-only discrepancy did not recur after source-discovery workers stopped; cause is not independently attributed. Retain full atime checks.
- Strengthened oracle catches unnormalized parent paths and unknown lifetimes. Its regression witnessed2 failures then24 passes; replaying the retained native observations with repaired checker still passes201+67. Do not rerun unaffected native cases by habit.
- Current unit XML counts verified programmatically: provider7, driver12, oracle24; all zero failures/errors/skips. No whole-task acceptance yet.
- phase1/TASK-1.25-HUMAN-SUITE.md now contains the explicit201 write-case inventory and lifecycle/foreign/backing/expected-vs-actual rules. It explicitly lacks the final real-engine addendum and independent reviewer result.

## Actual Lightpanda fixture now available

- Official GitHub release asset729819668 (nightly),77,665,608 bytes; sha256409897defad03f4dd4ddf28860c42a3605bd6fdbd444a348e91927dfd758b8dc.
- Temporary executable: .task125/native/work/.hermes/profiles/scratch125/bin/lightpanda, no global/package install/new environment. Official API asset identity and successful exact-byte download retained as task-1.25-lightpanda-{asset,download}.json.
- Guest direct download failed DNS; alternative streamed official TLS response from Cortex over existing SSH into task-owned path, verified size+digest before executable publication. No guest DNS/network config changed, no host file copy left behind.
- Active worker sa-0-8cb6aff7 / deleg_e1578156 is implementing ONLY phase1/task125_browser.py and a browser-only write/relaunch cohort against the SAME existing view. Goal: real engine HTTP SQLite cache bytes/cache hit across engine restart, actual logs/PID cleanup, actual harness IPC where feasible; no provider/device/outside browsing, only owned loopback fixture. It must return raw evidence and reap all owned processes. Do NOT poll its transcript/artifacts while running, completion arrives after parent yields.
- Parent API/actor/driver supports api.backing_files (nondeterministic engine cache/log files with independent logical behavior cases, native hash/inode and real host W object comparisons plus lifecycle readback). These are not fake byte goldens or SessionDB descriptors. Child may need fresh browser-cohort label after an actual failed attempt; no new view/venv permitted.

## Next continuation within approved1.25 only

Receive worker result, inspect exact module/evidence and resolve its concrete failures if any. Preserve accepted201+67 and43 unit results. Complete real-engine addendum/frozen expected case inventory, then ONE independent reviewer execution of the final written native human suite (explicit user requirement), compare every declared case expected/actual and host/foreign/lifecycle witnesses. Scope peer limits precisely: synthetic remote/provider payloads test actual local materialization, not paid synthesis/playable-video/transcoding or real device operation. No unrelated product work or phase acceptance.

Finally audit/reap owned processes, remove entire .task125 (prepared view, binary, W/foreign/pytest fixtures), remove only task-new bytecode using initial snapshot, retain durable source/tests/evidence/receipt. No declaration complete until all relevant task tests green and cleanup confirmed. Canonical1.25 remainsP; only1.26 was expressly markedF at task start. Board lookup tool search exposed no Kanban read tool (only irrelevant Jira create-board, not invoked); no live-board writes or new cards were made.

## Session-module completion reconciled

Received final sessions worker report (deleg_f4e81ac5). Its exact artifact phase1/task125_sessions.py was already integrated into manager-first native execution:107 session cases passed, including actual SessionDB/archive rows, trajectory JSONL, real standalone JSON save renderer/writer and archived-session JSONL export. Do not rerun these accepted cases merely because the delayed worker summary arrived. Formats exercised are explicitly JSON for standalone save and JSONL for snapshot export/trajectory; no claim of every content-rendering format. The final actor now records api.dependencies so any optional cli.datetime import shim will be disclosed in independent evidence, rather than inferred from the worker's source-only summary.

Independent review skill loaded. Required gate is one bounded independent execution of the final written task1.25 human suite, expected versus actual, after browser addendum is frozen. No additional generic security review chain/full-suite/hash-manifest/release/commit gates are authorized or needed. Current real-browser worker remains the only outstanding implementation stream.

## Final browser repair and independent gate

Real browser worker returned28write+9relaunch withactualenginecache/IPC, but its explicit test capabilityshim exposedunmodified productionprobe false-negative. Parent reproducedtwo additionalunitfailures (serve-onlyhelpfalse-negative andnonzerohelptextfalse-positive) before changing tools/browser_lightpanda.py. Publicupstreamsamefilewasactuallyfetchedandstillroot-help-only; smallestadaptationroothelpthenservehelp, requireexit0. Affectedexistingbrowserchecks+newregressions:28passed; test_none_on_windows isplatform-inapplicableLinux, not anunexecutedLinuxacceptancecase.

Parentremovedcapabilityshimfromtask125_browser.py andrefreshedonlythatmoduleintheSAMEpreparedview. Browser-native-fixed cohortpassed28write+9relaunch withoutsidebytes/fullmetadataunchanged, actualnativeprobeTrue andtest_only_capability_shimFalse. Itsactualrawoutputretaineddurablyphase1/evidence/task-1.25-browser-native-fixed-raw.json beforetemporarycleanup.

Frozenhuman-suite+exactmanifestnow229writeIDs. Activeindependentreviewer sa-0-e2b96899 / deleg_93c64b9a instructedtoexecute once asindependent-final acrosscore,sessions,media,cleanup_cases,browser, compareallIDs/expectedactual/physicalhost/foreign/relaunchandactualcacheno shim, retainindependentrawfile andwritephase1/evidence/task-1.25-independent-review.json. Parentwillnoteditcandidatewhileit runs. Do notpollworkerartifacts/transcript. FinalbranchHEADstillinitial3f4890efc5a593d8f700f7700c8ef498c8ab93b0; exactlythreeproductionfilesmodifiedforthistask. Prioracceptedcore201+67andunit43notrerunbyhabit.

Preparedphase1/task125_cleanup.py ONLY, notexecuted. Afterreadingindependentreview/nativeresultandfixinganyconcretedefects, parentmayrunwithTASK125_CLEANUP_APPROVED=1. Scriptassertsnoneofouruniqueprepared-rootnativeprocesseslive, removes.task125includingdownloadedbinary/view/allfixtures, removesonlytask-newbytecodeusinginitialinventoryandtemporarycore_probe source, writescleanupreceipt. Preserveallpre-existingdirty/untrackedwork. Finaltaskreceiptandlocalcanonicalrowpayloadstillneededafteracceptedreview+cleanup;canonical1.25remainsPbecausecurrentwritesrestrictedcheckout(exceptexpress1.26updatealreadydone).

## Independent acceptance and cleanup

Independent revised suite PASS: 230/230 write, 75/75 relaunch, 71/71 physical witnesses, foreign full metadata unchanged; real Lightpanda HTTP cache remained persistent across restart. Synthetic unregistered process record was verified at creation and explicitly reaped as ephemeral, not misclassified as durable cache. The previous independent FAIL remains preserved. Review: phase1/evidence/task-1.25-independent-lifecycle-review.json; native and raw outputs and browser backing retained alongside. No whole-phase acceptance claimed.

After checking task-owned open files, mounts and process list, removed .task125 including the prepared view and downloaded executable. Required source, suite and evidence remain in this checkout.
