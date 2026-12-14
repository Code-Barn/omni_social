# AGENT.md — omni_social Ecosystem Hub

## Purpose
This repo centralizes the iyou_ ecosystem standardization process. It provides:
- Canonical header templates (`_ecosystem_bar.html`, `_standard_header.html`)
- A generation script to create per-app template copies with correct accent colors
- An automated onboarding script (`scripts/ecosystem_integration.py`) that performs all 10 integration steps in one run
- Color inventory and conventions
- Satellite coordination via per-repo `TODO.md` files
- Security strategy and audit documentation

---

## Ecosystem Architecture

### 30-Satellite Ecosystem Roster (protocol order):
```
idp / link / wun / chat / meet / poly / name / hive / show / hear / clar / muse / ride / dctech / safe / talk / play / blog / help / draw / life / walk / stay / dev / spot / baba / dine / peer / noti / file
```

### Sovereign Hardware Enclaves (Top of Map / Native Bridge Cluster)
| Enclave | Stack | Role |
|:---|:---|:---|
| `iyou_home` | Tauri / Rust | Local Desktop Enclave — live `127.0.0.1:9001` bridge status & DID orchestrator |
| `iyou_mobile` | Swift / Kotlin | Pocket Enclaves (`iyou_mobile_swift` iOS / `iyou_mobile_kotlin` Android) |

### Supporting Projects & Shared Crates
| Repo | Stack | Role |
|:---|:---|:---|
| `did_rust` | Rust crate | Core DID library — shared by iyou_idp and iyou_home |
| `iyou_name_rust` | Rust + PyO3 | `iyou_chart_kernel` — family tree chart engine, Python bridge |

---

## Template System

### How it works
Each iyou_ app gets its own **static copy** of the header templates with the accent color hardcoded into Tailwind class names. Django template variables like `{{ accent_color }}` do NOT work here because Tailwind needs static class strings at build time.

### Generating templates for a new app
```bash
python scripts/generate_templates.py <slug> <color> --output-dir <path-to-app-includes>
```

### Full onboarding (recommended)
For complete ecosystem integration, use the automated script instead:
```bash
python scripts/ecosystem_integration.py <slug> <color> --repo-dir ~/CODE_BASE/iyou_<app>/ --description "Your app description"
```
This performs all 10 integration steps (register in hub scripts, generate templates, update docs, patch base.html/settings.py/urls.py) and generates a TODO.md in the target repo. See `ONBOARD_APP.md` for details.

Examples:
```bash
python scripts/generate_templates.py play amber --output-dir ~/CODE_BASE/iyou_play/templates/includes/
python scripts/generate_templates.py clar emerald --output-dir ~/CODE_BASE/iyou_clar/apps/core/templates/core/includes/
```

### Template locations vary by repo structure
- **Flat:** `templates/includes/` — play, wun, poly, name, safe, talk, help, draw, life, walk, stay, dev, spot, baba, link, chat, dine, show, muse, hear, meet, noti, file
- **Django project:** `apps/core/templates/includes/` — ride
- **Django project (deep):** `apps/core/templates/core/includes/` — clar, dc_tech_website, blog
- **React SPA:** `frontend/src/components/layout/` — hive
- **Tauri/Rust:** No templates — iyou_home, iyou_mobile (desktop/mobile enclaves)
- **Rust crate:** No templates — did_rust, iyou_name_rust (shared libraries)

---

## Color Conventions

Each ecosystem bar app gets a unique Tailwind color used in:
1. `_ecosystem_bar.html` — border and label text color
2. `_standard_header.html` — "iyou_" brand text and Sign In button

