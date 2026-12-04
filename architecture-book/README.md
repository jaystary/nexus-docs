# The Nexus Architecture Book

## Preface

The Nexus Architecture Book documents the design, security boundaries, and verification evidence of the Nexus platform across five independent Git repositories. Those five repositories are `nexus_v2`, `nexus-workspaces`, `nexus_iac`, `nexus-enterprise`, and `nexus-normen`. The sibling hub directory `simuliertes-unternehmen` holds a separate simulation fixture company and stays outside this five-repository platform scope.

Nexus runs automated enterprise work, with or without AI agents, under declared rules and cryptographic proof. The deterministic kernel (`nexus_v2`) records every run step, human approval, external effect, and usage unit in an append-only PostgreSQL 18 journal. Every downstream layer consumes strictly versioned canonical JSON contracts and never forks kernel logic.

All facts, counts, and version pins match the verified baseline commits in [Appendix B.1](chapters/appendix-b-reference-matrix.md#b1-five-repository-inventory-and-verified-counts) (`2026-12-04`). Repositories advance independently on `main`. [Appendix B.6](chapters/appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries) records every open and unverified boundary, and [Appendix B.7](chapters/appendix-b-reference-matrix.md#b7-auditor-ready-berechtigungskonzept-and-verfahrensdokumentation-summary) summarizes the auditor-ready `Berechtigungskonzept`. Each chapter separates machine-checked proofs from bounded checks, solver decisions, deterministic tests, and unverified cloud tasks.

## How to Read This Book

Choose a reading path that fits your engineering role:

- **System Architects:** Read Part I (Chapters 01–02) first. Study [Appendix B](chapters/appendix-b-reference-matrix.md) to trace every boundary across all five repositories.
- **Kernel and Formal-Methods Engineers:** Start with Chapter 02 and Part II (Chapters 03–04). Check the claim taxonomy and proof locations in [Appendix B](chapters/appendix-b-reference-matrix.md).
- **Enterprise Application Developers:** Read Part III (Chapters 05–06) to inspect ontologies, capabilities, `Werkbank`, `BFF`, `MCP`, `intake-broker`, and CLI.
- **Compliance and Rule-Graph Engineers:** Read Part IV (Chapters 07–08) to trace extraction, `OSCAL` provenance, `FORCE RLS`, and governance.
- **Platform and Cloud Operators:** Read Part V (Chapters 09–10) to configure `vCluster` Streams, `Kata` isolation, `OpenTofu`, and witnesses.

Keep [Appendix A](chapters/appendix-a-glossary.md) open while you read. Every German term, Nexus name, and identifier family carries one locked meaning across all chapters.

## ASD-STE100 Conformance Note

Every chapter and appendix in this book follows ASD-STE100 controlled technical English:

1. Limit each descriptive sentence to 25 words. Prefer 12 to 18 words per sentence.
2. Limit each procedural step and glossary definition to 20 words.
3. Write in active voice and present tense for architecture facts. Name the component that does each action.
4. Use imperative mood for operator commands, review rules, and verification procedures.
5. Keep one meaning per word. Use simple verbs such as `use`, `help`, `let`, `shows`, `runs`, `checks`, and `builds`.
6. Keep registered Technical Names verbatim from [Appendix A](chapters/appendix-a-glossary.md). Add a short plain-English gloss on first use in each chapter.
7. Exclude secrets, personal home paths, real personal data, and 12-digit AWS account identifiers from all text and diagrams.

## Table of Contents

### Part I: Foundations and Verification Methods

- **Chapter 01:** [What Nexus Is and What It Does](chapters/01-what-nexus-is-and-does.md).  
  End-to-end execution, four-tier ownership, separated runtime planes, `OD-NS-09` terms, `Mode C`, and five-repository composition.
- **Chapter 02:** [Methods, Formal Techniques, and Why We Use Them](chapters/02-methods-techniques-and-why.md).  
  Seven-layer verification pyramid, `Lean 4`, `Aeneas`, `Kani`, dual-solver `SMT`, `kernel-drt`, `kernel-sim`, and cryptographic provenance.

### Part II: The Deterministic Nexus Kernel (`nexus_v2`)

- **Chapter 03:** [Kernel State Machine, Runs, Holds, and Authority](chapters/03-kernel-state-machine-and-authority.md).  
  Pure core `no_std` crates, journal-folded `Lauf` transitions, live Hold v3 `WebAuthn`, 4-bucket org-derived authority (`A5-v2`, `A1-Admin`), Store-2 `AuthEpoch`, and journaled `e_krl`.
- **Chapter 04:** [Rule Evaluation, Obligations, and Sealed Persistence](chapters/04-kernel-rules-obligations-and-persistence.md).  
  16-byte `DtNode` arenas, four-layer `Schicht` precedence, `Pflichten` obligations, `BINDING_V2` `FORCE RLS`, `LOGGED` nonces, `C2SP`, `SCITT`, and `D17` pseudonymous replay.

### Part III: Enterprise Domain Model and Surfaces (`nexus-enterprise`)

- **Chapter 05:** [Enterprise Domain Model, Ontology, and Capabilities](chapters/05-enterprise-ontology-and-capabilities.md).  
  Tier-3 `RDF`/`SHACL` ontology, deterministic compilation, 22 bound capabilities (`4` `dispatch/1`, `18` `wasm-core/1`), 48 rule sets, `org/s2-authority-policy.json`, hardened `zugang-keycloak`, and `SimCity`.
- **Chapter 06:** [Human and Agent Surfaces: Werkbank, BFF, MCP, Intake, and CLI](chapters/06-human-and-agent-surfaces.md).  
  `Rule-1` neutrality, six archetypes, Hold v3 `WYSIWYS`, 5-tab `/mitglieder`, 45-route `BFF`, `MCP` (`DPoP`, `LOGGED` nonces, standing OBO), `intake-broker`, `PKCE` CLI, and Nexus Federation Protocol.

### Part IV: Normative Compiler and Rule Governance (`nexus-normen`)

- **Chapter 07:** [From Law to Signed Rule: The nexus-normen Pipeline](chapters/07-normen-pipeline-and-oscal-provenance.md).  
  Zero-egress `normativ-leser` (`seccomp-bpf`), `deviation_gate`, `OSCAL` 1.2.3 provenance, `DSSE`, `Pflichten`, and `QF_LIA` cohorts.
- **Chapter 08:** [Rule Store, Effective Norm Lens, and 4-Hold Governance](chapters/08-rule-store-effective-lens-and-governance.md).  
  Store-1 `rule_store` (`evaluation_source = false`), `FORCE RLS`, `Normen-Linse`, `CRIT-07`, `normen-api` (`30` paths) live `e_auth` & `SF-6` SoD, `horizon_scan`, and `Regelwerk-Pflege`.

### Part V: Workspace Isolation and AWS Cloud Base (`nexus-workspaces`, `nexus_iac`)

- **Chapter 09:** [Workspaces, Isolation Boundaries, and Developer Surfaces](chapters/09-workspaces-isolation-and-dev-surfaces.md).  
  `workspace-controller`, `vCluster` Streams, 17 `CEL` policies, `B3A` partition lock, FGAP v2 pruning, `<= 10 s` Forgejo reconciler, `Kata`, `Connect Portal`, `Unkernel`, and `CUR 2.0` budgets.
- **Chapter 10:** [Infrastructure, Key Custody, and End-to-End Verification](chapters/10-infrastructure-key-custody-and-verification.md).  
  `OpenTofu` roots, EKS `1.36`, `Cilium`, `SPIRE`, `agentgateway`, `PgBouncer`, `host-chart` `0.1.57` (9-field `authorityStore`), KMS custody, `D17` witnesses, and verification pipeline.

### Appendices

- **Appendix A:** [Registered Technical Names, Identifier Families, and ASD-STE100 Glossary](chapters/appendix-a-glossary.md).  
  Locked spellings, author rules, `OD-NS-09` terminology map, identifier family key, and active-voice definitions of at most 20 words.
- **Appendix B:** [Cross-Repository Reference Index, Verification Evidence Matrix, and `Berechtigungskonzept`](chapters/appendix-b-reference-matrix.md).  
  Subsystem-to-repository map, `A1`–`P1` proof matrix, line budgets, pin-skew ledger, pinned toolchains, open boundaries, and auditor-ready `Berechtigungskonzept` & `Verfahrensdokumentation` summary.

## List of Figures

| Figure | Title | Chapter | Canonical Asset Path |
|---|---|---|---|
| Figure 01 | Four-Tier Ownership Contract, Five-Repository DAG, and Runtime Planes | [Chapter 01](chapters/01-what-nexus-is-and-does.md) | `assets/fig-01-four-tier-architecture.svg` |
| Figure 02 | End-to-End Request Paths, Authority Checks, and Cryptographic Evidence Chain | [Chapter 01](chapters/01-what-nexus-is-and-does.md) | `assets/fig-02-request-and-authority-flow.svg` |
| Figure 03 | Seven-Layer Nexus Verification Pyramid | [Chapter 02](chapters/02-methods-techniques-and-why.md) | `assets/fig-03-verification-pyramid.svg` |
| Figure 04 | Durable `Lauf` Lifecycle, Gate Passage, and Hold Pauses | [Chapter 03](chapters/03-kernel-state-machine-and-authority.md) | `assets/fig-04-kernel-run-hold-lifecycle.svg` |
| Figure 05 | Rule Sealing, 16-Byte `DtNode`, Sealed PostgreSQL 18 RLS, and Evidence Pipeline | [Chapter 04](chapters/04-kernel-rules-obligations-and-persistence.md) | `assets/fig-05-sealed-rls-and-evidence.svg` |
| Figure 06 | Five-Stage Enterprise Capability Compilation Pipeline (`decl`, `build`, `emit-schema`, `lower`, `bind`) | [Chapter 05](chapters/05-enterprise-ontology-and-capabilities.md) | `assets/fig-06-capability-compilation-pipeline.svg` |
| Figure 07 | Human and Agent Surface Trust Boundaries (`Werkbank`, `BFF`, `MCP`, `intake-broker`, CLI) | [Chapter 06](chapters/06-human-and-agent-surfaces.md) | `assets/fig-07-surfaces-and-mcp-boundary.svg` |
| Figure 08 | Five-Stage `nexus-normen` Pipeline, Zero-Egress Boundary, and Fleet Impact | [Chapter 07](chapters/07-normen-pipeline-and-oscal-provenance.md) | `assets/fig-08-normen-five-stage-pipeline.svg` |
| Figure 09 | Four-Hold Three-Way Separation-of-Duties Workflow in `Regelwerk-Pflege` | [Chapter 08](chapters/08-rule-store-effective-lens-and-governance.md) | `assets/fig-09-four-hold-normen-governance.svg` |
| Figure 10 | Workspace Isolation Boundaries, `Connect Portal`, and `Unkernel` Hybrid Desktop | [Chapter 09](chapters/09-workspaces-isolation-and-dev-surfaces.md) | `assets/fig-10-workspace-isolation-and-unkernel.svg` |
| Figure 11 | AWS Installation Topology, Key Custody Boundaries, and Off-Host Witness | [Chapter 10](chapters/10-infrastructure-key-custody-and-verification.md) | `assets/fig-11-cell-infrastructure-and-key-custody.svg` |
| Figure 12 | Multi-Repo PIN Promotion, `RiskClass 3` Gate, `Argo CD` Sync, and Verification Pipeline | [Chapter 10](chapters/10-infrastructure-key-custody-and-verification.md) | `assets/fig-12-ci-and-live-verification-flow.svg` |
| Figure 13 | Nexus Core Relationship Model | [Chapter 05](chapters/05-enterprise-ontology-and-capabilities.md) | `assets/fig-13-org-identity-capability-model.svg` |
