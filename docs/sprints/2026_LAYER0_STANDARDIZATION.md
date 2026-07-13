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
- [ ] `iyou_safe`: Replace legacy "Matrix Links" string with "SOVEREIGN MESH:"
- [ ] `iyou_name`: Restore missing layout padding container (`pt-5`)
- [ ] `iyou_hive`: Deploy orange accent color integration
- [ ] `iyou_talk`: Deploy cyan accent color integration
- [ ] `iyou_ride`: Deploy lime accent color integration

---

## Satellites State Table

| Repo Path | Assigned Color | Build State | Verification Notes |
|-----------|---------------|-------------|-------------------|
| `~/CODE_BASE/iyou_poly/` | purple | Green | Violet/purple separation split complete. PKCE middleware integrated. |
| `~/CODE_BASE/iyou_wun/` | violet | Green | Legacy purple completely migrated to violet palette across all 5 key views. Standalone client-side PKCE middleware module integrated and tested. |
| `~/CODE_BASE/iyou_play/` | amber | Green | Reference implementation. Templates already generated. |
| `~/CODE_BASE/iyou_clar/` | emerald | Green | 51/51 tests passing. Zero inline style attributes remain. Static emerald inclusions integrated. |
| `~/CODE_BASE/iyou_hive/` | orange | Pending | Needs unique accent color deployment. |
| `~/CODE_BASE/iyou_talk/` | cyan | Pending | Needs unique accent color deployment. |
| `~/CODE_BASE/iyou_safe/` | rose | Pending | "Matrix Links" string still present. Color not yet applied. |
| `~/CODE_BASE/iyou_name/` | teal | Pending | Missing `pt-5` padding. Accent color not yet applied. |
| `~/CODE_BASE/iyou_ride/` | lime | Pending | Needs unique accent color deployment. |
| `~/CODE_BASE/dc_tech_website/` | indigo | Green | Include gating conditionals removed from layout DOM. Responsive key emoji token live. Inline config contains `xs: '360px'`. |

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