### Color assignments
| App | Color | Slug | Notes |
|:---|:---|:---|:---|
| iyou_idp | — | idp | System root. No accent color. |
| iyou_wun | violet | wun | Social Hub |
| iyou_poly | purple | poly | Ecosystem Core |
| iyou_name | teal | name | Genealogy Registry |
| iyou_hive | orange | hive | Legal Vault |
| iyou_ride | lime | ride | Transit Auction |
| dc_tech_website | indigo | dctech | Corporate Hardening |
| iyou_safe | rose | safe | Crisis Triage |
| iyou_talk | cyan | talk | Mental Support |
| iyou_clar | emerald | clar | Curated Ledger of Authority & Ranking (Dual-Theme Capricorn Crests) |
| iyou_play | amber | play | Athletics Master (reference implementation) |
| iyou_blog | sky | blog | Sovereign Publishing on Nostr |
| iyou_help | red | help | Help & Support |
| iyou_draw | fuchsia | draw | Visual Creation Studio |
| iyou_life | sky | life | Life Stories & Legacy |
| iyou_walk | green | walk | Pedestrian Mesh & Dog Walking Coordination |
| iyou_stay | yellow | stay | Hospitality & Accommodation |
| iyou_dev | zinc | dev | Developer Portal & API Docs |
| iyou_spot | pink | spot | Local Discovery & Recommendations |
| iyou_baba | blue | baba | Sovereign Sticker Vault |
| iyou_chat | blue | chat | Sovereign Messenger Hub & Standalone Dock (color claimed for chat) |
| iyou_dine | amber | dine | Sovereign Restaurant Operating System, 0% Take-Rate Settlement, Line-to-Floor Telemetry (`iyou-dine-satellite-client`, port `8028`, badge `RESTAURANT OS`) |
| iyou_show | rose | show | Zero-Custody Video Channel Indexer & Multi-Source Player (`iyou-show-satellite-client`, port `8029`, badge `VIDEO INDEX`) |
| iyou_muse | indigo | muse | Attribution-First Public Exhibition Gallery (`iyou-muse-satellite-client`, port `8030`, badge `EXHIBITION`) |
| iyou_hear | amber | hear | Sovereign Audio, Podcast & Value-for-Value Stream Router (`iyou-hear-satellite-client`, port `8031`, badge `AUDIO & V4V`) |
| iyou_meet | emerald | meet | Sovereign Video Conferencing & Physical Meetup Orchestration (`iyou-meet-satellite-client`, port `8018`, badge `VIDEO & RENDEZVOUS`) |
| iyou_link | violet | link | Sovereign Link Deck, Profile Projection & Universal Routing (ACTIVE Core Hub) |
| iyou_peer | teal | peer | Peer Advisory (1-on-1 practitioner mentorship, diagnostic audits & blueprint reviews) |
| iyou_noti | blue | noti | Cross-Ecosystem Notification Orchestrator & Focus Engine (`iyou-noti-satellite-client`, port `8032`, `#3B82F6` / `blue-500`, badge `NOTIFICATIONS`) |
| iyou_file | cyan | file | Sovereign File Vault (`https://file.iyou.me`, `iyou-file-satellite-client`, port `8033`, `#0891B2` cyan accent, zero-knowledge envelope encryption) |

### Available colors for new apps
`amber` `purple` `emerald` `rose` `cyan` `teal` `indigo` `blue` `pink` `orange` `lime` `violet` `fuchsia` `red` `green` `yellow` `zinc`

### Color rules
- No two apps share the same color
- Each app MUST have a unique accent color
- The color is applied to: border, "iyou_" text, Sign In button, ecosystem bar label

---

## Template anatomy

### Layer Stack (wired in base template)

| Layer | Element | Position | Top | z-index |
|:---|:---|:---|:---|:---|
| 0 | ecosystem bar | `fixed` | `0` | 9999 |
| 1 | standard header | normal flow | `0` (visible from 4px down) | auto |
| 2 | app header | `fixed` | `52px` | 50 |
| content | `<main>` | static | `pt-[108px]` | — |

Layer 0 auto-hides via `translate-y-[calc(100%-4px)]` — only 4px visible. Layer 1 sits in normal flow directly below it. Layer 2 is fixed at `52px` (4px bar + ~48px Layer 1). `<main>` clears all three at `108px`.

