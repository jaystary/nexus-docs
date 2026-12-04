# Chapter 10: Infrastructure, Key Custody, and End-to-End Verification

> **What This Chapter Covers**
>
> - **Single-manifest base:** Section 10.1 explains how `nexus_iac` builds one isolated `Installation` (`bau` vs `prod`) from one manifest.
> - **Compute, network, and DB:** Section 10.1 details EKS `1.36`, `Karpenter`, `Cilium`, `SPIRE`, `agentgateway`, RDS `18.6`, and `PgBouncer` `1.26.0`.
> - **Key custody and witnesses:** Section 10.2 traces `S3 WORM`, `NC-0a`, hardware Ed25519 keys, `KRL` cutoffs, and `D17` witnesses.
> - **GitOps and pins:** Section 10.3 shows how `Keycloak`, `Forgejo`, `Argo CD`, `PIN.json`, and reproducible OCI builds stop drift.
> - **Delivery and verification pipeline:** Sections 10.4 through 10.6 map `Verification Levels 1–5` to Figure 03 and Appendix B, citing exact live-probe scope.

---

## 10.1 What the Installation Base Is and Does

An `Installation` (tenant cluster with base services) runs one `Factory` (workspace group) on AWS `eu-central-1`. Each `Stream` (team workspace) runs inside a host boundary. Hard isolation requires a second `Installation`, never shared cluster state.

`nexus_iac` owns this base across `16` `OpenTofu` (infrastructure engine, `1.12.12`) roots and `12` `Terragrunt` (IaC unit wrapper, `1.2.1`) units. `OpenTofu` creates the VPC, EKS cluster, RDS, KMS keys, ECR mirror, `Cilium` (eBPF network plugin), `Argo CD` (GitOps controller), and `ESO` (secret sync operator, `2.15.0`). `Argo CD` (`v3.6.1`) then installs the host and observability charts by digest.

### Single-Manifest Declaration (`bau` vs `prod`)

Operators declare settings in `infra/installationen/<name>.yaml` and quotas in `infra/konten/<account>.yaml`. Code stores zero installation names or account IDs. Field `spec.typ` picks `bau` (staging), `exp` (experimental), or `prod` (production).

| Dimension | `bau` or `exp` | `prod` | Enforcing Locks |
|---|---|---|---|
| **RDS** | Single-AZ (`db.t4g.*`, `db.m7g.*`) | Multi-AZ (`multiAz: true`) | Schema, `check.py`, `datenbank` |
| **`S3 WORM`** | `GOVERNANCE` `1`-day lock | `COMPLIANCE` `365`-day lock | `datenbank`, SHA-256 check |
| **Clock** | Opt-in `simMode: true` | Refuses `simMode`, `sim-clock` | Five schema/Helm/`OpenTofu` locks |
| **Keys** | Opt-in `allowStagingSyntheticKeys` | Refuses synthetic keys (`NC-0a`) | Schema, `check.py`, `_kern_keys.tpl` |
| **Witness** | Same-account override permitted | Separate AWS account (`D17`) | `cell`, `datenbank`, `witness` |
| **Teardown** | End date lifts `prevent_destroy` | Permanent (`prevent_destroy = true`) | `terragrunt.hcl`, exclude tests |

### Compute, Network, Identity, and Gateways

EKS `1.36` (declared default and manifest value; permitted set `1.34`–`1.36` in `installation.schema.json:84`) exposes a private API endpoint with zero public load balancers. Operators connect through AWS Session Manager (`infra/tunnel.sh`) and `kubectl port-forward`.

Four node pools isolate base services from tenant pods:

- **`system-ondemand`:** This pool runs two or more `t4g.large` (`arm64`) nodes for base pods (`eks.amazonaws.com/nodegroup: system-ondemand`).
- **`steuerung`:** This pool runs tainted `t4g.medium` nodes strictly for `vCluster` (`0.38.0`) `Stream` control planes.
- **`Karpenter` (node autoscaler, `1.15.0`) `shared`:** This pool launches `arm64` Graviton (`AL2023`) nodes for standard `Stream` pods.
- **`Karpenter` `sandboxed`:** This pool launches `amd64` `m7i` nodes with `cpuOptions.nestedVirtualization: enabled` (or `.metal`) for `Kata` (`4.3.1`) micro-VMs.

Each launch template sets `podPidsLimit: 4096`, `maxPods: 110`, KMS EBS encryption, and IMDSv2 hop limit `1`. Module `infra/cell/kapazitaet` enforces the account vCPU cap across managed groups, the `t4g.nano` NAT host, and `Karpenter` pools.

