# DEVELOPER_GUIDE.md — iyou_ Ecosystem

**Last updated:** 2026-08-19
**Status:** Layer 0 complete. Layer 1 (PKCE) complete. All 20 satellites operational. Phase 2/3/4 roadmap defined.

---

## 1. Repository Map

### Ecosystem Bar Apps (20 — protocol order)
| # | Repo | Path | Stack | Slug | Color | Role |
|:--|:---|:---|:---|:---|:---|:---|
| 1 | iyou_idp | `~/CODE_BASE/iyou_idp/` | Django | idp | — | Identity Provider. System root. OIDC provider. |
| 2 | iyou_wun | `~/CODE_BASE/iyou_wun/` | Django | wun | violet | Social Hub. User feeds, connections. |
| 3 | iyou_poly | `~/CODE_BASE/iyou_poly/` | Django | poly | purple | Ecosystem Core. Cross-app orchestration. |
| 4 | iyou_name | `~/CODE_BASE/iyou_name/` | Django+Bootstrap | name | teal | Genealogy Registry. Family trees. Hybrid framework. |
| 5 | iyou_hive | `~/CODE_BASE/iyou_hive/` | React 19 SPA / Django 5.2 DRF | hive | orange | Legal Vault. **Flagship React headless SPA reference implementation** (Omni-Canvas). Layer 0/1 as TSX, no Django SSR templates. |
| 6 | iyou_ride | `~/CODE_BASE/iyou_ride/` | Django | ride | lime | Transit Auction. Ride-sharing marketplace. |
| 7 | dc_tech_website | `~/CODE_BASE/dc_tech_website/` | Django | dctech | indigo | Corporate Hardening. Public-facing corporate site. |
| 8 | iyou_safe | `~/CODE_BASE/iyou_safe/` | Django | safe | rose | Crisis Triage. Emergency support. |
| 9 | iyou_talk | `~/CODE_BASE/iyou_talk/` | Django | talk | cyan | Mental Support. Peer counseling. |
| 10 | iyou_clar | `~/CODE_BASE/iyou_clar/` | Django | clar | emerald | Directory Ledger. Business/community directory. |
| 11 | iyou_play | `~/CODE_BASE/iyou_play/` | Django | play | amber | Athletics Master. Sports/fitness. Reference implementation. |
| 12 | iyou_blog | `~/CODE_BASE/iyou_blog/` | Django | blog | sky | Sovereign Publishing on Nostr. |
| 13 | iyou_help | `~/CODE_BASE/iyou_help/` | Django | help | red | Help & Support. |
| 14 | iyou_draw | `~/CODE_BASE/iyou_draw/` | Django | draw | fuchsia | Visual Creation Studio. |
| 15 | iyou_life | `~/CODE_BASE/iyou_life/` | Django | life | sky | Life Stories & Legacy. |
| 16 | iyou_walk | `~/CODE_BASE/iyou_walk/` | Django | walk | green | Pedestrian Mesh & Dog Walking Coordination. |
| 17 | iyou_stay | `~/CODE_BASE/iyou_stay/` | Django | stay | yellow | Hospitality & Accommodation. |
| 18 | iyou_dev | `~/CODE_BASE/iyou_dev/` | Django | dev | zinc | Developer Portal & API Docs. |
| 19 | iyou_spot | `~/CODE_BASE/iyou_spot/` | Django | spot | pink | Local Discovery & Recommendations. |
| 20 | iyou_baba | `~/CODE_BASE/iyou_baba/` | Django | baba | blue | Sovereign Sticker Vault, Discovery Index & Curation Foundry. |
| 21 | iyou_chat | `~/CODE_BASE/iyou_chat/` | Django / XMPP / WebSockets | chat | blue | Sovereign Messenger Hub, MAM Archive, standalone messenger client & embeddable dock. |
| 22 | iyou_dine | `~/CODE_BASE/iyou_dine/` | Django 6.0 / OIDC | dine | amber | Sovereign Restaurant Operating System, 0% Take-Rate Settlement, Line-to-Floor Telemetry (`iyou-dine-satellite-client`, port `8028`). |
| 23 | iyou_show | `~/CODE_BASE/iyou_show/` | Django 6.1 / OIDC | show | rose | Zero-Custody Video Channel Indexer & Multi-Source Player (`iyou-show-satellite-client`, port `8029`). |
| 24 | iyou_muse | `~/CODE_BASE/iyou_muse/` | Django 6.1 / OIDC | muse | indigo | Attribution-First Public Exhibition Gallery (`iyou-muse-satellite-client`, port `8030`). |
| 25 | iyou_hear | `~/CODE_BASE/iyou_hear/` | Django 6.1 / OIDC | hear | amber | Sovereign Audio, Podcast & Value-for-Value Stream Router (`iyou-hear-satellite-client`, port `8031`). |
| 26 | iyou_meet | `~/CODE_BASE/iyou_meet/` | Django 6.1 / WebRTC | meet | emerald | Sovereign Video Conferencing & Physical Meetup Orchestration (`iyou-meet-satellite-client`, port `8018`). |
| 27 | iyou_noti | `~/CODE_BASE/iyou_noti/` | Django 6.1 / SSE | noti | blue | Cross-Ecosystem Notification Orchestrator & Focus Engine (`https://noti.iyou.me`, `iyou-noti-satellite-client`, port `8032`, `#3B82F6` / `blue-500`; wire `noti_header_context` & `iyou_notify()` per `NOTIFICATION_SSOT_SPEC.md`). |
| 28 | iyou_file | `~/CODE_BASE/iyou_file/` | Django 6.1 / AES-GCM 4MiB / Blossom | file | cyan | Sovereign File Vault (`https://file.iyou.me`, `iyou-file-satellite-client`, port `8033`, `#0891B2` cyan accent, zero-knowledge envelope encryption). |

