# Chapter 02: Methods, Formal Techniques, and Why We Use Them

> **What This Chapter Covers**
>
> - **Verification pyramid:** Section 02.1 defines five strict verification claim levels across seven defense layers.
> - **Formal proofs and solvers:** Sections 02.2 through 02.5 pair `Lean 4`, `Aeneas`, `Kani`, dual-solver `SMT`, and 50,000-seed `DRT`.
> - **Provenance and database walls:** Sections 02.6 and 02.7 show how cryptographic evidence and `PG18` `FORCE RLS` stop tampering and leaks.
> - **Containment and neutral UI:** Section 02.8 details runtime containment, `Rule-1` neutrality, and six closed UI archetypes.
> - **Threat mapping:** Section 02.9 maps every method to its eliminated threat, rejected alternative, and enforcing repositories.

---

## 02.1 The Verification Pyramid and Claim Taxonomy

Enterprise automation fails when teams treat test passes as proof. One test checks only sampled inputs. It leaves unseen edges, crash races, and silent edits open. Nexus closes this gap with a seven-layer verification pyramid.

`nexus_v2` separates evidence into five strict claim levels:

- **Proved:** `Lean 4` (theorem prover) checks theorems on a model or extracted Rust with zero `sorry`.
- **Checked within bounds:** `Kani` (bounded Rust checker) checks compiled code over every input inside explicit bounds.
- **Model checked:** `TLC` (explicit-state checker) explores every reachable state of a finite `Quint` (protocol spec language) model and rejects bad variants.
- **Decided:** Pinned `Z3` (primary SMT solver) and `cvc5` (secondary SMT solver) decide rule obligations before the `Gate` (change gate) opens.
- **Tested:** Deterministic suites, 50,000-seed `DRT` (differential replay testing) runs, fault simulators, and live containers check concrete paths.

![Seven-layer Nexus verification pyramid from pure-core construction rules to runtime cryptographic certificates](../assets/fig-03-verification-pyramid.svg)

*Figure 03: Seven-Layer Nexus Verification Pyramid.*

The pyramid rises from `Pure core` (kernel pure crates) `no_std` limits (Layer 1) and `link` checks (Layer 2). Above them sit `SMT` (constraint solver) and `Lean 4` proofs (Layers 3–4), then `DRT` and `Kani` mutants (Layer 5). `Quint` models (Layer 6) and runtime certificates (Layer 7) cap the stack. Formal proof ends between `Pure core` functions and concurrent `I/O shell` (kernel I/O crates) state, where simulation and cryptographic journals take over.

Nexus rejects two shortcuts. First, Nexus never uses an unchecked LLM to judge compliance or authorize actions. Models stay outside the `Gate`, risk scoring, and rules, so `Mode C` (AI-free deterministic mode) keeps capabilities running. Second, Nexus rejects mock-only suites because mocks hide PostgreSQL 18 (`PG18`) lock races, `FORCE RLS` (forced row security) leaks, and solver timeouts.

---

## 02.2 Machine-Checked Proofs and Extracted Code: Lean 4 and Aeneas

`Lean 4` (`v4.35.0`) machine-checks the `Pure core` model in `nexus_v2`. The `modell/` package holds 34 files, 829 verified theorems, and zero `sorry`. `Modell.lean` checks 458 named `requiredTheorems` and rejects trivial `True` goals. All model theorems outside `Bitvektor.*` use only Lean's standard axioms: `propext`, `Classical.choice`, and `Quot.sound`.

The 829 `modell/` theorems split across four exact buckets in `kernel-core` (pure kernel core) and `kernel-load` (declaration loader):

