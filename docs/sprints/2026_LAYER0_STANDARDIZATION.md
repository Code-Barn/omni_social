# Layer 0 & Layer 1 Standardization Sprint

**Initiated**: 2026-07-12
**Status**: Active
**Scope**: Ecosystem-wide header layout consistency, accent color deployment, structural debt retirement, 11-App Absolute Roster enforcement

---

## Definitive Color Assignment Map

| App | Accent Color | Role |
|-----|-------------|------|
| iyou_poly | `purple` | Ecosystem Core |
| iyou_wun | `violet` | Social Hub |
| iyou_play | `amber` | Athletics Master |
| iyou_clar | `emerald` | Directory Ledger |
| iyou_hive | `orange` | Legal Vault |
| iyou_talk | `cyan` | Mental Support |
| iyou_safe | `rose` | Crisis Triage |
| iyou_name | `teal` | Genealogy Registry |
| iyou_ride | `lime` | Transit Auction |
| dc_tech_website | `indigo` | Corporate Hardening |
| iyou_idp | — | Identity Provider (system root — no accent) |

### 11-App Absolute Roster Protocol
**Immutable sequence:** idp / wun / poly / name / hive / ride / dctech / safe / talk / clar / play

---

## Structural Track Matrix

### Layer 0 — Canonical Template Refactors

- [x] `_ecosystem_bar.html`: Advanced fluid mobile scaling refactor — **Done 2026-07-12**
  - Fixed height panel (`h-9`), flex layout, `overflow-x-auto whitespace-nowrap scrollbar-none snap-x` on link list
  - All links `shrink-0 snap-start`, separators `shrink-0`
- [x] `_ecosystem_bar.html`: 11-App Absolute Roster migration — **Done 2026-07-13**
  - All 11 apps now present in protocol order: idp / wun / poly / name / hive / ride / dctech / safe / talk / clar / play
  - Added `clar` and `play` to the fixed link list
  - `generate_templates.py` ECOSYSTEM_LINKS array updated to full 11-app roster
- [x] `_standard_header.html`: Extreme sub-375px breakpoint text truncation loop — **Done 2026-07-12**
  - `hidden xs:inline` hides `iyou_` prefix below 360px
  - Unauthenticated: pulsing amber dot + 🔑 (all sizes) + `hidden sm:inline` "Sovereign Key Required" text
  - Dynamic sizing: `text-[10px] sm:text-xs text-neutral-400`

### Layer 1 — Per-App Integration

- [x] `iyou_clar`: Purge inline CSS debt, integrate static emerald inclusions — **Done 2026-07-12**
  - 51/51 tests passing. Zero inline style attributes remain.
- [x] `iyou_wun` / `iyou_poly`: Migrate purple baseline tags to violet/purple separation split — **Done 2026-07-12**
  - Legacy purple completely migrated to violet palette across all 5 key views. Standalone client-side PKCE middleware module integrated and tested.
- [x] `dc_tech_website`: Inject missing unauthenticated key status block — **Done 2026-07-12**
  - Include gating conditionals removed from layout DOM. Responsive key emoji token live. Inline config contains `xs: '360px'`.
- [x] `iyou_safe`: Replace legacy "Matrix Links" string with "SOVEREIGN MESH:" — **Done 2026-07-13**
  - PKCE ingress verified: `apps/core/auth_pkce.py` with split session keys (`_pkce_verifier`, `_pkce_state`, `_pkce_ts`), 300s TTL.
- [x] `iyou_name`: Restore missing layout padding container (`pt-5`) — **Done 2026-07-13**
  - PKCE ingress verified: `PkceAuthMixin` framework with `oidc_states` dict, 300s prune cycle.
- [x] `iyou_hive`: Deploy orange accent color integration — **Done 2026-07-13**
  - PKCE ingress verified: `PKCEVerifierCleanupMiddleware` with dual session keys (`_pkce_cv`/`_pkce_ts`), 128-char verifier, 300s TTL.
- [x] `iyou_talk`: Deploy cyan accent color integration — **Done 2026-07-13**
  - PKCE ingress verified: `PKCEVerifierCleanupMiddleware` with nested dict session (`_pkce_cv: {verifier, ts}`), 300s TTL.
- [x] `iyou_ride`: Deploy lime accent color integration — **Done 2026-07-13**
  - PKCE ingress verified: `auth_pkce.py` crypto utils + `views_oidc.py` views, 600s scavenger cycle, `oidc_states` dict.

---

## Satellites State Table

