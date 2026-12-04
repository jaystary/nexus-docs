# Chapter 01: What Nexus Is and What It Does

> **What This Chapter Covers**
>
> - **End-to-end execution:** This chapter traces how Nexus runs regulated work with deterministic rules, human approvals, and cryptographic proof.
> - **Four-tier ownership and planes:** Section 01.2 defines the `k:`, `fleet:`, `ex:`, and Tier-4 boundaries plus four separated runtime planes.
> - **Data, state, and trust:** Section 01.3 details journal-folded runs, four-layer norm precedence, `OD-NS-09` terms, and live per-step authorization.
> - **Methods and rejected alternatives:** Section 01.4 contrasts Nexus against unchecked LLMs, naive RAG, unsealed views, shared origins, and mock-only tests.
> - **Invariants and composition:** Sections 01.5 and 01.6 summarize verified proof bounds and show how five repositories compose without circular dependencies.

---

## 01.1 What Nexus Is and What It Does

Regulated enterprises run payroll, contracts, and approvals under legal, collective, operational, and contract rules. Auditors ask three questions: who approved a change, which rule version applied, and what facts entered the decision.

Standard stacks fail that test. Code scatters rules across services, database views, and web forms. Workflow servers hide state in mutable tables. Large language models (LLMs) add a fourth risk: probabilistic outputs drift across retries, invent fields, and leak sensitive rows.

Nexus solves this problem as a deterministic execution platform. A universal Rust kernel (`nexus_v2`) sits at the center. The kernel runs capabilities as state machines, evaluates rules, checks access rights, and writes an append-only PostgreSQL 18 (`PG18`) journal. AI models and humans act only as bounded participants outside that core.

Trace one case end to end: a contract deadline check (`vertragsfrist`). Work enters through three controlled paths:

1. A person starts a run in `Werkbank` (enterprise web app) through `BFF` (Go web backend).
2. `schedule-ticker` (schedule runner) triggers a `Zeitplan` (recurring schedule) through the kernel inbound event route.
3. `intake-broker` (upload broker) checks files, calls `dokument-leser` (document parser), saves text, and starts a run.

`kernel-node` (kernel HTTP server) verifies caller identity before reading the body. It derives `Task` (accounting unit) `c-vertragsfrist` and appends `lauf.begonnen`. That chain defines one `Lauf` (capability run) of one pinned capability version.

`kernel-shell` (kernel I/O shell) folds the chain through `Pure core` (kernel pure crates) `kernel-core` (`#![cfg_attr(not(test), no_std)]` outside tests). `kernel-core` derives the next step from journal history alone. Neither queues nor Kubernetes hold run state.

Each step calls one capability carrier:

- **`dispatch/1` (table carrier):** `kernel-core` interprets a pure JSON state table in process with zero foreign code.
- **`wasm-core/1` (Wasm capability carrier):** `kernel-worker` (Wasm worker host) runs a zero-import WebAssembly module under `wasmtime` (Wasm runtime) fuel, memory, and time caps.

The kernel guards every instruction. `read` fetches one row from `Bestand` (enterprise store) through `schema-pg-adapter` (Bestand PG18 adapter). `evaluate` runs a `Regelwerk` (normative rule set) inside `kernel-core`. An optional `agent-step` requests a bounded proposal under declared policy.

When a case needs human judgment, the capability emits `ask`. `kernel-shell` opens a `Hold` (approval pause) in `Werkbank`. Only an authorized role answers it. `Vier-Augen` (four-eyes rule) blocks the starter so another person answers.

Before any write runs, the `Lauf` passes the `Gate` (change gate). The `Gate` assigns `RiskClass` `0` to `3`, checks rules, and writes a signed record. When the `Gate` opens, `kernel-shell` calls `schema-pg-adapter` with that receipt. The adapter verifies the receipt over `SPIFFE` (workload identity spec) `mTLS` (mutual TLS), enforces `FORCE RLS` (forced row security), and commits.

Finally, `kernel-shell` seals journal prefixes into `C2SP` (checkpoint format) checkpoints and exports blinded `SCITT` (transparency receipt spec) lineage proofs. `nexus_iac/infra/witness` declares off-host `replay-verifier` (off-host replay verifier) stacks for Wave-4 cosigning ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).

---

