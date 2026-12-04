# Chapter 09: Workspaces, Isolation Boundaries, and Developer Surfaces

> **What This Chapter Covers**
>
> - **Multi-tenant `vCluster` isolation:** Section 09.1 explains how `nexus-workspaces` isolates enterprise Streams and developer sandboxes on one host cluster.
> - **Tier-2 ontology and lifecycles:** Section 09.2 details the `fleet:` ontology (`Factory`, `Stream`, `Task`, `BindingAdapter`, `DataClass`, `UsageKind`) and lifecycle states.
> - **Controller verification:** Section 09.3 covers Rust `workspace-controller`, 15 `Kani` proofs, `W1`–`W8`, `B3A` partition locks, FGAP v2 pruning, Forgejo push-reconciliation, and `isolatedConfirmationOrigin`.
> - **Host containment and `Kata`:** Section 09.4 traces `vCluster` `0.38.0`, all 17 host `CEL` admission policies, `Kata` (`U15`) on `m7i`, and `NC-5` OCR profiles.
> - **Developer surfaces and budgets:** Sections 09.5 and 09.6 cover `Connect Portal`, `Sidebar`, `Unkernel` `Hybrid Desktop`, `Wisp`, and `CUR 2.0` epic budgets.

---

## 09.1 What `nexus-workspaces` Does and How a `Stream` Works

Teams need isolated Kubernetes clusters without one cloud cluster per team. `nexus-workspaces` builds that isolation on one host cluster, called an `Installation` (tenant cluster). Each `Installation` owns one `Factory` (workspace group) and two or more isolated `Stream` (team workspace) instances.

Every `Stream` runs open-source `vCluster` (virtual cluster) `0.38.0` in host namespace `stream-<name>`. Workloads use a private API while host rules confine synced pods. Enterprise Streams host `Werkbank` (enterprise web app), `BFF` (Go web backend), `MCP` (agent tool protocol), and `usesKernel: true` workloads. Developer Streams host terminals, agent sandboxes, and `Unkernel` (browser Wasm Linux) desktops with or without `nexus_v2`.

Git holds `installation.yaml` and `streams/<name>.yaml`. Pull requests pass offline checks and, with `installation.core`, the `nexus_v2` `Gate` (change gate). Deterministic control jobs run without AI models in `Mode C` (AI-free deterministic mode).

This design rejects three alternatives:

- **Cluster-per-team sprawl:** Separate EKS clusters multiply control-plane bills, IP exhaustion, and upgrade lag.
- **Licence-gated add-ons:** Rule `W32` bans proprietary tools and drops paid `vCluster` DNS or CNI plugins.
- **Plain namespaces:** Shared namespaces share one API server and leak cluster-scoped objects.

---

## 09.2 Tier-2 Platform Ontology and Lifecycle State Machine

Nexus splits vocabulary across four disjoint `RDF` (ontology graph format) 1.1 and `SHACL` (graph shape validator) `Tier` (ownership tier) levels. Tier 1 (`k:` in `nexus_v2`) owns kernel terms. Tier 2 (`fleet:` in `ontology/platform.ttl`) owns `Cell`-free platform terms. Tier 3 (`ex:` in `nexus-enterprise`) defines business domains. Tier 4 holds installation YAML.

A second enterprise reuses Tiers 1 and 2 unchanged. Offline `make check-ontology` checks Turtle graphs and closed `SHACL` shapes with pinned `rdflib 7.6.0` and `pyshacl 0.40.2`.

| Tier-2 Class (`fleet:`) | Meaning | Schema Lock |
|---|---|---|
| `fleet:Factory` | Grouping name for one `Installation`. | Zero objects (`W3`). |
| `fleet:Stream` | One OSS `vCluster` in `stream-<name>`. | `stream.schema.json` (`W1`). |
| `fleet:Task` | Usage unit (`betrieb/<stream>` or run). | Zero budgets (`W21`). |
| `fleet:BindingAdapter` | Isolated adapter in `adapter-<name>`. | `reference-pg`, `schema-pg`, `schema-pg-rds`, `gateway`. |
| `fleet:DataClass` | Ordered confidentiality level. | Drives `W10` and RAM-only guards. |
| `fleet:UsageKind` | Metered host resource (`UsageUnit`). | `mcpu-s`, `mib-s`, `gib-h`, `node-s`. |
| `fleet:PlatformAction` | Five `RiskClass 2` authority actions. | `StartCapability`, `AnswerHold`, `CapabilityNutzen`, `CreateCapabilityRecord`, `UpdateCapabilityRecord`. |