Three layers secure cluster traffic:

- **`Cilium` (`1.20.5`) CNI:** `Cilium` chains over AWS VPC CNI before `Argo CD`. Default-deny rules isolate namespaces. `render_check.py` forbids CoreDNS ingress allowlists.
- **`SPIRE` (workload identity server, `1.16.0`):** Hardened chart `spire` (`0.31.0`) attests pods through `csi.spiffe.io` and rotates `SPIFFE` X.509-SVIDs for `TLS 1.3` `mTLS`.
- **`agentgateway` (MCP ingress proxy, `v1.7.0`):** `agentgateway` runs Gateway API (`v1.7.0` CRDs) proxies. `Gateway/entry` terminates `connect`/`apps` HTTPS and passes `Stream` `TLSRoute` traffic.

On `MCP` (agent tool protocol) and upload listeners, `PreRouting` policies rewrite `x-forwarded-{for,host,proto}` and strip spoofed identity headers, `cookie`, and `upgrade`. On `/uploads/{ticket}`, `PreRouting` also strips `authorization` and `proxy-authorization` so browsers never leak credentials to `intake-broker`.

Under `spec.core`, `core-gateway` runs `model-gateway` (TCP `8443`, `Stream` `mTLS`) and `model-gateway-internal` (TCP `9443`, `kernel-node`). `model-gateway-ingress-guards` strips `authorization`, `x-api-key`, `api-key`, and `x-request-id` and caps `maxRequestBytes`. Backends inject keys from `ESO` `secretRef` and cap 24-hour use with Envoy `ratelimit` (`3dfe2f9a`) and `Valkey` (rate-limit counter store, `8.1.11-alpine`).

### RDS PostgreSQL `18.6` and `PgBouncer` `1.26.0`

`infra/datenbank` runs KMS-encrypted RDS PostgreSQL `18.6` in private subnets (`rds.force_ssl = 1`, `log_parameter_max_length = 0`, `track_functions = all`). Job `datenbank-rollen` in `zentrale` uses the 7-day rotated RDS master secret to create `keycloak`, `forgejo`, `kern`, `enterprise`, and `rule_store`. `enterprise` installs `btree_gist` plus four `schema-pg-adapter` roles. `rule_store` holds `28` `FORCE RLS` tables across `33` roles (`18` `NOLOGIN`, `13` runtime logins, `2` maintenance logins).

Namespace-local `PgBouncer` (PG18 connection pooler, `1.26.0`, OpenSSL `3.5.7` TLS `1.3` both hops) pools clients over `scram-sha-256`. `pgbouncer-rule-store` runs `pool_mode = transaction` (`DISCARD ALL`, `max_prepared_statements = 0`) to clear `BINDING_V2` (`30`-second HMAC seals, proposal) per transaction. `pgbouncer-enterprise` deploys only when `adapters[].rds.usePgBouncer: true` and stays gated fail-closed on `derived.layerSupportsAdapterPgBouncer` until workspace `Adm-A9` admits a pooler SA (`docs/SPEC.md:504`). Optional `pgbouncer-journal` runs `session` mode for `kernel-node` `LISTEN` channels.

---

## 10.2 Core Data, Key Custody, and GitOps Trust Models

Cloud controls fail if storage permits overwrites, cluster state leaks keys, or `GitOps` skips review. `nexus_iac` anchors storage, cryptography, and delivery in four trust models.

![AWS installation topology, key custody boundaries, and off-host witness](../assets/fig-11-cell-infrastructure-and-key-custody.svg)

*Figure 11: AWS Installation Topology, Key Custody Boundaries, and Off-Host Witness.*

Figure 11 maps one AWS `Installation` from VPC ingress through EKS `1.36`, `agentgateway`, `PgBouncer`, and RDS `18.6` (Multi-AZ on `prod`, Single-AZ on `bau`/`exp`). On the right, KMS Ed25519 signing, `S3 WORM` (immutable storage) Object Lock, and `NC-0a` keys feed the declared off-host `D17` witness account. Workload links use `SPIFFE` `mTLS`, Pod Identity, or `HMAC` checks, and `PgBouncer` links use TLS 1.3 `SCRAM-SHA-256`. External API keys, `Forgejo` tokens, and RDS master passwords rotate through `ESO` `secretRef` and 7-day Secrets Manager cycles.