- **Authority (`Befugnis/`, `Auth-A1`–`Auth-A10`, `A1-Admin`, `A5-v2`, 134 theorems):** `Compute` terminates and catches capability, unit, and admin DAG cycles. `A5` stays untouched alongside `A5-v2`, `B3A`/`B4` isolation, dynamic-unit monotonicity, and non-unit `row_rule` coverage (`Relation.lean:1415–1735`).
- **Rules and trees (`Regeln/`, `R1`–`R4`, 345 theorems):** Admitted `CEL` (rule expression language) trees evaluate totally. `Schicht` (normative layer) enforces `fest`, `mindestens`, and `hoechstens` bindings. Validated `DtNode` (decision-tree node) arenas match layered evaluation.
- **Runs, holds, gate, flow, and evidence (`Lauf/`, `Gate/`, and root modules, 261 theorems):** `Lauf` (capability run) replay reproduces identical state (`X1`–`X3`, `Plan-C2`–`C4`, `I1`, `E1`, `F1`–`F4`). Root modules add `Merkle` (66), `Heilung` (8), and `Ledger` (5), and `Lauf/Antwort.lean` (65 theorems) plus `Vier-Augen` guard Hold v3 answers.
- **Fixed-width bit vectors (`Bitvektor/`, 89 theorems):** Four files (`Kern` 54, `Kalender` 18, `Cel` 12, `Pflichten` 5) check bit-exact Rust integer models. Under the strict `Modell.lean` allowlist, 73 of those 89 theorems carry elaborated `bv_decide` reflection axioms (71 distinct axioms), while 16 discharge by simplification.

Hand-written Rust can still drift from a model. Nexus closes that gap on `kernel-core::authorize` with `Charon` (Rust MIR extractor, `0.1.315`) and `Aeneas` (MIR-to-Lean translator, `nightly-2026.11.09-5a392f4`). `Charon` extracts Rust MIR, and `Aeneas` writes `beweis/KernelCore.lean`. CI runs `make extract` and fails on any byte mismatch.

Sixty-four theorems in `beweis/Befugnis/` (`Pruefung.lean`: 58, `Atom.lean`: 6) prove properties over extracted code with zero `sorry`. `Beweis.lean` checks eight required theorems, such as `allow_sound`, `allow_in_force`, `allow_complete`, and `never_fails`. They prove `Auth-A9`: `authorize` admits calls only under an active state, valid row rule, limit, and dual-day membership window. That window pairs business day and recorded day, distinct from 180-day retention.

Machine-checked proofs catch specification bugs that manual reviews miss. During the `authorize` spike, `Lean 4` caught undefined refusal priority and missing call-subject binding. Honest limits apply: `beweis/` trusts the `Charon`/`Aeneas` translator, parsers stay on `modell/` plus `DRT`, and `ENV` and `E2` remain unbuilt ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).

---

## 02.3 Bounded Model Checking and Mutant Killing: Kani

`Kani` (`0.68.0`, with CBMC `6.11.0`) checks compiled Rust directly without a second model. Each harness marks inputs with `kani::any()` and checks every bit pattern up to `#[kani::unwind(n)]` bounds. Any panic, integer wrap, zero division, bad index, or failed assertion triggers a concrete counterexample.

Nexus runs 62 `Kani` harnesses across two repositories:

- **`nexus_v2` (47 harnesses):** `nexus_v2` harnesses check 20 `kernel-core` modules (adding `a1_admin_dag_rejects_cycles_and_self_loops`, `o27_limit_meet_never_widens`, and `a5_v2_grant_gate_enforces_invariants` in `authority/proofs.rs:13, 77, 107`) and `kernel-load/src/row/sql/proofs.rs`. Those harnesses check canonical integers, `DtNode` arena bounds, `RFC 9162` Merkle math, `authorize`, `A1-Admin`, `O27`, `A5-v2`, `CEL`, budgets, and `verify_chain`.
- **`nexus-workspaces` (15 harnesses):** `nexus-workspaces` harnesses check `workspace-controller` (11) and `workspace-model` (4). They check 72 `Stream` (team workspace) lifecycle cells, `K4` quiesce gating, backfill queues, RBAC scopes, and UTC buckets. They also verify `B3A` rebucketing locks and dynamic-unit `B3A`/`B4` bans (`kani_proofs.rs:450`).

Impossible preconditions can make a harness pass vacuously. Nexus blocks vacuous proofs with two CI rules:

