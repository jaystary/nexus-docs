# AGENTS.md

Rules for people and automation maintaining `jaystary/nexus-docs`. Read this file first, then [`README.md`](README.md) and [`docs/onboarding-and-verification.md`](docs/onboarding-and-verification.md).

## 1. Mission & Factual Accuracy

`nexus-docs` is the cross-repository documentation hub for the six-repository Nexus platform (`nexus_v2`, `nexus-workspaces`, `nexus_iac`, `nexus-enterprise`, `nexus-normen`, and `nexus-docs`). It hosts the hub overview, onboarding and verification entrypoints, the English Architecture Handbook (`architecture-book/`), and the German PO & Executive Guide (`executive-guide-de/`).

- **100% Factual Verification:** Never invent repository paths, `Makefile` targets, version pins, test counts, schema keys, or live cloud claims. Verify every cross-repo fact directly against the sibling checkouts under `nexus-hub/` (read-only) before writing.
- **Explicit Baseline Framing:** Keep the distinction clear between the frozen `2026-12-04` handbook editions (`architecture-book/` and `executive-guide-de/`, with `dist/` HTML/PDF builds) and HEAD-of-`main` hub navigation docs (`README.md`, `docs/`). Never claim an unverified live deployment or proof as complete.
- **Zero Non-Doc Mutations:** This repository owns documentation, diagrams, and handbook build/lint scripts only. Never copy runtime code, secrets, or proprietary third-party documents here.

## 2. Canonical Naming & Hygiene

- Use strictly the locked canonical naming across all hub documentation and new handbook editions:
  - Installation / cell / Keycloak realm / ECR / Forgejo org: `nexus` (`nexus/declarations`, realm `nexus`)
  - Internal DNS: `streams.nexus.internal`, `apps.nexus.internal`
  - SPIFFE trust domain & workspace label prefix: `nexus.internal`, `ws.nexus.internal`
  - Factory ID & group root: `nexus-syn` (`/nexus-syn/...`)
  - Reference company display name: **`Nexus Syn`** (plain name, no legal-form suffix)
  - Primary enterprise stream: `unternehmen`
  - Organizational units (`einheiten`): `data`, `ai`, `verwaltung`, `betrieb`, `kunde-a`
  - Reference identities: `probe-nexus`, `emil`, `br-eins`, `br-zwei`
  - Reference company tariff track: `tarif/nexus-syn-haustarif`
- **Forbidden Legacy Names:** Zero legacy pre-canonical installation or company names anywhere in markdown, SVGs, built artifacts, commits, or PR descriptions.
- **Zero Secrets, PII, Account IDs, or Home Paths:** Never include credentials, private keys, personal names/emails, 12-digit AWS account IDs, or local developer home paths (macOS, Linux, root, or Windows user directories).
- **Zero AI Attribution:** Never mention any AI model, vendor, or coding assistant in prose, diagrams, scripts, commits, or PR descriptions (only technical dependency-denylist citations inside `architecture-book/` where describing `nexus_v2`'s `budget.txt` rule).

## 3. Handbook Style, Linting & Builds

- **English Architecture Handbook (`architecture-book/`):** Follow ASD-STE100 controlled technical English (<= 25 words per descriptive sentence, <= 20 words per procedural step/glossary entry, active voice, present tense, registered Technical Names from `architecture-book/chapters/appendix-a-glossary.md`). Must pass `make lint-arch` (`0` issues).
- **German PO & Executive Guide (`executive-guide-de/`):** Follow controlled German (*kontrolliertes Fachdeutsch*, <= 25 words per descriptive sentence, <= 20 words per action/glossary entry, active voice, zero developer jargon or marketing buzzwords). Must pass `make lint-exec` (`0` issues).
- **Built Editions (`dist/*.html`, `dist/*.pdf`):** Whenever editing chapters or SVG assets inside `architecture-book/` or `executive-guide-de/`, rebuild the corresponding HTML and PDF editions with `make build-arch` / `make build-exec` (or `make build`) in the same PR so `dist/` stays in sync with source markdown and SVGs.
- **Link & Hygiene Verification:** Every relative markdown link and SVG asset reference in `README.md`, `docs/`, `architecture-book/`, and `executive-guide-de/` must resolve to an existing file in this repository. Note that `make lint` scans `architecture-book/` and `executive-guide-de/` automatically, while root `README.md`, `AGENTS.md`, and `docs/` require manual relative-link and hygiene checks until a hub linter target is added.

## 4. Commits, Pull Requests & Review Discipline

- Work on an isolated branch/worktree (one scoped topic or issue per PR); never push directly to `main`.
- Use Conventional Commits in English (`docs(scope): ...`, `fix(scope): ...`).
- Run `make lint` (covering both handbooks) and manually verify relative links and hygiene on root `README.md`, `AGENTS.md`, and `docs/` before every push.
- Every PR requires an independent non-author adversarial review (0 unresolved Critical, High, or Medium findings) before merge.