### `S3 WORM` Object Lock and Hardware KMS Custody

Under `spec.core`, `infra/datenbank` creates versioned, KMS-encrypted bucket `kern_blobs` with four rules:

- **HTTPS only:** `DenyInsecureTransport` blocks calls without `aws:SecureTransport = true`.
- **Create-only writes:** Two `Deny` rules mandate `s3:if-none-match = "*"` on `s3:PutObject` and block overwrites and multipart uploads. Because the largest kernel blob is `786,423` bytes, that block has no effect on kernel writes.
- **Destruction block:** `DenyBlobDestruction` stops object deletion, version deletion, and retention bypass on permanent cells.
- **Object Lock:** Permanent `prod` cells enforce `COMPLIANCE` `365`-day retention (`GOVERNANCE` `1` day otherwise) and require `x-amz-checksum-sha256`.

Hardware KMS key `kern_signer` (`ECC_NIST_EDWARDS25519`, `SIGN_VERIFY`, `ED25519_SHA_512`) signs `Gate` (change gate) receipts and `C2SP` (checkpoint format) checkpoints. Its policy denies `kms:CreateGrant` and permits `kms:Sign` strictly for `core/nexus-kernel-node` through Pod Identity. Pure-HCL `infra/datenbank/ed25519` decodes the 44-byte SPKI DER public key into raw 64-hex bytes for kernel and controller ConfigMaps. Neither Secrets nor `OpenTofu` state hold private signing keys.

### `NC-0a` Key Separation, Store-2 KMS Prefix Split, and Host Chart `0.1.55`–`0.1.57`

Policy `NC-0a` and host charts `0.1.55` through `0.1.57` (`#190`, `#191`, `#193`) harden custody, revocation, and Store-2 separation:

- **Synthetic-key ban:** `allowStagingSyntheticKeys` defaults to `false` and fails on `spec.typ: prod` across schemas, `check.py`, and `_kern_keys.tpl`. On `bau`/`exp`, it exempts only static `rule-release` fixtures and rejects `example-*` and RFC 8032 keys.
- **Disjoint teams and `Kind::KeyAuthority` (`0.1.55`, `#190`):** Two or more `rule-release` or hardware-backed `key-authority` keys require distinct `ownerTeam` labels across overlapping windows (`_kern_keys.tpl:7–10`). `_kern_keys.tpl` strips `ownerTeam` before it hashes wire JSON.
- **Host chart `0.1.56` (`#191`):** Host chart `0.1.56` adds `Keycloak` Back-Channel Logout (`values.schema.json:269`) and opt-in RFC 7523 `forge.oidc` (`application.yaml:328`). It also adds offline Tier-0 `ownerRole` (`values.schema.json:650`) and atomic `previous` `subjectHmacKeys` rotation.
- **Host chart `0.1.57` KMS prefix split (`#193`):** Host chart `0.1.57` wires the `#571` 9-field `authorityStore` contract (`values.schema.json:1149`, `application.yaml:378`). It splits witness-readable `ledgerPrefix` from witness-denied `identityLinkPrefix` and KMS-wrapped per-subject `dekPrefix` blobs.
- **Key Revocation List (`KRL`) and journaled `befugnis/krl`:** Keys accept a UTC RFC 3339 `revokedAfter` cutoff (`>= from`). `Application/host` writes `ConfigMap/core/nexus-kernel-trust-keys` (wave `-2`) under `ValidatingAdmissionPolicy/nexus-kernel-trust-keys-owner` (wave `-1`). Meanwhile, `kernel-node` replays hardware-quorum `POST /v1/krl-update` entries on `befugnis/krl` and watches key files monotonically without restarts (`D-05`).

Run two steps after `Application/host` syncs a `ConfigMap` trust-key update:

1. Check that `Application/host` reports `Synced` and `Healthy`.
2. Verify `kernel-node` picks up the monotone key ratchet or restart `Deployment/core/nexus-kernel-node` on boot-root rotation.

### Off-Host `D17` Witness Verifier (`infra/witness/`)

Cell admins control the host account, so a cell cannot witness its own log. `infra/witness/` declares off-host `replay-verifier` (embedding `kernel-core`) for a separate AWS account (`witnessAccount != cellAccount` on `prod`) with its own `WITNESS_STATE_BUCKET`. Live Wave-4 apply waits for approval ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)):