1. Add a `kani::cover!` check to each harness.
2. Fail `make kani-mutants` if any of 59 diffs passes.

Mutant killing catches bugs that mock-only tests and blind fuzzers miss. Unit tests miss corners like `i64::MIN / -1` or `2^53 + 1`. `Kani` checks every 64-bit value inside its bounds, and `kani/check.sh` requires every `Pure core` file to list a harness or `clippy` exemption.

`Kani` stops at declared bounds. Deep `BTreeMap` trees, long strings, SHA-256 intrinsics, and recursive parsers exhaust solver RAM. Unbounded claims stay in `Lean 4`, while wide inputs run under `DRT`.

---

## 02.4 Dual-Solver SMT Verification Over Twelve Release Obligations

Normative rules change faster than kernel code. Human review of a `Regelwerk` (normative rule set) misses gaps, dead rows, and 64-bit overflows. Nexus rejects naive prose RAG and unchecked LLM evaluation because text retrieval cannot guarantee completeness or exact arithmetic.

`Pflichten` (release verifier in `tools/pflichten` and `compiler/smt_runner.py`) compiles rule tables into `SMT-LIB 2.6` scripts for `SMT` checks. CI checks the SHA-256 digest of two pinned external solver binaries before execution:

- **`Z3` `5.4.1` (`linux/x86_64`):** `Z3` runs with `rlimit=100000000` and a clock-free tactic (`simplify`, conditional `propagate-values`, `elim-uncnstr`, `smt`). This fixed tactic stops CPU load from flipping nonlinear proofs.
- **`cvc5` `1.4.2` (`linux/x86_64`):** `cvc5` runs with `--rlimit-per=2000000` and `--tlimit-per=120000` as an independent cross-check.

External processes keep C++ solver code out of the Rust workspace and `cargo-deny`.

`Pflichten` enforces **twelve `SMT` release obligations** plus one static manifest check (`PF-S9` `nutzung`):

- **Nine `Kind` variants (`PF-01`–`PF-09`):** `luecke` (`Gap`), `tote-regel` (`Dead`), `ueberlauf` (`Overflow`), `mehrdeutig` (`Ambiguity`), `nachbedingung` (`PostContract`), `bereichs-aequivalenz` (Ob. 10), `entscheidungs-abdeckung` (Ob. 11), `parametrische-huelle` (Track 6 `QF_LIA`), and `profil-monotonie` (`Relax_F(E_high)`).
- **Three cross-table query builders (`PF-10`–`PF-12`):** `stack_queries` (layered `gesetz`–`vertrag` stack), `coupled_diamond_queries` (coupled multi-table DAG), and `interface_skew_queries` (two-date producer-to-consumer schema and gap skew, `HIGH-02`).
- **One static baseline check outside `SMT` (`PF-S9`):** `nutzung` (Ob. 9) rejects dead states, unread types, and unused fields without invoking solvers.

