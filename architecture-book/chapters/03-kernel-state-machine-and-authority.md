# Chapter 03: Kernel State Machine, Runs, Holds, and Authority

> **What This Chapter Covers**
>
> - **Pure core and I/O shell:** Section 03.1 splits `no_std` `Pure core` crates from `I/O shell` drivers and servers.
> - **Journal-folded runs:** Section 03.2 explains how each `Lauf` (capability run) folds append-only journal chains.
> - **Gate and Holds:** Sections 03.3 and 03.4 detail `RiskClass 0`–`3`, `Vier-Augen` (four-eyes rule), live Hold v3 `WebAuthn` (`N65a`), `edge.rs` channel walls, and cohort coalescing (`N65b`).
> - **Clocks and outage modes:** Section 03.5 covers `SecurityClock` and `BusinessClock` isolation (`N61`), `Mode A`/`C` (`N29`), and incident exit (`N65d`).
> - **Authority, Store-2, and reloads:** Sections 03.6 through 03.8 explain the 4-bucket authority engine (`A5-v2`, `A1-Admin`) and durable Store-2 `AuthEpoch`. They also cover live N21 routes, journaled `e_krl`, and `ArcSwap` reloads.

---

## 03.1 Kernel Architecture and Strict Crate Separation

The `nexus_v2` kernel is a universal, deterministic Rust engine with zero enterprise names, domain workflows, or AI SDKs. It loads signed `RFC 8785` (canonical JSON spec) canonical JSON declarations and writes every transition to PostgreSQL 18 (`PG18`).

`crates/build-rules` and `kernel/budget.txt` enforce exact line counts and dependencies across two purity layers (`Pure core`, kernel pure crates, and `I/O shell`, kernel I/O crates):

| Crate | Role | Lines | Responsibility |
|---|---|---:|---|
| `kernel-core` | `Pure core` (`no_std`) | 39,099 | Canonical JSON, `CEL`, `DtNode`, 4-bucket authority, `authorize`, `Gate`, `step`, `Hold`, `SCITT`. |
| `kernel-load` | `Pure core` (`no_std`) | 18,728 | Declaration checks, `CEL` parser, `PG18` row SQL, `SMT` encoder. |
| `kernel-shell` | `I/O shell` | 40,908 | Nine port traits, drivers, Holds, Store-2 `AuthEpoch`, `e_krl`, `EpochSealer`, `ArcSwap`, checkpoints. |
| `kernel-node` | `I/O shell` | 29,518 | 64-route Client API (TLS 1.3 HTTP/1), `S3KmsAuthorityStore`, and outbound HTTP/2 `mTLS`. |
| `kernel-keys` | `I/O shell` | 2,621 | `Cell` (kernel cell) keys, Ed25519 checks, delegations, `WebAuthn` library, ML-DSA-44 framing. |
| `kernel-worker` | `I/O shell` | 954 | Child `wasmtime` (`50.0.1`) sandbox for zero-import `wasm-core/1` modules. |

`Pure core` (`kernel-core`, `kernel-load`) declares `#![cfg_attr(not(test), no_std)]` (so it is `no_std` outside tests) and compiles for `wasm32v1-none` with zero files, sockets, clocks, or threads. Every crate forbids `unsafe` and bans `unwrap`, `expect`, and `panic!` outside tests.

`I/O shell` runs I/O through nine port traits (`Journal`, `Blobs`, `Signer`, `Clock`, `Decider`, `Effects`, `Advisor`, `Estimator`, and `Facts` for read-only external fact lookups at `ports.rs:523`). Every driver invokes `Pure core` functions for every decision.

Stateless `kernel-node` (kernel HTTP server) replicas share `PG18` and serve 64 OpenAPI 3.1 routes (`POST /v1/<call>`, `GET /v1/events/stream`, `/healthz`, `/readyz`, `/v1/sim/clock`) over TLS 1.3 HTTP/1. For outbound `Bestand` (enterprise store) reads, effects, and advisor calls, `kernel-node` dials HTTP/2 (`h2`) over `SPIFFE` (workload identity spec) `mTLS` (mutual TLS) 1.3 with `TCP_NODELAY`.

**Rejected alternatives:**

- **Temporal and DBOS:** Decision `O2` rejects workflow servers because teams cannot prove replay determinism on a `no_std` step function.
- **Kubernetes CRDs:** Kubernetes state pulls over 300,000 lines of client crates. `budget.txt` bans Kubernetes crates and projects read-only views.
- **In-process foreign code:** Untrusted code in `kernel-node` risks memory faults and leaks. `kernel-worker` isolates `wasm-core/1` (Wasm capability carrier) with zero extra descriptors.

---

## 03.2 The Run (`Lauf`) State Machine and Durable Execution

A `Lauf` keeps zero mutable state rows as truth. `kernel-core::run::step` folds the chain from position `1` to head. `pending` outputs the next `Effect` list.

