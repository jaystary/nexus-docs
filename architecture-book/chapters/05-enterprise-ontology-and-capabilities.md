# Chapter 05: Enterprise Domain Model, Ontology, and Capabilities

> **What This Chapter Covers**
>
> - **Enterprise on a neutral kernel:** Section 05.1 explains how `nexus-enterprise` models one organization on the domain-neutral `nexus_v2` kernel.
> - **Tier-3 ontology:** Section 05.2 details seven `RDF` 1.1 Turtle graphs, six closed `SHACL` shape files, and 54 ontology actions.
> - **Compilation and carriers:** Section 05.3 traces the five-stage pipeline (`decl`, `build`, `emit-schema`, `lower`, `bind`) and `<= 700 KiB` `wasm-core/1` carriers.
> - **Capabilities and schedules:** Section 05.4 lists all 22 bound capabilities (`4` `dispatch/1`, `18` `wasm-core/1`), 48 signed rule sets, and nine active schedules.
> - **Applicability, S2 4-bucket auth, and digital twin:** Sections 05.5 through 05.7 cover `NS-1b`, `org/s2-authority-policy.json`, hardened `zugang-keycloak`, `NS-5`, and `SimCity` (`tools/sim/`).

---

## 05.1 How an Enterprise Lives on the Domain-Neutral Kernel

The `nexus_v2` kernel knows zero business nouns. It tracks opaque capability IDs, object types, rule sets, subjects, and journal records. The `nexus-enterprise` repository builds one organization's complete model on top of that neutral engine.

This repository holds only authored declarations and pure carrier code. It defines capability state machines, `Regelwerk` (normative rule set) tables, `Befugnis` (authority declaration) files, and `RDF` (ontology graph format) 1.1 graphs. It also defines `Bindung` (effect binding) files, `Katalog` (reference catalog) files, `Zeitplan` (recurring schedule) files, and views.

Five hard boundaries protect portability and trust:

- **No authorization engine:** The enterprise layer never decides access. `nexus_v2` computes every right from generated declarations.
- **No shadow state or direct journal writes:** Only `nexus_v2` appends `kern.journal` (append-only journal) records. `Werkbank` (enterprise web app) and `BFF` (Go web backend) append zero journal records and hold zero shadow state.
- **No keys or secrets:** The installation key service signs envelopes. Gateway egress routes hold external credentials.
- **No installation names:** Sources omit every `Factory` (workspace group), `Stream` (team workspace), trust domain, and group path. `generator/guard` fails builds on any leak.
- **Governed `Bestand` writes:** Every governed `Bestand` (enterprise store) mutation runs inside a `Lauf` (capability run) through a `Bindung` and `Gate` (change gate). Only two controlled pre-run writes happen outside `kern.journal`: owner-bound `selbst` staging drafts with TTL and create-only intake documents (`If-None-Match: *`; Chapter 06).

A second enterprise reuses this generator and chart on a separate installation. This split rejects per-tenant kernel forks and ad-hoc backends that duplicate policy.

---

## 05.2 Tier-3 RDF 1.1 and SHACL Domain Ontology

Nexus divides vocabulary into four `Tier` (ownership tier) levels. Tier 1 (`nexus_v2/kernel/vocabulary/kernel.ttl`) fixes kernel primitives. Tier 2 (`nexus-workspaces/ontology/platform.ttl`) names `Factory`, `Stream`, and `Task` (accounting unit). Tier 3 (`nexus-enterprise/ontologie/`) defines enterprise `ex:` terms. Tier 4 lives in each installation repository and binds accounts, units, `Stream` maps, and adapters.

### Seven Turtle Files and Six Closed SHACL Shape Files

Seven `RDF` 1.1 Turtle files define classes, properties, and `SKOS` schemes. Six files in `ontologie/shapes/` apply `sh:closed true` profiles.