[Chapter 04 §04.3](04-kernel-rules-obligations-and-persistence.md#043-the-twelve-smt-release-obligations-and-dual-solver-parity) defines the canonical table for `PF-01`–`PF-12` and `PF-S9`. Every `SMT` obligation obeys a fail-closed polarity matrix (`O9`). **Safety** obligations pass only when both solvers return `unsat`. **Witness** obligations pass only when both return `sat` and `kernel-core::rules::evaluate` confirms the witness. Any `unknown`, timeout, disagreement, or unconfirmed witness yields `offen`. Gate rule `beweis-pflichten` demands `evidenz.pflichten.offen == 0` with zero waivers.

Two guards protect the solver boundary. First, `encoderProofStatus` (`OD-NS-10`) stamps obligations `lean-proved` (`Regeln/SymCompiler.lean`, 103 theorems over `QF_LIA`, linear integer logic) or `drt-tested` (such as `datum.*`). Fast-path Track 6 envelopes reject `drt-tested` tables fail-closed. Second, the four-level `DSSE` (signing envelope) proof cache (`Level 1–4`, `OD-NG-06`, using `RFC 8785` SHA-256 digest keys) requires 2-of-2 Ed25519 signatures from isolated CI provers.

---

## 02.5 Differential Replay Testing and Protocol Simulation

Where `Aeneas` cannot extract Rust, bugs can split production code from `Lean 4`. `kernel-drt` (differential test harness) closes that gap with 50,000-seed Differential Replay Testing (`DRT`).

`kernel-drt` compiles `modell/` into an oracle (`modell/.lake/build/bin/orakel`). A SplitMix64 generator sends 50,000 seeded inputs per function to Rust and the oracle over JSON lines. The harness checks exact parity on values, traces, conflicts, and errors. `DRT_SEED=<n>` replays any failure identically.

`DRT` covers every `Pure core` surface outside `authorize`. Rule suites check `evaluate`, `regeln.schichten`, `DtNode` `regeln.familie`, `regeln.smt_encode`, `CEL` admission, and nine calendar or rounding functions. Core suites check `compute`, `gate`, `classify`, `step`, `pending`, row `holds`, `heal::step`, `plan`, `hold`, `flow`, and `verify_chain`.

Every `DRT` suite kills planted mutants. Four `DtNode` mutants test stratum order (`CRIT-11`), parameter checks (`CRIT-12`), hoisting (`HIGH-03`), and subordinate majors (`CRIT-13`). Another mutant stamps `datum.*` falsely as `lean-proved`.

Concurrent `I/O shell` drivers race over `PG18` and adapters, so Nexus adds two protocol methods:

- **`Quint` (`0.33.1`) and `TLC`:** Three models (`wirkung.qnt`, `commit.qnt`, `budget.qnt`) check five invariants (`X4` at-most-once effects, `O1` atomic commits, `Budget` ceilings). Eight bad variants fail, and 17 reachability witnesses verify non-vacuity.
- **`kernel-sim` and SIGKILL drills:** `kernel-sim` (fault simulator) injects lost acknowledgements, delays, and crashes across 256 seeds and checks linearizability. `make kill-pg` kills live drivers with `SIGKILL` over `PG18` with zero duplicate effects.

---

## 02.6 Cryptographic Provenance and Tamper-Evident Evidence

Auditors must verify completed runs without trusting live databases. Nexus chains five cryptographic standards over `RFC 8785` (canonical JSON spec) integer-only JSON (`±2^53`). `decl` (declaration compiler) converts YAML into canonical JSON so Rust, Python, Go, and `Lean 4` compute identical SHA-256 digests.

Five controls protect evidence:

- **Ed25519 `DSSE` envelopes:** Rule releases, 2-of-2 proof-cache entries, `OSCAL` (control catalog schema, `1.2.3`) templates, and `rule_store` writes carry Ed25519 signatures. Production checks reject synthetic keys and enforce witness timestamps plus `revoked_after` lists.
- **Hash chains and `RFC 6962` trees:** Each record links to `prev` and enters an `RFC 6962` SHA-256 Merkle tree. Inclusion proofs bind each `GovernanceStateRoot` leaf to a root, and consistency proofs confirm append-only growth.
- **Three-line `C2SP` checkpoints:** `Checkpoint::note` emits strictly three LF lines (origin, size, base64 root) with zero extension lines. Off-host `replay-verifier` (`infra/witness`) embeds `kernel-core` to replay journals before cosigning under monotonic state persistence. `kernel-keys` verifies Ed25519 and carries `COSE_Sign1` `-48` ML-DSA-44 framing. `NoMlDsa44Verifier` fails closed until an admitted FIPS 204 crate enters, and `infra/witness` verifies `ed25519` keys only ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).
- **`RFC 9943` `SCITT` lineage:** `Pure core` `kernel-core/src/scitt.rs` encodes deterministic CBOR (`RFC 8949`) and `COSE_Sign1` receipts (`RFC 9052`, `RFC 9942`, `RFC 9943`). `lineage_verifier.py` verifies `DecisionLineageProof/v1` offline.
- **`S3 WORM` locks:** `kernel-node` writes blobs with S3 Object Lock (`COMPLIANCE` 365 days on `prod`), `If-None-Match: *`, and `x-amz-checksum-sha256`. Every read verifies SHA-256 and raises `blobs-tamper-detected` on corruption.

