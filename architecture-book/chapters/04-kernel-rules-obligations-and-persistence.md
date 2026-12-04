# Chapter 04: Rule Evaluation, Obligations, and Sealed Persistence

> **What This Chapter Covers**
>
> - **Decision trees and precedence:** Section 04.2 details `Pure core` evaluation on 16-byte `DtNode` arenas, four-layer `Schicht` precedence, `Relax_F` corridors, and `governsFamily` links.
> - **Dual-solver obligations:** Section 04.3 defines the canonical table of twelve `SMT` obligations (`PF-01`–`PF-12`) plus static `nutzung` (`PF-S9`) under `Z3` `5.4.1` and `cvc5` `1.4.2`.
> - **Sealed PostgreSQL 18 storage:** Section 04.4 covers `schema-pg-adapter`, `BINDING_V2` `FORCE RLS`, transaction-mode `PgBouncer`, session-mode `pgbouncer-journal`, views, staging, and triggers.
> - **Cryptographic evidence:** Section 04.5 traces `Evidence Core`, three-line `C2SP` checkpoints, `RFC 6962` trees, `SCITT` receipts, and off-host `replay-verifier` witnesses.

---

## 04.1 What Rule Evaluation and Sealed Persistence Do

The deterministic kernel (`nexus_v2`) answers two runtime questions without AI models or workflow servers. First, it decides which rule result governs a case on a given day. Second, it decides which principal can read, stage, or change each database row.

`Pure core` (kernel pure crates: `kernel-core`, `kernel-load`) compiles `#![cfg_attr(not(test), no_std)]` for `wasm32v1-none` with zero sockets, files, clocks, or randomness. Those crates evaluate `CEL` (rule expression language) tables, emit `SMT` (constraint solver) scripts, and generate PostgreSQL 18 (`PG18`) policies. `I/O shell` (kernel I/O crates: `kernel-shell`, `kernel-node`, `kernel-keys`, `kernel-worker`) drives every `Lauf` (capability run) over `kern.journal` (append-only journal). `schema-pg-adapter` (Bestand PG18 adapter) persists `Bestand` (enterprise store) rows under `FORCE RLS` (forced row security). `nexus_iac/infra/witness` declares off-host `replay-verifier` (off-host replay verifier) stacks in a disjoint AWS account (`D17`).

This design rejects five weaker patterns:

- **Naive RAG:** Vector lookup cannot prove complete coverage, exact 64-bit rounding, or statutory floors.
- **Unchecked LLMs:** Probabilistic outputs break byte-identical replay and fail release obligations.
- **Unsealed SQL views:** Standard views let any login holder spoof identity with `set_config`.
- **Shared witness accounts:** Same-account logs let one administrator rewrite both rows and proofs.
- **Mock-only tests:** In-memory doubles miss `PgBouncer` pooling bugs, `InitPlan` plans, and `FORCE RLS` leaks.

---

## 04.2 Compiled 16-Byte `DtNode` Trees, Layered Precedence, and `Relax_F` Corridors

Every rule table lives in a versioned `Regelwerk` (normative rule set) formatted as canonical `RFC 8785` (canonical JSON spec) integer-only JSON. Each table names a `stichtag` (reference date or instant), closed JSON Schemas, dated parameters, ordered rules, and cases. Expressions use a pure `CEL` subset with eleven calendar, time-zone, and rounding functions that use compiled IANA tzdb `2026f` (`jiff-tzdb`).

### Packed 16-Byte `DtNode` Arenas and Lock-Free Snapshots

Feature `N62c` adds `CompiledRuleIndex` (`kernel-core/src/dt.rs`) to replace linear scans with flat decision-tree arenas. A compile-time check locks `#[repr(C, u8)] DtNode` (decision-tree node) to 16 bytes on 64-bit hosts and `wasm32v1-none`.

| `DtNode` Variant | Dispatch Action | Packed Fields |
|---|---|---|
| `EnumSwitch` | `O(1)` jump on `Bool` or dense `Text` enums (`<= 64`) | `slot`, `card`, `table_offset`, `default_node` |
| `IntSplit` | `O(1)` branch on `slot_val <= pivots[pivot_idx]` | `slot`, `pivot_idx`, `left`, `right` |
| `KeySearch` | `O(log M)` search on sparse `Text`/`Int` keys | `slot`, `len`, `keys_offset`, `default_node` |
| `LeafFirst` | `O(L)` `First` rules plus optional witness | `rules_offset`, `len`, `witness` (`u16::MAX` none) |
| `LeafUnique` | `O(L)` `Unique` rules without pruning | `rules_offset`, `len` |
| `Fail` | `O(1)` stop on zero matches | Tag only |

