# Master TODO — omni_social Ecosystem Hub

**Last synced:** 2026-12-06

---

## Sprint Queue

- [ ] **Phase 1 Integrity Track 1:** Standardize `INVARIANT_ALERT_PUSH` wire schema in `docs/ecosystem_shared/` alongside `PROJECT_ZERO_SPEC.md` and implement client HUD listeners across satellites.
- [ ] **Phase 1 Integrity Track 2:** Audit all 20 satellite admin interfaces (`admin.py`) to enforce strict `readonly_fields`, `editable=False`, and immutable database constraints on raw DIDs, signatures, and cryptographic payloads.
- [ ] **Phase 1 Integrity Track 3:** Audit `iyou_home` signature bridge (`src-tauri/src/bridge.rs`) for strict fail-closed gating, Level 0 Air-Gap enforcement, and ±900s crypto-temporal drift validation.
- [ ] **Phase 2 Track 1:** Deploy the Multi-Stage Maturin Rust compilation workflow inside `iyou_name` to unlock low-latency chart layouts.
- [ ] **RFC-006 Satellite Bridge Client Hydration (iyou_wun):** Wire bridge client to emit `window.dispatchEvent(new CustomEvent("meshProfileSync", { detail: profile }))` on `profile_sync` frames to reactively hydrate `.mesh-user-handle` and `.mesh-user-avatar`.
- [ ] **RFC-006 Satellite Bridge Client Hydration (iyou_poly):** Wire bridge client to emit `window.dispatchEvent(new CustomEvent("meshProfileSync", { detail: profile }))` on `profile_sync` frames to reactively hydrate `.mesh-user-handle` and `.mesh-user-avatar`.
- [ ] **RFC-006 Satellite Bridge Client Hydration (iyou_talk):** Wire bridge client to emit `window.dispatchEvent(new CustomEvent("meshProfileSync", { detail: profile }))` on `profile_sync` frames to reactively hydrate `.mesh-user-handle` and `.mesh-user-avatar`.

---

## Phase 2: Ingress Refactoring & Framework Unification

### Epic 1: Pure Tailwind CSS Migration (iyou_name)

**Estimated Runway:** 21–29 hours of comprehensive template refactoring.
**Core Objective:** Eradicate `bootstrap.min.css` (228KB) and `bootstrap.bundle.min.js` completely to achieve design parity with the platform aesthetic standard.

- [ ] **Task 1.1: Initialize Asset Pipeline Scaffolding**
  - Install Tailwind CSS v4 dependencies via npm.
  - Create canonical `tailwind.config.js` and `postcss.config.js` manifests with correct layout content discovery paths.
  - Establish the local background compilation watch script targeting `static/css/output.css`.

- [ ] **Task 1.2: Base Chassis Overhaul**
  - Rewrite `apps/core/templates/core/base.html` to migrate its ~50 core Bootstrap styles, navbar layers, and footers over to pure Tailwind classes.
  - Wire up the missing `includes/_tailwind_safe_init.html` block into the primary template header context.
  - Unify the theme selection loop by mapping the existing system toggle actions directly to Tailwind's native `dark:` prefix configurations.

- [ ] **Task 1.3: Interactive Action Layers Integration**
  - Vendor Alpine.js (~15KB) locally to replace heavy Bootstrap dynamic dependencies.
  - Refactor the responsive hamburger layout and collapsible components inside `family_info.html` to leverage native `x-show` statements.
  - Reconstruct the dynamic action modals (delete, sync, and share actions) inside `profile.html` with Tailwind structure layouts.

- [ ] **Task 1.4: Inlining Component & Script Cleanups**
  - Convert all 45 inline layout style overrides across the app blocks into clean Tailwind arbitrary utility syntax (e.g., `w-[50px] object-cover`).
  - Audit and inline custom components residing in `hud.css` (204 lines) and `zoom.css` (279 lines) to prevent CSS bundle inflation.
  - Update JavaScript interface actions to point to hidden styles instead of legacy `d-none` tokens.

---

## Phase 3: High-Performance Engine Upgrades

### Epic 2: Native Text-Streaming GEDCOM Parser (iyou_name_rust)

**Core Objective:** Replace the current 6-pass sequential Python extraction pipeline with an optimized, single-pass Rust FFI text streaming state machine to eliminate GIL request timeout blocks on large uploads.