This chain replaces mutable logs and unsigned rows. Even a rogue admin cannot rewrite history without breaking Merkle consistency and witness signatures. Probe step `4c` (`2026-11-27`) verified live AWS KMS Ed25519 signing on `nexus_v2@125cc96f`. Current `0e625a6` and cross-account `infra/witness` Wave-4 replay await live verification ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).

---

## 02.7 Database Defense-in-Depth and Zero-Oracle Isolation

`Bestand` (enterprise store) and `rule_store` (normative `PG18` database) hold sensitive contracts across five `DataClass` levels (`public` to `besonders`). Typical services rely on SQL `WHERE` filters, unsealed views, or shared admin accounts. Those shortcuts fail when a query drops a filter or a pool keeps stale state.

Nexus enforces four `PG18` (`18.6`) walls across `nexus-normen`, `nexus-enterprise`, and `nexus_v2` (`schema-pg-adapter`):

- **100% `FORCE RLS` and zero `BYPASSRLS`:** All 28 `rule_store` tables (10 Slice 1, 18 Track 6) enforce `ENABLE ROW LEVEL SECURITY` and `FORCE RLS`. Child partitions enforce identical locks under `NOLOGIN` owners, and `pg_auth_members` audits block `BYPASSRLS` or `SUPERUSER` grants on managed `rule_store` roles.
- **`BINDING_V2` HMAC-SHA-256 seals:** Transaction-mode `PgBouncer` (PG18 connection pooler, `1.26.0`) sets `max_prepared_statements = 0`, while client drivers (`schema-pg-adapter`, `normen-ingest`) set `statement_cache_capacity(0)`. `BINDING_V2` binds a five-field transaction string (`pid`, postmaster start, transaction start, read-only state, caller role) to a sealed JSON context. That JSON holds `tx_nonce` (at least 128 bits), `active_epoch`, and `30`-second expiry `(proposal)`. `siegel.decode_ctx` checks that seal inside a `PG18` `InitPlan`, and stale seals return zero rows.
- **The `evaluation_source = false` wall:** Eight Store-1 normative tables in `rule_store` enforce `CHECK ("evaluation_source" = false)` plus cross-database `CONNECT` revocation. That database also hosts ten Store-3 `vertrag` tables (Chapter 08). `kernel-node` evaluates rules strictly from signed Store-2 shards in lock-free `ArcSwap` snapshots, never from an RLS view.
- **`CRIT-07` zero-oracle defense:** An RLS-filtered `Tarifvorrang` (collective precedence under `§ 77 Abs. 3 BetrVG`) check hides restricted tariffs and approves void agreements. Nexus runs compliance guards in CI and Gate over the full signed Store-2 closure. Restricted conflicts emit only `{"status": "conflict_in_restricted_scope", "escalation_role": "tarifabteilung"}`. Tenant-scoped SHA-256 or HMAC keys and zero secondary `UNIQUE` or `FOREIGN KEY` constraints block existence oracles.

One limit stays explicit: row security guards runtime roles, not a cloud superuser with physical disk access.

---

## 02.8 Runtime Containment and Domain-Neutral User Interfaces

Proofs and database walls cannot stop untrusted parsers from leaking secrets or chat widgets from forging approvals. Nexus adds five containment layers plus strict UI rules.

### Five Runtime Containment Layers