| Repo Path | Assigned Color | Build State | Verification Notes |
|-----------|---------------|-------------|-------------------|
| `~/CODE_BASE/iyou_poly/` | purple | Green | Violet/purple separation split complete. PKCE: `apps/accounts/utils/auth_pkce.py`, `oidc_states` dict with `code_verifier`/`nonce`/`added_on`, manual TTL cleanup. |
| `~/CODE_BASE/iyou_wun/` | violet | Green | Legacy purple migrated to violet. PKCE: `apps/core/auth_pkce.py`, `pkce_code_verifier` session key, standard library OIDC include. |
| `~/CODE_BASE/iyou_play/` | amber | Green | Reference implementation. Standard `mozilla_django_oidc` defaults. Templates generated. |
| `~/CODE_BASE/iyou_clar/` | emerald | Green | 51/51 tests passing. PKCE: `apps/core/auth_pkce.py`, zero-secret `PKCEAuthenticationBackend`, `PkceAuthMixin`-style `oidc_states` management. |
| `~/CODE_BASE/iyou_hive/` | orange | Green | PKCE: `apps/core/auth_pkce.py`, 128-char verifier, `PKCEVerifierCleanupMiddleware` with `_pkce_cv`/`_pkce_ts` dual keys, 300s TTL. |
| `~/CODE_BASE/iyou_talk/` | cyan | Green | PKCE: `apps/core/auth_pkce.py`, nested dict session (`_pkce_cv: {verifier, ts}`), `PKCEVerifierCleanupMiddleware` in stack, 300s TTL. |
| `~/CODE_BASE/iyou_safe/` | rose | Green | PKCE: `apps/core/auth_pkce.py`, split session keys (`_pkce_verifier`/`_pkce_state`/`_pkce_ts`), inline `requests.post` token exchange, 300s TTL. |
| `~/CODE_BASE/iyou_name/` | teal | Green | PKCE: `apps/core/auth_pkce.py`, `PkceAuthMixin` with `oidc_states` dict, 300s prune cycle, `provision_user_from_claims()`. |
| `~/CODE_BASE/iyou_ride/` | lime | Green | PKCE: `apps/core/auth_pkce.py` crypto utils + `core/views_oidc.py` views, `oidc_states` dict, 600s scavenger cycle. |
| `~/CODE_BASE/dc_tech_website/` | indigo | Green | Standard `mozilla_django_oidc` defaults. Include gating removed, responsive key emoji live. |

---

## Generation Commands

Once canonical templates are updated with the final color set, regenerate per-app copies:

```bash
python3 generate_templates.py poly purple --output-dir ~/CODE_BASE/iyou_poly/templates/includes/
python3 generate_templates.py wun violet --output-dir ~/CODE_BASE/iyou_wun/templates/includes/
python3 generate_templates.py play amber --output-dir ~/CODE_BASE/iyou_play/templates/includes/
python3 generate_templates.py clar emerald --output-dir ~/CODE_BASE/iyou_clar/apps/core/templates/core/includes/
python3 generate_templates.py hive orange --output-dir ~/CODE_BASE/iyou_hive/templates/includes/
python3 generate_templates.py talk cyan --output-dir ~/CODE_BASE/iyou_talk/templates/includes/
python3 generate_templates.py safe rose --output-dir ~/CODE_BASE/iyou_safe/templates/includes/
python3 generate_templates.py name teal --output-dir ~/CODE_BASE/iyou_name/templates/includes/
python3 generate_templates.py ride lime --output-dir ~/CODE_BASE/iyou_ride/templates/includes/
python3 generate_templates.py dctech indigo --output-dir ~/CODE_BASE/dc_tech_website/apps/core/templates/core/includes/
```

---

## Mass Out-bound Build Manual

### Flat Repos (`templates/includes/`)

```bash
python3 generate_templates.py play amber --output-dir ~/CODE_BASE/iyou_play/templates/includes/
python3 generate_templates.py wun violet --output-dir ~/CODE_BASE/iyou_wun/templates/includes/
python3 generate_templates.py hive orange --output-dir ~/CODE_BASE/iyou_hive/templates/includes/
python3 generate_templates.py name teal --output-dir ~/CODE_BASE/iyou_name/templates/includes/
python3 generate_templates.py safe rose --output-dir ~/CODE_BASE/iyou_safe/templates/includes/
python3 generate_templates.py talk cyan --output-dir ~/CODE_BASE/iyou_talk/templates/includes/
```