`POST /v1/begin` or `POST /v1/inbound` appends `lauf.begonnen` with `stream.begonnen` on the `Stream` (team workspace) chain. That record pins capability version, declaration digest, step version (`1`), `Task` (accounting unit) ID (Invariant 1), and `(rule_epoch, rule_epoch_root)`.

Each run crosses seven phases:

1. **Begin (`begonnen`):** `lauf.begonnen` queues `decide` with event `started`.
2. **Decide (`entschieden`):** The driver runs `dispatch/1` (table carrier) or `wasm-core/1` and appends `aufruf.entschieden`.
3. **Inline (`read`, `read-all`, `evaluate`):** The driver checks authority, runs `Effects` or `Regelwerk` (normative rule set) tables, and calls `decide`.
4. **Wait (`wartet`):** `ask`, `wait-until`, `use`, and `agent-step` append wait records and pause.
5. **Effect (`beabsichtigt`):** `act` checks authority, opens a consent `Hold` (approval pause), signs `gate.entschieden`, and appends `wirkung.beabsichtigt`.
6. **Hold or pause (`gehalten`, `pausiert`):** `aufruf.abgewiesen`, `unklar`, or key conflicts halt runs until human action.
7. **End (`beendet`):** `done` appends `lauf.beendet`. `stop` writes `lauf.gestoppt`, or `stopp.verlangt` while attempts settle.

![Durable Lauf lifecycle, Gate passage, and Hold pauses](../assets/fig-04-kernel-run-hold-lifecycle.svg)

*Figure 04: Durable `Lauf` Lifecycle, Gate Passage, and Hold Pauses.*

Figure 04 groups the seven run phases into five visual stage nodes from `Begin` through `End / Stop`. Each arrow marks one record that commits under compare-and-swap on `UNIQUE (chain, chain_seq)`. After a crash, another replica folds the chain and resumes from `pending`.

Four rules guard concurrency and effects:

- **Attempt records (`X4`):** The driver writes `wirkung.versucht` at `head + 1` with a nonce and deadline before calling an adapter. Only the winner calls out. On crash, `timer.gefeuert` triggers `reconcile` (`Effects::lookup`). Idempotent bindings (`natural-key`, `key-header`) retry within `failure.retry.max`. Non-idempotent bindings record `unklar` and open a `Hold`.
- **Inbox (`O34`):** `POST /v1/deliver` appends `ereignis.zugestellt`. `step` queues up to `128` events and consumes the oldest match on wait entry.
- **Bernstein `batch` (`decide/v2`):** Batch states group `use`, `read`, `read-all`, and `evaluate` (`<= 256` total, `<= 64` inline). `link` certifies Bernstein-safe stages (`RAW`, `WAR`, `WAW`). The driver re-verifies inline reads at `buendel.erledigt` (`O1`).
- **Audited `fork` (`lauf.abgezweigt`):** Operators fork stopped or held runs outside open passages (`<= 16` deep) behind consent and `RiskClass 2` `Gate` (change gate).

`kernel-worker` runs `wasm-core/1` on `wasmtime` (`50.0.1`, `runtime`, `cranelift`) with canonical NaNs, zero imports, and four exports (`memory`, `alloc`, `describe`, `decide`). Kernel defaults cap calls at `16` pages, `100,000` fuel, and `250 ms`. `nexus-enterprise/workers/carriers.yaml` overrides those caps to `64` pages, `20,000,000` fuel, and `1,000 ms` (proposal; Chapter 05).

---

## 03.3 Risk Classes 0–3, the Gate, and Four-Eyes Separation of Duties

The `Gate` (`kernel-core/src/gate.rs`) grades every external effect, `use` start, release, merge, authority edit, mode switch, and fork. No AI model enters the `Gate` or classifier (Invariant 5).

`kernel_core::gate::classify` maps touched objects to `RiskClass` `0`–`3`:

- **`RiskClass 0`:** Low-impact, read-adjacent, or bounded reversible changes.
- **`RiskClass 1`:** Operational actions with verified compensation inside an undo window.
- **`RiskClass 2`:** Significant actions such as releases, forks, and unreviewed external writes.
- **`RiskClass 3`:** Constitutional changes such as kernel updates or foreign `Gate` keys.

`classify` takes the maximum class and clamps values above `3` to `3`. Unknown or empty object lists default fail-closed to `RiskClass 2` (`F3`).

`gate` runs pure `CEL` (rule expression language) rules over `klasse`, `art`, `aenderung`, and `evidenz` (signed fact blocks). Errors, absent required rules (`F4`), or absent blocks yield `Outcome::Verletzt` (`F1`, `F2`). `Gate` returns `Offen` only with zero `Verletzt` rules. `kernel-shell` signs `gate.entschieden` or `aenderung.entschieden` through `Signer` (stand-in or AWS KMS `ECC_NIST_EDWARDS25519`) and checks `KeyList`.

`Vier-Augen` (four-eyes rule) blocks one person from starting and approving sensitive actions:

1. **Consent (`O5`):** Every `act` and `use` opens a consent `Hold`. Only reviewed `RiskClass 0`–`1` paths use standing release consent (`O21`–`O24`).
2. **Starters and forkers:** Under `four_eyes`, `kernel-core::hold` denies starters, parent `use` starters, and forkers.
3. **Subjects and answerers:** Untargeted Holds exclude `subject_ref` and substitutes (`through`). Duty `Vier-Augen` (`N12a`) also excludes prior run answerers.
4. **Keyring checks:** `authorized` compares digests in constant time (`digest_eq`) and refuses unknown `v2:<kid>` exclusions (`Refusal::Denied`).

---

## 03.4 Holds: Legacy v1/v2, WebAuthn v3 (`N65a`), and Cohort Coalescing (`N65b`)

A `Hold` pauses work until an authorized human submits one canonical answer. The kernel opens `hold.eroeffnet` and commits `frage.beantwortet` atomically across the Hold and run chains. The first valid answer wins compare-and-swap. Later callers receive `hold-answered` or `Repeat`.

### Legacy Hold v1/v2 and Person Targeting (`N11c`)

Decision `GO-5` keeps Hold v1/v2 byte-identical. `N11c` adds `SubjectPolicy` to `answer_for` for `target_subject` and `subject_ref` bans with rotatable `hmac-sha256:v2:<kid>:<hex>` keys and read-only `v1` checks. Explicit `target_subject` admits only that verified human in a declared role. That rule prevents deadlocks while `Vier-Augen` `answerers` bans hold. `POST /v1/holds` hides targeted Holds from others.

### Live Hold v3 `WebAuthn` (`N65a`), Mode 2d Enrollment, and First-Party Channel Wall

Unsigned clicks risk CSRF, stale tabs, and silent payload swaps. `N65a` (`OD-NS-04`, `#370`) exposes live Hold v3 `WebAuthn` (hardware browser auth) routes in `kernel-node` (`hold.rs:282–802`). `kernel-core/src/hold.rs:393, 496` and `kernel-keys/src/webauthn.rs` back those routes.

