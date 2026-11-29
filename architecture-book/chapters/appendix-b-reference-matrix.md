# Appendix B: Cross-Repository Reference Index and Verification Evidence Matrix

This appendix maps every Nexus subsystem to its owning repository, specification files, source paths, security boundaries, and verified evidence. All counts match the frozen baseline commits in Section B.1 (`2026-11-29`; repositories advance independently on `main`), subject to the boundaries in Section B.6. This document omits secrets, personal home paths, and 12-digit AWS account identifiers.

## B.1 Five-Repository Inventory and Verified Counts

| Repository | Verified Baseline Commit (`2026-11-29`) | Authoritative Specs | Core Artifacts | Verified Automated Checks |
|---|---|---|---|---|
| `nexus_v2` | `4b87c62` | `REPORT.md`, `kernel/README.md`, `kernel/TESTING.md` | 10 workspace crates, 6 tools (plus 1 excluded `kernel-run`), 1 Helm chart (`0.2.14`), 51 OpenAPI routes, 124,265 tracked Rust lines (`budget.txt`) | 812 `modell/` Lean theorems (0 `sorry`), 64 `beweis/` theorems, 44 `Kani` proofs, 56 planted `Kani` mutants, 3 `Quint` models, 1,262 Rust tests (183 `#[ignore]`), 11 `proptest` files, 186 golden oracle cases |
| `nexus-enterprise` | `4cfae07` *(pins `nexus_v2@6dfcc9ce` in `kernel-commit`)* | `SPEC.md`, `TESTING.md`, `E2E.md` | 22 authored capabilities; 21 bound (`4` `dispatch/1`, `17` `wasm-core/1`); `regelwerk-pflege` declared on `wasm-core/1`, worker unbound; 40 rule sets (`10` `de`, `30` `betrieb`); 43 ontology actions; 22 JSON Schemas; 9 schedules; 6 catalogs; 4 bindings; 8 `apps/` modules; 34 `BFF` OpenAPI paths; 2 Helm charts | 666 Python `def test_` functions (`425` `generator/`, `132` `tools/`, `80` `e2e/`, `19` `charts/`, `10` `workers/`), 153 Go `func Test` functions across 31 `apps/*_test.go` files, 107 Rust worker tests, 24 Vitest files (`148` TS tests), `Playwright` E2E suite, live `PG18` adapter and intake E2E |
| `nexus-normen` | `baea7a6` *(pins `nexus_v2@79cb9253` for `Pflichten`)* | `SPEC.md`, `docs/architecture/nordstern_alignment_architecture.md` | 3 Rust crates (`unsafe_code = "forbid"`), 5 Python packages, 10 JSON Schemas, 52 corpus files, 28 `PG18` `FORCE RLS` tables in `rule_store` DB (`8` with `CHECK ("evaluation_source" = false)`) | 283 Python tests (`225` unit, `1` 6-category E2E, `34` live `PG18`, `19` live dual-solver `SMT`, `4` Rust parity), 12 Rust crate tests |
| `nexus-workspaces` | `891ff69` *(fixture pins `nexus_v2@4e0317d5`)* | `SPEC.md`, `docs/guide/testing.md` | 2 Rust crates, 6 Helm charts, 17 `CEL` `ValidatingAdmissionPolicy` objects (`8` core `Adm-A1`–`A8`, `1` `delivery-secrets`, `4` `Adm-A9` adapter, `3` scheduler, `1` gateway budget), 6 top-level JSON Schemas, 1 Tier-2 ontology, 32 preflight check definitions | 384 Rust controller tests (`11` `#[ignore]`), 12 `Kani` proofs, 599 Python tests (`361` `harness/`, `166` `charts/`, `39` `tools/`, `22` `schemas/`, `11` `ontology/`) |
| `nexus_iac` | `45a2c4f` *(pins `nexus_v2@4b87c62`, `nexus-workspaces@891ff69`)* | `docs/SPEC.md`, `docs/testing.md`, `docs/probe-runs.md` | 16 `OpenTofu` `.tf` roots, 12 `Terragrunt` units, 5 Helm charts, 4 `.tftest.hcl` suites, 40 mirrored artifacts (`images.txt`), 1 dbt cost ledger | 41 `tofu test` runs (zero `mock_provider`), 403 Python `def test_` functions across 42 unittest files (plus `rechte_test.py` script and 15 self-tests in `check.py`), live `PG18` enterprise bootstrap test, live `agentgateway v1.7.0` proxy test, `2026-11-27` AWS probe at `471c766` |

## B.2 Subsystem-to-Repository Reference Matrix