### Django Project Repos (`apps/core/templates/includes/`)

```bash
python3 generate_templates.py poly purple --output-dir ~/CODE_BASE/iyou_poly/apps/core/templates/includes/
python3 generate_templates.py ride lime --output-dir ~/CODE_BASE/iyou_ride/apps/core/templates/includes/
```

### Deep Django Repos (`apps/core/templates/core/includes/`)

```bash
python3 generate_templates.py clar emerald --output-dir ~/CODE_BASE/iyou_clar/apps/core/templates/core/includes/
python3 generate_templates.py dctech indigo --output-dir ~/CODE_BASE/dc_tech_website/apps/core/templates/core/includes/
```

---

## Phase 2 Completion Log

**2026-07-13** — PKCE Secretless Ingress Rollout: **COMPLETE**

All 11 satellite applications verified against the 11-App Absolute Roster Protocol.

| Milestone | Status | Timestamp |
|:---|:---|:---|
| Layer 0 canonical templates (ecosystem bar + standard header) | Complete | 2026-07-12 |
| 11-App roster migration (clar + play added) | Complete | 2026-07-13 |
| Color assignment parity (all 10 non-root apps unique) | Complete | 2026-07-13 |
| PKCE Phase 2 sign-off (all satellites green) | Complete | 2026-07-13 |
| Audit matrix documented (`docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md`) | Complete | 2026-07-13 |
| Remove `pt-5` from canonical `_standard_header.html`, regenerate all repos | Complete | 2026-07-13 |

---

## Ingress Lifecycle Hardening Sprint

**Initiated**: 2026-07-13
**Status**: Validated and Tested
**Scope**: Post-deployment debug of login reload loops and HTTP 500 crashes across relying party satellites

### Validated Resolutions

| App | Fix | Root Cause | Validated |
|:---|:---|:---|:---|
| iyou_poly | Three-tier claims resolution loop + dirty-flag elevation | Missing claims in callback → reload loop | Yes |
| iyou_name | Username pinned to `sub` claim, env-based DID lookup | Username from wrong claim → identity mismatch | Yes |
| dc_tech_website | `filter_users_by_claims` overridden to `username=did` | `email__iexact` fallback → unique constraint violation | Yes |
| iyou_ride | SessionMiddleware repositioned to index 2 | Middleware load order → session AttributeError | Yes |
| iyou_safe | `try/except requests.RequestException` guard on back-channel | Unhandled connection drop → HTTP 500 crash | Yes |
| iyou_hive | Session container override line removed | Cross-thread state loss → intermittent auth failure | Yes |

Full audit details: `docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md` (Section 4)

---

## Ecosystem Bar Deployment Confirmation

**2026-07-13** — Master 11-App ecosystem switcher bar array fully pushed and tested across all nodes.

The canonical `_ecosystem_bar.html` template with the full protocol-order roster (`idp / wun / poly / name / hive / ride / dctech / safe / talk / clar / play`) is deployed and verified in all 10 rendering satellite repos. `iyou_idp` (system root) does not render the ecosystem bar.

| App | Bar Path | Link Count | Color | Status |
|:---|:---|:---|:---|:---|
| iyou_wun | `templates/includes/_ecosystem_bar.html` | 11 | violet | Deployed |
| iyou_poly | `apps/core/templates/includes/_ecosystem_bar.html` | 11 | purple | Deployed |
| iyou_name | `templates/includes/_ecosystem_bar.html` | 11 | teal | Deployed |
| iyou_hive | `templates/includes/_ecosystem_bar.html` | 11 | orange | Deployed |
| iyou_ride | `apps/core/templates/includes/_ecosystem_bar.html` | 11 | lime | Deployed |
| dc_tech_website | `apps/core/templates/core/includes/_ecosystem_bar.html` | 11 | indigo | Deployed |
| iyou_safe | `templates/includes/_ecosystem_bar.html` | 11 | rose | Deployed |
| iyou_talk | `templates/includes/_ecosystem_bar.html` | 11 | cyan | Deployed |
| iyou_clar | `apps/core/templates/core/includes/_ecosystem_bar.html` | 11 | emerald | Deployed |
| iyou_play | `templates/includes/_ecosystem_bar.html` | 11 | amber | Deployed |

---

**Sprint status:** All Layer 0, Layer 1, and Ingress Lifecycle Hardening items resolved. No outstanding debt.
**Next phase:** Layer 2 — iyou_home Tauri/Rust enclave integration + security hardening (SEC-001 through SEC-008).
