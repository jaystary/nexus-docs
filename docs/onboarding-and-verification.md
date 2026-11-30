# Cross-Repository Onboarding & Verification Guide

This guide gives engineers and operators a single factual reference for setting up the six-repository Nexus workspace, navigating cross-repo dependencies, and running each repository's verified test and build targets.

---

## 1. Local Workspace Layout

Clone the six platform repositories as siblings under one parent directory (`nexus-hub/`) and place feature worktrees under `nexus-hub/worktrees/`. That sibling layout allows `nexus-normen`'s optional local sibling `nexus-enterprise` parity tests (when run from the main checkout or supported relative paths) to resolve cleanly without polluting `main`:

```text
nexus-hub/
├── nexus_v2/                  # Deterministic Rust + Lean 4 kernel, decl, pflichten, adapters, witness verifier
├── nexus-workspaces/          # vCluster Streams, workspace-controller, 17 CEL policies, Kata, Connect Portal
├── nexus_iac/                 # AWS EKS/RDS/Keycloak/Forgejo/Argo CD/SPIRE OpenTofu + Terragrunt + Host Helm charts
├── nexus-enterprise/          # Ontology, capabilities, signed regelwerke, build/bind generator, Werkbank/BFF/MCP/CLI
├── nexus-normen/              # Zero-egress norm compiler, OSCAL/DSSE, SMT, PG18 FORCE RLS rule_store, normen-{api,intake,seed}
├── nexus-docs/                # Cross-repo documentation hub, English Architecture Book, German Executive Guide
├── simuliertes-unternehmen/   # Separate read-only simulation fixture company (outside the six-repo platform boundary)
└── worktrees/                 # Isolated git worktrees per branch/PR (never commit directly on main)
```

---

## 2. Simplified Kernel-Pin & Contract Topology

The six platform repositories compose through versioned, digest-pinned contracts (zero forked kernel internals). Beyond the simplified kernel-pin flow below, `nexus-enterprise` also consumes `nexus-workspaces` Stream/boundary contracts (`nexus-workspaces/SPEC.md` §8.5) and `nexus-normen` rule-store APIs, while `nexus-normen` carries optional local parity tests against `nexus-enterprise` rule sets and capability manifests:

```text
                 ┌───────────────────────────┐
                 │         nexus_v2          │
                 │  kernel-core / load /     │
                 │  shell / node / decl /    │
                 │  pflichten / adapter      │
                 └──────┬──────┬──────┬──────┘
                        │      │      │
          ┌─────────────┘      │      └─────────────┐
          ▼                    ▼                    ▼
┌───────────────────┐ ┌──────────────────┐ ┌───────────────────┐
│ nexus-workspaces  │ │ nexus-enterprise │ │   nexus-normen    │
│ vCluster Streams  │ │ Ontology, Caps,  │ │ Extract, OSCAL,   │
│ CEL Policies,     │ │ build/bind,      │ │ SMT, PG18 RLS,    │
│ Kata, Connect     │ │ Werkbank/BFF/MCP │ │ normen-{api,      │
└─────────┬─────────┘ └────────┬─────────┘ │ intake,seed}      │
          │                    │           └─────────┬─────────┘
          └──────────────┬─────┴─────────────────────┘
                         ▼
                ┌─────────────────┐
                │    nexus_iac    │
                │ EKS, RDS PG18,  │
                │ Keycloak, SPIRE,│
                │ Argo CD, Witness│
                └────────┬────────┘
                         │  (documents all 5 runtime/source repos)
                         ▼
                ┌─────────────────┐
                │   nexus-docs    │
                │ Hub + Handbooks │
                └─────────────────┘
```

### Canonical Staging Installation (`nexus`) & Reference Company (`Nexus Syn`)

- **Installation & Control Plane:** Installation `nexus`, Forgejo declarations repository `nexus/declarations`, Keycloak realm `nexus`, internal DNS `streams.nexus.internal` / `apps.nexus.internal`, SPIFFE trust domain `nexus.internal` (workspace label prefix `ws.nexus.internal`).
- **Enterprise Factory & Units:** Factory ID `nexus-syn` (`/nexus-syn/...`), display name **`Nexus Syn`** (plain name, no legal-form suffix), primary enterprise Stream `unternehmen` (`https://unternehmen.apps.nexus.internal`), organizational units `data`, `ai`, `verwaltung`, `betrieb`, and `kunde-a`.
- **Reference Identities & Tariff Track:** Canonical reference identities `probe-nexus`, `emil`, `br-eins`, `br-zwei`; reference company tariff `tarif/nexus-syn-haustarif` (alongside `tv-l`, `tvoed-vka`, and `zeitarbeit-gvp-dgb`).

---

## 3. Six-Repository Verification Matrix