## 01.2 The Four-Tier Ownership Contract and Separated Planes

Two hard rules stop architectural coupling. First, a four-tier ontology contract assigns every concept to one `Tier` (ownership tier). Second, four runtime planes isolate Authority, Storage, Execution, and Presentation.

![Four-tier ownership contract, five-repository DAG, and separated runtime planes](../assets/fig-01-four-tier-architecture.svg)

*Figure 01: Four-Tier Ownership Contract, Five-Repository DAG, and Runtime Planes.*

Figure 01 shows how four ontology tiers stack from kernel primitives to installation bindings. Each repository imports strictly toward the kernel root (`nexus_v2`) and forbids reverse dependencies. Below the stack, four planes isolate access checks, storage, execution, and presentation.

### The Four-Tier Ownership Contract

Nexus models its vocabulary in `RDF` (ontology graph format) 1.1 Turtle and validates every graph against closed `SHACL` (graph shape validator) profiles:

| Tier | Namespace | Owner | Owned Concepts | Boundary Rule |
|---|---|---|---|---|
| **Tier 1: Kernel** | `k:` (`RDF` + `SHACL`) | `nexus_v2` (`kernel.ttl`) | Record shapes, `ChangeKind`, `Mode`, `LinkKind`, `InstructionKind` | Never names an enterprise, `Factory`, `Stream`, capability, or role |
| **Tier 2: Platform** | `fleet:` (`RDF` + `SHACL`) | `nexus-workspaces` (`platform.ttl`) | `Factory` (name), `Stream`, `Task`, `BindingAdapter`, `DataClass`, `UsageKind` | Never declares `k:` terms, run states, `Cell`, or `ex:` types |
| **Tier 3: Enterprise** | `ex:` (`RDF` + `SHACL`) | `nexus-enterprise` (`ontologie/`) | Domain types, `SHACL` shapes, domain actions, data classes, rule inputs | Never declares `k:` or `fleet:` terms; never names an installation |
| **Tier 4: Installation** | YAML (`workspaces/v1`) | Installation Git repo | `installation.yaml`, `streams/*.yaml`, `enterprise/<name>.yaml`, accounts, adapters | Never enters `nexus_v2`, `nexus-workspaces`, or `nexus-enterprise` |

One kernel serves independent enterprises without code forks. A second enterprise builds its Tier-3 `ex:` repo over Tiers 1 and 2. `generator/guard` in `nexus-enterprise` fails CI if Tier-4 names leak into Tier-3 files. `vocab-gen` builds `vocabulary.rs` from `kernel.ttl` and fails `make pre-ci` on drift.

### Separation of Authority, Storage, Execution, and Presentation

Nexus splits runtime duties across four disjoint planes:

1. **Authority Plane:** `kernel-core` computes access relations and checks each step live. `kernel-keys` (key verification crate) verifies Ed25519 signatures. `Keycloak` (identity server) in `Zentrale` (shared service layer) issues audience-scoped `OIDC` (identity protocol) tokens. Neither `BFF` nor agents decide access.
2. **Storage Plane:** `kern.journal` (append-only journal) holds control state in `PG18`. `S3 WORM` (immutable storage) holds blobs by digest. `Bestand` sits behind `FORCE RLS`. `rule_store` (normative `PG18` database) enforces `evaluation_source = false` on eight normative tables to block direct evaluation reads.
3. **Execution Plane:** `kernel-node` runs `Lauf` steps over `dispatch/1` and `kernel-worker`. `workspace-controller` (Stream host controller) runs workloads in `vCluster` (virtual cluster) `Stream` (team workspace) namespaces on `Kata` (micro-VM runtime) or `shared` pools. `agentgateway` (MCP ingress proxy) injects egress secrets so kernels hold zero keys.
4. **Presentation Plane:** `Werkbank` (`Normen-Linse`, `Lattice`), `BFF`, `MCP` (agent tool protocol), and the `PKCE` (login code proof) CLI project live reads with zero shadow state.

---

## 01.3 Core Data, State, and Trust Models

Every Nexus decision rests on an explicit data model, a replayable state model, and a fail-closed trust model.

![End-to-end request paths, authority checks, and cryptographic evidence chain](../assets/fig-02-request-and-authority-flow.svg)

*Figure 02: End-to-End Request Paths, Authority Checks, and Cryptographic Evidence Chain.*

