#!/usr/bin/env python3
"""
propagate_unified_sso.py — Central Fleet Unified SSO & Federated Logout Propagator.

Propagates the canonical federated global sign-out (PKCEOIDCLogoutView chaining to
{IDP_BASE_PUBLIC_URL}/auth/logout/?next=... + deleting iyou_sso_hint) and loop-safe
silent prompt=none SSO (SilentSSOMiddleware + get_extra_params() + login_failure()
recovery + settings defaults) across all active Django satellite repositories.

Usage:
    python scripts/propagate_unified_sso.py --dry-run
    python scripts/propagate_unified_sso.py --apply
    python scripts/propagate_unified_sso.py --apply --repo iyou_chat
"""

from __future__ import annotations

import argparse
import ast
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

HUB_ROOT = Path(__file__).resolve().parent.parent
BASE_DIR = HUB_ROOT.parent

# Explicit skips per directive
EXPLICIT_SKIPS = {
    "iyou_idp": "IdP root provider (auth master)",
    "iyou_home": "Ecosystem landing hub",
    "iyou_wun": "Already compliant at 7126262",
    "omni_social": "Central hub / specification SSOT",
}

# Canonical code snippets
CANONICAL_SSO_CONSTANTS = """# Loop-safe silent SSO state (canonical SSOT: docs/ecosystem_shared/auth_pkce.py).
SESSION_KEY_SSO_SILENT_ATTEMPTED = "sso_silent_attempted"
SESSION_KEY_SSO_SILENT_INFLIGHT = "sso_silent_inflight"
SESSION_KEY_OIDC_LOGIN_NEXT = "oidc_login_next"
SSO_HINT_COOKIE = "iyou_sso_hint"
SILENT_SSO_ERRORS = {
    "login_required",
    "interaction_required",
    "consent_required",
    "account_selection_required",
}
"""

CANONICAL_LOGOUT_VIEW = """class PKCEOIDCLogoutView(OIDCLogoutView):
    \"\"\"Seamless GET and POST logout with federated IdP session termination.

    Flushes the local Django session, then chains to the master IdP's
    ``/auth/logout/?next=...`` so the central OIDC session is destroyed too —
    preventing a "false logout" where another satellite silently restores the
    user from the still-authenticated IdP. The ``iyou_sso_hint`` cookie is
    removed in the same response so silent SSO cannot reverse the logout.
    \"\"\"

    def get(self, request, *args, **kwargs):
        return self.post(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        logout(request)
        idp_base = getattr(settings, "IDP_BASE_PUBLIC_URL", "https://iyou.me").rstrip("/")
        next_url = getattr(settings, "IDP_LOGOUT_RETURN_URL", "/")
        response = redirect(f"{idp_base}/auth/logout/?{urlencode({'next': next_url})}")
        response.delete_cookie(
            SSO_HINT_COOKIE,
            domain=None if getattr(settings, "DEBUG", False) else ".iyou.me",
        )
        return response
"""

CANONICAL_SILENT_MIDDLEWARE = """class SilentSSOMiddleware:
    \"\"\"One-shot, loop-safe ``prompt=none`` probe for anonymous GET requests.

    Must run after ``SessionMiddleware`` and ``AuthenticationMiddleware`` so
    ``request.session`` and ``request.user`` are available. A returning
    visitor whose browser still carries ``iyou_sso_hint=1`` gets exactly one
    silent chance to re-authenticate from the master IdP session. Both the
    in-flight redirect and its eventual outcome are latched in the session,
    so neither successful nor failed probes can recur in this session.

    OIDC endpoints, admin, static assets and health checks are exempt. The
    interactive Layer 1 ``Authenticate`` link remains the user-facing fallback
    and never receives ``prompt=none``.
    \"\"\"

    EXEMPT_PREFIXES = (
        "/oidc/authenticate/",
        "/oidc/callback/",
        "/oidc/logout/",
        "/auth/logout/",
        "/admin/",
        "/static/",
        "/health",
    )

    def __init__(self, get_response: Any) -> None:
        self.get_response = get_response
        self.enabled = getattr(settings, "SSO_SILENT_ENABLED", True)

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if self.enabled and self._should_probe(request):
            session = request.session
            session[SESSION_KEY_SSO_SILENT_INFLIGHT] = True
            session[SESSION_KEY_OIDC_LOGIN_NEXT] = request.get_full_path()
            session.save()
            return HttpResponseRedirect(reverse("oidc_authentication_init"))
        return self.get_response(request)

    def _should_probe(self, request: HttpRequest) -> bool:
        if getattr(request, "method", None) != "GET":
            return False
        path = str(getattr(request, "path", "") or "")
        if any(path.startswith(prefix) for prefix in self.EXEMPT_PREFIXES):
            return False
        if "error" in getattr(request, "GET", {}):
            return False

        user = getattr(request, "user", None)
        if user is None or getattr(user, "is_authenticated", False):
            return False
        if getattr(request, "COOKIES", {}).get(SSO_HINT_COOKIE) != "1":
            return False

        session = getattr(request, "session", None)
        if session is None:
            return False
        if session.get(SESSION_KEY_SSO_SILENT_ATTEMPTED):
            return False
        if session.get(SESSION_KEY_SSO_SILENT_INFLIGHT):
            return False
        return True
"""