`platform.ttl` also defines `fleet:DatensatzVerweis` (record pointer) and keeps Tier-3 marks (`fleet:einstufung`, `fleet:personenbezogen`, `fleet:zeilenregel`). Every `SKOS` scheme matches the six JSON Schemas 1-to-1.

### Lifecycle States, Tombstones, and Budget Suspension

Each `streams/<name>.yaml` sets `active`, `draining`, `sleeping`, or `detached`:

- **`active` and `draining`:** `workspace-controller` (Stream host controller) runs the control plane, CoreDNS, synced pods, and optional `apps-login` (browser login gateway). On `draining`, `K5` `stream-quiesce` blocks new `Lauf` (capability run) starts, forks, and cross-Stream calls.
- **`sleeping`:** `workspace-controller` scales control-plane, CoreDNS, and `apps-login` to zero, drops `Argo CD` (GitOps controller) registration, and deletes synced pods while keeping PVCs.
- **`detached`:** `workspace-controller` prunes cluster-scoped and cross-namespace objects (`NodePool`, `FlowSchema`, `ClusterSPIFFEID`, syncer RBAC, `TLSRoute`, gateway rules, `Argo CD`, `Keycloak` (identity server)) while keeping namespaces and volumes.

Deletion starts from `detached`. After prune finishes, a `RiskClass 3` PR deletes `streams/<name>.yaml` and adds `<name>` to `tombstones.yaml`. No future `Stream` reuses a tombstoned name (`W2`, `W36`). Budget suspension (`D27`) runs as a controller-derived state without Git edits (`W6`).

---

## 09.3 Rust `workspace-controller`, Admission, and Gate Engine

Two Rust crates run the control plane. `workspace-model` parses strict YAML, emits canonical `RFC 8785` (canonical JSON spec) JSON, and checks declarations. `workspace-controller` runs the `Forgejo` (self-hosted Git server) webhook `Gate`, `Keycloak`/`Argo CD` sync, `Connect Portal` (workspace portal), quiesce, metering, and `BudgetReconciler` (budget guard).

Verification covers 429 Rust tests (`13` `#[ignore]`), 15 `Kani` (bounded Rust checker, `0.68.0`) proofs, 634 Python tests, and 32 preflight check definitions.

### Core Requirements `W1`–`W8`

| Req | Rule | Guard |
|---|---|---|
| `W1` | One `Stream` equals one OSS `vCluster` in one namespace. | `charts/boundary`, `workspace-model` |
| `W2` | Unique names match files and lock in `tombstones.yaml`. | `validate.rs`, `tombstones.yaml` |
| `W3` | One `Installation` owns one `Factory`; zero `Factory` objects. | `charts/installation` |
| `W4` | Charts write host objects; syncer owns synced pods. | `charts/boundary`, `U3` |
| `W5` | No member weakens host rules, `restricted` PSS, or `csi.spiffe.io`. | `CEL` `Adm-A1`–`A8`, `isolatedConfirmationOrigin` |
| `W6` | Every host object and declaration slot has one writer. | `workspace-controller check` |
| `W7` | Zero installation, `Factory`, or `Stream` names in code or charts. | Two-name parity guard |
| `W8` | Zero CRDs; touches only `workspace-members` RBAC and `/openid/v1/jwks`. | `VirtualRbacGuard`, `Kani` |

### Fifteen `Kani` Bounded Safety Proofs

Mock-only tests miss edge transitions and integer overflows. Both crates compile pure models into 15 `Kani` harnesses (`11` in `workspace-controller`, `4` in `workspace-model`) and bisimulate every cell against production code:

- **Lifecycle and DNS (2 harnesses):** These harnesses check totality within bounds over 72 `(lifecycle, usesKernel, access)` cells, deletions (`W2`, `W15`, `W34`, `W36`), and DNS rules.
- **Pod safety, RBAC, and `B3A`/`B4` locks (6 harnesses):** Three harnesses check `effective_pod_grace_period` (`1..=30 s`, `Adm-A7`, `W37`), `VirtualRbacGuard` (`W8`), and unlabeled-pod rejection (`U3`). Three more check `B3A` rebucketing locks, dynamic-unit bans under `B3A`/`B4` (`workspace-model/src/kani_proofs.rs:450`), and protected group pruning.
- **`K4` quiesce gate (1 harness):** This harness checks within bounds that drain exits require `quiesced == true`, zero open runs, and zero `Hold` (approval pause) records. It also checks timer bounds (`seq <= 2^53 - 1`) and monotonic backoff.
- **Metering and backfill (6 harnesses):** These harnesses check leap years, `3600 s` `UtcHourBucket` spans, `0..=3600 s` overlap, `betrieb/<stream>` billing (`W12`, `W14`), and `BoundedBackfillModel` bounds.

### Dual `Gate`, `B3A` Partition Lock, FGAP v2 Pruning, and Forgejo Revocation (`#219`–`#221`)

On every `Forgejo` PR, `workspace-controller` runs offline `check`, board checks (`W43`–`W48`), and live pre-gate checks (`K4` `stream-open` or prune checks). It calls `POST /v1/gate` (`kind: "code"`) over `mTLS` (mutual TLS) 1.3 with `SPIFFE` (workload identity spec) identities and zero `Authorization` headers.

When `declarations.authority` bytes change in `kernel/enterprise.generated.yaml`, `workspace-controller` checks `accounts[].approval_keys` (`check.rs:641`) and forwards signed `body.genesis` attestations (`pipeline.rs:1644`). It aligns N62c `key-authority` `keys.json` and MCP `managed-mtls` contracts (`#219`), then calls `POST /v1/publish` (`W35`) and `POST /v1/gate` (`kind: "authority"`). It verifies Ed25519 receipts, rejects eight weak keys, and checks `parsed.key == canonical_request_key`.

Six checks close origin, partition, pruning, revocation, view, and adapter boundaries:

- **`isolatedConfirmationOrigin` and `--cookie-refresh=2m` (`W5`, `#220`):** When `stream.mcp`, `stream.applications`, and `usesKernel: true` co-exist, `check` requires `isolatedConfirmationOrigin: true`. It locks `<stream>.<entry.appDomain>` to one `/` app, forbids `stream.terminal`, and enforces `--cookie-refresh=2m` (`applications.yaml:280`). It also sets `nexus_channel: "first-party"` on `stream-<name>-apps` and `stream-<name>-kernel` for live Hold v3 `WebAuthn`.
- **`B3A` partition lock and dynamic-unit ban (`#221`):** `gate/client.rs:82` and `validate.rs:4948` require `nexus-partition-cosign-v1` co-signatures for `B3A` statutory role (`betriebsrat`, `sbv`, `jav`) rebucketing. Those checks also forbid dynamic project units under `B3A` or `B4` subtrees (`Kani`-checked).
- **FGAP v2 group pruning (`identity/groups.rs:33–141`, `#221`):** `workspace-controller` syncs live `e_auth` protection sets and prunes stale Realm Groups (`1..=100` groups/pass, `1..=500` memberships/pass). It preserves `B3A`, `B4`, and platform bootstrap groups untouched.
- **Forgejo v17.0.1 push-reconciler (`git/revocation.rs:76, 767`, `#220`):** A leader-gated reconciler enforces `MAX_REVOCATION_SLA <= 10 s` on Keycloak revocations. It revokes Forgejo PATs, SSH keys, team memberships, and suspended accounts immediately.
- **`N21b` and `N11c` (`enterprise.rs`, `scheduler.rs`):** `check` limits `call: "view"` to non-`stockOnly` `over: "object"` views (`N21b`) for `bearbeitung:`/`beteiligte:` subjects. For `N11c`, it admits `person:<capability>` only on `project`, `records`, `holds`, and `signals` for declared capabilities, and mirrors `schedulers[].viewObjectTypes[]` (`0..=16`) into Layer-2 `installationCalls`.
- **`N18d` `batchMax` (`adapter.rs`):** Every `adapters/<adapter>/binding.json` caps `types[].acts[].batchMax` to integers `1..=200` for `schema-pg-adapter` advisory-lock safety.