Figure 02 traces two separate authenticated ingress lanes into `kernel-node`. Browser traffic enters through `apps-login` (browser login gateway) into `BFF`. Agent and CLI traffic enters through `agentgateway` into `apps/mcp` and `BFF`. Three checks guard that path: `OIDC` audience exchange, live `authorize` in `kernel-core`, and receipt checks at `schema-pg-adapter`. Committed records feed signed `C2SP` checkpoints and off-host replay checks.

### Canonical Cross-Repository Terminology (`OD-NS-09`)

Decision `OD-NS-09` disambiguates five overloaded terms while live `PG18` table names stay intact:

| Term | German Term | Scope and Meaning |
|---|---|---|
| `Principal` | `Akteur` / `Normadressat` | Human account, `SPIFFE` workload, or run principal that acts under declared rights. |
| `GovernedSubject` | `Regelungsgegenstand` | Staff case, contract, SLA, service, or asset that receives a rule decision. |
| `OrgUnit` | `Organisationseinheit` | Acyclic org-tree node, distinct from metering units (`mcpu-s`) and release pointers. |
| `DataClass` | `Dateneinstufung` | Five-level lattice: `public < normal < vertraulich < streng-vertraulich < besonders`. |
| `RiskClass` | `Risikoklasse` | Four-level blast-radius scale (`0` to `3`) that the kernel computes at the `Gate`. |

All declarations enter the kernel as canonical `RFC 8785` (canonical JSON spec) integer-only JSON. Authors write strict YAML, and `decl` (declaration compiler) refuses anchors, aliases, duplicate keys, floats, and ambiguous scalars. Every language computes identical SHA-256 digests.

### Journal-Folded State Model

`kern.journal` holds the sole truth for control state. Each record carries `seq`, `chain`, gapless `chain_seq`, `key`, `prev`, and `digest`. Records store names, digests, and counts up to 8,192 characters. Payloads live in `S3 WORM` blobs.

Two `Pure core` functions drive every `Lauf`:

- `step(state, record) -> Result<State, StepError>` folds one record into run state.
- `pending(state) -> Vec<Effect>` lists the next actions for stateless `kernel-shell` drivers.

Any `kernel-node` replica recovers from `SIGKILL`: it reads the chain and refolds from record 1. `lauf.begonnen` pins `step_version`, and `now` comes strictly from recorded timestamps.

### Four-Layer Precedence and Compiled Decision Trees

Normative rules obey four strict `Schicht` (normative layer) levels from highest authority to lowest:

`gesetz` (statute) > `tarif` (collective agreement) > `betrieb` (works agreement) > `vertrag` (contract)

Lower layers narrow higher layers through bindings (`fest`, `mindestens`, `hoechstens`) or signed opening corridors (`Relax_F`, relaxed envelope). Lower rules never break non-derogable statutes. Cross-namespace `governsFamily` pins link rule families by `(family, major)` and reject cycles.

`kernel-core` compiles rule tables into packed 16-byte `DtNode` (decision-tree node, `#[repr(C, u8)]`) arenas. `Lean 4` (theorem prover) proves that `DtNode` walks match sequential evaluation (`Regeln/Entscheidungsbaum.lean`). `kernel-shell` swaps `InstalledIndex` (compiled capability index) and `RuleDirectory` (compiled rule directory) snapshots through lock-free `ArcSwap` (lock-free pointer) pointers so readers never block.

### Trust, Authority, and Bi-Temporal Separation

Nexus separates transaction-time normative snapshots from live authority checks:

- **Pinned run snapshot:** `lauf.begonnen` pins capability and rule digests. New releases never alter open runs.
- **Live per-step authorization:** `kernel-core::authorize` checks every `read`, `read-all`, `act`, `use`, and `agent-step` against the active state (`Auth-A9`).
- **Windowed memberships and `OrgUnit` trees:** Memberships expire on configurable windows (180 days default). `kernel-core` computes acyclic `OrgUnit` subtrees and emits matching `PG18` `FORCE RLS` SQL (`Auth-A6`).
- **Live Hold v3 `WebAuthn` and channel wall:** `kernel-node` exposes six Hold v3 `WebAuthn` (hardware browser auth) routes behind `nexus_channel == "first-party"`. Those routes enforce `require_uv = true` and direct-from-kernel `WYSIWYS` delta signing. `Werkbank` enforces neutral defaults and mandatory reject or rework reasons (Chapters 03 and 06).
- **Workload identity:** Services present rotating `SPIFFE` X.509-SVID certificates from `SPIRE` (workload identity server). `kernel-node` rejects any request that carries both `OIDC` and `mTLS` (`caller-both`).

