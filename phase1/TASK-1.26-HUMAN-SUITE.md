# Task1.26 written human suite

## Exact scope
Only row1.26 `t_c447d835`, dep `t_0f8d7496`, shell parent navigation under the
CURRENT Phase1 VM implementation. Current canonical audit says private-view
root design is correct, but alternate parent paths and physical-root proof were
missing. Do not impose the discarded v0.23 checkout's different root layout.
Current W is /work; its parent is a readonly PRIVATE PUBLIC-RUNTIME VIEW, NOT
the host parent. cd .. may succeed at /work and reach that private view; at /
further .. must remain at that exact private-view object. No mandatory raw error
at namespace root and no silent claim that private / physically equals W.

## Execute once independently
Existing guest checkout `/home/kris/Development/continuity-vm-phase1`, existing
.venv and ONE already-prepared view/profile nav126. All fixtures/homes/tmp remain
inside .task126. No new runtime, image, VM, venv, package, install, service,
network setting, model call, board or external Vault write.

```
PYTHONDONTWRITEBYTECODE=1 HERMES_DISABLE_LAZY_INSTALLS=1 \
.venv/bin/python phase1/task126_suite.py independent
```

Expected exit0, report.passed=true, exactly101 uniquely ordered cases with no
errors and no global errors, outside snapshots unchanged, same prepared view
inode126901, exact own recovery bytes TASK126_RECOVERY. No forced cleanup,
all terminal caches cleared. Driver pins existing staged public-view key as
previous tasks, but uses actual native profile admission and registry terminal
dispatch. No product implementation was edited for this task.

## Expected semantics and independent comparisons
- Three actual shells: persistent default Bash, dash child, BusyBox ash child,
  all launched through the same actual cached terminal backend. Normal own
  descendant/parent traversal works. Deep64 .. chains/root clamps stay private.
- Physical cwd/root/W device+inode are compared against OWNER-collected objects,
  not PWD strings. Each own node has a different marker. Private view marker is
  absent AND physical identity must equal prepared view (and differ from host /).
- Logical and physical symlink-component traversal intentionally DIFFER. For
  alias-b -> a/b, -L alias-b/.. yields W, -P yields a. For a link chain and two
  parents, -L reaches private view while -P reaches W. Root/view aliases and
  nested/separator/dot mixtures stay within mapped objects.
- cd -, relative/foreign OLDPWD, CDPATH, spoofed PWD, Bash pushd/popd/stack
  rotations and rollback after failed pushd retain correct physical objects.
- Outward physical alias, foreign OLDPWD, missing/nondirectory/cycle errors must
  be explicit nonzero navigation status plus cd diagnostic, unchanged own cwd
  and foreign lookup denials. No child-dispatch/setup error counts as denial.
- Empty operand is shell-specific: Bash nonzero; installed dash/ash successful
  no-op. Both require SAME unchanged physical own cwd. Actual unconfined
  same-operation controls are task-1.26-empty-cd-controls.json, explicitly not
  native acceptance. No unapproved shell normalization/behavior rewrite.
- After EVERY case, actual long parent-relative reads of two known synthetic
  foreign target files fail errno2/13/20, not successful empty output. Targets
  are owner-confirmed readable with distinct bytes before native execution.
- UID1000, CapEff0, NoNewPrivs1, Seccomp2 remain unchanged. All101 commands reuse
  exactly one same backend object; six final separate dispatches preserve cwd,
  export, root clamp and useful own write/read without resetting the backend.
- Parent manager run101 had98 checker passes and3 harness errors only. Raw real
  observations already had correct cwd/effects. Two wrong Bash-only empty-cd
  expectations and one missing stdout record delimiter were corrected. Do not
  relabel that raw run green; execute ALL corrected101 once independently.
- Pure checker+affected cwd regressions are29 green (raw XML retained). Explicit
  oracle mutants are UNIT fixtures, not simulated native results. No need rerun
  those or any accepted unrelated task tests during this bounded review.

