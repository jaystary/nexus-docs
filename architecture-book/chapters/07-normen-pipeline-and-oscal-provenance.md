# Chapter 07: From Law to Signed Rule: The nexus-normen Pipeline

> **What This Chapter Covers**
>
> - **Offline pipeline scope:** Sections 07.1 and 07.2 explain why naive RAG and unchecked LLMs fail, and separate Store 1, Store 2, and Store 3.
> - **Stage 1 extraction:** Section 07.3 details `normativ-leser` `seccomp-bpf`, `normative-ast/v1`, `HIGH-16`–`HIGH-19`, `template_matcher`, and `deviation_gate`.
> - **Stage 2 provenance:** Section 07.4 covers vertical and horizontal `OSCAL` 1.2.3, Ed25519 `DSSE`, `RFC 9943` `SCITT`, and Art. 17 keystores.
> - **Stage 3 verification:** Section 07.5 traces Tarjan SCC closure, `T1`–`T4` sweeps, `Z3`/`cvc5` `Pflichten`, `QF_LIA` cohorts, and fleet impact.
> - **Boundaries and handoffs:** Section 07.6 summarizes verified invariants, open limits, and handoffs to `rule_store`, `Regelwerk-Pflege`, `nexus_v2`, and `nexus-enterprise`.

---

## 07.1 Why Naive RAG and LLM-Only Legal Processing Fail

Regulated enterprises obey stacked rules that change on separate calendars. Federal statutes (`gesetz`) constrain collective agreements (`tarif`), works agreements (`betrieb`), and contracts (`vertrag`). One statutory wage bump impacts hundreds of overlays and 100,000 contracts overnight.

Five weak patterns break under this hierarchy:

- **Naive RAG:** Flat vector indexes erase `Schicht` (normative layer) precedence and leak confidential tariffs, site rules, and contracts across roles.
- **Unchecked LLMs:** Probabilistic text cannot decide zero gaps or 64-bit safety. One hidden PDF injection or umlaut edit (`wurde` to `würde`) flips liability.
- **Unsealed views:** Standard views trust spoofable session settings, and row-filtered rule views drop confidential floors for lower-clearance callers.
- **Shared origins:** One pipeline that drafts, signs, and merges rules breaks duty separation, while shared origins expose approvals to scripts.
- **Mock-only tests:** In-memory doubles miss PDF bugs, `seccomp-bpf` escapes, PostgreSQL 18 (`PG18`) `NULL` (3VL) leaks, and solver timeouts.

`nexus-normen` solves these failures with a five-stage pipeline whose extraction, provenance, and offline compilation stages (Stages 1–3) execute with zero outbound sockets. Stages 1–3 turn raw documents into signed, solver-decided `Regelwerk` (normative rule set) artifacts. Stage 4 (`normen-ingest`) then opens one permitted TLS 1.3 `verify-full` link to `PG18`.

![Five-stage nexus-normen pipeline, zero-egress boundary, and fleet impact](../assets/fig-08-normen-five-stage-pipeline.svg)

*Figure 08: Five-Stage `nexus-normen` Pipeline, Zero-Egress Boundary, and Fleet Impact.*

Figure 08 traces all five stages from intake to release. Stage 1 parses files under `seccomp-bpf` (Linux syscall filter) confinement with `HIGH-16`–`HIGH-19` and template gates. Stage 2 binds dual-axis `OSCAL` (control catalog schema) 1.2.3, Ed25519 `DSSE` (signing envelope), `SCITT` (transparency receipt spec) receipts, and Art. 17 keys. Stage 3 checks closures, temporal grids, `Pflichten` (release verifier), cohorts, and fleet impact. Stage 4 writes `PG18` over TLS 1.3, and Stage 5 runs bound `Regelwerk-Pflege` governance (`normen-api`, `normen-intake`, `normen-seed`).

Stages 1 through 3 run offline for three reasons. Tariffs, drafts, and contracts hold `vertraulich` or Art. 9 `besonders` data forbidding external APIs. Zero egress blocks remote XML entities, schema fetches, and PDF exfiltration. Offline compilation guarantees byte-identical replay in `Mode C` (AI-free deterministic mode).