### Supporting Projects & Micro-Satellites (not in ecosystem bar — critical infrastructure)
| Repo | Path | Stack | Role |
|:---|:---|:---|:---|
| iyou_home | `~/CODE_BASE/iyou_home/` | Tauri 2 / TypeScript | Local desktop enclave. OIDC consumer. DID orchestrator. |
| did_rust | `~/CODE_BASE/did_rust/` | Rust crate | Core DID library. Shared by iyou_idp and iyou_home. |
| iyou_mobile | `~/CODE_BASE/iyou_mobile/` | Tauri 2 / React 19 | Mobile counterpart. Barcode scanner, deep-link, secure storage. |
| iyou_link | `~/CODE_BASE/iyou_link/` | Django 6.1 / OIDC | Ecosystem micro-satellite. Sovereign link & routing service. |
| k3s_vm | `~/CODE_BASE/k3s_vm/` | Infrastructure | Deployment hub. k3s cluster management. Spec propagation target. |

### Hub
| Repo | Path | Role |
|:---|:---|:---|
| omni_social | `~/CODE_BASE/omni_social/` | Central standardization hub. Template generator. Coordination index. |

---

## 2. Architecture Layers

```
Layer 4  —  Multi-Platform Sovereign Core (UniFFI, mobile handshakes)
Layer 3  —  Cross-app features (session continuity, token refresh)
Layer 2  —  App-specific features (per-repo)
Layer 1  —  PKCE / OIDC auth (complete across all satellites)
Layer 0  —  Ecosystem standardization (templates, colors, roster)
```

**Layer 0** is the foundation. Every app gets standard header templates generated from `omni_social/generate_templates.py`. This is complete.

**Layer 1** is PKCE authentication. All 20 applications (1 IdP root authority + 19 relying party satellites) are verified secretless and operational. This is complete.

**Layer 2** is app-specific. Each repo has its own feature work tracked in its `TODO.md`.

**Layer 3** is cross-app. Session continuity, OIDC token refresh, DID resolution across the mesh.

---

## 3. Template System

