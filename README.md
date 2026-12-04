# Nexus Documentation Hub (`nexus-docs`)

**Cross-repository documentation hub, architecture handbook, executive guide, and onboarding/verification map for the six-repository Nexus platform.**

Nexus executes regulated enterprise work — with or without AI agents — under declared rules, live fail-closed authority checks, and cryptographic proof. **Code computes, rules decide, and the deterministic kernel records every step, human approval, external effect, and cost unit in an append-only PostgreSQL 18 journal.**

---

## Six-Repository Platform Map

All six platform repositories sit side by side under one workspace directory (`nexus-hub/`, alongside the separate simulation fixture directory `simuliertes-unternehmen/` outside the platform boundary) and compose strictly through versioned canonical JSON, OpenAPI, Helm, and SPIFFE/DSSE contracts (zero forked kernel internals):

| Repository | Verified HEAD (`2026-12-04`) | Stack | Owned Responsibility | Authoritative Specs & Rules | Testing & Verification Entrypoint |
|---|---|---|---|---|---|
| [**`nexus_v2`**](https://github.com/jaystary/nexus_v2) | `0e625a6` | Rust (`1.99.1`), Lean 4, Kani, Quint/TLC, PG18 | Deterministic `#![no_std]` kernel core (`kernel-core`, `kernel-load`), journal-backed run engine (`kernel-shell`, `kernel-node`, 64 OpenAPI routes), Store-2 `epoche/befugnis/{factory}` + KMS-DEK crypto-shredding, 4-bucket Org-Derived Authority (`B1`–`B4`, `A1-Admin`, live N21 `/v1/authority/*`), Hold v3 `WebAuthn` (`UV=true`, `first-party` channel wall), `wasm-core/1` carrier (`kernel-worker`), canonical `decl` & dual-solver `pflichten` (Z3 `5.4.1` + cvc5 `1.4.2`), sealed RLS (`schema-pg-adapter`), and `replay-verifier`. | `README.md`, `REPORT.md`, `AGENTS.md`, `kernel/README.md`, `docs/README.md`, `docs/guide/{concepts,effects,api,evidence}.md` | `kernel/TESTING.md` · `make -C kernel pre-ci` (plus `modell`, `kani`, `quint`, `drt`, `pflichten`, `journal-pg`, `rows-pg`, `driver-pg`, `kill-pg`) |
| [**`nexus-workspaces`**](https://github.com/jaystary/nexus-workspaces) | `b7dbe6f` | Rust, Helm, Kubernetes CEL, Python | Multi-tenant `vCluster` Streams, `workspace-controller` (canonical `/{factory}/{stream}/{role}` Realm Group reconciliation under Keycloak 26.8.2 FGAP v2 with desired-set pruning, `B3A` partition co-sign lock `nexus-partition-cosign-v1`, active Forgejo push-reconciler `<= 10 s`, `--cookie-refresh=2m`, `key-authority` `keys.json`), 15 Kani proofs, 17 CEL `ValidatingAdmissionPolicy` rules, Kata microVM (`runtime: sandboxed`) Streams, `W10` data-class model clearance, `W11` gateway day caps, `W58–W65` epic budgets, `Connect Portal`, `terminal-workbench` / `Unkernel` desktop, isolated `charts/adapter` & `charts/scheduler`, and Tier-2 platform ontology. | `README.md`, `SPEC.md`, `AGENTS.md`, `docs/README.md`, `docs/guide/concepts.md`, `docs/walkthrough.md`, `docs/host-prerequisites.md` | `docs/guide/testing.md` · `make pre-ci` (plus `kani-proofs`, `verify-kernel-live`, `controller-image`) |
| [**`nexus_iac`**](https://github.com/jaystary/nexus_iac) | `d1f0178` | OpenTofu (`1.12.12`), Terragrunt (`1.2.1`), Helm (`4.0.4`), dbt, Python | AWS EKS installation base (`eu-central-1`), `host-chart` `0.1.57`, Zentrale RDS PG18 (`kern`, `enterprise`, `rule_store`), Keycloak (dark Nexus theme, Back-Channel Logout, opt-in RFC 7523 `forge.oidc`), distinct-team hardware `Kind::KeyAuthority` keys, offline Tier-0 `ownerRole`, Store-2 KMS per-subject DEK & WORM prefix separation (`9`-field `authorityStore`), Forgejo, Argo CD, SPIRE, ESO, AgentGateway + `oauth2-proxy`, Mimir/OTel, optional `spec.core` & `spec.components.normen`, CUR 2.0 `ledger/`, and off-host `infra/witness/`. | `README.md`, `docs/SPEC.md`, `AGENTS.md`, `docs/README.md`, `tools/ausrollen/ausserhalb-iac.md`, `docs/probe-runs.md`, `docs/origin.md`, `docs/verified.md` | `docs/testing.md` · `make pre-ci` (plus `make toolchain`, `make installation-diff INSTALLATION=<name>`) |
| [**`nexus-enterprise`**](https://github.com/jaystary/nexus-enterprise) | `7f4f8f5` | Python, Go, TypeScript, Rust (`wasm32`), Helm | Enterprise domain ontology (`ontologie/`, 54 actions), 22/22 bound capabilities (`capabilities/`, `workers/`), 48 signed `regelwerke/` + `herkunft/`, S2 4-bucket authority policy (`befugnis/`, `org/s2-authority-policy.json`), hardened RFC 7523 `zugang-keycloak` (B3A/B3B/B4/`forgejo`/`gitops` denylist), deterministic `build`/`bind` generator, and human/agent surfaces (`apps/werkbank` incl. Hold v3 WYSIWYS & 5-tab `/mitglieder`, `apps/bff` 45 OpenAPI paths & live N21 proxy, `apps/mcp` PG18 `LOGGED` nonce store + RFC 9449 DPoP + Standing-Only AI OBO ceiling, `apps/intake-broker`, `apps/adapters`, `apps/dokument-leser`, `apps/cli`, `apps/scheduler`). | `README.md`, `SPEC.md`, `AGENTS.md`, `E2E.md`, `apps/{bff,mcp,intake-broker}/README.md` | `TESTING.md` · `make pre-ci` (plus `make build`, `make bind`, `make determinism`, `make acceptance`) |
| [**`nexus-normen`**](https://github.com/jaystary/nexus-normen) | `e9993bb` | Python, Rust (`1.99.1`), PG18, Helm, OCI | Domain-agnostic normative compiler, zero-egress Python (PEP 578) & Rust (`normativ-leser`, `seccomp-bpf`) extraction, NIST OSCAL 1.2.3 & Ed25519 DSSE provenance, compositional + parametric dual-solver SMT verification, PG18 `FORCE RLS` knowledge, template-delta & Normenschnitt rollup graph + Rust `normen-ingest`, `regelwerk-pflege` governance pack (`regelwerk-steuerung` across 33 roles, `SF-6`, Hold 2b blindness & `Tarifvorrang` zero-oracle redaction), `normen-api` (`30` OpenAPI paths + live N21 `e_auth` HTTP/2 SPIFFE mTLS binding), `normen-intake`, `normen-seed`, `charts/normen`, and reproducible OCI containers. | `README.md`, `SPEC.md`, `AGENTS.md`, `docs/README.md`, `docs/HANDOVER.md`, `fixtures/corpus/README.md`, `fixtures/baseline/nexus-syn/README.md` | `docs/testing.md` & `SPEC.md` (§10) · `make pre-ci && make helm-check` (plus `rust-check`, `rust-parity`, `test-pg18-live`, `test-smt-live`, `containers-verify`, `ci`) |
| [**`nexus-docs`**](https://github.com/jaystary/nexus-docs) *(this repo)* | `main` | Markdown, SVG, HTML, PDF, Python linters | Six-repository documentation hub, canonical architecture reference, **Nexus Federation Protocol** (`docs/nexus-federation-protocol.md`), auditor-ready `Berechtigungskonzept & Verfahrensdokumentation` summaries, role-based onboarding & verification guide, English Architecture Handbook (ASD-STE100), and German PO & Executive Guide. | [`README.md`](README.md), [`AGENTS.md`](AGENTS.md), [`docs/nexus-federation-protocol.md`](docs/nexus-federation-protocol.md), [`docs/onboarding-and-verification.md`](docs/onboarding-and-verification.md), [`architecture-book/README.md`](architecture-book/README.md), [`executive-guide-de/README.md`](executive-guide-de/README.md) | [`docs/onboarding-and-verification.md`](docs/onboarding-and-verification.md) · `make lint` & `make build` |

---

## Canonical Reference Architecture (`nexus` / `nexus-syn` / `Nexus Syn`)

Across documentation, staging installations, and reference fixtures, Nexus enforces one canonical naming, isolation, and governance baseline (engine source code stays strictly installation- and company-neutral):

| Dimension | Canonical Value |
|---|---|
| **Installation / Cell / Keycloak Realm / ECR / Forgejo Org** | `nexus` (declarations repo `nexus/declarations`, realm `nexus`) |
| **Internal DNS Zones** | `streams.nexus.internal` (Streams) · `apps.nexus.internal` (Enterprise applications) |
| **SPIFFE Trust Domain & Label Prefix** | `nexus.internal` · `ws.nexus.internal` |
| **Factory ID & Group Path Root** | `nexus-syn` (`/nexus-syn/...`) |
| **Reference Company Display Name** | **`Nexus Syn`** (plain name, no legal-form suffix) |
| **Primary Enterprise Stream** | `unternehmen` (`https://unternehmen.apps.nexus.internal`) |
| **Organizational Units (`einheiten`)** | `data`, `ai`, `verwaltung`, `betrieb`, `kunde-a` |
| **Reference Identities** | `probe-nexus`, `emil`, `br-eins`, `br-zwei` |
| **Reference Company Tariff Track** | `tarif/nexus-syn-haustarif` (alongside `tv-l`, `tvoed-vka`, `zeitarbeit-gvp-dgb`) |
| **Normative Precedence Layers (`schicht`)** | 4 strict layers: `gesetz > tarif > betrieb > vertrag` |
| **Confidentiality Lattice (`DataClass`)** | 5 tiers: `public < normal < vertraulich < streng-vertraulich < besonders` (GDPR Art. 9) |
| **Blast-Radius Severity (`RiskClass`)** | 4 levels: `0` (low-impact, bounded reversible) · `1` (operational, compensated within an undo window) · `2` (significant: releases, forks, unreviewed external writes; unknown objects default to `2` under `F3`) · `3` (constitutional: kernel updates, foreign Gate keys) |

### Four Architectural Boundaries

```text
  [1] Platform & Cloud Base (nexus_iac + nexus-workspaces)
      EKS host · Keycloak (nexus) · Forgejo (nexus/declarations) · Argo CD · SPIRE (nexus.internal)
      vCluster Streams (unternehmen, ...) · Kata microVMs · 17 CEL Admission Policies · CUR 2.0 Ledger
                                          │
                                          ▼
  [2] Deterministic Kernel Core (nexus_v2)
      #![no_std] CEL & 16-byte DtNode · Durable PG18 Journal · Fail-Closed Authority & Gate
      Hold & 3-Way SoD · Isolated wasm-core/1 Workers · C2SP Witness & IETF SCITT Evidence
                                          │
              ┌───────────────────────────┴───────────────────────────┐
              ▼                                                       ▼
  [3] Enterprise Model & Surfaces (nexus-enterprise)      [4] Normative Pipeline & Store (nexus-normen)
      RDF/SHACL Ontology · Capabilities · Signed Rules        Zero-Egress Extract (PEP 578 + seccomp-bpf)
      Deterministic build / bind Generator                    OSCAL 1.2.3 & Ed25519 DSSE · Z3 + cvc5 SMT
      Werkbank · BFF · MCP · intake-broker · CLI              PG18 FORCE RLS rule_store (evaluation_source=false)
                                                              normen-api · normen-intake · normen-seed · charts/normen
```

---

## Published Handbooks in This Repository

> **Baseline Note:** The two compiled handbooks below are frozen, lint-verified **`2026-12-04` baseline editions** whose exact five-repository commit pins (`nexus_v2 @ 0e625a6`, `nexus-workspaces @ b7dbe6f`, `nexus_iac @ d1f0178`, `nexus-enterprise @ 7f4f8f5`, `nexus-normen @ e9993bb`) and verified counts match [`architecture-book/chapters/appendix-b-reference-matrix.md`](architecture-book/chapters/appendix-b-reference-matrix.md#b1-five-repository-inventory-and-verified-counts). Live repositories continue to advance on `main`; consult each repository's `README.md` and `SPEC.md` for post-baseline changes.
>
> **Auditor-Ready `Berechtigungskonzept` & `Verfahrensdokumentation`:** See [Architecture Book Appendix B.7](architecture-book/chapters/appendix-b-reference-matrix.md#b7-auditor-ready-berechtigungskonzept-and-verfahrensdokumentation-summary) (English engineering & audit mapping) and [Executive Guide Kapitel 07](executive-guide-de/chapters/07-datenschutz-trennung-reifegrad.md#berechtigungskonzept-und-verfahrensdokumentation) (German management & works-council summary).
>
> **External Systems Integration (`Nexus Federation Protocol`):** See [`docs/nexus-federation-protocol.md`](docs/nexus-federation-protocol.md) for the standalone developer specification covering all 4 open federation contracts, Ricardian versioned capability templates, System-Driven Canonical Filing (*Systemgeführte Ablage*), and the narrow M365 Graph WIF edge-shim exception.

### 1. Nexus Architecture Handbook (English, ASD-STE100)

- **Source & Table of Contents:** [`architecture-book/README.md`](architecture-book/README.md)
- **Chapters:** `architecture-book/chapters/` — 10 technical chapters across 5 parts plus [Appendix A (Glossary & Registered Terms)](architecture-book/chapters/appendix-a-glossary.md) and [Appendix B (Cross-Repo Reference & Verification Matrix)](architecture-book/chapters/appendix-b-reference-matrix.md)
- **Diagrams:** `architecture-book/assets/` — 13 vector SVG architecture diagrams (`fig-01` through `fig-13`)
- **Built Editions:**
  - [`architecture-book/dist/nexus-architecture-book.html`](architecture-book/dist/nexus-architecture-book.html) — standalone self-contained HTML edition
  - [`architecture-book/dist/nexus-architecture-book.pdf`](architecture-book/dist/nexus-architecture-book.pdf) — print-ready A4 PDF edition

### 2. Product Owner & Executive Guide (Deutsch)

- **Quelle & Inhaltsverzeichnis:** [`executive-guide-de/README.md`](executive-guide-de/README.md)
- **Kapitel:** `executive-guide-de/chapters/` — 8 Kapitel in kontrolliertem Fachdeutsch (angelehnt an ASD-STE100) plus verbindliches [Fach-Glossar](executive-guide-de/chapters/anhang-glossar.md)
- **Abbildungen:** `executive-guide-de/assets/` — 7 Vektor-SVGs (`fig-01` bis `fig-07`)
- **Publikationsdateien:**
  - [`executive-guide-de/dist/nexus-leitfaden-po-geschaeftsfuehrung.html`](executive-guide-de/dist/nexus-leitfaden-po-geschaeftsfuehrung.html) — eigenständige HTML-Ausgabe (responsive, Live-Suche, Hell-/Dunkelmodus)
  - [`executive-guide-de/dist/nexus-leitfaden-po-geschaeftsfuehrung.pdf`](executive-guide-de/dist/nexus-leitfaden-po-geschaeftsfuehrung.pdf) — druckfertige A4-PDF-Ausgabe

---

## Role-Based Onboarding & Reading Paths

| Role | Start Here in `nexus-docs` | Next Authoritative Repo Docs |
|---|---|---|
| **System Architects** | [Architecture Book Ch. 01–02](architecture-book/chapters/01-what-nexus-is-and-does.md), [`docs/nexus-federation-protocol.md`](docs/nexus-federation-protocol.md), [Appendix B](architecture-book/chapters/appendix-b-reference-matrix.md), [`docs/onboarding-and-verification.md`](docs/onboarding-and-verification.md) | `nexus_v2/REPORT.md`, `nexus-normen/SPEC.md`, `nexus_iac/docs/SPEC.md` |
| **Kernel & Formal-Methods Engineers** | [Architecture Book Ch. 02–04](architecture-book/chapters/02-methods-techniques-and-why.md), [Appendix B.3](architecture-book/chapters/appendix-b-reference-matrix.md#b3-verification-claim-taxonomy-and-kernel-property-matrix) | `nexus_v2/kernel/README.md`, `nexus_v2/kernel/TESTING.md`, `nexus_v2/AGENTS.md` |
| **Enterprise & External System Developers** | [`docs/nexus-federation-protocol.md`](docs/nexus-federation-protocol.md), [Architecture Book Ch. 05–06](architecture-book/chapters/05-enterprise-ontology-and-capabilities.md), [`docs/onboarding-and-verification.md`](docs/onboarding-and-verification.md) | `nexus-enterprise/README.md`, `nexus-enterprise/SPEC.md`, `nexus-enterprise/TESTING.md`, `nexus-enterprise/E2E.md` |
| **Compliance & Norm-Graph Engineers** | [Architecture Book Ch. 07–08](architecture-book/chapters/07-normen-pipeline-and-oscal-provenance.md), [Executive Guide Kap. 05](executive-guide-de/chapters/05-normen-gesetze-tarife.md) | `nexus-normen/README.md`, `nexus-normen/SPEC.md`, `nexus-normen/docs/testing.md`, `nexus-normen/docs/HANDOVER.md`, `nexus-normen/AGENTS.md` |
| **Platform & Cloud Operators** | [Architecture Book Ch. 09–10](architecture-book/chapters/09-workspaces-isolation-and-dev-surfaces.md), [`docs/onboarding-and-verification.md`](docs/onboarding-and-verification.md) | `nexus_iac/README.md`, `nexus_iac/tools/ausrollen/ausserhalb-iac.md`, `nexus-workspaces/README.md`, `nexus-workspaces/SPEC.md` |
| **Product Owners & Executives (DE)** | [Executive Guide Vorwort](executive-guide-de/README.md), [Kap. 01](executive-guide-de/chapters/01-was-nexus-ist.md), [Kap. 08 Praxisleitfaden](executive-guide-de/chapters/08-praxisleitfaden-po-und-fuehrung.md), [Fach-Glossar](executive-guide-de/chapters/anhang-glossar.md) | [Architecture Book Appendix A](architecture-book/chapters/appendix-a-glossary.md) (EN/DE bridge) |
| **Auditors, Compliance & Works Council** | [Appendix B.7 `Berechtigungskonzept`](architecture-book/chapters/appendix-b-reference-matrix.md#b7-auditor-ready-berechtigungskonzept-and-verfahrensdokumentation-summary), [Executive Guide Kap. 07 `Berechtigungskonzept`](executive-guide-de/chapters/07-datenschutz-trennung-reifegrad.md#berechtigungskonzept-und-verfahrensdokumentation), [Architecture Book Ch. 03](architecture-book/chapters/03-kernel-state-machine-and-authority.md) | `nexus_v2/REPORT.md`, `nexus-enterprise/org/s2-authority-policy.json`, `nexus-normen/SPEC.md` |

---

## Cross-Repository Verification & Build Commands

For full prerequisites, claim levels, and workspace setup across all six repositories, see [`docs/onboarding-and-verification.md`](docs/onboarding-and-verification.md).

### Rebuilding & Linting `nexus-docs`

Both handbooks carry automated style, link, SVG XML, and hygiene linters:

```sh
# Lint both handbooks (ASD-STE100 English + controlled German + links + SVG XML + hygiene)
make lint

# Rebuild both standalone HTML and print-ready A4 PDF editions (runs make lint first)
make build
```

Individual handbook targets are also available: `make lint-arch`, `make lint-exec`, `make build-arch`, and `make build-exec`.

### Offline Pre-CI Entrypoints Across the Six Repositories

| Repository | Offline Pre-CI Command | Testing Reference |
|---|---|---|
| `nexus_v2` | `make -C kernel pre-ci` | `kernel/TESTING.md` |
| `nexus-workspaces` | `make pre-ci` | `docs/guide/testing.md` |
| `nexus_iac` | `make pre-ci` | `docs/testing.md` |
| `nexus-enterprise` | `make pre-ci` | `TESTING.md` |
| `nexus-normen` | `make pre-ci && make helm-check` | `docs/testing.md` & `SPEC.md` (§10) |
| `nexus-docs` | `make lint` *(handbooks)* + manual link/hygiene check *(root hub docs)* | [`docs/onboarding-and-verification.md`](docs/onboarding-and-verification.md) |

---

## Contributing & Governance

See [`AGENTS.md`](AGENTS.md) for documentation accuracy rules, canonical naming conventions, ASD-STE100 / controlled-German lint requirements, strict hygiene rules (zero secrets, zero 12-digit AWS account IDs, zero personal home paths, zero AI attribution), and PR review requirements.