---

## 07.2 Core Data, State, and Trust Models

`nexus-normen` separates search storage, runtime evaluation, and operational contracts across three store roles (`Store 1`–`Store 3`) using `OD-NS-09` terms (`Principal`, `GovernedSubject`, `OrgUnit`, `DataClass`, `RiskClass`).

| Store Role | Physical Store or Runtime | Trust Boundary |
|---|---|---|
| `Store 1` (normative graph) | 8 normative tables inside `PG18` `rule_store` DB (`6` in `ddl.py`, `2` in `template_ddl.py`) | Search and impact only; enforces `CHECK ("evaluation_source" = false)` plus `FORCE RLS` (forced row security). |
| `Store 2` (compiled runtime) | Signed `Regelwerk` bundles (`kernel-node`) | Full signed closures in `kernel-core`; zero RLS views. |
| `Store 3` (customer contracts) | 10 `vertrag.*` tables hosted in the `rule_store` DB (plus `enterprise` DB) | Bitemporal stamps under `BINDING_V2` (transaction binding seal) `FORCE RLS`. |

Eleven closed Draft 2020-12 JSON Schemas in `schemas/` lock stage handoffs (`additionalProperties: false`, zero external `$ref`). Stage 1–2 schemas lock `normative-ast/v1`, `nexus-template-delta/v1` (21 hold codes), `nexus-oscal-leaf-bundle/v1`, `oscal-rebase-pins/v1`, `decision-lineage-proof/v1`, and `normen-api.openapi.yaml` (`30` paths). Stage 3 schemas lock `rule-set`, `scope-spec`, `capability-closure`, `proof-cache-entry`, and `nexus-envelope-proof/v1`. Compiled values use exact integers within `±2^53` in canonical `RFC 8785` (`JCS`, canonical JSON) with zero floats.

### `Hybrid Binding` for Day-0 Pinning and Zero-Churn Updates

Manual pinning leaves stale rules after amendments. Pure dynamic matching overwrites grandfathered (`Besitzstand`, grandfather rule) contracts. `Hybrid Binding` (combined binding) unites both:

- **Intensional floor:** `normen-ingest` stores `site_einheit` and `employee_category` in bitemporal `vertrag.entity_intensional_attrs`. Site transfers append two date-split rows without contract rewrites.
- **Extensional branch:** `normen-ingest` appends template IDs, integer slots, and one mode (`dynamisch-major`, `dynamisch-track`, or `statisch-pin` `versionFeld`) to `vertrag.template_instances`.

On new epochs, `cohort_publisher` appends about 12 to 200 rows to `vertrag.effective_cohort_map`. Unaffected cohorts reuse their `active_envelope_proof_digest` and `envelope_membership` rows with zero contract churn.

---

## 07.3 Stage 1: Zero-Egress Extraction, Guards, and `deviation_gate`

Stage 1 turns untrusted files into `normative-ast/v1` trees or `nexus-template-delta/v1` records offline.

### Rust `normativ-leser` `seccomp-bpf` and Python Parity

Rust `normativ-leser` (zero-egress extractor in `crates/normativ-leser/`) builds on Rust `1.99.1` with `unsafe_code = "forbid"` and `overflow-checks = true`. Its `Cargo.toml` bans all network, HTTP, TLS, and socket crates (`Parity Check D4`). On Linux, `install_zero_egress_seccomp()` confines all threads before reads (off Linux, `seccomp.rs:226–229` returns `UnsupportedPlatform` fail-closed):

- **Descriptor audit:** `normativ-leser` checks `/proc/self/fd` and rejects inherited socket or `io_uring` descriptors at or above `3`.
- **x32 kill:** The filter kills any `x86_64` x32 ABI syscall (`nr >= 0x4000_0000`) immediately with `SIGSYS`.
- **Syscall blocklist:** The filter kills the process (`SECCOMP_RET_KILL_PROCESS`) on 33 syscalls across `x86_64` and `aarch64` (`socket`, `connect`, `ptrace`, `mount`, `request_key`, `bpf`, `io_uring_*`).

