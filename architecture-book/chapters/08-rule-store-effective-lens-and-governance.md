# Chapter 08: Rule Store, Effective Norm Lens, and 4-Hold Governance

> **What This Chapter Covers**
>
> - **Three-store boundary:** Section 08.1 separates Store 1 (`evaluation_source = false` on eight normative tables), Store 2 (`kernel-node`), and Store 3 (`vertrag`).
> - **`PG18` `FORCE RLS` store:** Section 08.2 covers the 28-table `rule_store` database, 33 roles, Wave 1–3 hooks, offline vs. container tests, and `normen-ingest`.
> - **`Normen-Linse` and `CRIT-07`:** Section 08.3 explains why restricted scopes set `overallCompliant = null` to block compliance binary search.
> - **Read-only `horizon_scan`:** Section 08.4 details `T-30`, `T-7`, and `T-0` alerts across two clocks under a 4-bit daily leakage budget.
> - **Four-Hold governance and Sidebar:** Sections 08.5 through 08.7 cover `Regelwerk-Pflege` three-way `SoD`, `Slot A`/`B1`/`B2`, and the planned modular rollout.

---

## 08.1 The Three-Store Normative Boundary and `evaluation_source = false`

Chapter 07 covers extraction, `OSCAL` (control catalog schema) provenance, and `SMT` (constraint solver) decisions in `nexus-normen`. This chapter covers normative storage, effective-norm inspection, drift scanning, and release governance.

Analysts need fast search and fleet impact across confidential norms. Meanwhile, `kernel-node` (kernel HTTP server) evaluates every legal floor deterministically without caller omissions.

Nexus separates those roles with a three-store boundary (`Store 1`–`Store 3`) across `nexus-normen`, `nexus_v2`, and `nexus-enterprise`:

| Store Role | Physical Store or Runtime | Primary Purpose | Security Contract |
|---|---|---|---|
| **`Store 1`** | 8 normative tables inside `PG18` `rule_store` DB (`6` in `ddl.py`, `2` in `template_ddl.py`) | Search, graphs, `Normen-Linse`, fleet impact | `CHECK ("evaluation_source" = false)`; `FORCE RLS`; `BINDING_V2` |
| **`Store 2`** | `kern.journal`, `S3 WORM` blobs, `ArcSwap` | Runtime evaluation (`kernel-node`, `kernel-core`) | Unfiltered `DSSE` closure; `Required-Track`; `Mode C` |
| **`Store 3`** | 10 `vertrag.*` tables in `rule_store` DB plus `enterprise` DB | Contracts, org attributes, exposures, receipts | `FORCE RLS`; 2D bitemporal `EXCLUDE USING gist` |

The rule `evaluation_source = false` is non-negotiable on `Store 1`. Exactly eight normative tables inside PostgreSQL 18 (`PG18`) database `rule_store` enforce `CHECK ("evaluation_source" = false)` in DDL. Six live in `graph_store/ddl.py` (`documents`, `graph_nodes`, `graph_edges`, `version_timeline`, `digest_registry`, `ctx_membership`), and two live in `template_ddl.py` (`oscal_clause_nodes`, `oscal_release_membership`). `nexus_iac` also revokes cross-database `CONNECT` from `kern`.

An `RLS`-filtered rule view fails silently during evaluation. If a confidential `tarif` (collective agreement) sets a higher floor than `gesetz` (statute), an `RLS` view drops that row for low-clearance callers. The evaluator approves a void contract and breaks the `Pflichten` (release verifier) `luecke` guarantee.

`Store 2` removes that risk because `kernel-node` never reads `rule_store`. It loads unfiltered closures signed with hardware `DSSE` (signing envelope) into `ArcSwap` (lock-free pointer) snapshots. Packed 16-byte `DtNode` (decision-tree node) arenas evaluate every `Schicht` (`gesetz > tarif > betrieb > vertrag`) completely, then redact restricted conflicts at the caller boundary.

This boundary rejects four unsafe alternatives:

