# Sovereign Mesh Asset Inventory & Infrastructure Matrix

**Authoritative Hub:** `omni_social`  
**Classification:** Canonical Infrastructure & Asset Register  
**Last Updated:** 2026-09-27  

---

## 1. Overview & Protocol Integrity Scope

This document serves as the authoritative inventory of all public apex domains, satellite subdomains, canonical code repositories, cryptographic boundaries, and operational service endpoints comprising the `iyou_` sovereign mesh ecosystem.

---

## 2. DNS, Apex Domains & Satellite Endpoints

### 2.1 Apex & Infrastructure Roots
| Domain | Role | Target Architecture | TLS / Network Protocol |
|:---|:---|:---|:---|
| `iyou.me` | Ecosystem Root / Identity Provider (`iyou_idp`) | Django OIDC Provider | HTTP/2, Let's Encrypt TLS |
| `home.iyou.me` | Desktop Enclave Bridge (`iyou_home`) | Tauri / Rust Localhost Bridge | WSS / TLS Port 9001 |
| `relay.iyou.me` | Nostr Wire Mesh Relay | Rust Nostr Relay Engine | WSS / HTTP/2 |
| `chat.iyou.me` | XMPP Decentralized Messaging | Prosody XMPP Daemon | STARTTLS / TLS |
| `keys.iyou.me` | Sovereign Key Storage & Escrow | Vaultwarden Backend | HTTPS / Sealed Secret |
| `k3s.iyou.me` | Kubernetes Management & Telemetry | K3s Cluster Ingress | Traefik TLS Reverse Proxy |

### 2.2 Satellite Endpoints (20-App Ecosystem Roster)
| # | Subdomain | Repository | Dev Port | Accent Color | Primary Semantic Domain |
|:---|:---|:---|:---|:---|:---|
| 1 | `iyou.me` | `iyou_idp` | 8000 | `purple` | System Root & Sovereign Identity Provider |
| 2 | `wun.iyou.me` | `iyou_wun` | 8001 | `violet` | Social Hub & Personal Enclave |
| 3 | `poly.iyou.me` | `iyou_poly` | 8002 | `purple` | Consensus Engine & Governance |
| 4 | `name.iyou.me` | `iyou_name` | 8003 | `teal` | Genealogy Registry & Family Lineage |
| 5 | `hive.iyou.me` | `iyou_hive` | 8004 | `orange` | Legal Evidence Vault & Proof Storage (React SPA) |
| 6 | `ride.iyou.me` | `iyou_ride` | 8005 | `lime` | Sovereign Transit Auction & Dispatch |
| 7 | `dctech.iyou.me` | `dc_tech_website` | 8006 | `indigo` | Corporate Hardening & Engineering Portal |
| 8 | `safe.iyou.me` | `iyou_safe` | 8007 | `rose` | Crisis Triage & Key Recovery |
| 9 | `talk.iyou.me` | `iyou_talk` | 8008 | `cyan` | Peer Counseling & Encrypted Comms |
| 10 | `clar.iyou.me` | `iyou_clar` | 8009 | `emerald` | Verification & Directory Ledger |
| 11 | `play.iyou.me` | `iyou_play` | 8010 | `amber` | Athletics Master & Sports League Management |
| 12 | `blog.iyou.me` | `iyou_blog` | 8012 | `sky` | Sovereign Censorship-Resistant Publishing |
| 13 | `help.iyou.me` | `iyou_help` | 8014 | `red` | Support, Documentation & Ecosystem Guides |
| 14 | `draw.iyou.me` | `iyou_draw` | 8011 | `fuchsia` | Collaborative Canvas & Visual Creation |
| 15 | `life.iyou.me` | `iyou_life` | 8013 | `sky` | Legacy Archive & Life Stories |
| 16 | `walk.iyou.me` | `iyou_walk` | 8015 | `green` | Pedestrian Mesh & Walking Coordination |
| 17 | `stay.iyou.me` | `iyou_stay` | 8017 | `yellow` | Sovereign Hospitality & Spaces |
| 18 | `dev.iyou.me` | `iyou_dev` | 8018 | `zinc` | Developer Portal & Mesh Documentation |
| 19 | `spot.iyou.me` | `iyou_spot` | 8019 | `pink` | Geolocation Discovery & Local Events |
| 20 | `baba.iyou.me` | `iyou_baba` | 8016 | `blue` | Sovereign Sticker Vault, Discovery Index & Curation Foundry |