Python `extract/` matches this boundary through OS confinement and PEP 578 hooks. Entry point `python3 -m extract` installs PEP 578 `install_zero_egress_audit_hook()` unconditionally before importing `extract.router`. That hook blocks `socket.*`, `urllib.Request`, `os.system`, `os.exec`, `ctypes.*`, and any `subprocess.Popen` outside pinned `Poppler` (PDF extractor) binaries, while `TestZeroEgressImportsAndCalls` adds a static AST lint (`SPEC.md:78`). `Parity Check D1` tests byte-exact `JCS` parity across all 52 corpus files in six categories.

### `Parser Level 0`–`2`, Offline OCR, and `normative-ast/v1`

`Parser Level 0` handles LegalDocML.de (`<= 64 KiB` `<akn:mod>` chunks), `gesetze-im-internet` XML, Formex 4, EU eForms, and BSI `OSCAL`. It also parses CSV, Markdown, YAML, JSONL, OOXML, and `Poppler` (`pdftotext -bbox-layout`, `pdfinfo`, `pdftoppm`). Expat bans DTDs (depth `<= 64`, `<= 250,000` elements). ZIP caps `100x`/`32 MiB`, and opens use `O_NOFOLLOW | O_NONBLOCK`.

For scans, `Parser Level 1` and `Level 2` run offline OCI-baked models with SHA-256 checks (`OD-NG-10`): `Docling` (MIT), `TableFormerV2`, `PP-OCRv5 ONNX`, `PP-StructureV3`, and human-held `olmOCR-2`. `OD-NG-10` bans `TableFormer v1.x`, Marker/Surya, and MinerU. Every level emits `normative-ast/v1` with `sourceSha256`, `zeroEgress: true`, `versionDag[]`, and four `securitySignals` booleans (`hiddenTextStripped`, `art9Quarantined`, `piiRedacted`, `humanHoldRequired`).

### Red-Team Guards: `HIGH-16`, `HIGH-17`, `HIGH-18`, and `HIGH-19`

- **Hidden-text quarantine (`HIGH-16`):** A single-pass `xref`-verified PDF parser decodes `#xx` escapes and tracks graphics state across streams. It detects `Tr 3`/`Tr 7`, white-on-white, off-MediaBox text, hidden OCGs, `/ActualText`, micro-fonts, `0 Tz`, paint-over, `/ObjStm`, `/Encrypt`, `/XRef`, `/Annots`, Type3 fonts, and `/ToUnicode` remaps. Any hit quarantines page `p`, clears `textClean` and `numericParams`, forces a `Triage Band C` `Hold` (approval pause), and attaches a 150-DPI image.
- **Superscript and 300-DPI check (`HIGH-17`):** Parsers isolate XML, DOCX, Unicode, and PDF superscripts so `200¹` never reads as `2001`. They preserve `"0.125"` decimals and scale German thousands (`"3 412,50"` to `341250`). Visual cells require `dualChecked: true` and verified PNG (`\x89PNG\r\n\x1a\n`) `cropSha256` at `cropDpi >= 300`, else `normalizedInt` clears.
- **Art. 9 and PII quarantine (`HIGH-18`):** `extract/router.py` runs NFKC, invisible stripping, and homoglyph folding unconditionally. Union-membership claims (`Mitglied der IG Metall`, `ver.di`) trigger quarantine while tariff names (`EVG-TV`) keep context. Art. 9 exemption requires a signed statutory SHA-256 allowlist. PII (Mod-97 IBANs, Steuer-ID, SV-Nr, DOB, names) takes zero exemptions, redacts every field, recomputes `textSha256`, and blocks Invariant-2 ranking and salary keys.
- **Canonical AST diff (`HIGH-19`):** `extract/diff.py` freezes untouched clauses for Obligation 10 by canonical semantic SHA-256 hash, never raw `*` change bars.

### Three-Band `template_matcher` and Boilerplate `deviation_gate`