Integer pivots sit in a separate `Vec<i64>` pool so `IntSplit` preserves cache density. CutSplit splits each stratum into bounded forests (`MAX_CUTSPLIT_TREES = 4`, `MAX_TREE_DEPTH = 24`, `MAX_ENUM_CARD = 64`). `kernel-shell` swaps per-`Factory` (workspace group) `RuleDirectory` (compiled rule directory) snapshots through wait-free `ArcSwap` (lock-free pointer, `arc-swap` `1.9.5`) pointers with zero clones. Release benchmarks (`kernel-core/tests/dt.rs`, `kernel-shell/tests/epoch.rs`) check `< 5 µs` p50 across 5,000 rules (target marked proposal in `dt.rs:960`), and direct arena walks achieve sub-microsecond p50 latency.

`CompiledRuleIndex::validate` verifies six structural invariants top-down against the `CEL` AST:

- **Date selectors:** `validate` requires dynamic `valid_on_date` selector checks before arena lookup.
- **Stratum order:** `validate` preserves contiguous file-order strata without reordering rules.
- **Leftmost hoisting:** `validate` hoists only leftmost pure total `&&` chains to keep error order intact.
- **Parameter presence:** `validate` requires `all_params_valued` before execution enters any `DtNode` arena.
- **No unsafe shadowing:** `validate` rejects shadowing on rules that read conditionally unset result fields.
- **Pruning witness:** `validate` requires an unconditional witness `r*` on each pruned `LeafFirst` leaf.

`Lean 4` (theorem prover) proves layered equivalence (`dtSchichtAuswerten_eq_schichtAuswerten`) in `Regeln/Entscheidungsbaum.lean` (64 theorems, zero `sorry`). `Kani` (bounded Rust checker) checks `dt_walk_stays_inside_arena` within bounds across all six variants. `kernel-drt` (differential test harness) checks 50,000 seeds against `regeln.familie` and kills four mutants.

### Four-Layer `Schicht` Precedence and `governsFamily` Binding

Rules follow a four-layer `Schicht` (normative layer) hierarchy: `gesetz` (statute) > `tarif` (collective agreement) > `betrieb` (works agreement) > `vertrag` (contract). Layers apply `erster-treffer` (first hit) or `genau-eine` (unique hit). Higher layers constrain lower layers through `bindung`: `fest` (fixed), `mindestens` (`>=` floor), or `hoechstens` (`<=` ceiling). Any breach emits `no-rule` with `Mehrdeutig` (rule ambiguity).

Features `N62c` and `N63b` attach subordinate tables across namespaces with `governsFamily: "<regelwerk>/<table>"` and optional `governsFamilyMajor` pins. `kernel-load` rejects intra-`regelwerk` links and mandates identical `zeitzone` and `stichtag`. `combine_family_majors` resolves each `(regelwerk, layer)` major from `LayerMajors` pins or the highest valid major on the reference day.

### Signed `Relax_F` Corridors and Strict Dotted `regel:` Provenance

Feature `N63b` models signed opening clauses (`OpeningFrame`, `Relax_F`, relaxed envelope) in three directions: `relax-floor` (`min_floor`), `relax-ceiling` (`max_ceiling`), and `override-fixed` (finite `[min_floor, max_ceiling]` within `±2^53`). `admissible_opening_frames` (`kernel-core/src/rules.rs`) enforces five fail-closed guards:

- **Corridor bounds:** `admissible_opening_frames` requires `openingForbidden == false`, `authorizing_layer > allowed_layer`, and `allowed_layer != gesetz`.
- **Digest pinning:** `admissible_opening_frames` stamps each frame with its file SHA-256 digest and verifies `authorizingRuleRef`.
- **Non-derogability:** `admissible_opening_frames` blocks opening frames on fields in `unabdingbar` (mandatory set) at layer `>= authorizing_layer`.
- **Sibling protection:** `admissible_opening_frames` drops the frame if another rule or sibling table at `authorizing_layer` sets that field.
- **Coupled-field lock:** `admissible_opening_frames` rejects `Relax_F` on `coupledFields` groups or multi-field higher rules (`Error::RuleOpening`, `OD-NS-02`).