- **First-party channel wall (`edge.rs:51, 56, 108`):** `kernel-node` checks `nexus_channel == "first-party"`, omitted or `"first-party"` `client_trust_tier`, and zero RFC 8693 `act` claims. That wall guards Hold answers, `/v1/activate`, `/v1/staging*`, `/v1/webauthn-*`, `/v1/krl-update`, and `/v1/gate` (`authority`/`pin`). Non-first-party MCP, agent, or OBO tokens fail closed with `403`.
- **Six live HTTP routes and `UV=true`:** `POST /v1/hold-v3-{open,inspect,challenge,answer}` and `/v1/webauthn-{register,revoke}` enforce unconditional `require_uv = true` (`hold.rs:400, 550`). They issue namespaced `v3:{id}` IDs and direct-from-kernel `WYSIWYS` (exact-view signing) canonical `delta` blobs.
- **Run-bound consent and real-person four-eyes:** Consent Holds bind `reason` and canonical `expected_content_digest` (`kernel-node/src/hold.rs:168, 354`, Fix #2). Four-eyes Hold v3 checks require real `person: Some(_)` bindings (`Fix #3`) so anonymous accounts never bypass self-approval blocks.
- **Mode 2d enrollment (`hold.rs:652`):** `POST /v1/webauthn-register` requires new-key `pop` proof-of-possession and `allow_synced_passkeys` backup checks. It requires unit-scoped two-human Mode 2d `credential-enroll` quorum (`onboarding-quorum`, `existing-key-cosigner`, `tier0-recovery`) bound to `cell_origin`.
- **Journaled keys and dynamic linking:** `register_webauthn_credential` writes Ed25519 (COSE `-8`) or ES256/P-256 (COSE `-7`) keys to `webauthn/{factory}/{cred_hex}` with owner HMAC digests. `answer_v3` blocks revoked keys, checks monotonic `sign_count`, and commits `webauthn.verwendet` V1 with `frage.beantwortet` V4.
- **Closed dispositions and revision bumps:** Callers pick one of six `HoldDisposition` values (`CONFIRM_WITNESS`, `CORRECT_AND_REPROVE`, `SPLIT_SINGLE_HOLD`, `OVERFLOW_REDRAFT`, `LEGAL_HOLD_QUARANTINE`, `REJECT_TERMINAL`). `bump_revision` writes `hold.revision.erhoeht` V1 with a fresh `nonce`, and `project_operational` emits UTC date-only pseudonyms for `BetrVG § 87 Abs. 1 Nr. 6`.

### Cohort Coalescing (`N65b`) and Re-Ratification (`N65f`)

A single rule defect can open 10,000 Holds and flood reviewers. `N65b` (`OD-NS-12`, opt-in in `Pure core` and `I/O shell`) stops Hold storms:

1. **Coalescing:** When a new defect matches an open `defect_digest`, `open_cohort_hold` appends `hold.kohorte.erweitert` with `total_count`. One Hold covers 10,000 defects with one counterexample blob.
2. **Capacity fence:** `queue_snapshot` counts active non-expired v3 and cohort Holds. `open_cohort_hold` enforces `QueueCapacity` (`max_open_per_factory`, `max_open_per_role`) on `hold.warteschlange`.
3. **Deferral:** Full queues return `DeferredQueueFull`. A duplicate request on a decided `(cohort_id, defect_digest)` returns `AlreadyDecided`.

`N65f` adds four-eyes key re-ratification for Hold v3 inside `I/O shell` when backdated `revokedAfter` invalidates a decision key. The verifier checks an isolated `Kind::Epoch` renewal head on `SecurityClock` (wall-clock security timer).

---

## 03.5 Dual-Clock Isolation (`N61`) and Mode A/C Containment (`N29`, `N65d`)

Deadline tests need future calendar dates, yet an OS clock shift breaks TLS, `OIDC` (identity protocol) tokens, and key windows. Feature `N61` splits time in `kernel-node`:

- **`SecurityClock`:** `SecurityClock` always reads real `SystemClock` for JWT `exp`/`nbf`, `SPIFFE` SVIDs, cursor and receipt TTLs, AWS credentials, key windows, epoch freshness, and `Mode C` exits.
- **`BusinessClock` (legal-day clock):** `BusinessClock` reads `SystemClock` by default. `BusinessClock` activates `SimClock` (virtual test clock, `kern.sim_clock`) strictly when `NEXUS_CLOCK_MODE=sim` and attested `installation_typ` equals `"bau"` or `"exp"`.

`installation_typ` defaults to `"prod"`. If an operator sets `NEXUS_CLOCK_MODE=sim` on `"prod"`, `kernel-node` blocks startup and `kernel-node check`. Inactive nodes return HTTP `404` on `/v1/sim/clock`. Active sim nodes admit only a fixed non-stream `SPIFFE` SVID with `sim-clock`. Advances lock `kern_sim_clock`, drain drives behind a quiescence barrier, step each `day_boundary(d)`, and drain timers in `(due, chain)` order.

### Mode A/C Containment and Incident Exit (`N29`, `N65d`)

A `Factory` (workspace group) runs in `Mode A` (human-in-loop AI), `Mode B` (bounded autonomous AI), or `Mode C` (AI-free deterministic mode). `Mode C` holds structurally (Invariant 8): `Advisor` and `Estimator` stay optional, `agent-step` declares a fallback, and `H0` runs model-free.

`kernel-core::mode::effective` folds `chains.mode` (`modus.gesetzt`, `modus.ausgefallen`), and outages or corrupt chains fold to `CLOSED` (`Mode C`). Replicas share one durable latch on `modus-fehler/<digest>` (`modus.fehler` with `mode_seq` and nonce). When failures reach the bound (`3` failures in `90 s`, proposal), `kernel-shell` appends `modus.ausgefallen` V2 with `SecurityClock` time. Any chain tamper locks `Mode C` until operators rotate `chains.mode`.

Feature `N65d` gates every `Mode C` exit on `POST /v1/set-mode`:

1. **Signed evidence:** Callers attach a signed `Kind::FactBlock` named `incident_resolution`.
2. **Operator role:** The key's `ownerRole` matches `latch.operator_roles`. Empty lists fail closed.
3. **Episode binding:** The block sets `resolved: true`, current `episode` (`mode_chain_seq`), `operator`, and unused `incident_id`.
4. **Freshness:** `resolved_at` satisfies `entered_at <= resolved_at <= security_now` within `latch.max_resolution_age_ms`.
5. **Audited refusal:** Failed checks write closed `aenderung.entschieden` and return `403 mode-incident-resolution-required`.

---

## 03.6 Org-Derived Authority, 4-Bucket Taxonomy, and Durable Store-2 `AuthEpoch`

Nexus rejects ad-hoc permission checks, stale JWT claims, and unsealed database views. `kernel-core::authority::compute` derives the authority relation as a pure total function that stops at `MAX_WORK = 65,536` steps.

### Chains, `start`/`use` Edges, and Per-Step `authorize` (`Auth-A1`–`Auth-A10`)

Declarations list direct `Plain`, `Start`, `Answer`, and administrative rows beside `Edge` (`use`) and `Accept` rules. `compute` builds direct and chained rows under six rules:

- **Acyclicity (`Auth-A1`, `A1-Admin`):** Capability cycles, `OrgUnit` parent cycles, and administrative delegation cycles fail closed (`org.rs:1098`, `Relation.lean:1415`).
- **Limits and class (`Auth-A2`, `O27`):** Budget limits narrow along `use` chains and `o27_limit_meet` (`org.rs:1959`) across same-currency bounds. Risk classes take the supremum.
- **No amplification (`Auth-A3`):** Chained calls never widen direct rights without an escalation finding.
- **Duty separation (`Auth-A4`):** No account holds conflicting start and answer roles across separated decisions.
- **Grant monotonicity (`Auth-A5`, `A5-v2`):** `A5` stays untouched for non-admin changes, including exact non-unit `row_rule` coverage (`#371`). `A5-v2` gates org-derived admin grants (`Relation.lean:1560–1735`).
- **Reachability and windows (`Auth-A8`, `Auth-A10`, `O27`):** `compute` emits rows only for reachable states. Coalesced standing renewals (`#365`) preserve temporary windows, and expired memberships grant zero rows.

One state visit sets authorization scope (`O25`). Before each `read`, `read-all`, `act`, `use`, or `agent-step`, the driver calls `kernel_core::authorize::authorize` (`Auth-A9`). That call checks state, relation digest, row rule, class, limit, and dual-day membership windows. External callers invoke `POST /v1/authorize` and `POST /v1/views` (which tails live authority under `#365`) so revocations stop the next call.

### 4-Bucket Role Taxonomy, Modes 1–3b, and Dynamic Project Units (`#373`)

`kernel-core/src/authority/org.rs:175, 516, 2658` implements the Org-Derived Authority Engine over five `RoleBucket` (role bucket class) partitions and four first-class administrative rows (`AdminGrant`, `AdminRevoke`, `AdminUnitCreate`, `AdminUnitClose`):

| Bucket | Class and Examples | Mutation Mode and Protection Wall |
|---|---|---|
| **`B1`** | Birthright roles (`<= normal` `DataClass`) | Mode 2a commit-time kernel recomputation on HR unit changes (`MF-3`, `MF-5`). |
| **`B2`** | Operational roles (`leitung`, specialist, project) | Mode 1 bounded `Vertretung` (bounded delegation) or Mode 2 Clean-Manager `AdminGrant` (`A5-v2`). |
| **`B3A`** | Elected statutory roles (`betriebsrat`, `sbv`, `jav`) | Mode 3a attested statutory facts (`BetrVG §§ 21–25`, 4-year term); employer Mode 1/2 edits refused (`MF-7`). |
| **`B3B`** | Appointed oversight roles (`DPO`, internal audit) | Mode 3b-Oversight appointment and recall-protected removal requiring partition co-signature (`SF-8`). |
| **`B4`** | Tier-0 infrastructure roles (`tier0_dedicated`) | Mode 3b-Tier0 `>= 2` hardware signers; isolated from daily Mode 1/2 requests (`SF-9`). |

Four transition modes govern daily changes without Git pull requests while keeping statutory walls intact:

- **Mode 1 (`Vertretung`, `Transfer`, `DualNotifiedGrant`):** Peer or downward delegation enforces `O27` limit meet, `passiv` substitute window caps (`SF-1`), and `source_account` tracking (`SF-4`). Revocations cascade eagerly into `AuthEpoch`, and transfers trigger atomic revoke-on-transfer (`SF-5`).
- **Mode 2 (`Clean-Manager` and Dynamic Units):** Unit managers grant scoped `B2` roles inside their `OrgUnit` subtree without holding operational rights themselves. `MF-3` bans company-root moves, and `MF-10` checks quorum satisfiability. Managers spawn `DynamicUnitTemplate` project or service units (`org.rs:490`) with `atomic_revoke_on_close: true`, while `B3A` and `B4` subtrees forbid dynamic units.
- **Mode 3a and 3b (Statutory, Oversight, and Tier-0):** Mode 3a verifies signed statutory election facts (`org.rs:2435`) exempt from `longest_term` caps and blocks peer removal. Mode 3b enforces recall co-signatures on `B3B` (`org.rs:2561`) and two-signer hardware quorums on `B4`.
- **Constant-shape `SoD` and observers (`SF-6`, `SF-7`):** `SF-6` blocks delegation of non-delegable governance roles, and `SF-7` returns constant-shape `SoD` refusals without leaking hidden roles. Read-only `kernel-shell/src/observers.rs:24–47` runs HR drift and velocity checks without writing mutations.

Three dormant Spec-17 form hooks ship off by default (`#373`): `PrincipalKind::Agent` (`window.rs:125`), optional `AgentLedger` (`org.rs:1549`), and `lauf.begonnen.agent_mediated` defaulting `false` (`driver.rs:1266`). Archived research specs `research/16-org-derived-authority-holistic-spec.md`, `research/17-org-resident-agents-boards-and-federation-spec.md`, and `research/18-decision-intelligence-and-verifiable-dsl-spec.md` stay specification-only beyond the implemented `#373` baseline.

### Layer-2 `installation_authority` (`N21b`)

Scheduled workloads (`schedule-ticker`, schedule runner) present fixed `SPIFFE` SVIDs instead of human JWTs:

- **`installation_authority.start[]`:** `kernel-load` merges `(subject, capability)` `Kind::Start` rows for non-stream, non-controller `SPIFFE` workloads before `compute()` checks `Auth-A1`–`Auth-A4` (and `Auth-A5` on `gate::authority`). It lowers isolated `install_chains[capability]` rows from reachable `Plain` rows, disjoint from `DIRECT_CHAIN`, `use` chains, Holds, and views.
- **`installation_authority.stock_view[]`:** `kernel-load` pairs `(subject, object_type, capability)` (cap `64`) with `start[]` and object views. `kernel-node` clears `person`, `units`, and `roles` and signs assertion field `stock_capabilities`. `schema-pg-adapter` maps that field to SQL context column `bestand_capabilities` (`schema.rs:1429, 2442`) so `FORCE RLS` (forced row security) runs only on `readAllAllowed && !besonders` tables.

### Bitemporal `OrgUnit` Windows, Store-2 `AuthEpoch`, and `#294` Crypto-Shredding (`N63a`, `#373`)

Flat unit lists erase history and let backdated edits rewrite audits. `N63a` (`OD-NS-03`) replaces flat `Account.units` with bitemporal `UnitAssignment` windows `(unit, valid_from, valid_until, recorded_from, recorded_until)`. `kernel-load` and `kernel-core` reject inverted bounds (`AuthorityValue`) and overlapping rectangles (`AuthorityTwice`). On `ChangeKind::Authority`, `gate::authority` enforces append-only recording windows, admits one-time `N13i` unique `person` genesis bindings (`#366`), and keeps active unmerged PR webhook re-evaluations idempotent (`#367`).

Store-2 `AuthEpoch` (authority epoch snapshot, `#373`) eliminates process-local `N63a` overlay loss across restarts and multi-replica fleets:

- **Durable Store-2 chain (`auth_epoch.rs:41`):** Accepted authority transitions append signed `befugnis.epoche` records onto `epoche/befugnis/{factory}`. `kernel-node` writes pseudonymous ledger snapshots to `S3 WORM` with `If-None-Match: "*"` (`authority_store.rs:6, 638`).
- **`#294` KMS-DEK crypto-shredding (`authority_store.rs:13, 380`):** `S3KmsAuthorityStore` separates witness-readable pseudonymous ledgers (`ledgerPrefix`) from encrypted identity links (`identityLinkPrefix`). Per-subject KMS `DEK`s bind a 4-key `EncryptionContext` (`nexus:purpose`, `nexus:installation`, `nexus:factory`, `nexus:subject`), configured by the 9-field Helm `authorityStore` contract (`values.schema.json:470`). Operators erase raw PII permanently when they delete one subject's `DEK`. Off-host `D17` `replay_auth_epoch_chain()` (`auth_epoch.rs:591`) verifies the chain identically before and after shredding with zero KMS calls.
- **Tier-4 `prod` zero-PII guard (`auth_epoch.rs:1019`, `gate.rs:2102`):** Production cells reject raw PII in `declarations.authority.accounts[]` fail-closed (`PII_FORBIDDEN`) unless a `Kind::KeyAuthority`-signed, origin-bound DPO override (`dpo_pii_override` + `dpo_override_attestation`) verifies.
- **Live N21 API, tailing, and SSE (`authority_api.rs:3`, `lib.rs:342`):** Five routes (`/v1/authority/{directory,compare,propose,unit-create,unit-close}`) serve live authority with multi-replica Store-2 tailing and an atomic `X-Nexus-Auth-Epoch` response header. `GET /v1/events/stream` emits `befugnis.epoche`, `einheit.angelegt`, and `einheit.geschlossen` invalidation events without polling.
- **Child `use` inheritance and `epoch_vector`:** `resolve_child_capability` copies parent `(rule_epoch, rule_epoch_root)` verbatim into child `lauf.begonnen` V2. All 22 transition records stamp `(e_norm, norm_epoch, e_auth, e_krl)` so `driver::fold` blocks unstamped downgrades.

---

## 03.7 Two-Speed Epoch Sealer, Journaled `e_krl`, and Lock-Free `ArcSwap` Reloads (`NC-3`, `D-05`, `D-10`)

Pod restarts on every `Regelwerk` change disrupt traffic, and queries against mutable tables break replay and invite rollbacks. `N62c` (`NC-3`, `#281`) combines two-speed sealing with wait-free `ArcSwap` (lock-free pointer) snapshots.

### Slow Governance Floors vs. Fast `EpochSealer`

1. **Slow path (floors):** Hardware `Kind::KeyAuthority` keys co-sign `required-tracks.dsse.json` to lock statutory `Schicht` (normative layer) tracks and SemVer floors. `Kind::Gate` signs Capability Closure Attestations recording `q9Verified: true`, acyclicity, and sorted Merkle roots.
2. **Fast path (`EpochSealer`, rule-epoch sealer):** An isolated `Kind::Epoch` signer seals `500 ms`–`1 s` micro-batches onto `epoche/{factory}` and writes shards to `S3 WORM` `Blobs`. Epochs enforce `require_all_signed: true`, per-track compare-and-swap, SemVer monotonicity (or same-`valid_from` *Rückwirkung*), parameter-only `ParamRelease`, and acyclicity (`N63b`).

Three guards stop stale replicas:

- **Witness gating (`/readyz`):** Replicas check local roots against three-line `C2SP` (checkpoint format) witness notes (zero extension lines) and return `503 epoch-behind-witness`.
- **Causality barrier (`/v1/begin`):** Callers send `X-Nexus-Min-Epoch` (or `required_min_epoch`). Replicas behind that epoch catch up or return `503 epoch-not-reached`.
- **Freshness cap:** `epoch_age_ms` reads `SecurityClock`. Stale directories past `maxEpochStaleness` refuse runs without an offline four-eyes `ModeCAuthorization` (`<= 30` days).

### Zero-Lock `ArcSwap` Hot Reloads, Journaled `e_krl`, and Offline Tier-0 Quorum

`kernel-shell` and `kernel-node` pin `arc-swap = "=1.9.5"` (zero transitive deps, zero `Pure core` footprint) for wait-free swaps:

- **`ArcSwap<BTreeMap<String, Arc<RuleDirectory>>>`:** `RuleDirectoryStore` shares snapshots through `Arc::clone` with `64` hot and `8` cold epochs. A cgroup `ShardCache` LRU caps RAM at `<= 25%` (`256 MiB` fallback) and re-verifies cold shards.
- **`ArcSwap<InstalledIndex>` and `ArcSwap<RuntimePolicy>`:** `kernel-shell` replaces `O(N)` scans with `O(log N)` capability lookups after `/v1/link`.
- **Durable Store-2 `e_auth` and `e_krl` (`D-05`, `#370`, `#373`):** `kernel-shell` tails durable `epoche/befugnis/{factory}` snapshots into wait-free `e_auth` overlays. It replays Cell-wide `befugnis/krl` (`install.rs:37`, `POST /v1/krl-update`, `nexus:krl-update:v2`) before `AUTHORITY_CHAIN`. Watched `keys` files (`list_file`, `digest_file`) ratchet revocations and `until` caps monotonically without pod restarts.
- **Offline Tier-0 quorum (`D-10`, `config.rs:344`):** When Forgejo is unreachable, `allow_offline_quorum: true` (`install.rs:1314`) admits `forge: None` Tier-0 hardware-quorum authority transitions. Those transitions enforce distinct real `person` accounting and emit `authority.offline_mode` verdict markers.

Compiled 16-byte `DtNode` (decision-tree node, `kernel-core/src/dt.rs`) evaluation meets `< 5 µs` p50 across 5,000 rules in release benchmarks (`Tested` in `dt.rs`, `epoch.rs`; proposal target). Wait-free `ArcSwap` swaps `RuleDirectory`, `e_auth`, and `e_krl` snapshots without pod restarts.

---

## 03.8 Verified Invariants, Failure-Mode Boundaries, and Cross-Repository Links

`nexus_v2` rejects mock-only assurance and applies the five-level claim taxonomy strictly per property:

| Property / Feature | Enforced Invariant or Failure Mode | Claim Level and Evidence |
|---|---|---|
| Authority (`Auth-A1`–`A8`, `A10`, `A1-Admin`, `A5-v2`, `N63a`) | Cycles, amplifications, `SoD` conflicts, `B3A`/`B4` breaches, and overlapping `OrgUnit` windows fail closed. | Proved (`Lean 4` `Befugnis/`: 134 theorems; `Relation.lean:1415–1735`) + `Kani` (`3` harnesses + `3` mutants) + `DRT`. |
| Per-step `authorize` (`Auth-A9`) | Admits calls only under active state, row rule, class, limit, and dual-day window. | Proved on `Charon`/`Aeneas` Rust (`beweis/`: 64 theorems) + `Kani`. |
| Run fold (`X1`–`X3`) and effects (`X4`, `O1`) | Replay matches history; effects run at most once across crashes and `SIGKILL`. | Proved (`Lauf/Schritt.lean`: 51 theorems for `X1`–`X3`); Model checked + Tested (`Quint`/`TLC` + `make kill-pg` for `X4`, `O1`). |
| `Gate` and Risk Classes (`F1`–`F4`) | Errors and absent rules or blocks yield `verletzt`; unknown objects take `RiskClass 2`. | Proved (`Gate.lean`: 2, `Gate/Kern.lean`: 11; 13 theorems) + 50,000-seed `DRT`. |
| Hold v3 `WebAuthn` & channel wall (`N65a`, `N65b`, `D-04`) | Enforces `nexus_channel == "first-party"`, `UV=true`, `WYSIWYS` delta, `person: Some(_)`, Mode 2d enrollment, and cohort caps. | Proved (`Lauf/Antwort.lean`: 65 theorems) + Tested (`kernel-node/src/hold.rs`, `edge.rs`, `ns3b.rs`, `DRT`). |
| Store-2 `AuthEpoch` & `#294` shredding (`#373`) | Durable `epoche/befugnis/{factory}`, 4-key KMS `DEK`, `D17` pseudonymous replay, `prod` zero-PII guard, live N21 routes, SSE. | Tested (`kernel-shell/tests/store2_and_fixes.rs`, `kernel-node/tests/authority_n21.rs`). |
| Mode A/C, Clock, `e_krl`, & Tier-0 (`N29`, `N61`, `D-05`, `D-10`) | Corrupt chains fold to `Mode C`; `SimClock` refuses `"prod"`; journaled `befugnis/krl` ratchets revocations; offline quorum gates `forge: None`. | Checked within bounds (`Kani` latch proof) + Tested (`kernel-sim`, `kernel-node`). |
| `DtNode` evaluation (`N62c`) | Compiled 16-byte decision-tree walks match layered sequential rule evaluation. | Proved (`Regeln/Entscheidungsbaum.lean`: 64 theorems) + `Kani` + `DRT`. |
| `EpochSealer` and `ArcSwap` (`NC-3`) | Blocks absent statutory floors, witness rollbacks, and child `use` epoch drift; swaps without restarts. | Tested (`kernel-shell/tests/epoch.rs`, `kernel-node/tests/epoch.rs`, `kernel-keys/tests/delegation.rs`). |

**Explicit open boundaries:**

- **Unbuilt proofs:** Envelope theorem `ENV`, checkpoint consistency `E2`, cross-run `Auth-A9` limits, and `X3` pause/resume bounds stay open.
- **Trusted extraction and live cloud scope:** `beweis/` trusts `Charon`/`Aeneas`. Live AWS deployment of `nexus_v2@0e625a6` (`0.2.17`), Store-2 `S3KmsAuthorityStore` KMS envelopes, and cross-account `D17` witness replay await cloud probe runs ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).
- **Spec-only research tracks:** `research/16`–`18` (`Spec 17` org-resident agents/boards/federation beyond the 3 dormant hooks, and `Spec 18` verifiable DSL) remain unimplemented specifications.

