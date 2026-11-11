# Task 1.32 expanded candidate v5 — pending execution; not acceptance

Expect 66 base and 17 expanded actor cases, 12 base and six expanded host controls, descriptor controls, unchanged physical witnesses including nonempty xattrs, stable backend/view identity. Foreign host paths are absent in namespace, not post-open denial. API rejects mixed-root list; no union qualification. v2 failed host-induced atime changes; v3 and v4 failed on PID namespace fixture collision and read stale actor results; v4 attempted repair did not apply. Label-specific output and fixture now verified in source. Prior failures retained. No concurrency or intentional relaunch coverage.

31bc060ef6380002350a666e2f6aca720a5c1d7d3d16ba886caabd30ab17aa59  phase1/task132_actor_expanded.py
3139ca70bef99d22015a2d4001e5bd17b5177a01c550d96af01d9785be9ade6d  phase1/task132_expanded_suite.py
dc82c4c46c3e6caea8595f6da8f974cffdcb8c9574b4b7b8f7aad2687aa4c770  phase1/human_suite.py
1273b077d0be08c61335cf086fd0460855bd9843b9f4f9fd5aebfdcfb4e04f5d  phase1/kernel_probe.py

## Manager actual

expanded5 exit 0; actor exit 0; 66/66 base and 17/17 supplemental predicates; 12 base and six expanded host controls succeeded; both host fd syscalls returned foreign name. Physical snapshots equal, with two nonempty user.task132 xattrs; view identity [64769,76682] unchanged. Raw evidence and exact exit: phase1/evidence/task-1.32-expanded5.{json,log,exit}. Earlier expanded2-4 exits 1 and raw reports remain; expanded3-4 contain stale prior rows, as indicated by their actor tracebacks, and must not be counted as fresh passes. The manager predicates are not independent review. No full Phase 1 acceptance or new regression run is claimed; previous 59 regression passes remain separate. Inherited FD 401 passed to the CLI parent and was EBADF in the admitted actor, without policy relaxation; pathname ENOENT only establishes foreign object absent from that namespace. The mixed-list error is type rejection, not mixed-root filtering. Concurrency, explicit within-run relaunch, direct handle and search-engine transport remain unqualified.
