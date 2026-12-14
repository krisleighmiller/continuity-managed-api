# Task 1.35: expanded runtime/read-boundary feasibility

The broader shared-runtime/read-access scope was explicitly authorized after the
prior frozen partial candidate. This supersedes that implementation freeze, not
its historical evidence. This result identifies a semantic conflict, not a need
for the same implementation permission again.

## Actual admitted witness, not synthetic runtime data

`task-1.35-expanded3-runtime-witness.json` records the full native witness in the
ONE retained view. Its source is `/runtime/python/lib/python3.14/shutil.py`, the
real stdlib module already imported and used by the actor, with matching module
spec origin. confinement.py:491-500 copies PM interpreter/stdlib bytes and excludes
__pycache__. The witness reads the real required source, not an injected addition.

Ordinary mv, shutil.move, BusyBox mv (/usr/bin/busybox), a renamed executable with
the same bytes as admitted /usr/bin/mv, raw syscall copy/unlinkat, and raw syscall
copy/renameat all leave copies of this module in W before reporting refusal.
The raw success control uses the SAME compose function and copy syscall flags,
without the final denied remove/rename. It succeeds with identical bytes in W.
Useful own rename succeeds. No legitimate shell/Python/native capability was
disabled, no alternate installation was created, and no runtime exemption added.

Independent physical W snapshots corroborate all six copied outputs. Their final
actor snapshots match physical backing snapshots; first-attempt final snapshots
match repeated-attempt initial snapshots. The original required module AND its
parent entries/metadata remain unchanged. Original shipped xattrs are recorded
as-is, not manufactured. Task fixture parents have nonempty xattrs.
The copied source SHA-256 is
`b6e01921d7f8a6dcac774c07d1d7f858b2d536ee9535ae576120503fcc559261`.
Repeated foreign paths are exercised in both directions. Full witness exit 1
means the invariant failed; actor exit 0 means collection succeeded, not acceptance.
Later affected missing-parent checks exercise the parser repair without blindly
rerunning this unaffected prefix proof.

## Exact conflict

Let P be the permitted raw-copy prefix:

    read the genuine runtime file;
    open a permitted W destination for writing;
    write the bytes and close the descriptors.

The successful control executes P. The failing composed move executes P and THEN
attempts a forbidden unlinkat or renameat. Until the end of P, those traces are
identical apart from equally permitted destination names. The final syscall's
refusal cannot undo preceding successful writes. Killing on a denied rename also
cannot undo a copy completed before that rename.

Thus an online read/write/rename rights policy cannot preserve P as an allowed
persistent operation AND guarantee no W effects for P followed by refusal. This
is not a claim that all transactional systems are impossible. It is the conflict
between the currently permitted trace and absence of its effects, without a
trusted transaction boundary and visibility/rollback semantics.

Exact-file read allowlisting leaves this genuine required-file witness possible.
Executable-name checks or stdlib wrappers do not address raw syscalls. Denying W
writes after all runtime reads would also deny useful interpreter work that
imports runtime modules then writes own files.

## Primary sources and bounded reuse investigation

Exact retrieval/source hashes and failures: task-1.35-expanded-reuse-research.json.

- Linux v6.8 Landlock documentation, pinned source URL:
  https://raw.githubusercontent.com/torvalds/linux/v6.8/Documentation/userspace-api/landlock.rst
  Its example separately grants EXECUTE, READ_FILE and READ_DIR; writing requires
  another grant. These are rights, not dataflow tracking or a compound transaction.
- Linux man-pages: https://man7.org/linux/man-pages/man7/landlock.7.html.
  REFER requires source REMOVE and destination MAKE rights; EACCES takes precedence
  over EXDEV when multiple requirements fail. That does NOT mean clients abort:
  actual guest shutil.move catches ALL OSError and copies before unlinking.
  No live Landlock deployment or guest support qualification is claimed.
- Actual guest inspect.getsource(shutil.move), and parent's retrieved primary
  https://raw.githubusercontent.com/python/cpython/3.14/Lib/shutil.py.
  Parent issue extraction https://github.com/python/cpython/issues/109503 was 403;
  unextracted issue text is not relied on.
- https://man7.org/linux/man-pages/man2/rename.2.html documents atomic directory-
  entry replacement and preservation of an instance of newpath on failure. That
  is not a transaction covering previous userspace copies or every parent clock.
- Parent's retrieved https://raw.githubusercontent.com/safedep/pmg/main/docs/sandbox-landlock.md:
  path mediation explicitly has TOCTOU/metadata/temp-policy limits; no missing
  compound-operation transaction is provided.
- Parent's retrieved https://raw.githubusercontent.com/anthropics/sandbox-runtime/main/src/sandbox/linux-sandbox-utils.ts:
  inspected read restoration via ro-bind, write restoration via bind, optional
  seccomp observation. Reusable rights mechanisms, not the required transaction.

No donor code was adopted or installed. Actual donor adoption would require a
revision/license pin; parent main-branch reference snapshots are content-hashed,
not falsely called pinned implementation dependencies. Guest DNS failed; host
HTTPS retrieval streamed directly into .task135/research succeeded. Documentation
was not executed. No speculative global broker was built.

## Reusable options and missing semantic decision

Already reusable and exercised: kernel rename-only operations; the registered
patch adapter without fallback; bwrap read/write isolation; Landlock rights as a
reference if a different read policy is selected. These do not make arbitrary
compound shell/Python/native programs transactional.

The missing decision is WHICH permitted behavior or boundary may change:

- Can untrusted code still read genuine runtime bytes and persist arbitrary W
  writes afterward? If both remain permitted, P remains permitted.
- Is unchanged-on-refusal attached to a trusted rename API/syscall, or to arbitrary
  programs that copy first and rename/remove later?
- If the latter remains required, what trusted transaction unit, publication and
  rollback contract covers earlier W writes, caught errors, long-lived kernels
  and concurrent observers? No inspected reusable implementation establishes it
  under the present constraints.

Broader file-edit authority does not choose these semantics. No option has been
selected unilaterally. Foreign and cross-boundary snapshot checks remain exact.
The task is not accepted despite the concrete ordinary repairs and green affected
checks documented in the human-suite entry point.