Rule inputs reading another table require strict dotted provenance in `herkunft`: `regel:<regelwerk>/<table>.<field>[.<subpath>]`. `provenance_target_table` refuses malformed paths (`Error::RuleProvenance`). Both `kernel-load` and `EpochSealer` (rule-epoch sealer) run three-color depth-first search across `G_up` and `G_down` orientations of `regel:` and `governsFamily` edges. Any cycle fails with `Error::RuleCycle`.

---

## 04.3 The Twelve `SMT` Release Obligations and Dual-Solver Parity

`Pflichten` (release verifier in `kernel-load/src/pflichten.rs` and `tools/pflichten`) encodes rule tables into `SMT-LIB 2.6` scripts. It runs pinned `Z3` (primary SMT solver, `5.4.1`) and `cvc5` (secondary SMT solver, `1.4.2`).

### Isolated Solvers, Polarity Matrix, and Fragment Gate

`tools/pflichten` spawns SHA-256-pinned `Z3` and `cvc5` binaries as child OS processes instead of C++ FFI crates. Process isolation keeps `unsafe` code outside Cargo and contains crashes. Fixed caps (`Z3` `rlimit = 100,000,000`; `cvc5` `--rlimit-per = 2,000,000`, 120-second query cap, 600-second process cap) remove CPU variance. `Z3` uses a clock-free tactic (`(then simplify (if is-qfnia skip propagate-values) elim-uncnstr smt)`) because default `qfnia` tactics read wall clocks.

Only the `linux/x86_64` CI runner produces release manifests (`pflichten.json`). Gate rule `beweis-pflichten` checks the signed `pflichten` fact block, recomputes script digests, and blocks releases when `evidenz.pflichten.offen > 0` with zero waivers (`O9`). Every `SMT` obligation obeys one polarity vocabulary:

- **Safety:** Both solvers must return `unsat` (`erfuellt`). Confirmed `[Sat, Sat]` yields `verletzt`.
- **Witness:** Both solvers must return `sat` and `kernel-core::rules::evaluate` must confirm the witness (`erfuellt`). `[Unsat, Unsat]` yields `verletzt`.

Any `unknown`, timeout, crash, disagreement, or unconfirmed witness yields `offen` and closes the `Gate` (change gate).

Feature `N63b` stamps `"encoderProofStatus"` (`OD-NS-10`) on every entry. Pure `QF_LIA` (linear integer logic), boolean, and string-equality tables carry `"lean-proved"` (103 theorems in `Regeln/SymCompiler.lean`). Tables using `datum.*`, `betrag.*`, nonlinear `*`/`/`, optional inputs, `oneOf`, or multi-table queries carry `"drt-tested"`. Track 6 fast-path envelopes reject `"drt-tested"` tables fail-closed (`encoder-proof-status-drt-tested`).

### Canonical Table of Twelve `SMT` Obligations (`PF-01`–`PF-12`) Plus Static `PF-S9`

`kernel-load/src/pflichten.rs` defines nine `Kind` variants (`PF-01`–`PF-09`) and three cross-table query builders (`PF-10`–`PF-12`). Outside `SMT`, `pflichten.json` also checks static Obligation 9 (`PF-S9`, `nutzung`):

