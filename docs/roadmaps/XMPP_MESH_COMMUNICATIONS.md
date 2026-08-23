# XMPP Mesh Communications — Technical Roadmap

**Status**: Cataloged for next active iteration (post-PKCE rollout)
**Last Updated**: 2026-07-12
**Depends On**: iyou_idp PKCE rollout (Option A — active), Prosody XMPP server on port 5222

---

## 1. Converse.js Nodeprep Address Fix

### Root Cause

Raw decentralized identity strings — specifically `did:key:z6Mk...` — contain colons (`:`) that violate XMPP JID localpart rules defined in XEP-0106 and RFC 7622 (XMPP Address Format). XMPP JIDs undergo **nodeprep** (SASLprep / stringprep) normalization, and colons are not permitted in the localpart of a bare JID. When Converse.js receives a JID like `did:key:z6Mk...@iyou.me`, the XMPP library rejects it during connection handshake.

### Architectural Mandate

All applications must map the user's raw, unadorned `nostr_pubkey_hex` character string as the XMPP JID localpart. The DID is **never** used directly as an XMPP identifier.

By default the **Level 1 Public Persona** key is used (`derivation_index = 1` per `PROJECT_ZERO_SPEC.md` §3). Level 0 Anchor keys MUST NOT be mapped to JIDs (air-gap invariant); Level 2+ burner keys MAY be used for contextual rooms only.

**Identity resolution chain:**

```
Django User.username (DID: "did:key:z6Mk...")
        │
        ▼
did_to_pubkey()  →  base64url-decode multibase, extract last 32 bytes
        │
        ▼
Nostr hex pubkey (64-char hex, e.g. "3bf0c63fcb9346...")
        │
        ▼
XMPP JID = "{hex_pubkey}@{domain}"
```

**JID format:**

| Component | Value | Example |
|-----------|-------|---------|
| Localpart | `nostr_pubkey_hex` (64-char lowercase hex) | `3bf0c63fcb93463e57750e69...` |
| Domain (Level 1 — managed) | `iyou.me` | `3bf0c63f...@iyou.me` |
| Domain (Level 2 — sovereign) | `127.0.0.1` | `3bf0c63f...@127.0.0.1` |

**Why hex survives nodeprep:** 64-character lowercase hex strings (`[0-9a-f]`) pass through SASLprep/XMPP nodeprep unchanged. No additional escaping or mapping is required.

### Reference Implementation

`iyou_wun/apps/core/views.py` — `ChatView.get_context_data()`:

```python
user_pubkey = did_to_pubkey(self.request.user.username)
context["user_pubkey"] = user_pubkey  # 64-char hex
context["user_did"] = self.request.user.username  # original DID

if level == "1":
    context["xmpp_domain"] = "iyou.me"
    context["xmpp_ws_url"] = "wss://xmpp.iyou.me:5222/xmpp-websocket"
else:
    context["xmpp_domain"] = "127.0.0.1"
    context["xmpp_ws_url"] = "wss://home.iyou.me:5222/xmpp-websocket"
```

`iyou_wun/templates/chat.html` — Converse.js init:

```javascript
jid: '{{ user_pubkey }}@{{ xmpp_domain }}',
```

### Migration Requirement for Satellite Apps

Any satellite app that exposes a chat interface must:

1. Import or replicate `did_to_pubkey()` from `iyou_wun/apps/core/views.py`
2. Construct JIDs as `{hex_pubkey}@{domain}` — never `did:key:...@{domain}`
3. Store the original DID separately in session context (`user_did`) for OIDC/identity operations

---

## 2. Cross-App Coordinate Streaming (iyou_wun ↔ iyou_ride)

### Integration Overview

An active `RideRequest` in `iyou_ride` provisions a **transient XMPP MUC room** that serves as an end-to-end encrypted coordinate feed between rider and driver. The room JID is a short-lived token scoped to the ride session.

### Lookup Path

```
RideRequest (iyou_ride)
    │
    ├── ride_id: UUID
    ├── rider_did: str
    ├── driver_did: str (assigned on acceptance)
    └── xmpp_room_jid: str  ← transient, generated per ride
            │
            ▼
    iyou_wun ChatView
        │
        ├── MUC room join via Converse.js
        ├── Occupant JIDs: {rider_hex}@domain, {driver_hex}@domain
        └── Coordinate payload: NIP-59 Gift Wrap events
```

### Transient Room JID Specification

| Field | Format | Lifetime |
|-------|--------|----------|
| Room localpart | `ride_{uuid4_hex[:12]}` | Duration of active ride |
| Room domain | `{xmpp_domain}` (same as user JIDs) | — |
| Full JID | `ride_a1b2c3d4e5f6@iyou.me` | Destroyed on ride completion/cancellation |