- [ ] **Task 2.1: Model Schema Alignment**
  - Create a rich `GedcomPersonData` struct in `src/utils/gedcom_types.rs` to support the full 42-field extraction spectrum required by our data model (including relationship pedigree variables and event tracking matrices).

- [ ] **Task 2.2: Streaming Scanner Construction**
  - Build a zero-allocation, hand-rolled line-by-line text scanner using `&str` memory slices inside `src/utils/gedcom_parser.rs` to process records efficiently.
  - Resolve lineage relationships, custom pedigree corrections, and sibling intersections concurrently during the single file stream pass.

- [ ] **Task 2.3: Zero-Copy FFI Marshalling**
  - Register the new `parse_gedcom` method next to the chart visualizer inside the `#[pymodule]` definition frame.
  - Ensure the output maps cleanly into a zero-copy serialized JSON string that lands straight inside Django's `GedcomFile.parsed_data` column block.

---

## Phase 4: Multi-Platform Sovereign Core Integration

### Epic 3: Cross-Platform Cryptographic Unification

**Core Objective:** Extend the `did_rust` cryptographic core to deliver native binaries for Android (JNI), iOS (Swift), and WebAssembly targets, enabling ephemeral mobile-to-browser DID verification handshakes via `iyou_mobile`.

- [ ] **Task 3.1: UniFFI Target Configurations**
  - Implement `UniFFI` target configurations inside `did_rust` to output native Android JNI and iOS Swift framework binaries.
  - Establish cross-compilation CI pipelines for `aarch64-apple-ios`, `aarch64-linux-android`, `x86_64-unknown-linux-gnu`, and `wasm32-unknown-unknown` targets.
  - Validate FFI boundary serialization stability across all target platforms.

- [ ] **Task 3.2: Ephemeral Cryptographic Handshake Protocol**
  - Draft the ephemeral cryptographic handshake protocol for remote mobile-to-browser DID verification tracking loops.
  - Define nonce generation, signing, and verification flows between `iyou_home` loopback server and `iyou_mobile` scanner.
  - Implement ephemeral key lifecycle management (generation, usage, discard) with Secure Enclave integration.

- [ ] **Task 3.3: Mobile Platform Scaffolding**
  - Scaffolding layout preparation files for the `iyou_mobile` platform workspace directory wrapper.
  - Establish Tauri/React Native project structure with deep link handling (Universal Links / App Links).
  - Wire up `did_rust` native bindings into the mobile authentication flow.

## Cross-Repo Infrastructure