| Canonical ID | Source Name / Builder | Scope | Polarity | Property Decided (`Z3` `5.4.1` + `cvc5` `1.4.2`) |
|---|---|---|---|---|
| `PF-01` | `luecke` (`Kind::Gap`) | Table, stack | Safety | Zero valid inputs leave a required result unset. |
| `PF-02` | `tote-regel` (`Kind::Dead`) | Each rule row | Witness | Every rule fires in a valid trace for some input. |
| `PF-03` | `ueberlauf` (`Kind::Overflow`) | Table math | Safety | Zero ops overflow 64-bit `CEL` or `±2^53` JSON bounds. |
| `PF-04` | `mehrdeutig` (`Kind::Ambiguity`) | `genau-eine`, `Schicht` | Safety | Zero inputs cause `genau-eine` or `bindung`/`Relax_F` conflicts. |
| `PF-05` | `nachbedingung` (`Kind::PostContract`) | Optional, `oneOf` | Safety | Zero inputs hit optional `CelUnbound` or break `oneOf`. |
| `PF-06` | `bereichs-aequivalenz` (`Kind::ScopedEquivalence`, Ob. 10) | Scoped edit | Safety | Candidate matches prior version on `Result`, `NoMatch`, `Refused`. |
| `PF-07` | `entscheidungs-abdeckung` (`Kind::DecisiveCoverage`, Ob. 11) | Scope predicates | Witness | Scope intersections stay non-vacuous and decisive rules fire. |
| `PF-08` | `parametrische-huelle` (`Kind::ParametricEnvelope`) | Track 6 `QF_LIA` | Safety | Every Track 6 parameter vector satisfies the envelope predicate. |
| `PF-09` | `profil-monotonie` (`Kind::ProfileMonotonicity`) | `Relax_F(E_high)` | Safety | Lower profiles respect `Relax_F(E_high)` against higher files. |
| `PF-10` | Layered stack (`stack_queries`) | Cross-file stack | Safety | Up to 4 active layers hold jointly per regime `[d_i, d_{i+1})`. |
| `PF-11` | Coupled diamond (`coupled_diamond_queries`) | 2–4 stage DAG | Safety | Shared inputs satisfy joint cross-table invariants across stages. |
| `PF-12` | Interface skew (`interface_skew_queries`, `HIGH-02`) | Producer-consumer | Safety | Off-diagonal producer and consumer dates show zero schema or gap skew. |
| `PF-S9` | `nutzung` (`unused::outcome`, Ob. 9; non-SMT) | Release manifest | Static (no solver) | Shrinking baseline blocks dead states, unread types, and unused fields. |

`tools/pflichten` checks a four-level `DSSE` (signing envelope) proof cache (`Level 1–4`, `OD-NG-06`) against a read-only `--proof-cache-policy`. Cache keys hash `RFC 8785` digests for L1 tables, L2 edges, L3 coupled diamonds, and L4 envelopes. Hits require 2-of-2 cofactorless Ed25519 signatures from distinct keys, teams, and accounts. Misses run fresh solver checks. Compositional checks plus signed caches avoid the `cvc5 unknown` collapse of monolithic multi-table `SMT`.

---

## 04.4 Sealed PostgreSQL 18 Persistence, Journal Pool, Views, Staging, and Triggers

`schema-pg-adapter` (`nexus_v2/kernel/tools/adapter`, features `N18c`, `N18d`, `N62b`) compiles `schema-bundle.json` (`nexus-schema-bundle/v1`) into `PG18` DDL. Generated schemas build bitemporal tables, `btree_gist` non-overlap constraints, `_id` identity tables, `ENABLE ALWAYS` immutability triggers (`42501`), and `FORCE RLS` policies.

### `BINDING_V2` Seals, `InitPlan` RLS, and Transaction-Mode `PgBouncer`

Unsealed RLS trusts any login holder to spoof `set_config`. `kernel-load/src/row/seal.rs` defeats spoofing with `BINDING_V2` (transaction binding seal), a role-bound `STABLE` string that burns zero XIDs and matches `nexus-normen/graph_store/seal.py` bit-for-bit:

```text
<pid>:<postmaster_start_us>:<transaction_start_us>:<transaction_read_only>:<current_user>
```

First, `schema-pg-adapter` verifies a signed `C4` request assertion over `SPIFFE` (workload identity spec) `mTLS` (mutual TLS 1.3). Next, `schema-pg-adapter` opens a cancellation-safe `SealedTx` in three SQL operations:

- **Transaction settings:** `schema-pg-adapter` starts `READ COMMITTED`, sets local role, pins `search_path = pg_catalog, pg_temp`, and sets `3s`/`5s`/`5s` timeouts.
- **Binding read:** `schema-pg-adapter` reads the five-field `BINDING_V2` string from the live `PG18` backend.
- **Context seal:** `schema-pg-adapter` signs context JSON (`tx_nonce >= 128` bits, `active_epoch`, `expires_at <= 30 s` `(proposal)`) with HMAC-SHA-256 and writes `set_config(..., true)`.