---

## 01.4 Architectural Methods and Rejected Alternatives

Nexus replaces probabilistic LLM-only workflows with deterministic execution. An LLM in the control loop fails regulated audits. Outputs drift, prompt injections hijack tools, and no proof bounds damage.

Deterministic `kernel-core` code controls transitions, access checks, `Gate` verdicts, and effects. Models enter through two bounded ports:

1. **`AgentTemplate` (`agent-step`):** Templates lock `werkzeuge: []` (zero tools) and `maxRiskClass: 0`. Load-time `effect_path` checks block paths from agent states to `act`, `use`, or `batch`.
2. **`DecisionQuestion` (`decision.Ask`):** Models climb a journaled ladder (`draft`, `shadow`, `proposes`, `decides`). Integer table `b(n)` calibrates each batch. Models never enter the `Gate`, risk classifier, or statutory rules, and never decide legal outcomes for persons.

Every capability supports `Mode C` (AI-free deterministic mode). Operators set `Mode C` manually, or the outage latch sets it after model-port failures. `kernel-shell` skips model calls and writes `agent-step-skipped` (`mode-c`). Runs finish through rules and `Hold` queues. Rule `W10` removes hosted models from any `Stream` at `DataClass` `vertraulich` or higher.

### Why Nexus Rejects Five Common Alternatives

| Rejected Design | Failure Mode | Nexus Method |
|---|---|---|
| **Naive RAG** | Flat chunks drop exceptions, lose dates, and invent citations. | Zero-egress `normativ-leser` (`seccomp-bpf`), `OSCAL` 1.2.3, `DSSE`, dual-solver `Pflichten` (`Z3` + `cvc5`). |
| **Unchecked LLM agents** | Prompt injection causes bad writes; retries diverge; outages halt work. | Deterministic `Lauf` machines, `effect_path`, `Gate`, `Vier-Augen` Holds, `W10`, `Mode C`. |
| **Unsealed DB views** | Pool bugs bypass filters; owners skip RLS; lookups leak rows. | `evaluation_source = false` on normative `rule_store` tables, `PG18` `FORCE RLS`, `BINDING_V2` (`30 s` expiry, proposal), `PgBouncer`. |
| **Shared browser origins** | Cross-Stream cookies replay sessions and hijack sibling APIs. | Per-Stream `vCluster` and `oauth2-proxy`, `isolatedConfirmationOrigin: true`, strict `Origin`, separate `OIDC` audiences. |
| **Mock-only tests** | Mocks hide SQL leaks, crash races, overflows, and spec drift. | Seven proof layers (`Lean 4`, `Aeneas`, `Kani`, `Quint`, `Z3`/`cvc5`, `kernel-drt`, `kernel-sim`) plus live `PG18` suites. |

Nexus also rejects Temporal and DBOS for capability runs (`O2`). External engines hide state and block replay proofs. Direct journal ownership and pure `step` functions let `Lean 4` and `Quint` (protocol spec language) verify execution directly. Nexus keeps `CEL` (rule expression language) over Rego/OPA (`O36`) to avoid three-valued logic and Go runtimes outside `no_std` Rust.

---

## 01.5 Verified Invariants and Failure-Mode Boundaries

Nexus separates five strict verification claim levels (`nexus_v2/REPORT.md` §4):

1. **Proved:** `Lean 4` (`v4.35.0`) checks 829 `modell/` theorems (`458` required in `Modell.lean`) and 64 `Charon`/`Aeneas`-extracted `authorize` theorems (`beweis/`) with zero `sorry`.
2. **Checked within bounds:** `Kani` (bounded Rust checker, `0.68.0`) checks 62 Rust harnesses (`47` in `nexus_v2`, `15` in `nexus-workspaces`). All 59 planted kernel mutants fail.
3. **Model checked:** `Quint` and `TLC` (explicit-state checker) verify 5 invariants (`wirkung.qnt`, `commit.qnt`, `budget.qnt`) and reject 8 bad variants.
4. **Decided:** Pinned `Z3` (primary SMT solver, `5.4.1`) and `cvc5` (secondary SMT solver, `1.4.2`) decide rule obligations (`evidenz.pflichten.offen == 0`) with zero waivers.
5. **Tested:** `kernel-drt` (differential test harness) tests 50,000 seeds per function against `Lean 4`. `kernel-sim` (fault simulator) and live `PG18` suites test crashes.