- **Naive RAG:** Vector search ignores `Schicht` precedence, leaks confidential clauses, and offers zero temporal verification.
- **Unchecked LLMs:** Probabilistic models invent exceptions and drift. Nexus restricts models to design-time drafting behind formal checks and `Mode C` (AI-free deterministic mode).
- **Unsealed views:** Standard views trust forged `set_config` strings. Nexus seals sessions with `BINDING_V2` (transaction binding seal) HMACs and `FORCE RLS` (forced row security).
- **Shared origins:** Chat bridges can spoof approvals. Nexus isolates release confirmation in `Werkbank` (enterprise web app) with `isolatedConfirmationOrigin: true`.

---

## 08.2 PostgreSQL 18 `rule_store`: Slice-1, Track-6, 33 Roles, and `normen-ingest`

PostgreSQL 18 hosts the physical `rule_store` database across seven schemas and 28 base tables. Those 28 tables combine `8` `Store 1` normative tables, `10` `Store 3` `vertrag` tables, and `10` seal and metadata tables. Every base table and child partition enforces `ENABLE` and `FORCE ROW LEVEL SECURITY`. Zero runtime or `NOLOGIN` `rule_store` roles hold `SUPERUSER`, `BYPASSRLS`, or `REPLICATION`. Audit config `declared_admins` exempts only `rdsadmin`, `rdsrepladmin`, `fabrik_admin`, and maintenance role `rule_store_migrator`.

### Slice-1 Normative Graph and Track-6 Template Vault

Slice 1 (`graph_store/ddl.py`) builds 10 base tables across `rule_store`, `siegel`, and `siegel_meta` plus 38 child partitions:

- **`documents` and `digest_registry`:** `documents` uses a tenant-bound SHA-256 primary key to block cross-tenant existence oracles. Writer-only `digest_registry` stops probing with `DigestConflictError`. Both enforce `CHECK ("evaluation_source" = false)`.
- **`graph_nodes` and `graph_edges`:** `graph_nodes` uses four `LIST ("schicht")` partitions (zero `DEFAULT`). `graph_edges` splits into six `edge_kind` partitions and 24 leaf `(edge_kind, src_schicht)` subpartitions storing endpoint `data_class` and `einheit` labels. Both enforce `CHECK ("evaluation_source" = false)`.
- **`version_timeline` and `ctx_membership`:** `version_timeline` splits into four `HASH ("logical_track_key")` partitions with 2D `EXCLUDE USING gist` over `valid_during` and `recorded_during`, plus a partial index. Both tables enforce `CHECK ("evaluation_source" = false)`.
- **`siegel` and `siegel_meta`:** `siegel_schluessel` stores 64-byte pads for `PG18` `sha256()` HMACs without `pgcrypto`. `node_reclassifications` applies monotonic upward reclassifications, `declassification_approvals` enforces two signers through `declass_registrar`, and `membership_roots` anchors `ctx_membership`.

Track 6 (`template_ddl.py`) installs 18 additive `FORCE RLS` tables, `vertrag.adjudication_receipt_vault_v` (`security_barrier`), and 36 functions (`search_path=pg_catalog, pg_temp`) in one transaction:

| Schema | Tables | Logical Role and Core Contract |
|---|---|---|
| `rule_store_t6` (2) | `oscal_clause_nodes`, `oscal_release_membership` | `Store 1` `OSCAL` Merkle-DAG; enforces `CHECK ("evaluation_source" = false)` |
| `vertrag` (10) | `template_instances`, `entity_intensional_attrs`, `effective_cohort_map`, `envelope_membership`, `adjudication_receipt_registry`, `vier_augen_receipt_registry`, `counterparty_exposure_ledger`, `adjudication_receipt_vault`, `batch_audit_sampling_state`, `subject_key_vault` | `Store 3` contract stamps, site attributes, cohorts, `<= EUR 250k` (`25,000,000` cent) 365-day exposure cap, `<= 25` batch sampling, unlinkable vault, Art. 17 DEK vault |
| `siegel_t6` (1) | `siegel_schluessel` | Track 6 HMAC pads under `siegel_t6_eigner` |
| `siegel_meta_t6` (5) | `reclass_watermarks`, `declassification_approvals`, `node_reclassifications`, `einheit_reclassifications`, `exposure_hmac_keys` | Watermarks, 2-of-2 approvals, unit ceilings, exposure keys |

