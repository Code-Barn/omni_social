# Master TODO — omni_social Ecosystem Hub

**Last synced:** 2026-07-13

---

## Cross-Repo Infrastructure

- [x] 11-App Absolute Roster enforced across all templates and docs — **Done 2026-07-13**
- [x] `generate_templates.py` updated: ECOSYSTEM_LINKS to 11 apps, separator fix, snap-start/shrink-0 classes — **Done 2026-07-13**
- [x] Canonical `_ecosystem_bar.html` — all 11 apps in protocol order — **Done 2026-07-13**
- [x] Canonical `_standard_header.html` — `pt-5` removed, regenerated across all repos — **Done 2026-07-13**
- [x] PKCE Phase 2 sign-off — all satellites verified green — **Done 2026-07-13**
- [x] Audit matrix documented (`docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md`) — **Done 2026-07-13**
- [x] Satellite coordination system launched (`docs/satellite-coordination.md` + per-repo `TODO.md`) — **Done 2026-07-13**
- [x] Ingress Lifecycle Hardening — login reload loops and HTTP 500 crashes resolved across 6 satellites — **Done 2026-07-13**
- [x] Ecosystem bar full deployment — 11-app switcher bar verified across all 10 rendering nodes — **Done 2026-07-13**

---

## Satellite Status at a Glance

| App | Color | Layer 0 | Layer 1 | Open Items |
|:---|:---|:---|:---|:---|
| iyou_idp | — | ✅ | ✅ | SEC-001: Tier 3 emergency bypass lockdown |
| iyou_wun | violet | ✅ | ✅ | — |
| iyou_poly | purple | ✅ | ✅ | — |
| iyou_name | teal | ✅ | ✅ | Ecosystem bar gap drift, Bootstrap→Tailwind eval (potential) |
| iyou_hive | orange | ✅ | ✅ | — |
| iyou_ride | lime | ✅ | ✅ | — |
| dc_tech_website | indigo | ✅ | ✅ | — |
| iyou_safe | rose | ✅ | ✅ | — |
| iyou_talk | cyan | ✅ | ✅ | — |
| iyou_clar | emerald | ✅ | ✅ | — |
| iyou_play | amber | ✅ | ✅ | — |
| iyou_home | — | — | ✅ | SEC-002: Remove bundled Let's Encrypt key, SEC-005: Push migration, SEC-006: DNS hijack mitigation |
| **Supporting** | | | | |
| did_rust | — | — | — | SEC-003: Submodule alignment enforcement |
| iyou_mobile | — | — | — | SEC-003: did_rust path dependency pinning, SEC-006: Secure storage surface audit |
| iyou_name_rust | — | — | — | ImageMagick CVE patching, PyO3 bridge health |

---

## Backlog

### Layout / UI
- [ ] **iyou_name — ecosystem bar gap drift:** Bootstrap CSS interferes with Tailwind `gap-4`. Scoped reset needed.
- [ ] **iyou_name — Bootstrap→Tailwind migration:** Potential. Not committed. Pending decision.
- [ ] **iyou_safe — "SOVEREIGN MESH:" label confirmed** in generated bar. Verify no residual "Matrix Links" string in local templates.

### Security (see `docs/strategy/SECURITY_HARDENING.md` for full roadmap)
- [ ] **SEC-001 [Critical] — Tier 3 emergency bypass lockdown** (iyou_idp): Auto-executing bypass accepts auth via nonce match without cryptographic signature. Require manual infrastructure flag, not runtime auto-fallback.
- [ ] **SEC-002 [Critical] — Remove bundled Let's Encrypt key** (iyou_home): `production.key` embedded via `env!()`. Replace with ephemeral self-signed certs.
- [ ] **SEC-003 [High] — did_rust submodule pinning** (iyou_idp + iyou_home + did_rust + iyou_mobile): Enforce commit-hash alignment via CI to prevent silent serialization drift.
- [ ] **SEC-004 [High] — Central SPOF mitigation** (iyou_idp + iyou_home): Investigate offline-capable auth fallback when iyou_idp is unreachable.
- [ ] **SEC-005 [Medium] — Polling → Push migration** (iyou_home): Replace 1-second HTTP polling with WebSocket/SSE push.
- [ ] **SEC-006 [Medium] — DNS hijack mitigation** (iyou_home): Evaluate certificate pinning for `wss://home.iyou.me:9001`.
- [ ] **SEC-007 [Future] — Broaden DID ledger** (iyou_idp + iyou_home): Activate `did:web` and `did:ethr` validation.
- [ ] **SEC-008 [Future] — Rogue extension defense** (iyou_idp): Evaluate nonce binding or `web_modal` redirect mode.

---

## Future Sprints

- **Layer 2:** iyou_home Tauri/Rust enclave integration
- **Layer 2:** Security hardening (SEC-001 through SEC-008) — see `docs/strategy/SECURITY_HARDENING.md`
- **Layer 3:** Cross-app session continuity and OIDC token refresh

---