- [ ] **BRAND-ASSETS — Multi-Logo & Theme-Switching Standardization:** Audit complete, spec authored (`docs/specs/BRAND_ASSET_STANDARDIZATION_SPEC.md`), tickets BRAND-001…BRAND-008 tracked in `docs/satellite-coordination.md`. Findings: 12 of 20 satellites have zero brand assets and render broken images in both Layer 1 and Layer 3; 10 satellites never apply `.dark` to `<html>`, blocking all dual-theme markup; `iyou_poly`'s dual-theme header is a non-reproducible hand-patch; `APP_MASCOTS` emits `hive_mascot_*` filenames that don't match hive's `hiver_mascot_*` assets. Outstanding: implement the `LOGO_MODE` detection layer in `generate_templates.py`, migrate assets to the canonical filename grammar, then regenerate fleet-wide.
- [ ] **DYNAMIC-L2-VOTING — Dynamic Ephemeral L2 Burners:** Hub-side codification complete (`docs/PROJECT_ZERO_SPEC.md` §3.4 — pre-tagged voting personas forbidden, on-demand `derivation_index = max + 1`, nullifier-only double-vote prevention `SHA-256(holder_did || challenge)`, `DERIVE_EPHEMERAL_BURNER` user-gated frame). Tickets DLV-101…DLV-108 tracked in `docs/satellite-coordination.md`; outstanding: iyou_home allocator + frame, iyou_poly nullifier ledger + sensitive-ballot salt rule, iyou_wun ephemeral selection UX.
- [ ] **NAME-KINSHIP-GATE — Lineage & Kinship Attestation (`KinshipAttestation`):** Hub-side codification complete (`docs/PROJECT_ZERO_SPEC.md` §4.4 — `parent_did` / `root_ancestor_id` / `branch_id` / `generation_depth` VC schema, Branch Anchor issuer model, zero-PII gating over the Port 9001 bridge with decision-only persistence). Tickets NKG-101…NKG-108 tracked in `docs/satellite-coordination.md`; outstanding: iyou_home issuance + bounded chain verification, iyou_name gate predicate + branch management surface.
- [x] 11-App Absolute Roster enforced across all templates and docs — **Done 2026-07-13**
- [x] `generate_templates.py` updated: ECOSYSTEM_LINKS to 11 apps, separator fix, snap-start/shrink-0 classes — **Done 2026-07-13**
- [x] Canonical `_ecosystem_bar.html` — all 11 apps in protocol order — **Done 2026-07-13**
- [x] Canonical `_standard_header.html` — `pt-5` removed, regenerated across all repos — **Done 2026-07-13**
- [x] PKCE Phase 2 sign-off — all satellites verified green — **Done 2026-07-13**
- [x] Audit matrix documented (`docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md`) — **Done 2026-07-13**
- [x] Satellite coordination system launched (`docs/satellite-coordination.md` + per-repo `TODO.md`) — **Done 2026-07-13**
- [x] Ingress Lifecycle Hardening — login reload loops and HTTP 500 crashes resolved across 6 satellites — **Done 2026-07-13**
- [x] Ecosystem bar full deployment — 11-app switcher bar verified across all 10 rendering nodes — **Done 2026-07-13**
- [x] Canonical auth standardization spec (`docs/OMNI_SOCIAL_AUTH_STANDARDIZATION.md`) — 4 Uncompromising Rules codified — **Done 2026-07-13**
- [x] Centralized Push-Propagation Implementation — sourced a python matrix builder to force-sync `docs/ecosystem_shared/` horizontally across all 21 target repositories — **Done 2026-07-16**
- [x] **Layer 1 Universal Standard Header** — new sticky translucent header with theme toggle, dual auth check, Sovereign Key indicators, and Zero-Flash Theme Engine — **Done 2026-08-19**
- [x] **19-App Ecosystem Roster** — expanded from 16 to 19 apps (added stay, dev, spot); generator, registry, and all hub docs updated — **Done 2026-08-19**
- [x] **Project Zero Hub Canonicalization** — canonical `docs/PROJECT_ZERO_SPEC.md` (tiered derivation, trust tiers, port 9001 wire contract); V2 protocol doc dual-bootstrap + POLY wire cutover; topology doc Trust Lens pattern; spec added to sync matrix with `--dry-run` support — **Done 2026-08-22**
- [x] **Protocol Integrity & Post-Mortem Governance Specifications** — authored canonical `docs/strategy/PROTOCOL_INTEGRITY_AND_POST_MORTEM_GOVERNANCE.md` (existential risk mitigation, Purpose Trust / EFF / SFC poison pills, client-side invariant verification engine, Merkle vote root domain separation, temporal drift guards, dead-man decay) and `docs/strategy/IMMEDIATE_INTEGRITY_EXECUTION_PLAN.md` (Phase 1/2/3 tactical rollout, `INVARIANT_ALERT_PUSH` wire contract, read-only DB guards) — **Done 2026-08-24**
- [x] **RFC-006 Universal Profile Metadata & Reactive Header Hydration** — canonical spec adopted; `_standard_header.html` and `_persona_enclave.html` updated with `.mesh-user-handle`, `.mesh-user-avatar`, and reactive `meshProfileSync` listener; `scripts/generate_templates.py` and `scripts/sync_ecosystem_specs.py` matrix updated; `iyou_home` v0.2.2 released (RFC-001 through RFC-006 implemented) — **Done 2026-09-19**
- [x] **Universal Geographic Subdomain Navigation System** — Layer 0 geographic scope preservation (`initEcosystemScopePreservation()` + `data-app-slug` anchor tagging) and Layer 1 auth-gated brand lockup (`#geo-scope-trigger-btn` + hierarchical ladder modal `#geo-scope-modal`); propagated fleet-wide across all 19 applications via `scripts/regenerate_all.py` — **Done 2026-09-23**
- [x] **20-App Ecosystem Roster** — onboarded iyou_baba (baba.iyou.me) to canonical roster; Layer 0/1 templates generated; spec propagated — **Done 2026-09-27**
- [x] Standardize Multi-SAN HTTP-01 Ingress & RTL Locality Routing across Poly and Wun — **Done 2026-10-01**
- [x] **Ecosystem Vision & Dual-Entity Charter** — authored canonical `docs/strategy/ECOSYSTEM_VISION_AND_DUAL_ENTITY_CHARTER.md` (Perpetual Purpose Trust / Code Barn Software Foundation vs. Byers Brands LLC separation, OMNI mythos, moderation posture, launch perimeter roadmap) — **Done 2026-10-01**
- [x] **Unified Messaging (`iyou_chat`), Mobile Right-Edge Auxiliary Drawer & Layer 0 Dock CSS Standardization** — codified `Cross-Satellite Messaging & Mobile Right-Edge Auxiliary Drawer Standard` in `STANDARD_UI_SPECIFICATION.md` (§10.3 & §11), restricted Layer 0 `< 768px` mobile suppression strictly to `#iyou-chat-dock-bar` (and `#iyou-map-launcher` unconditionally on `chat`), documented `iyou_wun` right-edge drawer mutual exclusion and `iyou_home` Developer Tools `:5222` harness consolidation, regenerated fleet templates, and synced shared specs across all 33 repos — **Done 2026-12-06**
- [x] **`iyou_file` (`file.iyou.me`) Active Satellite Onboarding** — registered `file` (`cyan` `#0891B2`, port `8033`, `iyou-file-satellite-client`, `Sovereign File Vault`, flat `templates/includes/`) in `ECOSYSTEM_CATALOG`, `regenerate_all.py`, and `sync_ecosystem_specs.py`; regenerated fleet Layer 0/1/3 templates and propagated specs — **Done 2026-12-14**

