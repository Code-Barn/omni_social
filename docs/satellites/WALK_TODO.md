# TODO — iyou_walk

**Pedestrian Mesh & Dog Walking Coordination**
**Color:** `green` (Forest Green `#16A34A`)
**Domain:** `walk.iyou.me`
**Dev Port:** `8015`
**Client ID:** `walk-satellite-client`
**Status:** 🟡 Onboarding

---

## Layer 0 — Ecosystem Bar

- [ ] Generate `_ecosystem_bar.html` via `generate_templates.py walk green`
- [ ] Generate `_standard_header.html` via `generate_templates.py walk green`
- [ ] Wire layer stack in `base.html`: ecosystem bar → standard header → app header → `<main>`
- [ ] Compile Tailwind CSS to `static/css/output.css`

## Layer 1 — PKCE Authentication

- [ ] Copy `templates/utils/auth_pkce.py` from `omni_social`
- [ ] Wire `PKCEAuthenticationBackend` in `settings.py` `AUTHENTICATION_BACKENDS`
- [ ] Add OIDC routes to `config/urls.py` (authorize, callback, logout)
- [ ] Set `OIDC_RP_CLIENT_ID = "walk-satellite-client"` in settings
- [ ] Set `OIDC_RP_SCOPES = "openid profile email"` in settings
- [ ] Set `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")` in settings
- [ ] Set `SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"` in settings
- [ ] Set `ADMIN_DID` in settings
- [ ] Strip `OIDC_RP_CLIENT_SECRET` — satellite must be public client
- [ ] Test full OIDC login/logout flow against iyou_idp

## Layer 2 — App-Specific

- [ ] Define pedestrian mesh data models
- [ ] Implement dog walking coordination features
- [ ] Set up route/path tracking infrastructure
- [ ] Design walk scheduling and matching system

## Docs

- [ ] Create `AGENT.md` at repo root
- [ ] Create `README.md` at repo root
- [ ] Create `docs/DEVELOPER_GUIDE.md`
- [ ] Run `sync_ecosystem_specs.py` to populate `docs/ecosystem_shared/`

## Compliance Checklist

### Layer 0
- [ ] `_ecosystem_bar.html` generated (not hand-edited)
- [ ] Correct accent color (`green`) renders on bar border
- [ ] All 16 app links present in protocol order
- [ ] Bar is fixed to top, auto-hides, reveals on hover

### Layer 1
- [ ] `_standard_header.html` generated (not hand-edited)
- [ ] Accent color `green` matches assigned color
- [ ] Auth state renders correctly (logged in vs logged out)
- [ ] Sign Out links to `{% url 'oidc_logout' %}`
- [ ] Sign In links to `{% url 'oidc_authentication_init' %}`

### Auth — 9 Rules
- [ ] Rule 1: `SECURE_PROXY_SSL_HEADER` in settings
- [ ] Rule 1ext: No `window.open()` or popup auth
- [ ] Rule 2: Backend inherits `auth.Backend`, no `OIDC_RP_CLIENT_SECRET`
- [ ] Rule 3: Callback overrides `get_backend_kwargs()`, not `get()`
- [ ] Rule 4: `get_or_create(username=sub)` — no email lookup
- [ ] Rule 5: `path("oidc/logout/", OIDCLogoutView.as_view(), name="oidc_logout")` in urls
- [ ] Rule 6: No `ws://127.0.0.1:9001` — use `wss://home.iyou.me:9001`
- [ ] Rule 7: No `cdn.tailwindcss.com` — use pre-compiled static CSS
- [ ] Rule 8: Vendor converse.js, bootstrap locally — no hotlinked CDNs
- [ ] Rule 9: Backend inherits from `auth.Backend` (MRO includes `ModelBackend`)

## Deployment (k3s_vm)

- [x] Helm chart scaffolded at `apps/iyou-walk/`
- [x] Deploy script at `scripts/deploy-walk-remote.sh`

---

### 🗄️ Database & Storage Persistence (Phase 3 Prep)
- [ ] **SQLite hostPath Persistence / PostgreSQL Migration:** The current Helm chart runs with local SQLite. For long-term persistence across pod restarts on K3s, either mount a hostPath volume at `/var/lib/k3s-data/iyou-walk/` for `db.sqlite3` or add a PostgreSQL sidecar container (matching `apps/iyou-name/` or `apps/iyou-poly/`).
- [ ] **Seed Demo Strides:** Add an idempotent management command (`seed_demo_beacons.py`) to populate initial local and pack walk examples for new visitors.

### 🛡️ Cross-Ecosystem Interop (Phase 3 & 4 Roadmap)
- [ ] **`iyou_safe` Web-of-Trust (WoT) Bridge:** Hook `_compute_trust_score(responder_did, host_did)` into `Safe Stride` beacons to enforce a maximum graph trust distance (≤ 2) for night walks.
- [ ] **Transient XMPP/OMEMO Coordination Rooms:** Auto-generate temporary session JIDs (`walk_{uuid[:12]}@iyou.me`) for encrypted coordinate chat when two users agree to stride together.
- [ ] **Blossom (BUD-01) Media & Route Profiles:** Add image upload attachments for dog profiles and GPX/GeoJSON loop attachments hashed to Blossom.
- [ ] **Nostr Relay Gossiping:** Broadcast active beacons as ephemeral NIP-01/Kind 30023 events across distributed relays.