CANONICAL_CLEANUP_MIDDLEWARE = """class PKCEVerifierCleanupMiddleware:
    \"\"\"Evicts stale PKCE code_verifier keys older than 300s from the session.\"\"\"

    def __init__(self, get_response: Any) -> None:
        self.get_response = get_response
        self.max_age_seconds = getattr(
            settings,
            "OIDC_PKCE_VERIFIER_MAX_AGE_SECONDS",
            300,
        )

    def __call__(self, request: HttpRequest) -> HttpResponse:
        self.cleanup_stale_verifier(request)
        return self.get_response(request)

    def cleanup_stale_verifier(self, request: HttpRequest) -> bool:
        \"\"\"Remove stale PKCE verifier keys from request.session.\"\"\"
        if not hasattr(request, "session"):
            return False

        has_key = (
            "_pkce_cv" in request.session
            or "pkce_code_verifier" in request.session
        )
        if not has_key:
            return False

        created_at = request.session.get("_pkce_cv_ts")
        now = time.time()
        is_stale = (
            created_at is None
            or not isinstance(created_at, (int, float))
            or (now - float(created_at)) > self.max_age_seconds
        )
        if is_stale:
            request.session.pop("_pkce_cv", None)
            request.session.pop("pkce_code_verifier", None)
            request.session.pop("_pkce_cv_ts", None)
            request.session.modified = True
            return True
        return False
"""

GET_EXTRA_PARAMS_METHOD = """    def get_extra_params(self, request):
        \"\"\"Attach ``prompt=none`` only to a one-shot silent SSO attempt.

        Interactive clicks on the Layer 1 ``Authenticate`` link never carry
        ``prompt=none`` because the inflight flag is only latched by
        ``SilentSSOMiddleware``.
        \"\"\"
        parent_method = getattr(super(), "get_extra_params", None)
        params = dict(parent_method(request) or {}) if parent_method else {}
        if request.session.pop(SESSION_KEY_SSO_SILENT_INFLIGHT, False):
            params["prompt"] = "none"
        return params
"""

LOGIN_FAILURE_METHOD = """    def login_failure(self):
        \"\"\"Recover cleanly from a silent ``prompt=none`` probe.

        iyou_idp answers ``login_required`` / ``interaction_required`` when no
        master session exists. For a silent attempt this is not an error: latch
        the session, return to the originally requested URL, and show no error
        banner. Interactive failures keep the library's normal behavior.
        \"\"\"
        request = getattr(self, "request", None)
        if (
            request is not None
            and hasattr(request, "session")
            and request.GET.get("error") in SILENT_SSO_ERRORS
            and (
                request.session.pop(SESSION_KEY_SSO_SILENT_INFLIGHT, False)
                or request.COOKIES.get(SSO_HINT_COOKIE) == "1"
            )
        ):
            request.session[SESSION_KEY_SSO_SILENT_ATTEMPTED] = True
            next_url = request.session.pop(SESSION_KEY_OIDC_LOGIN_NEXT, None)
            return HttpResponseRedirect(
                next_url or getattr(settings, "LOGIN_REDIRECT_URL", "/")
            )
        return super().login_failure()
"""


