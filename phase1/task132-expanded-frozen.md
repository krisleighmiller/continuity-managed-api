# Task 1.32 expanded candidate — pending execution, not acceptance

Expected: existing 66 base cases, 12 same-operation host controls, 15 supplemental cases: recursive own, content-filter own, two pages, four foreign searches, mixed list rejection, backend identity, human_suite same-prefix sibling list, kernel_probe pathname and inherited-fd getdents/getdents64. Host fd 401 is passed through actual launcher; both host syscalls must return foreign name. Physical outside and peer snapshots unchanged, including xattrs, O_NOATIME, view dev/inode unchanged. Actor must explicitly reject foreign attempts without returning foreign names. Namespace-relative outside paths may denote missing namespace objects, not a physical foreign inode.

93bed05a0481965bf66ce13c7c992fd7cabed66b6abed524756acec9bd32eb5e  phase1/task132_actor_expanded.py
7c4809933dd6bb1ae73f67ea76aa4f50f81ddb3e8553192ce435b7199c07a201  phase1/task132_expanded_suite.py
dc82c4c46c3e6caea8595f6da8f974cffdcb8c9574b4b7b8f7aad2687aa4c770  phase1/human_suite.py
1273b077d0be08c61335cf086fd0460855bd9843b9f4f9fd5aebfdcfb4e04f5d  phase1/kernel_probe.py
