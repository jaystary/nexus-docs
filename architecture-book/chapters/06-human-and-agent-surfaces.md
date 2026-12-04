# Chapter 06: Human and Agent Surfaces: Werkbank, BFF, MCP, Intake, and CLI

> **What This Chapter Covers**
>
> - **Multi-surface UX vision (WIP):** The opening section sets out our work-in-progress multi-surface UX model across `Werkbank`, `MCP`, workspaces, and CLI.
> - **Five domain-neutral surfaces:** Section 06.1 maps `Werkbank`, `BFF`, `MCP`, `intake-broker`, and `nexus` CLI on `kernel-node` with `isolatedConfirmationOrigin: true`.
> - **Neutrality and closed UI:** Section 06.2 details `Rule-1`, six closed UI archetypes (`OD-UX-6`), and human-unit rules (`OD-UX-1..6`).
> - **EN5 pages and `BFF`:** Sections 06.3 and 06.4 cover all 13 EN5 pages, unified `Meine Zeit` (`UX-6`), and stdlib-only Go `apps/bff`.
> - **Agent and CLI boundaries:** Sections 06.5 through 06.7 trace `apps/mcp`, zero-egress `dokument-leser`, non-Stream `intake-broker` (`UX-2b`), and the `PKCE` CLI (`UX-5`).
> - **Nexus Federation Protocol:** Section 06.8 defines four open contracts, `Ricardian Template`s, `Canonical Filing`, and the narrow M365 WIF edge-shim exception.

---

## How We Think About UX: Multi-Surface Model (Work in Progress)

Nexus user experience remains a work in progress. The architecture splits work across four purpose-built surfaces rather than forcing every task into one monolithic app:

- **`Werkbank` (primary human surface):** `Werkbank` (enterprise web app) runs human governance and business tasks. Teams handle decisions, `Hold` (approval pause) reviews, four-eyes sign-off, read models, and cost ledgers there.
- **`MCP` (`apps/mcp`, assistive agent surface):** Agents read scoped state, stage drafts, and prepare starts through `apps/mcp` (`MCP`, agent tool protocol). Agents hand off a `Werkbank` review link for human sign-off and never run autonomous mutations.
- **`Connect Portal`, Browser Desktop, and Terminal Workspaces:** `nexus-workspaces` unifies developer and operator surfaces behind one shared navigation shell.
- **Compiled CLI (`nexus`):** The compiled `nexus` CLI gives operators and automation direct `PKCE`-authenticated (login code proof) access over `apps/mcp`.

Cross-surface navigation, unified shell polish, and `Normen-Linse` workbench UX remain a work in progress across `nexus-enterprise` and `nexus-workspaces`.

---

## 06.1 Surface Map and the Isolated Confirmation Origin

People and AI tools reach Nexus through five domain-neutral surfaces in `nexus-enterprise`. The web layer pairs `Werkbank` with `BFF` (Go web backend). External callers use `MCP`, `intake-broker` (upload broker), and the `nexus` CLI. `kernel-node` (kernel HTTP server) remains the sole authority.

Every surface projects live state, appends zero journal records, keeps zero shadow state, and decides zero rights. Governed `Bestand` (enterprise store) effects run only inside a `Lauf` (capability run) as `act` steps after `POST /v1/begin` or verified `Hold` answers. Only two controlled pre-run writes run outside `kern.journal` (append-only journal): owner-bound `selbst` staging drafts with TTL and create-only intake documents (`If-None-Match: *`).

### Why Confirmations Never Share Origins

Browsers isolate apps by origin (`scheme`, `host`, `port`). Shared origins break approval trust because sibling apps read DOM state and cookies, while chat hosts spoof approvals.

Nexus rejects shared confirmation origins. Contract `W5` (`UX-1a`) in `nexus-workspaces` requires `stream.isolatedConfirmationOrigin: true` whenever a `Stream` (team workspace) combines `stream.mcp`, `stream.applications`, and `stream.usesKernel: true`. The boundary chart fails closed on MCP/app namespace collisions and drops both from intra-Stream policies.

Three locks seal this origin:

- **No terminal co-location:** The `vCluster` (virtual cluster) chart forbids `stream.terminal` on isolated Streams.
- **Channel-bound `OIDC` claims:** `workspace-controller` (Stream host controller) adds `nexus_channel: "first-party"` to `stream-<name>-apps` and `stream-<name>-kernel` strictly when `isolatedConfirmationOrigin: true` holds. `kernel-node` (`edge.rs:51, 56, 108`) enforces `nexus_channel == "first-party"`, omitted or `"first-party"` `client_trust_tier`, and zero RFC 8693 `act` claims on Hold answers and authority writes.
- **Anti-CSRF checks:** `apps/bff` requires `Content-Type: application/json` (`415`) and blocks `Sec-Fetch-Site: same-site`/`cross-site` (`403`) on `POST`/`PUT`. `POST /v1/werkbank/reviews/{reviewId}/confirm` checks exact `Origin` (`-werkbank-origin`) and `X-Nexus-Review-Confirm: 1`.

`nexus_channel: "first-party"` blocks cross-channel token replay, while Hold v3 `WebAuthn` (`#370`, `#193`, `#195`) binds browser origin and human verification cryptographically. `apps/bff/hold_v3.go:54` and `HoldV3WysiwysModal.tsx:81` fetch canonical Hold v3 `delta` blobs directly from `kernel-node` (`WYSIWYS`, exact-view signing). Both enforce `UV=true`, keep defaults neutral with zero pre-selected choice, and require a written reason for reject or rework dispositions (`Fix #1`).

![Human and agent surface trust boundaries across Werkbank, BFF, agentgateway, MCP, intake-broker, and CLI](../assets/fig-07-surfaces-and-mcp-boundary.svg)