Inside `PG18`, `SECURITY DEFINER` decoders (`decode_ctx`, `decode_adapter_ctx`) check `pg_has_role`, `SET TimeZone = 'UTC'`, and HMAC-SHA-256 with built-in `sha256`. Key pads live in `FORCE RLS` table `siegel.siegel_schluessel`, readable solely by non-inheriting `siegel_eigner`, with atomic `previous` seal key retention during rotation (`D-11`). Policies hoist the decoder into one statement-level `InitPlan` (`= ANY ((((SELECT ...))."<field>"))`) so `PG18` verifies the MAC once per statement. WAL-`LOGGED` `FORCE RLS` table `siegel.used_nonces` (`seal.rs:61, 68`) runs `consume_nonce_at` with `pg_postmaster_start_time()` failover cutoffs across replicas. Singleton table `siegel.auth_epoch_watermark` (`seal.rs:72`) enforces monotonic 2D `(auth_epoch << 31) | krl_epoch` watermarks pushed from `kernel-node` over `POST /auth-epoch`. Branches `funktion` and `staging` reject empty `einheiten` or null `einheit` fail-closed.

In AWS installations (`nexus_iac`), `PgBouncer` (PG18 connection pooler, `1.26.0`) runs in transaction mode for `Bestand` and `rule_store` pools with `max_prepared_statements = 0` and `server_reset_query = DISCARD ALL`. Named prepared statements collide (`42P05`) across pooled backends. Therefore, client driver `schema-pg-adapter` sets `.statement_cache_capacity(0)` unconditionally, routes every `SchemaAdapter` query as `persistent(false)` (`StatementId::UNNAMED`), and runs HTTP/2 `mTLS` `GOAWAY` drains with jitter (`D-11`). Atomic batch `/act` calls (`N18d`, `batchMax` `1..=200`) acquire sorted advisory locks, verify Ed25519 `Gate` receipts, and roll back conflicts (`409 revision-conflict`, `409 business-key-conflict`).

### Journal Write Path and Session-Mode Pool (`pgbouncer-journal`)

`kern.journal` never travels through `schema-pg-adapter` or transaction-mode `PgBouncer`. `kernel-shell` (`PgJournal`) appends journal rows directly to the `kern` database and relies on PostgreSQL `LISTEN kern_journal` and `LISTEN kern_sim_clock` notifications across stateless `kernel-node` replicas. Transaction pooling breaks `LISTEN` sessions. When `spec.core.pgbouncer.journalSessionPool` is active in `nexus_iac` (default `false` in `installation.schema.json`), `core/pgbouncer-journal` runs strictly in `pool_mode = session` (`core_test.py`). It mounts only `kern-node-db` (never `kern-migration-db`) and caps sessions at `min(maxDbConnections, defaultPoolSize + reservePoolSize)`.

### Seven Row-Rule Branches, Art. 9 `besonders`, and `einzel` Narrowing

| Branch | Access Scope | Art. 9 `besonders` and `einzel` Hardening |
|---|---|---|
| `S` (`selbst`) | `row.person == ctx.person` | Requires non-null `ctx.person`; isolates personal drafts. |
| `L` (`einheit`) | `row.einheit = ANY(ctx.einheiten)` | `schema-pg-adapter` strips branch `L` unconditionally on `besonders`. |
| `W` (`wirkung`) | Kernel writes (`schreib_modus = 'wirkung'`) | Requires `unscoped`, self-match, or `leadingCapability` matching `lauf_person`. |
| `R` (`lauf_*`) | Active `lauf_person`, `lauf_einheit`, `lauf_fall` | On `besonders` person tables, mandates `lauf_person IS NOT NULL` and match. |
| `F` (`funktion`) | `readFunctions` roles or `lauf_capability` | `leadingCapability` writes require exact `lauf_capability` plus `ref_match`. |
| `A` (`alle`) | Any sealed caller (`ctx.rolle IS NOT NULL`) | Admits shared reference and catalog reads only. |
| `bestand` | Stock reads (`readAllAllowed == true`) | `schema-pg-adapter` forbids `bestand` on `besonders`; narrows `lauf_person`, plus unit/case under `einzel`. |