| Turtle File | Tier-3 Content | `SHACL` File |
|---|---|---|
| `referenz.ttl` | 70 classes, 238 properties across HR, O2C, staffing, time, finance. | `shapes/referenz.ttl` (61) |
| `betrieb.ttl` | HR requests (`ex:Personalantrag`) and `ex:Urlaubskonto`. | `shapes/betrieb.ttl` (2) |
| `normen.ttl` | Union-blind `ex:Tarifzuordnung`, `ex:RegelwerkEntwurf`, `ex:NormativVorlage`. | `shapes/normen.ttl` (5) |
| `mitteilung.ttl` | Notices (`ex:VertragsfristMitteilung`, `ex:RechnungVersand`). | `shapes/mitteilung.ttl` (2) |
| `kataloge.ttl` | Six non-person `normal` catalog classes (`ex:Katalogposition`, `ex:Feiertag`). | `shapes/kataloge.ttl` (6) |
| `psp-budget.ttl` | PSP budgets, `intern`/`extern` PSPs, epic ties, raises, cost rows. | `shapes/psp-budget.ttl` (4) |
| `wertebereiche.ttl` | 11 `SKOS` schemes for statuses, units, procurement, leave kinds. | Shapes check `sh:in` |

Every shape obeys `schemas/shacl-profile.ttl`. `generator/shacl` validates each file alone and then the merged graph with `pySHACL`. It rejects `sh:sparql`, sequence paths, nested `sh:inversePath` forms, and implicit class targets.

### 54 Domain Actions, Confidentiality Lattice, and Six Catalogs

Fifty-four files in `ontologie/aktionen/` declare each mutation, `RiskClass` (`0`–`3`), reversibility, and duties like `Vier-Augen` (four-eyes rule) or `datenschutz.fachdaten-person`.

Every bound type carries a `fleet:einstufung` mark on the five-level `DataClass` lattice: `public`, `normal`, `vertraulich`, `streng-vertraulich`, or `besonders`. Personal classes carry `fleet:personenbezogen true`, which the generator closes across `rdfs:subClassOf`.

Six bitemporal `Katalog` files under `kataloge/` (`nexus-catalog/v1`) store equipment, cost elements, service roles, qualifications, org values, and holidays. Catalogs accept only non-person `normal` types and reject personal, salary, and ranking keys.

### Why Closed Graphs Replace Naive RAG and Unsealed Views

Naive Retrieval-Augmented Generation (RAG) guesses types and legal precedence. Unsealed views drift from policies and leak row existence. Closed `RDF`/`SHACL` (graph shape validator) graphs generate JSON Schemas, `CEL` (rule expression language) predicates, and `PG18` `FORCE RLS` (forced row security) from one source.

---

## 05.3 Compilation Pipeline and `wasm-core/1` Execution

Each enterprise concern has one authored source. The offline Python 3.12 generator (`generator/`) runs under `python3 -S` with hash-pinned `.deps/`. It emits canonical `RFC 8785` (canonical JSON spec) JSON and deterministic installation bundles.

![Five-stage enterprise capability compilation pipeline from Tier-3 sources to kernel charts and wasm-core/1 bundles](../assets/fig-06-capability-compilation-pipeline.svg)

*Figure 06: Five-Stage Enterprise Capability Compilation Pipeline (`decl`, `build`, `emit-schema`, `lower`, `bind`).*

Figure 06 traces all five compilation stages from Tier-3 sources to kernel bundles. First, `decl` runs Check 1 on every YAML file, and `build` runs Checks 1 through 8 plus `Pflichten` (release verifier). Next, `emit-schema` generates `PG18` DDL and catalogs, `lower` compiles `authority.json` into driver rows, and `bind` merges Tier-4 files, patches `wasm-core/1` modules, and runs `kernel-node check`.

### Five Pipeline Stages

- **Stage 1 (`decl`, Check 1):** Pinned `decl` (declaration compiler) canonicalizes every YAML file and rejects unquoted dates, anchors, floats, and integers beyond `±2^53`.
- **Stage 2 (`build`, Checks 1–8):** `generator/build` runs schema, `pySHACL`, taint, `dispatch/1`, `DataClass`, `guard`, and `OSCAL`/`DSSE` checks. `Pflichten` (`Z3` `5.4.1`, `cvc5` `1.4.2`) decides all 48 rule-set versions (`10` `de`, `6` `tarif`, `32` `betrieb`) against the kernel baseline.
- **Stage 3 (`emit-schema`):** `emit-schema` emits catalogs and `schema-bundle.json`. It generates `PG18` `migrationSql` with `btree_gist`, five `NOBYPASSRLS` roles, `siegel.siegel_ok`, `FORCE RLS`, `_id` tables, and `C8` indexes.
- **Stage 4 (`lower`):** `generator/bind/lower.py` compiles `authority.json` into driver rows, lowering `accounts[].approval_keys` and N41 renewals (`#191`). It maps `S`, `L`, `F`, `R`, `B`, and `W` markers to `CEL` rules and drops `A` and `L/alle`.
- **Stage 5 (`bind`, Checks 1, 6, 7, 9, 10):** `generator/bind` verifies digests, merges Tier-4 files, compiles `org/s2-authority-policy.json`, renders `Helm` charts, and runs `kernel-node check`. It writes `kernel/enterprise.generated.yaml`, `budgets.yaml`, `adapters/`, `schedulers/`, `org/`, `bff/`, and `.wasm` binaries.