---

## 09.4 `vCluster` Control Planes, 17 Admission Policies, and `Kata` Profiles

`charts/installation`, `charts/boundary`, and `charts/vcluster-values` stamp every boundary onto the host cluster. No virtual tenant can weaken those host objects (`W5`).

### Staged `Ring`s, Snapshots, and 17 Host `CEL` Admission Policies

Each `Stream` pins a `Ring` (upgrade ring) for `vCluster` `0.38.0`, the boundary chart, and virtual Kubernetes versions. `Ring 0` validates canaries for seven days before `Ring 1`. `check` blocks downgrades (`W40`) and checks `U18`.

In `access: admin` Streams, a `CronJob` and `Argo CD` `PreSync` Job hold `Lease/vc-<name>-snapshot-lock` and run `/vcluster snapshot` before taking a `VolumeSnapshot` (`W39`). This rejects raw copies of live SQLite files.

Every `stream-<name>` namespace stacks four host barriers:

- **Three `ResourceQuota` scopes (`W23`):** Host quotas separate control-plane pods from workloads and cap storage, Services, Secrets, and ConfigMaps (`LoadBalancer: 0`, `NodePort: 0`).
- **Default-deny network and declared `Cilium` DNS (`W24`, `W26`, `W27`):** `vCluster` drops virtual `NetworkPolicy` sync. Workloads reach same-Stream pods, their API, forwarder-free CoreDNS (`1053`), `core.gateway`, `core.telemetry`, `offers`/`reaches`, and `core.kernel`. Host charts declare `Cilium` (eBPF network plugin, `1.20.5`) exact-`matchName` DNS rules (`nameError`). Live `Cilium` L7/FQDN chaining on EKS `1.36` remains unverified (Chapter 10, [Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)).
- **API Priority and Fairness (`W28`, `W29`):** One `FlowSchema` per syncer isolates churn. Syncer RBAC reads only Services, Endpoints, and `RuntimeClass`.
- **17 native `CEL` `ValidatingAdmissionPolicy` objects (`admission-policies.yaml`):** Kubernetes evaluates `CEL` (rule expression language) natively across five policy groups:
  - **Core Stream (`Adm-A1`–`Adm-A8`, 8 policies):** `Adm-A1`–`A3` enforce pool `nodeSelector` (`shared`/`own`), ban `spec.nodeName`, enforce `runtime: sandboxed`, and split workload from control-plane priority. `Adm-A4`–`A7` ban `externalIPs`/`ExternalName`/`LoadBalancer`/`NodePort`, require non-`betrieb` `<labelPrefix>/task`, guard namespace deletion, and cap grace at `30 s`. `Adm-A8` enforces `restricted` Pod Security and admits only read-only `csi.spiffe.io` volumes.
  - **Delivery secret guard (1 policy):** `workspace-admission-delivery-secrets` confines delivery secrets strictly to authorized namespaces and ServiceAccounts.
  - **Adapter isolation (`Adm-A9`, 4 conditional policies when `hasAdapters`):** Four `a9-adapter-*` policies (`namespaces`, `pods`, `services`, `pvcs`) confine `adapter-*` namespaces, five ServiceAccounts, Secrets, and `<= 50Gi` `schema-pg` PVCs.
  - **Scheduler isolation (3 conditional policies when `hasSchedulerRuntime`):** Three `scheduler-*` policies (`namespaces`, `pods`, `services`) isolate host `schedule-ticker` workloads.
  - **Gateway budget guard (1 conditional policy when `hasCore && hasBudgets`):** `workspace-admission-gateway-budget-policies` locks gateway rate-limit and budget policies to `BudgetReconciler`.