---

## Ecosystem Agent Context

- [ ] **Ecosystem Agent Context Hardening:** Audit and append mandatory local bootstrapping directives to the `AGENT.md` files in all satellite repositories to force compliance with `docs/ecosystem_shared/` templates.

---

## Authentication & Identity Mesh

### Completed

- [x] **iyou_idp — Identity Mesh Hardening:** Shifted satellite client databases to public client configurations; removed cleartext client secrets; synchronized update blocks to prevent stale data type columns during seed_clients routines. — **Done 2026-07-13**
- [x] **iyou_wun — Relying Party Hardening:** Fixed library method boundary data drop using the Instance State Relay pattern (`get_backend_kwargs()` override); anchored username lookups explicitly to the incoming `sub` claim DID text strings; centralized runtime evaluation hooks for `ADMIN_DID` via `os.environ.get()`. — **Done 2026-07-13**

### Ecosystem-Wide Public PKCE Alignment Rollout

> Propagate the 4 Federation Rules (see `docs/OMNI_SOCIAL_AUTH_STANDARDIZATION.md`)
> horizontally to all secondary relying party repositories.

- [ ] **Satellite Node Compliance Alignment:** Propagate the 4 Federation Rules to: iyou_poly, iyou_name, iyou_hive, iyou_safe, iyou_clar, iyou_talk, dc_tech_website.
  - [ ] `OIDC_RP_SCOPES = "openid profile email"` in settings.py (matches IDP default scope set)
  - [ ] `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")` in every satellite's `settings.py`
  - [ ] Backend inherits `auth.Backend`, not `OIDCAuthenticationBackend` (no secret enforcement)
  - [ ] Callback view overrides `get_backend_kwargs()`, not `get()` (verifier forwarding)
  - [ ] `get_username()` pinned to `sub` claim, no email-based lookup fallback
  - [ ] Privilege evaluation via `settings.ADMIN_DID` (not `os.environ.get`). Uses `save(update_fields=[...])`.
  - [ ] Dirty-flag pattern on `user.save()` (only write when staff/superuser state changes)
  - [ ] `try/except requests.RequestException` guard on all back-channel HTTP calls

- [ ] **Proxy Header Validation:** Verify `SECURE_PROXY_SSL_HEADER` extraction is active across every individual satellite deployment. Confirm `request.is_secure()` returns `True` behind the reverse proxy in all environments.

- [ ] **Secret Stripping:** Remove cleartext `OIDC_RP_CLIENT_SECRET` environment variable arrays from all container value manifests (Helm `values.yaml`, Docker Compose `.env`, Kubernetes Secrets). Satellites are public clients — no static secrets permitted.

---

## Satellite Status at a Glance