### Connections to Neighboring Repositories

`nexus_v2` sits at the dependency root and imports zero sibling code:

- **`nexus-normen`:** `nexus-normen` extracts `Regelwerk` shards, runs dual-solver `Pflichten` (`Z3` `5.4.1`, `cvc5` `1.4.2`), and signs `DSSE` envelopes. `normen-api` also binds live `/v1/authority/directory` (`e_auth`) over HTTP/2 `SPIFFE` `mTLS`.
- **`nexus-enterprise`:** `nexus-enterprise` binds all 22 capabilities (`4` `dispatch/1`, `18` `wasm-core/1`) and runs `schema-pg-adapter` with `LOGGED` nonces and causal `auth_epoch` watermarks. `Werkbank` wires live Hold v3 `WebAuthn` and 5-tab `/mitglieder` N21 routes.
- **`nexus-workspaces`:** `workspace-controller` connects over `SPIFFE` for `gate`, `body.genesis`, `approval_keys`, `usage-append`, `stream-*`, and `publish`, while enforcing `B3A` partition locks and FGAP v2 pruning.
- **`nexus_iac`:** `nexus_iac` provisions `PG18`, `PgBouncer`, `SPIRE`, hardware `KeyAuthority` and KMS Ed25519 keys, 9-field Store-2 `authorityStore` prefixes, `S3 WORM` buckets, and off-host `D17` witness declarations.

