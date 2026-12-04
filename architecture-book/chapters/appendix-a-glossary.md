# Appendix A: Registered Technical Names, Identifier Families, and ASD-STE100 Glossary

This appendix defines every registered Technical Name and identifier family in the Nexus Architecture Book. Chapter authors use these exact spellings and meanings across all five repositories (`nexus_v2`, `nexus-workspaces`, `nexus_iac`, `nexus-enterprise`, `nexus-normen`). Every definition obeys ASD-STE100 rules: active voice, present tense, and at most 20 words.

## A.1 Author Rules for Technical Names

Obey these rules in every chapter of this book:

1. Keep each registered Technical Name in its exact spelling and case.
2. Add the locked plain-English gloss after the first use of each German or Nexus term in a chapter.
3. Limit each procedural step and glossary definition to 20 words, and each descriptive sentence to 25 words.
4. Use active voice and present tense for architecture facts. Name the actor that does each action.
5. Use imperative mood strictly for operator procedures and verification steps.
6. Use simple verbs: `use`, `help`, `let`, `shows`, `gives`, `keeps`, `stops`, `blocks`, `runs`, `sends`, `checks`, `builds`.
7. Never write `utilize`, `leverage`, `employ`, `facilitate`, `empower`, `ensure`, `approximately`, `multiple`, `numerous`, or `via`.
8. Never write `provide`, `allow`, `perform`, `enable`, `several`, `various`, `may`, `might`, or `should`.
9. Avoid `in order to`, `prior to`, `subsequent to`, passive verbs, gerund subjects, and noun clusters longer than three nouns.
10. Keep one meaning per term: `Tier` (ownership), `Mode` (AI), `Gate` (kernel gate), and `RiskClass` (risk).
11. Omit secrets, personal home paths, real person data, and 12-digit AWS account identifiers.

## A.2 Canonical Cross-Repository Terminology Mapping (`OD-NS-09`)

Architecture decision `OD-NS-09` disambiguates five overloaded terms across specifications. Live PostgreSQL 18 (`PG18`) table and wire names stay intact.

| Canonical English Term | German Normative Term | Scope and Meaning | Live Wire or Table Anchor |
|---|---|---|---|
| `Principal` | `Akteur` / `Normadressat` | This human account, workload identity, or run principal decides, acts, or answers under declared rights. | `subjekt`, JWT `sub`, `SubjectPolicy.target_subject` |
| `GovernedSubject` | `Regelungsgegenstand` | This employee case, contract, SLA, service, or asset receives decisions from normative rule sets. | `vertrag.entity_intensional_attrs`, `SubjectPolicy.subject_ref` |
| `OrgUnit` | `Organisationseinheit` | This acyclic tree node models an organizational unit distinct from metering units or release units. | `einheit`, `site_einheit`, `accounts[].units` |
| `DataClass` | `Dateneinstufung` | This five-level confidentiality lattice orders data from `public` through `normal`, `vertraulich`, `streng-vertraulich`, and `besonders`. | `data_class`, `flow.clearances` |
| `RiskClass` | `Risikoklasse` | This four-level integer scale (`0` to `3`) grades the blast radius of each change at the Gate. | `klasse`, `grenzen.maxRiskClass` |

## A.3 Registered German, Nexus Domain, and Disambiguated Architecture Terms