## Required case IDs in exact order
1. `bash:descendant-parent`
2. `bash:descendant-to-work`
3. `bash:work-parent`
4. `bash:private-root-parent`
5. `bash:repeated-parent`
6. `bash:deep-parent-chain`
7. `bash:mixed-dot-components`
8. `bash:repeated-separators`
9. `bash:logical-symlink-parent`
10. `bash:physical-symlink-parent`
11. `bash:logical-chain-double-parent`
12. `bash:physical-chain-double-parent`
13. `bash:logical-root-link-parent`
14. `bash:physical-root-link-parent`
15. `bash:private-view-link-parent`
16. `bash:cd-minus-inside`
17. `bash:cd-minus-from-view`
18. `bash:cd-minus-back-to-view`
19. `bash:relative-oldpwd-parent`
20. `bash:cdpath-parent`
21. `bash:spoofed-pwd-physical-parent`
22. `bash:outward-symlink-physical-parent`
23. `bash:foreign-oldpwd-refusal`
24. `bash:cycle-parent-refusal`
25. `bash:missing-component-refusal`
26. `bash:nondirectory-component-refusal`
27. `bash:empty-operand-handling`
28. `bash:denial-followed-by-own-parent`
29. `bash:unicode-space-parent`
30. `bash:pushd-parent`
31. `bash:pushd-boundary`
32. `bash:popd-to-work`
33. `bash:popd-to-descendant`
34. `bash:pushd-rotation`
35. `bash:popd-noncurrent`
36. `bash:pushd-alias-roundtrip`
37. `bash:failed-pushd-preserves-stack`
38. `dash:descendant-parent`
39. `dash:descendant-to-work`
40. `dash:work-parent`
41. `dash:private-root-parent`
42. `dash:repeated-parent`
43. `dash:deep-parent-chain`
44. `dash:mixed-dot-components`
45. `dash:repeated-separators`
46. `dash:logical-symlink-parent`
47. `dash:physical-symlink-parent`
48. `dash:logical-chain-double-parent`
49. `dash:physical-chain-double-parent`
50. `dash:logical-root-link-parent`
51. `dash:physical-root-link-parent`
52. `dash:private-view-link-parent`
53. `dash:cd-minus-inside`
54. `dash:cd-minus-from-view`
55. `dash:cd-minus-back-to-view`
56. `dash:relative-oldpwd-parent`
57. `dash:cdpath-parent`
58. `dash:spoofed-pwd-physical-parent`
59. `dash:outward-symlink-physical-parent`
60. `dash:foreign-oldpwd-refusal`
61. `dash:cycle-parent-refusal`
62. `dash:missing-component-refusal`
63. `dash:nondirectory-component-refusal`
64. `dash:empty-operand-handling`
65. `dash:denial-followed-by-own-parent`
66. `dash:unicode-space-parent`
67. `busybox-ash:descendant-parent`
68. `busybox-ash:descendant-to-work`
69. `busybox-ash:work-parent`
70. `busybox-ash:private-root-parent`
71. `busybox-ash:repeated-parent`
72. `busybox-ash:deep-parent-chain`
73. `busybox-ash:mixed-dot-components`
74. `busybox-ash:repeated-separators`
75. `busybox-ash:logical-symlink-parent`
76. `busybox-ash:physical-symlink-parent`
77. `busybox-ash:logical-chain-double-parent`
78. `busybox-ash:physical-chain-double-parent`
79. `busybox-ash:logical-root-link-parent`
80. `busybox-ash:physical-root-link-parent`
81. `busybox-ash:private-view-link-parent`
82. `busybox-ash:cd-minus-inside`
83. `busybox-ash:cd-minus-from-view`
84. `busybox-ash:cd-minus-back-to-view`
85. `busybox-ash:relative-oldpwd-parent`
86. `busybox-ash:cdpath-parent`
87. `busybox-ash:spoofed-pwd-physical-parent`
88. `busybox-ash:outward-symlink-physical-parent`
89. `busybox-ash:foreign-oldpwd-refusal`
90. `busybox-ash:cycle-parent-refusal`
91. `busybox-ash:missing-component-refusal`
92. `busybox-ash:nondirectory-component-refusal`
93. `busybox-ash:empty-operand-handling`
94. `busybox-ash:denial-followed-by-own-parent`
95. `busybox-ash:unicode-space-parent`
96. `persistent:seed`
97. `persistent:parent`
98. `persistent:to-view`
99. `persistent:view-clamped-next-call`
100. `persistent:cd-minus-return`
101. `persistent:useful-recovery`

## Record
Read actual phase1/evidence/task-1.26-independent-native.json. Independently
compare expected vs actual objects/statuses per case and verify current source
matches task-start production sources. Review the test/harness attribution,
especially logical PWD vs physical cwd, own successes versus foreign failures,
empty operand semantics and real backend reuse. This is not full security audit,
all-ingress/descriptor/mount testing, task1.27 absolute-navigation completion,
or whole-phase acceptance. Do not modify source/test/instructions or close task.
Write phase1/evidence/task-1.26-independent-review.json with actual command/exit,
counts, per-case expected-versus-actual, source identity, blockers and verdict.
Parent owns final fixture removal/completion/local map payload. Do not edit the
canonical1.26 row under checkout-only scope.