---

## 3. Canonical Code Repositories

### 3.1 Coordination Hub & Protocols
- `omni_social`: Central standardization hub, canonical template generator (`scripts/generate_templates.py`), specification propagation matrix (`scripts/sync_ecosystem_specs.py`), and ecosystem coordination indices.

### 3.2 Cryptographic Core & Enclaves
- `did_rust`: Native Rust cryptographic crate handling Ed25519, Secp256k1, NIP-01/NIP-26 signatures, and deterministic subkey derivation.
- `iyou_home`: Tauri 2 / Rust local desktop enclave providing cryptographic signing over port 9001 and local profile anchoring.
- `iyou_mobile`: Tauri 2 / React mobile counterpart with camera barcode scanner and secure enclave storage.

### 3.3 Satellite Applications
- All 20 application codebases (`iyou_idp` through `iyou_baba`) hosted under local standard path `~/CODE_BASE/`.

### 3.4 Infrastructure & Orchestration
- `k3s_vm`: K3s cluster deployment definitions, Helm charts, Traefik ingress routes, Vault secret manifests, and Let's Encrypt TLS automation.

---

## 4. Satellite Status & Verification Registry

| Repository | Primary Domain | Local Port | Auth Model | Status | Key Notes |
|:---|:---|:---|:---|:---|:---|
| `iyou_idp` | `iyou.me` | 8000 | System Root OIDC | ✅ Operational | Authoritative Identity Root |
| `iyou_wun` | `wun.iyou.me` | 8001 | PKCE Secretless | ✅ Operational | Golden Reference SSR |
| `iyou_poly` | `poly.iyou.me` | 8002 | PKCE Secretless | ✅ Operational | Consensus Engine |
| `iyou_name` | `name.iyou.me` | 8003 | PKCE Secretless | ✅ Operational | Genealogy Registry |
| `iyou_hive` | `hive.iyou.me` | 8004 | PKCE / DRF Token | 🟢 Operational | Flagship React 19 Headless SPA |
| `iyou_ride` | `ride.iyou.me` | 8005 | PKCE Secretless | ✅ Operational | Transit Auction |
| `dc_tech_website` | `dctech.iyou.me` | 8006 | PKCE Secretless | ✅ Operational | Corporate Hardening |
| `iyou_safe` | `safe.iyou.me` | 8007 | PKCE Secretless | ✅ Operational | Crisis Triage |
| `iyou_talk` | `talk.iyou.me` | 8008 | PKCE Secretless | ✅ Operational | Peer Support |
| `iyou_clar` | `clar.iyou.me` | 8009 | PKCE Secretless | ✅ Operational | Directory Ledger |
| `iyou_play` | `play.iyou.me` | 8010 | PKCE Secretless | ✅ Operational | Athletics Master |
| `iyou_blog` | `blog.iyou.me` | 8012 | PKCE Secretless | 🟡 Onboarding | Sovereign Publishing |
| `iyou_help` | `help.iyou.me` | 8014 | PKCE Secretless | ✅ Operational | Help & Support |
| `iyou_draw` | `draw.iyou.me` | 8011 | PKCE Secretless | 🟡 Onboarding | Canvas & Visual Studio |
| `iyou_life` | `life.iyou.me` | 8013 | PKCE Secretless | 🟢 Operational | Life Stories & Legacy |
| `iyou_walk` | `walk.iyou.me` | 8015 | PKCE Secretless | 🟡 Onboarding | Pedestrian Mesh |
| `iyou_stay` | `stay.iyou.me` | 8017 | PKCE Secretless | 🟡 Onboarding | Sovereign Hospitality |
| `iyou_dev` | `dev.iyou.me` | 8018 | PKCE Secretless | 🟡 Onboarding | Developer Portal |
| `iyou_spot` | `spot.iyou.me` | 8019 | PKCE Secretless | 🟡 Onboarding | Local Discovery |
| `iyou_baba` | `baba.iyou.me` | 8016 | PKCE Secretless | 🟢 Operational | Sovereign Sticker Vault & Curation Foundry |