- **`SPIFFE` `mTLS` identities:** `SPIRE` (`1.16.0`) rotates X.509-SVID certificates (`spiffe://<trustDomain>/...`). Workload-to-workload hops that carry no human bearer token use TLS 1.3 `mTLS` across `kernel-node`, `schema-pg-adapter`, `intake-broker`, `dokument-leser`, and `agentgateway` (`v1.7.0`). Restricted services reject `/stream/*` callers fail-closed.
- **`seccomp-bpf` zero-egress workers:** `normativ-leser` (zero-egress extractor) installs a safe-Rust `seccomp-bpf` (Linux syscall filter) filter across all threads on Linux. Socket, `io_uring`, `ptrace`, `mount`, `bpf`, `keyctl`, or x32 syscalls kill the worker with `SIGSYS`. Python extractors add PEP 578 `sys.addaudithook`, and Go `dokument-leser` enforces AST zero-egress gates.
- **`wasm-core/1` sandboxes:** `kernel-worker` spawns a child process with empty environment and zero extra descriptors. `wasmtime` (`50.0.1`, zero WASI, GC, threads, or SIMD) runs zero-import Rust modules under NaN canonicalization. Kernel defaults cap calls at 16 pages, 100,000 fuel, and 250 ms. `nexus-enterprise/workers/carriers.yaml` overrides those caps to 64 pages, 20,000,000 fuel, and 1,000 ms (proposal; Chapter 05), while pure tables use `dispatch/1`.
- **`Kata` microVMs and `vCluster`:** Sandboxed Streams (`synth-normal`, `synth-vertraulich`), OCR workers, and terminal pods run on `Kata` (`4.3.1`, `kata-clh-runtime-rs`). Missing handlers fail closed (`FailedCreatePodSandBox`) without `runc` fallback. `vCluster` (`0.38.0`), `Cilium` (`1.20.5`), and 17 host `CEL` admission policies (`Adm-A1`–`A8`, `delivery-secrets`, `Adm-A9`, scheduler, gateway budget) seal each `Stream`.
- **`COOP`/`COEP` `Unkernel` desktops:** `Hybrid Desktop` (browser Linux desktop) serves `Unkernel` (browser Wasm Linux) with `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Embedder-Policy: require-corp`, `Cross-Origin-Resource-Policy: same-origin`, and strict split CSP. `Wisp` (binary WebSocket mux) routes streams strictly to the caller's bound `Kata` pod.

### Rule-1 Domain Neutrality and Six Closed UI Archetypes

Two interface rules keep universal platform code clean and safe:

- **`Rule-1` neutrality:** `kernel-core`, `kernel-node`, `BFF` (Go web backend), `Werkbank` (enterprise web app), and `MCP` (`apps/mcp`) hold zero hardcoded enterprise, capability, role, or domain names. CI guards (`make guard`, `rule1_test.go`, Vitest checks) fail on any leak.
- **Six closed UI archetypes (`OD-UX-6`):** Arbitrary agent HTML or React code opens paths for spoofing and XSS. `Werkbank` and `MCP` Apps route strictly inside `ui://nexus/archetypes/nexus-shell@v1` with zero `customChild` escapes across six archetypes:
  1. `nexus-data-table@v1`: Sortable table with OWASP formula-neutralized CSV export.
  2. `nexus-editable-grid@v1`: Period entry across primary and secondary stream groups.
  3. `nexus-typed-form@v1`: Schema-driven form with human units and edit-invalidated `preparedToken`.
  4. `nexus-document-dropzone-diff@v1`: Offline upload (`<= 10 MiB`, `<= 16` files) with field diffs.
  5. `nexus-approval-inbox@v1`: Read-only decision queue with zero inline approve or reject controls.
  6. `nexus-timeline-detail@v1`: Bitemporal attributes and chronological run history.

Unknown archetype IDs fail closed through an ErrorBoundary. `Normen-Linse` (effective norm lens) composes strictly `timeline-detail`, `data-table`, and `document-dropzone-diff` with `evaluationSource === false`. `kernel-node` exposes six live Hold v3 `WebAuthn` routes (`UV=true`, direct-from-kernel `WYSIWYS` delta) behind `nexus_channel == "first-party"`. `Werkbank` enforces neutral defaults with mandatory reject or rework reasons (Chapters 03 and 06).

---

## 02.9 Method-to-Threat Mapping and Cross-Repository Connections

Each method eliminates one threat class across the five repositories:

| Method or Technique | Threat or Failure Mode Eliminated | Rejected Alternative | Enforcing Repositories |
|---|---|---|---|
| `Lean 4` (829; `458` required) + `Aeneas` (64) | Spec drift, privilege escalation, `A1-Admin` cycles, precedence bugs | Manual review, sampled tests | `nexus_v2` |
| `Kani` (62 proofs: `47 + 15`) + 59 mutants | Panics, integer wrap, `DtNode` OOB, `O27`/`B3A` drift, vacuous proofs | Mock-only tests, blind fuzzers | `nexus_v2`, `nexus-workspaces` |
| Dual-solver `SMT` (12 obligations + `PF-S9`) | Rule gaps, dead rows, overflows, solver flake | Naive prose RAG, single solver | `nexus_v2`, `nexus-normen` |
| 50,000-seed `DRT` + `Quint` / `kernel-sim` | Rust drift, duplicate effects, torn commits | Hand-made mocks, raw retries | `nexus_v2` |
| `DSSE` + `C2SP` + `RFC 6962` + `SCITT` + `S3 WORM` | Silent log edits, split views, forged provenance | Mutable logs, unsigned JSON | `nexus_v2`, `nexus-normen`, `nexus_iac` |
| `FORCE RLS` + `BINDING_V2` + `LOGGED` nonces + `CRIT-07` | Pool bleed, nonce loss, owner bypass, void rule approval | Unsealed views, `UNLOGGED`, `BYPASSRLS` | `nexus-normen`, `nexus-enterprise`, `nexus_v2` |
| `SPIFFE` + `seccomp-bpf` + `wasm-core/1` + `Kata` + `COOP`/`COEP` | Exfiltration, lateral hops, kernel escape, origin leaks | Shared origins, bare `runc` | All 5 repos |
| `Rule-1` + 6 archetypes + Hold v3 `WebAuthn` + `DPoP` | Agent UI injection, approval forgery, token replay, domain coupling | Free-form UI, chat approvals | `nexus-enterprise`, `nexus_v2` |

These eight groups form one contract chain across all five repositories. `nexus_v2` proves `kernel-core`, runs `Pflichten`, isolates `wasm-core/1`, persists Store-2 `AuthEpoch`, and emits `SCITT`/`C2SP` evidence. `nexus-normen` runs pinned `decl` and `pflichten`, seals `rule_store`, enforces `CRIT-07` redaction, and binds `normen-api` live to `e_auth`. `nexus-enterprise` wires all 22 bound capabilities (`4` `dispatch/1`, `18` `wasm-core/1`), `schema-pg-adapter`, `intake-broker`, `dokument-leser`, `BFF`, `MCP` (`DPoP`, standing-only OBO), and `Werkbank` (`HoldV3WysiwysModal`, 5-tab `/mitglieder`). `nexus-workspaces` isolates Streams with `vCluster`, 15 `Kani` proofs, `B3A` partition locks, `Kata` microVMs, and `COOP`/`COEP` `Unkernel`. `nexus_iac` declares `OpenTofu`, `SPIRE`, `Cilium`, `PgBouncer`, 9-field Store-2 `authorityStore`, `S3 WORM`, and off-host `infra/witness` verifiers.

---

## Key Takeaways

- **Separate every claim level:** Keep `Proved`, `Checked within bounds`, `Model checked`, `Decided`, and `Tested` distinct.
- **Kill planted mutants in CI:** Make every `Kani` harness, `kernel-drt` suite, and `Quint` model reject planted faults.
- **Enforce dual-solver zero waivers:** Release rules only when `Z3` `5.4.1` and `cvc5` `1.4.2` agree (`evidenz.pflichten.offen == 0`).
- **Keep views off evaluation paths:** Pair `evaluation_source = false` on Store-1 tables, `FORCE RLS`, `BINDING_V2`, and `CRIT-07` redaction.
- **Layer runtime containment:** Combine `SPIFFE` `mTLS`, `seccomp-bpf`, `wasm-core/1`, `Kata` microVMs, and `COOP`/`COEP` `Unkernel`.
- **Lock human interfaces:** Enforce `Rule-1` neutrality, six closed UI archetypes, and `isolatedConfirmationOrigin` inside first-party `Werkbank`.