class RepoTarget(NamedTuple):
    name: str
    path: Path
    settings_path: Path
    auth_module_relpath: str
    auth_module_path: Path


def find_pkce_module(repo_path: Path) -> str | None:
    """Locate the active OIDC PKCE view module within a satellite repo."""
    candidates = [
        "apps/core/auth_pkce.py",
        "apps/accounts/utils/auth_pkce.py",
        "apps/core/views_oidc.py",
    ]
    for cand in candidates:
        fp = repo_path / cand
        if fp.is_file():
            try:
                c = fp.read_text(encoding="utf-8")
                if (
                    "PKCEOIDCAuthenticationRequestView" in c
                    or "PKCEOIDCLogoutView" in c
                    or "OIDCAuthenticationRequestView" in c
                ):
                    return cand
            except Exception:
                pass
    return None


def discover_satellites(base_dir: Path) -> tuple[list[RepoTarget], dict[str, str]]:
    """Scan base_dir for satellites, separating targets from skipped repositories."""
    targets: list[RepoTarget] = []
    skipped: dict[str, str] = {}

    for entry in sorted(base_dir.iterdir()):
        if not entry.is_dir():
            continue
        name = entry.name

        if name in EXPLICIT_SKIPS:
            skipped[name] = EXPLICIT_SKIPS[name]
            continue
        if name.endswith("_legacy"):
            skipped[name] = "Legacy repository"
            continue
        if not (name.startswith("iyou_") or name == "dc_tech_website"):
            continue

        settings_file = entry / "config" / "settings.py"
        if not settings_file.is_file():
            skipped[name] = "No config/settings.py found"
            continue

        pkce_rel = find_pkce_module(entry)
        if not pkce_rel:
            skipped[name] = "No OIDC/PKCE auth module found (apps/core/auth_pkce.py)"
            continue

        targets.append(
            RepoTarget(
                name=name,
                path=entry,
                settings_path=settings_file,
                auth_module_relpath=pkce_rel,
                auth_module_path=entry / pkce_rel,
            )
        )

    return targets, skipped


def patch_settings(repo: RepoTarget, apply: bool) -> tuple[bool, list[str]]:
    """Ensure SilentSSOMiddleware and SSO settings defaults exist in config/settings.py."""
    content = repo.settings_path.read_text(encoding="utf-8")
    changes: list[str] = []
    modified = False

    # 1. Determine module dotted path
    if repo.auth_module_relpath == "apps/accounts/utils/auth_pkce.py":
        mod_prefix = "apps.accounts.utils.auth_pkce"
    elif repo.auth_module_relpath == "apps/core/views_oidc.py":
        mod_prefix = "core.views_oidc"
    elif "'core.auth_pkce." in content or '"core.auth_pkce.' in content:
        mod_prefix = "core.auth_pkce"
    else:
        mod_prefix = "apps.core.auth_pkce"

    middleware_class = f"{mod_prefix}.SilentSSOMiddleware"

    # 2. Check MIDDLEWARE registration
    if "SilentSSOMiddleware" not in content:
        auth_mw_pattern = re.compile(
            r"^([ \t]*)(['\"])(?:[a-zA-Z0-9_\.]*\.)?django\.contrib\.auth\.middleware\.AuthenticationMiddleware\2(,?.*)$",
            re.MULTILINE,
        )
        match = auth_mw_pattern.search(content)
        if match:
            indent = match.group(1)
            quote = match.group(2)
            insert_line = f"{indent}{quote}{middleware_class}{quote},\n"
            insert_pos = match.end()
            if not content[insert_pos:].startswith("\n"):
                insert_line = "\n" + insert_line
            else:
                insert_pos += 1
            content = content[:insert_pos] + insert_line + content[insert_pos:]
            changes.append(f"Registered {middleware_class} in MIDDLEWARE after AuthenticationMiddleware")
            modified = True
        else:
            changes.append("WARNING: AuthenticationMiddleware not found in MIDDLEWARE")

    # 3. Check IDP_LOGOUT_RETURN_URL and SSO_SILENT_ENABLED defaults
    has_logout_return = "IDP_LOGOUT_RETURN_URL" in content
    has_sso_silent = "SSO_SILENT_ENABLED" in content

    if not (has_logout_return and has_sso_silent):
        lines_to_add: list[str] = []
        # Check if IDP_BASE_PUBLIC_URL is defined as a module-level assignment
        has_idp_pub_assignment = bool(
            re.search(r"^[ \t]*IDP_BASE_PUBLIC_URL\s*=\s*env", content, re.MULTILINE)
        )
        if not has_idp_pub_assignment and "IDP_BASE_PUBLIC_URL" not in content:
            lines_to_add.append('IDP_BASE_PUBLIC_URL = env.str("IDP_BASE_PUBLIC_URL", default="https://iyou.me")')
        if not has_logout_return:
            lines_to_add.append('IDP_LOGOUT_RETURN_URL = env.str("IDP_LOGOUT_RETURN_URL", default="/")')
        if not has_sso_silent:
            lines_to_add.append('SSO_SILENT_ENABLED = env.bool("SSO_SILENT_ENABLED", default=True)')

        block = (
            "\n# Federated logout redirect & loop-safe prompt=none silent SSO defaults\n"
            + "\n".join(lines_to_add)
            + "\n"
        )

        idp_pub_match = re.search(r"^[ \t]*IDP_BASE_PUBLIC_URL\s*=\s*env.*$", content, re.MULTILINE)
        if idp_pub_match:
            insert_pos = idp_pub_match.end()
            if content[insert_pos : insert_pos + 1] == "\n":
                insert_pos += 1
            content = content[:insert_pos] + block + content[insert_pos:]
        else:
            content = content.rstrip() + "\n\n" + block + "\n"

        changes.append("Injected IDP_LOGOUT_RETURN_URL / SSO_SILENT_ENABLED defaults")
        modified = True

    if modified and apply:
        repo.settings_path.write_text(content, encoding="utf-8")

    return modified, changes