- **Disjoint KMS keys:** `infra/witness` declares `witness_ed25519` (`ECC_NIST_EDWARDS25519`, `ED25519_SHA_512`) and `witness_mldsa44` (`ML_DSA_44` FIPS 204). Today, `infra/witness` verifies `ed25519` keys only and marks ML-DSA-44 cosignatures as a proposal.
- **Independent `WORM` archive:** `infra/witness` declares a KMS-encrypted S3 bucket (`COMPLIANCE` `365` days on `prod`, proposal; `s3:if-none-match = "*"`).
- **Read-only role:** IAM role `replay_verifier` holds strictly `s3:ListBucket`, `s3:GetObject`, and S3 `kms:Decrypt` on `kern_blobs`.
- **Three runtimes:** `infra/witness` supports ARM64 ECS Fargate (`1..=5` min EventBridge replay, `00:05 UTC` daily root) or separate EKS (`eks_pod_identity`, `eks_irsa`).

### `Zentrale` Identity and `RiskClass 3` Two-Approval `GitOps`

`Zentrale` (shared service layer) links `OIDC` logins to cryptographic gates:

- **`Keycloak` (`26.8.2`):** Two `system-ondemand` pods share `ispn` cache over `jdbc-ping`. `infra/zentrale/keycloak` creates the realm, `bearerOnly` kernel audience, and `Connect Portal` client. `workspace-controller` creates per-`Stream` `PKCE` and `RFC 8693` clients.
- **`Forgejo` (`15.0.11-rootless`):** `Forgejo` stores `tombstones.yaml`, `installation.yaml`, `streams/*.yaml`, and `enterprise.generated.yaml`. `bootstrap.py` maps `/forgejo` to `deklaration`, blocks direct `main` pushes, creates scoped tokens, and registers an HMAC webhook.
- **`Argo CD` (`v3.6.1`) and `RiskClass 3` `Gate`:** `Application/kernel` mounts `declarations.gate` (`vorlagen/core/application.yaml`). Rule `code-peer-approvals` grades `installation.yaml`, `tombstones.yaml`, `enterprise/*`, `budgets.yaml`, `adapters/*/adapter.yaml`, and `schedulers/*/scheduler.yaml` as `RiskClass 3`. `RiskClass 3` PRs need two non-author approvals (`evidenz.code.approved >= 2`) before `Gate` signs. `RiskClass 2` needs one approval, and `authority-no-grant` blocks principle breaches.

---

## 10.3 Supply-Chain Pins, Reproducible Builds, and Rejected Alternatives

Zero floating tags enter an `Installation`. Three SHA-256 `PIN.json` contracts bind `nexus_iac` strictly to `nexus_v2` and `nexus-workspaces` commits:

| Pin File (`nexus_iac/`) | Pinned Upstream Commit | Verified Artifacts |
|---|---|---|
| `infra/installation/schema/PIN.json` | `nexus-workspaces@c6e4c36` | `installation.schema.json` SHA-256 |
| `infra/host/chart/ci/layer-contract/PIN.json` | `nexus-workspaces@c6e4c36` | `charts/boundary`, `stream.schema.json`, `controllerKeyAuthority: true` |
| `infra/host/chart/ci/kernel-contract/PIN.json` | `nexus_v2@4f9c0c7` | `kernel/deploy` `0.2.16`, `imageDigest` (awaiting `0.2.17` / `0e625a6` pin bump) |

`check.py` and `infra/cell-addons/{host,installation}.tf` hash these files before `tofu plan`. Any commit, `<ver>-<commit7>` tag, or ECR digest mismatch aborts deployment.

### Reproducible OCI Builds and Private ECR Mirroring

`tools/toolchain/versions.json` checks all nine pinned CLIs (`OpenTofu`, `Terragrunt`, `Helm`, `kubectl`, `crane`, `jv`, `otelcol-contrib`, `PyYAML`, `pip`) by SHA-256. First-party OCI builds test byte reproducibility:

- **`nexus_v2` (`make image`):** `make image` builds the kernel image twice and fails on digest drift.
- **`nexus-workspaces` (`make controller-image`):** `make controller-image` builds the distroless controller twice from `git archive HEAD controller` (`--no-cache`, `SOURCE_DATE_EPOCH`, `rewrite-timestamp=true`). `oci_digests.py` compares digests, and `CONTROLLER_IMAGE_PLANT_NONDETERMINISTIC=1` tests refusal.