### The rule
Templates are generated, not hand-edited. The canonical source is `omni_social/generate_templates.py`. Any manual edit in a satellite repo will be overwritten on next regeneration.

### React SPA exception (`iyou_hive`)
`iyou_hive` is the flagship **React 19 + TypeScript headless SPA** reference (Vite + Django 5.2 DRF). Its Layer 0 / Layer 1 / Layer 2 chrome is implemented as canonical TSX components in `frontend/src/components/layout/` (`EcosystemBar.tsx`, `StandardHeader.tsx`, `CaseCockpitBar.tsx`, `OmniLayout.tsx`), matching the exact Tailwind classes, IDs, and contrast inversion rules in `STANDARD_UI_SPECIFICATION.md`. `regenerate_all.py` marks it `react_spa` and never writes Django `.html` partials into the repo.

### Generating
```bash
cd ~/CODE_BASE/omni_social
python scripts/generate_templates.py <slug> <color> --output-dir <target>
```

### Full onboarding (recommended)
For complete ecosystem integration, use the automated script:
```bash
cd ~/CODE_BASE/omni_social
python scripts/ecosystem_integration.py <slug> <color> --repo-dir ~/CODE_BASE/iyou_<app>/ --description "Your app description"
```
Performs all 10 integration steps in one run. See `ONBOARD_APP.md` for the full step-by-step reference.

### Repo-specific output paths

| App | Output directory |
|:---|:---|
| iyou_play | `~/CODE_BASE/iyou_play/templates/includes/` |
| iyou_wun | `~/CODE_BASE/iyou_wun/templates/includes/` |
| iyou_hive | *(none — React 19 SPA; Layer 0/1 as TSX in `frontend/src/components/layout/`)* |
| iyou_name | `~/CODE_BASE/iyou_name/templates/includes/` |
| iyou_safe | `~/CODE_BASE/iyou_safe/templates/includes/` |
| iyou_talk | `~/CODE_BASE/iyou_talk/templates/includes/` |
| iyou_help | `~/CODE_BASE/iyou_help/templates/includes/` |
| iyou_draw | `~/CODE_BASE/iyou_draw/templates/includes/` |
| iyou_life | `~/CODE_BASE/iyou_life/templates/includes/` |
| iyou_walk | `~/CODE_BASE/iyou_walk/templates/includes/` |
| iyou_stay | `~/CODE_BASE/iyou_stay/templates/includes/` |
| iyou_dev | `~/CODE_BASE/iyou_dev/templates/includes/` |
| iyou_spot | `~/CODE_BASE/iyou_spot/templates/includes/` |
| iyou_baba | `~/CODE_BASE/iyou_baba/templates/includes/` |
| iyou_chat | `~/CODE_BASE/iyou_chat/templates/includes/` |
| iyou_dine | `~/CODE_BASE/iyou_dine/templates/includes/` |
| iyou_show | `~/CODE_BASE/iyou_show/templates/includes/` |
| iyou_muse | `~/CODE_BASE/iyou_muse/templates/includes/` |
| iyou_hear | `~/CODE_BASE/iyou_hear/templates/includes/` |
| iyou_meet | `~/CODE_BASE/iyou_meet/templates/includes/` |
| iyou_noti | `~/CODE_BASE/iyou_noti/templates/includes/` |
| iyou_file | `~/CODE_BASE/iyou_file/templates/includes/` |
| iyou_meet | `~/CODE_BASE/iyou_meet/templates/includes/` |
| iyou_poly | `~/CODE_BASE/iyou_poly/apps/core/templates/includes/` |
| iyou_ride | `~/CODE_BASE/iyou_ride/apps/core/templates/includes/` |
| iyou_clar | `~/CODE_BASE/iyou_clar/apps/core/templates/core/includes/` |
| dc_tech_website | `~/CODE_BASE/dc_tech_website/apps/core/templates/core/includes/` |
| iyou_blog | `~/CODE_BASE/iyou_blog/apps/core/templates/core/includes/` |

