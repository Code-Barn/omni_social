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

---

## Satellite Status at a Glance

| App | Color | Layer 0 | Layer 1 | Open Items |
|:---|:---|:---|:---|:---|
| iyou_idp | — | ✅ | ✅ | — |
| iyou_wun | violet | ✅ | ✅ | — |
| iyou_poly | purple | ✅ | ✅ | — |
| iyou_name | teal | ✅ | ✅ | Ecosystem bar gap drift (Bootstrap interference), Bootstrap→Tailwind eval (potential) |
| iyou_hive | orange | ✅ | ✅ | — |
| iyou_ride | lime | ✅ | ✅ | — |
| dc_tech_website | indigo | ✅ | ✅ | — |
| iyou_safe | rose | ✅ | ✅ | — |
| iyou_talk | cyan | ✅ | ✅ | — |
| iyou_clar | emerald | ✅ | ✅ | — |
| iyou_play | amber | ✅ | ✅ | — |

---

## Backlog

- [ ] **iyou_name — ecosystem bar gap drift:** Bootstrap CSS interferes with Tailwind `gap-4`. Scoped reset needed.
- [ ] **iyou_name — Bootstrap→Tailwind migration:** Potential. Not committed. Pending decision.
- [ ] **iyou_safe — "SOVEREIGN MESH:" label confirmed** in generated bar. Verify no residual "Matrix Links" string in local templates.

---

## Future Sprints

- **Layer 2:** iyou_home Tauri/Rust enclave integration
- **Layer 3:** Cross-app session continuity and OIDC token refresh

---