Pinned `IMMUTABLE STRICT` `CHECK` functions reject Invariant-2 ranking, speed, and personal salary keys across JSONB (`§ 87 Abs. 1 Nr. 6 BetrVG`). In `subject_key_vault`, GDPR Art. 17 erasure deletes one compartment-wrapped 256-bit AEAD key without touching sibling records.

### Role-Bound `BINDING_V2` and 33 Managed Roles

Transaction pooling in `PgBouncer` (PG18 connection pooler, `max_prepared_statements = 0`) risks context bleed if client drivers cache statements, so client drivers (`normen-ingest`, `schema-pg-adapter`) set `statement_cache_capacity(0)`. Role-bound `BINDING_V2` blocks spoofing with a `STABLE` five-field binding string that burns zero XIDs:

```text
pg_backend_pid() || ':' || postmaster_start_us || ':' || tx_start_us || ':' || transaction_read_only || ':' || role
```

Every `FOR SELECT` policy hoists `decode_ctx` into one `PG18` `InitPlan` for `Index Only Scan` execution. `decode_ctx` checks the HMAC, `30`-second expiry (proposal), and `reclass_watermarks`, and fails closed (`ok = false`).

On RDS (`bootstrap-rule-store.sql`), `rule_store` creates 33 roles (`18` `NOLOGIN`, `13` runtime logins, `2` maintenance logins) without colliding with `enterprise`:

- **18 managed `NOLOGIN NOINHERIT` roles:** Six serve Slice 1 (`rule_store_owner`, `siegel_rs_eigner`, `rule_store_writer`, `rule_store_reader`, `idp_membership_sync`, `declass_registrar`). Twelve serve Track 6 (`rule_store_t6_owner`, `siegel_t6_eigner`, `vertrag_owner`, `rule_store_t6_writer`, `rule_store_t6_reader`, `declass_t6_registrar`, `vertrag_writer`, `vertrag_reader`, `receipt_registrar`, `cohort_publisher`, `gate_batch_prover`, `audit_verifikator`).
- **13 `1:1` runtime `LOGIN` roles:** Each login (`rs_writer_login` to `audit_verifikator_login`) holds `INHERIT FALSE, SET TRUE, ADMIN FALSE` on one runtime role, with zero owner rights.
- **Two maintenance `LOGIN` roles:** `rule_store_migrator` holds `ADMIN`-only rights on those 18 roles. `rule_store_auditor` holds `CONNECT`-only access.

### Wave 1–3 Sync Hooks, Catalog Auditor, and Rust `normen-ingest`

When both `spec.core.kernelReady` and `spec.core.ruleStore.ready` equal `true`, `nexus_iac` (`rule-store-rds-db.yaml`) declares three Sync hook Jobs in `rule-store` for `Argo CD` (GitOps controller):

- **Wave 1 (`rule-store-slice1-ddl`):** Before opening an RDS connection, the Job inspects `graph_store.{catalog_check,template_catalog_check}` constants for RDS-safe `pg_catalog.pg_user_mappings` (rejecting `pg_user_mapping`). It applies Slice-1 DDL as `rule_store_migrator` only on an empty database. Existing schemas defer to Wave 3.
- **Wave 2 (`rule-store-t6-ddl`):** The Job repeats the RDS-safe auditor code check and applies Track 6 DDL in one atomic transaction only when schemas are absent.
- **Wave 3 (`rule-store-catalog-audit`):** The Job runs `audit_combined_live_database()` as `rule_store_auditor` against `pg_catalog` with `declared_admins=("rdsadmin","rdsrepladmin","fabrik_admin","rule_store_migrator")`.