### After generating
In each satellite, include the templates:
```django
{% include "includes/_ecosystem_bar.html" %}
{% include "includes/_standard_header.html" %}
```

Or in deep-layout repos:
```django
{% include "core/includes/_ecosystem_bar.html" %}
{% include "core/includes/_standard_header.html" %}
```

### Layer 1 Universal Standard Header

The canonical `_standard_header.html` provides:

- **Sticky positioning** with `backdrop-blur-sm` translucent bar (`bg-white/90` light / `dark:bg-[#0B0F19]/90` dark)
- **Max-width container** (`max-w-7xl`) with responsive padding
- **Dual auth check**: `{% if user.is_authenticated or request.user.is_authenticated %}` for framework compatibility
- **Username display**: `truncatechars:24` with `default` filter fallback
- **Sovereign Key indicators**: green pulsing dot (authenticated), amber static dot (unauthenticated)
- **OIDC URLs**: `{% url 'oidc_logout' %}` and `{% url 'oidc_authentication_init' %}`

#### Theme Toggle & Zero-Flash Engine

The header includes a `#theme-toggle` button (sun/moon SVG icons) for light/dark switching.

**Persistence mechanism:**
- Theme preference stored in `localStorage` under key `{slug}_theme` (e.g., `life_theme`, `draw_theme`)
- On page load, an anti-flash `<script>` in `<head>` reads the stored value and sets `document.documentElement.classList` before first paint
- The `#theme-toggle` button toggles the class and persists the new value

**Anti-flash `<head>` script standard:**
```html
<script>
(function() {
  var t = localStorage.getItem('{slug}_theme');
  if (t === 'dark' || (!t && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    document.documentElement.classList.add('dark');
  }
})();
</script>
```

This script must appear in `<head>` before any visible content to prevent a white flash on dark-mode users.

---

## 4. Color System

### How it works
Each app has a unique Tailwind CSS color. The generator hardcodes this into the template output — there are no runtime variables.

### Color assignment (immutable — no duplicates)
| App | Color | Used in |
|:---|:---|:---|
| iyou_idp | (none) | System root — no accent |
| iyou_wun | violet | Social Hub |
| iyou_poly | purple | Ecosystem Core |
| iyou_name | teal | Genealogy Registry |
| iyou_hive | orange | Legal Vault |
| iyou_ride | lime | Transit Auction |
| dc_tech_website | indigo | Corporate Hardening |
| iyou_safe | rose | Crisis Triage |
| iyou_talk | cyan | Mental Support |
| iyou_clar | emerald | Directory Ledger |
| iyou_play | amber | Athletics Master (reference) |
| iyou_blog | sky | Sovereign Publishing on Nostr |
| iyou_help | red | Help & Support |
| iyou_draw | fuchsia | Visual Creation Studio |
| iyou_life | sky | Life Stories & Legacy |
| iyou_walk | green | Pedestrian Mesh & Dog Walking Coordination |
| iyou_stay | yellow | Hospitality & Accommodation |
| iyou_dev | zinc | Developer Portal & API Docs |
| iyou_spot | pink | Local Discovery & Recommendations |
| iyou_baba | blue | Sovereign Sticker Vault & Curation Foundry |
| iyou_chat | blue | Sovereign Messenger Hub & Standalone Dock (claimed for chat) |
| iyou_dine | amber | Sovereign Restaurant Operating System, 0% Take-Rate Settlement, Line-to-Floor Telemetry (`RESTAURANT OS`, port `8028`) |
| iyou_show | rose | Zero-Custody Video Channel Indexer & Multi-Source Player (`VIDEO INDEX`, port `8029`) |
| iyou_muse | indigo | Attribution-First Public Exhibition Gallery (`EXHIBITION`, port `8030`) |
| iyou_hear | amber | Sovereign Audio, Podcast & Value-for-Value Stream Router (`AUDIO & V4V`, port `8031`) |
| iyou_meet | emerald | Sovereign Video Conferencing & Physical Meetup Orchestration (`VIDEO & RENDEZVOUS`, port `8018`) |