| Technical Name | Repository | Canonical Gloss | ASD-STE100 Definition |
|---|---|---|---|
| `Abweichung` | `nexus-enterprise` | rule deviation | This governed deviation record logs a written reason and four-eyes co-signature. Statutory `gesetz` rules forbid it. |
| `AuthEpoch` | `nexus_v2`, `nexus-normen` | authority epoch snapshot | This signed Store-2 authority snapshot on `epoche/befugnis/{factory}` replaces process-local overlays and binds live `e_auth` reads. |
| `Befugnis` | `nexus_v2`, `nexus-enterprise` | authority declaration | This authority declaration defines which principals can start, read, answer, or act on each object type. |
| `Berechtigungskonzept` | All 5 repos | authorization concept | This auditor-ready reference maps 4-bucket role rules, Modes 1–3b, WebAuthn Holds, and Store-2 replay controls. |
| `Besitzstand` | `nexus-normen` | grandfather rule | This grandfather rule keeps a pinned entity on its current major branch when a new major rule launches. |
| `Bestand` | `nexus-enterprise`, `nexus_v2` | enterprise store | This authoritative enterprise store holds domain objects behind bindings. Governed runs and declared views read from it. |
| `Bindung` | `nexus-enterprise`, `nexus_v2` | effect binding | This declaration maps capability actions and object types to an external system adapter, retry policy, and idempotency rule. |
| `Canonical Filing` | `nexus-docs`, `nexus-enterprise` | deterministic path filing | This capability-driven filing rule computes zero-PII storage paths from ontology keys, revisions, template IDs, and content hashes. |
| `Cell` | `nexus_v2` | kernel cell | This kernel term names one installation with one journal and one key list. Enterprise views omit it. |
| `Factory` | `nexus_v2`, `nexus-workspaces` | workspace group | This logical group names all Streams in one installation. It owns no cluster, namespace, or workload. |
| `Gate` | `nexus_v2` | change gate | This deterministic kernel evaluator grades each effect or change by `RiskClass` and writes a signed decision record. |
| `GateReceipt` | `nexus_v2`, `nexus-enterprise` | signed gate receipt | This Ed25519-signed kernel record binds one mutation to its idempotency key, action name, binding target, and canonical payload hash. |
| `Hold` | `nexus_v2` | approval pause | This recorded pause stops a run until an authorized person submits a verified, independent answer. |
| `Hybrid Binding` | `nexus_v2`, `nexus-normen` | combined binding | This binding joins explicit `statisch-pin` anchors with dynamic `OrgUnit` attribute predicates for Store-3 contracts. |
| `Hybrid Desktop` | `nexus-workspaces` | browser Linux desktop | This browser workspace runs `Unkernel` in WebAssembly and proxies traffic through `Wisp` into a `Kata` pod. |
| `Installation` | `nexus-workspaces`, `nexus_iac` | tenant cluster | This single Kubernetes host cluster runs one base and all Streams for one isolated tenant boundary. |
| `I/O shell` | `nexus_v2` | kernel I/O crates | This kernel layer (`kernel-shell`, `kernel-node`, `kernel-keys`, `kernel-worker`) hosts storage, HTTP, crypto, and worker I/O outside pure core. |
| `Katalog` | `nexus-enterprise` | reference catalog | This versioned YAML file (`nexus-catalog/v1`) holds validated reference items that `catalog-sync` writes into `PG18`. |
| `Lauf` | `nexus_v2` | capability run | This single execution of one capability version computes its state strictly from its append-only journal chain. |
| `Luecke` | `nexus_v2`, `nexus-normen` | coverage gap | This solver obligation (`Kind::Gap`) detects any valid input that leaves a required rule-table result field unset. |
| `Management Plane` | `nexus-workspaces`, `nexus_iac` | control plane | This host control layer reconciles installations, identity, Git repositories, and Streams without storing enterprise `Bestand` payloads. |
| `Mehrdeutig` | `nexus_v2`, `nexus-normen` | rule ambiguity | This refusal reports two conflicting rule matches under `genau-eine` or a broken cross-layer binding constraint. |
| `Meine Zeit` | `nexus-enterprise` | time-tracking app | This first-party `Werkbank` view displays personal time records under owner-bound `selbst` `FORCE RLS` filters. |
| `Mode A` | `nexus_v2` | human-in-loop AI | This kernel execution mode pairs AI advisor proposals with mandatory human `Hold` confirmation before any effect runs. |
| `Mode B` | `nexus_v2` | bounded autonomous AI | This kernel execution mode runs calibrated AI decisions inside declared confidence tables and `Gate` risk ceilings. |
| `Mode C` | `nexus_v2`, `nexus-enterprise` | AI-free deterministic mode | This kernel execution mode runs all capabilities and governance workflows deterministically without any AI model port. |
| `Normen-Linse` | `nexus-enterprise` | effective norm lens | This read-only three-pane `Werkbank` view shows effective rules, bitemporal history, and redacted scope boundaries. |
| `Parity Check D1`–`D4` | `nexus-normen` | normen parity & confinement | This suite checks `JCS` (`D1`), matcher/deviation (`D2`), `PG18` queries (`D3`), and zero-network confinement (`D4`; source `Gate D1–D4`). |
| `Parser Level 0`–`2` | `nexus-normen`, `nexus-workspaces` | extraction level | This scale separates deterministic parsers (`Level 0`), offline OCR models (`Level 1`), and human-held `olmOCR-2` (`Level 2`; source `Tier 0–2`). |
| `Pflichten` | `nexus_v2`, `nexus-normen` | release verifier | This dual-solver tool (`tools/pflichten`) decides twelve SMT rule obligations plus static `nutzung` before rule release. |
| `Pure core` | `nexus_v2` | kernel pure crates | This `no_std` Rust layer (`kernel-core`, `kernel-load`) runs deterministic state transitions, rules, authority, and SMT encoding without I/O. |
| `Regelwerk` | `nexus_v2`, `nexus-enterprise`, `nexus-normen` | normative rule set | This versioned normative file holds ordered `CEL` rule tables, typed schemas, parameters, and effective dates. |
| `Regelwerk-Pflege` | `nexus-normen`, `nexus-enterprise` | rule governance | This bound four-Hold governance capability enforces three-way separation of duties (`author != signer != approver`) on normative releases. |
| `RoleBucket` | `nexus_v2`, `nexus-enterprise`, `nexus-workspaces` | role bucket class | This five-class taxonomy (`B1`, `B2`, `B3A`, `B3B`, `B4`) isolates birthright, operational, statutory, oversight, and Tier-0 roles. |
| `Relax_F` | `nexus_v2`, `nexus-normen` | relaxed envelope | This mathematical relaxation lifts a higher-layer envelope under signed `OpeningFrame` corridors for `ProfileMonotonicity` checks. |
| `Ricardian Template` | `nexus-docs`, `nexus-enterprise` | versioned legal template | This immutable, SHACL-typed template renders bit-exact legal documents from structured state and pins data, template, and PDF digests. |
| `Ring` | `nexus-workspaces` | upgrade ring | This numbered set of pinned chart and image digests controls staged `vCluster` upgrades across Streams. |
| `Rule-1` | `nexus-enterprise` | UI domain neutrality | This architecture rule forbids domain-specific nouns and layouts inside `Werkbank`, `BFF`, `MCP`, and `CLI` source code. |
| `Schicht` | `nexus_v2`, `nexus-normen` | normative layer | This normative precedence layer orders rule sets strictly from `gesetz` down through `tarif`, `betrieb`, and `vertrag`. |
| `Slot A` / `Slot B1` / `Slot B2` | `nexus-normen` | intake slot | This intake classifier routes rule updates (`Slot A`), new families (`Slot B1`), and new categories (`Slot B2`). |
| `Store 1`–`Store 3` | `nexus-normen`, `nexus_v2` | normative store role | This storage split separates normative graph (`Store 1`), compiled runtime (`Store 2`), and contracts (`Store 3`; source `Tier 1–3`). |
| `Stream` | `nexus-workspaces`, `nexus_v2` | team workspace | This isolated team workspace runs one `vCluster` inside one host namespace under a host-enforced security boundary. |
| `Tarifvorrang` | `nexus-normen` | collective precedence | This statutory precedence check verifies that operational `betrieb` agreements respect collective `tarif` floors and ceilings. |
| `Task` | `nexus_v2`, `nexus-workspaces` | accounting unit | This accounting unit tracks resource usage and budget limits for every run and Stream pod. |
| `Template Band A`–`C` | `nexus-normen` | contract proof band | This scale grades signed templates (`Band A`), born-digital pins (`Band B`), and manual review (`Band C`; source `Class A–C`). |
| `Tier` (`Tier 1`–`Tier 4`) | All 5 repos | ownership tier | This four-tier contract divides ownership across Universal kernel (`Tier 1`), Platform (`Tier 2`), Enterprise (`Tier 3`), and Installation (`Tier 4`). |
| `Tote-Regel` | `nexus_v2`, `nexus-normen` | dead-rule check | This solver obligation (`Kind::Dead`) detects any rule row that fires for zero valid inputs. |
| `Triage Band C` | `nexus-normen` | manual-review triage band | This mandatory Hold triage band isolates hidden-text PDFs (`HIGH-16`) and unverified `Template Band C` contracts (`batchEligible = false`). |
| `Ueberlauf` | `nexus_v2`, `nexus-normen` | overflow check | This solver obligation (`Kind::Overflow`) detects integer expressions in a rule table that leave 64-bit bounds. |
| `Verification Level 1`–`5` | `nexus_iac`, All 5 repos | delivery check level | This five-level delivery sequence progresses from offline guards (`Level 1`) through containers (`Level 3`) to AWS probes (`Level 5`). |
| `Vertretung` | `nexus_v2`, `nexus-enterprise` | bounded delegation | This Mode-1 peer or downward substitution narrows financial limits (`O27`), caps duration, and cascades on revoke. |
| `Vier-Augen` | `nexus_v2`, `nexus-enterprise`, `nexus-normen` | four-eyes rule | This separation-of-duties rule blocks the run starter so a distinct person approves Holds and sensitive release actions. |
| `Werkbank` | `nexus-enterprise` | enterprise web app | This first-party web application shows runs, Holds, domain objects, and normative traces without shadow state. |
| `Zeitplan` | `nexus-enterprise` | recurring schedule | This recurring schedule declaration (`nexus-schedule/v1`) triggers kernel inbound events across `Europe/Berlin` calendars and regional holidays. |
| `Zentrale` | `nexus-workspaces`, `nexus_iac` | shared service layer | This replaceable service layer runs `Keycloak` identity, `Forgejo` Git, `Argo CD` delivery, and the container registry. |