`extract/template_matcher.py` (template verifier, `OD-NG-11`) rejects PDF producer metadata and admits only `OSCAL` 1.2.3 `Catalog` templates signed with hardware `DSSE` under `KIND_TEMPLATE_REGISTRATION`. Registration checks `>= 2` hardware teams, three-way `SoD` (separation of duties), signed `KRL` (key revocation list) files, and an HMAC-sealed `RegisteredTemplate`. It snapshots bytes into a private `0700`/`0600` file, rejects trailing bytes after `%%EOF`, and checks `Poppler`'s 1,024-byte `startxref` window:

| Band | Cryptographic and Forensic Proof | Escalation |
|---|---|---|
| **`Template Band A`** | Exact `H0`, OR Rev-1 `H0` + CMS `DocMDP P=2` + pinned `/Sig` widgets + allowlist + font pin. | Failed issued PDFs jump to **`Band C`** (zero `Band B` fallback). |
| **`Template Band B`** | Born-digital PDF passing `HIGH-16` + font, glyph, and `/ToUnicode` CMap pin + 300-DPI slot/token crops. | Any CMap, glyph, crop, or forensic hit jumps to **`Band C`**. |
| **`Template Band C`** | Scanned (`< 32` chars/page or `> 0.02` garbled), failed `Band A`, unpinned font, or forensic hit. | Always stops in `Triage Band C` `Hold` (`batchEligible = false`). |

`extract/deviation_gate.py` (contract delta gate, `OD-NG-12`) verifies HMAC seals and diffs 100% of prose outside `{{ insert: param, id }}` slots. It bans all umlaut auto-reconciliation (`ä↔a`, `ö↔o`, `ü↔u`) and Statutory-Group-1 tokens (`würde`, `könnte`, `müsste`, `sollte`, `hätte`). Any edit from `wurde` to `würde` triggers `BOILERPLATE_TEXT_EDIT` and `batchEligible = false`. Narrow OCR fixes (`l↔I`, `rn↔m`, `cl↔d`, `fi↔ﬁ`, `fl↔ﬂ`) touch only non-critical tokens at `ocrConfidenceBps >= 9000` and `nccBps >= 9200`.

The gate checks `JCS`-HMAC footers (`Ref: <short_id> · <12-char base32>`), margin ink (`> 40 bps`), handwriting, strikethrough, and homoglyphs. Pure-ASCII codecs (`de-eur-to-cents-v1`, `de-hours-to-minutes-v1`) parse slots. Statutory checks verify `§ 14 Abs. 4 TzBfG`, `§ 623 BGB`, `§ 2a SchwarzArbG`, and `§ 105 GewO`. For unregistered fleets, `template_discovery.py` runs single-scope `k=5` MinHash (`128` perms, `LSH 16x8`, Jaccard `>= 8500` bps) and stamps `TEMPLATE_UNVERIFIED`.

---

## 07.4 Stage 2: Dual-Axis `OSCAL` 1.2.3 Provenance, `DSSE`, `SCITT`, and Art. 17 Keystore

Stage 2 anchors clauses, template deltas, and decisions to `OSCAL` 1.2.3 provenance and offline cryptography.

### Vertical Sparse Profiling and Horizontal Template-Delta Deduplication

Norm estates repeat clauses along two axes, and `nexus-normen` solves both natively on `OSCAL` 1.2.3:

- **Vertical axis (time, regions, sites):** `provenance/oscal.py` and `oscal_profile_resolver.py` (`OD-NG-16`) resolve multi-catalog `OSCAL` `1.1.3`/`1.2.3` profile chains into `1.2.3` catalogs. They reject MD5/SHA-1 anchors, `merge.combine` collisions, and `PROFILE-ENVELOPE-TAMPER`. Unchanged clauses keep digests in `rule_store_t6.oscal_clause_nodes`, so amendments share 94% to 99% of blocks alongside `DSSE`-bound `oscal-rebase-pins/v1` sidecars.
- **Horizontal axis (contract fleets):** `provenance/template_provenance.py` (`OD-NG-11`) stores one `Catalog`, overlay, `SSP` stub, and `Assessment Plan` per template. Contracts store integer slot deltas and patches in `vertrag.template_instances`. Bijective `to_oscal_leaf_bundle` and `from_oscal_leaf_bundle` satisfy `to(from(b)) == b` for `nexus-oscal-leaf-bundle/v1` with immutable `uuid5(NEXUS_OSCAL_NS_UUID, adjudicated_content_sha256)` anchors.