| Subsystem | Owning Repo | Key Spec Paths | Key Source Paths | Formal and Runtime Verification Evidence |
|---|---|---|---|---|
| `Pure core` kernel and `CEL` rules | `nexus_v2` | `REPORT.md` §3.1–3.4, `kernel/README.md` | `kernel/crates/kernel-core/src/`, `kernel/crates/kernel-load/src/` | Compiles `#![cfg_attr(not(test), no_std)]` for `wasm32v1-none`; 812 `Lean 4` model theorems; 44 `Kani` proofs; 50,000-seed `kernel-drt` checks |
| Compiled decision trees and lock-free index | `nexus_v2` | `REPORT.md` §4.2 (`N62c`), `kernel/README.md` | `kernel/crates/kernel-core/src/dt.rs`, `kernel/crates/kernel-shell/src/install.rs`, `kernel/crates/kernel-shell/src/epoch.rs` | `Regeln/Entscheidungsbaum.lean` (64 theorems for `DtNode`); `Kani` `dt_walk_stays_inside_arena`; `EpochSealer` tested in `kernel-shell/tests/epoch.rs` (10), `kernel-node/tests/epoch.rs` (4), `kernel-keys/tests/delegation.rs` (3); 50,000-seed `regeln.familie` oracle |
| Durable run engine and 51-route Client API | `nexus_v2` | `REPORT.md` §3.3–3.5, `docs/guide/api.md` | `kernel/crates/kernel-shell/src/`, `kernel/crates/kernel-node/src/`, `kernel/crates/kernel-node/openapi.json` | `Quint` `wirkung.qnt`, `commit.qnt`, `budget.qnt`; `kernel-sim` fault and linearizability checks; `make run` two-node `PG18` contract suite; `make kill-pg` SIGKILL tests |
| Isolated WebAssembly carriers (`wasm-core/1`) | `nexus_v2`, `nexus-enterprise` | `nexus_v2/REPORT.md` §5.1, `nexus-enterprise/SPEC.md` §4.1 | `nexus_v2/kernel/crates/kernel-worker/src/`, `nexus-enterprise/workers/caps/`, `nexus-enterprise/workers/carriers.yaml` | Zero host imports; exact 4 ABI exports; Cranelift NaN canonicalization; `<= 700 KiB` ConfigMap cap; 17 compiled worker crates; 24 golden call traces; 107 Rust worker tests |
| Hold v3 `WebAuthn` and `Gate` risk engine | `nexus_v2` | `REPORT.md` §3.3, `nexus-normen/SPEC.md` §2.2 (`OD-NS-04`, `OD-NS-12`) | `kernel/crates/kernel-core/src/hold.rs`, `kernel/crates/kernel-shell/src/hold.rs`, `kernel/crates/kernel-keys/src/webauthn.rs` | `Lauf/Antwort.lean` (60 theorems for `answer_for_v3`); `Lauf/Vieraugen.lean` (12 theorems); `Gate.lean` (2) and `Gate/Kern.lean` (11); `kernel-shell/tests/ns3b.rs` tests; zero `kernel-node` Hold v3 HTTP routes today |
| `Evidence Core`, `C2SP` witness, and `SCITT` lineage | `nexus_v2`, `nexus_iac`, `nexus-normen` | `nexus_v2/docs/guide/evidence.md`, `nexus_iac/infra/witness/README.md`, `nexus-normen/SPEC.md` §2.2 (`OD-NS-05`) | `nexus_v2/kernel/crates/kernel-core/src/scitt.rs`, `nexus_v2/kernel/tools/replay-verifier/src/lib.rs`, `nexus_iac/infra/witness/`, `nexus-normen/provenance/lineage_verifier.py` | `Kette.lean` (10 theorems); `Merkle.lean` (66 theorems); off-host `replay-verifier`; `guard.tftest.hcl`; RFC 9943 unit tests; Ed25519 verified, ML-DSA-44 framing only (fails closed) |
| Four-tier `RDF`/`SHACL` ontology and `decl` | `nexus_v2`, `nexus-workspaces`, `nexus-enterprise` | `nexus-enterprise/SPEC.md` §5, `nexus-workspaces/SPEC.md` §4.7 | `nexus_v2/kernel/vocabulary/kernel.ttl`, `nexus_v2/kernel/tools/decl/`, `nexus-workspaces/ontology/platform.ttl`, `nexus-enterprise/ontologie/` | `vocab-gen` drift check; `SHACL` closed profile checks in `pre-ci`; `RFC 8785` integer-only canonical JSON tests |
| Enterprise `build` and `bind` generator | `nexus-enterprise` | `SPEC.md` §6–7a, `TESTING.md` | `generator/build/`, `generator/bind/`, `generator/herkunft/`, `generator/actor_envelope/`, `generator/horizon/`, `generator/org/` | Two-directory SHA-256 determinism (`e2e/determinism.py`); 42/42 `OSCAL` parity checks; zero-SMT `A-OB2`/`A-OB4` sweep-line tests; `make pre-ci` |
| Dual-solver `Pflichten` `SMT` verifier | `nexus_v2`, `nexus-normen` | `nexus_v2/REPORT.md` §4.2 (`R6`), `nexus-normen/SPEC.md` §8 | `nexus_v2/kernel/tools/pflichten/`, `nexus_v2/kernel/crates/kernel-load/src/pflichten.rs`, `nexus-normen/compiler/smt_runner.py` | Pinned `Z3` `5.4.1` and `cvc5` `1.4.2`; `Regeln/SymCompiler.lean` (103 theorems); 50,000-seed `sym_compiler.rs` parity; 19 live `SMT` tests |
| Zero-egress extraction and `deviation_gate` | `nexus-normen` | `SPEC.md` §3, §7 | `extract/`, `crates/normativ-leser/src/`, `provenance/` | PEP 578 audit hook (`extract/audit_hook.py`); Linux `seccomp-bpf` (`normativ-leser/src/seccomp.rs`); 52/52 corpus SHA-256 checks; 4 Rust-vs-Python parity tests |
| Store-1 `rule_store` and Track 6 cohort graph | `nexus-normen` | `SPEC.md` §5 | `graph_store/ddl.py`, `graph_store/template_ddl.py`, `graph_store/catalog_check.py`, `crates/normen-ingest/src/`, `compiler/fleet_impact.py` | 34 live `PG18` `FORCE RLS`, `BINDING_V2`, and 4-branch 3VL fleet-impact tests; differential oracle tests 0 false negatives |
| `schema-pg-adapter` and self-hosted effect adapters | `nexus_v2`, `nexus-enterprise` | `nexus_v2/docs/guide/effects.md`, `nexus-enterprise/SPEC.md` §4.5 | `nexus_v2/kernel/tools/adapter/src/`, `nexus-enterprise/apps/adapters/`, `nexus-enterprise/bindungen/` | `make adapter-pg`; live `PG18` `e2e/verify_pg18_write_e2e.py` (all 21 bound capabilities, sealed `FORCE RLS` negative probes); Go WAL crash-recovery tests |
| Document intake (`intake-broker`, `dokument-leser`) | `nexus-enterprise` | `SPEC.md` §4.10, `apps/intake-broker/README.md`, `apps/dokument-leser/README.md` | `apps/intake-broker/`, `apps/dokument-leser/`, `charts/intake-broker/` | Go AST zero-egress gate; TLS 1.3 `h2` `SPIFFE` `mTLS` rejects `/stream/*`; live `e2e/ux2b_intake_broker_e2e.py` and `e2e/ne5_live_advisor_e2e.py` |
| `Werkbank`, `BFF`, `Normen-Linse`, and `Lattice` | `nexus-enterprise` | `SPEC.md` §8, `apps/bff/README.md` | `apps/bff/`, `apps/werkbank/src/`, `apps/werkbank/server/`, `charts/werkbank/` | Go unit tests (`apps/bff`, 34 OpenAPI routes); 24 Vitest (`148` TS tests) + `axe-core` suites; double-build byte parity (`verify:mcp-apps`); `Playwright` E2E |
| `MCP` Server and Nexus CLI (`PKCE`) | `nexus-enterprise`, `nexus_iac` | `nexus-enterprise/apps/mcp/README.md`, `nexus_iac/docs/testing.md` | `nexus-enterprise/apps/mcp/`, `nexus-enterprise/apps/cli/`, `nexus_iac/infra/host/chart/vorlagen/agentgateway/mcp.yaml` | Go `-race` adversarial suites (JWS, RFC 8705, `PKCE`, `Rule-1` zero-domain-nouns); live `agentgateway v1.7.0` RFC 9728 and header-strip tests |
| Recurring `schedule-ticker` and `horizon_scan` | `nexus-enterprise` | `SPEC.md` §4.9, `TESTING.md` | `apps/scheduler/`, `zeitplaene/`, `generator/horizon/` | Go `-race` 76-day 2-replica chaos tests; live `PG18` TLS + `SCRAM-SHA-256` `TestPGStore*`; live `e2e/verify_scheduler_298_299.py` (`stockOnly: true`) |
| Multi-tenant `vCluster` Streams and host boundary | `nexus-workspaces` | `SPEC.md` §4–5, §8 | `controller/crates/workspace-controller/`, `controller/crates/workspace-model/`, `charts/boundary/`, `charts/installation/` | 384 Rust tests; 12 `Kani` proofs (72-cell lifecycle totality, RBAC scope, UTC buckets); 166 chart tests; 17 `CEL` admission policies |
| `Connect Portal` and `Unkernel`/`Wisp` `Hybrid Desktop` | `nexus-workspaces` | `SPEC.md` §5.8–5.10, `docs/guide/interactive-terminal.md` | `tools/terminal-workbench/desktop/`, `charts/terminal-workbench/`, `harness/probes/terminal/` | Offline loopback full-stack E2E (`test_sample_terminal_e2e.py`, `test_desktop_sample_e2e.py`); `Wisp` v1 fail-closed destination allowlist tests |
| AWS installation base (`OpenTofu`, `Argo CD`, `PgBouncer`) | `nexus_iac` | `docs/SPEC.md` §4–6, `tools/ausrollen/ausserhalb-iac.md` | `infra/cell/`, `infra/cell-addons/`, `infra/host/chart/`, `infra/datenbank/`, `infra/zentrale/`, `infra/spiegel/images.txt` | 16 `OpenTofu` roots validate offline; 4 `.tftest.hcl` suites (41 runs); golden chart diffs; live `PG18` enterprise bootstrap; `2026-11-27` AWS probe (`471c766`) |
| Cost ledger and epic budget suspension | `nexus_iac`, `nexus-workspaces` | `nexus_iac/docs/SPEC.md` §6.12, `nexus-workspaces/docs/guide/testing.md` | `nexus_iac/ledger/`, `nexus-workspaces/harness/budget_differential.py` | dbt DuckDB fixture tests (`sql_test.py`, `publish_test.py`); exact rational `budget_differential.py` cross-repo verification |