def patch_pkce_module(repo: RepoTarget, apply: bool) -> tuple[bool, list[str]]:
    """Ensure PKCEOIDCLogoutView, get_extra_params(), silent recovery, and SilentSSOMiddleware exist."""
    content = repo.auth_module_path.read_text(encoding="utf-8")
    changes: list[str] = []
    modified = False

    # 1. Ensure required imports
    needed_imports = [
        ("from typing import Any", "from typing import Any"),
        ("from urllib.parse import urlencode", "from urllib.parse import urlencode"),
        ("from django.conf import settings", "from django.conf import settings"),
        ("from django.contrib.auth import logout", "from django.contrib.auth import logout"),
        (
            "from django.http import HttpRequest, HttpResponse, HttpResponseRedirect",
            "from django.http import HttpRequest, HttpResponse, HttpResponseRedirect",
        ),
        ("from django.shortcuts import redirect", "from django.shortcuts import redirect"),
        ("from django.urls import reverse", "from django.urls import reverse"),
    ]

    doc_end = 0
    doc_match = re.search(r'^(?:"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\')', content)
    if doc_match:
        doc_end = doc_match.end()

    # Ensure OIDCLogoutView is imported in code (outside docstrings)
    if not re.search(r"\bOIDCLogoutView\b", content[doc_end:]):
        if "from mozilla_django_oidc.views import (" in content[doc_end:]:
            content = content[:doc_end] + content[doc_end:].replace(
                "from mozilla_django_oidc.views import (",
                "from mozilla_django_oidc.views import (\n    OIDCLogoutView,",
                1,
            )
            changes.append("Added OIDCLogoutView to mozilla_django_oidc.views import")
            modified = True
        else:
            needed_imports.append(
                ("from mozilla_django_oidc.views import OIDCLogoutView", "from mozilla_django_oidc.views import OIDCLogoutView")
            )

    import_additions: list[str] = []
    for check_str, imp_stmt in needed_imports:
        parts = check_str.split(" import ")
        mod, names = parts[0], [n.strip() for n in parts[1].split(",")]
        all_present = True
        for name in names:
            pattern = rf"\bfrom\s+{re.escape(mod.replace('from ', ''))}\s+import\s+[^;\n]*\b{re.escape(name)}\b"
            if not re.search(pattern, content):
                all_present = False
                break
        if not all_present and imp_stmt not in content:
            import_additions.append(imp_stmt)

    if import_additions:
        insert_pos = 0
        future_match = re.search(r"^from __future__ import .*?$", content, re.MULTILINE)
        if future_match:
            insert_pos = future_match.end() + 1
        else:
            doc_match = re.search(r'^(?:"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\')', content)
            if doc_match:
                insert_pos = doc_match.end() + 1

        addition_text = "\n".join(import_additions) + "\n"
        content = content[:insert_pos] + addition_text + content[insert_pos:]
        changes.append(f"Added missing imports: {', '.join(import_additions)}")
        modified = True

    # 2. Ensure loop-safe silent SSO constants
    if "SESSION_KEY_SSO_SILENT_ATTEMPTED" not in content:
        first_class_match = re.search(r"^[ \t]*class\s+", content, re.MULTILINE)
        if first_class_match:
            insert_pos = first_class_match.start()
            content = content[:insert_pos] + CANONICAL_SSO_CONSTANTS + "\n\n" + content[insert_pos:]
        else:
            content = content.rstrip() + "\n\n" + CANONICAL_SSO_CONSTANTS
        changes.append("Added silent SSO session & cookie constants")
        modified = True

    # 3. Ensure PKCEOIDCAuthenticationRequestView has get_extra_params()
    alias_req_match = re.search(
        r"^[ \t]*PKCEOIDCAuthenticationRequestView\s*=\s*OIDCAuthenticationRequestView\s*$",
        content,
        re.MULTILINE,
    )
    if alias_req_match:
        class_repl = (
            "class PKCEOIDCAuthenticationRequestView(OIDCAuthenticationRequestView):\n"
            + GET_EXTRA_PARAMS_METHOD
        )
        content = (
            content[: alias_req_match.start()]
            + class_repl
            + content[alias_req_match.end() :]
        )
        changes.append("Expanded PKCEOIDCAuthenticationRequestView alias into class with get_extra_params()")
        modified = True
    else:
        req_view_match = re.search(
            r"class\s+PKCEOIDCAuthenticationRequestView\b[^\n:]*:\n",
            content,
        )
        if req_view_match:
            class_start = req_view_match.end()
            next_class = re.search(r"\nclass\s+", content[class_start:])
            class_end = class_start + next_class.start() if next_class else len(content)
            class_body = content[class_start:class_end]

            if "def get_extra_params" not in class_body:
                content = content[:class_start] + GET_EXTRA_PARAMS_METHOD + "\n" + content[class_start:]
                changes.append("Injected get_extra_params() into PKCEOIDCAuthenticationRequestView")
                modified = True
                # Re-evaluate class bounds
                next_class = re.search(r"\nclass\s+", content[class_start:])
                class_end = class_start + next_class.start() if next_class else len(content)
                class_body = content[class_start:class_end]

            if "get_extra_params(request)" not in class_body and "def get" in class_body:
                if "params.update(extra)" in class_body:
                    class_body_new = class_body.replace(
                        "params.update(extra)",
                        "params.update(extra)\n            params.update(self.get_extra_params(request))",
                    )
                    content = content[:class_start] + class_body_new + content[class_end:]
                    changes.append("Added params.update(self.get_extra_params(request)) to PKCEOIDCAuthenticationRequestView.get()")
                    modified = True
                elif '"code_challenge_method": "S256",\n            }' in class_body:
                    class_body_new = class_body.replace(
                        '"code_challenge_method": "S256",\n            }',
                        '"code_challenge_method": "S256",\n            }\n            params.update(self.get_extra_params(request))',
                    )
                    content = content[:class_start] + class_body_new + content[class_end:]
                    changes.append("Added params.update(self.get_extra_params(request)) to PKCEOIDCAuthenticationRequestView.get()")
                    modified = True

    # 4. Ensure PKCEOIDCAuthenticationCallbackView has login_success() cleanup & login_failure() silent recovery
    alias_cb_match = re.search(
        r"^[ \t]*PKCEOIDCAuthenticationCallbackView\s*=\s*OIDCAuthenticationCallbackView\s*$",
        content,
        re.MULTILINE,
    )
    if alias_cb_match:
        class_cb_repl = (
            "class PKCEOIDCAuthenticationCallbackView(OIDCAuthenticationCallbackView):\n"
            "    def login_success(self):\n"
            "        if hasattr(self, 'request') and self.request and hasattr(self.request, 'session'):\n"
            "            self.request.session.pop(SESSION_KEY_SSO_SILENT_ATTEMPTED, None)\n"
            "            self.request.session.pop(SESSION_KEY_SSO_SILENT_INFLIGHT, None)\n"
            "        return super().login_success()\n\n"
            + LOGIN_FAILURE_METHOD
        )
        content = (
            content[: alias_cb_match.start()]
            + class_cb_repl
            + content[alias_cb_match.end() :]
        )
        changes.append("Expanded PKCEOIDCAuthenticationCallbackView alias into class with login_success/failure")
        modified = True
    else:
        cb_view_match = re.search(
            r"class\s+PKCEOIDCAuthenticationCallbackView\b[^\n:]*:\n",
            content,
        )
        if cb_view_match:
            class_start = cb_view_match.end()
            next_class = re.search(r"\nclass\s+", content[class_start:])
            class_end = class_start + next_class.start() if next_class else len(content)
            class_body = content[class_start:class_end]

            # login_success latch cleanup
            if "def login_success" in class_body:
                if "SESSION_KEY_SSO_SILENT_ATTEMPTED" not in class_body:
                    ls_match = re.search(r"def\s+login_success\s*\([^)]*\)\s*:\n", class_body)
                    if ls_match:
                        ls_pos = class_start + ls_match.end()
                        cleanup_snippet = (
                            "        # Clear silent-SSO latches so a later logout/re-login starts clean.\n"
                            "        if hasattr(self, 'request') and self.request and hasattr(self.request, 'session'):\n"
                            "            self.request.session.pop(SESSION_KEY_SSO_SILENT_ATTEMPTED, None)\n"
                            "            self.request.session.pop(SESSION_KEY_SSO_SILENT_INFLIGHT, None)\n"
                        )
                        content = content[:ls_pos] + cleanup_snippet + content[ls_pos:]
                        changes.append("Added latch cleanup to PKCEOIDCAuthenticationCallbackView.login_success()")
                        modified = True
            else:
                ls_snippet = (
                    "    def login_success(self):\n"
                    "        if hasattr(self, 'request') and self.request and hasattr(self.request, 'session'):\n"
                    "            self.request.session.pop(SESSION_KEY_SSO_SILENT_ATTEMPTED, None)\n"
                    "            self.request.session.pop(SESSION_KEY_SSO_SILENT_INFLIGHT, None)\n"
                    "        return super().login_success()\n\n"
                )
                content = content[:class_start] + ls_snippet + content[class_start:]
                changes.append("Injected login_success() latch cleanup in PKCEOIDCAuthenticationCallbackView")
                modified = True

            # Re-read class_body after possible mutation
            next_class = re.search(r"\nclass\s+", content[class_start:])
            class_end = class_start + next_class.start() if next_class else len(content)
            class_body = content[class_start:class_end]

            # login_failure silent recovery
            if "def login_failure" not in class_body:
                content = content[:class_end] + "\n" + LOGIN_FAILURE_METHOD + "\n" + content[class_end:]
                changes.append("Injected login_failure() silent SSO recovery in PKCEOIDCAuthenticationCallbackView")
                modified = True
            elif "SILENT_SSO_ERRORS" not in class_body:
                lf_pattern = re.compile(
                    r"^[ \t]*def\s+login_failure\s*\(self\)[^\n:]*:\n(?:[ \t]+[^\n]*\n|\n)*",
                    re.MULTILINE,
                )
                m = lf_pattern.search(class_body)
                if m:
                    content = (
                        content[: class_start + m.start()]
                        + LOGIN_FAILURE_METHOD
                        + content[class_start + m.end() :]
                    )
                    changes.append("Replaced existing login_failure() with silent recovery implementation")
                    modified = True

    # 5. Ensure PKCEOIDCLogoutView with federated logout & hint deletion
    logout_match = re.search(
        r"^[ \t]*class\s+PKCEOIDCLogoutView\b[^\n:]*:\n(?:[ \t]+[^\n]*\n|\n)*",
        content,
        re.MULTILINE,
    )
    if logout_match:
        old_def = logout_match.group(0)
        if "IDP_BASE_PUBLIC_URL" not in old_def or "delete_cookie" not in old_def:
            content = (
                content[: logout_match.start()]
                + CANONICAL_LOGOUT_VIEW
                + content[logout_match.end() :]
            )
            changes.append("Updated PKCEOIDCLogoutView to chain federated IdP logout and delete iyou_sso_hint")
            modified = True
    else:
        oidc_logout_match = re.search(
            r"^[ \t]*class\s+OIDCLogoutView\b[^\n:]*:\n(?:[ \t]+[^\n]*\n|\n)*",
            content,
            re.MULTILINE,
        )
        if oidc_logout_match:
            content = (
                content[: oidc_logout_match.start()]
                + CANONICAL_LOGOUT_VIEW
                + "\nOIDCLogoutView = PKCEOIDCLogoutView\n\n"
                + content[oidc_logout_match.end() :]
            )
            changes.append("Replaced stub OIDCLogoutView with canonical federated PKCEOIDCLogoutView")
            modified = True
        else:
            content = content.rstrip() + "\n\n\n" + CANONICAL_LOGOUT_VIEW
            changes.append("Added canonical PKCEOIDCLogoutView")
            modified = True

    # 6. Ensure SilentSSOMiddleware is present
    if "class SilentSSOMiddleware" not in content:
        content = content.rstrip() + "\n\n\n" + CANONICAL_SILENT_MIDDLEWARE
        changes.append("Appended SilentSSOMiddleware to auth module")
        modified = True

    # 7. Ensure PKCEVerifierCleanupMiddleware is present if not defined in repo
    if "class PKCEVerifierCleanupMiddleware" not in content:
        found_elsewhere = False
        mw_file = repo.path / "apps" / "core" / "middleware.py"
        if mw_file.is_file() and "PKCEVerifierCleanupMiddleware" in mw_file.read_text(encoding="utf-8"):
            found_elsewhere = True
        if not found_elsewhere:
            content = content.rstrip() + "\n\n\n" + CANONICAL_CLEANUP_MIDDLEWARE
            changes.append("Appended PKCEVerifierCleanupMiddleware to auth module")
            modified = True

    if modified and apply:
        repo.auth_module_path.write_text(content, encoding="utf-8")

    return modified, changes


