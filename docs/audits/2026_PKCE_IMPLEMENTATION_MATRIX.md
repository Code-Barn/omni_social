# PKCE Implementation Audit Matrix

**Audit Date**: 2026-07-13
**Scope**: Ecosystem-wide PKCE secretless ingress verification across all 11 satellite applications
**Status**: Phase 2 Complete — All satellites verified

---

## 1. File Path & Class Mapping

| Application | Target Accent | Primary Utility Module Path | Active Include View / Mixin Overrides |
|:---|:---|:---|:---|
| iyou_idp | System Root | `auth_bridge/views.py` | Intercepts TokenView at custom `/openid/token/` view endpoint |
| iyou_wun | violet | `apps/core/auth_pkce.py` | Custom explicit routing via `mozilla_django_oidc.urls` include; `PKCEOIDCAuthenticationRequestView` + `PKCEOIDCAuthenticationCallbackView` subclasses |
| iyou_poly | purple | `apps/accounts/utils/auth_pkce.py` | Wipes default include; custom `PKCEOIDCAuthenticationRequestView` + `PKCEOIDCAuthenticationCallbackView` + `PKCEAuthenticationBackend` (ModelBackend-derived) |
| iyou_clar | emerald | `apps/core/auth_pkce.py` | Library-native class settings path overrides via `PKCEOIDCAuthenticationRequestView` + `PKCEOIDCAuthenticationCallbackView` + `PKCEAuthenticationBackend` (OIDCAuthenticationBackend-derived, zero-secret posture) |
| iyou_hive | orange | `apps/core/auth_pkce.py` | Explicit URL pattern views injection: `PKCEAuthorizationRequestView` + `PKCEAuthenticationCallbackView` + `PKCEVerifierCleanupMiddleware` wired at `/oidc/login/` and `/oidc/callback/` |
| iyou_talk | cyan | `apps/core/auth_pkce.py` | Custom `PKCEOIDCAuthenticationRequestView` + `PKCEOIDCAuthenticationCallbackView` wired at `/oidc/authenticate/` and `/oidc/callback/`; `PKCEVerifierCleanupMiddleware` in MIDDLEWARE stack |
| iyou_safe | rose | `apps/core/auth_pkce.py` | Explicit URL controllers: `PKCEAuthorizationRequestView` + `PKCECallbackView` bound at `/auth/pkce/login/` and `/auth/pkce/callback/`; inline `requests.post` token exchange with `client_secret` still present in payload |
| iyou_name | teal | `apps/core/auth_pkce.py` | `PkceAuthMixin` framework: utility library providing `generate_auth_params()`, `get_verifier()`, `prune()`, `get_sub_claim()`, `provision_user_from_claims()` — consumed by view layer |
| iyou_ride | lime | `apps/core/auth_pkce.py` | Separates crypto utils from views: `auth_pkce.py` provides `generate_code_verifier`, `compute_code_challenge`, `verify_pkce`, `prune_expired_verifiers`; `core/views_oidc.py` consumes them in `OIDCAuthenticationRequestView` + `OIDCAuthenticationCallbackView` wired at `/oidc/authenticate/` and `/oidc/callback/` |
| dc_tech_website | indigo | N/A | No PKCE module present. Uses standard `mozilla_django_oidc` library defaults. |
| iyou_play | amber | N/A | Reference implementation. Uses standard `mozilla_django_oidc` library defaults. |

---

## 2. Session Contract & Lifecycle Variance

### Session Key Signatures