No stage reads clocks, hostnames, or randomness. `make determinism` builds two directories under distinct Python hash seeds and verifies identical SHA-256 digests.

### Carriers: `dispatch/1` vs. `wasm-core/1`

Nexus follows one rule: code computes, and rules decide. Signed `Regelwerk` tables decide thresholds, legal rules, and routing. Pure computation runs on two carriers:

- **`dispatch/1` (4 bound capabilities):** `kernel-core` interprets pure JSON tables in process with literals or JSON pointers (`{"$": "/event/..."}`) and zero foreign code.
- **`wasm-core/1` (18 bound capabilities):** `kernel-worker` runs `wasm32-unknown-unknown` Rust modules inside isolated child processes on `wasmtime` (`50.0.1`).

`workers/build-wasm.sh` builds all 18 crates with Rust `1.99.1`, `CHRONO_TZ_TIMEZONE_FILTER='^Europe/Berlin$'`, `-zstack-size=262144`, and `--remap-path-prefix`. `workers/verify_wasm.py` checks five carrier invariants:

- **700 KiB ceiling:** Each raw `.wasm` module stays at or below 716,800 bytes (`MAX_MODULE_BYTES`) for Kubernetes ConfigMap shards.
- **Zero host imports:** Modules import zero functions, memories, globals, or WASI calls. `kernel-worker` exits if any environment variable or descriptor above `2` exists.
- **Exact four ABI exports:** Each binary exports strictly `memory`, `alloc(i32) -> i32`, `describe() -> i64`, and `decide(i32, i32) -> i64`.
- **Deterministic sandbox caps:** `kernel-worker` turns on Cranelift NaN canonicalization and turns off SIMD, threads, GC, exceptions, and tail calls. `kernel-worker` defaults cap calls at `16` pages, `100,000` fuel, and `250 ms`. `nexus-enterprise/workers/carriers.yaml` overrides each fresh `decide` instance to `64` pages, `20,000,000` fuel, `1,000 ms`, and `10,000` table elements (proposal until measured).
- **In-place `CONFIG_SLOT` patching:** Each module carries an 8,192-byte `NXWASM1_CFG_SLOT` buffer. `bind` patches role paths in place without recompiling Rust and re-verifies the binary.

This model rejects unchecked LLMs and shared origins. Agent steps (`art: agent`) cap at `maxRiskClass == 0`, `werkzeuge: []`, `4,000` tokens per step, and `40,000` per day. `AGENT-MODE-C-PROGRESS` (`H15`) tests valid completion in `Mode C` (AI-free deterministic mode). Adapters run in isolated `adapter-<name>` namespaces, and `intake-broker` (upload broker) and `dokument-leser` (document parser) isolate uploads over `mTLS` 1.3 with `SPIFFE` identities away from `Werkbank`.

---

## 05.4 The 22 Bound Capabilities and 9 Active Reference Schedules

`nexus-enterprise` binds all 22 capabilities (`4` `dispatch/1`, `18` compiled `wasm-core/1` worker crates) alongside 48 signed rule-set files (`10` `de`, `6` `tarif`, `32` `betrieb`). The 22nd capability, `regelwerk-pflege 1.0.0`, now binds its compiled `wasm-core/1` worker crate for four-`Hold` normative governance.

### Domain 1: HR, Absence, Sick Leave, and Time (7)