### `_ecosystem_bar.html`
- Fixed top bar that slides down on hover (shows 4px hint by default)
- Lists ecosystem satellites with `/` separators and quick-access `Map` button
- Current app is bolded: `text-white font-bold tracking-normal`
- All other links: `hover:text-white transition-colors duration-150`
- Label text uses the app's accent color
- Wrapped in `<div id="sovereign-ecosystem-topbar">`
- **Mobile Right-Edge Auxiliary Drawer & Dock CSS Contract (`STANDARD_UI_SPECIFICATION.md` §10.3 & §11):**
  - On `< 768px` viewports with `body.has-mobile-bottom-nav`, Layer 0 CSS suppresses **only** `#iyou-map-launcher` and `#iyou-chat-dock-bar` — never outer `#iyou-chat-dock` or `#iyou-chat-dock-panel` — so `iyou_chat`'s `dock_embed.js` stays mounted and slides out from the right edge (`z-index: 9995`, backdrop `9994`) when triggered by a satellite's mobile **CHAT** nav button (`window.IyouChatDock.toggle()`, configured with `data-mobile-bottom-offset`).
  - Notifications and Chat share the right viewport edge as a mutually exclusive drawer slot coordinated via `iyou:chat:state` and `iyou:chat:unread_update` (keeping the left edge clear for iOS Safari swipe-back).
  - When generating `slug == "chat"`, `_ecosystem_bar.html` hides `#iyou-map-launcher` so the bottom-left Map pill never overlaps `iyou_chat`'s bottom-left composer controls (`📎` / `🌟`).
  - `iyou_chat` is the sole user-facing messaging SSOT; `iyou_home` shelves its XMPP UI under Developer Tools (`Local XMPP Loopback Harness (:5222)`) while keeping `:5222` / `:9001` / `:9002` daemons active.

### Layer 0 Radial Ecosystem Map & Deep Linking
- **Gatehouse Anchor & Native Enclaves (Top of Map):**
  - `iyou_idp` (`https://iyou.me`) — Root identity gatekeeper.
  - Paired with sovereign enclave cluster: `iyou_home` (Desktop Enclave, live `127.0.0.1:9001` bridge status) and `iyou_mobile` Pocket Enclaves (`iyou_mobile_swift` / `iyou_mobile_kotlin`).
- **Core Hub (Center `(0, 0)`):** `link` (`https://link.iyou.me`, `ACTIVE`, `violet`) — federation `@handle` registrar, Link Deck & universal routing hub.
- **Inner Orbit (6 nodes, `R_inner = 105`):**
  - **Nucleus (Primary Comms Trio — 3 nodes):** `wun` (`210°`), `chat` (`330°`), `meet` (`90°`) with 120° Y-spokes to Core.
  - **Ring 1 (Core Services Trio — 3 nodes):** `poly` (`270°`), `name` (`150°`), `hive` (`30°`) interleaved in the 60° gaps.
- **Ring 2 (Cardinal Creativity Cross — 4 nodes):** North `show` (`270°`), East `hear` (`0°`), South `clar` (`90°`), West `muse` (`180°`).
- **Ring 3 (Specialized Satellites — Outer Orbit — 16 nodes):** `ride`, `dctech`, `safe`, `talk`, `play`, `blog`, `help`, `draw`, `life`, `walk`, `stay`, `dev`, `spot`, `baba`, `dine`, `peer`.
- **Deep-Link Protocol & Post-Auth Integration:**
  - Standard URL parameter: `?map=open` (with optional `&focus=<slug>` or `#map`).
  - Automatically opens the map drawer, focuses and inspects target node (if valid), records discovery in `localStorage.iyou_ecosystem_map_seen`, and cleans query parameters immediately via `window.history.replaceState`.
  - Seamlessly hooked into post-authentication landing redirects in `iyou_idp` (`_get_default_wun_landing_url()`) and `iyou_wun` (`PKCEOIDCAuthenticationCallbackView.success_url`).
  - Auto-exported to React/Vite satellite `iyou_hive` via `scripts/generate_templates.py export_hive_registry()` into `frontend/src/data/ecosystemRegistry.generated.ts`.