*Figure 07: Human and Agent Surface Trust Boundaries (`Werkbank`, `BFF`, `MCP`, `intake-broker`, CLI).*

Figure 07 maps trust boundaries across all five surfaces. Browser sessions pass through per-Stream `Deployment/apps-login` (browser login gateway) to co-located `apps/bff`, while `apps/werkbank/server` serves static assets strictly on pod loopback `127.0.0.1:8082`. `apps/bff` uses `SPIFFE` (workload identity spec) `mTLS` (mutual TLS) to `core.gateway` and `schema-pg-adapter` (Bestand PG18 adapter). External agents and `nexus` CLI enter through `agentgateway` (MCP ingress proxy) into `apps/mcp` or non-Stream `intake-broker` (`C9`), while `RiskClass 2`/`3` starts and Holds open `Werkbank`.

---

## 06.2 `Rule-1` Neutrality, Six Closed Archetypes, and `OD-UX-1..6`

Enterprise models evolve often, while audited UI code must stay compact. Nexus splits domain nouns from surface code with `Rule-1` (UI domain neutrality), six archetypes, and `OD-UX-1..6`.

### `Rule-1`: Zero Hardcoded Domain Nouns

Non-test files in `apps/werkbank/src/`, `apps/mcp/`, `apps/cli/`, and `apps/intake-broker/` hold zero domain nouns. Vitest and `rule1_test.go` extract forbidden capability names, roles, value-stream IDs, and `ex:*` classes from `capabilities/`, `ontologie/referenz.ttl`, and `sichten/uebersicht.yaml`. `apps/cli/rule1_test.go` parses Go AST identifiers, literals, and comments. `apps/werkbank/alias-rule.mjs` fails `pnpm typecheck` if `src/data/` defines custom types instead of aliasing `bff.d.ts` and `kernel.d.ts`. Only two legacy `Lattice` (topology view) Slice B files hold an exemption.

### Six Closed UI Archetypes (`OD-UX-6`)

Free-form agent HTML invites XSS and spoofing. Nexus bans agent-generated UI and `customChild` escapes (`OD-UX-6`). `schemas/version.schema.json` checks closed `spec.ui` manifests (`nexus-ui/v1`) inside `ui://nexus/archetypes/nexus-shell@v1` across six archetypes:

| Archetype (`ui://nexus/archetypes/...`) | Role | Safety Controls |
|---|---|---|
| `nexus-data-table@v1` | Object and norm tables | `aria-sort`, unit sort, `1..=200` select, safe CSV |
| `nexus-editable-grid@v1` | Period grids (`Meine Zeit`) | Single-option auto-fill, paired groups, open days |
| `nexus-typed-form@v1` | Start and draft forms | Recursive render, human-unit prefill, `preparedToken` |
| `nexus-document-dropzone-diff@v1` | File picker and diff | Offline `<= 10 MiB`, `<= 16` files, MIME check |
| `nexus-approval-inbox@v1` | Open `Hold` queue | Read-only; zero approve buttons; `Werkbank` links |
| `nexus-timeline-detail@v1` | Run and norm timelines | Steps, bitemporal replay, `Ausführung ausstehend` |

Unknown archetypes hit `ErrorBoundary`. Floats, open maps, or unsafe integers show `"unbekannt"` and disable send. `Werkbank` and `MCP` Apps share this registry across `Dunkel`, `Leitstand-Grau`, and `Hell` with zero `axe-core` WCAG AA errors.

### Locked Decisions `OD-UX-1..6` and Human Units

- **`OD-UX-1` (Channels):** `Keycloak` (identity server) splits browser (`stream-<name>-kernel`) and MCP/CLI (`stream-<name>-mcp-kernel`) exchange.
- **`OD-UX-2` (Human units, zero jargon):** Screens and text fallbacks show human units (`1.500,00 €`, `4,5 Std.`, `4:30`). Exact `BigInt` math converts `x-unit` (`eur-cents`, `cent`, `minutes`) and hides raw integers. Visible copy omits protocol, CSP, and RFC jargon. A collapsed `Technische Details` drawer holds proof. Prior chat text prefills fields with `Rule-12` `proposalUnverified: true` badges.
- **`OD-UX-3` (Intake):** Document uploads cap at `10 MiB` through `intake-broker`. Sensitive and Art. 9 `besonders` files stay on `Werkbank`.
- **`OD-UX-4` (Clearance):** Public loopback clients (RFC 8252 §8.6) cap at non-personal `normal` (`dataClasses[0]`). Cloud connectors stay off (`hostedModelClearance`).
- **`OD-UX-5` (`reviewId` + Hold v3 `WebAuthn`):** `RiskClass 2`/`3` starts and Holds route through `rev_<token>` (`/werkbank?review=<id>`) into `HoldV3WysiwysModal`. That modal enforces direct-from-kernel `WYSIWYS` verification, `UV=true` `WebAuthn`, neutral defaults, and mandatory reject or rework reasons (`#193`, `#195`).
- **`OD-UX-6` (Closed catalog):** `generator/build/ui_manifest.py` rejects `customChild` and unknown archetypes.

---

## 06.3 EN5 Kernel Pages and Unified `Meine Zeit` (`UX-6`)

`Werkbank` wraps its three-column workspace (`Postfach`, `Fokus`, `Nachweis`) inside the `Management Plane` (control plane) shell (`apps/werkbank/src/app/nav.ts`). It drops the `Cell` (kernel cell) layer, `SpaceAuthorizer`, and Factory-API pages. The `Sidebar` (navigation rail) groups 13 EN5 pages under `Stream`, `Factory` (workspace group), and `/konto`. Pages read live state behind `FORCE RLS` (forced row security) and `OSCAL` (control catalog schema) inputs:

| Group | Page (`/route`) | `BFF` (`/v1/werkbank/...`) | Kernel & Models |
|---|---|---|---|
| `Stream` | `Übersicht` (`/`, `/uebersicht`) | `/uebersicht` | `overview`, `rights`, `views`, `holds`, `mode`, `N21b` |
| `Stream` | `Werkbank` (`/werkbank`) | `vorgaenge`, `stelle`, `beginnen`, `reviews` | `views`, `project`, `records`, `holds`, `fold`, `begin` |
| `Stream` | `Holds` (`/holds`) | `entscheidungen`, `holds/{id}/answer`, `hold-v3/*` | `holds`, `project`, `answer`, `answer-typed`, `hold-v3-*` |
| `Stream` | `Bestand` (`/dinge/:type`) | `/dinge/{type}`, `/{key}` | `N21b` `POST /v1/views` + `FORCE RLS` |
| `Stream` | `Capabilities` (`/capabilities`) | `/freigaben` | `read-model.json`, `gate.json`, `release-history` |
| `Stream` | `Charter` (`/charter`) | `/charter` | `bff/charter.json`, live `POST /v1/stream-open` |
| `Stream` | `Normen-Linse` (`/normen`) | `/modules/normen/*` | `normen-api` (`30` paths), `OSCAL`, `CRIT-07` |
| `Stream` | `Events` (`/events`) | `/ereignisse` | `POST /v1/signals` (`factory\|stream`), SSE stream |
| `Factory` | `Blueprint` (`/blueprint`) | `/freigaben` | Catalogue, topology, rights, classes, digests |
| `Factory` | `Mitglieder & Gruppen` (`/mitglieder`) | `/mitglieder`, `/authority/*`, `/einheiten*` | Live N21 `authority/*` (`16 MiB`), 5-tab UX, `activate` |
| `Factory` | `Lattice` (`/lattice`) | `/lattice` | `views`, `holds`, `mode`, `org/applicability.json`, activity jump |
| `Factory` | `Kosten` (`/kosten`) | `/kosten` | `POST /v1/budgets`, live CUR `kosten-api`, `psp-cost-postings/v1` |
| `Factory` | `Ausfall & Modus` (`/ausfall`) | `/modus` | Direct passthrough of `POST /v1/mode` |

Every page obeys `Werkbank` Rules 3 and 9. On `403` refusals or unbound feeds, pages print `"Nicht belegt"` or `"Teilansicht"` (`≥ N`) and drop hidden Streams, capabilities, and rollups. Run projections serialize empty `wartetAuf: []` arrays explicitly (`#192`) so UI state matches kernel fold outputs cleanly.

### 5-Tab `/mitglieder` Authority UX, `Normen-Linse`, `Lattice`, and `Meine Zeit`

- **5-Tab `/mitglieder` UX (`MitgliederPage.tsx:36, 495–500`, `#194`):** Live N21 authority replaces static `900 KiB` ConfigMap snapshots across five tabs. Tab 1 (`Übersicht & Nachweis`) shows the live directory, and Tab 2 (`Prüfen & Vergleichen`) runs Prove & Compare checks. Tab 3 (`Zusatzrolle & Vertretung`) handles Clean-Manager Mode-2 grants and bounded `Vertretung` with one-click eager revoke. Tab 4 (`Projekt-Einheiten`) spawns dynamic project units with atomic revoke-on-close, and Tab 5 (`Austritt & Schutzbereich`) runs conjunctive offboarding and the `B3A` firewall.
- **`Normen-Linse` (effective norm lens, `/normen`):** `EffectiveNormLensPage.tsx` composes three archetypes inside `nexus-shell@v1` (`evaluationSource === false`). Pane 1 (`timeline-detail`) runs `(valid_date, recorded_epoch)` replay and site transfers (`0 Vertragsumschreibungen`). Pane 2 (`data-table`) shows four-layer `Schicht` (normative layer) rules in human units with safe CSV. Pane 3 (`document-dropzone-diff`) links `(page, bbox)` clauses, 300-DPI PNG SHA-256 hashes, and `OSCAL` parameters. Restricted scopes show a zero-prose `CRIT-07` shield (`conflict_in_restricted_scope`) with zero telemetry.
- **`Lattice` (`/lattice`, Slice B, `#192`):** `Lattice` renders a 2D Canvas graph (`Factory -> Stream -> Capability -> Object`) across `L4`–`L0`. It receives live SSE updates and adds jump-to-activity inspector links (`Inspector.tsx:149`). `apps/bff` checks `org/applicability.json` `RFC 8785` (canonical JSON spec) digests at startup and strips transitive `fleet:personenbezogen` subclasses.
- **Unified `Meine Zeit` (time-tracking app, `UX-6`, `zeit 4.3.0`):** Staff log statutory work time and project hours in one `nexus-editable-grid@v1` table. One `Speichern` click emits `ex:Arbeitszeit` (`S/F/R`, zero `L` manager access under ArbZG) and `ex:Zeiteintrag` (`S/L/F/R`). `zeit 4.3.0` runs `RiskClass 1` `ArbeitszeitErfassen` batches (`1..=200` open days) under `(person, tag)` keys and `uq_arbeitszeit_aktiv_person_tag`. It auto-fills single assignments, edits open past days, and gives quiet `de/arbzg/tagespruefung` hints without journal `reason` breach flags.

### Loopback Server and Single-Hop SSO

`apps/werkbank/server` binds strictly to pod loopback `127.0.0.1:8082` behind co-located `apps/bff` (`main.go:1–2, 29, 73` rejects non-loopback binds). It serves the 14 SPA routes plus `/dinge/<type>` (`Cache-Control: no-store`, `404` elsewhere). `charts/werkbank/` deploys both distroless containers (`UID/GID 65532`, read-only rootfs, `128Mi` `ephemeral-storage`) with zero `oauth2-proxy` and zero `Secret`s. Per-Stream `Deployment/apps-login` (`oauth2-proxy` `v7.15.6`, OIDC login proxy, `--cookie-refresh=2m`) runs `OIDC` (identity protocol) `PKCE` (login code proof) `S256` login and `__Host-ws_app`. `GET /v1/werkbank/sitzung` supplies validated `https://` links (`portalUrl`, `desktopUrl`, `terminalUrl`, `accountUrl`, `logoutUrl`).