`SPIRE` (workload identity server, `1.16.0`) issues `spiffe://<trustDomain>/stream/<name>` only to pods with `vcluster.loft.sh/managed-by: vc-<name>` (`W17`). Workloads call `Keycloak` `26.8.2` with `600 s` `TokenRequest` assertions (`RFC 7523`, zero static secrets, `W16`).

### `Kata` MicroVMs (`kata-clh-runtime-rs` `U15`) and `NC-5` Profiles

Placement splits `pool` (`shared` vs. `Karpenter`, node autoscaler, `1.15.0` `own` `NodePool` scaling to zero) from `runtime` (`default` vs. `sandboxed`). On `runtime: sandboxed` Streams, `Adm-A2` enforces `Kata` (micro-VM runtime, `4.3.1`) with `RuntimeClass` `kata-clh-runtime-rs` (declared in `nexus_iac/infra/installation/main.tf:165`; `nexus-workspaces/docs/host-prerequisites.md:68` marks `U15` unverified live on EKS).

`nexus_iac` defaults `sandboxedInstanceFamilies` to `["m7i"]` so dedicated non-burstable EC2 nodes run instead of `-flex`. Nested virtualization uses a `4 CPU / 16Gi` floor. Bare-metal `.metal` nodes use `96 CPU / 192Gi`. Without `kata-clh-runtime-rs`, `containerd` `v2.1.0` returns `FailedCreatePodSandBox` and never runs `runc`.

Normative synthesis and OCR (`WS-NC-5`, `#166`) reuse the closed `Stream` schema without tombstone churn:

- **Standing `Kata` synthesis Streams:** Two `runtime: sandboxed`, `usesKernel: true` Streams run `batch/v1` Jobs under `W11` caps and `BudgetReconciler`. `synth-normal` uses hosted models (`W10`). `synth-vertraulich` omits `hosted-models`, returns `403`, and runs `self-hosted-models` on air-gapped endpoints (while deterministic non-AI jobs run in `Mode C`).
- **Air-gapped OCR (`stream.pushBroker`):** Pre-warmed `Kata` pods (`usesKernel: false`, `modelTokensPerDay: 0`, `zeroEgress: true`, UID `65532`, read-only rootfs) enforce `egress: []`. Those rules block TCP, UDP, DNS, and IMDS (`169.254.169.254`). Ingress opens only to callers verified with `ConfigMap/push-broker-authz` `SPIFFE` IDs.
- **Baked weights and license ban:** Immutable OCI images bake SHA-256 weights. `Parser Level 0` runs `Poppler` (PDF extractor, `GPL-2.0` + SPDX SBOM) in a subprocess. `Parser Level 1` runs `Docling` (`MIT`), `TableFormerV2`, `PP-OCRv5 ONNX`, and GPU `PP-StructureV3` (`Apache-2.0`). `Parser Level 2` runs human-held `olmOCR-2` (`Apache-2.0`, `autoCommitNumeric: false`). `make check-rules` bans `TableFormer v1.x`, `Marker`, `Surya`, and `MinerU`.

---

## 09.5 Developer Surfaces: `Connect Portal`, `Sidebar`, and `Hybrid Desktop`

Nexus gives operators and developers one entry while keeping strict per-Stream and per-person walls.

![Workspace isolation boundaries, Connect Portal, and Unkernel Hybrid Desktop](../assets/fig-10-workspace-isolation-and-unkernel.svg)

*Figure 10: Workspace Isolation Boundaries, `Connect Portal`, and `Unkernel` Hybrid Desktop.*

Figure 10 traces the developer path from login to per-person `Kata` pods. Users sign in once at `Connect Portal` with `PKCE` (login code proof) `S256` and enter `apps-login` through Silent SSO. Browser tabs run `/terminal/` PTYs or same-origin `Unkernel` desktops over locked `Wisp` (binary WebSocket mux) channels (`pod:7682` `nexus-exec`, `pod:5640` `9p2000.L`) to their `Kata` pod.

### `Connect Portal` and Unified Collapsible `Sidebar`