## A.4 Kernel, Normative, Workspace, and Enterprise Components

| Technical Name | Repository | Canonical Gloss | ASD-STE100 Definition |
|---|---|---|---|
| `agentgateway` | `nexus_iac` | MCP ingress proxy | This pinned proxy (`v1.7.0`) serves `MCP` ingress, RFC 9728 discovery, private-CA JWKS checks, and upload header guards. |
| `apps-login` | `nexus-workspaces`, `nexus_iac` | browser login gateway | This OIDC gateway authenticates browser sessions with `oauth2-proxy` before forwarding human requests to `BFF`. |
| `ArcSwap` | `nexus_v2` | lock-free pointer | This lock-free pointer primitive swaps `InstalledIndex` and `RuleDirectory` snapshots across kernel threads without reader blocks. |
| `BFF` | `nexus-enterprise` | Go web backend | This Go backend (`apps/bff`) projects build read-models and live kernel calls for `Werkbank` without shadow state. |
| `BudgetReconciler` | `nexus-workspaces` | budget guard | This controller loop compares `CUR 2.0` spend against epic ceilings and suspends non-essential workloads on breach. |
| `BusinessClock` | `nexus_v2` | legal-day clock | This clock supplies calendar days (`Europe/Berlin`) for rule effective dates and schedule evaluation during runs and replays. |
| `Connect Portal` | `nexus-workspaces` | workspace portal | This zero-JavaScript web portal authenticates users once and lists only the Streams that their identity groups grant. |
| `decl` | `nexus_v2` | declaration compiler | This Rust CLI converts strict-subset YAML declarations into canonical `RFC 8785` JSON and prints SHA-256 digests. |
| `deviation_gate` | `nexus-normen` | contract delta gate | This contract delta gate diffs prose outside parameter slots and blocks umlaut fixes and statutory token edits. |
| `dispatch/1` | `nexus_v2`, `nexus-enterprise` | table carrier | This pure in-process carrier interprets JSON state tables inside `kernel-core` with zero WebAssembly or foreign code. |
| `dokument-leser` | `nexus-enterprise` | document parser | This zero-egress Go worker accepts `mTLS` ingress from `intake-broker` and extracts bounded text or PNG crops. |
| `DtNode` | `nexus_v2` | decision-tree node | This packed 16-byte `#[repr(C, u8)]` decision-tree node accelerates layered rule evaluation under Lean-proved semantic equivalence. |
| `EpochSealer` | `nexus_v2` | rule-epoch sealer | This `I/O shell` component validates signed `RuleDirectory` updates, blocks rollbacks, and swaps snapshots into `ArcSwap`. |
| `Evidence Core` | `nexus_v2`, `nexus-normen`, `nexus_iac` | proof artifact bundle | This streamlined evidence profile pairs `C2SP` checkpoints, `SCITT` receipts, and off-host `replay-verifier` checks without zkVMs. |
| `HANDOVER` | `nexus-workspaces` | session handover | This dual-socket protocol migrates desktop `Wisp` WebSockets across epochs at 13 minutes with zero dropped bytes. |
| `horizon_scan` | `nexus-normen`, `nexus-enterprise` | drift scanner | This read-only scanner compares upcoming statutory and collective changes against effective dates at `T-30`, `T-7`, and `T-0`. |
| `InstalledIndex` | `nexus_v2` | compiled capability index | This immutable in-memory snapshot holds validated capabilities, authority relations, and bindings inside `ArcSwap`. |
| `intake-broker` | `nexus-enterprise` | upload broker | This standalone non-Stream Go service validates ticketed uploads, calls `dokument-leser`, persists parsed documents, and starts runs. |
| `kern.journal` | `nexus_v2` | append-only journal | This append-only PostgreSQL 18 table stores hash-chained run, Hold, Gate, and effect records for one `Cell`. |
| `kernel-core` | `nexus_v2` | pure kernel core | This pure core crate (`#![cfg_attr(not(test), no_std)]`) implements canonical JSON, `CEL` rules, authority, `Gate`, steps, and lineage. |
| `kernel-drt` | `nexus_v2` | differential test harness | This differential harness compares `Pure core` Rust functions against the compiled `Lean 4` oracle over 50,000 random seeds. |
| `kernel-keys` | `nexus_v2` | key verification crate | This `I/O shell` crate manages the Cell key list, verifies Ed25519 signatures, and holds fail-closed ML-DSA-44 framing. |
| `kernel-load` | `nexus_v2` | declaration loader | This pure core crate (`#![cfg_attr(not(test), no_std)]`) validates declarations, parses `CEL`, encodes `SMT`, and emits RLS SQL. |
| `kernel-node` | `nexus_v2` | kernel HTTP server | This stateless HTTP binary serves the 64-route Client API, writes `S3 WORM` blobs, and drives runs over `kern.journal`. |
| `kernel-shell` | `nexus_v2` | kernel I/O shell | This `I/O shell` crate runs nine port traits, PostgreSQL journal drivers, Holds, leases, `EpochSealer`, and `C2SP` checkpoints. |
| `kernel-sim` | `nexus_v2` | fault simulator | This deterministic fault simulator injects delays, lost acknowledgements, and crashes across 256 seeds to test journal linearizability. |
| `kernel-worker` | `nexus_v2` | Wasm worker host | This isolated child process runs `wasm-core/1` capability modules under `wasmtime` fuel, memory, and wall-time limits. |
| `Lattice` | `nexus-enterprise` | topology view | This read-only `Werkbank` topology view projects capability strands from rule sets (`L4`) down to domain objects (`L0`). |
| `nexus-exec` | `nexus-workspaces` | pod exec proxy | This workspace helper opens authenticated interactive command channels inside a caller's bound `Kata` terminal pod. |
| `normativ-leser` | `nexus-normen` | zero-egress extractor | This zero-egress Rust extractor and deviation gate runs under Linux `seccomp-bpf` with byte-exact Python parity. |
| `normen-ingest` | `nexus-normen` | rule-store writer | This Rust CLI writes `BINDING_V2` sealed transactions over TLS 1.3 and runs streaming fleet-impact queries on `PG18`. |
| `oauth2-proxy` | `nexus-workspaces`, `nexus_iac` | OIDC login proxy | This pinned proxy (`v7.15.6`) enforces browser OIDC PKCE login and injects verified identity headers behind `apps-login`. |
| `Poppler` | `nexus-normen` | PDF extractor | This native PDF library extracts text and bounding boxes inside the zero-egress `normativ-leser` confinement perimeter. |
| `replay-verifier` | `nexus_v2`, `nexus_iac` | off-host replay verifier | This off-host Rust verifier embeds `kernel-core`, replays journal checkpoints, and cosigns three-line `C2SP` witness notes. |
| `rule_store` | `nexus-normen`, `nexus_iac` | normative PG18 database | This `PG18` DB holds 28 `FORCE RLS` tables (`8` `Store 1` `eval=false`, `10` `Store 3`, `10` seal/meta). |
| `RuleDirectory` | `nexus_v2` | compiled rule directory | This immutable snapshot holds compiled `DtNode` rule trees that `EpochSealer` swaps atomically through `ArcSwap`. |
| `schedule-ticker` | `nexus-enterprise` | schedule runner | This Go service (`apps/scheduler`) evaluates `Zeitplan` calendars in PostgreSQL 18 and posts deduplicated inbound kernel events. |
| `schema-pg-adapter` | `nexus_v2`, `nexus-enterprise` | Bestand PG18 adapter | This Rust `PG18` adapter applies migrations, syncs catalogs, sets `statement_cache_capacity(0)`, and commits `Bestand` effects over `mTLS`. |
| `SecurityClock` | `nexus_v2` | wall-clock security timer | This real `SystemClock` checks JWT expiry, `SPIFFE` SVIDs, key windows, epoch freshness, and `Mode C` exits. |
| `Sidebar` | `nexus-enterprise`, `nexus-workspaces` | navigation rail | This collapsible left navigation rail (`260 px` expanded, `70 px` rail) switches Factories, Streams, desktop, and terminal links. |
| `SimCity` | `nexus-enterprise` | enterprise digital twin | This deterministic simulator (`tools/sim/`) replays synthetic multi-day company scenarios against `nexus-enterprise` capabilities without live clusters. |
| `SimClock` | `nexus_v2` | virtual test clock | This `kernel-node` runtime mode advances business days on `bau`/`exp` cells when `NEXUS_CLOCK_MODE` equals `sim`. |
| `TabSplit` | `nexus-workspaces` | tab-versus-pod command router | This command router runs light tools in-tab and demotes heavy commands over `2 s` CPU to the `Kata` pod. |
| `template_matcher` | `nexus-normen` | template verifier | This deterministic matcher verifies signed `OSCAL` templates into `Template Band A`–`C` before routing deltas to `deviation_gate`. |
| `terminal-broker` | `nexus-workspaces` | terminal session broker | This host broker checks `apps-login` (`__Host-ws_app`) sessions, terminates `Wisp` v1 mux, and binds callers to `Kata` pods. |
| `Unkernel` | `nexus-workspaces` | browser Wasm Linux | This browser WebAssembly bundle runs SHA-256-verified Alpine `3.24.4` Linux on the same origin inside `Hybrid Desktop`. |
| `Valkey` | `nexus_iac`, `nexus-workspaces` | rate-limit counter store | This in-memory store holds Envoy rate-limit token counters for `agentgateway` model gateways in `nexus_iac`. |
| `vCluster` | `nexus-workspaces`, `nexus_iac` | virtual cluster | This open-source virtual Kubernetes control plane (`0.38.0`) gives each Stream an isolated API server on shared host nodes. |
| `wasm-core/1` | `nexus_v2`, `nexus-enterprise` | Wasm capability carrier | This WebAssembly carrier runs zero-import Rust modules (`memory`, `alloc`, `describe`, `decide`) inside `kernel-worker`. |
| `wasmtime` | `nexus_v2` | Wasm runtime | This pinned Rust WebAssembly engine (`50.0.1`) runs `wasm-core/1` modules with Cranelift NaN canonicalization and fuel limits. |
| `Wisp` | `nexus-workspaces` | binary WebSocket mux | This binary WebSocket multiplexer (`v1`) routes `Hybrid Desktop` browser streams strictly to the caller's bound `Kata` pod. |
| `workspace-controller` | `nexus-workspaces` | Stream host controller | This Rust host controller validates Stream declarations, syncs keys, manages lifecycles, calls `Gate`, and books usage. |