### Core Verified Invariants and Fail-Closed Boundaries

| Domain | Invariants | Verified Property | Fail-Closed Behavior |
|---|---|---|---|
| **Authority** | `Auth-A1`–`Auth-A10` | Acyclic delegation, limit narrowing, no escalation, static `SoD`, `CEL`-SQL parity, default deny. | Missing context, cycle, or expired window returns `403` with zero writes. |
| **Rules and `SMT`** | `R1`–`R6` | Total deterministic `CEL`, exact trace replay, zero gaps, dead rules, or 64-bit overflows. | Solver `unknown`, timeout, disagreement, or `Mehrdeutig` blocks release or refuses evaluation. |
| **Runs and Effects** | `X1`–`X4`, `O1` | Exact replay, bounded calls, linearizable commits, and at-most-once `act` effects. | Altered key digest triggers `ErrKeyConflict` (`Hold`); uncertain writes pause as `unklar`. |
| **Gate and Flow** | `F1`–`F4`, `I1` | Monotone `Gate` rules, unknown objects grade as `RiskClass 2`, `DataClass` noninterference. | Unreachable signer, missing rule, or clearance breach closes the `Gate` and stops egress. |
| **Evidence and DB** | `E1`, `BINDING_V2`, `FORCE RLS` | Chain checks detect tampering; eight normative `rule_store` tables block direct evaluation. | Stale `30`-second seal (proposal), wrong role, or revoked `DSSE` key returns zero rows or aborts. |
| **Workspace Host** | `Adm-A1`–`Adm-A9`, `W5`, `W10` | `Stream` pods stay off system nodes, obey `restricted` PSS, and carry valid `Task` labels. | 17 admission policies reject bad pods; `Cilium` drops undeclared egress; `Wisp` restricts `Kata` targets. |

### Explicit Limits and Parked Boundaries

This book states what formal tools do not prove ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)):

- **External reality:** Proofs bound worst-case envelopes for models, humans, and adapters, never human wisdom or vendor uptime.
- **Privileged base:** PostgreSQL superusers and Linux kernels sit in the trusted base. Zero standing admins, break-glass logs, and off-host `replay-verifier` limit risk.
- **Open kernel items:** `beweis/` trusts `Charon`/`Aeneas`. Envelope theorem `ENV`, checkpoint proof `E2`, and calendar exactness `R5` stay open.
- **Parked designs:** The team parks zkVM, `zkSoDProof`, BBS+, Store-1 DBSP, `HitPolicy::DefaultDag`, and offline tokens behind scale triggers.
- **Pending cloud probes:** Current `nexus_v2@0e625a6`, Store-2 KMS `authorityStore`, `PgBouncer`, `rule_store` hooks, and cross-account `infra/witness` Wave-4 replay wait for AWS runs. `Cilium` L7 chaining, `aws_kms` `SPIRE` keys, and live terminal probes also wait.

---

## 01.6 Five-Repository Composition Without Circular Dependencies