`ValidatingAdmissionPolicy/rule-store-migrator-secret-guard` pins migrator and auditor secrets to their ServiceAccounts. Combined `enterprise` and `ruleStore` hook budgets cap at `<= 540` seconds inside `Argo CD`'s `600`-second timeout.

Golden auditors (`catalog_check.py`, `template_catalog_check.py`) verify `pg_inherits`, canonical `RLS`/`CHECK` SQL, `100%` `FORCE RLS`, and `ENABLE ALWAYS` triggers. They verify zero `UNIQUE`/`FK` oracles, 36 Track 6 functions, `log_parameter_max_length = 0`, and role disjointness. `audit_graph_label_consistency()` checks dangling edges under an RLS-exempt connection and fails closed if `row_security_active()` returns true.

Rust `normen-ingest` (`crates/normen-ingest`, `unsafe_code = "forbid"`) runs write and impact paths over TLS 1.3 `verify-full`. It opens sealed `BINDING_V2` transactions in two round trips (`READ COMMITTED`, `SET LOCAL ROLE`, `3000ms` `statement_timeout`, `5000ms` `idle_in_transaction_session_timeout`, and `5000ms` `transaction_timeout`). It verifies witness-attested `DSSE` envelopes, batches `ROWS FROM (pg_catalog.unnest(...))` writes, and streams 4-branch `UNION ALL` queries as `gate_batch_prover` with `Parity Check D3`.

---

## 08.3 Effective Norm Lens (`Normen-Linse`) and `CRIT-07` Zero-Oracle Redaction

Reviewers inspect which norms govern a `GovernedSubject` (case, contract, SLA, or service) on any date. `Normen-Linse` (`effective_lens.py`, `EffectiveNormLens.tsx`) renders this read-only three-pane view inside first-party `Werkbank`.

`resolve_effective_profile(scoped_entity_digest, valid_date, recorded_epoch)` reconstructs `gesetz > tarif > betrieb > vertrag` from caller-visible rows. It joins `entity_intensional_attrs`, `template_instances` (`tarif_effective_mode`, integer slots, `oscal_alters`), `effective_cohort_map`, and `envelope_membership`, and computes:

```text
effective_min_epoch = max(row.required_min_epoch, track_floor_epoch, statutory_floor_epoch)
```

Three archetypes under `nexus-shell@v1` render the view: `nexus-timeline-detail@v1` picks dates, `nexus-data-table@v1` renders OWASP-neutralized metrics, and `nexus-document-dropzone-diff@v1` shows `(page, bbox)` crops. Because personal cases set `personenbezogen: true`, `EffectiveNormLens` rejects external `MCP` (agent tool protocol) hosts fail-closed.

### Why `CRIT-07` Sets `overallCompliant = null`

Suppose a confidential `tarif` clause sets a `EUR 4,600` floor while a visible contract pays `EUR 4,450`. Two naive designs fail when `RLS` hides `tarif`:

- **Evaluate visible rows only:** The UI shows `overallCompliant = true` and masks a breach.
- **Return `Store 2`'s boolean `false`:** An attacker varies inputs and watches `overallCompliant` flip to binary-search the floor.

`CRIT-07` (cross-compartment redaction) stops both leaks. `resolve_effective_profile` checks visible rows against unfiltered `Store 2` closure for hidden clauses, revisions, site attributes, Art. 9 flags, or epoch floors. On any restricted match, `Store 1` strips hidden prose, IDs, figures, and counts, sets `overallCompliant = null` (`escalation_required`), and emits:

```json
{"status": "conflict_in_restricted_scope", "escalation_role": "tarifabteilung"}
```

Live `pg_rows` without a `Store 2` oracle return `overallCompliant = null` (`unverified_tier1_only`, source alias for `Store 1`). Governing `besonders` (GDPR Art. 9) clauses taint sibling metrics and set `overallCompliant = null` (`art9_quarantined`).

---

## 08.4 Read-Only `horizon_scan` (`T-30`, `T-7`, `T-0`) and Leakage Budgets