### `_standard_header.html`
- Sticky header with `backdrop-blur-sm` translucent bar
- `iyou_` branding with accent-colored suffix + app name
- Authenticated state: green pulse dot + username (truncatechars:24) + Sign Out
- Unauthenticated state: amber dot + "Sovereign Key Required" + Sign In button
- Sign In button uses the app's accent color
- Theme toggle button (`#theme-toggle`) with sun/moon SVG icons
- Dual auth check: `user.is_authenticated or request.user.is_authenticated`
- Dark mode via `dark:` Tailwind variants + `{slug}_theme` localStorage persistence

---

## Satellite Coordination

Each satellite repo has a `TODO.md` in its root, orchestrated from this central hub.

### Protocol
1. Edit tasks in `docs/satellite-coordination.md` first
2. Propagate to the satellite's `TODO.md` by editing the file directly
3. Agents in each repo pick up tasks from their local `TODO.md`
4. Status updates flow back: agent marks `[x]` in local TODO, hub syncs the index

### Key documents
- `docs/ECOSYSTEM_CANONICAL_ROSTER.md` — canonical SSOT roster (app names, URLs, colors, rings, statuses, `descriptor` taglines, `mission` subtitles); auto-generated from `ECOSYSTEM_CATALOG`
- `docs/ENGINEERING_WORKFLOW.md` — canonical engineering lifecycle, Rule 0 single-repo invariant & subsystem extraction protocol
- `scripts/ecosystem_integration.py` — automated onboarding script (all 10 steps in one run)
- `ONBOARD_APP.md` — step-by-step onboarding reference
- `docs/satellite-coordination.md` — ticketing index and active coordinations
- `TODO.md` — master bird's-eye tracker
- `docs/OMNI_SOCIAL_PEER_FEDERATION_SPEC.md` — canonical open peer federation & storage protocol spec
- `docs/specs/SOVEREIGN_ENCLAVE_CORE_SPEC.md` — canonical sovereign enclave contract (`OMNI-ENCLAVE-SPEC-V1`) across `iyou_home`, `iyou_mobile_swift`, and `iyou_mobile_kotlin`
- `docs/specs/ENCLAVE_VISUAL_LANGUAGE_SPEC.md` — canonical sovereign enclave visual language spec (`OMNI-ENCLAVE-UI-V1`) across `iyou_home`, `iyou_mobile_swift`, and `iyou_mobile_kotlin`
- `docs/specs/MOBILE_STRATEGY_AND_EXPANSIVE_ROADMAP.md` — two-tier mobile & PWA strategy (`OMNI-MOBILE-STRATEGY-V1`), permanent coexistence policy, and deferred collapsible Sovereign Browser / unified comms roadmap (Stages 0–3)
- `docs/specs/NOTIFICATION_SSOT_SPEC.md` — cross-ecosystem Notification SSOT (`OMNI-NOTI-SSOT-V1`): `iyou_noti` (`noti.iyou.me`, `:8032`, `blue` `#3B82F6`), Path A Nostr worker, Path B `iyou_notify.py` HTTP ingest, Dual Egress Auth, Focus Engine lanes, and L0 fail-closed / L1–L2+ persona partitioning
- `docs/DEVELOPER_TRANSLATION_MANUAL.md` — developer translation manual & onboarding guide
- `docs/strategy/SWOT.md` — information security SWOT analysis
- `docs/strategy/SECURITY_HARDENING.md` — prioritized security roadmap (SEC-001 through SEC-008)
- `docs/strategy/ECOSYSTEM_VISION_AND_DUAL_ENTITY_CHARTER.md` — ecosystem vision, dual-entity architecture & brand charter
- `docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md` — PKCE Phase 2 audit
- `docs/sprints/2026_LAYER0_STANDARDIZATION.md` — sprint ledger