---

## Key Takeaways

- **Pure core separation:** `kernel-core` and `kernel-load` compile `#![cfg_attr(not(test), no_std)]` for `wasm32v1-none` with zero I/O, clocks, or `unsafe`.
- **Crash-safe folds:** Every `Lauf` folds append-only records and writes `wirkung.versucht` first so effects run at most once (`X4`).
- **Live Hold v3 `WebAuthn` and channel walls:** Six HTTP routes enforce `UV=true`, direct-from-kernel `WYSIWYS`, `person: Some(_)` four-eyes, Mode 2d enrollment, and `nexus_channel == "first-party"`.
- **Durable Store-2 `AuthEpoch` and 4-Bucket authority:** `epoche/befugnis/{factory}`, `#294` KMS-DEK crypto-shredding, `A1-Admin`, `A5-v2`, `B1`–`B4`, and journaled `befugnis/krl` eliminate process-local drift across restarts.
- **Fast evaluation and wait-free reloads:** `DtNode` evaluation meets `< 5 µs` p50 (`Tested` benchmark, proposal target), while `EpochSealer`, Store-2 tailing, and `ArcSwap` swap snapshots without restarts. See [Appendix B.7](appendix-b-reference-matrix.md#b7-auditor-ready-berechtigungskonzept-and-verfahrensdokumentation-summary) for the auditor-ready `Berechtigungskonzept`.