Third-party images enter `images.txt` (`41` artifacts at `nexus_iac@d1f0178` across `10` upstream registries) by digest after `age.py` (14-day image, 7-day chart) and `consumers.py` pass. `make spiegel` pushes local charts and starts VPC CodeBuild `<installation>-spiegel` with four `crane` workers checking `ERWARTET` hashes. During the `2026-11-27` probe (`471c766`), that mirror copied `39` artifacts in `164` seconds (down from `52` minutes). Policy `images-aus-ecr` admits only ECR digest pins.

### Why `nexus_iac` Rejects Common Alternatives

| Rejected Design | Failure Mode | Nexus Method |
|---|---|---|
| **AWS RDS Proxy** | Pins `SET LOCAL ROLE`/`set_config`; breaks RLS pooling. | `PgBouncer` `1.26.0` (`DISCARD ALL`, `max_prepared_statements = 0`). |
| **Shared/tainted base** | Mixes tenants with `Keycloak`/`kernel-node`; pods tolerate taints. | `system-ondemand` group plus `CEL` `Adm-A1` `nodeSelector`. |
| **`auth.passthrough`** | Leaks keys to Streams or passes spoofed headers. | `agentgateway` `PreRouting` strip plus `ESO` `secretRef`. |
| **ECR pull-through** | Serves only 3 registries without credentials (`images.txt` spans 10 registries / 40 artifacts); 30-char prefix limit; unpinned tags. | Digest `images.txt`, `age.py`, CodeBuild `crane` mirror. |
| **LLM ops / naive RAG** | Agents drift; naive RAG drops dates and statutes. | Deterministic `Mode C` `GitOps`, `OSCAL` + `DSSE`, `Pflichten`. |
| **Mock-only tests** | Mocks hide IAM bugs, RLS leaks, and races. | Zero AWS mocks; `PG18`, `agentgateway`, AWS probes, `Playwright`. |

`nexus_iac` skips `Cilium` Gateway API because chaining keeps AWS `kube-proxy`. It skips EKS `Argo CD` because that service cannot reach `Forgejo`.

---

## 10.4 Multi-Repo Delivery and Verification Pipeline (`Verification Levels 1–5`)

Authoritative CI evidence comes from dedicated build-server runners executing offline and container checks without AWS credentials. Developers still run local `make pre-ci` pre-checks. Only the coordinator runs AWS probes after owner approval.

![Multi-repo PIN promotion, RiskClass 3 Gate, Argo CD Sync, and verification pipeline](../assets/fig-12-ci-and-live-verification-flow.svg)

*Figure 12: Multi-Repo PIN Promotion, `RiskClass 3` Gate, `Argo CD` Sync, and Verification Pipeline.*

Figure 12 traces the pipeline across `nexus_iac`'s three `PIN.json` contracts (`nexus_v2` and `nexus-workspaces` only), `RiskClass 3` `Gate`, `Argo CD`, and `Verification Levels 1–5`. Sibling repositories `nexus-enterprise` and `nexus-normen` run their own verification lanes and promote declarations through Git pull requests rather than `PIN.json`.

### Mapping Across the Book's Three Verification Taxonomies

This table connects Chapter 10's five operational delivery levels (`Verification Levels 1–5`), Figure 03's seven defense layers (`L1–L7`), and Appendix B.3's five formal claim levels:

| Chapter 10 Delivery Level | Figure 03 Pyramid Layer(s) | Appendix B.3 Claim Level(s) | Primary Scope |
|---|---|---|---|
| **Level 1:** Offline guards & renders | `L1`–`L2` (`no_std`, deny lists, schemas) | Tested (static / golden) | `guard.py`, `tofu validate`/`test`, `build-rules`, `decl`, `SHACL` |
| **Level 2:** Proofs, bounds, & solvers | `L3`–`L6` (`SMT`, `Lean 4`, `Kani`, `DRT`, `Quint`) | Proved, Checked within bounds, Model checked, Decided, Tested | `Lean 4`, `Aeneas`, `Kani` (62 proofs), `TLC`, `Z3`/`cvc5`, `kernel-drt`, `kernel-sim` |
| **Level 3:** Live local containers | `L7` (runtime boundaries) | Tested (real binaries / `PG18`) | Ephemeral `PG18`, live `agentgateway`, `intake-broker`, `harness/tests/` |
| **Level 4:** Browser & persona E2E | `L7` (surface trust) | Tested (`Playwright` / `axe-core`) | `Werkbank` personas, WCAG AA, Hold v3 `WYSIWYS`, 5-tab `/mitglieder` |
| **Level 5:** Live AWS probe | `L7` (cloud custody & runtime) | Tested (live AWS `eu-central-1`) | Probed `nexus_iac@471c766` (`nexus_v2@125cc96f`, `nexus-workspaces@93587201`) |

