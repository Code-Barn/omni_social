# Security Hardening Roadmap

**Source:** Derived from `docs/strategy/SWOT.md` third-party audit
**Last updated:** 2026-07-13
**Status:** Active — items tracked across satellite TODOs

---

## Priority 1 — Critical (Active)

| ID | Item | Target Repo | Status | SWOT Ref |
|:---|:---|:---|:---|:---|
| SEC-001 | **Tier 3 Emergency Bypass lockdown** — Auto-executing bypass accepts auth via nonce match without cryptographic signature. Must require manual hard infrastructure flag (e.g., env var `ALLOW_EMERGENCY_BYPASS=true` at deploy time), not runtime auto-fallback. | iyou_idp | Open | Weakness #1 |
| SEC-002 | **Remove bundled Let's Encrypt private key** — `production.key` embedded via `env!()` in iyou_home binary. Replace with ephemeral, locally-generated self-signed certs trusted via local CA authority. | iyou_home | Open | Weakness #2 |

## Priority 2 — High

| ID | Item | Target Repo | Status | SWOT Ref |
|:---|:---|:---|:---|:---|
| SEC-003 | **did_rust submodule pinning** — Enforce commit-hash alignment between `iyou_idp/crates/did_rust/` and `iyou_home/libs/did_rust/` via CI check or git submodule lock. Prevent silent serialization drift. | iyou_idp, iyou_home | Open | Weakness #3 |
| SEC-004 | **Central SPOF mitigation** — Investigate offline-capable auth fallback (e.g., cached OIDC tokens with short TTL, or local challenge verification via iyou_home when iyou_idp is unreachable). | iyou_idp, iyou_home | Open | Threat #3 |

## Priority 3 — Medium

| ID | Item | Target Repo | Status | SWOT Ref |
|:---|:---|:---|:---|:---|
| SEC-005 | **Polling → Push migration** — Replace 1-second HTTP polling in iyou_home and mobile verification loops with WebSocket or SSE push model. Reduces attack window for challenge-replay. | iyou_home | Open | Opportunity #2 |
| SEC-006 | **DNS hijacking mitigation** — Evaluate certificate pinning or mTLS for `wss://home.iyou.me:9001` to prevent loopback traffic interception by malicious local processes. | iyou_home | Open | Threat #1 |

## Priority 4 — Low / Future

| ID | Item | Target Repo | Status | SWOT Ref |
|:---|:---|:---|:---|:---|
| SEC-007 | **Broaden DID ledger** — Activate `did:web` and `did:ethr` validation in `did_rust` for enterprise interop. | iyou_idp, iyou_home | Future | Opportunity #3 |
| SEC-008 | **Rogue extension defense** — Evaluate PKCE `nonce` binding to browser fingerprint or use of `Redirect_mode=web_modal` to reduce extension interception surface. | iyou_idp | Future | Threat #2 |

---

## Completed

| ID | Item | Completed | Notes |
|:---|:---|:---|:---|
| SEC-PKCE | **PKCE secretless ingress** — All 10 satellites verified. Eliminates plaintext client secret storage. | 2026-07-13 | See `docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md` |