`Connect Portal` (`connect.<entry.domain>`) listens on loopback `127.0.0.1:8082` in `workspace-controller` behind `oauth2-proxy` `v7.15.6` (`PKCE` `S256`, `__Host-ws_connect` `15m`, `--session-cookie-minimal=true`, RP-Initiated Logout). It serves escaped zero-JS HTML5 (`CSP: default-src 'none'; style-src 'unsafe-inline'; ...`).

On `GET /`, the controller parses `X-Forwarded-Groups` and queries only candidate `stream-<name>` namespaces with targeted `GET` calls. It leaks zero unauthorized Streams. Cards show **Open Desktop**, **Open Terminal**, **Open `<service>`**, and budget badges. For `admin`/`gitops` users, a zero-JS `<details>` drawer downloads a `kubelogin` kubeconfig (`stream-<name>-login`, `404` otherwise).

Navigation shares one collapsible left `Sidebar` (navigation rail: `260 px` expanded, `70 px` rail). `Werkbank` ships this `Sidebar` on `main` (`Sidebar.tsx`) with Factory/Stream scope, `Desktop`, `Terminal`, and `Connect / Streams` links. Active `WS-UX-5` polish extends that rail to `Connect Portal` (zero-JS checkbox), `/desktop/` (default collapsed), and `/terminal/`.

### `Hybrid Desktop`, `Unkernel`, `Wisp`, `9p2000.L`, and Warm-Pool PTYs

Opt-in `stream.terminal` and `stream.terminal.desktop` route through `apps-login` (`--proxy-websockets=true`, `--cookie-expire=15m`) to `terminal-broker` (terminal session broker). Host `NetworkPolicy` excludes `terminal.namespace` from `allow-workload-intra-stream` and `allow-workload-to-control-plane`. Session pods hold zero virtual API access and zero lateral ingress.

Seven mechanisms secure interactive work:

- **Per-person `Kata` pods and warm pool:** `terminal-broker` checks CSWSH `Origin` and maps callers to `owner-sub-hash = sha256(sub)[:12]`. It claims a zero-credential `Kata` pod (`warmPoolSize`, default `3`) with a `< 200 ms` latency target *(proposal)*. **Throwaway Reset** swaps in a clean pod, wipes the old pod and `0440` Secret, and refills the pool. `tmux` survives disconnects.
- **Native Attach CLI (`nexus-attach`):** Callers mint a `60 s` single-use HMAC token and attach over WSS to `/terminal/ws/attach/<session_id>` without cookies. `HTTPRoute/apps-login` strips `X-Forwarded-Uri` and `X-Original-URL` to block `--skip-auth-route` spoofing.
- **Same-origin `Unkernel` Linux in Wasm:** `build-unkernel-bundle.sh` builds atop pinned `pithings/unkernel` (`v0.2.0-261127-3b71fa5`) outside Git. It checks SHA-256 digests for the 4-CPU SMP Linux (`7.3.4+`) `.wasm` kernel and Alpine `3.24.4` EROFS rootfs. `broker.py` serves assets same-origin with RFC 9110 `Range` streaming under `COOP: same-origin`, `COEP: require-corp`, and `CORP: same-origin`. Split CSP enforces `DENY` on `/desktop/` and `SAMEORIGIN` on `/desktop/static/*`. Absent JSPI (`WebAssembly.Suspending`) or cross-origin isolation opens a `/terminal/` fallback. Elevated `DataClass` Streams enforce RAM-only `ephemeral` mode (`Clear-Site-Data`, zero OPFS/IndexedDB).
- **`TabSplit` (tab-versus-pod command router) routing:** Default `table-only` (`routing-zshrc`) runs light tools in-tab and sends heavy or unknown commands to the `Kata` pod. Commands over `2 s` CPU auto-demote into `/work/.tabsplit/verdicts`. Optional `gateway-systemone` queries `/v1/hosted/systemone` over `SPIFFE` `mTLS` (`0.7`/`0.3` thresholds) and falls back to `pod`.
- **Locked `Wisp` v1 mux, `nexus-exec` (pod exec proxy), and `9p2000.L`:** `wisp_mux.py` terminates `Wisp` in `terminal-broker` and admits only `pod:7682` (`nexus-exec`, zero `sshd`/SSH keys) and `pod:5640`. Port `5640` runs a non-root `9p2000.L` `/work` server (`512 KiB` msize, `Twalk <= 16`, realpath jail) that blocks UID `0`, `..`, symlinks, `Tmknod`, and `chown`. Raw IPs, IMDS, DNS, external hosts, and UDP close with `WISP_CLOSE_BLOCKED` (`0x47`). Dual `MessagePort` channels split odd (`9p2000.L`) and even (`nexus-exec`) streams.
- **Dual-socket `13-minute` `HANDOVER` (session handover):** At `T = 780 s` (`13 m` of `900 s`), `desktop.js` calls `/desktop/api/auth/ping` and opens epoch `N+1`. Bidirectional fencing (`handover_client_fence` -> `handover_server_fence` -> `handover_ack`) migrates live streams with zero dropped bytes. Revoked users close at `15 m` (`4401`).
- **Zero-key gateway bridge and Git identity:** `gateway-bridge` (`UID 65533`) holds rotating `SPIFFE` SVIDs and strips client auth headers. It attaches signed `X-Nexus-Delegated-Actor` (`human: false`, zero PII) and calls `/v1/<routeTier>` over `mTLS`. `terminal-broker` pushes sanitized `GIT_*` identity and `<= 300 s` host-pinned `git-credential-nexus` grants to `session-agent` with zero disk tokens. Optional `persistent-per-user` PVCs (`1Gi..100Gi`) survive **Reset VM** and require `WIPE work-<owner-sub-hash>` for **Wipe `/work`**.