### `Verification Level 1`: Static Guards, Schemas, and Golden Renders (`make pre-ci`)

- **`nexus_iac` offline suites:** `nexus_iac` runs `476` Python `def test_` functions plus `rechte_test.py`, `15` `check.py` self-tests, and `79` `tofu test` runs. `guard.py` blocks secrets, home paths, and 12-digit AWS IDs. Sixteen roots pass `tofu validate`. `.tftest.hcl` suites test vCPU caps, Ed25519 decoding, Store-2 KMS/IAM/S3 least privilege, `Keycloak` groups, and `D17` guards with zero `mock_provider`. Five charts check golden renders. DuckDB tests the `dbt` ledger.
- **Sibling repositories:** `build-rules` checks `154,064` Rust lines and deny lists. `nexus-workspaces` runs `634` Python tests across charts, guards, schemas, ontology, and harness suites. `nexus-enterprise` runs `728` Python tests (`decl`, JSON Schema, `SHACL`, `e2e/determinism.py`, S2 authority compiler, charts, tools).

### `Verification Level 2`: Formal Proofs, Bounded Checks, and Dual Solvers

- **`Lean 4` (theorem prover, `v4.35.0`):** `Lean 4` machine-checks `829` `modell/` (`458` required theorems) and `64` `Charon`/`Aeneas`-extracted `beweis/` theorems with zero `sorry`.
- **`Kani` (bounded Rust checker, `0.68.0`):** `Kani` checks `47` kernel proofs (all `59` planted mutants fail) and `15` workspace proofs (`62` total proofs). Those workspace proofs check 72-cell totality and `B3A`/`B4` partition locks within bounds.
- **`Quint` (protocol spec language) / `TLC` (explicit-state checker) and `Pflichten`:** `TLC` checks `5` invariants and rejects `8` bad variants. `Z3` (`5.4.1`) and `cvc5` (`1.4.2`) decide zero gaps, dead rules, or 64-bit overflows.
- **Differential and fault tests:** `kernel-drt` checks Rust against `Lean 4` over `50,000` seeds. `kernel-sim` tests linearizability.

### `Verification Level 3`: Live Local Containers and Real Binaries

- **`PG18` and `agentgateway` (`nexus_iac`):** Ephemeral `PG18` (`--network=none`) tests `bootstrap-enterprise.sql`, `btree_gist`, and `rolbypassrls = false` under `FORCE RLS`. Live `agentgateway` `v1.7.0` checks JWKS rotation, RFC 9728 URIs, `PreRouting` `/uploads/{ticket}` stripping, and body caps.
- **Enterprise and normative `PG18`:** `nexus-enterprise` runs `PG18` `18.6` write E2E on all `22` bound capabilities plus `intake-broker`/`dokument-leser` `TLS 1.3` `h2` `mTLS` and WAL-`LOGGED` `mcp_nonce_entries` tests. Other suites test `schedule-ticker` 76-day chaos, `kernel-node` SIGKILL/`Forgejo`, and `nexus-normen` `FORCE RLS` + `BINDING_V2` + `normen-api` live `e_auth` tests.
- **Workspace wire and loopback:** `nexus-workspaces` runs `429` Rust tests and `634` Python tests. Those suites check `SPIFFE` `mTLS`, `B3A` partition locks, `<= 10 s` Forgejo v17.0.1 push-reconciliation, FGAP v2 pruning, and `Hybrid Desktop` loopback E2E.

### `Verification Level 4`: Multi-Persona `Playwright` Visual and Accessibility Checks

`nexus-enterprise` runs `Werkbank` (enterprise web app) in headless Chromium (`playwright:v1.64.1-noble`) over `BFF`, `werkbank-server`, and Vite across four suites (`apps/werkbank/e2e/`):

- **`werkbank.e2e.mjs`:** This suite checks Nexus Shell, Stream switcher, `Connect Portal`, and `--storage-state` mode.
- **`lattice.e2e.mjs`:** This suite checks Enterprise `Lattice` and fail-closed `RFC 8785` applicability digests.
- **`uebersicht.e2e.mjs`:** This suite checks Front Door, typed forms, entity browser, `320px`/`1440px` reflow, and dual-caller scope.
- **`en5.e2e.mjs`:** This suite checks `/mitglieder`, `/charter`, `/blueprint`, `/ausfall`, `/kosten`, `/lattice`, and `BFF` logs.