Normative cliffs trigger on calendars without edits. Statutes step up on January 1, `statisch-pin` contracts reach renewal cutoffs, memberships expire, and signing keys approach `until` limits.

`horizon_scan` (drift scanner in `compiler/horizon_scan.py`, `generator/horizon/`, `apps/scheduler/horizon_scan.go`) detects cliffs proactively (`OD-NS-07`). The build embeds `nexus-horizon-scan/v1` in `schedulers/schedules.json` under `boundDigest` for `schedule-ticker` (schedule runner). The scanner computes read-only drift items with zero `SMT` calls, zero `Bestand` writes, and refusal of parked `T-90` shadow epochs.

`horizon_scan` separates two clocks:

- **`BusinessClock` (`YYYY-MM-DD`):** `BusinessClock` tracks `norm_gueltig_ab`, `exception_tolerance`, `temporary_membership`, `membership_expiry`, `contract_notice`, and `statisch-pin` cutoffs.
- **`SecurityClock` (wall-clock security timer, UTC):** `SecurityClock` tracks `signing_key_until`, `closure_ttl`, `KRL` (key revocation list) files, and delegations. It rejects skew above `300` seconds and civil drift above `1` day.

Alerts bucket into `T-30` (`8`–`30` days), `T-7` (`1`–`7` days), and `T-0` (`<= 0` days). `nexus-enterprise` splits execution across two principals:

- **Phase A (`horizon-scanner`):** `horizon-scanner` reads domain and norm views (`maxRiskClass: 0`) with zero `Bestand` writes. Planned canonical records to `betrieb.drift_notification_outbox` await the modular `PG18` rollout.
- **Phase B (`horizon-actor`):** `horizon-actor` verifies `payload_digest` and `idempotencyKey` under an allowlisted principal (`maxRiskClass <= 1`), then opens advisory `Hold` (approval pause) records.

Interactive scans refuse hidden probes (`INTERACTIVE_HIDDEN_PROBE_FORBIDDEN`) and omit out-of-clearance items. Commit-path and scheduled scans enforce `OD-NS-08` with a service-owned `LeakageBudgetTracker` on a trusted UTC `SecurityClock`:

- **4-bit daily cap:** Budgets key on `(NFKC+strip+casefold(triggering_principal), utc_date)` at `4` bits/principal/day and reject shared service roles.
- **Unconditional charge:** Every restricted scan deducts `1` bit regardless of match. Exhausted budgets fail closed (`LEAKAGE_BUDGET_EXHAUSTED`) to stop binary search.
- **Opaque escalation:** Hidden cliffs emit one uniform `AsyncEscalationPayload` (`routingRole: "governance-triage"`, `status: "PENDING_ALIGNMENT"`, `effectBlockingRequired: true`, `alertTier: "OPAQUE"`). The `Gate` (change gate) blocks effects during `PENDING_ALIGNMENT`.

---

## 08.5 Four-Hold Three-Way `SoD` Governance (`Regelwerk-Pflege`), Live `e_auth`, and `Slot A`/`B1`/`B2`

`Regelwerk-Pflege` (`capability_pack/regelwerk_pflege.py`, `capabilities/regelwerk-pflege/versionen/1.0.0.yaml`) defines normative release governance as a bound `wasm-core/1` capability (`maxRiskClass: 2`, `timeZone: Europe/Berlin`, `personenbezogen: false`, `budgetProTag.tokens: "0"`). `normen-api` (`#56`, `#57`) enforces live kernel authority, non-delegable governance roles, and server-side Hold 2b blindness across 30 OpenAPI routes.

![Four-hold three-way separation-of-duties workflow in Regelwerk-Pflege](../assets/fig-09-four-hold-normen-governance.svg)

*Figure 09: Four-Hold Three-Way Separation-of-Duties Workflow in `Regelwerk-Pflege`.*

Figure 09 traces a normative change through `Regelwerk-Pflege` from intake to release. An authenticated `normative-ast/v1` envelope enters triage and crosses four sequential `Hold` pauses separating author, signer, and approver. Only after Hold 4 verifies the checkpoint timestamp, dual-solver results, and add-only meta-governance rules does the release advance `Store 2` and `Store 1`.