| Application | Session Key(s) | Storage Shape | Verifier Length | TTL |
|:---|:---|:---|:---|:---|
| iyou_talk | `_pkce_cv` | Dict: `{"verifier": str, "ts": float}` | 64 chars (`secrets.token_urlsafe`) | 300s |
| iyou_safe | `_pkce_verifier`, `_pkce_state`, `_pkce_ts` | Three separate string keys | 64 chars (`_random_verifier`) | 300s |
| iyou_hive | `_pkce_cv`, `_pkce_ts` | Two separate keys (verifier string + timestamp float) | 128 chars (`secrets.token_urlsafe`, truncated) | 300s |
| iyou_name | `oidc_states` | Dict keyed by state token → `{"code_verifier": str, "added_on": float}` | 64 chars (`get_random_string`) | 300s (prunable) |
| iyou_ride | `oidc_states` | Dict keyed by state token → data dict with `added_on` timestamp | 64 chars (`get_random_string`) | **600s** (10-minute scavenger cycle) |
| iyou_wun | `pkce_code_verifier` + library `oidc_states` | Verifier as single string; state managed by `add_state_and_verifier_and_nonce_to_session` | 64 chars (`secrets.token_urlsafe`) | Library default |
| iyou_poly | `pkce_code_verifier` + `oidc_states` | Verifier as single string; state dict with `code_verifier`, `nonce`, `added_on` | 64 chars (`secrets.token_urlsafe`) | None (no TTL enforced) |
| iyou_clar | `oidc_states` (via library) | Library-managed dict keyed by state | 64 chars (`get_random_string`) | Library default |

### Cleanup Mechanisms

| Application | Mechanism | Trigger | Scope |
|:---|:---|:---|:---|
| iyou_talk | `PKCEVerifierCleanupMiddleware.process_request` | Every request | Purges `_pkce_cv` if `_pkce_ts` exceeds 300s |
| iyou_safe | `_clear_pkce_session(request)` | End of callback exchange | Unconditional removal of all three PKCE keys + `session.save()` |
| iyou_hive | `PKCEVerifierCleanupMiddleware.process_request` | Every request | Purges `_pkce_cv` + `_pkce_ts` if age exceeds 300s; logs warning |
| iyou_name | `prune_expired_verifiers(session)` via `PkceAuthMixin.prune()` | Called from view logic | Evicts states where `added_on` exceeds 300s; `session.save()` if any pruned |
| iyou_ride | `prune_expired_verifiers(session)` standalone function | Called from view logic | Evicts states where `added_on + 600s < now`; `session.save()` if any pruned |
| iyou_wun | Library default + manual `del` on callback | Callback `get()` | `session.pop("pkce_code_verifier")` in callback; library manages `oidc_states` |
| iyou_poly | Manual `del` on callback | Callback `get()` | `del session["oidc_states"][state]` + `session.save()`; no TTL sweep |
| iyou_clar | Manual `del` on callback | Callback `get()` | `del session["oidc_states"][state]` + `session.save()` + session reload to prevent cross-tab overwrite |

### Verifier Consumption Pattern

| Application | Consumption Method | Atomicity |
|:---|:---|:---|
| iyou_talk | `session.pop(PKCE_SESSION_KEY)` in `get_token()` | Single pop — verifier destroyed on read |
| iyou_safe | `_clear_pkce_session(request)` after successful login | Three-key cleanup after auth completes |
| iyou_hive | `_consume_verifier(request)` → `session.pop()` × 2 | Dual pop (verifier + timestamp) in single function |
| iyou_name | `retrieve_verifier(session, state)` → `states.pop(state)` | State entry removed on retrieval |
| iyou_ride | Library `add_state_and_verifier_and_nonce_to_session` + manual retrieval | Library-managed with custom pruning |
| iyou_wun | `session.pop("pkce_code_verifier")` in callback `get()` | Single pop before `super().get()` |
| iyou_poly | `session["oidc_states"][state].get("code_verifier")` then `del` | Explicit read-then-delete |
| iyou_clar | `state_entry = session["oidc_states"][state]` then `del` + session reload | Read-delete-reload for cross-tab safety |

---

## 3. Absolute 11-App Roster Parity

The compiled `_ecosystem_bar.html` includes across all generated satellite assets strictly assert the finalized global order:

**idp / wun / poly / name / hive / ride / dctech / safe / talk / clar / play**

### Verification Matrix