This design rejects shared origins, agents with static keys, and laptop caches for confidential Streams. Terminal isolation blocks co-tenants and non-admin pods. Teams needing administrative non-access use `access: gitops`.

---

## 09.6 `CUR 2.0` Billing, Fail-Closed Budgets, and Cross-Tier Links

The cloud bill defines financial truth. `nexus_iac/ledger/` ingests AWS `CUR 2.0` (AWS cost export) Parquet exports with 37 columns and reconciles EC2 costs against split pod lines (`scad_used`, `scad_unused`, `scad_residual <= 5%`). Daily checks hold to `0.00000001` with zero person columns (`no_person_columns`).

Attribution needs zero workload tags (`W13`). Shared pods map through `aws:eks:namespace` (`scad_used`). Shared idle stays in overhead `idle` (`D25`). Own-pool nodes carry `karpenter.sh/nodepool = workspace-own-<name>` and bill whole hours. Volumes map through `fabrik.example.org/installation-pvc`. `SPIFFE` OTLP tokens multiply dated price tables (`deepseek-flash`, `deepseek-v4-pro`) with `model-invoice-variance`. Git history on `main` maps `(stream, hour)` to `boardItem` (`stream_bezug`, or `unreferenced`). `workspace-controller` also appends hourly host metrics through `K3` `POST /v1/usage-append` under `betrieb/<stream>` (`W14`).

### Fail-Closed Monthly Epic Budgets (`D27`)

Root `budgets.yaml` (`utc-calendar-month`, `carryOver: false`, `RiskClass 3`) caps monthly epic spend and `allocations[]` ceilings. Headroom raises need fresh four-eyes `raiseApproval` (`requestedBy != approvedBy`).

Leader-gated `BudgetReconciler` checks `budgets.yaml` against `mtd.json` (`workspace-epic-spend/v1`, `48 h` window) without Git edits (`W6`):

- **Warning (`>= 80%`) and incomplete:** `BudgetReconciler` posts one idempotent `Forgejo` comment without person names. Incomplete spend (`complete: false` or `refusedCalls > 0`) blocks models (`429`) while other pods run.
- **Stale (`> 48 h` or invalid):** `BudgetReconciler` freezes lifts, holds gateway caps, and enforces current-month snapshots at `>= 100%`.
- **Suspended (`>= 100%`):** `BudgetReconciler` applies `AgentgatewayPolicy` `429` (`epic_budget_exceeded`) and `ResourceQuota/workspace-budget-suspend` (`pods: 0`). It runs `K5` quiesce and `K4` drain checks, then removes synced pods while keeping control planes and PVCs.