### The Four Holds and Three-Way Separation of Duties

Inside `capability_pack/regelwerk_pflege.py`, each declared governance `Lauf` (capability run) enforces `author != signer != approver` over `hmac-sha256:v2` digests and hardware `DSSE` envelopes:

| Hold Stage | Actors and Roles | Enforced Checks and Fail-Closed Controls |
|---|---|---|
| **Hold 1** (`triage-und-scope-hold`) | `regelautor`, `tarifabteilung`, or `regelwerksverantwortung` | Reviews A/B/C/D triage, blast radius, and Ob. 10 collapse; signs `scope-spec.dsse.json`; sticky flags (`ast_verified`, `scope_spec_signed`, `tarifvorrang_required`) block bypasses. |
| **Hold 2** (`menschlicher-entwurf-hold`, `klaerungs-hold`) | Independent expert + `Mode C` draft or `Kata` `synth-*` job | Resolves `<= 5` `Z3` ambiguity cards (`>= 6` -> `OVERFLOW_REDRAFT`); seals blind 2/3 calibration and 1/3 CSPRNG holdout (`holdout-seal/v1`). Holdout mismatch halts auto-synthesis permanently, requires a second Hold 3 signer, and transitions to `menschlicher-entwurf-hold`. |
| **Hold 3** (`fach-freigabe-hold`) | Domain reviewer (+ `betriebsrat`, works council, for co-determined `betrieb`) | Reviews PDF `(page, bbox)`, `OSCAL` 1.2.3, 300-DPI crops, and `CEL` diffs in `nexus-document-dropzone-diff@v1`; confirms `solver-evidence/v1` (`offen == 0`) and signs `freigabe.dsse.json`. |
| **Hold 4** (`veroeffentlichen-act`) | `geschaeftsleitung` or `betriebsleitung` (excludes `betriebsrat` and prior teams) | Confirms `Vier-Augen` (four-eyes rule) in `isolatedConfirmationOrigin: true` (`mcpCliAllowed: false`); verifies `VerifiedAdmissionTime`, `Tier2SignedClosure` (source alias for `Store 2`), `Tarifvorrang` (collective precedence), and `hold.rs::answer_for`. |

Pre-diff blind vignettes defeat anchoring bias (`normen_api/runs.py:13` freezes the candidate before Hold 2b, Hold 3, and Hold 4). Unfiltered `Tier2SignedClosure` checks replace mock-only tests and stop RLS-blind approvals (`CRIT-07`).

### Live N21 `e_auth` Binding, `regelwerk-steuerung`, and `SF-6` Non-Delegable Roles (`#56`, `#57`)

`normen-api` binds directly to `kernel-node` over HTTP/2 (`h2`) `SPIFFE` `mTLS` (`normen_api/unit_bindings.py:4–6, 182`, `normen_api/app.py:68, 168, 197`):

- **Monotonic `e_auth` freshness:** `LiveKernelAuthorityBindings` queries `POST /v1/authority/directory`, checks `X-Nexus-Min-Epoch` and `X-Nexus-Auth-Epoch` headers monotonically, and fails closed on epoch rollback or kernel outage.
- **`regelwerk-steuerung` and S2 clearances (`#56`):** `normen_api/app.py:68` reconciles `regelwerk-steuerung` clearance across all 33 `rule_store` roles alongside S2-compiled role clearances and `Tarifvorrang` zero-oracle redaction.
- **Non-delegable governance roles (`SF-6`, `sod.py:45–57`):** Governance roles (`regelautor`, `tarifabteilung`, `regelwerk-steuerung`, `regelwerksverantwortung`) mark `delegable: false` and reject delegated `TempMembership` exercise. They enforce kernel-declared `disjoint` and `vier_augen` SoD over `Standing ∪ Temporary` roles.

### `Slot A` vs. `Slot B1` / `B2` Intake Slotting and Meta-Governance