| App | Color | Layer 0 | Layer 1 | Auth Status | Open Items |
|:---|:---|:---|:---|:---|:---|
| iyou_idp | — | ✅ | ✅ | ✅ Hardened | SEC-001/003/008 resolved (`3fa9fc7`); AirlockSettings + throttles (`94829ca`); Stage 1 Sovereign beta ready |
| iyou_wun | violet | ✅ | ✅ | ✅ Hardened | — |
| iyou_poly | purple | ✅ | ✅ | ⏳ Pending alignment | — |
| iyou_name | teal | ✅ | ✅ | ⏳ Pending alignment | Ecosystem bar gap drift, Bootstrap→Tailwind eval (potential) |
| iyou_hive | orange | ✅ | ✅ | ⏳ Pending alignment | — |
| iyou_ride | lime | ✅ | ✅ | ⏳ Pending alignment | — |
| dc_tech_website | indigo | ✅ | ✅ | ⏳ Pending alignment | — |
| iyou_safe | rose | ✅ | ✅ | ⏳ Pending alignment | — |
| iyou_talk | cyan | ✅ | ✅ | ⏳ Pending alignment | — |
| iyou_clar | emerald | ✅ | ✅ | ⏳ Pending alignment | — |
| iyou_play | amber | ✅ | ✅ | — | Reference implementation (no auth overlay) |
| iyou_blog | sky | ✅ | ✅ | 🟡 Onboarding | CDN tailwind, secret present, needs PKCE |
| iyou_help | red | ✅ | ✅ | ✅ Operational | — |
| iyou_draw | fuchsia | ✅ | ✅ | ⏳ PKCE integration pending | Onboarding (Layer 0/1 verified). Client ID: `iyou-draw-satellite-client`. Dev port: 8011. |
| iyou_life | sky | ✅ | ✅ | 🟢 Operational | PKCE Secretless. Client ID: `iyou-life-satellite-client`. Dev port: 8013. |
| iyou_walk | green | 🟡 | 🟡 | 🟡 Onboarding | Pedestrian Mesh. Dev port: 8015. |
| iyou_stay | yellow | 🟡 | 🟡 | 🟡 Onboarding | Hospitality & Accommodation. |
| iyou_dev | zinc | 🟡 | 🟡 | 🟡 Onboarding | Developer Portal & API Docs. |
| iyou_spot | pink | 🟡 | 🟡 | 🟡 Onboarding | Local Discovery & Recommendations. |
| iyou_baba | blue | ✅ | ✅ | 🟢 Operational | PKCE Secretless. Client ID: `iyou-baba-satellite-client`. Dev port: 8016. Cookie namespaces: `baba_sessionid`, `baba_csrftoken`. |
| iyou_chat | blue | ✅ | ✅ | ✅ Hardened / Operational | Authoritative Sovereign Messenger Hub (RFC 7395 XMPP, XEP-0077/0280/0313/0045, OMEMO E2EE, responsive right-edge `dock_embed.js`). Client ID: `iyou-chat-satellite-client`. Dev port: 8017. |
| iyou_noti | blue | ✅ | ✅ | ✅ Hardened / Operational | Cross-Ecosystem Notification Orchestrator & Focus Engine. Client ID: `iyou-noti-satellite-client`. Dev port: 8032. |
| iyou_file | cyan | ✅ | ✅ | ✅ Hardened / Operational | Sovereign File Vault (`https://file.iyou.me`, `#0891B2` cyan, zero-knowledge 4 MiB AES-GCM + Blossom BUD-01/02). Client ID: `iyou-file-satellite-client`. Dev port: 8033. Cookie namespaces: `file_sessionid`, `file_csrftoken`. |
| iyou_home | — | — | ✅ | — | Primary chat tab shelved to Developer Tools (`Local XMPP Loopback Harness (:5222)`); `:5222`/`:9001`/`:9002` daemons preserved. SEC-002, SEC-005, SEC-006 tracked. |
| **Supporting** | | | | | |
| did_rust | — | — | — | — | SEC-003: Submodule alignment enforcement |
| iyou_mobile | — | — | — | — | SEC-003: did_rust path dependency pinning, SEC-006: Secure storage surface audit |
| iyou_name_rust | — | — | — | — | ImageMagick CVE patching, PyO3 bridge health |

---

## Backlog