| Capability (Ver, Carrier) | Owner (`RiskClass`) | Owned Types and Actions |
|---|---|---|
| `onboarding` (`6.0.0`, `dispatch/1`) | `personalverwaltung` (2) | Orchestrates `personal`, `arbeitsvertrag`, `arbeitsmittel`, `zugang`. |
| `personal` (`1.3.0`, `wasm-core/1`) | `personalverwaltung` (2) | `ex:Einheit`, `ex:Person`, `ex:PersonOrga`, `ex:Qualifikation`; `PlatzSetzen`. |
| `abwesenheit` (`4.1.0`, `dispatch/1`) | `personalverwaltung` (2) | `ex:Abwesenheit`, `ex:Urlaubskonto`; `AbwesenheitBeantragen`, `UrlaubskontoSetzen`. |
| `krankmeldung` (`2.1.0`, `wasm-core/1`) | `personalverwaltung` (2) | Art. 9 `ex:Krankmeldung` (`besonders`); `KrankmeldungSetzen`; EFZG rules. |
| `personalantrag` (`2.2.0`, `wasm-core/1`) | `personalverwaltung` (2) | `ex:Personalantrag`; `PersonalantragSetzen`; part-time, parental, maternity. |
| `zeit` (`4.3.0`, `wasm-core/1`) | `zeitwirtschaft` (2) | `ex:Zeiteintrag`, `ex:Arbeitszeit`, `ex:Leistungsnachweis`; ArbZG; batch close. |
| `offboarding` (`5.0.0`, `dispatch/1`) | `personalverwaltung` (2) | Orchestrates `zeit`, `arbeitsvertrag`, `personal`, `zugang`, `arbeitsmittel`. |

Self-service writes on `zeit`, `abwesenheit`, and `personalantrag` enforce marker `S` (`row.person == ctx.person`). `zeit 4.3.0` derives keys from `personDigest`, supports `N11c` person-targeted `Hold` (approval pause) fixes, and blocks unit leads from `ex:Arbeitszeit`.

### Domain 2: Staffing, Deployment, Contracts, and Deadlines (8)

| Capability (Ver, Carrier) | Owner (`RiskClass`) | Owned Types and Actions |
|---|---|---|
| `leistungsanfrage` (`7.6.0`, `wasm-core/1`) | `leistungsmanagement` (2) | `ex:Kunde`, `ex:Anfrage`, `ex:Leistungsvereinbarung`, `ex:Auftrag`, `ex:Position`. |
| `besetzung` (`2.2.0`, `wasm-core/1`) | `einsatzplanung` (2) | `ex:Kandidat`, `ex:Profil`; stock scans; `KandidatenSetzen`, `ProfilAnlegen`. |
| `verhandlung` (`4.0.0`, `wasm-core/1`) | `leistungsmanagement` (1) | Legacy negotiation; `ex:Verhandlungsmandat`; `VerhandlungsmandatSetzen`. |
| `verhandlung-anbietend` (`1.0.0`, `wasm-core/1`) | `leistungsmanagement` (2) | Provider split (`OD-11`/`H17`); reads non-person `ex:Preis` only. |
| `verhandlung-anfragend` (`1.0.0`, `wasm-core/1`) | `anfragende-stellen` (2) | Requester split (`OD-11`/`H17`); reads `ex:Verhandlungsmandat` only. |
| `einsatz` (`3.3.0`, `wasm-core/1`) | `einsatzplanung` (2) | `ex:Einsatz`, `ex:Einsatzzuordnung`; `EinsatzAnlegen`, `EinsatzzuordnungSetzen`. |
| `arbeitsvertrag` (`4.2.0`, `wasm-core/1`) | `personalverwaltung` (2) | `ex:Arbeitsvertrag`, `ex:Entgeltmerkmal`; `de/mindestlohn`, notice rules. |
| `vertragsfrist` (`7.0.0`, `dispatch/1`) | `leistungsmanagement` (2) | Tracks `ex:Leistungsvereinbarung` deadlines; invokes `leistungsanfrage`. |

`leistungsanfrage 7.6.0` splits negotiations across `verhandlung-anbietend` and `verhandlung-anfragend`. This split blocks cross-party reads and removes personal `ex:Profil` inputs (`H17`).

### Domain 3: Finance, Invoicing, PSP Budgets, and Costing (3)