Every `OSCAL` release pins digests for `regelwerk`, `profil`, and `kataloge[]`, verifies `(page, bbox)` PNG anchors, and forbids `"abgeleitet"` on `geprueft: true` sets.

### Offline Ed25519 `DSSE`, `KRL`, and IETF `SCITT` (`RFC 9943`)

`provenance/keys.py` and `dsse.py` unify signing across `provenance/`, `graph_store/`, and `compiler/` on constant-time `cryptography` Ed25519 and one predicate registry. Verification checks `DSSEv1` PAE, strict base64, and cofactorless RFC 8032 §5.1.7 rules rejecting 8 torsion points and `S >= L`. Production mode bans `-test-`, `synthetic`, and RFC 8032 keys (`CRIT-15`) and checks lifetimes against `Kind::Epoch` + `Kind::Witness` brackets (`<= 24h`). `key-authority` delegations clamp lifetimes, and signed `revoked_after` `KRL` files enforce monotonic anti-rollback (`CRIT-10`).

`provenance/lineage_verifier.py` (`OD-NS-05`) verifies `DecisionLineageProof/v1` (`RFC 9943` `SCITT` and `RFC 9942` COSE Receipt) offline under PEP 578 through six checks:

- **Merkle inclusion:** `lineage_verifier.py` checks `RFC 6962` inclusion (`0x00` leaf, `0x01` inner node) for `GovernanceStateRoot`.
- **Three-line checkpoint:** `lineage_verifier.py` parses the three-line `C2SP` (checkpoint format) note and rejects line 4 (`C2SP_EXTENSION_LINE_FORBIDDEN`).
- **Admission bracket:** `lineage_verifier.py` verifies cosignature-bracketed admission time (`t_low <= t_admit <= t_high`), within `300 s` intraday and `86,400 s` daily.
- **Lower consistency:** `lineage_verifier.py` checks `lowerConsistencyPath` between prior and receipt checkpoints and matches `prevCosignedNoteSha256`.
- **Renewal and `KRL`:** `lineage_verifier.py` checks backward `RFC 6962` consistency from a fresh `RenewalHeadAnchor` and signed HMAC-sealed `KeyRevocationList`.
- **Witness keys:** `lineage_verifier.py` verifies disjoint Ed25519 witness keys and supports pluggable `ML-DSA-44` (`FIPS 204`, 1,312-byte PK, 2,420-byte sig) framing.

### GDPR Art. 17 Per-Subject Deletable Keystore and `WORM` Guard

`S3 WORM` (immutable storage) logs break Art. 17 erasure if they hold cleartext or shared keys. `provenance/subject_keystore.py` (`OD-NS-05`) gives each `GovernedSubject` a 256-bit CSPRNG `DEK` (data encryption key). A compartment `KEK` (key encryption key, `AES-256-GCM` or `ChaCha20-Poly1305`) wraps that key with compartment `AAD` (authenticated metadata). `PG18` stores `DEK` rows in `vertrag.subject_key_vault` under `FORCE RLS` and `einheit_ceiling_permitted`. Art. 17 erasure deletes Subject A's `DEK` and shreds only Subject A's ciphertext while other subjects stay readable. WAL and backup copies of an erased key can persist for the recorded window of 30 to 90 days (`subject_keystore.py:15–16, 63–64`). `assert_worm_leaf_dpia_compliant` enforces `WORM_PER_PERSON_COMMITMENT_BLOCKED` pre-DPIA and bans PII and Art. 9 terms unconditionally.

---

## 07.5 Stage 3: Formal Compiler, `Pflichten`, Cohort Envelopes, and Fleet Impact

Stage 3 checks closures, temporal continuity, cross-layer soundness, and fleet impact and decides release obligations before human sign-off.

### $O(V+E)$ Minimal Closure, Tarjan SCC, and `T1`–`T4` Temporal Sweep