Nexus spans five Git repositories verified at the baseline commits in [Appendix B.1](appendix-b-reference-matrix.md#b1-five-repository-inventory-and-verified-counts) (`2026-12-04`). Dependencies form a strict directed acyclic graph (DAG). Every downstream repository imports strictly toward the kernel root (`nexus_v2`). Boundaries use canonical JSON, `OpenAPI`, `Helm` (Kubernetes chart engine), or `SPIFFE`.

| Repository | Role | Baseline | Upstream Inputs |
|---|---|---|---|
| `nexus_v2` | Universal kernel (`kernel-core`, `kernel-load`, `kernel-shell`, `kernel-node`, `kernel-worker`), `decl`, `Pflichten`, `replay-verifier` | 154,064 tracked Rust lines, 64 routes, 893 `Lean 4` theorems, 47 `Kani` proofs | None (DAG root) |
| `nexus-workspaces` | `Stream` isolation (`workspace-controller`, `vCluster`, 17 `CEL` admission policies, `fleet:`, `Connect Portal`, `Unkernel`, `Wisp`) | 2 Rust crates, 6 `Helm` charts, 15 `Kani` proofs, 32 preflight checks | `nexus_v2` (`openapi.json` / `nexus-client`) |
| `nexus_iac` | AWS base (`OpenTofu`, `Terragrunt`, `EKS`, `RDS` `PG18`, `Cilium`, `Karpenter`, `Argo CD`, `agentgateway`, `PgBouncer`, `infra/witness`) | 16 `.tf` roots, 12 `Terragrunt` units, 5 `Helm` charts (`host-chart` `0.1.57`), 79 `tofu test` runs, 41 mirrored artifacts | `nexus_v2` + `nexus-workspaces` `PIN.json` digests |
| `nexus-enterprise` | Tier-3 `ex:` ontology, 48 rule sets, `build`/`bind`, `BFF`, `Werkbank`, `MCP`, CLI, `intake-broker`, `dokument-leser` | 22 bound capabilities (`4` `dispatch/1`, `18` `wasm-core/1`), 54 actions, 22 schemas, 9 schedules, 6 catalogs, 4 bindings, 45 `BFF` paths | `nexus_v2` (`decl`, `Pflichten`, `openapi.json`) + `nexus-normen` (`OSCAL`/`DSSE`) + Tier 2/4 |
| `nexus-normen` | Normative compiler (`normativ-leser`, `normen-ingest`, `OSCAL` 1.2.3, `DSSE`, `QF_LIA`, `rule_store`, `normen-api`, `normen-intake`, `normen-seed`) | 3 Rust crates, `normen-api` (`30` paths), `charts/normen`, 11 schemas, 52 corpus files, 28 `FORCE RLS` tables (`8` `evaluation_source = false`) | `nexus_v2` (`decl`, `Pflichten`, live N21 `e_auth`, rule-set & `SCITT`) |

### Mechanical CI Enforcement of Repository Cuts

Build guards enforce every cut on each commit:

1. **Kernel deny list (`nexus_v2`):** `build-rules` checks `budget.txt` during `make pre-ci`. It blocks `temporal*`, `kube*`, `k8s-*`, `anthropic*`, `openai*`, `async-openai*`, `ring`, and `webpki-roots`. `Pure core` crates compile `#![cfg_attr(not(test), no_std)]` for `wasm32v1-none`.
2. **Isolated client (`nexus-client`):** `tools/client` obeys an `apart` rule in `budget.txt`. It imports zero kernel crates and uses only `openapi.json`.
3. **Five-stage `build` and `bind` (`nexus-enterprise`):** Five stages (`decl`, `build`, `emit-schema`, `lower`, `bind`) group into installation-free `build` and Tier-4 `bind` pull requests.
4. **Immutable `GitOps` (`nexus_iac` + `nexus-workspaces`):** `OpenTofu` (infrastructure engine) never writes to Git. `infra/installation` emits `installation.yaml`. `workspace-controller` gates pull requests, and `Argo CD` (GitOps controller) syncs digest-pinned `Helm` charts.

Each layer reads immutable digests from upstream contracts toward `nexus_v2` and proposes updates through pull requests. Teams upgrade any repository independently with zero dependency cycles.

---

## Key Takeaways

- **Deterministic core, bounded AI:** `Pure core` `no_std` Rust and `PG18` journals control every run. Models stay inside clearance envelopes with `Mode C` fallback.
- **Four-tier ontology contract:** Strict boundaries across `k:`, `fleet:`, `ex:`, and Tier-4 files let one kernel serve many enterprises.
- **Four isolated runtime planes:** Authority, Storage, Execution, and Presentation stay disjoint. This split stops shadow state, embedded secrets, and unsealed views.
- **Machine-checked proofs with honest bounds:** `Lean 4`, `Aeneas`, `Kani`, `Quint`, `Z3`, and `cvc5` verify safety. [Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries) records open proofs, unprobed cloud items, and parked designs.
- **Acyclic five-repository composition:** Deny lists, `RFC 8785` JSON, five-stage `build`/`bind`, and digest-pinned `GitOps` compose five repositories with zero cycles.