---

## 06.4 Thin Stdlib-Only `apps/bff`: Live N21 Proxy and Zero Shadow State

`apps/bff` serves 45 OpenAPI routes at `nexus-enterprise@7f4f8f5` using strictly the Go 1.26 standard library (zero external packages). Those 45 routes add Hold v3 `WebAuthn` (`apps/bff/hold_v3.go`), live N21 authority (`apps/bff/authority.go:625–791`), and SSE endpoints beside core `/v1/werkbank/` routes. `apps/bff/kernel.go:29` raises `maxAuthorityResponseBytes` to `16 MiB` (`16 << 20`), retiring the `900 KiB` static ConfigMap bottleneck while keeping zero shadow state and computing zero rights.

### Token Exchange and `SPIFFE` `mTLS`

`apps/bff` completes four automated hops per authenticated request:

- **Token read:** `apps/bff` extracts `X-Forwarded-Access-Token` and ignores `X-Forwarded-User`, `Groups`, `Email`, and `Authorization`. It refuses missing, duplicate, non-ASCII, or expired tokens (`401`).
- **`SPIFFE` `mTLS` exchange:** `apps/bff` dials `core.gateway` (`identity.tokenProxyPath`) with reloading X.509-SVIDs (`csi.spiffe.io`, `spiffe-helper`). It authenticates `stream-<name>-kernel` (`federated-jwt`) with 600-second `TokenRequest` assertions (`aud: <identity.issuer>`).
- **Claim check:** `apps/bff` verifies `aud == core.kernelAudience`, `sub`, `human: true`, unexpired `exp`, and string-array `roles` (`[]` if absent). It returns `502` on mismatch.
- **Kernel call:** `apps/bff` verifies `-kernel-spiffe-id` and sends Bearer JWT only. Because `apps/bff` omits a client certificate on that call, it prevents `401 caller-both` (`N51a`).

### Generic Discovery, Scaling, and Typed Staging

Legacy stacks relied on static component lists (`komponenten.yaml`). `apps/bff` replaces static lists with generic discovery from `read-model.json` (`<= 512 KiB` SHA-256 shards in `read-model.manifest.json`), `gate.json`, and `bff/*.json`:

- **Unified discovery (`UX-2a`):** `GET /v1/werkbank/discover` (`nexus-discover/v1`) returns `items[]`. `GET /v1/werkbank/uebersicht` builds `wertstroeme[]` and `register[]`. `apps/bff` applies RBAC and `destinationClearance` filters first, then ranks and pages results.
- **Cursors and scaling:** Singleflight coalescing (TTL `0`) and HMAC-SHA-256 cursors key on `(iss, sub, stream, client_id, destinationClearance, authz_rev)`. Replayed cursors return `403 view-cursor`. `apps/bff` chunks `POST /v1/views` to `<= 64` capabilities (`CAPABILITIES_MAX = 64`) and caps concurrency (`16` global, `8` per request).
- **Strict JSON and `branchRiskProof`:** `validateStrictJSON` rejects duplicate keys at any depth (`RFC 8785` §3.1). `inlineRisk1Allowed` holds only for static single-release branches (`writeRiskCeiling <= 1`, zero `use`/`ask`/`agent` steps).
- **Typed staging (`nexus_v2#274`):** Plain Hold answers call `POST /v1/answer`, while Hold v3 answers route through `POST /v1/hold-v3-answer` (`apps/bff/hold_v3.go`). Typed answers and `staging/{ref}` keep personal and Art. 9 data out of journal `reason`. `apps/bff` checks schemas and digests before dialing `schema-pg-adapter` over HTTP/2 `mTLS` with `SPIFFE` identities and `nexus:request-assertion:v1` HMAC headers. `nexus-enterprise` pins `4b87c62d` in `kernel-commit`, while BFF typed-answer wiring (`nexus_v2#274`) remains tracked for unbound `review-*` staging paths.

---

## 06.5 Streamable HTTP `apps/mcp`: 10 Meta-Tools and Embedded Shell

External assistants must never hold cookies or broad write rights. `apps/mcp` (`UX-3`) is a stdlib-only Go Streamable HTTP adapter that calls `apps/bff`. `agentgateway` (`v1.7.0`) fronts `<stream>-mcp.<appDomain>`, serves RFC 9728 discovery (`/.well-known/oauth-protected-resource`), checks private-CA JWKS, and scrubs `/uploads/<redacted>` from logs.

### Wire Profiles and the 10 Core Meta-Tools

- **Profile `2025-11-25` GA:** `apps/mcp` requires principal-bound `Mcp-Session-Id` (`404` foreign session; `202` notifications; `16`/user, `4096` global) and emits `-32042 URLElicitationRequiredError` on `RiskClass 2`/`3` starts.
- **Profile `2026-07-28` Extension:** `apps/mcp` adds stateless `server/discover`, `clientCapabilities`, and SEP-2640 Skills (`skill://<cap>/SKILL.md`, 8 workers, `sha256`, `private`). It serves read-only SEP-2663 Tasks with 1-hour AEAD handles (`tsk_...`, 32-byte `-handle-key-file`) and `io.modelcontextprotocol/files` (`maxInlineBytes: 0`).

Per-capability tools leak domain nouns and bloat prompts. `apps/mcp` exposes strictly 10 domain-neutral meta-tools:

| Group | Meta-Tools | Purpose and Boundary |
|---|---|---|
| Discovery | `get_session_overview`, `discover_capabilities`, `describe_capability` | Roles, mode, items (`limit` `1..100`), schemas, `branchRiskProof` (`nexus:mcp:read`). |
| Read & Queue | `query_objects`, `inspect_run`, `list_my_holds` | Scoped records (`data-table`), `tsk_...` timeline, read-only Holds (`approval-inbox`). |
| Draft & Prepare | `stage_draft`, `prepare_capability_start` | `RiskClass 0` drafts (`nexus:mcp:draft`); emits `preparedToken` (`RiskClass 1`) or `reviewUrl` (`RiskClass 2`/`3`). |
| `RiskClass 1` App Commit | `commit_risk1_start` | `visibility: ["app"]` on approved hosts only; never model-callable. |
| Hold Handoff | `request_hold_review` | Neutral `Werkbank` link; mints `reviewId` only on explicit `option`. |

`apps/mcp` exposes zero Hold-answer routes and zero `RiskClass 2`/`3` commits. `sanitizeForMCP` strips raw `lauf:run/...` chains from all responses.

### Presenter Binding, `DPoP`, PG18 `LOGGED` Nonces, and Standing-Only AI OBO Ceiling

- **JWS and admission:** `apps/mcp` verifies `RS*`, `PS*`, `ES*`, or `EdDSA` signatures (refusing `alg: none`, `HS*`), `iss`, `aud`, `nbf`, `exp`, and `human == true`. It enforces `Origin` lists (`403`), paired `(nexus_channel, client_trust_tier)` claims (refusing `first-party`), exact Stream clients, and bare `applicationRoles`.
- **RFC 8705 `mTLS` and RFC 9449 `DPoP` (`apps/mcp/dpop.go:251`, `#193`):** When a token carries `cnf.x5t#S256`, `apps/mcp` verifies the TLS 1.3 peer cert (`managed-mtls` caps at `vertraulich`). For `DPoP` (sender-constrained token proof, `cnf.jkt`), `verifyDPoPProof` validates `typ=dpop+jwt`, `htu`, `ath`, and single-use `jti` proofs. Art. 9 `besonders` never enters `MCP` or CLI.
- **Shared PG18 `LOGGED` nonce store (`apps/mcp/pg_nonce_store.go:765–787`, `#193`):** `pgNonceStore` stores `mcp_nonce_entries` and `mcp_prep_slots` in crash-durable WAL-`LOGGED` `PG18` tables (never `UNLOGGED`). Multi-replica `DPoP` `jti` proofs and 15-minute AEAD `prep_...` nonces never replay across restarts.
- **Standing-Only AI OBO ceiling (`apps/mcp/standing_policy.go:539, 572`, `#196`):** `apps/mcp` resolves live standing operational roles from N21 `POST /v1/authority/directory` and enforces `EffectiveAgentRights = StandingOperational ∩ JWT`. Delegated `TempMembership` (`Vertretung`), `B3A`, `B3B`, and `B4` roles never authorize AI on-behalf-of (`OBO`) calls.
- **Embedded `nexus-shell@v1.html`:** `pnpm build:mcp-apps` compiles the six archetypes into `apps/mcp/embedded/nexus-shell@v1.html` (`default-src 'none'`, `script-src 'sha256-<hash>'`, `connect-src 'none'`). `pnpm run verify:mcp-apps` checks byte parity and zero `fetch(`/XHR/WebSocket tokens. `apps/mcp` sends `_meta.ui.csp` (`connectDomains: []`, `resourceDomains: []`).

---

## 06.6 Zero-Egress Intake (`UX-2b`) and the `nexus` CLI (`UX-5`)

Binary uploads and CLI scripts risk parser exploits, SSRF leaks, and token theft. Nexus isolates both in stdlib-only Go binaries.

### Non-Stream `intake-broker` and Zero-Egress `dokument-leser` (`UX-2b`)

Unchecked LLM uploaders mix hostile PDFs, egress, and secrets in one pod. Nexus splits intake across two non-Stream services (`C9`, `OD-UX-3`) under explicit size and parser bounds:

| Intake Stage | Actor and Route | Enforced Bounds and Isolation |
|---|---|---|
| 1. Ticket reservation | `intake-broker` (`POST /v1/uploads/tickets`) | JWS (`human == true`, `nexus:upload` or `Werkbank`); `50 MiB`/user, `200 MiB` global (`256Mi` `emptyDir`). |
| 2. Byte stream | `intake-broker` (`POST /uploads/{ticket}`) | One-time ticket (`409` replay); refuses `Cookie`/`Authorization` (`400`); checks MIME, SHA-256, `<= 10 MiB` (`413`); writes `0600` `fsync`. |
| 3. Off-egress parse | `intake-broker` -> `dokument-leser` (`POST /parse`) | HTTP/2 `mTLS` with non-Stream `SPIFFE` identities; refuses `/stream/*`; zero secrets or DNS; caps DOCX (`32 MiB`), PDF (`20` pages), text (`<= 64 KiB`), PNG (`<= 8` pages, `100 dpi`, `<= 5 MiB`). |
| 4. Persist and start | `intake-broker` -> intake store, then `kernel-node` | Create-only `PUT /v1/documents/{documentId}` (`If-None-Match: *`) to `-intake-store-url`, then `POST /v1/begin` to `kernel-node` with Bearer JWT (no client cert) on `dokument-eingang 6.0.0`. |

`intake-broker` checks `-first-party-origin` and `Sec-Fetch-Site` on `POST /v1/uploads/{id}/intake`. `dokument-leser` checks `ConfigMap/push-broker-authz` and blocks XXE and ZIP traversal. `TestZeroEgressImportsAndCalls` checks its Go AST statically with `go/types`. Because `intake-broker` persists the document first and sends only a human Bearer JWT to `POST /v1/begin`, `FORCE RLS` and `Vier-Augen` (four-eyes rule) hold intact. `charts/intake-broker` runs single-replica (`Recreate`) off-Stream.