## B.3 Verification Claim Taxonomy and Kernel Property Matrix

The Nexus project separates five strict levels of verification evidence (`nexus_v2/REPORT.md` §4.1–4.3):

1. **Proved:** `Lean 4` machine-checks a theorem on the mathematical model (`modell/`) or on `Charon`/`Aeneas`-extracted code (`beweis/`) with zero `sorry`.
2. **Checked on the code within bounds:** `Kani` checks compiled Rust code exhaustively up to explicit loop and input bounds.
3. **Model checked (`TLC`):** `TLC` explores every reachable state of a finite `Quint` protocol model and rejects known-bad variants.
4. **Decided:** Pinned `Z3` `5.4.1` and `cvc5` `1.4.2` establish release obligations automatically for one rule-set artifact.
5. **Tested:** Deterministic suites, 50,000-seed `DRT` runs, fault simulations, and live container runs check concrete cases.

| Property ID | Short Technical Statement | Claim Level | Primary Tools | Authoritative Proof and Test Locations (`nexus_v2/`) |
|---|---|---|---|---|
| `Auth-A1` | Authority `Compute` terminates; capability and unit parent cycles fail closed. | Proved + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Befugnis/Relation.lean`, `kernel/crates/kernel-drt/tests/authority.rs` |
| `Auth-A2` | Delegation limits narrow monotonically along chains; `RiskClass` takes supremum. | Proved + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Befugnis/Grenze.lean`, `kernel/modell/Befugnis/Relation.lean`, `kernel/crates/kernel-load/tests/authority.rs` |
| `Auth-A3` | Chained actions never amplify direct rights without an escalation finding. | Proved + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Befugnis/Relation.lean`, `kernel/crates/kernel-drt/tests/authority.rs` |
| `Auth-A4` | No account holds conflicting start and answer roles across separated duties. | Proved + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Befugnis/Relation.lean`, `kernel/crates/kernel-drt/tests/authority.rs` |
| `Auth-A5` | Authority changes grant only rights that the distinct merger holds directly. | Proved + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Befugnis/Relation.lean`, `kernel/crates/kernel-drt/tests/authority.rs` |
| `Auth-A6` | In-process `CEL` row evaluation matches generated PostgreSQL RLS predicates. | Proved (atom) + Tested | `Lean 4`, `Aeneas`, `PG18` | `kernel/modell/Befugnis/Zeile.lean`, `kernel/beweis/Befugnis/Atom.lean`, `kernel/crates/kernel-shell/tests/rows.rs` |
| `Auth-A7` | Missing or empty authority context denies every read and action by default. | Proved (subject) + Tested | `Lean 4`, `PG18` | `kernel/modell/Befugnis/Relation.lean`, `kernel/crates/kernel-shell/tests/rows.rs` |
| `Auth-A8` | Run authority rows originate exclusively from states reachable in the state table. | Proved (soundness) + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Befugnis/Relation.lean`, `kernel/crates/kernel-drt/tests/authority.rs` |
| `Auth-A9` | `authorize` admits a call only under active state, row rule, limit, and window. | Proved on extracted code + `Kani` | `Lean 4`, `Charon`/`Aeneas`, `Kani` | `kernel/beweis/Befugnis/Pruefung.lean`, `kernel/modell/Bitvektor/Kern.lean`, `kernel/crates/kernel-core/src/authorize/proofs.rs` |
| `Auth-A10` | Principals and expired memberships never grant new rows or separation rights. | Proved (model) + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Befugnis/Relation.lean`, `kernel/crates/kernel-load/tests/authority.rs` |
| `R1` | Admitted `CEL` expressions evaluate totally and deterministically without type errors. | Proved + `Kani` + Tested | `Lean 4`, `Kani`, `wasm32v1-none` | `kernel/modell/Regeln/Auswertung.lean`, `kernel/modell/Regeln/Zulassung.lean`, `kernel/crates/kernel-core/src/cel/proofs.rs` |
| `R2` | Every recorded rule trace recomputes identically from source digest, date, and reads. | Proved + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Regeln/Auswertung.lean`, `kernel/modell/Regeln/Schichten.lean`, `kernel/crates/kernel-drt/tests/rules/layered.rs` |
| `R3` | Single-set first-match traces hold at most `len(Y) <= 64` entries. | Proved + Load Check | `Lean 4`, `kernel-load` | `kernel/modell/Regeln/Auswertung.lean`, `kernel/crates/kernel-load/src/rules.rs` |
| `R4` | Day-based rule-version and parameter selection stay unique and monotone. | Proved + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Regeln/Auswertung.lean`, `kernel/crates/kernel-drt/tests/rules.rs` |
| `R5` / `R5a` | Nine calendar/rounding functions and two IANA zone functions stay deterministic. | Tested + `Kani` (partial) | `kernel-drt`, `Kani`, `Z3`/`cvc5` | `kernel/modell/Regeln/Funktionen.lean`, `kernel/crates/kernel-core/src/functions/proofs.rs`, `kernel/crates/kernel-core/tests/zone.rs` |
| `R6` | Released rule tables hold zero coverage gaps, dead rules, or 64-bit overflows. | Decided | `Z3` `5.4.1`, `cvc5` `1.4.2` | `kernel/tools/pflichten/`, `kernel/crates/kernel-load/src/pflichten.rs`, `kernel/modell/Regeln/SymCompiler.lean` |
| `X1` / `X2` | Replay computes identical state from journal history; executed steps obey declarations. | Proved + `Kani` + Tested | `Lean 4`, `Kani`, `kernel-drt` | `kernel/modell/Lauf/Schritt.lean`, `kernel/crates/kernel-core/src/run/proofs.rs`, `kernel/crates/kernel-worker/src/main.rs` |
| `X3` | Runs respect `calls_per_run`, declared attempt caps, and the 128-event inbox limit. | Proved (3 bounds) + `Kani` | `Lean 4`, `Kani` | `kernel/modell/Lauf/Schritt.lean`, `kernel/crates/kernel-core/src/run/proofs.rs` |
| `X4` | Each effect passage executes at most once across crashes, retries, and SIGKILL. | Model checked + Tested | `Quint`/`TLC`, `kernel-sim`, `PG18` | `kernel/quint/wirkung.qnt`, `kernel/crates/kernel-sim/tests/batch.rs`, `make kill-pg` |
| `Plan-C1`–`C4` | Object owners stay disjoint; batch stages satisfy Bernstein commutativity; undeclared access fails. | Proved (`C2`–`C4`) + `Kani` + Tested | `Lean 4`, `Kani`, `kernel-core` | `kernel/modell/Plan.lean`, `kernel/crates/kernel-core/src/plan.rs`, `kernel/crates/kernel-core/src/link.rs` |
| `O1` | Committed records validate atomically at commit; journal histories stay linearizable. | Model checked + Tested | `Quint`/`TLC`, `kernel-sim` | `kernel/quint/commit.qnt`, `kernel/crates/kernel-sim/src/history.rs` |
| `I1` | Information-flow monitor enforces noninterference across confidentiality clearances. | Proved + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Fluss.lean`, `kernel/crates/kernel-core/tests/flow.rs` |
| `E1` / `E2` | Journal verifier detects tampered or dropped records under a trusted checkpoint head. | Proved (`E1`) + `Kani` + Tested | `Lean 4`, `Kani`, `kernel-drt` | `kernel/modell/Kette.lean`, `kernel/crates/kernel-core/src/record/proofs.rs`, `kernel/crates/kernel-sim/tests/restore.rs` |
| `Ledger-L1`–`L5` | Ledger floor, remainder, rest-cent bounds, and exact reversal hold on model. | Proved (model only) | `Lean 4` | `kernel/modell/Ledger.lean` |
| `F1`–`F4` | `Gate` combinators stay monotone, fail closed on errors, and enforce required rules. | Proved + Tested | `Lean 4`, `kernel-drt` | `kernel/modell/Gate.lean`, `kernel/modell/Gate/Kern.lean`, `kernel/crates/kernel-drt/tests/gate.rs` |
| `ENV` | Composed end-to-end envelope theorem over all kernel properties. | Not built | `Lean 4` (planned) | `kernel/modell/Huelle.lean` (not cut) |
| `P1` | Decision-model calibration bounds batch disagreement risk with integer table `b(n)`. | Statistical + Tested | Rust unit tests, `kernel-sim` | `kernel/crates/kernel-core/tests/ladder.rs`, `kernel/crates/kernel-sim/tests/ladder.rs` |