| Capability (Ver, Carrier) | Owner (`RiskClass`) | Owned Types and Actions |
|---|---|---|
| `kalkulation` (`3.5.0`, `wasm-core/1`) | `geschaeftsleitung` (2) | `ex:Kostensatz`, `ex:Preis`; `de/sozialabgaben` rates; `PreislisteSetzen`. |
| `kostenrechnung` (`3.3.0`, `wasm-core/1`) | `rechnungswesen` (2) | `ex:Kostenstellengruppe`, `ex:Kostenstelle`, `ex:PspElement`, `ex:Kostenbuchung`. |
| `rechnung` (`3.3.0`, `wasm-core/1`) | `rechnungswesen` (2) | `ex:Rechnung`; `RechnungStellen`, `RechnungMahnen`, `RechnungZahlungSetzen`. |

`tools/psp_budget` pairs `kostenrechnung` with monthly `ex:PspElement` budgets (`intern`/`extern`) and `Vier-Augen` raises under each `Kostenstelle` owner. `bind` emits layer-neutral `budgets.yaml` (`singleWriter: "enterprise"`, 80% warn, 100% suspend).

### Domain 4: Equipment, Access, Governance, and Intake (4 Bound)

| Capability (Ver, Carrier) | Owner (`RiskClass`) | Owned Types and Actions |
|---|---|---|
| `arbeitsmittel` (`5.2.0`, `wasm-core/1`) | `systemverwaltung` (2) | `ex:Arbeitsmittel`, `ex:Miete`; `MieteBeantragen`, `MieteAusgeben`, `MieteBeenden`. |
| `zugang` (`4.0.0`, `wasm-core/1`) | `systemverwaltung` (2) | `ex:Systemzugang`; `SystemzugangSetzen` through hardened RFC 7523 `keycloak-adapter`. |
| `dokument-eingang` (`6.0.0`, `wasm-core/1`) | `posteingang` (2) | `ex:Eingangsdokument`, `ex:Dokumentfreigabe`; pre-model `C1` gate. |
| `regelwerk-pflege` (`1.0.0`, `wasm-core/1`) | `regelwerksverantwortung` (2) | `ex:NormativVorlage`, `ex:RegelwerkEntwurf`; 4-Hold three-way `SoD`. |

`dokument-eingang 6.0.0` pairs with zero-egress `dokument-leser` and `intake-broker`. Signed `betrieb/dokument-routing 1.0.0` decides 42 obligations and sends person files straight to `personalverwaltung` or `zeitwirtschaft` Holds without LLM calls. Non-person files use `extraktion 3.0.0` against stripped `Teilform` schemas. Hardened `zugang-keycloak` (`apps/adapters/internal/keycloak/authority.go:46–72, 103`, `#196`) authenticates with RFC 7523 client assertions and rejects `forgejo`, `gitops`, `B3A`, `B3B`, and `B4` group mutations fail-closed.

### Nine Active Reference Schedules (`zeitplaene/`)

Nine active `Zeitplan` files (`nexus-schedule/v1`) trigger recurring obligations across `Europe/Berlin` calendars and `betrieb/feiertage` holidays.

| Schedule ID | Cadence / Mode | Source -> Target | Prerequisites |
|---|---|---|---|
| `zeit-monatsabschluss` | `calendar-workday`, batch (200) | `ex:Einsatz` -> `zeit` | None |
| `arbeitsmittel-miete-monat` | `calendar-workday`, batch (200) | `ex:Miete` -> `arbeitsmittel` | None |
| `rechnung-monatslauf` | `calendar-workday`, batch (200) | `ex:Leistungsnachweis` -> `rechnung` | `zeit-monatsabschluss` |
| `kostenrechnung-abschluss` | `calendar`, batch (200) | `ex:Kostenstelle` -> `kostenrechnung` | `zeit-monatsabschluss`, `arbeitsmittel-miete-monat` |
| `arbeitsvertrag-entgelt-jahr` | `calendar`, batch (200) | `ex:Arbeitsvertrag` -> `arbeitsvertrag` | None |
| `kalkulation-jahreslauf` | `calendar`, batch (200) | `ex:Kostenstelle` -> `kalkulation` | None |
| `arbeitsvertrag-fristen` | `date-offset`, per-entity (1) | `ex:Arbeitsvertrag` -> `arbeitsvertrag` | None |
| `rechnung-mahnung` | `date-offset`, per-entity (1) | `ex:Rechnung` -> `rechnung` | None |
| `vertragsfrist-pruefung` | `date-offset`, per-entity (1) | `ex:Leistungsvereinbarung` -> `vertragsfrist` | None |