### The Thin `nexus` CLI (`apps/cli`, `UX-5`)

`apps/cli` calls `apps/mcp` (`POST /mcp` at `2026-07-28`, `POST /v1/cli/risk1/beginnen`) and never dials `apps/bff`:

- **RFC 8252 `PKCE` login:** `nexus login` binds ephemeral `127.0.0.1:<port>/callback` with `PKCE` `S256` and constant-time `state` checks. It rejects unsafe URLs, pins profile origins, and stores tokens in OS keychain (`security -i`, `secret-tool`) or AES-256-GCM (`0700` dir, `0600` `.store.key`).
- **Constrained `RiskClass 1` commits:** `discover`, `describe`, `holds`, and `open` query `POST /mcp` and strip ANSI escapes. `nexus run` commits verified `RiskClass 1` branches through `POST /v1/cli/risk1/beginnen` with `idempotencyKey`/`Idempotency-Key`. `RiskClass 2`/`3` starts and Holds open origin-pinned `Werkbank` (`--non-interactive` fails closed).
- **Bounded ingest and aliases:** `nexus ingest [<file>|-]` hashes `<= 10 MiB` locally before dialing an explicit broker origin with zero cookies or redirects. `nexus aliases` resolves `x-cli-alias` across 8 workers with zero shell evaluation.

---

## 06.7 Invariants, Failure Boundaries, and Cross-Tier Connections

| Boundary | Verified Invariant | Fail-Closed Behavior |
|---|---|---|
| Isolated origin (`W5`) | `isolatedConfirmationOrigin: true` gates `first-party` | Non-first-party `403`; `stream.terminal` fails render |
| `Rule-1` & archetypes | Zero domain nouns; 6 archetypes; zero `customChild` | Vitest/AST fail CI; unknown hits `ErrorBoundary` |
| Strict JSON (`RFC 8785`) | Recursive + Unicode duplicate-key check | Bad JSON fails (`400`) before decode |
| `MCP` presenter & standing OBO | `cnf.x5t#S256`, `DPoP`, PG18 `LOGGED` nonces, `StandingOperational ∩ JWT` | Bad cert/DPoP `401`; delegated `TempMembership` `403`; `run/` stripped |
| Hold v3 `WYSIWYS` & `prep_`/`rev_` | Direct-from-kernel delta, `UV=true`, neutral defaults, mandatory reject reason | Replay `409`; missing reason or `UV=false` fails closed |
| Zero-egress intake (`C9`) | Non-Stream `SPIFFE` `mTLS`; `<= 10 MiB`; zero egress | Refuses `/stream/*`; ambient auth `400`; oversize `413` |
| `Mode C` (AI-free deterministic mode) | Zero AI model calls across all five surfaces | All 13 pages, Holds, and starts keep working |

### Evidence and Open Boundaries

At `nexus-enterprise@7f4f8f5`, CI runs `215` Go tests across 40 `apps/*_test.go` files. Those Go tests verify JWS, RFC 8705, `DPoP`, PG18 `LOGGED` nonces, Hold v3 `WYSIWYS`, live N21 authority, standing OBO, `PKCE`, and `Rule-1`. CI also runs `29` Vitest + `axe-core` files (`233` TS tests), `verify:mcp-apps`, and `Playwright` (`wysiwys.e2e.mjs`, `org-authority.e2e.mjs`). Live `e2e/ux2b_intake_broker_e2e.py` tests `PG18` `FORCE RLS`, and `nexus_iac` runs live `agentgateway` `v1.7.0` tests.

Three open boundaries stay explicit ([Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)):

- **In-Stream reachability:** `vCluster` syncs no in-Stream `NetworkPolicy`, so sibling pods reach `BFF` until `W5` restricts ingress. `Keycloak` and kernel still gate calls.
- **BFF typed-answer wiring (`nexus_v2#274`):** `nexus-enterprise` pins `4b87c62d` in `kernel-commit`, while direct `schema-pg-adapter` staging runs today and unbound `review-*` typed-answer staging paths remain tracked under `nexus_v2#274`.
- **Live AWS E2E probes:** Hold v3 `WebAuthn`, 5-tab `/mitglieder` N21 flows, and `normen-api` pass local container and `Playwright` suites. Live AWS EKS cluster probes remain pending.

### Cross-Tier Repository Connections

- **To `nexus_v2`:** `apps/bff` and `apps/intake-broker` call the 64-route `kernel-node` API (including `/v1/hold-v3-*` and `/v1/authority/*`) and `schema-pg-adapter` over HTTP/2 `mTLS` with `SPIFFE` identities.
- **To `nexus-workspaces`:** `workspace-controller` reconciles `apps-login` (`--cookie-refresh=2m`), `Connect Portal` (workspace portal), `isolatedConfirmationOrigin`, `B3A` partition locks, FGAP v2 pruning, and `Keycloak` clients. `Werkbank` links to `Unkernel` (browser Wasm Linux), `Wisp` (binary WebSocket mux), and `Kata` (micro-VM runtime).
- **To `nexus-normen`:** `Normen-Linse` and `Lattice` project `normen-api` (`30` paths), `Schicht` rules, `OSCAL` 1.2.3, `DSSE` (signing envelope), `CRIT-07`, and `BINDING_V2` `FORCE RLS`.
- **To `nexus_iac`:** Host charts (`0.1.57`) deploy `agentgateway` `v1.7.0`, `Cilium` (eBPF network plugin), `SPIRE` (workload identity server), and `Keycloak` `26.8.2` (with Back-Channel Logout). `Argo CD` (GitOps controller) deploys `charts/werkbank` and `charts/intake-broker` with `Helm` (Kubernetes chart engine).

---

## 06.8 Nexus Federation Protocol for External Systems