### Canonical Copy & Template SSOT Invariant
1. **Sole source of truth:** `omni_social/scripts/generate_templates.py` (`ECOSYSTEM_CATALOG` and `ENCLAVE_CATALOG`) is the only authoritative source for every app name, URL, accent color, ring position, lifecycle status, uppercase `descriptor` tagline, and `mission` description. The generated `docs/ECOSYSTEM_CANONICAL_ROSTER.md` (propagated to `docs/ecosystem_shared/` in every repo) is the readable canonical copy for agents.
2. **Canonical copy is immutable to agents:** Never alter, reword, shorten, "improve", or paraphrase any `descriptor` or `mission` string without an explicit word-for-word user instruction. These strings are user-owned canonical copy.
3. **No satellite template hand-edits:** Satellite agents must never hand-edit `_ecosystem_bar.html`, `_standard_header.html`, `_footer.html`, `_persona_enclave.html`, or `_tailwind_safe_init.html`. Read `docs/ecosystem_shared/ECOSYSTEM_CANONICAL_ROSTER.md` for canonical metadata instead.

**Central update runbook (only path for approved changes):**
```bash
cd ~/CODE_BASE/omni_social
# 1. Edit ECOSYSTEM_CATALOG in scripts/generate_templates.py (the sole source of truth).
# 2. Regenerate all 25 satellite templates + this roster + the hive registry:
.venv/bin/python scripts/regenerate_all.py
# 3. Propagate the roster into docs/ecosystem_shared/ across all repositories:
.venv/bin/python scripts/sync_ecosystem_specs.py
```

### Single-Repo Prompting Rule (Rule 0)
All agent tasks must be framed and executed strictly per-repository. IDE agents (BigPickle / Antigravity) operate exclusively within the physical boundaries of a single workspace repository working tree. Prompts generated by architects or multi-satellite threads must NEVER target multiple repositories simultaneously; all cross-repo initiatives must be decomposed into strictly isolated, repo-labeled prompts executed sequentially. Consult `docs/ENGINEERING_WORKFLOW.md` for the mandatory 5-stage mesh development loop.

---

## Known issues / migration needed

### Resolved
- [x] **pt-5 phantom padding** — removed from `_standard_header.html`, regenerated across all 10 repos (2026-07-13)
- [x] **Ecosystem bar separator** — `/` now appears before `__SLUG__` in generator, not after (2026-07-13)
- [x] **PKCE Phase 2** — all satellites verified secretless (2026-07-13)

### Open
1. **iyou_name** — Ecosystem bar gap drift caused by Bootstrap CSS interfering with Tailwind `gap-4`. Needs scoped reset: `#sovereign-ecosystem-topbar a, #sovereign-ecosystem-topbar span { margin: 0; padding: 0; }`
2. **iyou_name** — Bootstrap→Tailwind migration evaluation (potential, not committed)
3. **iyou_clar** — Uses inline CSS instead of Tailwind classes. Needs conversion.
4. **dc_tech_website** — ✅ Resigned. Header regenerated via `generate_templates.py` (indigo).
5. **iyou_blog** — 🟡 Onboarding. CDN tailwind (Rule 7), secret present (Rule 2), generic OIDC backend (needs PKCE migration).
6. **iyou_draw** — 🟡 Onboarding. Needs PKCE migration, static Tailwind CSS, secret stripping.

### Security (see `docs/strategy/SECURITY_HARDENING.md`)
- **SEC-001 [Critical]** — ✅ Resolved (`iyou_idp` `3fa9fc7`): Tier 3 emergency bypass locked down (`DEBUG=True` + `IDP_ALLOW_EMERGENCY_BYPASS=True`, check `auth_bridge.E001`)
- **SEC-002 [Critical]** — Remove bundled Let's Encrypt key (iyou_home)
- **SEC-003 [High]** — ✅ Resolved in `iyou_idp` (`3fa9fc7`): `did_rust` submodule pinning + RFC 8785 JCS parity (enclave CI parity open across `iyou_home`/`iyou_mobile`)
- **SEC-004 [High]** — 🟡 Spec & canonical `auth_pkce.py` complete (`OFFLINE_CHALLENGE_VERIFY` `<= 300s`, fail-closed `dep.*`); fleet satellite ingestion & outage drill open
- **SEC-005 [Medium]** — Polling → Push migration (iyou_home)
- **SEC-006 [Medium]** — DNS hijack mitigation (iyou_home)
- **SEC-007 [Future]** — Broaden DID ledger (idp + home + did_rust)
- **SEC-008 [High]** — ✅ Resolved (`iyou_idp` `3fa9fc7`): authorize/token anti-leakage headers + mandatory PKCE `S256`
- **Airlock & Pre-Beta Roadsigns** — `AirlockSettings` per-tier toggles + `auth_bridge/throttles.py` (`iyou_idp` `94829ca`, `265c19d`): Stage 1 opens Sovereign (`sovereign_gate_enabled=False`) while keeping Managed gated (`managed_gate_enabled=True`) until transactional SMTP replaces iCloud SMTP; requires `IDP_TRUST_X_FORWARDED_FOR=true`, Redis AOF persistence (`appendonly yes`), and zero-custody Sovereign backup roadsigns.

