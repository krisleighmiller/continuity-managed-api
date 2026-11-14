# Batch source and coverage inventory, before execution
Base: aae2225936cf776da6999bd8ebc9d1f2a31383e4, continuity-phase1.
Only rows1.36,1.37,1.38,1.39. NOT phase acceptance. Parent owns independent review, cleanup and commit.

Inspected native consumers:
- tools/file_tools.py registered read_file/write_file/patch/search_files handlers; read guards, document branch, negative cache, dedup, _record_successful_read, preflight, overwrite baseline, V4A header rewrites.
- tools/file_tools_paths.py _resolve_path_for_task and _resolve_entry_for_task: namespace-local path resolution and final-entry semantics.
- tools/file_operations.py ShellFileOperations read/native read/raw/bytes, atomic write, replace, V4A, move, delete; search delegated to SearchMixin.
- tools/file_operations_search.py content rg/grep, filename find/rg, host native walk and search root admission, mixed root errors.
- hermes_cli/confinement.py _validate_tree, bind_profile/open_binding, _state_directory, _copy_profile_state, _system_state, run_bound and create_bound_profile. Namespace read-only runtime is public, not the physical host parent.
- phase1/task135_{prepare,common,actor,suite,final,admission_regression,runtime_witness,option1_probe}.py and task134_actor.py; task132_actor_expanded.py; task133_human_kernel_actor.py. Reuse no-atime physical snapshots and single-view native dispatch patterns; do not rerun accepted task135 campaigns.
- tests/test_profile_confinement.py original unsafe-tree, internal hardlinks/relaunch, pinned-directory and state-copy tests. tests/hermes_cli/test_confinement_admission_fds.py already accepted15: preserve existing receipts if no production change.

Public reuse inspected for this batch:
https://raw.githubusercontent.com/containers/bubblewrap/main/tests/test-run.sh fetched in full. Applicable pattern: HOST physical readback after namespace operation; actual symlink targets, successful accessible controls, bind-fd and oldroot/newroot absence tests. No code copied. This does not supply Hermes consumer or deterministic operation seams.
https://github.com/torvalds/linux/blob/e8239105/tools/testing/selftests/landlock/fs_test.c is a parent-retrieved lead only; NOT claimed full inspection.

Row1.36: generated inventory in task136139-inventory.json enumerates actual route/operation IDs before native execution. Absolute physical outside, parent relative, repeated/deep traversal, normalized traversal, same-prefix physical sibling, inside parent navigation, useful aliases, recovery. V4A .. headers intentionally denied, not a navigation defect; normal terminal/Python navigation remains useful. Root .. clamps to public isolated /, not physical hostparent.
Row1.37: separate generated inventory: outward absolute/relative aliases, chains, alias plus .., dangling/cyclic parent links; own absolute/relative alias positives. Following aliases denied. Final-entry unlink/rename deliberately separate: own symlink operations are valid, not target following. Read/write/create/overwrite/append/truncate, source and destination rename, delete and directory operations mapped only to supported actual interfaces.
Row1.38: reject contaminated tree during registration and relaunch, including pre-existing alias under nested parents, while own-only multiple links actually read/write/append/truncate/patch/delete/rename and survive relaunch. Admission rejection is NOT runtime denial after fixture removal. No dynamic outside-host hardlink insertion/mount campaign.
Row1.39: actual native operation seams schedule component substitution at before-check, after-check-before-open and after-open; original object bytes/inodes or explicit error, never outside or alternate own success. Direct open descriptors and parent dirfds supplement actual registered read/write/patch/search consumers. Admission FD and state-copy destination pin reuse original actual assertions; test seam is synchronous trusted scheduling, not mocked denial. No claim of all possible kernel instruction interleavings.

Host-side helpers: file resolution, stat/metadata/version/hash tracking, write preflight and extraction all execute INSIDE admitted actor process in this native architecture, thus use the same namespace; tests include direct calls and registered dispatch. Host admission reads trusted registration and mountinfo intentionally, not model paths. Profile-copy source is trusted operator template outside W, not actor-controlled file input; destination nofollow FD walk and identity recheck apply. Root/profile hash invariants unchanged. Public runtime contents are not private fixture payloads; namespace-hidden physical fixtures have real HOST controls, not a prefix-only security claim.

Applicable operation non-Cartesian reductions: registered read has no append/truncate/rename API; native write has no list/delete API; patch supplies update/add/delete/move and replace; search has content+filename enumeration, no mutation. Direct Python, shell and inherited child helpers supply other operations. Document extraction formats not a separate permission model; extension-specific format parsing campaign was not added. No network/provider/MCP peer calls or model delegation. Mixed patch/search routes, cache/repeat, persistent terminal and code child lifecycle get explicit supplemental cases. Synthetic oracle checks remain distinct, not native case totals.

Foreign witness: bytes, device/inode, uid/gid, mode, nlink, size, atime/mtime/ctime, xattrs and directory entries, using O_NOATIME descriptors. Ordinary DAC errors require a matching working HOST control and are not counted as confinement passes. No fixtures under real /var/tmp or /tmp. All new paths are under .task136139, phase1 source and bounded phase1/evidence/task-1.36-1.39-* artifacts.

## Demonstrated production gaps and minimum adaptation

Actual race1 observations on baseline production found native temp cleanup
re-resolving a replaced ambient parent, and a shell unresolved-symlink branch
reporting success after replacing the substituted own entry rather than writing
the original target. The repairs extend existing native atomic writing, not the
confinement framework: Linux confined writes pin their original parent with
O_PATH, use dir_fd for staging/stat/publication/cleanup, and diagnose changed final
entries; the kernel namespace remains authority after that diagnostic check.
Shell staging explicitly fails if neither readlink nor realpath can resolve a
link, rather than silently overwriting the link. Existing useful links and normal
create/overwrite/mode behavior remain covered. This is not a general inode CAS.

The separate permission RED/repair preserves write+execute-only directory use.
No admission/runtime launcher/patch parser security architecture changed.
Task135 unchanged 21-case admission resource results are reused from
 task-1.35-independent-admission2.log/.exit and
 task-1.35-independent-option1-2-addendum.json, not habitually rerun.

Search discovery inspected /usr/bin, /usr/local/bin, .venv/bin and the guest's
existing Hermes tool stores, with no usable rg found. Exact discovery is retained
in task-1.36-1.39-search-engine-discovery.json. The document/engine stage records
actual executed search command traces and descriptor/thread cleanup. Any rg lane
not present in the one admitted view is inapplicable, not a fabricated pass; no
package/binary was installed. All extraction formats acquire bytes through
_read_extracted_document -> read_file_bytes before byte-only parsing. A real
notebook proves that branch; format-specific parser acceptance is not asserted.

Trust/seam details, exact current guest entrypoints, historical fixture errors
and candidate-only status are frozen in phase1/task136139-human-suite.md.

Final continuation also distinguishes the original failed atime capture from the
strict210-observation metadata/event witness (zero native-interval foreign events,
all metadata equal). The original1850 atime-only changes are retained with no
unproven attribution. Corrected stat checks require actual original inode; they
are not omitted. The full fresh independent matrix retains its strict snapshot
comparison. Read task136139-human-suite.md's final continuation section and the
candidate summary's eight actual stage-receipt sets before interpreting verdicts.
