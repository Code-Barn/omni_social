# omni_social — Sovereign Mesh Orchestration Hub

Central standardization, protocol coordination, and template generation hub for the **20-application `iyou_` sovereign mesh ecosystem**.

---

## 1. Ecosystem Topology & Protocol Roster

The sovereign mesh consists of 20 integrated applications operating in strict protocol order:

```
idp / link / wun / chat / meet / poly / name / hive / show / hear / clar / muse / ride / dctech / safe / talk / play / blog / help / draw / life / walk / stay / dev / spot / baba / dine / peer / noti / file
```

| # | Application | Domain | Repo | Stack | Accent Color | Primary Semantic Domain | Status |
|:--|:---|:---|:---|:---|:---|:---|:---|
| 1 | `iyou_idp` | `https://iyou.me` | `iyou_idp` | Django | — | Identity Provider & OIDC Root | ✅ Hardened |
| 2 | `iyou_wun` | `https://wun.iyou.me` | `iyou_wun` | Django | `violet` | Social Hub & Personal Enclave | ✅ Operational |
| 3 | `iyou_poly` | `https://poly.iyou.me` | `iyou_poly` | Django | `purple` | Consensus Engine & Governance | ✅ Operational |
| 4 | `iyou_name` | `https://name.iyou.me` | `iyou_name` | Django / Bootstrap | `teal` | Genealogy Registry & Family Lineage | ✅ Operational |
| 5 | `iyou_hive` | `https://hive.iyou.me` | `iyou_hive` | React 19 SPA / DRF | `orange` | Legal Evidence Vault (Headless SPA) | 🟢 Operational |
| 6 | `iyou_ride` | `https://ride.iyou.me` | `iyou_ride` | Django | `lime` | Sovereign Transit Auction | ✅ Operational |
| 7 | `dc_tech_website` | `https://dctech.iyou.me` | `dc_tech_website` | Django | `indigo` | Corporate Hardening & Engineering | ✅ Operational |
| 8 | `iyou_safe` | `https://safe.iyou.me` | `iyou_safe` | Django | `rose` | Crisis Triage & Key Recovery | ✅ Operational |
| 9 | `iyou_talk` | `https://talk.iyou.me` | `iyou_talk` | Django | `cyan` | Mental Support & P2P Comms | ✅ Operational |
| 10 | `iyou_clar` | `https://clar.iyou.me` | `iyou_clar` | Django | `emerald` | Verification & Directory Ledger | ✅ Operational |
| 11 | `iyou_play` | `https://play.iyou.me` | `iyou_play` | Django | `amber` | Athletics Master & Sports Leagues | ✅ Operational |
| 12 | `iyou_blog` | `https://blog.iyou.me` | `iyou_blog` | Django | `sky` | Sovereign Publishing on Nostr | 🟡 Onboarding |
| 13 | `iyou_help` | `https://help.iyou.me` | `iyou_help` | Django | `red` | Support, Documentation & Guides | ✅ Operational |
| 14 | `iyou_draw` | `https://draw.iyou.me` | `iyou_draw` | Django | `fuchsia` | Collaborative Canvas Studio | 🟡 Onboarding |
| 15 | `iyou_life` | `https://life.iyou.me` | `iyou_life` | Django | `sky` | Legacy Archive & Life Stories | 🟢 Operational |
| 16 | `iyou_walk` | `https://walk.iyou.me` | `iyou_walk` | Django | `green` | Pedestrian Mesh & Walking | 🟡 Onboarding |
| 17 | `iyou_stay` | `https://stay.iyou.me` | `iyou_stay` | Django | `yellow` | Sovereign Hospitality & Spaces | 🟡 Onboarding |
| 18 | `iyou_dev` | `https://dev.iyou.me` | `iyou_dev` | Django | `zinc` | Developer Portal & Mesh Docs | 🟡 Onboarding |
| 19 | `iyou_spot` | `https://spot.iyou.me` | `iyou_spot` | Django | `pink` | Local Discovery & Geolocation | 🟡 Onboarding |
| 20 | `iyou_baba` | `https://baba.iyou.me` | `iyou_baba` | Django | `blue` | Sovereign Sticker Vault & Foundry | 🟢 Operational (PKCE Secretless) |
| 21 | `iyou_file` | `https://file.iyou.me` | `iyou_file` | Django 6.1 / Blossom | `cyan` (`#0891B2`) | Sovereign File Vault (`iyou-file-satellite-client`, `:8033`) | ✅ ACTIVE |

---

## 2. Architectural Layers

```
Layer 4  —  Multi-Platform Sovereign Core (UniFFI, mobile handshakes)
Layer 3  —  Cross-app features (session continuity, token refresh)
Layer 2  —  App-specific features (per-repo)
Layer 1  —  Application Brand & Sovereign Identity Header (_standard_header.html)
Layer 0  —  Sovereign Ecosystem Bar (_ecosystem_bar.html)
```

- **Layer 0 (`_ecosystem_bar.html`)**: Contrast-inverted top drawer exposing the 20-app navigation stream, 4px lip pull handle, and geographic scope preservation.
- **Layer 1 (`_standard_header.html`)**: Canonical application header featuring the enlarged brand squircle (`w-11 h-11 sm:w-12 sm:h-12`), dynamic brandmark descriptor pill vs. geographic scope capsule interchange, persona enclave, and theme toggle.
- **Layer 2 (`_nav.html`)**: App-specific sub-nav ribbon conforming to the `max-w-7xl` width contract.

---

## 3. Tooling & Automation

- **`scripts/generate_templates.py`**: Generates canonical Layer 0 and Layer 1 partials for any satellite.
- **`scripts/regenerate_all.py`**: Fleet-wide template regeneration across all 18 SSR satellite codebases.
- **`scripts/sync_ecosystem_specs.py`**: Propagates authoritative specifications to `docs/ecosystem_shared/` across all 24 local repositories.