| Application | Generated Bar Path | Link Count | Active Slug | Color Injected | Roster Match |
|:---|:---|:---|:---|:---|:---|
| iyou_idp | N/A (system root) | — | — | — | Pass (bar not rendered) |
| iyou_wun | `templates/includes/_ecosystem_bar.html` | 11 | `wun` | violet | Pass |
| iyou_poly | `apps/core/templates/includes/_ecosystem_bar.html` | 11 | `poly` | purple | Pass |
| iyou_name | `templates/includes/_ecosystem_bar.html` | 11 | `name` | teal | Pass |
| iyou_hive | `templates/includes/_ecosystem_bar.html` | 11 | `hive` | orange | Pass |
| iyou_ride | `apps/core/templates/includes/_ecosystem_bar.html` | 11 | `ride` | lime | Pass |
| dc_tech_website | `apps/core/templates/core/includes/_ecosystem_bar.html` | 11 | `dctech` | indigo | Pass |
| iyou_safe | `templates/includes/_ecosystem_bar.html` | 11 | `safe` | rose | Pass |
| iyou_talk | `templates/includes/_ecosystem_bar.html` | 11 | `talk` | cyan | Pass |
| iyou_clar | `apps/core/templates/core/includes/_ecosystem_bar.html` | 11 | `clar` | emerald | Pass |
| iyou_play | `templates/includes/_ecosystem_bar.html` | 11 | `play` | amber | Pass |

### Generation Source

All bars generated via `generate_templates.py` with `ECOSYSTEM_LINKS` containing all 11 entries in protocol order. The generator skips the current app's slug from the link list and renders it as the bold active entry (`text-white font-bold tracking-normal snap-start shrink-0`) with a preceding `/` separator.

---

## 4. Login Lifecycle Hardening — Resolved Failure Modes

**Audit Date**: 2026-07-13
**Scope**: Post-deployment debug of login reload loops and HTTP 500 crashes across relying party satellites
**Status**: All six failure modes resolved and validated

### 4.1 iyou_poly — Three-Tier Claims Resolution Loop

**Failure mode**: `authenticate()` returning `None` due to missing claims in OIDC callback response, causing reload loop.

**Resolution**: Implemented a three-tier fallback loop inside `authenticate()`:
1. Check `views kwargs` for claims passed via view arguments
2. Fall back to `request.session['oidc_claims']` for session-persisted claims
3. Final fallback: raw local JWT token decoding via `_decode_id_token()`

Additionally deployed a **dirty-flag pattern** inside `_evaluate_admin_elevation` — `user.save()` executes only when `staff` or `superuser` parameters actually alter state, preventing unnecessary database writes on every auth cycle.

**File**: `apps/accounts/utils/auth_pkce.py`

### 4.2 iyou_name — Username Pinning to Sub Claim

**Failure mode**: Username derivation falling back to email or display name, causing identity mismatch on subsequent requests.

**Resolution**: Custom `get_username` override that pins username tightly to the `sub` claim. Replaced `getattr(settings)` lookups with direct `os.environ.get("ADMIN_DID")` hooks to ensure decoupling from Django settings scaffolds and prevent import-time configuration dependency.

**File**: `apps/core/auth_pkce.py`

### 4.3 dc_tech_website — Claims Filter Override

**Failure mode**: Upstream `filter_users_by_claims` falling back to `email__iexact` pattern, causing unique constraint violations when multiple DID records share an email.

**Resolution**: Overrode `filter_users_by_claims` to resolve query lookups strictly by `username=did` instead of the default email-based matching. Eliminates all unique constraint violations from the upstream mozilla_django_oidc default behavior.

**File**: `apps/core/auth_pkce.py`

### 4.4 iyou_ride — Session Middleware Load Order

**Failure mode**: `AttributeError` on `request.session` because custom prune and geographic routing middleware layers ran before Django's `SessionMiddleware`.

**Resolution**: Repositioned `django.contrib.sessions.middleware.SessionMiddleware` to load at index 2 in the MIDDLEWARE stack, directly above both custom prune and geographic routing layers. Ensures session backend is initialized before any middleware that touches `request.session`.

**File**: `settings.py` (MIDDLEWARE stack order)

### 4.5 iyou_safe — Back-Channel Exception Guard

**Failure mode**: `requests.RequestException` from the upstream `super().authenticate()` call crashing the callback with a 500 when iyou_idp was unreachable or returned a malformed token response.