Each suite runs `axe-core` WCAG AA audits across Dark, Grau, and Light themes and saves screenshots. `e2e/check` drives five personas (`ada`, `bruno`, `clara`, `emil`, `frida`) to test `Vier-Augen` `Hold` blocks (`403`), zero shadow state, and absent/hidden `403` parity.

### `Verification Level 5`: Live AWS Probe Installation (`SPEC` §9)

`docs/probe-runs.md` logs live `eu-central-1` probes. The `2026-11-27` Stage-1 probe ran `nexus_iac@471c766` (host chart `0.1.37`) with pinned `nexus_v2@125cc96f` (chart `0.2.7`) and `nexus-workspaces@93587201` (charts `0.1.6`/`0.1.1`/`0.2.0`/`0.1.0`). That run built a zero-drift stack in `59` minutes, mirrored `39` artifacts in `164` seconds, and provisioned RDS `18.6` in `9` minutes. It planned zero changes across `11` of `12` `Terragrunt` units, exited `0` on `make installation-diff`, and reached `Synced/Healthy` on `7` `Argo CD` apps.

That probe confirmed live AWS operation across four areas:

- **Enterprise RDS and `Adm-A9`:** `schema-pg-rds` `enterprise` DB bootstrap, `Adm-A9` adapter pod admission denial, and `ESO` sync passed.
- **Streams and metering:** Three temporary Streams (`shared`, `usesKernel: true`, `pool: own`) passed KMS `Gate` (`6.9–11.7` s), `Karpenter` (`86.5` s), `podPidsLimit=4096`, and `K3` metering.
- **Core security and preflight:** Live `SPIFFE` `mTLS`, S3 `aws:kms` `412` read-back, and step `4c` KMS Ed25519 `/v1/gate` and `C2SP` signatures on `nexus_v2@125cc96f` passed (`probe-runs.md:59`). Block `4e` passed `8/8` live `core-*` preflight checks (of `32` defined in `preflight-checks.yaml`), `10/10` Mimir alerts, and scratch RDS `restore` + `verify`.
- **Clean removal:** Clean `Gate` Stream removal left `0` Stream namespaces. Earlier teardowns (`probe-runs.md:25`) emptied cluster inventory while keeping `OpenTofu` state and KMS keys intact (workspace rules forbid automated deletion of state or KMS keys).

That probe omitted current commits (`nexus_v2@0e625a6` chart `0.2.17`, `nexus-workspaces@b7dbe6f`, `nexus_iac@d1f0178` host chart `0.1.57`). It also omitted Store-2 `authorityStore`, `PgBouncer` `1.26.0`, the three `rule_store` Sync hooks, `infra/witness`, and `Cilium` L7 chaining.

---

## 10.5 Verified Invariants, Failure-Mode Boundaries, and Open Limits

| Boundary | Verified Invariant | Fail-Closed Behavior |
|---|---|---|
| **`prod` locks** | Multi-AZ RDS, `COMPLIANCE` lock, no `simMode`, no synthetic keys, separate witness. | Schema, `check.py`, `Helm`, `OpenTofu` abort `plan`. |
| **Compute** | `system-ondemand`, `podPidsLimit=4096`, `kapazitaet` cap, `images-aus-ecr`. | `CEL` `Adm-A1` and `images-aus-ecr` reject pods. |
| **Gateways** | Strip auth/cookie/`Upgrade:` on `/uploads/`; strip model keys; cap `maxBytes`. | Strips headers first; bad paths return `403`. |
| **`S3 WORM` / KMS** | `s3:if-none-match = "*"`, `DenyBlobDestruction`, Pod Identity `kms:Sign`, `KRL`. | Overwrites return `412`; revoked keys fail. |
| **Database** | `rds.force_ssl = 1`, `DISCARD ALL`, `max_prepared_statements = 0`, `NOLOGIN` owners. | Plaintext fails; unsealed RLS returns `0`. |
| **Supply chain** | `PIN.json` SHA-256, 14d/7d age, `bind/drift`, `RiskClass 3` `>= 2` approvals. | `pre-ci`, `plan`, `Forgejo`, `Gate` block merges. |

### Explicit Unverified and Open Boundaries