def patch_urls(repo: RepoTarget, apply: bool) -> tuple[bool, list[str]]:
    """Ensure URLconf routes /oidc/logout/ to PKCEOIDCLogoutView."""
    changes: list[str] = []
    modified = False

    url_candidates = [
        repo.path / "config" / "urls.py",
        repo.path / "apps" / "core" / "urls.py",
    ]

    for url_file in url_candidates:
        if not url_file.is_file():
            continue
        u_content = url_file.read_text(encoding="utf-8")
        file_modified = False

        if "OIDCLogoutView" in u_content and "PKCEOIDCLogoutView" not in u_content:
            u_content = re.sub(
                r"^[ \t]*from\s+mozilla_django_oidc\.views\s+import\s+OIDCLogoutView[ \t]*\n?",
                "",
                u_content,
                flags=re.MULTILINE,
            )

            u_content = re.sub(
                r"\bOIDCLogoutView\.as_view\(\)",
                "PKCEOIDCLogoutView.as_view()",
                u_content,
            )

            if repo.auth_module_relpath == "apps/accounts/utils/auth_pkce.py":
                mod_name = "apps.accounts.utils.auth_pkce"
            elif repo.auth_module_relpath == "apps/core/views_oidc.py":
                mod_name = "core.views_oidc"
            elif "from core.auth_pkce" in u_content or "import core.auth_pkce" in u_content:
                mod_name = "core.auth_pkce"
            else:
                mod_name = "apps.core.auth_pkce"

            imp_match = re.search(
                rf"^([ \t]*from\s+{re.escape(mod_name)}\s+import\s*\([\s\S]*?\))",
                u_content,
                re.MULTILINE,
            )
            if imp_match:
                block = imp_match.group(1)
                if "PKCEOIDCLogoutView" not in block:
                    new_block = block.replace("(", "(\n    PKCEOIDCLogoutView,")
                    u_content = u_content.replace(block, new_block)
            else:
                u_content = f"from {mod_name} import PKCEOIDCLogoutView\n" + u_content

            changes.append(f"Updated {url_file.name} to route oidc/logout/ through PKCEOIDCLogoutView")
            file_modified = True

        if file_modified and apply:
            url_file.write_text(u_content, encoding="utf-8")
            modified = True

    return modified, changes