Owned services, companion platforms, custom ERP extensions, and partner systems connect directly into Nexus instead of routing through central credential proxies. The standalone developer specification `docs/nexus-federation-protocol.md` details the full wire contracts and status matrix. This section summarizes all four open contracts, separates existing kernel endpoints (`[EXISTS TODAY]`) from target extensions (`[TARGET PATTERN / EXTENSION]`), and bounds the narrow M365 exception.

### Contract 1: Identity and `AuthEpoch` Federation

Federated systems trust Nexus `Keycloak` `OIDC` JWKS and the `SPIRE` trust bundle (`nexus.internal`). Live consumers query `POST /v1/authority/directory` (`kernel-authority-directory/v1`, `authority_api.rs:4, 768`, `lib.rs:179, 2670`) rather than holding stale local role tables (`[EXISTS TODAY]`).

- **Monotonic epoch barrier (`[EXISTS TODAY]`):** Clients send `X-Nexus-Min-Epoch` (`lib.rs:4473`) and compare the JSON `auth_epoch` against the `X-Nexus-Auth-Epoch` header (`lib.rs:4601`). Stale kernel replicas fail closed with `409 epoch-stale` (`authority_api.rs:346–364`), matching the live consumer pattern in `nexus-normen/normen_api/unit_bindings.py:50–52, 1509–1547, 2350`.
- **Dual-ALPN `["h2", "http/1.1"]` transport:** `kernel-node` listens on HTTP/1.1 (`lib.rs:4438–4442`), whereas outbound kernel `Effects` calls pin HTTP/2 `h2` (`adapter.rs:151`). Federated clients calling `kernel-node` advertise `["h2", "http/1.1"]` so one TLS 1.3 client reaches both `kernel-node` directly and HTTP/2 ingress proxies.
- **Epoch push and assertions:** `kernel-node` pushes Store-2 updates to `POST /auth-epoch` (`adapter.rs:1050`) and attaches 30-second HMAC `RequestAssertion` headers (`kernel-keys/src/assertion.rs:20–74`). Go `apps/adapters/internal/protocol/server.go:161–198` marks both checks as a `[TARGET PATTERN / EXTENSION]` gap.

### Contract 2: Signed Single-Use `GateReceipt` on Mutations (`R1`–`R3`)

Target systems refuse `RiskClass 1` through `RiskClass 3` mutations unless a valid `GateReceipt` (signed gate receipt) accompanies the canonical payload. Offline Ed25519 verification finishes in under `1 ms` locally and removes central credential-holding proxies:

- **Existing `/act` wire (`[EXISTS TODAY]`):** `kernel-node` sends `idempotency-key`, `nexus-action`, `nexus-receipt`, `nexus-receipt-key`, and `nexus-receipt-signature` headers (`adapter.rs:782–805`, `ports.rs:150–158`). The Go verifier (`protocol/server.go:206–294`, `ed25519_strict.go:171`) verifies strict RFC 8032 Ed25519 signatures, checks `outcome == "offen"`, matches `data.input == sha256(canonical_input)`, and locks `idempotency-key` single-use. Unkeyed writes without `reconcile: true` escalate to `RiskClass 3` (`kernel-core/src/binding.rs:178–184`).
- **Reusable `Nexus Gate Verifier` (`[TARGET PATTERN / EXTENSION]`):** A lightweight SDK and sidecar accepts either raw `/act` headers or portable Ed25519 `DSSE` v1 envelopes (`kernel-core/src/dsse.rs:16–74`). It tracks live Gate keys, `KRL` cutoffs, `AuthEpoch` watermarks, and transactional single-use consumption inside the target system.

### Contract 3: Action Contracts, Signed Receipts, `Ricardian Template`s, and `Canonical Filing`

Federated systems declare machine-readable boundaries and return signed proofs for independent replay:

- **OpenAPI, `SHACL`, and `SystemBinding` (`[EXISTS TODAY]`):** Systems pin frozen OpenAPI 3.1 SHA-256 digests (`bindungen/zugang-keycloak.yaml`) and closed `SHACL` shapes declaring `riskClass`, `reversibel`, and `fleet:personenbezogen` (`ontologie/aktionen/*.yaml`, `referenz.ttl:49–94`). `kernel-load/src/binding.rs:197–260` rejects unknown keys and bounds `batchMax` to `1..=200`.
- **Signed execution receipts (`[EXISTS TODAY]` core / `[TARGET PATTERN / EXTENSION]` federation):** External systems return Ed25519 `DSSE` receipts (`dsse.rs:16–74`, `_jcs_dsse.py:461, 501`). Those receipts feed `D17` off-host replay (`replay-verifier/src/lib.rs:487`, `auth_epoch.rs:591`) and `OSCAL` 1.2.3 Assessment Results (`provenance/oscal.py:30`, `template_provenance.py:1345`). Ed25519 runs today, whereas ML-DSA-44 remains fail-closed framing only.
- **`Ricardian Template` (versioned legal template, `[TARGET PATTERN / EXTENSION]`):** Capabilities own immutable SemVer templates such as `werkvertrag-de-standard@1.0.0`, `werkvertrag-de-dora@1.0.0`, and `werkvertrag-nachtrag@1.0.0`. Build checks type every placeholder against closed `SHACL` shapes, and Legal ratifies versions through Hold v3 like rule sets. Each signed receipt pins `(canonical_data_digest, template_digest, rendered_pdf_digest)` plus optional `countersigned_pdf_digest` (or `external_pdf_sha256` with attested spans for customer paper). Structured database state stays the single operational truth while legal PDFs reconstruct bit-exactly across 6-to-10-year HGB and GoBD retention.
- **`Canonical Filing` (deterministic path filing, `[TARGET PATTERN / EXTENSION]`):** Capabilities and ontologies compute every storage path deterministically without human folder naming or PII, such as `/{factory}/{stream}/vertraege/{kunde_id}/{vertrag_id}/rev-{nnnn}/{artifact_kind}_{template_id}_{short_digest}.pdf`. Paired metadata (`entity_iri`, `revision`, `canonical_data_digest`, `template_digest`, `sha256`, `retention_until`) and one typed `/_eingang/` dropzone give `O(1)` structural lookup without fuzzy search or RAG. That layout detects manual moves immediately and grows cleanly as teams add capabilities.

