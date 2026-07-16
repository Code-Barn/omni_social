# OMNI_SOCIAL Authentication Standardization

**Canonical specification for OIDC/PKCE ingress across the iyou_ ecosystem.**
**Established:** 2026-07-13
**Status:** Enforced — all satellites must conform before deployment

---

## 1. Purpose

This document defines the **4 Uncompromising Rules of Ingress Federation** — the non-negotiable technical constraints that every iyou_ satellite application must satisfy to participate in the OIDC authentication mesh with iyou_idp.

These rules were established during the resolution of system-wide login crashes across the relying party grid. Every rule exists because a violation of it produced a specific, reproducible failure mode in production.

**Violation of any rule is a deployment blocker.**

---

## 2. Reference Implementation

The canonical source of truth is:

```
omni_social/templates/utils/auth_pkce.py
```

This module contains three classes that implement the complete PKCE authentication flow:

| Class | Role | Extends |
|:---|:---|:---|
| `PKCEOIDCAuthenticationRequestView` | Generates PKCE pair, redirects to iyou_idp | `mozilla_django_oidc.views.OIDCAuthenticationRequestView` |
| `PKCEOIDCAuthenticationCallbackView` | Handles callback, forwards verifier to backend | `mozilla_django_oidc.views.OIDCAuthenticationCallbackView` |
| `PKCEAuthenticationBackend` | Executes token exchange, provisions user | `django.contrib.auth.Backend` |

All satellite implementations must conform to the patterns in this module. Per-app customizations are permitted only within the override points documented below.

---

## 3. The 4 Uncompromising Rules

### Rule 1: Reverse-Proxy Header Awareness

**Every app MUST include:**

```python
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
```

**Why this rule exists:**

Satellites run behind a reverse proxy (nginx, Traefik, cloud LB) that terminates TLS. The Django application sees plain HTTP internally. Without this setting, Django's `request.is_secure()` returns `False`, which causes:

1. The OIDC `redirect_uri` built by `absolutify()` generates `http://` instead of `https://`
2. iyou_idp rejects the callback because the registered redirect URI is `https://`
3. The user sees an "invalid redirect_uri" error from the identity provider
4. Even if the flow completes, session cookies set without `Secure` flag are vulnerable to interception

**Implementation:**

```python
# settings.py — required in EVERY satellite
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
```

**Failure mode if omitted:**

| Symptom | Root cause | Fix |
|:---|:---|:---|
| "invalid redirect_uri" from iyou_idp | `absolutify()` generates `http://` URL | Add `SECURE_PROXY_SSL_HEADER` |
| Session cookies missing `Secure` flag | `request.is_secure()` returns `False` | Add `SECURE_PROXY_SSL_HEADER` |
| Login loop with no error detail | Redirect URI mismatch, silently rejected | Add `SECURE_PROXY_SSL_HEADER` |

**Validated across:** All 10 rendering satellites.

---

### Rule 2: Public Client Protocol Strategy

**Satellites are explicitly registered as public client types.**

They rely on cryptographic PKCE verification matrices (S256 code challenge) instead of raw string secrets (`OIDC_RP_CLIENT_SECRET`).

**Why this rule exists:**

The original `mozilla_django_oidc` library assumes confidential clients — it enforces `OIDC_RP_CLIENT_SECRET` at the backend's `__init__` time. Satellite apps are public clients (browser-based, no server-side secret storage). Forcing a static secret into the codebase:

1. Exposes the secret in version control
2. Creates a single point of compromise across all satellites
3. Requires secret rotation coordination across 10+ deployments
4. Violates the principle that the PKCE verifier alone proves client possession

**Implementation:**

```python
# The backend inherits from auth.Backend, NOT OIDCAuthenticationBackend
class PKCEAuthenticationBackend(auth.Backend):
    """
    This avoids OIDCAuthenticationBackend's __init__ which enforces
    OIDC_RP_CLIENT_SECRET presence.
    """
```

```python
# Client secret is conditionally included — only if explicitly configured
client_secret = self._get_setting("OIDC_RP_CLIENT_SECRET", "")
if client_secret:
    token_payload["client_secret"] = client_secret
```

**Client ID alignment (4-point rule):**

| Source | Expected Value | Example (iyou_play) |
|:---|:---|:---|
| Helm `{{ .Release.Name }}-satellite-client` | `iyou-{app}-satellite-client` | `iyou-play-satellite-client` |
| Vault `oidc_rp_client_id` | `iyou-{app}-satellite-client` | `iyou-play-satellite-client` |
| `seed_clients.py` slug | `iyou-{app}-satellite-client` | `iyou-play-satellite-client` |
| IDP database `Client.client_id` | `iyou-{app}-satellite-client` | `iyou-play-satellite-client` |

**Failure mode if violated:**

| Symptom | Root cause | Fix |
|:---|:---|:---|
| `invalid_client` error from token endpoint | `client_id` mismatch across sources | Align all 4 sources |
| Silent login loop, no server error | Backend returns `None`, 302 redirect | Check client_id alignment |
| `OIDCAuthenticationBackend` crashes at init | Inherits secret enforcement | Use `auth.Backend` instead |