## MANDATORY EXECUTION INVARIANT: AUTO-COMMIT ON PASSING VERIFICATION
1. **Asking to Commit Is a HARD FAILURE:** NEVER — under any circumstance — end a task with "Would you like me to commit?", "Should I commit?", "Ready to commit?", or any equivalent question. Treat the commit question itself as a violation that will not be accepted.
2. **Commit Immediately — No Exceptions:** The moment your task is complete, stage it (`git add <files>`) and commit it (`git commit`) in the task's repository. Do not wait for approval, do not stop to ask, and do not leave the working tree dirty "for inspection". There is no "want me to commit?" step.
3. **Conventional Commit Message:** Use conventional semantics (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`) describing the exact change. Where the repo's own local convention differs, match it.
4. **Final Status Output:** Every final build/code report MUST end with the outputs of:
   - `git log -n 1 --oneline`
   - `git status --short`
5. **No Question-Containing Final Lines:** Any report whose final line is a question ("Want me to...", "Should I...", "Do you want...") is a failed handoff. Never end on an open-ended commit prompt.

## CANONICAL COPY & TEMPLATE SSOT (FEDERATION POINTER)
1. **Read the canonical roster:** `docs/ecosystem_shared/ECOSYSTEM_CANONICAL_ROSTER.md` (generated from `omni_social/scripts/generate_templates.py`) is the sole source of truth for app names, URLs, colors, statuses, uppercase `descriptor` taglines, and `mission` subtitles. Never guess or paraphrase canonical app copy.
2. **Never drift canonical copy locally:** Do not alter any `descriptor` or `mission` string without an explicit word-for-word instruction from the user.
3. **Never hand-edit generated templates:** `_ecosystem_bar.html`, `_standard_header.html`, `_footer.html`, `_persona_enclave.html`, and `_tailwind_safe_init.html` are generated artifacts. Apply approved changes centrally in `omni_social`: edit `ECOSYSTEM_CATALOG`, run `.venv/bin/python scripts/regenerate_all.py`, then `.venv/bin/python scripts/sync_ecosystem_specs.py`.

## ZERO-CAMELCASE BRAND INVARIANT (STRICT)
1. **The CamelCase brand form is STRICTLY BANNED:** a lowercase `i` immediately followed by an uppercase `Y` (written `i` + `You`) must never appear in any UI copy, template, generated artifact, source string, config, spec, or documentation anywhere in the federation.
2. **Always use lowercase:** `iyou`, `iyou_`, or `iyou.me` — for example `iyou_ Federation Map`, `iyou_ ecosystem`, `iyou_clar`, `iyou_wun`, `iyou_idp`, `iyou_home`, `iyou_mobile`, `iyou_hive`.
3. **Preserve valid lowercase identifiers:** `https://iyou.me`, `wss://...`, cryptographic prefixes, and external third-party identifiers are unaffected.
4. **Never re-introduce the banned form centrally:** fixes belong in `omni_social/scripts/generate_templates.py`, then propagate with `.venv/bin/python scripts/regenerate_all.py` and `.venv/bin/python scripts/sync_ecosystem_specs.py`.