## B.4 Verified Proof and Source Breakdown

### Kernel Rust Line Budgets (`nexus_v2/kernel/budget.txt`)

`crates/build-rules` fails `make pre-ci` whenever any tracked workspace crate diverges from its declared line budget (`124,265` lines total; `Pure core` crates total `49,506` lines). The seventeenth Rust package, `crates/kernel-run`, stays excluded from `nexus_v2/kernel/Cargo.toml` and `budget.txt`.

| Crate or Tool | Directory | Role | Tracked Source Lines | Primary Responsibility |
|---|---|---|---:|---|
| `kernel-core` | `crates/` | `Pure core` (`no_std`) | 32,357 | Pure canonical JSON, `CEL`, rules, `DtNode`, authority, `authorize`, `Gate`, `step`, `scitt`, `merkle` |
| `kernel-load` | `crates/` | `Pure core` (`no_std`) | 17,149 | Declaration validation, `CEL` parser, `SMT` encoder (`pflichten`), SQL row-rule generator |
| `kernel-shell` | `crates/` | `I/O shell` | 31,517 | Nine port traits, `PG18` driver, Holds, leases, timers, `EpochSealer`, `ArcSwap`, checkpoints, replay export |
| `kernel-node` | `crates/` | `I/O shell` | 20,374 | 51-route HTTP Client API, JWT/`mTLS` authentication, `S3 WORM` blobs, adapter client |
| `reference-adapter` | `tools/` | Tool | 9,970 | `reference-adapter` and `schema-pg-adapter` `mTLS` `PG18` effect binaries |
| `kernel-keys` | `crates/` | `I/O shell` | 2,568 | Cell key list, Ed25519 signature verification, `WebAuthn` verification, fail-closed ML-DSA-44 framing |
| `pflichten` | `tools/` | Tool | 2,102 | Dual-solver `Z3` + `cvc5` release obligation runner and `pflichten.json` writer |
| `kernel-sim` | `crates/` | Test | 1,987 | Deterministic fault simulator (256 seeds) and journal linearizability history checker |
| `replay-verifier` | `tools/` | Tool | 1,494 | Off-host deterministic `kernel-core` replay verifier and `C2SP` witness cosigner |
| `build-rules` | `crates/` | Tool | 1,125 | Build guard that checks purity layers, deny lists, line budgets, feature IDs, and `TESTING.md` parity |
| `nexus-client` | `tools/` | Tool | 1,044 | Zero-internal-dep Client API library and `nexus-run` CLI built from `openapi.json` |
| `kernel-worker` | `crates/` | `I/O shell` | 954 | Isolated `wasmtime` child worker that runs `wasm-core/1` capability modules |
| `vocab-gen` | `crates/` | Tool | 621 | Generator that keeps `vocabulary.rs` identical to `vocabulary/kernel.ttl` |
| `decl` | `tools/` | Tool | 418 | Strict-subset YAML to `RFC 8785` canonical JSON converter |
| `kernel-drt` | `crates/` | Test | 332 | 50,000-seed `DRT` harness that compares Rust against the `Lean 4` oracle |
| `key-stand-in` | `tools/` | Test | 253 | In-memory test and example key stand-in service |