**Deployment pattern:**

```yaml
# Helm deployment.yaml
- name: OIDC_RP_CLIENT_ID
  value: {{ .Release.Name }}-satellite-client
- name: OIDC_RP_CALLBACK_URL
  value: https://{{ (index .Values.ingress.hosts 0).host }}/oidc/callback/
```

```bash
# Vault seeding
vault kv put "$VAULT_PATH" oidc_rp_client_id="iyou-{app}-satellite-client" ...
```

**Validated across:** All 10 rendering satellites.

---

### Rule 3: Instance State Relay Pattern

**Custom backends MUST forward transient PKCE arguments via the `get_backend_kwargs()` hook, NOT by intercepting the view's `get()` method.**

The callback view overrides `get_backend_kwargs(self, request)` to pop the verifier from the session and inject it into the backend kwargs dictionary. The parent class's `get()` method calls this hook internally and passes the returned dict as keyword arguments to `auth.authenticate()`.

**Why this rule exists:**

The original implementation overrode `get()` in the callback view, popped the verifier, and called `auth.authenticate(code_verifier=verifier)` directly. This bypassed the library's internal routing — the parent `get()` method never received the verifier because `get_backend_kwargs()` returned an empty dict. The backend's `authenticate()` received `code_verifier=None`, the token exchange failed with `invalid_grant`, and the user was redirected to the failure URL in an infinite loop.

**Correct pattern:**

```python
class PKCEOIDCAuthenticationCallbackView(OIDCAuthenticationCallbackView):

    def get_backend_kwargs(self, request):
        """Pop verifier from session, forward to backend via kwargs."""
        kwargs = super().get_backend_kwargs(request)

        code_verifier = request.session.pop("pkce_code_verifier", None)

        if code_verifier is None:
            logger.warning("No pkce_code_verifier in session")

        kwargs.update({"code_verifier": code_verifier})
        return kwargs
```

**Incorrect pattern (causes login loops):**

```python
class PKCEOIDCAuthenticationCallbackView(OIDCAuthenticationCallbackView):

    def get(self, request):
        code_verifier = request.session.pop("pkce_code_verifier", None)
        # This calls auth.authenticate() directly, bypassing the library's
        # internal get_backend_kwargs() → auth.authenticate() chain.
        # The backend never receives the verifier.
        self.user = auth.authenticate(
            request=request,
            code_verifier=code_verifier,
        )
        ...
```

**Session contract:**

```
Request view:
  request.session["pkce_code_verifier"] = code_verifier  (SET)

Callback view (get_backend_kwargs):
  code_verifier = request.session.pop("pkce_code_verifier", None)  (POP)
  kwargs.update({"code_verifier": code_verifier})  (FORWARD)

Backend (authenticate):
  code_verifier = kwargs.get("code_verifier")  (RECEIVE)
  token_payload["code_verifier"] = code_verifier  (EXCHANGE)
```

**Failure mode if violated:**

| Symptom | Root cause | Fix |
|:---|:---|:---|
| Login reload loop, no error | `get_backend_kwargs()` returns empty dict | Override `get_backend_kwargs()`, not `get()` |
| `invalid_grant` from token endpoint | Verifier not included in token POST | Forward verifier via kwargs |
| Silent 302 redirect cycle | Backend returns `None`, no exception logged | Check `get_backend_kwargs()` override |

**Validated across:** All 10 rendering satellites.

---

### Rule 4: Sovereign Profile Anchoring

**`get_username(claims)` MUST always be explicitly overridden to parse the `sub` claim DID key.**

User lookup queries must filter strictly on `username=claims.get("sub")`. Email string fields must never be used as lookup keys. This prevents database collision crashes when multiple DID records share an email address.

**Why this rule exists:**

The default `mozilla_django_oidc` backend uses `email__iexact` as the lookup filter. When two different DID identities (different `sub` values) share the same email address, the `get_or_create()` call hits a unique constraint violation and the backend crashes with an `IntegrityError`. Even without crashes, email-based lookup conflates distinct DID identities — a fundamental violation of the sovereign identity model.

**Correct pattern:**

```python
def _get_or_create_user(self, user_info):
    sub = user_info.get("sub")
    if not sub:
        return None

    username = sub  # DID string IS the username

    user, created = User.objects.get_or_create(
        username=username,  # Lookup on DID, NOT email
        defaults={
            "email": user_info.get("email", ""),
            "first_name": user_info.get("given_name", ""),
            "last_name": user_info.get("family_name", ""),
        },
    )
    return user
```

**Incorrect pattern (causes IntegrityError):**

```python
def _get_or_create_user(self, user_info):
    # WRONG: email lookup conflates distinct DID identities
    user, created = User.objects.get_or_create(
        email=user_info.get("email"),
        defaults={"username": user_info.get("sub")},
    )
```

**Privilege evaluation:**

Admin status is determined by comparing the `sub` claim against an environment variable, not a Django setting:

```python
admin_did = os.environ.get("ADMIN_DID", "")
is_admin = bool(admin_did) and sub == admin_did
```