Attribute 17 of `siegel.adapter_ctx` holds boolean `einzel`. `kernel-node` sets `einzel = true` strictly on single-row `/read` calls and leaves it `false` on `/read-all` and `/view`. On `bestand` policies, `PG18` narrows `lauf_person` unconditionally on person tables and narrows `lauf_einheit` and `lauf_fall` when `einzel` holds. Single-row reads stay within the active case and unit while child `use` runs keep cross-case `/read-all` scans working. Startup `verify_ctx_schema()` fails closed if a database lacks `einzel`.

### `N21b` `stockOnly` Views, `N11d` Staging and `answer-typed`, and `N20a` Inbound Triggers

- **`N21b` `stockOnly` views:** `POST /v1/views` (`over: "object"`) serves bitemporal (`validAt`/`recordedAt`), paginated (> 1,000 rows), and `count` queries from active memberships. For `stockOnly: true`, `kernel-node` rejects humans, `/stream/*` callers, and ungranted workloads (`403 read-denied`) before body parsing. Verified non-stream `SPIFFE` `mTLS` workloads holding `installation_authority.stock_view[]` (max `64`) read `stockReaders` with stripped `CallerContext`, mapping assertion field `stock_capabilities` to SQL context column `bestand_capabilities`.
- **`N11d` staging and `answer-typed`:** `nexus_v2@0e625a6` exposes `POST /v1/staging`, `POST /v1/staging-read`, and `POST /v1/answer-typed` behind the `edge.rs` first-party channel wall (`#370`). `/v1/staging*` admits only verified non-stream humans in `authority.accounts[].person`, isolating drafts per `(owner, factory)` under `write_mode: "selbst"` RLS (`24`-hour TTL, `7`-day cap). `/v1/answer-typed` checks human-only, `Stream`, `Vier-Augen` (four-eyes rule), `target_subject`, and revision through `answer_for`, committing only an `answer-typed/v1` HMAC digest into `frage.beantwortet.reason`.
- **`N20a` inbound triggers:** `POST /v1/inbound` verifies the per-binding `inbound` right before body read, then validates a CloudEvents envelope (`binding`, `source`, `id`, `type`, `data`). One SHA-256 digest of `(binding, source, id)` names both event chain and run, so retries start one run (`ereignis.eingegangen` atomic with `lauf.begonnen`). Optional `reference` mappings copy `person`, `case`, and `unit` into the start blob. Invalid events record `ereignis.ausgesondert` and start zero runs.

---

## 04.5 Evidence Core: `C2SP` Checkpoints, `RFC 6962` Inclusion, `SCITT`, and Off-Host Replay

Database seals stop forged SQL, yet a host administrator could still alter local tables or drop tail records. `Evidence Core` (proof artifact bundle: `N16b`, `N62a`, `N64`, `nexus_iac/infra/witness`) turns journal state into externally verifiable proofs.

![Rule sealing, 16-byte DtNode, sealed PostgreSQL 18 RLS, C2SP checkpoints, SCITT receipts, and off-host replay](../assets/fig-05-sealed-rls-and-evidence.svg)

*Figure 05: Rule Sealing, 16-Byte `DtNode`, Sealed PostgreSQL 18 RLS, and Evidence Pipeline.*