The Go `schedule-ticker` (schedule runner in `apps/scheduler/`) runs outside `Stream` clusters over `mTLS` 1.3 with `SPIFFE` identities. It reads snapshots only through kernel `N21b` `POST /v1/views` on `stock-*` views (`stockOnly: true`). It posts `<= 900 KiB` CloudEvents to `POST /v1/inbound`, stores watermarks in `PG18` (`verify-full`, `SCRAM-SHA-256`), and unlocks dependents after `successEnds`.

---

## 05.5 Organizational Applicability (`NS-1b`) and Proactive Governance (`NS-5`)

### Organizational Applicability and `org/applicability.json` (`NS-1b`)

`generator/org` validates the acyclic `enterprise.units` tree (`id`, `parent`, `legalEntity`, `region`, `tariffGroup`). Under `nexus_v2#242`, `bind` does zero shadow subtree closure. It forwards raw `units` and `accounts[].units` into `declarations.authority` so `kernel-core/src/authority.rs` owns `subtree(u)` for `/v1/authorize` and `PG18` `FORCE RLS`.

`bind` compiles `unitBindings` and `enterprise.ruleGovernance` into `org/applicability.json` (`org-applicability/v1`) and `org/bindings.json` (`org-bindings/v1`). Under `#196`, `generator/org/org.py:3276` also compiles the zero-PII 4-bucket `org/s2-authority-policy.json` (`RoleBucket` `B1`–`B4`, `source_account` `SF-4`, dynamic unit templates, and statutory partitions) consumed by `nexus_v2` and `apps/bff`. Its algorithmic governance actions (`RegelwerkFreigeben`, `RegelwerkAbweichen` in `generator/org` and `nexus-enterprise.yaml`) stay distinct from the 54 ontology action files under `ontologie/aktionen/`. One canonical `RFC 8785` `applicability_digest` links both files to `authority_digest`, `rule_signatures_digest`, cohorts, contracts, and duties.

Four fail-closed guards protect `org/` outputs:

- **Statutory precedence (`ORG-LAYER-PRECEDENCE`):** Lower `tarif`, `betrieb`, or `vertrag` bindings never weaken `Schicht` (normative layer) `gesetz` rules.
- **Governance `SoD` (`ORG-GOVERNANCE-SOD`):** `RegelwerkAbweichen` fails on `schicht: gesetz`, and `ownerRole` never matches `releaseRole` or `deviationRole`.
- **Two-approval Gate rule:** `gate/regel.json` guards both `org/` files under `org-governance-freigabe` (`approved >= 2` distinct non-author reviewers).
- **Startup `BFF` check:** `apps/bff` recomputes `applicability_digest`, cohort digests, and cross-file parity at startup and halts on drift.

![Abstracted Nexus Core Relationship Model linking Ontology, Org, Groups, Norms, Identities, People, Capabilities, Bestand, and Lattice](../assets/fig-13-org-identity-capability-model.svg)

*Figure 13: Nexus Core Relationship Model.*

Figure 13 maps how ontology, control-plane declarations, and identities drive capabilities, `Bestand`, and `Lattice`. Two hard walls isolate personal data and block DB-to-authority paths.

### Proactive `horizon_scan` and Zero-SMT `actor_envelope` (`NS-5`)

`bind` embeds a timestamp-free `horizonScan` (`nexus-horizon-scan/v1`) inside `schedulers/schedules.json` under `boundDigest` (`<= 900 KiB`). No extra drift scheduler runs. `horizon_scan` (drift scanner) evaluates `T-30` (`RiskClass 0` advisory Hold), `T-7` (`RiskClass 1` `gate-owner` escalation), and `T-0` (`SHA-256(subjectKey) % bucketCount` cutover). It refuses `T-90` shadow epochs.

Two splits block clock and privilege abuse:

- **Dual clocks:** `BusinessClock` (legal-day clock) scans memberships and `gueltigAb` dates. `SecurityClock` (wall-clock security timer) scans key expiry and closure TTLs. Cross-clock checks fail (`HORIZON-CLOCK-VIOLATION`).
- **Two-phase principals:** Phase A (`horizon-scanner`, `maxRiskClass == 0`) runs read-only drift scans with zero `Bestand` writes. Planned `betrieb.drift_notification_outbox` `PG18` writes wait for the modular rollout (Chapter 08). Phase B (`horizon-actor`, `maxRiskClass <= 1`) re-verifies every `payload_digest`, `idempotencyKey`, and UTC cutover.

`generator/actor_envelope/` runs pure-Python `O(N log N)` checks in `build` Check 3 and `bind` Check 9 without `SMT` solvers:

- **`A-OB2` (Risk, Limit, Effect Supremum):** Kahn and Tarjan SCC traversal checks acyclic `nutzt` and delegation graphs, risk ceilings, and monotonic limits. A port of `kernel-core/src/ladder.rs::effect_path` blocks unmediated `agent -> Act|Use|Batch` paths.
- **`A-OB4` (Temporal `SoD` and Non-Vacuity):** A calendar sweep-line checks memberships, exceptions (`<= 90` days), `gueltigAb` dates, aliases, and three-way triples with Hall's Marriage Theorem. It checks `questionsMinHolders` (default `3`) and reports day `d*`.

Two companion modules close `NS-5`. `tools/rule_store/exposure_outbox.py` emits `FORCE RLS` daily-bucket tables (`evaluation_source = false`) for 365-day EUR 250,000 monitoring without DBSP. `generator/gate/uniform_escalation.py` routes `Gate` commits through one constant-shape `PENDING_ALIGNMENT` outbox with `governance-triage` escalation and a 1-bit leakage budget.

---

## 05.6 The 90-Day `SimCity` Digital Twin (`tools/sim/`)

Mock-only tests miss month-end races, late sick notes, double assignments, and stale access revocations. Nexus tests full-enterprise behavior on the 90-day `SimCity` (enterprise digital twin) under `nexus-enterprise/tools/sim/`. That simulator lives inside `nexus-enterprise` and stays distinct from the out-of-scope hub fixture directory `simuliertes-unternehmen`.

### Authoritative Wiring and `AK-SIM-24` Purity

`tools/sim/szenarien/lebendes-unternehmen-90t.yaml` (`testdaten: true`) spans 90 days (`2026-11-14` to `2027-02-11`) across three monthly closes. `tools/sim/simulation/paths.py` reads authoritative `capabilities/`, `kataloge/`, `regelwerke/`, and `ontologie/*.ttl` with zero mock tables.

Every module in `tools/sim/simulation/` obeys `AK-SIM-24` purity. `tools/sim/test_sim.py` runs a two-pass AST scan across that package. It rejects 20 network, socket, TLS, HTTP, database, and async imports, plus `__import__`, `time.sleep`, and global `random.*`. Seeded streams (`zufall.py`) keep events deterministic.

### Non-Production Wall (`C11`/`N61`), Dual Clocks, and 16-Role Split

`tools/sim/sim_driver.py` sits outside `simulation/` to keep the core pure. Before database bootstrap or API start, `sim_driver.py` calls `GET /v1/sim/clock` (`C11`/`N61`). It aborts fail-closed on HTTP `404`, `mode != "sim"`, or `installationTyp == "prod"`.

`sim_driver.py` runs `step-day`, `accelerated` (pauses on human Holds), and `real-time` modes under three controls:

- **Dual-Clock JWT checks:** `POST /sim/holds/answer` checks `OIDC` JWT `exp` and `nbf` claims against wall time (`SecurityClock`), separate from `BusinessClock`.
- **Disjoint 16-role split:** `sim_driver.py` loads 16 groups from `tools/sim/data/organisation/organisation.yaml`. Default `humanRoles` holds `geschaeftsleitung` and `leitung-data`. Fourteen `npcRoles` answer only NPC Holds under `Vier-Augen` and skip human Holds.
- **Sanitized KPIs and scorecards:** Daily `/sim-control` snapshots enforce `INV-2` (zero personal keys) and `k >= 3` suppression. `scorecard.py` checks `historie.sha256`, rejects floats and `prod`, and blocks symlinks.

---

## 05.7 Invariants, Failure Boundaries, and Cross-Tier Connections