Exact rational checks (`harness/budget_differential.py`) verify dbt producer and Rust consumer parity offline instead of mock-only tests.

### Failure-Mode Boundaries, Open Items, and Neighboring Tiers

| Boundary | Trigger | Action |
|---|---|---|
| `workspace-model` / `Kani` | Bad edge, `admin -> gitops`, untombstoned delete | Fails PR check; `Kani` checks totality within bounds. |
| `K4` `stream-open` | `quiesced == false`, open run/Hold/timer, `> 1 MiB` | Keeps `draining`; blocks sleep/detach. |
| 17 host `CEL` policies | Bad pool, runtime, root UID, extra CSI, adapter/scheduler drift | Host API server denies pod or object. |
| `Kata` `kata-clh-runtime-rs` | Missing `Kata` handler | `FailedCreatePodSandBox`; zero `runc`. |
| `Wisp` & `9p2000.L` | Raw IP, IMDS, UDP, foreign pod, UID `0`, symlink | `WISP_CLOSE_BLOCKED` (`0x47`) or 9p error. |
| `13m` `HANDOVER` / Auth | Revoked caller or failed `/desktop/api/auth/ping` | Closes WebSocket at `<= 15 m` (`4401`). |
| `BudgetReconciler` | Spend `>= 100%` or missing required epic | `429` + `pods: 0` + `K5` quiesce. |

Six live AWS EKS items remain `(unverified)` ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)). They cover live `make probe-terminal` and `make probe-desktop`, multi-cycle `--cookie-refresh`, and live `Forgejo` `OIDC` pushes. They also cover `csi.spiffe.io` inside EKS `Kata` guests (`U15`) and `Cilium` L7/FQDN DNS chaining on EKS `1.36`.

- **`nexus_v2`:** `nexus-workspaces` pins fixture `kernel-pin.json` (`4e0317d5`), calls `kernel-node` over `SPIFFE` `mTLS` (`K2`–`K6`), checks `N21b`/`N11c`/`N18d`, and runs zero journal writes (`W20`).
- **`nexus_iac`:** `nexus_iac` runs EKS, `Cilium`, `Karpenter` (`m7i`), `Kata` `4.3.1`, `SPIRE` `1.16.0`, `Zentrale` (shared service layer), `agentgateway` `v1.7.0`, and `mtd.json` (`W18`).
- **`nexus-enterprise`:** `nexus-enterprise` deploys Streams, `Werkbank`, `BFF`, `MCP`, `adapter-*` (`Adm-A9`), `scheduler-*`, and `kernel/enterprise.generated.yaml` (`W2`).
- **`nexus-normen`:** `nexus-normen` runs `WS-NC-5` `Kata` synthesis Streams and zero-egress `pushBroker` OCR pods without exposing `rule_store`.

---

## Key Takeaways

- **Hard virtual walls:** `nexus-workspaces` runs OSS `vCluster` `0.38.0` per `Stream` under 17 `CEL` admission policies, `SPIRE`, and declared `Cilium` DNS (`W1`–`W8`; L7 unverified on EKS).
- **Checked controller:** Fifteen `Kani` bounded proofs, dual `Gate` checks, `B3A` partition locks, FGAP v2 pruning, `<= 10 s` Forgejo push-reconciliation, and `isolatedConfirmationOrigin` (`--cookie-refresh=2m`) block unsafe drifts.
- **Hardware and browser walls:** `Kata` `kata-clh-runtime-rs` on `m7i` isolates developer and `NC-5` pods. `Unkernel` runs 4-CPU Alpine `3.24.4` under `COOP`/`COEP`/`CORP`.
- **Zero-key workbench:** `Connect Portal` (zero-JS, `PKCE` `S256`), `< 200 ms` *(proposal)* PTYs, locked `Wisp` (`nexus-exec`, `9p2000.L`), `13m` `HANDOVER`, and `SPIFFE` sidecars drop keys and `sshd`.
- **Bill-exact budgets:** `CUR 2.0` reconciles to `0.00000001` and drives non-Git `BudgetReconciler` suspension that rational differential tests verify.