### Lean 4 Theorem Distribution (`nexus_v2/kernel/modell/` and `beweis/`)

| Module Group | Lean Files | Verified Theorems and Lemmas | `sorry` Count |
|---|---:|---:|---:|
| `modell/Regeln/` (`SymCompiler`, `Zulassung`, `Entscheidungsbaum`, `Bindung`, `Auswertung`, `Schichten`, `SchichtZeugen`, `Auswahl`, `Vorrang`, `Funktionen`) | 10 | 345 | 0 |
| `modell/Lauf/` (`Antwort`, `Schritt`, `Vieraugen`) | 3 | 123 | 0 |
| `modell/Befugnis/` (`Relation`, `UnitTree`, `Zeile`, `UnitSubject`, `UnitRule`, `Grenze`) | 6 | 122 | 0 |
| `modell/Bitvektor/` (`Kern`: 54, `Kalender`: 18, `Cel`: 12, `Pflichten`: 5; `73` use `bv_decide` reflection axioms, `16` simplify directly) | 4 | 89 | 0 |
| `modell/Gate/` (`Kern`) | 1 | 11 | 0 |
| `modell/` root modules (`Merkle`: 66, `Plan`: 18, `Fluss`: 13, `Kette`: 10, `Heilung`: 8, `Ledger`: 5, `Gate`: 2, plus 3 driver/oracle files) | 10 | 122 | 0 |
| **Total `modell/`** | **34** | **812** | **0** |
| `beweis/Befugnis/` (`Pruefung.lean`: 58, `Atom.lean`: 6) | 2 (+2 harness/extracted) | 64 | 0 |