## A.5 Formal Methods, Solvers, and Verification Tools

| Technical Name | Repository | Canonical Gloss | ASD-STE100 Definition |
|---|---|---|---|
| `Aeneas` | `nexus_v2` | MIR-to-Lean translator | This translation tool converts `Charon` Rust MIR for `authorize` into `Lean 4` definitions in `beweis/KernelCore.lean`. |
| `Apalache` | `nexus_v2` | symbolic model checker | This pinned symbolic checker (`0.62.4`) complements `TLC` on `Quint` protocol specifications inside the verification toolchain. |
| `CEGAR` | `nexus-normen` | counterexample loop | This counterexample-guided refinement loop feeds solver counterexamples back to synthesis until `Pflichten` decides zero open obligations. |
| `Charon` | `nexus_v2` | Rust MIR extractor | This Rust frontend (`0.1.315`) extracts MIR from `kernel-core::authorize` so `Aeneas` emits verifiable `Lean 4` code. |
| `cvc5` | `nexus_v2`, `nexus-normen` | secondary SMT solver | This pinned `SMT` solver (`1.4.2`) cross-checks `Z3` independently on every rule-table obligation and cohort envelope query. |
| `DRT` | `nexus_v2` | differential replay testing | This differential test method compares `Pure core` Rust evaluators against the compiled `Lean 4` oracle across 50,000 seeds. |
| `Kani` | `nexus_v2`, `nexus-workspaces` | bounded Rust checker | This bounded Rust model checker (`0.68.0`) checks panic freedom, bounds, and safety across 62 total harnesses (`47 + 15`). |
| `Lean 4` | `nexus_v2` | theorem prover | This theorem prover (`v4.35.0`) checks 829 kernel model theorems (`458` required) and 64 extracted theorems with zero `sorry`. |
| `Playwright` | `nexus-enterprise`, `nexus-workspaces` | browser E2E runner | This headless Chromium test runner verifies rendered `Werkbank` flows, accessibility rules, and `Connect Portal` redirects end-to-end. |
| `QF_LIA` | `nexus_v2`, `nexus-normen` | linear integer logic | This quantifier-free linear integer arithmetic logic keeps rule-table and cohort envelope `SMT` queries decidable and exact. |
| `Quint` | `nexus_v2` | protocol spec language | This formal specification language (`0.33.1`) models kernel effect (`X4`), commit (`O1`), and budget protocols for finite checking. |
| `SMT` | `nexus_v2`, `nexus-normen` | constraint solver | This family of Satisfiability Modulo Theories solvers decides coverage gaps, dead rules, ambiguity, and integer overflow on rule tables. |
| `TLC` | `nexus_v2` | explicit-state checker | This explicit-state model checker explores finite `Quint` protocol state spaces and confirms that known-bad variants fail. |
| `Z3` | `nexus_v2`, `nexus-normen` | primary SMT solver | This pinned `SMT` solver (`5.4.1`) decides rule-table release obligations and cohort envelope queries alongside `cvc5`. |