`compiler/closure.py` builds a typed multidigraph $G$ over capabilities, tables, and rule sets (`evaluationSource: false`). Worklist search expands pinned `(table_fqn, major)` tracks across horizon $H$, widens cross-date producer horizons, and follows `regel:` (`E_dep`) and `nutzt` (`E_use`) edges. Kahn topological sort checks acyclicity while iterative Tarjan Strongly Connected Component (SCC) search emits cycle witnesses. Same-table higher-layer reads pass per `Schichten.lean`. Cross-table loops and `CYCLE-CAPABILITY-USE` fail closed. Along topological order, 256-bit role bitmasks check transitive Question-9 monotonicity under `15 ms` on 10,000 synthetic tables.

`compiler/temporal.py` partitions each widened horizon at `gueltigAb` and parameter `von` dates into half-open regimes $I_j = [d_j, d_{j+1})$:

- **`T1` and `T2`:** `temporal.py` confirms zero `NoVersion` holes across required `(layer, variant)` tracks and continuous parameter values at every `d_j`.
- **`T3`:** `temporal.py` checks `Post(P) <= Pre(C)` on diagonals, cross-products `(P(I_j), C(I_k))` for distinct date fields, and retained `versionFeld` versions. Cross-date pruning accepts only HMAC-attested solver-decided `DateOrdering` (`TEMPORAL-UNPROVEN-DATE-ORDERING`).
- **`T4`:** `temporal.py` checks `±1`-day pairs when producer and consumer `date-time` inputs span distinct IANA zones.

### Dual-Solver `Pflichten`, `CEGAR`, Proof Cache, and Ambiguity Defense