### Bounded Model Checking (`Kani`) and Protocol Model Checking (`Quint` / `TLC`)

| Repository | Harness Location | Verified Proof Count | Mutation or Negative Controls |
|---|---|---:|---|
| `nexus_v2` | `kernel/crates/kernel-core/src/*/proofs.rs` (19 modules) and `kernel-load/src/row/sql/proofs.rs` | 44 | 56 planted mutant diffs in `kernel/kani/mutants/*.diff`; every mutant fails its harness |
| `nexus-workspaces` | `controller/crates/workspace-controller/src/kani_proofs.rs` (10), `workspace-model/src/kani_proofs.rs` (2) | 12 | Exhaustive 72-cell lifecycle transition totality and strict grace-period/RBAC bounds |
| `nexus_v2` (`Quint`) | `kernel/quint/{wirkung,commit,budget}.qnt` | 5 positive invariants (`X4`, `O1`, `Budget`, batch variants) | 8 known-bad variants fail `TLC`; 17 reachability witnesses verify non-vacuity |

## B.5 Pinned Toolchain, Solver, Container, and Commit-Pin Ledger

| Category | Component | Pinned Version | Authoritative Pin File |
|---|---|---|---|
| Rust & Wasm | Rust toolchain (`wasm32v1-none`, `wasm32-unknown-unknown`) | `1.99.1` | `nexus_v2/kernel/rust-toolchain.toml` |
| Rust & Wasm | `wasmtime` (`runtime`, `cranelift`, zero WASI/GC/threads) | `50.0.1` | `nexus_v2/kernel/README.md` |
| Formal Proofs | `Lean 4` and Mathlib | `v4.35.0` | `nexus_v2/kernel/modell/lean-toolchain` |
| Formal Proofs | `Aeneas` / `Charon` | `nightly-2026.11.09-5a392f4` / `0.1.315` | `nexus_v2/kernel/README.md` |
| Formal Proofs | `Kani` Rust Verifier | `0.68.0` | `nexus_v2/kernel/TESTING.md` |
| Formal Proofs | `Quint` / `Apalache` | `0.33.1` / `0.62.4` | `nexus_v2/kernel/TESTING.md` |
| `SMT` Solvers | `Z3` / `cvc5` (`linux/x86_64`) | `5.4.1` / `1.4.2` | `nexus-normen/SPEC.md`, `nexus_v2/kernel/TESTING.md` |
| IaC Toolchain | `OpenTofu` / `Terragrunt` / `Helm` / `kubectl` | `1.12.12` / `1.2.1` / `4.0.4` / `1.37.1` | `nexus_iac/tools/toolchain/versions.json` |
| IaC Toolchain | `crane` / `jv` / `otelcol-contrib` / `PyYAML` / `pip` | `0.22.1` / `6.0.3` / `0.164.0` / `6.0.3` / `26.3` | `nexus_iac/tools/toolchain/versions.json` |
| Cluster Runtime | `vCluster` / `Cilium` / `Argo CD` / `Karpenter` | `0.38.0` / `1.20.5` / `v3.6.1` / `1.15.0` | `nexus_iac/infra/spiegel/images.txt` |
| Isolation & Identity | `Kata` / `SPIRE` / `Keycloak` / `Forgejo` | `4.3.1` / `1.16.0` / `26.8.2` / `15.0.11` | `nexus_iac/infra/spiegel/images.txt` |
| Data & Gateways | `PG18` / `PgBouncer` / `agentgateway` / `oauth2-proxy` | `18.6` / `1.26.0` / `v1.7.0` / `v7.15.6` | `nexus_iac/infra/spiegel/images.txt` |