### Contract 4: Delegated Approvals, `nexus-modules/v1`, and Decision Intelligence

External systems never duplicate approval walls or run unconstrained models on high-risk writes:

- **Werkbank Hold v3 delegation (`[EXISTS TODAY]`):** Four-eyes approvals route to `POST /v1/hold-v3-{open,inspect,challenge,answer}` (`hold.rs:277–556`, `apps/bff/hold_v3.go:43–58, 387–595`). The kernel enforces `nexus_channel == "first-party"`, `WYSIWYS` `delta_digest`, `UV=true`, mandatory rejection reasons, and `crossOrigin != true` (`kernel-core/src/hold.rs:786, 854`, `webauthn.rs:107–118, 296`).
- **Optional views (`nexus-modules/v1`, `[EXISTS TODAY]`):** `apps/bff/modules.go:27, 619–688` mounts external apps in two disjoint modes. Mode `kind: "external"` forbids an `upstream` proxy (`apps/bff/modules.go:628–630`) and suits read-only inspection plus deep-links into `Werkbank` without cross-origin `WebAuthn`. Mode `kind: "route"` proxies `/v1/werkbank/modules/<id>` over `SPIFFE` `mTLS` on the first-party origin for native Hold v3 signing.
- **Decision Intelligence (`typesafe/v1`, `[EXISTS TODAY]` port / `[TARGET PATTERN / EXTENSION]` companion):** Recurring decisions connect to standalone `nexus-decision-intelligence` over `Estimate` (`case.rs:27–55`, `ports.rs:466–499`) in integer basis points (`0..=10_000`). `kernel-load/src/decision.rs:319–321, 342` rejects `person == true` and caps model outcomes strictly at `max_risk_class <= 1`.

### Narrow M365 Graph WIF Edge-Shim Exception (`[TARGET PATTERN / EXTENSION]`)

Owned, co-designed, and partner systems federate directly through Contracts 1–4. Only immovable hyperscaler SaaS such as Microsoft 365 uses one thin RFC 7523 `RS256` `OIDC` WIF edge-shim translating Nexus Protocol to Microsoft Graph:

| Boundary | Enforced Control in the M365 Edge-Shim |
|---|---|
| **Zero Azure cloud infra** | Uses base M365 Entra ID App Registrations + RFC 7523 `jwt-bearer` FICs (`aud: api://AzureADTokenExchange`, proven in `keycloak/client.go:32, 189–249`) with zero Azure VMs, subscriptions, or stored secrets. |
| **Split Reader / Writer zones** | Separates `cgw-m365-reader` and `cgw-m365-writer` `SPIFFE` subjects; `cgw-m365-writer` checks live Gate keys, `AuthEpoch`, payload SHA-256, and single-use WAL before every Graph write. |
| **SharePoint (`Sites.Selected`)** | Bans `Sites.*.All` and `Files.*.All`; reconciles `quickXorHash` + `size` + `itemId` and writes Ricardian PDFs to `Canonical Filing` paths while humans drop external drafts into `/_eingang/`. |
| **Exchange (RBAC ONLY)** | Bans all Entra `Mail.*` grants; scopes dedicated shared mailboxes with Exchange RBAC, `Prefer: IdType="ImmutableId"`, and WAL-backed send reconciliation. |
| **`B3A` statutory exclusion** | Drops `betriebsrat`, `sbv`, and `jav` content before `POST /v1/inbound` (`keycloak/authority.go:23–63`) so zero `B3A` content enters `kern.journal`. |

---

## Key Takeaways

- **Isolated confirmation origins and Hold v3 `WebAuthn`:** `isolatedConfirmationOrigin: true`, `nexus_channel == "first-party"`, direct-from-kernel `WYSIWYS`, `UV=true`, neutral defaults, and mandatory reject reasons seal approvals.
- **Domain-neutral surfaces:** `Rule-1` guards, six archetypes (`OD-UX-6`), and human-unit `BigInt` math (`OD-UX-1..6`) stop injection and jargon.
- **Live 5-tab `/mitglieder` and 13 EN5 pages:** Loopback `Werkbank` (`127.0.0.1:8082`) and 45-route `apps/bff` (`16 MiB` proxy) drive Prove & Compare, grants, `Vertretung`, and project units. They also project `Normen-Linse`, `Lattice`, and `Meine Zeit`.
- **Constrained agents and CLIs:** `apps/mcp` (`2025-11-25`/`2026-07-28`) and `apps/cli` enforce 10 meta-tools, RFC 8705/`DPoP` binding, PG18 `LOGGED` nonces, `StandingOperational ∩ JWT` OBO ceilings, and `RiskClass 1` commits.
- **Off-Stream upload isolation:** `intake-broker` and zero-egress `dokument-leser` (`C9`, `UX-2b`) enforce `<= 10 MiB` tickets, refuse `/stream/*`, and persist files before `POST /v1/begin`. See [Appendix B.7](appendix-b-reference-matrix.md#b7-auditor-ready-berechtigungskonzept-and-verfahrensdokumentation-summary) for the auditor-ready `Berechtigungskonzept`.
- **Protocol-first external federation:** External systems connect through four open contracts: `AuthEpoch`, offline `< 1 ms` `GateReceipt`, OpenAPI/`SHACL`/`Ricardian Template`s/`Canonical Filing`, and Hold v3/`nexus-modules/v1`/`typesafe/v1`. Only immovable SaaS uses the zero-Azure M365 WIF edge-shim.