This decouples privilege configuration from Django settings scaffolding and prevents settings import-time dependency issues.

**Dirty-flag pattern:**

```python
dirty = False
if is_admin and not user.is_superuser:
    user.is_superuser = True
    user.is_staff = True
    dirty = True
elif not is_admin and (user.is_superuser or user.is_staff):
    user.is_superuser = False
    user.is_staff = False
    dirty = True

if dirty:
    user.save()  # Only write when state actually changes
```

**Failure mode if violated:**

| Symptom | Root cause | Fix |
|:---|:---|:---|
| `IntegrityError` on login | Email-based lookup hits unique constraint | Override to `username=sub` |
| Two DID identities merged | Email lookup conflates distinct `sub` values | Override to `username=sub` |
| `ImproperlyConfigured` at import time | `getattr(settings, "ADMIN_DID")` used instead of `os.environ.get()` | Use environment variable |
| Unnecessary DB writes on every login | `user.save()` called unconditionally | Use dirty-flag pattern |

**Validated across:** All 10 rendering satellites.

---

## 4. Required Settings Checklist

Every satellite MUST have these settings before deployment:

```python
# --- SSL / Proxy ---
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# --- Session ---
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"

# --- OIDC Provider ---
OIDC_RP_CLIENT_ID = "iyou-{app}-satellite-client"
OIDC_RP_SCOPES = "openid email"
OIDC_OP_AUTHORIZATION_ENDPOINT = "https://iyou.me/openid/authorize/"
OIDC_OP_TOKEN_ENDPOINT = "https://iyou.me/openid/token/"
OIDC_OP_USER_ENDPOINT = "https://iyou.me/openid/userinfo/"

# --- Callback ---
OIDC_AUTHENTICATION_CALLBACK_URL = "oidc_authentication_callback"
LOGIN_REDIRECT_URL = "/"
LOGIN_REDIRECT_URL_FAILURE = "/"

# --- Auth Backend ---
AUTHENTICATION_BACKENDS = [
    "templates.utils.auth_pkce.PKCEAuthenticationBackend",
]
```

---

## 5. URLconf Template

```python
from templates.utils.auth_pkce import (
    PKCEOIDCAuthenticationRequestView,
    PKCEOIDCAuthenticationCallbackView,
)
from mozilla_django_oidc.views import OIDCLogoutView

urlpatterns = [
    path("oidc/authenticate/",
         PKCEOIDCAuthenticationRequestView.as_view(),
         name="oidc_authentication_init"),
    path("oidc/callback/",
         PKCEOIDCAuthenticationCallbackView.as_view(),
         name="oidc_authentication_callback"),
    path("oidc/logout/",
         OIDCLogoutView.as_view(),
         name="oidc_logout"),
]
```

---

## 6. Middleware Ordering

The session middleware MUST load before any custom middleware that touches `request.session`:

```python
MIDDLEWARE = [
    # ... Django core ...
    "django.contrib.sessions.middleware.SessionMiddleware",  # Index 2
    # ... custom middleware (prune, geographic routing, etc.) ...
    # ... Django auth ...
]
```

**Failure mode if misordered:** `AttributeError` on `request.session` in custom middleware that runs before `SessionMiddleware` initializes the session backend.

**Validated in:** iyou_ride (SessionMiddleware repositioned to index 2).

---

## 7. Resolved Failure Modes

These are the production failure modes that established the 4 rules above. They are documented here to prevent regression.

| App | Rule Violated | Failure Mode | Root Cause | Fix |
|:---|:---|:---|:---|:---|
| iyou_poly | Rule 3 | Login reload loop | Three-tier claims resolution needed | Claims fallback loop + dirty-flag elevation |
| iyou_name | Rule 4 | Identity mismatch | Username from wrong claim | Pin to `sub` claim, env-based DID lookup |
| dc_tech_website | Rule 4 | IntegrityError | `email__iexact` fallback in filter | Override to `username=did` lookup |
| iyou_ride | Rule 6 (middleware) | AttributeError | SessionMiddleware load order | Repositioned to index 2 |
| iyou_safe | General | HTTP 500 crash | Unhandled connection drop | `try/except requests.RequestException` guard |
| iyou_hive | Rule 3 | Cross-thread state loss | Session container override | Remove override line |

Full audit details: `docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md` (Section 4)

---

## 8. Cross-References

| Document | Path | Purpose |
|:---|:---|:---|
| Canonical auth module | `templates/utils/auth_pkce.py` | Reference implementation |
| PKCE audit matrix | `docs/audits/2026_PKCE_IMPLEMENTATION_MATRIX.md` | Per-app session contracts and failure modes |
| Security hardening | `docs/strategy/SECURITY_HARDENING.md` | SEC-001 through SEC-008 roadmap |
| Satellite coordination | `docs/satellite-coordination.md` | Active tickets and registry |
| Sprint ledger | `docs/sprints/2026_LAYER0_STANDARDIZATION.md` | Layer 0-1 completion log |
| Developer guide | `OMNI_SOCIAL_DEVELOPER_GUIDE.md` | Onboarding and quick reference |