- **Live AWS probe skew:** Probe step `4c` (`2026-11-27`) verified live KMS Ed25519 signatures on `nexus_v2@125cc96f` (`probe-runs.md:59`). Current `nexus_v2@0e625a6` (`0.2.17`), host chart `0.1.57`, and Store-2 KMS `authorityStore` have no live AWS probe yet.
- **Off-host witness live run:** Offline suites (`guard.tftest.hcl`, `witness_test.py`) check `infra/witness/`. Live cross-account AWS `replay-verifier` waits for Wave-4 approval. `ML_DSA_44` `C2SP` wire encoding stays a proposal.
- **Unverified AWS add-ons and hooks:** Live AWS runs omit `PgBouncer` `1.26.0`, `pgbouncer-enterprise` (gated on `Adm-A9`), and the three `rule_store` Sync hooks. They also omit `Cilium` L7/FQDN chaining on EKS `1.36`, `aws_kms` `SPIRE` keys, and `agentgateway` token counts. Probe `471c766` (`probe-runs.md:60`) also skipped block `4d` (`enterprise.generated.yaml` merge and view-paging), interactive browser login past redirect, and `Forgejo` native Bearer JWT auth.
- **Pending workbench probes:** `make probe-terminal` and `make probe-desktop` pass loopback suites and wait for AWS cluster runs.
- **Manual governance:** No CI cron runs drift plans, and GitHub does not lock `main`. Coordinators enforce green checks, reviews, and `probe-runs.md` logs.

---

## 10.6 Cross-Repository Connections

`nexus_iac` anchors the five-repo DAG. It pulls digest pins from `nexus_v2` and `nexus-workspaces` and sends `installation.yaml` to `Forgejo` through PRs. `OpenTofu` never writes to Git. External services and companion platforms federate directly through the four open contracts in [Chapter 06.8](06-human-and-agent-surfaces.md#068-nexus-federation-protocol-for-external-systems) rather than adding central credential proxies. Only immovable SaaS such as Microsoft 365 uses the target RFC 7523 OIDC WIF edge-shim, which needs zero Azure cloud infrastructure (`docs/nexus-federation-protocol.md`).

| Repo | Contract with `nexus_iac` | Runtime Boundary |
|---|---|---|
| **`nexus_v2`** | `kernel-contract/PIN.json` pins `0.2.16` (`4f9c0c7`; `0.2.17` / `0e625a6` pin bump queued). | `Application/kernel` mounts trust keys, 9-field Store-2 `authorityStore`, RDS `kern`, `S3 WORM`, KMS `kern_signer`; `witness` declares `replay-verifier`. |
| **`nexus-workspaces`** | `schema/PIN.json` and `layer-contract/PIN.json` pin `c6e4c36`, `charts/boundary`. | `infra/installation` emits `installation.yaml`; `Application/installation` runs `workspace-controller` and `32` preflight check definitions. |
| **`nexus-enterprise`** | PRs send `enterprise.generated.yaml`, `org/s2-authority-policy.json`, `budgets.yaml`, `adapters/*`, `schedulers/*`. | `bind/drift` and `RiskClass 2`/`3` `Gate` guard merges; `enterprise` DB, `agentgateway`, and `Playwright` run on base. |
| **`nexus-normen`** | `spec.core.ruleStore` and `spec.components.normen` declare three Sync hooks and `charts/normen`. | `PgBouncer` transaction pool isolates `13` runtime logins (`33` total roles); `NC-0a` governs `rule-release` keys. |

Follow two steps to upgrade a component:

1. Update one pin, pass offline checks, and get peer review.
2. Mirror with `make spiegel` and roll out through `Argo CD`.

---

## Key Takeaways

- **One manifest drives every profile:** `spec.typ` locks `prod` to Multi-AZ RDS, `COMPLIANCE` lock, real clocks, hardware keys, and separate witnesses.
- **Physical isolation matches trust:** `system-ondemand`, `Karpenter` `shared`/`m7i` `sandboxed`, `Cilium`, `SPIRE`, and `PreRouting` stop escape.
- **Hardware custody outlives compromise:** `S3 WORM`, Pod Identity KMS Ed25519 keys, decoupled `KRL` keys, and `D17` witness declarations protect evidence.
- **Supply-chain pins stop drift:** Three `PIN.json` files (`nexus_v2` and `nexus-workspaces`), reproducible OCI builds, `age.py`, and `RiskClass 3` `GitOps` gates guard pods.
- **Honest verification pipeline:** `Verification Levels 1–5` connect `Lean 4`, `Kani`, `Quint`, `Z3`/`cvc5`, `PG18`, `Playwright`, and probe `471c766` while naming open unprobed boundaries.