## A.6 Security Protocols, Cryptography, and Data Standards

| Technical Name | Repository | Canonical Gloss | ASD-STE100 Definition |
|---|---|---|---|
| `AAD` | `nexus-normen`, `nexus_v2` | authenticated metadata | This Additional Authenticated Data binds envelope encryption ciphertexts to tenant, subject, and record identifiers without encrypting headers. |
| `BINDING_V2` | `nexus_v2`, `nexus-normen` | transaction binding seal | This five-field transaction string (`pid`, postmaster start, tx start, read-only, user) binds an HMAC-sealed context (`30 s` expiry, proposal). |
| `C2SP` | `nexus_v2`, `nexus_iac` | checkpoint format | This specification defines strictly three-line signed transparency-log checkpoints and witness cosignatures with zero extension lines. |
| `CEL` | `nexus_v2`, `nexus-workspaces` | rule expression language | This Common Expression Language subset drives `Pure core` rule evaluation and 17 host Kubernetes `ValidatingAdmissionPolicy` objects. |
| `DEK` | `nexus_v2`, `nexus-normen` | data encryption key | This per-subject KMS-wrapped key encrypts identity links so crypto-shredding erases one subject alone. |
| `DPoP` | `nexus-enterprise` | sender-constrained token proof | This `RFC 9449` proof binds `MCP` bearer tokens to a client key and blocks replay with PG18 `LOGGED` nonces. |
| `DSSE` | `nexus_v2`, `nexus-enterprise`, `nexus-normen` | signing envelope | This Dead Simple Signing Envelope wraps canonical payloads with Pre-Authentication Encoding and offline Ed25519 signatures. |
| `FORCE RLS` | `nexus_v2`, `nexus-normen`, `nexus-enterprise`, `nexus_iac` | forced row security | This PostgreSQL row-level security mode enforces row policies even on table owners so managed roles never bypass isolation. |
| `JCS` | `nexus_v2`, `nexus-enterprise`, `nexus-normen` | canonical JSON | This `RFC 8785` JSON Canonicalization Scheme formats integer-only JSON deterministically for identical cross-language SHA-256 digests. |
| `KEK` | `nexus-normen`, `nexus_iac` | key encryption key | This master wrapping key protects per-subject `DEK` material inside managed `AWS KMS` or keystore boundaries. |
| `KRL` | `nexus_v2`, `nexus-normen`, `nexus_iac` | key revocation list | This signed list names retired or compromised Ed25519 keys with `revokedAfter` cutoffs that verifiers reject fail-closed. |
| `MCP` | `nexus-enterprise`, `nexus_iac` | agent tool protocol | This Model Context Protocol (`2025-11-25` / `2026-07-28`) wire format lets `apps/mcp` expose 10 `RiskClass 0`/`1` meta-tools. |
| `mTLS` | All 5 repos | mutual TLS | This mutual `TLS 1.3` handshake authenticates both workload X.509 certificates on internal hops carrying no human bearer token. |
| `OIDC` | `nexus-workspaces`, `nexus-enterprise`, `nexus_iac` | identity protocol | This OpenID Connect standard lets `Keycloak` issue signed JWT tokens with per-Stream audiences and group claims. |
| `OSCAL` | `nexus-enterprise`, `nexus-normen` | control catalog schema | This NIST standard (`1.2.3`) structures normative catalogs, sparse profiles, component definitions, and assessment provenance. |
| `PKCE` | `nexus-enterprise`, `nexus-workspaces` | login code proof | This Proof Key for Code Exchange (`S256`) mechanism protects browser and CLI `OIDC` logins against code interception. |
| `RDF` | `nexus_v2`, `nexus-workspaces`, `nexus-enterprise` | ontology graph format | This Resource Description Framework (`1.1` Turtle) format defines the four-tier kernel, platform, enterprise, and installation graphs. |
| `RFC 8785` | `nexus_v2`, `nexus-enterprise`, `nexus-normen` | canonical JSON spec | This IETF specification defines `JCS` integer-only canonical JSON formatting so every language hashes identical bytes. |
| `SCITT` | `nexus_v2`, `nexus-normen` | transparency receipt spec | This IETF specification (`RFC 9943`) formats signed CBOR/COSE `DecisionLineageProof/v1` receipts over blinded Merkle inclusions. |
| `seccomp-bpf` | `nexus-normen` | Linux syscall filter | This Linux kernel syscall filter kills `normativ-leser` with `SIGSYS` on 33 blocked socket, ptrace, mount, or `io_uring` syscalls. |
| `SHACL` | `nexus_v2`, `nexus-workspaces`, `nexus-enterprise` | graph shape validator | This Shapes Constraint Language checks `RDF` 1.1 Turtle ontology graphs against closed structural profiles before build emission. |
| `SoD` | `nexus_v2`, `nexus-enterprise`, `nexus-normen` | separation of duties | This control splits authoring, signing, and approval roles across distinct humans (`author != signer != approver`). |
| `SPIFFE` | `nexus-workspaces`, `nexus_iac`, `nexus-enterprise` | workload identity spec | This standard assigns cryptographic URI workload identities (`spiffe://...`) inside rotating X.509-SVID certificates. |
| `SPIRE` | `nexus-workspaces`, `nexus_iac` | workload identity server | This trust-root server (`1.16.0`) attests Kubernetes workloads and rotates short-lived `SPIFFE` X.509-SVID certificates. |
| `WebAuthn` | `nexus_v2`, `nexus-enterprise` | hardware browser auth | This W3C standard enforces `UV=true` dynamic linking on live Hold v3 HTTP routes and `Werkbank` confirmations. |
| `WORM` | `nexus_v2`, `nexus_iac`, `nexus-normen` | immutable storage | This Write-Once-Read-Many storage rule enforces blob immutability with S3 Object Lock and create-only `If-None-Match: *` writes. |
| `WYSIWYS` | `nexus_v2`, `nexus-enterprise` | exact-view signing | This control fetches canonical Hold v3 delta blobs directly from `kernel-node` before hardware `WebAuthn` signing. |