### Cross-Repository `nexus_v2` Commit Pin Matrix

Four sibling repositories and the `2026-11-27` live AWS probe reference distinct `nexus_v2` commits. Each pin serves a specific boundary, and full cross-repo convergence to `4b87c62` remains an open reconciliation item in Section B.6.

| Consumer Repository or Run | Pinned `nexus_v2` Commit | Chart or Binary Scope | Pin File and Current Status |
|---|---|---|---|
| `nexus_v2` baseline & `nexus_iac` contract | `4b87c62` | `kernel/deploy` `0.2.14`, 51 routes (includes `/v1/answer-typed`, `/v1/staging*`) | `nexus_iac/infra/host/chart/ci/kernel-contract/PIN.json`; verified offline, unprobed live on AWS |
| `nexus-enterprise` | `6dfcc9ce` | Build and test kernel handover binaries | `nexus-enterprise/kernel-commit`; `apps/bff` returns `501` on `/v1/answer-typed` until `nexus_v2#274` wiring |
| `nexus-normen` | `79cb9253` | `/opt/nexus-kernel/79cb9253.../{decl,pflichten}` solver binaries | `nexus-normen/SPEC.md:4`, `compiler/smt_runner.py:99`; open pin skew against pinned `4b87c62` |
| `nexus-workspaces` fixture | `4e0317d5` | Contract fixture (`kernel/deploy` `0.2.12`) | `nexus-workspaces/fixtures/kernel-contract/kernel-pin.json`; offline contract test fixture |
| `nexus_iac` `2026-11-27` AWS probe (`471c766`) | `125cc96f` | Live AWS EKS deployment (`kernel/deploy` `0.2.7`, `nexus-workspaces@93587201`) | `nexus_iac/docs/probe-runs.md:52`; only logged Stage-1 live AWS run |