Zero-egress intake maps documents into three intake slots through `template_matcher.py` and `betrieb/regelwerk-routing`:

| Intake Slot | Pattern | Publication Behavior |
|---|---|---|
| **`Slot A`** | Existing `regelwerk` update | AST diff (`HIGH-19`), Ob. 10 collapse, SemVer bump (`add`), one PR |
| **`Slot B1`** | New family `1.0.0` in existing `schicht` | Checks `schicht`, `einheiten`, `DataClass`, parent; publishes `1.0.0` and `herkunft` |
| **`Slot B2`** | New category needing repo wiring | Registers catalog only; emits base-repo wiring advisory (`MED-10`) |

`meta_governance.py` enforces single-target, append-only releases across all slots. Each release adds one `regelwerke/<target>/<semver>.yaml` file plus `herkunft/<target>/<semver>/*.{json,yaml}` at a higher SemVer. It blocks symlinks and protects `capability_pack/`, `capabilities/regelwerk-pflege/`, `extract/`, `provenance/`, `compiler/`, `graph_store/`, `schemas/`, `befugnis/`, `gate/`, `policies/`, and trust roots. It also locks transitive `regel:` closures (`betrieb/regelwerk-routing`, `betrieb/dokument-routing`, `de/arbeitsform`) so `Regelwerk-Pflege` cannot alter its own guardrails.

---

## 08.6 Verified Invariants and Failure-Mode Boundaries

Every database, lens, scanner, and governance check fails closed under offline tests, container tests, and formal checks.

| Boundary | Source | Fail-Closed Outcome |
|---|---|---|
| `evaluation_source = false` | `ddl.py` (6 tables), `template_ddl.py` (2 tables) | `PG18` `CHECK` rejects `true` (`23514`); cross-DB `CONNECT` fails |
| `FORCE RLS` & roles | `catalog_check.py`, `template_catalog_check.py` | Audits 28 tables, 38 partitions, 33 roles (`18` `NOLOGIN`, `13` runtime, `2` maint.), zero `BYPASSRLS` on managed roles |
| `BINDING_V2` | `seal.py`, `sealed_tx.rs` | Rejects `> 30 s` expiry (proposal), wrong role, unsealed sessions |
| `CRIT-07` redaction | `effective_lens.py`, `EffectiveNormLens.tsx` | Sets `overallCompliant = null`; emits `conflict_in_restricted_scope` |
| Art. 9 & Inv-2 | `template_ddl.py`, `effective_lens.py` | Blocks ranking/salary keys; Art. 9 sets `art9_quarantined` |
| `horizon_scan` | `horizon_scan.py`, `horizon_scan.go` | Blocks interactive probes, `T-90`; caps scans at `4` bits/day |
| 3-way `SoD` & meta-gov | `regelwerk_pflege.py`, `meta_governance.py` | Enforces `author != signer != approver`, isolated origin, `add`-only |
| Exposure & batches | `template_ddl.py`, `batch_review_core.py` | Caps `auto_ceiling_cent <= 25,000,000` (`EUR 250k`), batches `<= 25` |

Automated tests cover these bounds across all three repositories with an explicit live-vs-offline split. `nexus-normen` runs 417 Python tests (`339` unit, `1` E2E, `PG18`, `SMT`, and parity) and 14 Rust tests across 52 corpus files. `nexus-enterprise` runs `EffectiveNormLens` Vitest/`axe-core` and Go `-race` `horizon_scan` tests. `nexus_iac` checks `bootstrap-rule-store.sql` and `rule-store-rds-db.yaml` strictly offline (`RuleStoreBootstrapOfflineTest`). The three Sync hook Jobs in `Argo CD` have no logged AWS run yet ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).

Two boundaries limit current production scope:

- **Live 1-bit signal (`OD-NS-08`):** `gate_batch_prover` emits an unthrottled `restricted_scope_impacted` flag. Rate limiting tracks in `nexus-enterprise#125`, and live AWS deployment of `charts/normen` awaits cloud probes.
- **Parked designs:** Store-1 DBSP (`OD-NS-06`), `T-90` shadow epochs (`OD-NS-07`), and `zkSoDProof` (`OD-NS-05`) wait behind revisit triggers.