Nexus distinguishes five strict levels of verification evidence ([Architecture Book Appendix B.3](../architecture-book/chapters/appendix-b-reference-matrix.md#b3-verification-claim-taxonomy-and-kernel-property-matrix)): **Proved** (Lean 4 with `0 sorry`), **Checked on the code within bounds** (Kani), **Model checked (`TLC`)** (Quint), **Decided** (pinned Z3 `5.4.1` + cvc5 `1.4.2`), and **Tested** (deterministic suites, 50,000-seed DRT runs, fault simulations, and live container runs).

| Repository | Offline / Fast Pre-CI | Full / Live Verification Targets | Authoritative Testing Doc | Where Heavy Suites Run |
|---|---|---|---|---|
| **`nexus_v2`** | `make -C kernel pre-ci` | `modell` (Lean 4), `extract` (Aeneas), `kani`, `kani-mutants`, `quint`, `drt`, `pflichten`, `journal-pg`, `rows-pg`, `driver-pg`, `kill-pg`, `restore-pg`, `deny` | `kernel/TESTING.md` | `linux/x86_64` CI build server (Docker for PG18; AWS pod for live S3) |
| **`nexus-workspaces`** | `make pre-ci` (`check-rules`, `check-tests`, `check-ontology`, `check-helm`, `check-rust`, `deny`) | `kani-proofs`, `verify-kernel-live`, `verify-identity-live`, `verify-git-jwt-live`, `e2e-sandbox`, `controller-image`, `probe-terminal`, `probe-desktop` | `docs/guide/testing.md` | `linux/x86_64` CI runner & throwaway k3s host / AWS probe |
| **`nexus_iac`** | `make pre-ci` (after `make toolchain`) | `make ausrollen-plan INSTALLATION=<name>`, `make installation-diff INSTALLATION=<name>`, `make spiegel INSTALLATION=<name>`, `make abbauen-plan INSTALLATION=<name>` | `docs/testing.md` & `docs/probe-runs.md` | Laptop / CI build server (offline); AWS `eu-central-1` probe account (owner-approved live runs) |
| **`nexus-enterprise`** | `make pre-ci` | `make build`, `make bind`, `make determinism`, `make acceptance`, `make stage3-faults`, `make org-check`, `make evidence-pack`, `make evidence-verify`, `make deviation-check` | `TESTING.md` & `E2E.md` | `linux/x86_64` CI build server (Python, Go, Node, Helm, Docker, pinned kernel binaries) |
| **`nexus-normen`** | `make pre-ci && make helm-check` | `make rust-check`, `make rust-parity`, `make test-pg18-live`, `make test-smt-live`, `make containers-install-buildx && make containers-verify`, `make ci` | `SPEC.md` (§10) & `docs/HANDOVER.md` | Laptop / CI runner (offline Python + Helm); `linux/x86_64` CI runner (Rust `seccomp-bpf`, PG18 Docker, pinned Z3/cvc5, multi-arch OCI) |
| **`nexus-docs`** | `make lint` (`lint-arch`, `lint-exec` for handbooks) + manual link/hygiene check for root hub docs | `make build` (`build-arch`, `build-exec` — lints and regenerates standalone HTML + A4 PDF editions) | This document & [`AGENTS.md`](../AGENTS.md) | `make lint`: Python 3 (stdlib only). `make build`: also `markdown-it-py` and Google Chrome at the macOS path in `CHROME_BIN` (`pypdf` or `pdfinfo` optional for page counts). |

---

## 4. First-Day Contributor Checklist

1. **Read the platform mental model:** Start with [`README.md`](../README.md) and either [Architecture Book Chapter 01](../architecture-book/chapters/01-what-nexus-is-and-does.md) (English engineering) or [Executive Guide Kapitel 01](../executive-guide-de/chapters/01-was-nexus-ist.md) (German product/executive).
2. **Read the target repository's `AGENTS.md` and authoritative specification (`REPORT.md`, `SPEC.md`, or `docs/SPEC.md`; `nexus-docs` has no `SPEC.md`):** Every repository enforces spec-first atomic delivery, strict repository boundaries, zero secrets/PII/home paths, and zero AI attribution.
3. **Create an isolated worktree:** Branch from `origin/main` into `nexus-hub/worktrees/<repo>-<slug>` rather than modifying `main`.
4. **Run offline verification before pushing:** Run the repository's pre-CI command from Section 3 (and its live `linux/x86_64` CI parity targets when changing Rust, PG18, SMT, or container code).
5. **Confirm green CI & independent review:** Every pull request requires an independent non-author adversarial review (0 unresolved Critical, High, or Medium findings) and 100% green GitHub Actions CI checks on the exact pushed `HEAD` (for all repositories with `.github/workflows/pre-ci.yml`; `nexus-docs` gates on local `make lint`, manual hub link/hygiene checks, and independent review).