### Adding a new app
1. Pick an unused color from: `amber` `purple` `emerald` `rose` `cyan` `teal` `indigo` `blue` `pink` `orange` `lime` `violet` `fuchsia` `red` `green` `yellow` `zinc`
2. Run the automated onboarding script:
   ```bash
   cd ~/CODE_BASE/omni_social
   python scripts/ecosystem_integration.py <slug> <color> --repo-dir ~/CODE_BASE/iyou_<app>/ --description "App description"
   ```
3. Complete the remaining manual tasks in the generated `TODO.md` (compile Tailwind CSS, wire PKCE backend, strip secrets, test flow)
4. Update `AGENT.md`, `docs/OMNI_SOCIAL_PROTOCOL_V2.md`, and `docs/satellite-coordination.md` if not already done by the script

---

## 5. Authentication

### PKCE flow
All apps use PKCE (Proof Key for Code Exchange) with iyou_idp as the OIDC provider. No client secrets are stored in satellite apps — all auth is secretless.

**Status:** Phase 2 complete. All satellites verified. Audit at `docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md`.

### Key security items
- **SEC-001 [Critical]:** Tier 3 emergency bypass in iyou_idp needs lockdown (manual infrastructure flag, not auto-fallback)
- **SEC-002 [Critical]:** iyou_home bundles a Let's Encrypt private key via `env!()` — must be replaced
- **SEC-003 [High]:** `did_rust` submodule alignment must be enforced via CI across idp, home, mobile

Full roadmap at `docs/strategy/SECURITY_HARDENING.md`.

---

## 6. DID (Decentralized Identity)

### did_rust
Core DID library written in Rust. Shared dependency between iyou_idp and iyou_home. Supports:
- `did:key` — local key-based DIDs (primary for hardware contexts)
- `did:web` — web-based DIDs (custodial/managed onboarding track)

Features: `http-resolver` (default), `wasm` (for browser targets).

### Consumers
- **iyou_idp** — `~/CODE_BASE/iyou_idp/crates/did_rust/` (vendored copy)
- **iyou_home** — `~/CODE_BASE/iyou_home/libs/did_rust/` (vendored copy)
- **iyou_mobile** — `../../did_rust` (local path dependency)

### Critical rule
All copies of did_rust MUST be at the same commit. Different versions cause silent `serde_json` serialization drift. SEC-003 is the CI enforcement ticket.

### Core Identity Protocols
| Document | Path | Purpose |
|:---|:---|:---|
| Peer Federation Spec | `docs/OMNI_SOCIAL_PEER_FEDERATION_SPEC.md` | Canonical open peer federation & storage protocol spec |
| Dependent Identity & Graduation Spec | `docs/specs/DEPENDENT_IDENTITY_AND_GRADUATION_SPEC.md` | Parent-stewarded dependents, age-bracket attestations, sovereign graduation ceremony, and restorative intervention lifecycle |

The **Dependent Identity & Graduation Spec** defines the roadmap for minor-stewarded identifiers across the ecosystem. It introduces the `DependentTokenSlot` OIDC claim namespace (age-bracket VCs signed by a parent DID) and the 3-stage 5-year Trust Ladder that culminates in the Sovereign Graduation Ceremony.

---

## 7. iyou_home (Desktop Enclave)

Tauri 2 desktop app. The local sovereign counterpart to the web ecosystem.

### Role
- OIDC consumer (authenticates via iyou_idp)
- DID orchestrator (Project Zero vault: L0 Anchor / L1 Public Persona / L2+ Burners)
- Contact Enclave (local trust tiers + selective disclosure cards)
- WebSocket server on `wss://home.iyou.me:9001`

### Bridge pre-gate entries (port 9001)
| Message | Gate | Returns |
|:---|:---|:---|
| `ping` | Pre-gate | `{"type":"pong"}` |
| `get_profile` | Pre-gate | `profile_sync` — Level 1 Public Persona only, never the Anchor |
| `RESOLVE_PEER_ALIASES` | Pre-gate | `peer_aliases_resolved` — exact-match `{nickname, trust_level, badge}` projection, ≤256 keys |