Figure 05 tracks rule sealing and one governed write across three trust boundaries. `kernel-node` signs a `C4` request assertion for `schema-pg-adapter` and writes `S3 WORM` (immutable storage) blobs directly. `schema-pg-adapter` commits `Bestand` rows under `BINDING_V2` `FORCE RLS` through transaction-mode `PgBouncer`. Separately, `kernel-shell` writes `kern.journal` directly to `kern` (or through session-mode `pgbouncer-journal` when `journalSessionPool` is on) and computes `RFC 6962` roots in `kernel-core/src/merkle.rs`. `kernel-shell` also signs three-line `C2SP` (checkpoint format) checkpoints through `Signer` (`ports.rs:52`) and exports blinded `SCITT` (transparency receipt spec) receipts. Probe step `4c` verified AWS KMS signing on `nexus_v2@125cc96f`, while `0e625a6` remains unprobed. `nexus_iac/infra/witness` declares an off-host `replay-verifier` in a separate AWS account (`D17`, offline-tested; live Wave-4 apply pending, [Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).

### Three-Line `C2SP` Checkpoints and `RFC 6962` Inclusion Proofs

Each `kern.journal` record hashes its canonical `RFC 8785` body and links to `prev`. `kernel-node` writes blobs into `S3 WORM` buckets with `If-None-Match: *` and signed `x-amz-checksum-sha256`. Read mismatches increment `kernel.blobs.tamper` and fail closed.

`Pure core` `kernel-core/src/merkle.rs` builds `RFC 6962` roots (`0x00` leaves, `0x01` nodes), inclusion proofs, and `RFC 9162` consistency proofs. `Checkpoint::note` emits `C2SP` `tlog-checkpoint` bodies with three LF-delimited lines (`origin`, `size`, base64 root) and zero extension lines (`ExtensionLineForbidden`). That format fits `tlog-cosignature` v1 (`0x04` Ed25519) and FIPS 204 `ML-DSA-44` `CosignedSubtree` (`0x07` proposal). `GET /readyz` checks witnessed heads (`503 epoch-behind-witness`) to stop rollback.

### `SCITT` `DecisionLineageProof/v1` and Blinded Daily Trees

`kernel-core/src/scitt.rs` implements `no_std` deterministic CBOR (`RFC 8949` §4.2, caps: 1 MiB, 8,192 items, depth 16). It parses `COSE_Sign1` (`RFC 9052`), COSE Receipts (`RFC 9942`), and IETF `SCITT` statements (`RFC 9943`). `kernel-keys` verifies `-8` EdDSA signatures and carries `-48` ML-DSA-44 framing. `NoMlDsa44Verifier` fails closed (`verify_ml_dsa_44` returns `false`) until an admitted FIPS 204 crate enters the workspace ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).

`kernel-shell/src/proof_export.rs` inserts each signed `DecisionLineageProof/v1` commitment into a daily Merkle tree in blinded-hash order. Sub-day timestamps fail closed (`SubDayTimestampForbidden`) to prevent worker timing tracking (`BetrVG § 87 Abs. 1 Nr. 6`). Pre-DPIA guards ban personal commitments in `S3 WORM` leaves. Offline verifiers walk `RFC 6962` renewals backward from a quorum-signed head (`>= 2` distinct `ownerTeam` witnesses) and check `KeyList::krl_digest()` in `GovernanceStateRoot`.

### Off-Host `replay-verifier` and Cross-Account Witness Infrastructure

`kernel/tools/replay-verifier` embeds unmodified `kernel-core` with zero network, database, or async code:

- **Exclusive state lock:** `replay-verifier` locks `<state>.lock` exclusively and refuses symlinks on lock and state paths.
- **Prior witness check:** `replay-verifier` verifies the prior three-line `C2SP` witness note, quorum, and `prev_state_root_proof`.
- **Candidate signature:** `replay-verifier` verifies the candidate `Kind::Checkpoint` Ed25519 signature and timestamp monotonicity.
- **Deterministic replay:** `replay-verifier` runs `replay_fold_from_checkpoint` to verify `GovernanceStateRoot`, chain continuity, and pre-DPIA rules. Companion `replay_auth_epoch_chain()` (`auth_epoch.rs:591`) replays pseudonymous Store-2 `epoche/befugnis/{factory}` chains identically before and after `#294` KMS-DEK crypto-shredding with zero KMS calls and zero raw PII reads.
- **Atomic state write:** `replay-verifier` persists `WitnessState` (`create_new`, `sync_all`, `rename`, directory `sync_all`) before cosigning.

`nexus_iac/infra/witness` declares this verifier for a disjoint AWS account (`D17`) with standalone `Terragrunt`/`OpenTofu` state excluding `infra/root.hcl`. Its IAM role declares read-only S3 (`s3:ResourceAccount`, admitting `ledgerPrefix` while denying `identityLinkPrefix` under `#193`), `kms:Decrypt` (`kms:EncryptionContext:aws:s3:arn`), and a `365`-day `COMPLIANCE` `prod` bucket (proposal). `infra/witness/README.md:17` verifies `ed25519` keys only and marks ML-DSA-44 cosignatures as a proposal. Live cross-account apply and replay wait for Wave 4 ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).

---

## 04.6 Verified Invariants, Failure Boundaries, and Neighboring Tier Connections

