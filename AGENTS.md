# AGENTS.md - omni_social Ecosystem Standardization

## Purpose
This repo centralizes the iyou_ ecosystem standardization process. It provides:
- Canonical header templates (`_ecosystem_bar.html`, `_standard_header.html`)
- A generation script to create per-app template copies with correct accent colors
- Color inventory and conventions

## Template System

### How it works
Each iyou_ app gets its own **static copy** of the header templates with the accent color hardcoded into Tailwind class names. Django template variables like `{{ accent_color }}` do NOT work here because Tailwind needs static class strings at build time.

### Generating templates for a new app
```bash
python generate_templates.py <slug> <color> --output-dir <path-to-app-includes>
```

Example:
```bash
python generate_templates.py play amber --output-dir ~/CODE_BASE/iyou_play/templates/includes/
python generate_templates.py clar emerald --output-dir ~/CODE_BASE/iyou_clar/apps/core/templates/core/includes/
```

### Template locations vary by repo structure
- Flat: `templates/includes/` (iyou_play, iyou_wun, iyou_hive, iyou_name, iyou_safe, iyou_talk)
- Django project: `apps/core/templates/includes/` (iyou_poly, iyou_ride)
- Django project (deep): `apps/core/templates/core/includes/` (iyou_clar, dc_tech_website)

## Color Conventions

Each app gets a unique Tailwind color used in:
1. `_ecosystem_bar.html` - border and label text color
2. `_standard_header.html` - "iyou_" brand text and Sign In button

### Current color assignments
| App | Color | Slug | Notes |
|-----|-------|------|-------|
| iyou_poly | purple | poly | Ecosystem Core |
| iyou_wun | violet | wun | Social Hub |
| iyou_play | amber | play | Athletics Master (reference) |
| iyou_clar | emerald | clar | Directory Ledger (inline CSS debt) |
| iyou_hive | orange | hive | Legal Vault |
| iyou_talk | cyan | talk | Mental Support |
| iyou_safe | rose | safe | Crisis Triage ("Matrix Links" → "SOVEREIGN MESH:") |
| iyou_name | teal | name | Genealogy Registry (missing `pt-5`) |
| iyou_ride | lime | ride | Transit Auction |
| dc_tech_website | indigo | dctech | Corporate Hardening (missing unauth block) |
| iyou_idp | — | idp | Identity Provider (no accent — system root) |

### Available colors for new apps
`amber` `purple` `emerald` `rose` `cyan` `teal` `indigo` `blue` `pink` `orange` `lime` `sky` `violet` `fuchsia`

### Color rules
- No two apps should share the same color
- Each app MUST have a unique accent color
- The color is applied to: border, "iyou_" text, Sign In button, ecosystem bar label

## Template anatomy

### `_ecosystem_bar.html`
- Fixed top bar that slides down on hover (shows 4px hint by default)
- Lists all ecosystem apps with `/` separators
- Current app is bolded: `text-white font-bold tracking-normal`
- All other links: `hover:text-white transition-colors duration-150`
- Label text uses the app's accent color

### `_standard_header.html`
- White/dark header with `iyou_` branding + app name
- Authenticated state: green pulse dot + username + Sign Out
- Unauthenticated state: amber dot + "Sovereign Key Required" + Sign In button
- Sign In button uses the app's accent color
- Dark mode support via `dark:` Tailwind variants

## Known issues / migration needed
1. **iyou_clar**: Uses inline CSS instead of Tailwind classes. Needs conversion.
2. **dc_tech_website**: Missing the signed-out state in `_standard_header.html` (no "Sovereign Key Required" + Sign In).
3. **iyou_safe**: Ecosystem bar label says "Matrix Links" instead of "SOVEREIGN MESH:".
4. **iyou_name**: Missing `pt-5` on `_standard_header.html`.
5. **Apps using purple**: wun, hive, name, safe, poly, talk, ride, dctech need unique colors.

## Ecosystem app links (11-App Absolute Roster — protocol order)
All apps link to these in the ecosystem bar:
- `idp` - https://iyou.me
- `wun` - https://wun.iyou.me
- `poly` - https://poly.iyou.me
- `name` - https://name.iyou.me
- `hive` - https://hive.iyou.me
- `ride` - https://ride.iyou.me
- `dctech` - https://dctech.iyou.me
- `safe` - https://safe.iyou.me
- `talk` - https://talk.iyou.me
- `clar` - https://clar.iyou.me
- `play` - https://play.iyou.me
