#!/usr/bin/env python3
"""
audit_satellite_auth.py — Fleet-Wide Satellite OIDC/PKCE Validator & Auto-Healer.

Audits any iyou_ satellite repository against the Golden Reference
(`templates/core/auth_pkce.py`) and the Canonical Onboarding Contract
(`docs/ecosystem_shared/ONBOARD_APP.md`).

Usage:
    python scripts/audit_satellite_auth.py ../iyou_chat
    python scripts/audit_satellite_auth.py ../iyou_dine --fix
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent.parent
GOLDEN_AUTH_PKCE = HUB_ROOT / "templates" / "core" / "auth_pkce.py"


def _check_auth_pkce(repo_dir: Path) -> list[str]:
    """Validate apps/core/auth_pkce.py against the golden contract."""
    issues: list[str] = []
    auth_file = repo_dir / "apps" / "core" / "auth_pkce.py"

    if not auth_file.is_file():
        issues.append("Missing apps/core/auth_pkce.py")
        return issues

    content = auth_file.read_text(encoding="utf-8")

    if "class PKCEAuthenticationBackend(ModelBackend)" not in content:
        issues.append(
            "apps/core/auth_pkce.py: PKCEAuthenticationBackend must inherit from ModelBackend"
        )

    if "def verify_claims(" not in content or '"sub" not in claims' not in content:
        issues.append(
            "apps/core/auth_pkce.py: Missing verify_claims(self, claims) checking '\"sub\" not in claims'"
        )

    if "def get_user(" not in content:
        issues.append(
            "apps/core/auth_pkce.py: Missing get_user(self, user_id) for session rehydration"
        )

    if "set_unusable_password()" not in content:
        issues.append(
            "apps/core/auth_pkce.py: Missing user.set_unusable_password() enforcement"
        )

    for required_cls in (
        "class PKCEOIDCAuthenticationRequestView",
        "class PKCEOIDCAuthenticationCallbackView",
        "class PKCEOIDCLogoutView",
    ):
        if required_cls not in content:
            issues.append(f"apps/core/auth_pkce.py: Missing {required_cls}")

    if "data=" not in content:
        issues.append(
            "apps/core/auth_pkce.py: Token exchange must use form-urlencoded (data=...)"
        )

    return issues


def _check_settings(repo_dir: Path) -> list[str]:
    """Validate config/settings.py against the canonical OIDC settings contract."""
    issues: list[str] = []
    settings_file = repo_dir / "config" / "settings.py"

    if not settings_file.is_file():
        issues.append("Missing config/settings.py")
        return issues

    content = settings_file.read_text(encoding="utf-8")

    if (
        'SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"' not in content
        and "SESSION_ENGINE = 'django.contrib.sessions.backends.signed_cookies'" not in content
    ):
        issues.append(
            'config/settings.py: Missing SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"'
        )

    if "HTTP_X_FORWARDED_PROTO" not in content or "SECURE_PROXY_SSL_HEADER" not in content:
        issues.append(
            'config/settings.py: Missing SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")'
        )

    if not re.search(r"^\s*USE_X_FORWARDED_HOST\s*=\s*True\b", content, re.MULTILINE):
        issues.append("config/settings.py: Missing USE_X_FORWARDED_HOST = True")

    if not re.search(
        r'^\s*LOGIN_URL\s*=\s*["\'](/oidc/authenticate/|oidc_authentication_init)["\']',
        content,
        re.MULTILINE,
    ):
        issues.append(
            'config/settings.py: LOGIN_URL must be "/oidc/authenticate/" (or "oidc_authentication_init")'
        )

    has_valid_login_redirect = bool(
        re.search(r'^\s*LOGIN_REDIRECT_URL\s*=\s*["\']/["\']', content, re.MULTILINE)
        or re.search(
            r'^\s*LOGIN_REDIRECT_URL\s*=.*default\s*=\s*["\']/["\']',
            content,
            re.MULTILINE,
        )
    )
    if not has_valid_login_redirect:
        issues.append('config/settings.py: LOGIN_REDIRECT_URL must default to "/"')

    if "apps.core.auth_pkce.PKCEAuthenticationBackend" not in content:
        issues.append(
            'config/settings.py: AUTHENTICATION_BACKENDS must include "apps.core.auth_pkce.PKCEAuthenticationBackend"'
        )

    return issues


def _check_urls(repo_dir: Path) -> list[str]:
    """Validate config/urls.py mounts /oidc/authenticate/, /oidc/callback/, and /oidc/logout/."""
    issues: list[str] = []
    urls_file = repo_dir / "config" / "urls.py"

    if not urls_file.is_file():
        issues.append("Missing config/urls.py")
        return issues

    content = urls_file.read_text(encoding="utf-8")

    for route in ("oidc/authenticate/", "oidc/callback/", "oidc/logout/"):
        if route not in content:
            issues.append(f"config/urls.py: Missing route '{route}'")

    return issues


def _fix_repo(repo_dir: Path) -> list[str]:
    """Auto-heal target satellite repository to match the Golden Reference."""
    actions: list[str] = []

    # 1. Copy golden templates/core/auth_pkce.py -> apps/core/auth_pkce.py
    target_auth = repo_dir / "apps" / "core" / "auth_pkce.py"
    target_auth.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GOLDEN_AUTH_PKCE, target_auth)
    actions.append("Copied templates/core/auth_pkce.py -> apps/core/auth_pkce.py")

    # 2. Patch config/settings.py if needed
    settings_file = repo_dir / "config" / "settings.py"
    if settings_file.is_file():
        content = settings_file.read_text(encoding="utf-8")
        modified = False

        if (
            'SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"' not in content
            and "SESSION_ENGINE = 'django.contrib.sessions.backends.signed_cookies'" not in content
        ):
            if "SESSION_COOKIE_NAME" in content:
                content = content.replace(
                    "SESSION_COOKIE_NAME",
                    'SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"\nSESSION_COOKIE_NAME',
                    1,
                )
            else:
                content += '\nSESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"\n'
            modified = True
            actions.append(
                'Patched config/settings.py: added SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"'
            )

        if "HTTP_X_FORWARDED_PROTO" not in content or "SECURE_PROXY_SSL_HEADER" not in content:
            content += '\nSECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")\n'
            modified = True
            actions.append("Patched config/settings.py: added SECURE_PROXY_SSL_HEADER")

        if not re.search(r"^\s*USE_X_FORWARDED_HOST\s*=\s*True\b", content, re.MULTILINE):
            content += "\nUSE_X_FORWARDED_HOST = True\n"
            modified = True
            actions.append("Patched config/settings.py: added USE_X_FORWARDED_HOST = True")

        if not re.search(
            r'^\s*LOGIN_URL\s*=\s*["\'](/oidc/authenticate/|oidc_authentication_init)["\']',
            content,
            re.MULTILINE,
        ):
            if re.search(r"^\s*LOGIN_URL\s*=.*$", content, re.MULTILINE):
                content = re.sub(
                    r"^\s*LOGIN_URL\s*=.*$",
                    'LOGIN_URL = "/oidc/authenticate/"',
                    content,
                    count=1,
                    flags=re.MULTILINE,
                )
            else:
                content += '\nLOGIN_URL = "/oidc/authenticate/"\n'
            modified = True
            actions.append('Patched config/settings.py: set LOGIN_URL = "/oidc/authenticate/"')

        has_valid_login_redirect = bool(
            re.search(r'^\s*LOGIN_REDIRECT_URL\s*=\s*["\']/["\']', content, re.MULTILINE)
            or re.search(
                r'^\s*LOGIN_REDIRECT_URL\s*=.*default\s*=\s*["\']/["\']',
                content,
                re.MULTILINE,
            )
        )
        if not has_valid_login_redirect:
            if re.search(r"^\s*LOGIN_REDIRECT_URL\s*=.*$", content, re.MULTILINE):
                content = re.sub(
                    r"^\s*LOGIN_REDIRECT_URL\s*=.*$",
                    'LOGIN_REDIRECT_URL = "/"',
                    content,
                    count=1,
                    flags=re.MULTILINE,
                )
            else:
                content += '\nLOGIN_REDIRECT_URL = "/"\n'
            if re.search(r"^\s*LOGOUT_REDIRECT_URL\s*=.*$", content, re.MULTILINE):
                content = re.sub(
                    r"^\s*LOGOUT_REDIRECT_URL\s*=.*$",
                    'LOGOUT_REDIRECT_URL = "/"',
                    content,
                    count=1,
                    flags=re.MULTILINE,
                )
            modified = True
            actions.append('Patched config/settings.py: set LOGIN_REDIRECT_URL = "/"')

        if "apps.core.auth_pkce.PKCEAuthenticationBackend" not in content:
            content += (
                '\nAUTHENTICATION_BACKENDS = [\n'
                '    "apps.core.auth_pkce.PKCEAuthenticationBackend",\n'
                '    "django.contrib.auth.backends.ModelBackend",\n'
                ']\n'
            )
            modified = True
            actions.append("Patched config/settings.py: set canonical AUTHENTICATION_BACKENDS")

        if modified:
            settings_file.write_text(content, encoding="utf-8")

    # 3. Patch config/urls.py if needed
    urls_file = repo_dir / "config" / "urls.py"
    if urls_file.is_file():
        ucontent = urls_file.read_text(encoding="utf-8")
        if (
            "OIDCLogoutView.as_view()" in ucontent
            and "from apps.core.auth_pkce import (" in ucontent
            and "PKCEOIDCLogoutView" not in ucontent
        ):
            ucontent = ucontent.replace(
                "from django.urls import include, path\nfrom mozilla_django_oidc.views import OIDCLogoutView\n",
                "from django.urls import include, path\n",
            )
            ucontent = ucontent.replace(
                "from apps.core.auth_pkce import (\n    PKCEOIDCAuthenticationCallbackView,\n    PKCEOIDCAuthenticationRequestView,\n)",
                "from apps.core.auth_pkce import (\n    PKCEOIDCAuthenticationCallbackView,\n    PKCEOIDCAuthenticationRequestView,\n    PKCEOIDCLogoutView,\n)",
            )
            ucontent = ucontent.replace(
                "OIDCLogoutView.as_view()",
                "PKCEOIDCLogoutView.as_view()",
            )
            urls_file.write_text(ucontent, encoding="utf-8")
            actions.append("Patched config/urls.py: wired PKCEOIDCLogoutView")

    return actions


def audit_repo(repo_dir: Path, fix: bool = False) -> int:
    """Run all audit checks on a satellite repo and return number of issues remaining."""
    repo_dir = repo_dir.resolve()
    if not repo_dir.is_dir():
        print(f"✗ Repository directory not found: {repo_dir}", file=sys.stderr)
        return 1

    print(f"═══ Auditing Satellite Auth: {repo_dir.name} ({repo_dir}) ═══")

    if fix:
        actions = _fix_repo(repo_dir)
        for act in actions:
            print(f"  [FIX] {act}")

    issues: list[str] = []
    issues.extend(_check_auth_pkce(repo_dir))
    issues.extend(_check_settings(repo_dir))
    issues.extend(_check_urls(repo_dir))

    if not issues:
        print(f"  ✓ {repo_dir.name}: CLEAN (0 issues)")
        return 0

    print(f"  ✗ {repo_dir.name}: {len(issues)} issue(s) found:")
    for issue in issues:
        print(f"    - {issue}")
    return len(issues)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit and auto-heal satellite OIDC/PKCE authentication configuration."
    )
    parser.add_argument(
        "repo",
        type=Path,
        help="Path to target satellite repository (e.g. ../iyou_dine)",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Copy golden templates/core/auth_pkce.py and patch missing settings.",
    )
    args = parser.parse_args()
    issue_count = audit_repo(args.repo, fix=args.fix)
    return 0 if issue_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