## B.6 Explicit Unverified, Open, and Parked Boundaries

This section separates verified repository facts from open implementation gaps, unverified live cloud items, and parked designs:

- **Trusted `Charon`/`Aeneas` extraction (`nexus_v2`):** Extraction theorems in `beweis/` prove properties on extracted `Lean 4` definitions and trust the `Charon`/`Aeneas` translator.
- **Unbuilt kernel proofs (`nexus_v2`):** Envelope theorem `ENV`, checkpoint consistency proof `E2`, and exactness proofs for `R5` remain open. Cross-run `Auth-A9` limits and `X3` pause/resume bounds also remain open.
- **Hold v3 `WebAuthn` routes (`nexus_v2`, `nexus-enterprise`):** `kernel-shell` and `kernel-keys` test Hold v3 locally, while `kernel-node` exposes zero Hold v3 HTTP routes. Phase-1 `Werkbank` uses `reviewId` with zero `WebAuthn` step-up (`OD-UX-5`).
- **ML-DSA-44 verification (`nexus_v2`, `nexus_iac`):** `kernel-keys` carries `COSE_Sign1` `-48` framing, while `NoMlDsa44Verifier` fails closed until an admitted FIPS 204 crate enters. `infra/witness` verifies `ed25519` only and marks ML-DSA-44 as a proposal.
- **BFF typed-answer wiring and cross-repo pin skew (`nexus-enterprise`, `nexus-normen`, `nexus_iac`):** `nexus_v2@4b87c62` declares `/v1/answer-typed` and `/v1/staging*`, while `nexus-enterprise` pins `6dfcc9ce` and awaits BFF wiring (`nexus_v2#274`). `nexus-normen` pins `79cb9253` for `Pflichten` binaries, creating open pin skew against pinned `4b87c62`.
- **Parked and unbound `nexus-normen` items:** The zkVM half of `OD-NG-07`, `zkSoDProof`, BBS+, and `SMT-256` (`OD-NS-05`) stay parked. Store-1 DBSP (`OD-NS-06`), `HitPolicy::DefaultDag` (`OD-NS-02`), and offline attenuated tokens (`OD-NS-11`) also stay parked. `regelwerk-pflege` lacks a bound worker crate, and `normen-api`, `normen-intake`, `charts/normen`, and `PG18` drift-outbox delivery await the modular rollout.
- **Live KMS signing reconciliation (`nexus_iac`):** Step `4c` of the `2026-11-27` probe (`471c766`) verified live KMS Ed25519 `/v1/gate` and `C2SP` `/v1/checkpoint` signatures on `nexus_v2@125cc96f` (`probe-runs.md:59`). `nexus_iac/docs/SPEC.md:741` and `docs/testing.md:106` still carry stale unverified notes that need upstream cleanup.
- **Unverified live AWS components (`nexus_iac`, `nexus-workspaces`):** The `2026-11-27` probe omitted `nexus_v2@4b87c62` (`0.2.14`), `nexus-workspaces@891ff69`, `PgBouncer` `1.26.0`, and `pgbouncer-enterprise` (gated on `Adm-A9`). Live AWS runs also omit the three `rule_store` Sync hooks, cross-account `infra/witness` Wave-4 replay, and `Cilium` L7 chaining on EKS `1.36`. `aws_kms` `SPIRE` keys and live `probe-terminal`/`probe-desktop` runs also remain unverified live.
- **Main branch merge gate:** GitHub branch protection does not enforce merge rules automatically across the repositories. Coordinators enforce green CI checks and independent non-author reviews before every merge.