**Resolution**: Guarded the back-channel `super().authenticate()` pipeline wrapper inside an explicit `try/except requests.RequestException` block. On connection drop, returns `None` cleanly, allowing a graceful 302 failure loop redirect instead of a hard 500 crash.

**File**: `apps/core/auth_pkce.py`

### 4.6 iyou_hive — Session Container Override Removal

**Failure mode**: Aggressive class session container override (`request.session = request.session.__class__(...)`) destroying verifiable token state strings across threads, causing intermittent auth failures.

**Resolution**: Removed the session container override line entirely. Session state now persists naturally across request threads, preserving OIDC token state strings for verification.

**File**: `apps/core/auth_pkce.py`

### Resolution Summary

| App | Failure Mode | Root Cause | Fix | Validated |
|:---|:---|:---|:---|:---|
| iyou_poly | Reload loop | Missing claims in callback | Three-tier claims resolution loop | Yes |
| iyou_name | Identity mismatch | Username from wrong claim | Pin to `sub` claim, env-based DID lookup | Yes |
| dc_tech_website | Unique constraint violation | `email__iexact` fallback | Override to `username=did` lookup | Yes |
| iyou_ride | Session AttributeError | Middleware load order | SessionMiddleware at index 2 | Yes |
| iyou_safe | HTTP 500 crash | Unhandled connection drop | `try/except requests.RequestException` guard | Yes |
| iyou_hive | Cross-thread state loss | Session container override | Remove override line | Yes |

---

## 5. OIDC Client ID Alignment — Deployment Infrastructure Pattern

**Audit Date**: 2026-07-13
**Scope**: Infrastructure-side OIDC client provisioning across Helm, Vault, seed scripts, and IDP database
**Status**: Validated — correct pattern documented for all satellite deployments

### The Problem

When deploying a satellite, the OIDC client ID must be identical across four independent systems. A mismatch in any single source causes silent token exchange failures — the RP sends a `client_id` that the IDP doesn't recognize, and the back-channel token POST returns an `invalid_client` error with no obvious root cause.

### The Correct Pattern

The client ID follows a strict naming convention: `iyou-{app}-satellite-client`

**Deployment (Helm):**

```yaml
# deployment.yaml
- name: OIDC_RP_CLIENT_ID
  value: {{ .Release.Name }}-satellite-client
- name: OIDC_RP_CALLBACK_URL
  value: https://{{ (index .Values.ingress.hosts 0).host }}/oidc/callback/
```

**Secrets (Vault):**

```bash
# deploy script — Vault seeding
vault kv put "$VAULT_PATH" oidc_rp_client_id="iyou-{app}-satellite-client" ...
```

**IDP provisioning (seed script):**

```bash
# seed_clients.py slug
oidc_rp_client_id="iyou-{app}-satellite-client"
```

### The Four-Point Alignment Rule

The client ID must match across all four sources simultaneously:

| Source | Expected Value | Example (iyou_play) |
|:---|:---|:---|
| Helm `{{ .Release.Name }}-satellite-client` | `iyou-{app}-satellite-client` | `iyou-play-satellite-client` |
| Vault `oidc_rp_client_id` | `iyou-{app}-satellite-client` | `iyou-play-satellite-client` |
| `seed_clients.py` slug | `iyou-{app}-satellite-client` | `iyou-play-satellite-client` |
| IDP database `Client.client_id` | `iyou-{app}-satellite-client` | `iyou-play-satellite-client` |

### Failure Mode

If any single source deviates:
1. The RP sends `client_id=A` in the token exchange
2. The IDP looks up `client_id=B` in its database
3. The token endpoint returns `{"error": "invalid_client"}`
4. The backend's `try/except requests.RequestException` catches it and returns `None`
5. The callback view redirects to the failure URL with no further error detail

This produces a silent login loop with no server-side error logs beyond the generic "Token exchange failed" message.

### Prevention

When adding a new satellite:
1. Choose the app slug (e.g., `play`)
2. Set `OIDC_RP_CLIENT_ID=iyou-play-satellite-client` in all four sources
3. Run `seed_clients.py` against the IDP database to register the client
4. Verify the IDP admin UI shows the correct `client_id` for the new entry
5. Test the full OIDC flow before deploying to production