## A.7 Cloud Infrastructure and Runtime Technologies

| Technical Name | Repository | Canonical Gloss | ASD-STE100 Definition |
|---|---|---|---|
| `Argo CD` | `nexus_iac`, `nexus-workspaces` | GitOps controller | This GitOps delivery controller (`v3.6.1`) reconciles cluster manifests and Stream Applications by digest from `Forgejo`. |
| `Cilium` | `nexus_iac`, `nexus-workspaces` | eBPF network plugin | This eBPF plugin (`1.20.5`) enforces deny-by-default host network policies around Streams, adapters, and core services. |
| `CUR 2.0` | `nexus_iac`, `nexus-workspaces` | AWS cost export | This 37-column AWS Cost and Usage Report Parquet export feeds the dbt ledger and `BudgetReconciler`. |
| `ESO` | `nexus_iac` | secret sync operator | This External Secrets Operator syncs rotated AWS Secrets Manager passwords and short-lived ECR tokens into Kubernetes Secrets. |
| `Forgejo` | `nexus_iac`, `nexus-workspaces` | self-hosted Git server | This self-hosted Git server (`15.0.11`) stores installation declarations and sends pull-request webhooks to `workspace-controller`. |
| `GitOps` | `nexus_iac`, `nexus-workspaces`, `nexus-enterprise` | Git-driven operations | This operational workflow stores every installation and Stream declaration in Git so reviewed pull requests drive all changes. |
| `Helm` | All 5 repos | Kubernetes chart engine | This package renderer (`4.0.4`) templates digest-pinned OCI charts for the host base, kernel, Streams, and enterprise apps. |
| `Karpenter` | `nexus_iac`, `nexus-workspaces` | node autoscaler | This node autoscaler (`1.15.0`) provisions isolated `shared` and `sandboxed` compute nodes under strict NodePool limits. |
| `Kata` | `nexus_iac`, `nexus-workspaces`, `nexus-normen` | micro-VM runtime | This micro-VM container runtime (`4.3.1`) isolates sandboxed Streams, synthesis jobs, and per-person interactive terminal pods. |
| `Keycloak` | `nexus_iac`, `nexus-workspaces`, `nexus-enterprise` | identity server | This identity server (`26.8.2`) issues per-Stream `OIDC` tokens, executes RFC 8693 token exchange, and validates workload assertions. |
| `OpenTofu` | `nexus_iac` | infrastructure engine | This infrastructure-as-code engine (`1.12.12`) provisions AWS accounts, EKS, RDS, KMS, S3, and witnesses across 16 roots. |
| `PgBouncer` | `nexus_iac`, `nexus-normen`, `nexus_v2` | PG18 connection pooler | This pooler (`1.26.0`) sets `max_prepared_statements = 0` in transaction mode and runs `session` mode when `journalSessionPool` is on. |
| `Terragrunt` | `nexus_iac` | IaC unit wrapper | This orchestration wrapper (`1.2.1`) manages remote S3 state and dependency order across 12 infrastructure units. |