### Layout / UI
- [ ] **iyou_name — ecosystem bar gap drift:** Bootstrap CSS interferes with Tailwind `gap-4`. Scoped reset needed.
- [ ] **iyou_name — Bootstrap→Tailwind migration:** Potential. Not committed. Pending decision.
- [ ] **iyou_safe — "SOVEREIGN MESH:" label confirmed** in generated bar. Verify no residual "Matrix Links" string in local templates.

### Security (see `docs/strategy/SECURITY_HARDENING.md` for full roadmap)
- [x] **SEC-001 [Critical] — Tier 3 emergency bypass lockdown** (`iyou_idp` `3fa9fc7`): Locked down behind `DEBUG=True` + explicit `IDP_ALLOW_EMERGENCY_BYPASS=True` (default `False`) + deploy check `auth_bridge.E001`.
- [ ] **SEC-002 [Critical] — Remove bundled Let's Encrypt key** (iyou_home): `production.key` embedded via `env!()`. Replace with ephemeral self-signed certs.
- [x] **SEC-003 [High] — did_rust submodule pinning & RFC 8785 JCS parity** (`iyou_idp` `3fa9fc7`): Resolved in `iyou_idp` (`scripts/check_did_rust_pin.py` CI gate + `auth_bridge/jcs.py`). Enclave-side CI pinning remains open across `iyou_home` / `iyou_mobile`.
- [ ] **SEC-004 [High] — Central SPOF mitigation** (`iyou_idp` spec complete; `iyou_home` + fleet satellites): `OFFLINE_CHALLENGE_VERIFY` (`<= 300s` TTL, fail-closed `dep.*`) codified in `AUTH_FLOW_SPECIFICATION.md` §18 and `auth_pkce.py`; fleet satellite wiring & outage drill open.
- [ ] **SEC-005 [Medium] — Polling → Push migration** (iyou_home): Replace 1-second HTTP polling with WebSocket/SSE push.
- [ ] **SEC-006 [Medium] — DNS hijack mitigation** (iyou_home): Evaluate certificate pinning for `wss://home.iyou.me:9001`.
- [ ] **SEC-007 [Future] — Broaden DID ledger** (iyou_idp + iyou_home + did_rust): Activate `did:web` and `did:ethr` validation.
- [x] **SEC-008 [High] — Authorize/token anti-leakage & mandatory PKCE `S256`** (`iyou_idp` `3fa9fc7`): Strict anti-framing/no-referrer/no-store headers on authorize/login + no PKCE downgrade on `/openid/token[/]`.
- [x] **AIRLOCK-BETA — Per-tier `AirlockSettings` & `auth_bridge/throttles.py`** (`iyou_idp` `94829ca`, `265c19d`): Two-stage beta rollout (`sovereign_gate_enabled=False`, `managed_gate_enabled=True` until transactional SMTP cutover) + operator roadsigns (`IDP_TRUST_X_FORWARDED_FOR=true`, Redis AOF, zero-custody backup notice).

### Identity Provider Hardening (iyou_idp)
- [ ] **Hook Up External Download Links:** Audit `_download_modal.html` and `_mobile_download_modal.html` inside iyou_idp to map out and verify all outbound GitHub and IPFS release pathways.

### Front-End Presenter Debt
- [ ] **Tauri Auto-Signing Connection Optimization:** Investigate the background frame lifecycle to resolve why auto-signing timed out, forcing a copy-paste fallback signature path.
- [ ] **Production Tailwind Asset Compilation:** Deprecate the `cdn.tailwindcss.com` runtime scripts across active templates; package styling dependencies cleanly via a PostCSS/Tailwind CLI static build stage.

---

## Future Sprints

- [ ] **Layer 2:** Ecosystem-Wide Public PKCE Alignment Rollout (7 satellites pending)
- [ ] **Layer 2:** iyou_home Tauri/Rust enclave integration
- [ ] **Layer 2:** Security hardening (SEC-001 through SEC-008) — see `docs/strategy/SECURITY_HARDENING.md`
- [ ] **Layer 3:** Cross-app session continuity and OIDC token refresh
- [ ] **Layer 3:** Tier 1 Managed Identity Infrastructure (`iyou_idp` PostgreSQL Integration): Retire the legacy login scaffold message. Wire up a relational PostgreSQL state engine to manage secure legacy username/password matching loops, mapping them directly out to standard `did:web` resolution profiles for seamless SSO integration.

---