`compiler/smt_runner.py` invokes pinned `linux/x86_64` `nexus_v2@79cb9253` `decl` and `pflichten` binaries with `Z3` (`5.4.1`, `rlimit = 100,000,000`) and `cvc5` (`1.4.2`, `--rlimit-per = 2,000,000`, `120 s`). This snapshot creates open skew against `nexus_v2@0e625a6` ([Appendix B.5](appendix-b-reference-matrix.md#b5-pinned-toolchain-solver-container-and-commit-pin-ledger), [Appendix B.6](appendix-b-reference-matrix.md#b6-explicit-unverified-open-and-parked-boundaries)). Releases require `evidenz.pflichten.offen == 0` with zero waivers (`O9`) across twelve `SMT` (constraint solver) obligations (`PF-01`–`PF-12`) plus static `PF-S9` (`nutzung`, Chapter 04 §04.3):

| Polarity | `erfuellt` | `verletzt` | `offen` (Fail-Closed Block) |
|---|---|---|---|
| **Safety** (`PF-01`, `PF-03`–`PF-06`, `PF-08`–`PF-12`) | Both `unsat` | Both `sat` + witness | Disagreement, `unknown`, timeout, or unconfirmed `sat` |
| **Witness** (`PF-02` `tote-regel`, `PF-07` `entscheidungs-abdeckung`) | Both `sat` + witness | Both `unsat` | Disagreement, `unknown`, timeout, or unconfirmed `sat` |

Dual-solver `both_sat` non-vacuity checks precede every `unsat` acceptance. Coupled pipelines escalate through three-step `CEGAR` (counterexample loop: box/enum to `RelPost_P` to coupled diamond `k <= 4`, `<= 150` rules). `compiler/proof_cache.py` (`OD-NG-06`) caches proof-cache Levels 1–3 by `RFC 8785` SHA-256 digests bound to `solverEnvSha256` and `revocationEpoch`, while `envelope_prover.py` adds Level 4 (`nexus-envelope-proof/v1`). Authoritative hits require 2-of-2 Ed25519 `DSSE` signatures from distinct CI runners, teams, and accounts. Misses spawn fresh solvers.

`compiler/disagreement_probe.py` blocks LLM hallucination across two decompositions (`MAX_CLASSES = 5`; `OVERFLOW_REDRAFT` at `>= 6`) with clean-stack `greedy_prime_implicant_drop` scenario cards. Before `CEL` (rule expression language) diffs unlock, `compiler/vignettes.py` splits blind vignettes into 2/3 calibration and 1/3 nonce-sealed 1-shot holdout in an HMAC `HoldoutStateStore` (`regelwerk_pflege.py:1359–1368`). Any holdout mismatch terminates auto-synthesis permanently for that scope, adds a second Hold 3 signer, and routes drafting to `menschlicher-entwurf-hold` (`regelwerk_pflege.py:1342`).

### Parametric Cohort Envelopes, 7-Class Rebase, and Reverse Fleet Impact

Per-contract `SMT` fails at 10,000 contracts. `compiler/envelope_prover.py` (`OD-NG-14`) collapses fleets into about 12 to 200 cohorts. Per affected cohort, it decides one pure `QF_LIA` (linear integer logic; `nonConstantMultiplicationCount == 0`) positive `Kind::Gap` + `Kind::Dead` harness on unmodified `decl` + `pflichten`. Two-stage translation validation (TV-1 constancy, TV-2 equivalence) checks parity, verifies `Relax_F(E_high)` monotonicity, and seals `nexus-envelope-proof/v1` under 2-of-2 CI `DSSE` envelopes.

`compiler/rebase_conflicts.py` (`OD-NG-16`) checks chained `OSCAL` profiles against `oscal-rebase-pins/v1` across seven classes: `CLEAN_INHERITANCE`, `SHADOWED_BY_OVERRIDE`, `BROKEN_TARGET_ID`, `BASE_PROSE_OR_SIBLING_DRIFT`, `NEW_UPSTREAM_CONTROL_UNSELECTED`, `SPLIT_OR_REANCHORED_TARGET`, and `SEMANTIC_MONOTONICITY_CONFLICT`. It blocks erratum withdrawal of active `statisch-pin` versions (`BAG 10 AZR 162/24`) and flags site overlaps as `BV_OVERLAP_CONFLICT`.

When any cohort returns `verletzt` or `offen`, Stage 3 (`compiler/fleet_impact.py`) compiles a closed AST offline into one 4-branch `PG18` CTE query. Stage 4 (`normen-ingest` as read-only `gate_batch_prover`, `rolbypassrls IS FALSE`) then runs all four `UNION ALL` branches over TLS 1.3 on one snapshot:

- **Branch 1:** Branch 1 selects `batch_eligible IS NOT TRUE` deviated rows touching the changed track.
- **Branch 2:** Branch 2 selects clean rows lacking `envelope_membership` or holding `NULL` in any `E_c_safe` column.
- **Branch 3:** Branch 3 selects clean rows in failed, `offen`, or unverified cohorts where `(E_c_safe) IS NOT TRUE`.
- **Branch 4:** Branch 4 selects rows lacking full `entity_intensional_attrs` (`range_agg`) or `effective_cohort_map` coverage.

Inside that snapshot, `siegel_meta_t6.stamp_or_track_has_hidden_active_rows_v1` sets `restricted_scope_impacted = true` if `FORCE RLS` hides any match and leaks zero counts. The differential oracle checks `compiler._cel.evaluate_rule_sets` at every breakpoint and tests `sql_impact_set >= kernel_violator_set` (`0` false negatives). Zero-SMT `actor_envelope.py` (`A-OB2`/`A-OB4`) and `horizon_scan.py` (`T-30`/`T-7`/`T-0`, Chapter 08) complete offline Stage 3 compilation.

---

## 07.6 Verified Invariants, Failure Boundaries, and Cross-Tier Connections

Every `nexus-normen` gate fails closed with explicit codes.

| Boundary | Enforcement Point | Fail-Closed Outcome |
|---|---|---|
| Zero-egress (Stages 1–3) | `seccomp.rs`, `audit_hook.py` | Linux `SIGSYS` (33 syscalls + x32); PEP 578 blocks sockets/exec. |
| `HIGH-16`/`17`/`19` | `tier0_pdf.py`, `pdf.rs`, `diff.py` | Quarantines page `p` (`Band C`); clears `normalizedInt` if `< 300` DPI; semantic AST diff. |
| `HIGH-18`/Inv-2 | `quarantine.{py,rs}` | Redacts Art. 9/PII unconditionally; blocks ranking and salary keys. |
| `OD-NG-12` | `deviation_gate.{py,rs}` | Emits `BOILERPLATE_TEXT_EDIT` (`batchEligible = false`); bans umlaut fixes. |
| `OD-NG-16`/`NS-05` | `oscal_profile_resolver.py`, `lineage_verifier.py` | Blocks `PROFILE-ENVELOPE-TAMPER`, line-4 `C2SP`, pre-DPIA `WORM`. |
| `O9`/`OD-NG-14` | `smt_runner.py`, `envelope_prover.py` | Blocks release on `offen > 0`, nonlinear math, or `< 2` `DSSE`s. |
| Fleet soundness | `fleet_impact.py`, `template_queries.py` | Differential oracle tests `sql_impact_set >= kernel_violator_set` (`0` false negatives). |

CI jobs run `417` Python tests (`339` unit, `1` 6-category E2E, `PG18`, `SMT`, and parity suites) and `14` Rust tests across `52/52` corpus files. Parked designs stay outside production: zkVM (`OD-NG-07`), `zkSoDProof`, BBS+, `SMT-256`, and Store-1 DBSP (`OD-NS-06`). `ML-DSA-44` carries framing only (fails closed pending an admitted wheel), and `gate_batch_prover` awaits `OD-NS-08` throttling.

### Connections to Neighboring Tiers and Repositories

- **Stages 4–5 (Chapter 08):** `normen-ingest` writes `BINDING_V2` rows over TLS 1.3 into the 28-table `PG18` `rule_store` database (8 Store-1 tables enforce `evaluation_source = false`). `normen-api` (`30` OpenAPI paths), `normen-intake`, `normen-seed`, and `charts/normen` (`0.1.0`) run live governance. They enforce `e_auth` HTTP/2 `SPIFFE` `mTLS` binding, `SF-6` non-delegable roles, Hold 2b blindness, and `Tarifvorrang` redaction.
- **`nexus_v2`:** `nexus-normen` calls pinned `decl`/`pflichten` (`79cb9253`), binds `normen-api` live to `/v1/authority/directory` (`X-Nexus-Min-Epoch`/`X-Nexus-Auth-Epoch`), and matches `rule-set.schema.json`, `BINDING_V2`, `RFC 6962`, and `SCITT` without forking `kernel-core`.
- **`nexus-enterprise`:** `nexus-normen` shares `rule-set.schema.json`, `OSCAL` 1.2.3, and `DSSE` across 48 rule sets and `generator/herkunft`. It also integrates with bound `regelwerk-pflege`, `Werkbank` (enterprise web app) `Normen-Linse` (effective norm lens), `intake-broker`, `dokument-leser`, and `NS-5`.
- **`nexus-workspaces` and `nexus_iac`:** Drafting runs in `sandboxed` `Kata` (micro-VM runtime) Streams (`synth-normal` uses hosted models under `W10`; `synth-vertraulich` runs zero hosted models under `W10`). `nexus_iac` provisions `rule_store`, `PgBouncer` (PG18 connection pooler), `S3 WORM`, and hardware keys.

---

## Key Takeaways

- **Zero egress starts at intake:** `normativ-leser` (`seccomp-bpf`, 33 syscalls on Linux) and PEP 578 keep Stages 1–3, 52 corpus files, and `HIGH-16`–`HIGH-19` offline. Stage 4 opens one permitted `PG18` TLS link.
- **Template checks stop silent edits:** `template_matcher` verifies `H0`/`DocMDP P=2` or CMap pins across `Template Band A`–`C`. `deviation_gate` bans umlaut fixes (`wurde` vs `würde`).
- **`OSCAL` 1.2.3 solves two axes:** Vertical profiles share 94%–99% of statute clauses. Horizontal deltas project bijectively to `nexus-oscal-leaf-bundle/v1`.
- **Offline proofs protect integrity and privacy:** Cofactorless Ed25519 `DSSE`, three-line `C2SP` `SCITT`, and Art. 17 keystores (30–90 day WAL window) guard lineage.
- **Cohorts replace brute-force `SMT`:** Tarjan SCC closures, `T1`–`T4` sweeps, `Z3`/`cvc5` `Pflichten`, `QF_LIA` envelopes, and 4-branch SQL test zero false negatives.
