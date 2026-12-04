# Nexus Federation Protocol

**Open, protocol-first specification for connecting internal services, companion platforms, custom ERP extensions, and partner systems directly to the Nexus Kernel — without bespoke credential-holding adapters.**

> **Status & Grounding Legend:** Every requirement below separates **`[EXISTS TODAY]`** (verified directly against synced sibling checkouts `nexus_v2 @ b155806`, `nexus-enterprise @ 7f4f8f5`, `nexus-normen @ e9993bb`, and `nexus-decision-intelligence @ a131124`) from **`[TARGET PATTERN / EXTENSION]`** (ratified architectural extensions built cleanly on top of existing kernel wire contracts).
>
> **Cryptographic Scope:** All production and verification claims in this guide cover **Ed25519** signatures only (`RFC 8032` strict verification). Post-quantum `ML-DSA-44` (`COSE_Sign1 -48`) exists as fail-closed framing only inside `kernel-keys` and is **not** active for signing or verification today.

---

## 0. Core Architectural Rule: Protocol-First Federation

Traditional enterprise integrations place a central middleware proxy between the governance engine and every target system, hoarding long-lived target credentials in one high-value blast radius. Nexus inverts that model:

1. **Default — Direct Protocol Federation:** Every owned service, companion platform (such as `nexus-normen` or `nexus-decision-intelligence`), custom ERP extension, and partner system implements **four open contracts** directly against the Nexus Kernel. The target system verifies short-lived cryptographic authority and single-use `GateReceipt` proofs locally in **`< 1 ms`**, eliminating central credential-holding proxies.
2. **Narrow Exception — Edge-Shim for Immovable Hyperscaler SaaS:** Only when an external SaaS platform cannot verify Nexus receipts or `AuthEpoch` snapshots natively (specifically **Microsoft 365**), Nexus deploys a single thin, trust-zone-partitioned **RFC 7523 OIDC Workload Identity Federation (WIF)** edge-shim — requiring **zero Azure cloud infrastructure** — that translates *Nexus Protocol <-> M365 Graph* ([Section 5](#5-protocol-first-default-and-the-narrow-m365-graph-wif-edge-shim-exception)).

```text
  ┌─────────────────────────────────────────────────────────────────────────┐
  │                       Nexus Sovereign Control Plane                     │
  │  Keycloak (OIDC JWKS) · SPIRE (nexus.internal) · kernel-node (PG18)     │
  │  Werkbank First-Party Origin (Hold v3 UV=true) · D17 replay-verifier    │
  └───────┬──────────────────────────┬──────────────────────────┬───────────┘
          │                          │                          │
   [Contract 1]               [Contract 2 & 3]           [Contract 4]
   OIDC / SPIFFE mTLS         Signed GateReceipt (R1-R3) Hold v3 (UV=true)
   POST /v1/authority/        OpenAPI + SHACL + R0-R3    nexus-modules/v1
   directory + AuthEpoch      DSSE Receipts + Ricardian  typesafe/v1 DI
   Dual-ALPN h2 / http/1.1    Templates + Canonical Path Companion
          │                          │                          │
          ▼                          ▼                          ▼
  ┌────────────────────────────────────────────┐   ┌────────────────────────┐
  │   Federated External Systems (DEFAULT)     │   │ Narrow Edge-Shim ONLY  │
  │  • Internal services & companion repos     │   │ (Immovable SaaS: M365) │
  │  • Partner platforms & custom ERP modules  │   │ RFC 7523 RS256 WIF     │
  │  • Verifies GateReceipt locally (< 1 ms)   │   │ Split Reader / Writer  │
  │  • Zero central credential-holding proxy   │   │ Sites.Selected & RBAC  │
  └────────────────────────────────────────────┘   └────────────────────────┘
```

### Summary of the Four Open Federation Contracts

| Contract | Purpose | `[EXISTS TODAY]` Anchors | `[TARGET PATTERN / EXTENSION]` |
|---|---|---|---|
| **1. Identity & `AuthEpoch` Federation** | Trust OIDC JWKS & SPIFFE trust bundle; enforce fail-closed monotonic authority epochs | `POST /v1/authority/directory`, `X-Nexus-Min-Epoch` / `X-Nexus-Auth-Epoch`, `POST /auth-epoch`, `RequestAssertion`, `normen-api` live `e_auth` | Dual-ALPN `["h2", "http/1.1"]` federation client profile; `nexus-assertion` + `/auth-epoch` wiring in Go `internal/protocol` |
| **2. Signed Single-Use `GateReceipt` (`R1`–`R3`)** | Refuse state mutations without offline Ed25519 proof bound to canonical payload SHA-256 + idempotency key | Kernel `/act` `nexus-receipt` triple + strict Ed25519 verification (`server.go`, `ed25519_strict.go`) + `kernel-core/src/dsse.rs` | Reusable **"Nexus Gate Verifier" SDK / sidecar** (raw `/act` + portable Ed25519 DSSE v1 envelope + live key rotation + HA nonce/receipt ledger) |
| **3. Declarative Contracts, Receipts, Templates & Canonical Filing** | Publish OpenAPI + SHACL + `R0`–`R3`/`reversibel`/`personenbezogen`; emit signed receipts; render bit-exact legal docs into deterministic paths | `bindungen/*.yaml` (`contract: sha256:...`), `ontologie/aktionen/*.yaml`, `kernel-load/src/binding.rs`, `dsse.rs`, `oscal.py`, `replay-verifier` | External DSSE execution-receipt ingestion; **Ricardian versioned capability templates** (`(data, template, pdf)` triple); **System-Driven Canonical Filing** (*Systemgeführte Ablage*) |
| **4. Delegated Approvals, UI & Decision Intelligence** | Delegate four-eyes sign-offs to Werkbank Hold v3 (`UV=true`), mount optional views, connect recurring decisions | `POST /v1/hold-v3-{open,inspect,challenge,answer}`, `apps/bff/hold_v3.go`, `apps/bff/modules.go` (`nexus-modules/v1`), `case.rs` (`Estimate`), `decision.rs` | Standalone `nexus-decision-intelligence` (`typesafe/v1` companion, dual `external`/`route` module manifests, Slot-5 core promotion) |

---

## 1. Contract 1 — Identity & `AuthEpoch` Federation

Every federated system anchors caller identity and live authorization strictly in Nexus trust roots rather than maintaining stale local role copies or shared API keys.

### 1.1 Trust Roots (`[EXISTS TODAY]`)

- **Human & Delegated OIDC Tokens:** Verify JWTs against Nexus `Keycloak` (`nexus` realm) JWKS (`RS*`/`PS*`/`ES*`/`EdDSA` only; refuse `alg: none` and `HS*`). Validate `iss`, `aud`, `nbf`, `exp`, and `human` claims, and enforce the first-party channel boundary (`nexus_channel == "first-party"`, omitted or `"first-party"` `client_trust_tier`, zero RFC 8693 `act` claims) on interactive approvals and authority writes (`nexus_v2/kernel/crates/kernel-node/src/edge.rs:51-60,108-125`).
- **Workload Identity (`SPIFFE` `mTLS` 1.3):** Trust the installation's `SPIRE` trust bundle (`spiffe://nexus.internal/...`) with TLS 1.3 mutual authentication and hot-reloading X.509-SVIDs (`nexus-enterprise/apps/adapters/internal/protocol/tls.go:46-232`, `nexus-normen/normen_api/server.py:1-5`). Never send both a Bearer JWT and a workload client certificate on the same kernel API call (`caller-both` refusal at `nexus_v2/kernel/crates/kernel-node/src/lib.rs:4488-4491`).

### 1.2 Live `POST /v1/authority/directory` & Fail-Closed `AuthEpoch` Monotonicity (`[EXISTS TODAY]`)

Federated services resolve 4-bucket role taxonomy (`B1`–`B4`), bitemporal unit memberships, SoD rules, and active revocations directly from the kernel's Store-2 authority endpoint (`epoche/befugnis/{factory}`):

- **Endpoint & Schema:** `POST /v1/authority/directory` returning `kernel-authority-directory/v1` (`nexus_v2/kernel/crates/kernel-node/src/authority_api.rs:4,35,767-795`, routed in `nexus_v2/kernel/crates/kernel-node/src/lib.rs:179,2670`, documented in `nexus_v2/kernel/crates/kernel-node/openapi.json:748`).
- **Monotonic Freshness Barrier:**
  1. The caller tracks the highest observed `auth_epoch` per `factory` and sends **`X-Nexus-Min-Epoch: <u64>`** on requests (`nexus_v2/kernel/crates/kernel-node/src/lib.rs:4473-4481`).
  2. `kernel-node` tails Store-2 `epoche/befugnis/{factory}` before answering; if its synchronized epoch lags behind `X-Nexus-Min-Epoch`, it fails closed with **`HTTP 409 {"refused":"epoch-stale"}`** and emits its current epoch in **`X-Nexus-Auth-Epoch`** (`nexus_v2/kernel/crates/kernel-node/src/authority_api.rs:334-364`, `lib.rs:4598-4602`).
  3. On `HTTP 200`, the federated client MUST verify that the `X-Nexus-Auth-Epoch` response header matches the JSON body's `auth_epoch` field and is monotonically `>=` the requested `X-Nexus-Min-Epoch`, rejecting any rollback or mismatch fail-closed (live consumer pattern verified in `nexus-normen/normen_api/unit_bindings.py:50-52,181-193,1509-1547,2350`).
- **Live Push & Causal Watermarks:** When a Store-2 epoch commits, `kernel-node` notifies registered adapters via `POST /auth-epoch` (`nexus_v2/kernel/crates/kernel-node/src/authority_api.rs:379-380`, `nexus_v2/kernel/crates/kernel-node/src/adapter.rs:1050-1074`) and stamps the snapshot-consistent causal `auth_epoch` inside each 30-second HMAC **`RequestAssertion`** (`nexus-assertion`, `nexus-assertion-key`, `nexus-assertion-signature` at `nexus_v2/kernel/crates/kernel-keys/src/assertion.rs:20-74,321,341,411`, `nexus_v2/kernel/crates/kernel-shell/src/ports.rs:163-185`).
  - *Honest Extension Note (`[TARGET PATTERN / EXTENSION]`):* `kernel-node` and `schema-pg-adapter` enforce `RequestAssertion` and `/auth-epoch` today, while Go `nexus-enterprise/apps/adapters/internal/protocol/server.go:161-198` does not yet handle `POST /auth-epoch` or verify `nexus-assertion`; federated Go/sidecar verifiers add both cleanly.

### 1.3 Dual-ALPN `["h2", "http/1.1"]` Transport Interoperability

Inspecting the live runtime reveals an essential wire requirement for every federated client:

| Direction | Live Server / Client Wire Behavior | Verified Anchor | Federation Requirement |
|---|---|---|---|
| **Federated Client -> `kernel-node` Client API** (`POST /v1/authority/directory`, `/v1/hold-v3-*`, `/v1/begin`) | `kernel-node`'s client API listener runs **HTTP/1.1** (`hyper::server::conn::http1::Builder::new()`); ingress proxies (`agentgateway` / Envoy) may negotiate `h2`. | `nexus_v2/kernel/crates/kernel-node/src/lib.rs:4438-4442` | **MUST offer dual-ALPN `["h2", "http/1.1"]`** over TLS 1.3 so the same client works directly against `kernel-node` AND behind HTTP/2 proxies. *(Note: `nexus-normen/normen_api/unit_bindings.py:2028` currently pins `["h2"]` for proxy-fronted calls; direct `kernel-node` federation clients must advertise `["h2", "http/1.1"]`.)* |
| **`kernel-node` `Effects` -> Federated Adapter** (`POST /read`, `/read-all`, `/act`, `/lookup`, `/auth-epoch`) | `kernel-node`'s outbound adapter client pins **`alpn_protocols = ["h2"]`** over TLS 1.3 SPIFFE mTLS. | `nexus_v2/kernel/crates/kernel-node/src/adapter.rs:151` | Outbound adapter endpoints receiving kernel effect calls **MUST serve TLS 1.3 HTTP/2 (`h2`)** with SPIFFE X.509-SVID validation. |

---

## 2. Contract 2 — Signed, Single-Use `GateReceipt` on Mutations (`R1`–`R3`)

A federated target system NEVER trusts an arbitrary internal service, workflow runner, or AI agent to execute a Risk Class `R1`–`R3` mutation simply because it holds network access or a database password. Every state-changing request carries a kernel-signed **Ed25519 `GateReceipt`** bound to the exact canonical payload and idempotency key, verified locally in **`< 1 ms`** without calling back to the kernel.

### 2.1 Existing Wire Protocol (`[EXISTS TODAY]`)

When `kernel-node` dispatches an `act` step (`nexus_v2/kernel/crates/kernel-node/src/adapter.rs:782-805`, `nexus_v2/kernel/crates/kernel-shell/src/ports.rs:150-158`), it sends canonical RFC 8785 JSON input bytes as the HTTP request body alongside five mandatory headers:

```http
POST /act HTTP/2
Idempotency-Key: <deterministic-key>
Nexus-Action: <declared-action-name>
Nexus-Receipt: <base64(canonical gate.entschieden Record::body)>
Nexus-Receipt-Key: <gate-key-id>
Nexus-Receipt-Signature: <base64(strict Ed25519 sig over SHA-256(body))>
Content-Type: application/json

<canonical RFC 8785 JSON payload bytes>
```

The reference verifier (`nexus-enterprise/apps/adapters/internal/protocol/server.go:206-310`, `keys.go:192`, `ed25519_strict.go:171`, matching `nexus_v2/kernel/tools/adapter/src/lib.rs:301-306`) enforces eight fail-closed checks strictly offline before executing any state mutation:

1. **Strict RFC 8032 Ed25519 Signature:** Reject small-order / non-canonical public keys and verify `sig` over `SHA-256(receipt_body)` against an active, unrevoked `KeyKindGate` key at `data.time` (`ed25519_strict.go:164-171`, `keys.go:192`).
2. **Record Shape & Outcome:** Require `typ == "gate.entschieden"`, `data.kind == "action"`, `data.outcome == "offen"`, and `data.signer == Nexus-Receipt-Key` when present (`server.go:245-258`).
3. **Key, Action & Binding Pinning:** Require `data.key == Idempotency-Key`, `data.object == Nexus-Action`, and `data.binding == <local-binding-name>` (`server.go:259-270`).
4. **Canonical Payload Binding:** Compute `sha256(raw_canonical_input)` locally and require exact equality with `data.input` (`server.go:271-274`). Any tampered amount, recipient, or field fails closed with `403 {"refused":"receipt-input"}`.
5. **Closed Schema Validation:** Validate the canonical input against the action's declared JSON Schema (`server.go:300-308`).
6. **Single-Use Idempotency Lock:** Serialize on `Idempotency-Key` (`server.go:153-158,310`), replay the stored execution receipt if already applied (even past `data.expires` so retries stay idempotent), otherwise check `now <= data.expires` and atomically commit execution + receipt once.
7. **`R3` Safety Floor:** Under `nexus_v2/kernel/crates/kernel-core/src/binding.rs:178-184`, any write declaration lacking both native idempotency (`key-header` or `natural-key`) and a `reconcile: true` lookup automatically escalates to **`RiskClass 3`** and closes at the Gate.
8. **Live DSSE v1 Framing Primitive:** For portable attestations outside `/act` headers, `kernel-core` already standardizes DSSE v1 with strict Pre-Authentication Encoding (`PAE(type, body) = "DSSEv1 <len(type)> <type> <len(body)> <body>"`, `PAYLOAD_TYPE = "application/vnd.in-toto+json"`, `STATEMENT_TYPE = "https://in-toto.io/Statement/v1"` at `nexus_v2/kernel/crates/kernel-core/src/dsse.rs:16-74`).

### 2.2 Reusable "Nexus Gate Verifier" SDK & Sidecar (`[TARGET PATTERN / EXTENSION]`)

To make Contract 2 effortless for any internal service, ERP extension, or partner API without copying adapter boilerplate, Nexus defines a thin reusable **"Nexus Gate Verifier"** library (Go, Rust, Python, TypeScript) and optional sidecar container:

- **Dual Wire Acceptance:** Accepts either (a) the native kernel `/act` header triple (`Nexus-Receipt*`) or (b) a portable **Ed25519 DSSE v1 `GateReceipt`** envelope (`application/vnd.in-toto+json`) carrying the identical `(key, action, binding, input_sha256, auth_epoch, expires)` statement.
- **Zero-Proxy Verification (`< 1 ms`):** Watches rotated Gate `keys.json` + journaled `KRL` cutoffs (`revokedAfter`) and enforces `AuthEpoch` monotonicity via `/auth-epoch` push or `X-Nexus-Min-Epoch` checks.
- **Crash-Durable Single-Use Consumption:** Records `(receipt_digest, idempotency_key)` atomically in the target system's own transactional database (or HA PostgreSQL `LOGGED` table alongside the mutation) so even a compromised upstream caller cannot replay a receipt or mutate payload fields after Gate signing.

---

## 3. Contract 3 — Declarative Action Contracts, Signed Execution Receipts, Ricardian Templates & Canonical Filing

External systems participate as first-class citizens in Nexus's deterministic planning, risk classification, and independent audit replay by publishing machine-readable contracts and returning signed execution proofs.

### 3.1 Declarative Action Contracts (`[EXISTS TODAY]`)

Every federated system declares its surface through three versioned, digest-pinned artifacts compiled and checked offline before release:

1. **Frozen OpenAPI 3.1 Contract (`contract: sha256:<hex>`):** Pin the exact SHA-256 digest of the target OpenAPI specification inside the binding manifest (live example: `nexus-enterprise/bindungen/zugang-keycloak.yaml` pinning `apps/adapters/internal/keycloak/openapi.json`).
2. **Closed `SHACL` Object & Action Ontology:** Declare object shapes under closed `SHACL` profiles (`nexus-enterprise/ontologie/referenz.ttl`, `ontologie/shapes/`) with explicit **`fleet:personenbezogen`** flags (`referenz.ttl:49-94`), **`R0`–`R3` `riskClass`**, **`reversibel: true|false`**, and required compliance obligations (`pflichten`, e.g., `vier-augen`, `datenschutz.fachdaten-person` in `nexus-enterprise/ontologie/aktionen/*.yaml`).
3. **Closed `SystemBinding` Schema (`nexus_v2/kernel/crates/kernel-load/src/binding.rs:197-260`):** Declare `name`, `system`, `level`, `backends`, `types[{type, class, read, readAll, acts[{action, idempotency, reconcile, reversible, amount?, ceiling?, input?, batchMax?}], events?, triggers?}]`, `failure`, and `contract`. Unknown keys fail closed at load time; `batchMax` is bounded strictly to `1..=200` (`binding.rs:248-260`).

### 3.2 Signed Execution Receipts for `D17` Replay & NIST OSCAL 1.2.3 SAR

- **`[EXISTS TODAY]` Core Primitives:**
  - `kernel-core/src/dsse.rs:16-74` and `nexus-normen/capability_pack/_jcs_dsse.py:461,501` implement RFC 8785 canonical JSON (`JCS`) + Ed25519 DSSE v1 signing and verification.
  - `nexus-normen/provenance/oscal.py:30` and `provenance/template_provenance.py:358,559,1345` emit canonical **NIST OSCAL `1.2.3`** Catalogs, Profiles, Assessment Plans, and Assessment Results (**SAR** / `assessment-results`).
  - `nexus_v2/kernel/tools/replay-verifier/src/lib.rs:487,592` and `kernel-shell/src/auth_epoch.rs:591` run off-host **`D17`** deterministic replay over checkpoints and pseudonymous `AuthEpoch` chains.
- **`[TARGET PATTERN / EXTENSION]` Federated Execution Receipts:**
  - Every federated system returns a canonical **Ed25519 DSSE v1 execution receipt** binding `(idempotency_key, gate_receipt_digest, action, canonical_input_sha256, target_object_id, target_revision, outcome, recorded_at)` plus any artifact digests (below).
  - Nexus records the receipt digest in the append-only journal (`kern.journal`) and references it inside periodic **NIST OSCAL 1.2.3 SAR** evidence packages so off-host `D17` witnesses verify cross-system execution integrity without touching external production databases.

### 3.3 Ricardian Versioned Capability-Owned Document Templates (`[TARGET PATTERN / EXTENSION]`)

Regulated enterprise work (e.g., German *Werkverträge*, *Leistungsvereinbarungen*, DORA addenda, employment notices) requires **dual representation**: structured database records for deterministic rules, renewals, and queries, AND human-readable, legally binding PDF documents for signatures and 6–10 year statutory archives (`§ 147 AO`, `§ 257 HGB`, GoBD).

Nexus resolves the tension between structured data and legal documents via **Ricardian versioned, capability-owned templates**:

1. **Capability-Owned & SemVer-Immutable:** Each capability owns its versioned document templates (for example `werkvertrag-de-standard@1.0.0`, `werkvertrag-de-dora@1.0.0`, `sow-en-standard@1.0.0`, `werkvertrag-nachtrag@1.0.0`). Templates are immutable once released; wording updates publish a new SemVer tag (`@1.1.0` or `@2.0.0`) without ever altering historical templates.
2. **Statically Typed Against Closed SHACL Ontology:** Every template placeholder is type-checked at build time against the capability's closed `SHACL` shapes (e.g., `di:WerkvertragSpezifikation`) — banning untyped string interpolation, raw floats, or unformatted minor-unit integers.
3. **Ratified Like Normative Rule Packs:** Legal and compliance ratify new template versions through the same **Hold v3 (`UV=true`, four-eyes)** governance workflow used for normative rule packs, recording the template's SHA-256 `template_digest` in a DSSE registration statement (`TEMPLATE_REGISTRATION_PREDICATE`, `nexus_v2/kernel/crates/kernel-core/src/dsse.rs:144`).
4. **Immutable Ricardian Triple Pinning:** Every rendered legal document pins an immutable cryptographic triple in its signed DSSE receipt:

```json
{
  "canonical_data_digest": "sha256:<RFC-8785-JCS-digest-of-structured-DB-record>",
  "template_id": "werkvertrag-de-standard@1.0.0",
  "template_digest": "sha256:<immutable-template-bundle-digest>",
  "rendered_pdf_digest": "sha256:<deterministic-PDF/A-output-digest>",
  "countersigned_pdf_digest": "sha256:<optional-signed-PDF-digest-after-signature>",
  "canonical_storage_path": "/nexus-syn/unternehmen/vertraege/k-0142/wv-2026-0412/rev-0001/vertrag_werkvertrag-de-standard@1.0.0_9f82a1c4.pdf"
}
```

- **External Customer-Paper Fallback:** When a counterparty insists on its own paper contract, the capability pins `(external_pdf_sha256, extractor_id@version, page_text_sha256[], human_attested_spans[])` alongside `canonical_data_digest` so the structured database remains authoritative while linking every fact back to exact human-verified spans in the customer PDF.
- **6–10 Year Bit-Exact Reproducibility:** Structured DB state remains the **single operational truth** for live rules, billing, and expiry schedules, while any historical legal document can be reconstructed bit-exactly years later from `(canonical_data_digest, template_digest)` — even after newer template versions ship!

### 3.4 System-Driven Canonical Filing (Zero-Search, Growing From Within)

*(German business term: **Systemgeführte Ablage** · Status: **`[TARGET PATTERN / EXTENSION]`**)*

Human-named folder trees inevitably rot into inconsistent hierarchies (`Final_v2_NEU_signed.pdf`), forcing brittle fuzzy search or RAG over document dumps. Nexus enforces **System-Driven Canonical Filing (*Systemgeführte Ablage*)** across every federated storage backend (object stores, DMS, and M365 SharePoint `Sites.Selected`):

1. **System Owns the Path Grammar — Never Ad-Hoc Human Naming:** The capability and its closed ontology compute the exact `canonical_storage_path` deterministically from ontology keys, zero-padded revision, artifact kind, template ID, and short SHA-256 prefix:
   ```text
   /{factory}/{stream}/{domain}/{entity_group_id}/{entity_id}/rev-{nnnn}/{artifact_kind}_{template_id}_{short_digest}.pdf
   ```
   Example (IT service contract):
   ```text
   /nexus-syn/unternehmen/vertraege/k-0142/wv-2026-0412/rev-0001/vertrag_werkvertrag-de-standard@1.0.0_9f82a1c4.pdf
   ```
2. **Strict Zero-PII Path Invariant:** Canonical paths contain **exclusively** opaque ontology IDs, revisions, template IDs, and content hashes — NEVER natural-person names, email addresses, salaries, health categories, or free-text customer comments.
3. **Paired Machine-Typed Metadata:** Every filed artifact carries structured, machine-verifiable metadata alongside its ledger entry:
   `{ entity_iri, revision, canonical_data_digest, template_digest, sha256, retention_until }`.
4. **Single Typed Intake Dropzone (`/_eingang/`):** Humans never invent archival folders. External customer-paper drafts or signed scans drop into one typed `/_eingang/` intake folder; the capability classifies, validates, pins digests, and files the artifact into its immutable canonical path.
5. **Architectural Payoff:**
   - **`O(1)` Inherent Structural Knowledge:** Any capability, auditor, or UI locates every revision and signed contract in constant time without fuzzy search or RAG.
   - **Immediate Tamper & Move Detection:** Reconciling `(canonical_storage_path, item_id, quick_xor_hash, sha256)` against the ledger catches manual renames, moves, or byte edits immediately.
   - **Grows Cleanly From Within:** Adding a new capability automatically extends the filing tree under its declared ontology namespace with zero manual folder migration.

---

## 4. Contract 4 — Delegated Approvals, UI Modules & Decision Intelligence

Federated systems never reinvent high-assurance approval flows, duplicate identity portals, or wire unconstrained AI directly into binding writes.

### 4.1 Delegated Four-Eyes Approvals via Werkbank Hold v3 (`UV=true`) (`[EXISTS TODAY]`)

Whenever an external system requires a `RiskClass 2` or `RiskClass 3` sign-off or four-eyes approval, it delegates the decision to Nexus's **First-Party Werkbank Hold v3** workflow:

- **Kernel Routes (`[EXISTS TODAY]`):** `POST /v1/hold-v3-open`, `POST /v1/hold-v3-inspect`, `POST /v1/hold-v3-challenge`, and `POST /v1/hold-v3-answer` (`nexus_v2/kernel/crates/kernel-node/src/hold.rs:277,408,466,556`, routed in `lib.rs:157-160,2604-2607`).
- **Cryptographic Controls (`[EXISTS TODAY]`):**
  - **First-Party Channel Wall:** Enforces `nexus_channel == "first-party"`, omitted or `"first-party"` `client_trust_tier`, and zero RFC 8693 `act` claims (`kernel-node/src/edge.rs:51-60,108-125`).
  - **Direct-From-Kernel `WYSIWYS` & `UV=true`:** `apps/bff/hold_v3.go:435-495` fetches canonical Hold v3 `delta` bytes directly from `kernel-node`, recomputes RFC 8785 `SHA-256(delta)`, enforces `WebAuthn` User Verification (`UV=true`) and `UP=true` unconditionally (`kernel-core/src/hold.rs:393-424,496-531`, `apps/bff/hold_v3.go:387-431`), keeps defaults neutral, and mandates a written reason on `REJECT_TERMINAL`, `CORRECT_AND_REPROVE`, and `LEGAL_HOLD_QUARANTINE` (`apps/bff/hold_v3.go:43-58`).
  - **Strict Origin Binding (`crossOrigin != true`):** Both `kernel-core` (`kernel-core/src/hold.rs:786,854`), `kernel-keys` (`kernel-keys/src/webauthn.rs:107-118,296`), and `apps/bff/hold_v3.go:416-429` reject `crossOrigin == true` or mismatched origins fail-closed.
  - **Post-Commit Webhook:** After kernel commit, BFF emits a zero-PII `HoldV3PostCommitEvent` (`nexus-hold-v3-notification/v1`, `apps/bff/hold_v3.go:29,70-86`) so the federated system receives confirmation without ever handling WebAuthn assertions directly.

### 4.2 Mounting Optional Views via `nexus-modules/v1` (`[EXISTS TODAY]`)

External services register navigation entries inside Werkbank through the closed **`nexus-modules/v1`** manifest validated by `nexus-enterprise/apps/bff/modules.go:27,87-116,602-688`. Two mutually exclusive modes exist:

| Mode (`kind`) | `href` Rule | `upstream` Proxy Block | WebAuthn Hold v3 Signing? | Intended Use |
|---|---|---|---|---|
| **`kind: "external"`** (`apps/bff/modules.go:624-630`) | Validated external `https://` URL | **FORBIDDEN** (`apps/bff/modules.go:628-630` fails closed if `upstream != nil`) | **NO** (`crossOrigin == true` fails closed in `kernel-core/src/hold.rs:854` & `apps/bff/hold_v3.go:416`) | Day-1 zero-core-edit integration: read-only dashboards, analytics, benchmarks, and deep-links (`reviewUrl`) into First-Party Werkbank for signing. |
| **`kind: "route"`** (`apps/bff/modules.go:620-623,652-669`) | Internal Werkbank SPA route (`/…`) | **Supported** — BFF proxies `/v1/werkbank/modules/<id>/*` over SPIFFE mTLS + RFC 8693 token exchange (`apps/bff/modules.go:103-116,652-669`) | **YES** (same first-party origin under `isolatedConfirmationOrigin: true`) | Tightly integrated domain modules (such as `Normen-Linse` or promoted DI ratification views) executing same-origin Hold v3 approvals. |

### 4.3 Connecting Recurring Decisions to `nexus-decision-intelligence` (`typesafe/v1`)

Recurring structured decisions (for example IT-service *Werkvertrag* pre-checks, routing, and triage) connect to the standalone **`nexus-decision-intelligence`** companion (`nexus-decision-intelligence/docs/SPEC-18B-computable-it-contracts.md`) strictly through the kernel's closed decision-model wire contract:

- **Exact Wire Type (`[EXISTS TODAY]`):** `nexus_v2/kernel/crates/kernel-core/src/case.rs:27-55,93-109` and `nexus_v2/kernel/crates/kernel-shell/src/ports.rs:466-499` define `Estimate { top, probability, companion, candidates }` using integer `BasisPoints` (`0..=10_000`, `sum(candidates) <= 10_000`) plus digest-pinned `Served { version, image }`, over a closed scalar input (`INPUT_MAX = 64 KiB`).
- **Hard Governance Ceiling (`[EXISTS TODAY]`):** `nexus_v2/kernel/crates/kernel-load/src/decision.rs:319-321,342` rejects any personal-data decision question (`person == true` -> `DecisionPerson`) and caps all model decisions strictly at **`max_risk_class <= 1`** (`routing`, `order`, `restrictive`, or `effect`). No AI decision model ever approves `RiskClass 2` or `RiskClass 3` mutations.
- **Standalone Companion (`[TARGET PATTERN / EXTENSION]`):** `nexus-decision-intelligence` implements `typesafe/v1` estimation, zero-prose Hold v3 ratification, Ricardian versioned templates, and dual `external` / `route` `nexus-modules/v1` manifests while keeping all core repositories clean of domain-specific AI code.

---

## 5. Protocol-First Default and the Narrow M365 Graph WIF Edge-Shim Exception

### 5.1 Decision Rule: Direct Federation vs. Edge-Shim

| Target System Category | Integration Pattern | Credential Custody |
|---|---|---|
| **Internal services & companion repos** (`nexus-normen`, `nexus-decision-intelligence`, custom microservices) | **Direct Nexus Federation (Contracts 1–4)** | Zero central proxy; native OIDC/SPIFFE + local `GateReceipt` verification |
| **Co-designed ERP extensions & partner APIs** (e.g., custom ABAP/OData extensions, partner SaaS supporting webhooks + Ed25519 verification) | **Direct Nexus Federation (Contracts 1–4)** + optional **Nexus Gate Verifier** sidecar | Zero central proxy; target verifies `GateReceipt` locally (`< 1 ms`) |
| **Immovable hyperscaler SaaS** (specifically **Microsoft 365**: SharePoint Online & Exchange Online) | **Narrow Edge-Shim Exception (`[TARGET PATTERN / EXTENSION]`)** — thin RFC 7523 OIDC WIF bridge | Zero static secrets; zero Azure cloud infra; split Reader/Writer trust zones |

### 5.2 Narrow M365 Graph WIF Edge-Shim Architecture (`[TARGET PATTERN / EXTENSION]`)

Microsoft Graph cannot verify Nexus `GateReceipt` signatures or `AuthEpoch` headers natively. Rather than building a monolithic credential-holding middleware, Nexus isolates M365 behind one thin, trust-zone-partitioned **RFC 7523 OIDC WIF edge-shim** translating *Nexus Protocol <-> M365 Graph*:

1. **Zero Azure Cloud Infrastructure:**
   - Every Microsoft 365 subscription includes a Microsoft Entra ID directory supporting **App Registrations + Federated Identity Credentials (RFC 7523 `jwt-bearer`, `RS256`, `aud: api://AzureADTokenExchange`)** at zero extra cloud cost.
   - **Zero Azure VMs, zero Azure Subscriptions, zero Resource Groups, zero Azure Managed Identities, and zero stored client secrets** are required. Nexus hosts only a public read-only HTTPS OIDC Discovery + JWKS (`RS256`) endpoint; the secretless RFC 7523 `jwt-bearer` client pattern is already proven in Go in `nexus-enterprise/apps/adapters/internal/keycloak/client.go:32,163-165,189-249`.
2. **Split Reader and Writer Trust Zones:**
   - **`cgw-m365-reader` (Read-Only Zone):** Holds its own SPIFFE identity (`spiffe://nexus.internal/cgw/m365-reader`) trusted ONLY by read-only Entra App Registrations. Even full compromise of the reader cannot obtain a Graph write token.
   - **`cgw-m365-writer` (Write Zone):** Holds a distinct SPIFFE identity (`spiffe://nexus.internal/cgw/m365-writer`) trusted ONLY by write-scoped Entra App Registrations. Before exchanging a short-lived Graph token or calling Microsoft Graph, `cgw-m365-writer` verifies live rotated Gate keys, checks live `AuthEpoch` (purging cached 60–90 minute Graph tokens in `< 1 s` on epoch revocation), verifies `sha256(canonical_input) == receipt.input`, atomically consumes `(receipt_digest, idempotency_key)` single-use in its durable WAL, and deterministically renders the outbound Graph API call.
3. **SharePoint Online (`Sites.Selected` + `quickXorHash` + System-Driven Canonical Filing):**
   - **Banned:** `Sites.Read.All`, `Sites.ReadWrite.All`, `Sites.Manage.All`, `Sites.FullControl.All`, and `Files.*.All`.
   - **Enforced:** **`Sites.Selected`** (zero access by default); a human SharePoint administrator grants explicit per-site `read` (reader app) or `write` (writer app) permissions out-of-band.
   - **Integrity & Reconciliation:** Because SharePoint Online / OneDrive for Business does **not** return `sha256Hash` on DriveItems, the shim computes **`quickXorHash`** locally alongside `sha256`, uploads with `@microsoft.graph.conflictBehavior=fail`, and persists **`(canonical_storage_path, item_id, quick_xor_hash, sha256, size)`** in its durable WAL for crash-safe reconciliation and tamper/move detection.
   - **Canonical Filing in Place:** Nexus owns the SharePoint folder hierarchy under each granted site and files rendered/signed Ricardian PDFs directly into `canonical_storage_path` ([Section 3.4](#34-system-driven-canonical-filing-zero-search-growing-from-within)). Humans view, comment, or sign in place, and drop external customer-paper drafts strictly into a single typed `/_eingang/` intake folder that Nexus classifies, pins, and files canonically.
4. **Exchange Online (RBAC for Applications ONLY + `ImmutableId`):**
   - **Banned:** **ANY** tenant-wide Entra ID `Mail.*` application permission (`Mail.Read`, `Mail.ReadWrite`, `Mail.Send`) — Entra app grants union-override Exchange RBAC scopes!
   - **Enforced:** **Exchange Online RBAC for Applications** (`New-ServicePrincipal`, `New-ManagementScope`, `New-ManagementRoleAssignment`) restricting the reader exclusively to allowlisted shared intake mailboxes and restricting the writer exclusively to a dedicated send-only shared mailbox (`Application Mail.ReadWrite` + `Application Mail.Send`).
   - **Idempotent Inbound & Outbound Mail:** Every Graph mail call sends **`Prefer: IdType="ImmutableId"`** so folder moves never duplicate inbound runs. Outbound sends stamp a deterministic RFC 5322 `InternetMessageId`, persist `draft_immutable_id` in the WAL **before** calling `POST /messages/{id}/send`, and run bounded `in-flight` reconciliation against `SentItems` to eliminate duplicate emails on crashes.
5. **`B3A` Statutory Exclusion (Drop-Before-Journal):**
   - Mirroring the immutable `B3A` statutory partition lock (`betriebsrat`, `sbv`, `jav`) proven in `nexus-enterprise/apps/adapters/internal/keycloak/authority.go:23-63,103-120`, both Exchange RBAC negative filters and the M365 edge-shim drop any message or document touching `B3A` statutory organs **before** calling `POST /v1/inbound`. Zero `B3A` content ever enters Nexus's append-only journal (`kern.journal`); only a content-free metadata reference routes to the works-council-agreed human queue.
   - Personal interactive Outlook drafts (Entra OBO) remain strictly excluded from Phase 1 (zero stored Entra refresh tokens in Keycloak; deferred behind explicit *Betriebsvereinbarung* and GDPR Art. 35 DPIA gates).

---

## 6. Federation Implementation Checklist

Use this checklist when onboarding a new external service, companion platform, or partner integration:

1. **Confirm Protocol-First Eligibility:** Verify whether the system is owned, co-designed, or partner-extensible (use Contracts 1–4 directly) vs. immovable hyperscaler SaaS (apply the narrow Section 5 edge-shim only with explicit architecture review).
2. **Wire Contract 1 (Identity & `AuthEpoch`):** Trust Nexus OIDC JWKS and SPIFFE trust bundle (`nexus.internal`); query `POST /v1/authority/directory` with dual-ALPN `["h2", "http/1.1"]`, monotonic `X-Nexus-Min-Epoch`, and strict `X-Nexus-Auth-Epoch` parity checks.
3. **Enforce Contract 2 (`GateReceipt` on `R1`–`R3`):** Refuse every state-changing call without a valid Ed25519 `GateReceipt` bound to `sha256(canonical_payload)` and a crash-durable single-use `Idempotency-Key` lock.
4. **Publish Contract 3 Artifacts:** Freeze the OpenAPI 3.1 digest (`contract: sha256:...`), closed `SHACL` shapes (`riskClass`, `reversibel`, `fleet:personenbezogen`), signed DSSE execution receipts, and — for document-producing capabilities — SemVer-immutable Ricardian templates + zero-PII `canonical_storage_path` rules.
5. **Integrate Contract 4 Surfaces:** Route all `RiskClass 2`/`3` and four-eyes approvals to First-Party Werkbank Hold v3 (`UV=true`); pick `nexus-modules/v1` `kind: "external"` (no `upstream`, no cross-origin WebAuthn) or `kind: "route"` (same-origin BFF SPIFFE proxy); cap any `typesafe/v1` Decision Intelligence hook strictly at `max_risk_class <= 1` and `person == false`.

---

## Related Documentation

- [Repository Hub & Six-Repo Platform Map](../README.md)
- [Cross-Repository Onboarding & Verification Guide](onboarding-and-verification.md)
- [Architecture Book — Chapter 06: Human, Agent Surfaces & Nexus Federation Protocol](../architecture-book/chapters/06-human-and-agent-surfaces.md#068-nexus-federation-protocol-for-external-systems)
- [Architecture Book — Appendix B: Cross-Repo Reference & Verification Matrix](../architecture-book/chapters/appendix-b-reference-matrix.md)
- [Executive Guide (DE) — Kapitel 06: Offenes Nexus-Protokoll für externe Systeme](../executive-guide-de/chapters/06-mensch-und-ki-oberflaechen.md#externe-systeme-anbinden-offenes-nexus-protokoll)
- [Executive Guide (DE) — Kapitel 08: Fremdsysteme anbinden (Protokoll-zuerst)](../executive-guide-de/chapters/08-praxisleitfaden-po-und-fuehrung.md#fremdsysteme-anbinden-protokoll-zuerst-statt-schnittstellen-wildwuchs)