Full wire contract: `PROJECT_ZERO_SPEC.md`.

### Key files
- `src-tauri/` — Rust backend
- `libs/did_rust/` — vendored DID library
- `src/` — TypeScript frontend

### Security items
- SEC-002: Remove bundled `production.key` (Let's Encrypt private key embedded in binary)
- SEC-005: Replace 1-second HTTP polling with WebSocket/SSE push
- SEC-006: Certificate pinning for WebSocket connection

---

## 7a. Dependent Identity & Graduation — Cross-Satellite Implementation Checklist

The following tasks are the satellite-division roadmap for `OMNI-DEP-GRAD-SPEC-V1` (`docs/specs/DEPENDENT_IDENTITY_AND_GRADUATION_SPEC.md`). Each satellite implements its slice of the dependent identity and sovereign graduation lifecycle.

### `iyou_home` — Dependent key derivation & export ceremony
- [ ] Implement child subkey derivation at deterministic path `m/iyou/dependent/<index>` (Ed25519, LE32 index encoding)
- [ ] Enforce isolation boundaries: child enclave holds leaf keypair only; parent enclave holds root seed, all derivation paths, and revocation authority
- [ ] Add RevocationTicket (`kind:9112`) issuance and DelegationToken (NIP-26) management in the parent vault
- [ ] Implement the Sovereign Graduation Ceremony: zero-loss key export (L1 primary + L2 burners) to a standalone child `iyou_home` instance
- [ ] Provision new root seed for graduated DIDs; republish DID document with `controller` flipped from parent to self
- [ ] Emit immutable graduation audit record (timestamp, new DID, export manifest)

### `iyou_idp` — OIDC claims schema
- [ ] Add `dep.*` claim namespace to the OIDC ID token and UserInfo payloads (the `DependentTokenSlot`): `bracket`, `wot_distance`, `parent_did`, `attestation_vc`, `issued_at`, `expires_at`, `revoked`
- [ ] Validate parent-DID-signed age-bracket VCs during token exchange; reject expired (`expires_at`) or revoked (`revoked: true`) attestations
- [ ] Enforce no-cleartext-DoB rule: never emit `birthDate` or equivalent PII in `dep.*` claims

### `iyou_wun` — Circle feed defaults & inbound DM WoT filters
- [ ] Apply `dep.wot_distance` inbound DM filter: WoT distance ≤ 1 for `U14`, ≤ 2 for `U14-U18`, no restriction for `ADULT`
- [ ] Apply `dep.bracket` feed defaults to the satellite circle feed (restricted to approved contacts for younger brackets)
- [ ] Implement Stage 2 peer-circle formation gated on age bracket
- [ ] Deliver NIP-04 encrypted DMs with an optional parent-visible connection audit log (DID + timestamp only, never content)

### `iyou_safe` & `iyou_talk` — Friction signaling & restorative routing
- [ ] Implement friction flag taxonomy (`FRIC-001` through `FRIC-005`) surfaced as `kind:9112` events from `iyou_safe`
- [ ] Map `iyou_safe` friction flags to `iyou_talk` COGS/POGS peer-support routing (never silent algorithmic shadowbanning)
- [ ] Enforce age-appropriate routing: `U14` → COGS (licensed) only; `U14-U18` → POGS or COGS based on severity
- [ ] Enforce parent transparency tiers: full reports for `U14`, severity-weighted summaries for `U14-U18`
- [ ] Archive (never silently delete) intervention records; support post-graduation purge on request

### `iyou_play` — (age-gated companion tasks)
- [ ] Read `dep.bracket` to assign age-appropriate team formation and competition categories

---

## 8. iyou_mobile (Mobile Enclave)

**Current:** Tauri 2 + React 19 mobile app. Counterpart to iyou_home.
**Planned:** Native Swift (iOS) / Kotlin (Android) with `did_rust` UniFFI bindings for optimal Secure Enclave performance.

### Features
- Barcode scanner (OIDC QR flow)
- Deep-link handling (universal links for OIDC callback)
- Secure storage (keychain integration)
- Conditional compilation: barcode scanner only on Android/iOS

### Key dependency
- `did_rust = { path = "../../did_rust" }` — local path, not yet pinned to a specific version

---

## 9. Coordination Protocol

### How cross-repo work flows
1. **Hub edits** `docs/satellite-coordination.md` first (ticketing index)
2. **Hub propagates** tasks to the satellite's `TODO.md`
3. **Satellite agent** picks up tasks from its local `TODO.md`
4. **Status flows back** — agent marks `[x]`, hub syncs the index

### Phase roadmap
- **Phase 2:** Ingress Refactoring & Framework Unification (Pure Tailwind CSS Migration)
- **Phase 3:** High-Performance Engine Upgrades (Native GEDCOM Parser)
- **Phase 4:** Multi-Platform Sovereign Core Integration (UniFFI, mobile handshakes)

### Key documents
| Document | Path | Purpose |
|:---|:---|:---|
| Onboarding script | `scripts/ecosystem_integration.py` | Automated 10-step integration for new apps |
| Regeneration script | `scripts/regenerate_all.py` | Regenerate all satellite templates in one run |
| Onboarding reference | `ONBOARD_APP.md` | Step-by-step onboarding guide |
| Master TODO | `omni_social/TODO.md` | Bird's-eye tracker |
| Coordination index | `docs/satellite-coordination.md` | Active tickets and registry |
| Long-term auth topology | `docs/ecosystem_shared/LONG_TERM_AUTH_TOPOLOGY.md` | 3-Tier cryptographic architecture blueprint |
| SWOT | `docs/strategy/SWOT.md` | Security analysis |
| Hardening roadmap | `docs/strategy/SECURITY_HARDENING.md` | SEC-001 through SEC-008 |
| PKCE audit | `docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md` | Phase 2 sign-off |
| Peer federation spec | `docs/OMNI_SOCIAL_PEER_FEDERATION_SPEC.md` | Canonical open peer federation & storage protocol spec |
| Dependent identity & graduation spec | `docs/specs/DEPENDENT_IDENTITY_AND_GRADUATION_SPEC.md` | Parent-stewarded dependents, age-bracket attestations, sovereign graduation, restorative intervention |
| Developer translation manual | `docs/DEVELOPER_TRANSLATION_MANUAL.md` | Authoritative developer translation manual & onboarding guide |
| Protocol spec | `docs/OMNI_SOCIAL_PROTOCOL_V2.md` | Canonical ecosystem spec |
| Notification SSOT spec | `docs/specs/NOTIFICATION_SSOT_SPEC.md` | Authoritative `iyou_noti` (`noti.iyou.me`, `:8032`, `blue` `#3B82F6`) ingest, Bell token auth, Focus Engine & drawer contract |

### Sync mechanism
```bash
cd ~/CODE_BASE/omni_social
python scripts/sync_ecosystem_specs.py
```
Propagates canonical specs to `docs/ecosystem_shared/` in all 17 target repos.

---

## 10. Getting Started

### New developer checklist
1. Clone all repos: `for repo in omni_social iyou_idp iyou_wun iyou_poly iyou_name iyou_hive iyou_ride dc_tech_website iyou_safe iyou_talk iyou_clar iyou_play iyou_blog iyou_draw iyou_life iyou_home did_rust iyou_mobile k3s_vm; do git clone <url> ~/CODE_BASE/$repo; done`
2. Read this guide
3. Read `omni_social/AGENT.md`
4. Read `omni_social/docs/satellite-coordination.md`
5. Check your target repo's `TODO.md` for open items
6. Check `docs/strategy/SECURITY_HARDENING.md` if working on auth or security

### Working on a satellite
1. Always generate templates from the hub — never hand-edit `_ecosystem_bar.html` or `_standard_header.html`
2. For new apps, use `python ecosystem_integration.py` from `omni_social/` (preferred)
3. For template-only updates, use `python generate_templates.py <slug> <color> --output-dir <path>` from `omni_social/`
3. After changes, check if the hub's `TODO.md` or `satellite-coordination.md` needs updating
4. Mark completed items with `[x]` in the satellite's `TODO.md`
5. Run `python scripts/sync_ecosystem_specs.py` to propagate spec updates across the fleet

### Working on security
1. Check the SEC ticket in `docs/strategy/SECURITY_HARDENING.md`
2. Check which repos are affected (most touch iyou_idp and iyou_home)
3. Coordinate with `did_rust` if touching serialization or DID resolution
4. Update the SEC ticket status when done

### Gitignore
- `*/did_rust/target/` — Rust build artifacts (excluded from tracking)

---

## 11. Quick Reference

### Ecosystem URLs
```
https://iyou.me          — idp
https://wun.iyou.me      — wun
https://poly.iyou.me     — poly
https://name.iyou.me     — name
https://hive.iyou.me     — hive
https://ride.iyou.me     — ride
https://dctech.iyou.me   — dctech
https://safe.iyou.me     — safe
https://talk.iyou.me     — talk
https://clar.iyou.me     — clar
https://play.iyou.me     — play
https://blog.iyou.me     — blog
https://help.iyou.me     — help
https://draw.iyou.me     — draw
https://life.iyou.me     — life
https://walk.iyou.me     — walk
https://stay.iyou.me     — stay
https://dev.iyou.me      — dev
https://spot.iyou.me     — spot
https://baba.iyou.me     — baba
https://chat.iyou.me     — chat
https://dine.iyou.me     — dine
https://show.iyou.me     — show
https://muse.iyou.me     — muse
https://hear.iyou.me     — hear
https://meet.iyou.me     — meet
```

*(Note: Color allocation `blue` is claimed for `chat` — Sovereign Messenger Hub & embeddable dock).*

### Ecosystem bar order (always this order — protocol order)
```
idp / wun / poly / name / hive / ride / dctech / safe / talk / clar / play / blog / help / draw / life / walk / stay / dev / spot / baba / chat / dine / show / muse / hear / meet
```

### Template files
```
_ecosystem_bar.html        — top slide-down bar with all 26 app links
_standard_header.html      — main header with auth state, branding, and theme toggle
_tailwind_safe_init.html   — Tailwind safe initialization (prevents runtime variable errors)
```

### Regenerating all satellites
```bash
cd ~/CODE_BASE/omni_social
for app in play:wun:name:safe:talk:chat:dine; do
  IFS=: read slug color <<< "$app"
   python scripts/generate_templates.py $slug $color --output-dir ~/CODE_BASE/iyou_$slug/templates/includes/
done

# React SPA (iyou_hive) — NOT generated; Layer 0/1 are TSX in frontend/src/components/layout/

# Django project repos
python scripts/generate_templates.py poly purple --output-dir ~/CODE_BASE/iyou_poly/apps/core/templates/includes/
python scripts/generate_templates.py ride lime --output-dir ~/CODE_BASE/iyou_ride/apps/core/templates/includes/
python scripts/generate_templates.py chat blue --output-dir ~/CODE_BASE/iyou_chat/templates/includes/
python scripts/generate_templates.py dine amber --output-dir ~/CODE_BASE/iyou_dine/templates/includes/

# Deep layout repos
python scripts/generate_templates.py clar emerald --output-dir ~/CODE_BASE/iyou_clar/apps/core/templates/core/includes/
python scripts/generate_templates.py dctech indigo --output-dir ~/CODE_BASE/dc_tech_website/apps/core/templates/core/includes/
python scripts/generate_templates.py blog sky --output-dir ~/CODE_BASE/iyou_blog/apps/core/templates/core/includes/
```