### Split-Screen Mobile Viewport

The driver's telemetry deck renders a split-screen layout:

```
┌─────────────────────────┐
│  Map / Route View       │  ← Leaflet/MapLibre (top 60%)
├─────────────────────────┤
│  Coordinate Feed        │  ← Converse.js MUC (bottom 40%)
│  rider: "41.40338,2.174"│
│  driver: "41.40410,2.175"│
└─────────────────────────┘
```

- Coordinate messages are NIP-59 Gift Wrapped Nostr events sent as MUC chat messages
- Payload format: `{ "lat": 41.40338, "lng": 2.17400, "ts": 1720828800 }`
- Room is configured as **anonymous** (no participant disclosure beyond JIDs)
- Room is **non-persistent** (Prosody `muc_history_length = 0`)

### Prosody Room Configuration

```lua
-- Prosody module config for transient ride rooms
muc_room_default_options = {
    persist_room = false;       -- destroy on last occupant
    history_length = 0;         -- no message archive
    anonymous = true;           -- hide real JIDs from participants
    must_change_subject = false;
}
```

---

## 3. Converse.js Configuration Directives

### Host-meta Discovery Suppression

Converse.js, by default, attempts to discover XMPP connection methods via `/.well-known/host-meta` and `host-meta` XML files before connecting. In our architecture this is unnecessary (we connect directly to a known endpoint) and produces console noise and failed HTTP requests.

**Mandate:** All chat template initializations must embed `discover_connection_methods: false` natively.

### Full Canonical Configuration

From `iyou_wun/templates/chat.html`:

```javascript
converse.initialize({
    // Transport: WebSocket-only, no BOSH fallback
    bosh_service_url: undefined,
    websocket_url: '{{ xmpp_ws_url }}',

    // Identity: hex pubkey as JID localpart
    jid: '{{ user_pubkey }}@{{ xmpp_domain }}',
    password: '{{ xmpp_password }}',
    authentication: 'login',

    // Session: ephemeral, no persistent storage
    keepalive: false,
    persistent_store: 'session',

    // UI: fullscreen, minimal chrome
    view_mode: 'fullscreen',
    auto_login: true,
    show_controlbox_by_default: true,
    hide_muc_panel: true,
    allow_logout: false,
    sticky_controlbox: true,

    // Network: suppress host-meta discovery, force direct WS
    discover_connection_methods: false,

    // Theme
    theme: 'light',
});
```

### Key Settings Reference

| Setting | Value | Purpose |
|---------|-------|---------|
| `bosh_service_url` | `undefined` | Explicitly disable BOSH transport |
| `websocket_url` | `wss://{host}:5222/xmpp-websocket` | Direct WebSocket endpoint |
| `discover_connection_methods` | `false` | Suppress host-meta lookup spam |
| `persistent_store` | `session` | Ephemeral — no IndexedDB persistence |
| `keepalive` | `false` | Disconnect on tab close |
| `hide_muc_panel` | `true` | Hide MUC panel (available for ride rooms via programmatic join) |
| `allow_logout` | `false` | Session managed by Django/OIDC, not Converse.js |

### CSS Overrides

```css
#conversejs { height: calc(100vh - 57px); }
.converse-chatrooms, .converse-chatboxes { max-width: 100% !important; }
```

The 57px offset accounts for the ecosystem bar (36px) + standard header (~21px).

### WebSocket Endpoint by Sovereignty Level

| Level | Domain | WebSocket URL | TLS |
|-------|--------|---------------|-----|
| 1 — Managed | `xmpp.iyou.me` | `wss://xmpp.iyou.me:5222/xmpp-websocket` | Let's Encrypt via Traefik |
| 2 — Sovereign | `127.0.0.1` | `wss://home.iyou.me:5222/xmpp-websocket` | `iyou_home` self-signed cert |

---

## 4. Future Work

- [ ] Implement `did_to_pubkey()` as a shared utility in `omni_social/templates/utils/` so satellite apps don't duplicate the conversion logic
- [ ] Add `xmpp_room_jid` field to `RideRequest` model in `iyou_ride`
- [ ] Build Converse.js MUC room join/leave API for ride coordinate streaming
- [ ] Implement NIP-59 Gift Wrap encoding for coordinate payloads
- [ ] Design driver-side split-screen mobile viewport template
- [ ] Configure Prosody `muc_history_length = 0` for transient rooms
- [ ] Add `discover_connection_methods: false` to all satellite chat templates (currently only `iyou_wun` has it)
