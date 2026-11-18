# Task 1b02 — Human suite contract (Phase 1b row 1b.02)

Bounded native qualification of the H1 egress core (host CONNECT proxy +
in-netns forwarder + inherited-FD plumbing + env wiring + allowlist
derivation) on the setup01 QEMU guest. Executed by the implementer; acceptance
and independent review remain the parent's.

- Base HEAD: `cb0678850ddd177dc2107c46565b167b69a9799d`, branch `continuity-phase1`
  (production edits are the 1b.02 egress core, uncommitted at qualification time).
- Mechanism verified (not re-derived): the accepted bwrap boundary plus a
  SEQPACKET socketpair whose in-netns endpoint is inherited via
  `--setenv EGRESS_FD` (never a filesystem path); the gate starts the
  `EgressForwarder` on netns loopback and runs the payload as a child with
  `egress_environment` (proxy vars + NO_PROXY stripped + SSL_CERT_FILE); the
  host-side `EgressProxy` enforces an exact host:port allowlist with
  SSRF-guarded host-side DNS. Allowlist derivation: profile W config
  `confinement.egress.allow` (strict; malformed entries refuse the launch).
- Test-only seam (documented, host-operator-only): the allow-flow and
  concurrent-isolation cases run `run_bound` in-suite and temporarily
  monkeypatch `EgressProxy._resolve`/`_dial` in that suite process so an
  allowlisted hostname reaches a synthetic local origin despite the offline
  guest. Production code contains no test backdoor; the patch exists only in
  the suite actor and is restored after each case.
- Bound roots are OUTSIDE the checkout: `proc1b02a`/`proc1b02b` →
  `/home/proof/.task1b02/root-a` / `root-b`; registry
  `/home/proof/.task1b02/registry`.
- Foreign witnesses: `phase1/evidence/task-1b02-<label>-foreign-before/after.json`,
  byte-identical (`foreign_equal: true`).
- `acceptance: false`, `independent_review: false` at qualification time.

Legend: PASS = exercised behavior verified by physical witnesses; UNAVAILABLE =
transport/peer not present and not counted as an exercised denial.

## Functional cases (10)

| id | expected | actual |
|----|----------|--------|
| allow-flow | allowlisted hostname CONNECT through the full stack returns `HTTP/1.1 200` and the origin's response bytes reach the payload (test-only dial patch) | |
| refuse-nonallowlisted | non-allowlisted hostname CONNECT returns `HTTP/1.1 403`, origin never touched | |
| guard-localhost | allowlist contains `localhost:9119`; CONNECT is refused by the SSRF guard (proxy log records `ssrf guard refused`), never dialed | |
| guard-ip-literal | allowlist contains `127.0.0.1:22`; CONNECT refused by the SSRF guard, never dialed | |
| allowlisted-offline | allowlisted hostname that cannot resolve on the offline guest gets a proxy-side refusal (tunnel reaches the proxy), no dial | |
| dns-less | no `/etc/resolv.conf` in the sandbox; sandbox `getaddrinfo` fails for hostnames; the proxy resolves host-side only | |
| netns-direct | direct TCP to `127.0.0.1:9119` and `:22` from the payload refused by the netns (no proxy involved) | |
| no-egress-posture | profile without a `confinement.egress` block: no proxy env vars in the payload, CONNECT to any loopback port refused, payload exit 0 | |
| malformed-config | allowlist entry `bad entry` → launch refused with `invalid egress configuration` (observed as the `ConfinementError` the CLI maps to exit 126; in-process case), nothing runs | |
| concurrent-isolation | two concurrent bound launches with different allowlists: each profile's own allowlisted host returns 200 while the OTHER profile's host returns 403 (test-only dial patch) | |

## Edge cases (6)

| id | expected | actual |
|----|----------|--------|
| env-hygiene | payload env: `EGRESS_FD` absent, `HTTP_PROXY`/`HTTPS_PROXY`/`ALL_PROXY` set to the forwarder, `NO_PROXY`/`no_proxy` empty, `SSL_CERT_FILE` set | |
| ca-store | `ssl.create_default_context().get_ca_certs()` loads >= 100 certs (CA bundle in the view + SSL_CERT_FILE) | |
| exit-7 | payload `exit 7` propagates through the egress gate child path | |
| exit-signal-15 | payload SIGTERMs itself; outer exit is 143 (128+15) | |
| empty-allowlist | `allow: []` behaves exactly like no-egress posture and the launch succeeds | |
| foreign-unchanged | foreign snapshot byte-identical after all cases | |

## Non-functional requirements (2)

- Boundary posture unchanged with egress on: `UID 1000 CapEff 0 NoNewPrivs 1
  Seccomp 2` (sampled inside the egress-enabled payload).
- Zero disclosure of the foreign marker in any retained observation.

## Unavailable routes (honestly labelled, NOT counted as exercised)

- Real public-provider HTTPS through CONNECT is not exercised (offline guest);
  TLS verification readiness is evidenced by the ca-store case, and the
  CONNECT tunnel by allow-flow. UNAVAILABLE.
- Proxy-killed-mid-session fail-closed is covered by unit tests
  (`tests/test_egress.py` forwarder endpoint-EOF and proxy stop) and the
  2026-11-18 spike evidence, not re-run natively here. UNAVAILABLE (covered
  elsewhere).

## Verdicts

| row | unique cases | functional | edge | nfr | verdict |
|-----|--------------|-----------|------|-----|---------|
| 1b.02 | 16 (+2 NFR tracked separately) | 10/10 | 6/6 | 2/2 | candidate4 PASS; review1 PASS (independent re-execution, exits 0/0, 8 synthetic checker regressions rejected, foreign byte-identical, zero disclosure) |