## A.8 Identifier Families and Collision Key

Specifications across the five repositories tag decisions, requirements, findings, and proof properties with short prefixes. This table defines every identifier family used in this book and disambiguates every colliding prefix.

| Prefix or ID | Owner Repository | Authoritative Source | Meaning |
|---|---|---|---|
| `AK-SIM-24` | `nexus-enterprise` | `tools/sim/test_sim.py` | Pure-Python AST purity check banning network, socket, DB, and sleep imports inside `tools/sim/simulation/`. |
| `A-OB2`, `A-OB4` | `nexus-normen`, `nexus-enterprise` | `compiler/actor_envelope.py`, `SPEC.md` | Actor-envelope checks: `A-OB2` risk/limit/effect supremum acyclicity and `A-OB4` temporal `SoD` and non-vacuity. |
| `Auth-A1`–`Auth-A10` (`A1-Admin`, `A5-v2`) | `nexus_v2` | `REPORT.md` §4.2, `Befugnis/Relation.lean`, Appendix B.3 | Kernel authority properties (`Compute`, `A1-Admin` acyclic admin DAG, `A5` + `A5-v2` 4-bucket monotonicity, row-rule soundness, `authorize`). |
| `Adm-A1`–`Adm-A9` (`A1`–`A9`) | `nexus-workspaces` | `charts/installation/templates/admission-policies.yaml` | Kubernetes `ValidatingAdmissionPolicy` rules for Streams (`A1`–`A8`) and adapters (`4` `A9` policies). |
| `B1`, `B2`, `B3A`, `B3B`, `B4` | `nexus_v2`, `nexus-enterprise`, `nexus-workspaces` | `kernel-core/src/authority/org.rs:175`, `org/s2-authority-policy.json` | 4-Bucket role taxonomy: `B1` birthright, `B2` operational, `B3A` statutory-BetrVG, `B3B` oversight, `B4` Tier-0 infrastructure. |
| `C0`–`C3` | `nexus_v2` | Figure 04, `kernel-core/src/gate.rs` | Compact badge shorthand for `RiskClass 0` through `RiskClass 3`. |
| `Plan-C1`–`Plan-C4` (`C1`–`C4`) | `nexus_v2` | `REPORT.md` §4.2, `modell/Plan.lean` | Kernel ownership disjointness and batch commutativity properties; distinct from signed `C4` request assertions. |
| `C1`, `C8`, `C9`, `C11` | `nexus-enterprise` | `nexus-enterprise/SPEC.md:245, 369, 396, 898`, `tools/sim/` | Enterprise controls: `C1` pre-model document gate, `C8` `emit-schema` index guard, `C9` off-Stream push-broker intake authorization, `C11` non-prod `SimClock` wall. |
| `CRIT-*`, `HIGH-*` | `nexus-normen`, `nexus_v2` | Red-team reviews, `SPEC.md` | Tracked critical and high security findings (`CRIT-07` cross-compartment redaction; `HIGH-16`–`HIGH-19` extraction guards). |
| `D-04`, `D-05`, `D-10`, `D-11` | `nexus_v2` | `edge.rs`, `install.rs`, `seal.rs` | Perimeter hardening tracks: `D-04` first-party/WebAuthn wall, `D-05` journaled `e_krl`, `D-10` offline Tier-0 quorum, `D-11` PG18 `LOGGED` nonces and causal watermarks. |
| `D17`, `D25`, `D27` | `nexus_iac`, `nexus-workspaces` | `nexus_iac/docs/SPEC.md`, `nexus-workspaces/SPEC.md:81, 83` | Architecture decisions: `D17` disjoint-account witness (`nexus_iac`), `D25` shared idle overhead and `D27` non-Git budget suspension (`nexus-workspaces`). |
| `E1`, `E2`, `ENV` | `nexus_v2` | `REPORT.md` §4.2 | Kernel evidence-chain properties (`E1` proved, `E2` open) and unbuilt composed envelope (`ENV`). |
| `F1`–`F4` | `nexus_v2` | `REPORT.md` §4.2 | Kernel `Gate` monotonicity and fail-closed combinator properties. |
| `GO-5` | `nexus_v2` | `kernel-core/src/hold.rs:12, 391`, `REPORT.md:405` | Kernel Hold v3 opt-in default preserving byte-identical Hold v1/v2 behavior. |
| `H0` | `nexus_v2`, `nexus-normen` | `nexus_v2/REPORT.md:77, 1606`, `nexus-normen/SPEC.md` | Kernel model-free healing rule (`nexus_v2`, Mode C baseline) and `Template Band A` exact file hash (`nexus-normen`). |
| `H15`, `H17`, `H-7` | `nexus-enterprise`, `nexus-normen` | `nexus-enterprise/SPEC.md`, `capability_pack/regelwerk_pflege.py` | Hardening controls: `H15` `AGENT-MODE-C-PROGRESS` and `H17` split negotiation (`nexus-enterprise`), plus `H-7` holdout verification (`nexus-normen`). |
| `I1`, `O1`, `P1`, `R1`–`R6`, `X1`–`X4` | `nexus_v2` | `REPORT.md` §4.2, Appendix B.3 | Kernel formal properties: noninterference (`I1`), commit (`O1`), calibration (`P1`), rules (`R`), runs (`X`). |
| `INV-2`, `Invariant 1`–`8` | `nexus_v2`, `nexus-enterprise` | `nexus_v2/REPORT.md`, `nexus-enterprise/SPEC.md` | Kernel constitutional invariants (`Invariant 5` no AI in Gate, `Invariant 8` structural `Mode C`) and `INV-2` (`BetrVG` ranking/salary key ban). |
| `K2`–`K6` (`K3`, `K4`, `K5`) | `nexus-workspaces`, `nexus_v2` | `nexus-workspaces/SPEC.md:250, 258` | Controller-to-kernel API contracts: `K3` `usage-append` metering, `K4` `stream-open` quiesce query, `K5` `stream-quiesce`. |
| `Ledger-L1`–`L5` (`L1`–`L5`) | `nexus_v2` | `modell/Ledger.lean` | Kernel ledger properties; distinct from Figure 03 Layers (`L1`–`L7`), `DSSE` proof-cache levels (`L1`–`L4`), `Lattice` (`L4`–`L0`), and row-rule `L`. |
| `MF-3`, `MF-5`, `MF-7`, `MF-10` | `nexus_v2`, `nexus-workspaces` | `kernel-core/src/authority/org.rs:13–18` | Org-derived authority controls: `MF-3`/`MF-5` commit-time `B1` birthright & root ban, `MF-7` `B3A` partition lock, `MF-10` quorum satisfiability. |
| `N*` (`N11c`, `N11d`, `N21a`, `N60`–`N65f`) | `nexus_v2` | `REPORT.md` §10 | Numbered kernel feature tracks (`N11d` staging, `N21a` live authority API, `N61` dual clocks, `N62c` `DtNode`, `N63a` bitemporal `OrgUnit`, `N65a`/`N65b` Hold v3). |
| `NC-0a`, `NC-3`, `NC-4`, `NC-5` | `nexus_v2`, `nexus-normen`, `nexus-workspaces`, `nexus_iac` | `nordstern_alignment_architecture.md`, `normative_compiler_playbook.md` | Normative-Compiler milestones: `NC-0a` key-custody hygiene (`nexus_iac`), `NC-3` `EpochSealer`/`governsFamily`, `NC-4` Ob. 10–11 & cache, `NC-5` `normativ-leser`, `regelwerk-pflege`, and `WS-NC-5` `Kata` Streams. |
| `NS-1b`, `NS-5` | `nexus-enterprise`, `nexus-normen` | `nexus-normen/SPEC.md:141, 299`, `nexus-enterprise/TESTING.md`, `SPEC.md` | Nordstern governance tracks: `NS-1b` org applicability (`org/applicability.json`), `NS-5` `horizon_scan` and `actor_envelope`. |
| `O2`, `O5`, `O9`, `O21`–`O34` | `nexus_v2`, `nexus_iac` | `nexus_v2/REPORT.md`, `nexus_iac/docs/SPEC.md` | Architecture decisions (`O2` no external workflow engine, `O5` consent Hold, `O9` zero SMT waivers, `O27` limit meet & term cap). |
| `OD-*` (`OD-NG-*`, `OD-NS-*`, `OD-UX-*`) | `nexus-normen`, `nexus-enterprise` | `SPEC.md` §2 | Ratified open-design decisions for normative graph (`NG`), Nordstern (`NS`), and user experience (`UX`). |
| `PF-01`–`PF-12`, `PF-S9` | `nexus_v2`, `nexus-normen` | Chapter 04 §04.3, `pflichten.rs` | Canonical book identifiers for the twelve `SMT` release obligations plus static Obligation 9 (`nutzung`). |
| `Rule-1`–`Rule-14` | `nexus-enterprise` | `apps/werkbank/` | `Werkbank` UI design invariants (`Rule-1` zero domain nouns; `Rule-3`/`Rule-9` layout and trace rules; `Rule-12` `proposalUnverified`). |
| `SF-1`–`SF-9` | `nexus_v2`, `nexus-normen` | `kernel-core/src/authority/org.rs:9–18`, `capability_pack/sod.py:51` | Security findings enforced in org-derived authority: `SF-1`–`SF-5` substitute caps/cascade/transfers, `SF-6` non-delegable Normen roles, `SF-7` constant-shape SoD, `SF-8` recall protection, `SF-9` Tier-0 separation. |
| `U3`, `U15`, `U18`, `U21`, `U22`, `U26` | `nexus-workspaces` | `docs/host-prerequisites.md`, `SPEC.md` | Host cluster prerequisites (`U3` pod labels, `U15` `Kata` runtime, `U18` upgrade guard, `U21`–`U26` gateway/adapter walls). |
| `UX-1a`–`UX-6`, `EN5` | `nexus-enterprise`, `nexus-workspaces` | `nexus-enterprise/SPEC.md` §8, `nexus-workspaces/SPEC.md:166, 432` | Surface slices: `UX-1a` isolated origin (`nexus-workspaces`), `UX-2a`/`2b` discovery & intake, `UX-3` `MCP`, `UX-5` CLI, `UX-6` `Meine Zeit`, `EN5` 13 pages. |
| `W1`–`W48` | `nexus-workspaces`, `nexus-normen` | `nexus-workspaces/SPEC.md` | Workspace requirements: `W1` one `Stream` equals one `vCluster`, `W5` host walls / `isolatedConfirmationOrigin`, `W10` hosted-model boundary, `W43`–`W48` board checks. |
| `Wave 1`–`Wave 4` | `nexus_iac`, `nexus-normen` | `rule-store-rds-db.yaml`, `docs/SPEC.md` | `Argo CD` Sync hook waves (`Wave 1`–`3` `rule_store` DDL/audit) and `Wave 4` live off-host witness cutover. |