| Property / Subsystem | Level | Verified Evidence | Open or Failure Boundary |
|---|---|---|---|
| `R1`–`R4`, `DtNode`, `Relax_F` | Proved + `Kani` + Tested | 345 `Lean 4` theorems (`Entscheidungsbaum`: 64, `SymCompiler`: 103, 0 `sorry`); `Kani` `dt_walk_stays_inside_arena`; 50k `DRT` | `nexus_v2` parks `HitPolicy::DefaultDag` (`OD-NS-02`); `R5` lacks a `Lean 4` proof |
| `R6` / `NC-4` `Pflichten` | Decided + Proved | `Z3` `5.4.1` + `cvc5` `1.4.2` (`linux/x86_64`); 50k `sym_compiler` `DRT`; 4-level 2-of-2 `DSSE` cache | 4 legacy `regel-kern` entries (`preis`, `arbeitgeber`) sit in `baseline.txt`; zero waivers |
| `Auth-A6`, `Auth-A7`, `BINDING_V2`, `FORCE RLS`, `D-11` | Proved + Tested | `Lean 4` `Zeile.lean` + `Atom.lean`; 8,414 `PG18` cells; WAL-`LOGGED` `used_nonces`; causal `auth_epoch_watermark`; live `PG18` adapter (`22` bound capabilities) | DB superusers sit outside RLS scope; off-host witness covers tampering |
| `E1`, `Evidence Core` (`N64`, `#294`) | Proved + `Kani` + Tested | 10 `Kette.lean` + 66 `Merkle.lean` theorems; `Kani` `consistency` + `inclusion`; `replay_auth_epoch_chain()`; 50k `DRT`; probe `4c` live KMS Ed25519 on `125cc96f` | Kernel lacks `E2` and `ENV` proofs; ML-DSA-44 fails closed (framing only); `0e625a6` and Wave-4 `infra/witness` apply remain unprobed live |

### Connections to Neighboring Tiers and Repositories

- **`nexus-normen`:** Zero-egress `normativ-leser` extractors and `OSCAL` 1.2.3 profilers emit canonical `Regelwerk` files for `Pflichten` and `EpochSealer`. `rule_store` shares `BINDING_V2` bit-for-bit with `kernel-load/src/row/seal.rs`.
- **`nexus-enterprise`:** `nexus-enterprise` binds all 22 capabilities (`4` `dispatch/1`, `18` `wasm-core/1`). `Werkbank`, `BFF`, `MCP`, `intake-broker`, and `schedule-ticker` call `N21a`/`N21b` authority and view APIs, `N11d` staging, `N20a` triggers, and `schema-pg-adapter`.
- **`nexus-workspaces` and `nexus_iac`:** `SPIRE` issues `SPIFFE` SVIDs for `mTLS` assertions. `nexus_iac` declares transaction-mode `PgBouncer`, session-mode `pgbouncer-journal`, `AWS KMS` keys, 9-field Store-2 `authorityStore` prefixes, `S3 WORM` buckets, and disjoint-account `infra/witness` stacks.

---

## Key Takeaways

- **`DtNode` arenas:** `kernel-core` evaluates layered rules on 16-byte `DtNode` arenas behind `ArcSwap` under `Lean 4` proofs, `Kani` bounds, and `Relax_F`/`regel:` acyclicity checks.
- **Twelve `SMT` obligations (`PF-01`–`PF-12`) plus `PF-S9`:** `Pflichten` runs isolated `Z3` `5.4.1` and `cvc5` `1.4.2` binaries under polarity gates and a 4-level `DSSE` cache.
- **Dual `PgBouncer` pools:** `schema-pg-adapter` sets `statement_cache_capacity(0)` against transaction-mode `PgBouncer` (`max_prepared_statements = 0`) with `BINDING_V2` `FORCE RLS`. `kernel-shell` uses session-mode `pgbouncer-journal` when `journalSessionPool` is on.
- **Clean journal isolation:** `N21b` `stockOnly` views, `N11d` owner-scoped staging with commitment-only `answer-typed`, and `N20a` idempotent triggers keep personal data out of `kern.journal`.
- **Honest `Evidence Core`:** `kernel-node` writes `S3 WORM` blobs, `kernel-shell` signs three-line `C2SP` checkpoints (Ed25519 verified, ML-DSA-44 framing only), and `infra/witness` awaits Wave-4 live apply.