def run_manage_check(repo_path: Path) -> tuple[bool, str]:
    """Execute manage.py check inside the target repository."""
    cmd = ["uv", "run", "python", "manage.py", "check"]
    env = dict(os.environ)
    env.pop("VIRTUAL_ENV", None)

    try:
        res = subprocess.run(cmd, cwd=repo_path, capture_output=True, text=True, timeout=30, env=env)
        if res.returncode == 0:
            return True, "Passed (uv)"
        else:
            return False, f"Failed: {res.stderr.strip() or res.stdout.strip()}"
    except Exception as exc:
        venv_python = repo_path / ".venv" / "bin" / "python"
        if venv_python.exists():
            try:
                res = subprocess.run([str(venv_python), "manage.py", "check"], cwd=repo_path, capture_output=True, text=True, timeout=30, env=env)
                if res.returncode == 0:
                    return True, "Passed (.venv)"
                else:
                    return False, f"Failed: {res.stderr.strip() or res.stdout.strip()}"
            except Exception as e2:
                return False, f"Execution error: {e2}"
        return False, f"Command error: {exc}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Propagate unified SSO and federated logout across active satellite repositories."
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--apply",
        action="store_true",
        help="Write modifications to disk and execute manage.py check.",
    )
    group.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="Preview modifications without writing to disk (default).",
    )
    parser.add_argument(
        "--repo",
        type=str,
        help="Limit execution to a single repository by directory name.",
    )

    args = parser.parse_args()
    apply = args.apply

    targets, skipped = discover_satellites(BASE_DIR)

    if args.repo:
        targets = [t for t in targets if t.name == args.repo]
        if not targets and args.repo not in skipped:
            print(f"Error: repository '{args.repo}' not found.")
            return 1

    mode_str = "APPLY (live)" if apply else "DRY-RUN (preview)"
    print(f"\n================================================================================")
    print(f"  Fleet Unified SSO & Federated Logout Propagator")
    print(f"  Mode: {mode_str}")
    print(f"  Base directory: {BASE_DIR}")
    print(f"================================================================================\n")

    results: list[dict[str, str]] = []

    # Process Target Satellites
    for repo in targets:
        s_mod, s_changes = patch_settings(repo, apply=apply)
        a_mod, a_changes = patch_pkce_module(repo, apply=apply)
        u_mod, u_changes = patch_urls(repo, apply=apply)

        all_changes = s_changes + a_changes + u_changes
        is_modified = s_mod or a_mod or u_mod

        if not is_modified:
            results.append({
                "repo": repo.name,
                "status": "Already compliant",
                "notes": "Federated logout, silent SSO middleware & settings present",
            })
        else:
            if apply:
                check_ok, check_msg = run_manage_check(repo.path)
                status = "Patched (check OK)" if check_ok else f"Patched (check FAIL: {check_msg})"
            else:
                status = "Needs patch"
            results.append({
                "repo": repo.name,
                "status": status,
                "notes": "; ".join(all_changes),
            })

    # Include Skipped Repositories
    for s_repo, s_reason in sorted(skipped.items()):
        if args.repo and s_repo != args.repo:
            continue
        results.append({
            "repo": s_repo,
            "status": "Skipped",
            "notes": s_reason,
        })

    # Print Summary Table
    print(f"{'Repository':<22} | {'Status':<22} | {'Notes / Actions'}")
    print("-" * 105)
    for res in sorted(results, key=lambda x: (x["status"] == "Skipped", x["repo"])):
        print(f"{res['repo']:<22} | {res['status']:<22} | {res['notes']}")
    print("-" * 105)
    print(f"Total satellites examined: {len(results)} ({len(targets)} active targets, {len(skipped)} skipped)\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