---

## 08.7 Modular Runtime Services and Cross-Repository Integration

Smaller installations run without a normative graph DB. Nexus therefore ships `nexus-normen` as an optional, dynamically discovered component (`charts/normen` `0.1.0`, `normen-api`, `normen-intake`, `normen-seed`).

`Werkbank` separates navigation from deployments through `GET /v1/werkbank/sitzung` (`sitzung.komponenten[]` and optional HTTPS links). When `spec.components.normen` opts in, `apps/bff` proxies `/v1/werkbank/modules/normen/*` over `SPIFFE` `mTLS` to `normen-api`, and `Sidebar.tsx` renders the live link (`404` when absent):

| Service Slice | Owning Repository | Implemented Contract (Offline / Local Container Verified) |
|---|---|---|
| **1. Opt-in chart** | `nexus_iac`, `nexus-normen` | `spec.components.normen` deploys `charts/normen` (`0.1.0`) by digest with `SPIFFE` IDs, `spec.core.ruleStore`, and `agentgateway` intake routes. |
| **2. Generic `BFF` proxy** | `nexus-enterprise` | Stdlib-only `apps/bff` reads `-module-manifest`, emits `sitzung.komponenten[]`, and proxies `/v1/werkbank/modules/{id}/*` over `SPIFFE` `mTLS`. |
| **3. Sealed `normen-api`** | `nexus-normen` | `normen-api` serves `30` OpenAPI paths (Phase-2 Normenschnitt Scale API + live 6-stage governance) over HTTP/2 `SPIFFE` `mTLS`, `BINDING_V2` `READ ONLY` pools, and live N21 `e_auth`. |
| **4. Zero-egress intake & seed** | `nexus-normen` | `normen-intake` (`normativ-leser`, `seccomp-bpf`) handles `Slot A`/`B1`/`B2` uploads, and `normen-seed` seeds idempotent corpus baselines. |

This layout keeps five-repo boundaries clean. `nexus_v2` evaluates `Store 2` closures, serves live N21 `e_auth`, and enforces `Hold`/`Gate` receipts. `nexus-normen` owns `rule_store`, `normen-ingest`, `normen-api`, `normen-intake`, `normen-seed`, `horizon_scan`, and `Regelwerk-Pflege`. `nexus-enterprise` serves `Werkbank`, `BFF`, and `schedule-ticker`, while `nexus-workspaces` runs `Kata` Streams and `Connect Portal` over `nexus_iac` RDS and `Cilium`.

---

## Key Takeaways

- **`Store 1` never evaluates rules:** Eight normative tables in `rule_store` enforce `CHECK ("evaluation_source" = false)` so `kernel-node` runs unfiltered `Store 2` closures.
- **`PG18` seals every query:** Twenty-eight `FORCE RLS` tables, 38 partitions, 33 roles (`18` `NOLOGIN`, `13` runtime, `2` maintenance), `BINDING_V2`, and `normen-ingest` block spoofing.
- **`CRIT-07` closes compliance oracles:** `Normen-Linse` sets `overallCompliant = null` and emits `conflict_in_restricted_scope` on hidden rules or Art. 9 rows.
- **Live `e_auth` and `SF-6` locks:** `normen-api` (`30` paths) binds `/v1/authority/directory` over HTTP/2 `SPIFFE` `mTLS` (`X-Nexus-Min-Epoch`/`X-Nexus-Auth-Epoch`). It blocks delegated governance roles (`SF-6`) and enforces Hold 2b blindness.
- **Drift scans cap leakage:** `horizon_scan` splits `BusinessClock` (`T-30`/`T-7`/`T-0`) from `SecurityClock` and caps restricted alerts at `4` bits/day.
- **Optional discovery leaves zero dead links:** `charts/normen`, `apps/bff`, and `Sidebar.tsx` reveal `nexus-normen` over `SPIFFE` `mTLS` strictly on opt-in.