Every enterprise check fails closed with explicit codes and writes zero partial files.

| Invariant / Code | Enforcement Point | Fail-Closed Behavior |
|---|---|---|
| `INV9-MULTI-WRITER` | `build` Check 3 (`graph.py`) | Rejects two capabilities writing one `ex:` type. |
| `SPECTRE-TAINT` | `build` Check 3 (`graph.py`) | Blocks protected fields from agents, Holds, or `runData`. |
| `AGENT-MODE-C-PROGRESS` | `build` Check 3 (`agent_compile.py`) | Requires valid completion on `refused` without AI models. |
| `MAX_MODULE_BYTES` | `verify_wasm.py`, `kernel-worker` | Rejects `.wasm` `> 700 KiB`, imports, bad exports, or bad `CONFIG_SLOT`. |
| `SCHEDULE-READALL` / `INV-2` | `build` Check 3/6 (`schedule_compile.py`) | Rejects `besonders` or person schedules and missing `readAll`. |
| `ORG-LAYER-PRECEDENCE` | `bind` Check 9 (`generator/org`) | Blocks lower layers from weakening `gesetz` and checks `fourEyes`. |
| `A-OB2` / `A-OB4` / `HORIZON-CLOCK-VIOLATION` | `build` Check 3, `bind` Check 9 | Blocks clock crossover, risk widening, unmediated effects, and day `d*`. |
| `C11`/`N61` & `AK-SIM-24` | `sim_driver.py`, `test_sim.py` | Aborts on `prod`/`404` `/v1/sim/clock`; bans I/O imports in `simulation/`. |

### Cross-Repository Connections and Open Boundaries

- **To `nexus_v2`:** `nexus-enterprise` pins `4b87c62d` in `kernel-commit` for `decl`, `pflichten`, `kernel-node check`, `kernel-worker`, `schema-pg-adapter`, and Chart `0.2.14`–`0.2.17` ([Appendix B.5](appendix-b-reference-matrix.md#b5-pinned-toolchain-solver-container-and-commit-pin-ledger)). Upstream `nexus_v2#309` still tracks `schema-pg-adapter` RLS synthesis while `LivePostgres18SchemaCheck` tests `migrationSql` directly. Direct `SPIFFE` schedule starts also await passage rows under `nexus_v2#311`.
- **To `nexus-workspaces`:** `nexus-enterprise` reads Tier-4 `installation.yaml`, `streams/*.yaml`, and `tombstones.yaml` in `bind` without edits. It emits layer-neutral `budgets.yaml` and `schedulers/grants.json` without domain terms.
- **To `nexus-normen`:** `nexus-enterprise` shares four-layer `rule-set.schema.json`, `OSCAL` 1.2.3 layouts, `DSSE` envelopes, and `BINDING_V2` `FORCE RLS` for `Normen-Linse` (effective norm lens) and `Lattice` (topology view).
- **To `nexus_iac`:** `nexus-enterprise` delivers `kernel/enterprise.generated.yaml`, `budgets.yaml`, and adapter configs through pull requests before `Argo CD` syncs. `release.py drift --pull` and `Gate` verify every PR. `nexus-enterprise` consumes `workspace-cost-statement/v1` rows for exact PSP and `Kostenstelle` rollups.

---

## Key Takeaways

- **One neutral kernel, one enterprise repo:** `nexus-enterprise` owns business semantics and keeps installation names out of sources.
- **Closed `RDF`/`SHACL` stops drift:** Seven Turtle graphs, six closed shape files, and 54 ontology actions drive schemas, `CEL` rules, and `FORCE RLS`.
- **Code computes, rules decide:** Four `dispatch/1` tables and 18 `<= 700 KiB` `wasm-core/1` modules (`22/22` bound) run beside 48 signed rule sets.
- **Proactive checks need zero heavy engines:** `org/applicability.json` (`NS-1b`), `org/s2-authority-policy.json` (4-bucket S2 policy), dual-clock `horizon_scan`, and `A-OB2`/`A-OB4` checks (`NS-5`) catch drift before merge.
- **Digital-twin runs replace mocks:** `tools/sim/` runs an `AK-SIM-24` pure 90-day `SimCity` simulation behind the `C11`/`N61` wall and 16-role split.
