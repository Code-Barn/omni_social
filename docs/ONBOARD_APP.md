# ONBOARD_APP.md — Ecosystem Onboarding & Standardization

**Canonical reference for integrating a new app into the iyou_ sovereign mesh.**
**Maintained by:** `omni_social` (central hub)
**Last updated:** 2026-07-21

---

## Overview

Every app joining the iyou_ ecosystem must satisfy two enforcement layers managed by `omni_social`:

| Layer | Component | Owner | Purpose |
|:---|:---|:---|:---|
| **Layer 0** | Ecosystem bar (`_ecosystem_bar.html`) | omni_social | Mesh-wide navigation — fixed top bar linking all 14 apps |
| **Layer 1** | Standard header (`_standard_header.html`) | omni_social | App identity — name, accent color, auth state, sign in/out |

**Layer 2** (app-specific headers, navigation, page chrome) is owned by the individual repo and is out of omni_social's purview.

---

## Automated Integration (Recommended)

The fastest way to onboard a new app is the automated script, which performs all 10 steps below in a single run:

```bash
cd ~/CODE_BASE/omni_social
python scripts/ecosystem_integration.py <slug> <color> --repo-dir ~/CODE_BASE/iyou_<app>/ --description "Your app description"
```

Example:
```bash
python ecosystem_integration.py blog sky --repo-dir ~/CODE_BASE/iyou_blog/ --description "Sovereign Publishing on Nostr"
```

The script handles:
1. Registration in `generate_templates.py` and `sync_ecosystem_specs.py`
2. Template generation and spec propagation
3. Updates to `satellite-coordination.md`, `AGENT.md`, and `DEVELOPER_GUIDE.md`
4. Patching `base.html`, `settings.py`, and `urls.py` in the target repo
5. Generating a `TODO.md` with remaining manual tasks

Use `--skip-sync` to skip spec propagation if you want to run it manually later.

The remaining manual steps after running the script are:
- Compile Tailwind CSS to `static/css/output.css`
- Copy `auth_pkce.py` and wire the PKCE backend
- Strip `OIDC_RP_CLIENT_SECRET`
- Test the full OIDC login flow

**The rest of this document describes each step in detail for reference.**

---

## Step 1: Claim Your Slot

The 22-App Ecosystem Roster is protocol-ordered:

```
idp / wun / poly / name / hive / ride / dctech / safe / talk / clar / play / blog / help / draw / life / walk / stay / dev / spot / baba / chat / dine
```

To add a new app, it must be appended to this roster by the hub maintainer. Each app has:

- **Slug** — short name used in URLs and templates (e.g., `safe`, `dctech`)
- **Color** — a Tailwind CSS color name used throughout the header (e.g., `rose`, `indigo`)
- **URL** — production domain (e.g., `https://safe.iyou.me`)

---

## Step 2: Generate Templates

Run the template generator from `omni_social` to create your Layer 0 + Layer 1 files:

```bash
# Flat layout (play, wun, hive, name, safe, talk)
python scripts/generate_templates.py <slug> <color> --output-dir ~/CODE_BASE/iyou_<app>/templates/includes/

# Django project layout (poly, ride)
python scripts/generate_templates.py <slug> <color> --output-dir ~/CODE_BASE/iyou_<app>/apps/core/templates/includes/

# Deep Django layout (dctech, clar)
python scripts/generate_templates.py <slug> <color> --output-dir ~/CODE_BASE/iyou_<app>/apps/core/templates/core/includes/
```

This produces two files:

| File | Layer | Description |
|:---|:---|:---|
| `_ecosystem_bar.html` | Layer 0 | Fixed top nav bar with all 14 app links |
| `_standard_header.html` | Layer 1 | App header with accent color, auth state, sign in/out |

**Do not edit these files manually.** They are regenerated from the canonical source in `omni_social`. Manual edits will be overwritten on next sync.

---

## Step 3: Wire the Layer Stack

Every app uses a 3-layer stack wired in the base template. The layers must be included in this exact order at the opening `<body>` tag:

| Layer | Element | Position | Top | z-index |
|:---|:---|:---|:---|:---|
| 0 | ecosystem bar | `fixed` | `0` | 9999 |
| 1 | standard header | normal flow | `0` (visible from 4px down) | auto |
| 2 | app header | `fixed` | `52px` | 50 |
| content | `<main>` | static | `pt-[108px]` | — |

Layer 0 auto-hides via `translate-y-[calc(100%-4px)]` — only 4px visible. Layer 1 sits in normal flow directly below it. Layer 2 is fixed at `52px` (4px bar + ~48px Layer 1). `<main>` clears all three at `108px`.

```html
<body class="bg-gray-100 min-h-screen">
  {% include "includes/_ecosystem_bar.html" %}
  {% include "includes/_standard_header.html" %}
  <!-- Layer 2: app-specific fixed header (if any) -->
  <main class="pt-[108px]">
    {% block content %}{% endblock %}
  </main>
</body>
```

Adjust the include paths to match your repo's template directory structure.

---

## Step 4: Settings Configuration

Add these to your `settings.py`:

```python
# --- SSL / Proxy (Rule 1) ---
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# --- Session ---
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"

# --- OIDC Provider ---
OIDC_RP_CLIENT_ID = "<your-app>-satellite-client"
OIDC_RP_SCOPES = "openid profile email"              # Must match IDP default
OIDC_OP_AUTHORIZATION_ENDPOINT = "https://iyou.me/openid/authorize/"
OIDC_OP_TOKEN_ENDPOINT = "https://iyou.me/openid/token/"
OIDC_OP_USER_ENDPOINT = "https://iyou.me/openid/userinfo/"
OIDC_OP_LOGOUT_ENDPOINT = "https://iyou.me/openid/logout/"
OIDC_OP_JWKS_ENDPOINT = "https://iyou.me/openid/jwks/"
OIDC_AUTHENTICATION_CALLBACK_URL = "oidc_authentication_callback"
LOGIN_REDIRECT_URL = "/"
LOGIN_REDIRECT_URL_FAILURE = "/"
LOGOUT_REDIRECT_URL = "/"
ADMIN_DID = "did:key:z6Mk..."  # Your admin's DID
```

**Client ID convention:** `{slug}-satellite-client` — must align across Helm, Vault, `seed_clients.py`, and the IDP database.

---

## Step 5: URLconf

Add the OIDC routes to your primary `config/urls.py`:

```python
from django.urls import path
from mozilla_django_oidc.views import OIDCLogoutView
from templates.utils.auth_pkce import (
    PKCEOIDCAuthenticationRequestView,
    PKCEOIDCAuthenticationCallbackView,
)

urlpatterns = [
    path("oidc/authorize/", PKCEOIDCAuthenticationRequestView.as_view(), name="oidc_authentication_init"),
    path("oidc/callback/", PKCEOIDCAuthenticationCallbackView.as_view(), name="oidc_authentication_callback"),
    path("oidc/logout/", OIDCLogoutView.as_view(), name="oidc_logout"),
    # ... your app routes
]
```

---

## Step 6: Authentication Backend

Copy `templates/utils/auth_pkce.py` from `omni_social` into your project. This is the canonical PKCE backend that implements all 9 rules.

Key requirements:
- Backend inherits `auth.Backend` (Rule 9)
- Callback overrides `get_backend_kwargs()`, not `get()` (Rule 3)
- `get_or_create(username=sub)` — no email lookup (Rule 4)
- `evaluate_sovereign_admin_posture()` called after `get_or_create()`
- `request.session.save()` before redirect (race condition guard)

Register in `settings.py`:

```python
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "your_app.auth_pkce.PKCEAuthenticationBackend",
]
```

---

## Step 7: Doc Organization

Standardize your repo layout to match the ecosystem precedent:

```
AGENT.md                              ← onboarding entry point (new agents start here)
README.md                             ← project overview
docs/
├── DEVELOPER_GUIDE.md                ← full setup, env vars, architecture
├── DESIGN_DOC.md                     ← app-specific architecture
├── TODO.md                           ← current task tracking
├── ecosystem_shared/                 ← synced from omni_social (do not edit)
│   ├── AUTH_FLOW_SPECIFICATION.md
│   ├── OMNI_SOCIAL_AUTH_STANDARDIZATION.md
│   ├── auth_pkce.py
│   └── satellite-coordination.md
└── archive/                          ← legacy docs
```

---

## Step 8: Sync Shared Specs

Run the push-propagation script from `omni_social` to sync canonical specs into your repo:

```bash
python scripts/sync_ecosystem_specs.py
```

This copies 5 files into `docs/ecosystem_shared/` in all 18 repos. Run it whenever specs are updated.

---

## Step 9: Compliance Checklist

Before marking your app as operational, verify every item:

### Layer 0 — Ecosystem Bar
- [ ] `_ecosystem_bar.html` exists in your `templates/includes/` directory
- [ ] Generated via `generate_templates.py` (not manually edited)
- [ ] Correct accent color renders on the bar border
- [ ] All 14 app links present in protocol order
- [ ] Bar is fixed to top, auto-hides, reveals on hover

### Layer 1 — Standard Header
- [ ] `_standard_header.html` exists in your `templates/includes/` directory
- [ ] Generated via `generate_templates.py` (not manually edited)
- [ ] Accent color matches your assigned color
- [ ] Auth state renders correctly (logged in vs logged out)
- [ ] "Sign Out" links to `{% url 'oidc_logout' %}`
- [ ] "Sign In" links to `{% url 'oidc_authentication_init' %}`

### Auth — 9 Uncompromising Rules
- [ ] **Rule 1:** `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")` in settings
- [ ] **Rule 1ext:** No `window.open()` or popup auth — use `window.location.href`
- [ ] **Rule 2:** Backend inherits `auth.Backend`, no `OIDC_RP_CLIENT_SECRET`
- [ ] **Rule 3:** Callback overrides `get_backend_kwargs()`, not `get()`
- [ ] **Rule 4:** `get_or_create(username=sub)` — no email-based lookup
- [ ] **Rule 5:** `path("oidc/logout/", OIDCLogoutView.as_view(), name="oidc_logout")` in urls
- [ ] **Rule 6:** No `ws://127.0.0.1:9001` — use `wss://home.iyou.me:9001`
- [ ] **Rule 7:** No `cdn.tailwindcss.com` — use pre-compiled static CSS
- [ ] **Rule 8:** Vendor converse.js, bootstrap locally — no hotlinked CDNs
- [ ] **Rule 9:** Backend inherits from `auth.Backend` (MRO chain includes `ModelBackend`)

### Settings
- [ ] `OIDC_RP_SCOPES = "openid profile email"` (not `"openid"` alone)
- [ ] `OIDC_RP_CLIENT_ID` follows `{slug}-satellite-client` convention
- [ ] `ADMIN_DID` set in settings
- [ ] `LOGOUT_REDIRECT_URL = "/"` set
- [ ] `SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"`

### Docs
- [ ] `AGENT.md` exists at repo root
- [ ] `README.md` exists at repo root
- [ ] `docs/ecosystem_shared/` populated via `sync_ecosystem_specs.py`
- [ ] `docs/TODO.md` created with Layer 0/1/2 task tracking

---

## Quick Reference: Template Locations

| Repo layout | Templates dir | Includes dir |
|:---|:---|:---|
| Flat | `templates/` | `templates/includes/` |
| Django project | `apps/core/templates/` | `apps/core/templates/includes/` |
| Deep Django | `apps/core/templates/core/` | `apps/core/templates/core/includes/` |

---

## Getting Help

- **Canonical specs:** `docs/OMNI_SOCIAL_AUTH_STANDARDIZATION.md` (9 rules)
- **Auth flow diagrams:** `docs/AUTH_FLOW_SPECIFICATION.md`
- **Reference backend:** `templates/utils/auth_pkce.py`
- **Coordination index:** `docs/satellite-coordination.md`
- **Template generator:** `generate_templates.py`
