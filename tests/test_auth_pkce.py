"""Self-contained unit tests for the canonical PKCE reference module.

omni_social is a documentation hub with no Django runtime installed, so these
tests install minimal stdlib stand-ins for Django / mozilla_django_oidc before
loading ``templates/core/auth_pkce.py`` by file path.  Run with:

    .venv/bin/python -m unittest discover -s tests -v
"""

from __future__ import annotations

import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
REFERENCE = REPO_ROOT / "templates" / "core" / "auth_pkce.py"
MIRROR = REPO_ROOT / "templates" / "utils" / "auth_pkce.py"


# ---------------------------------------------------------------------------
# Minimal framework stand-ins
# ---------------------------------------------------------------------------

class FakeResponse:
    def __init__(self, url: str | None = None) -> None:
        self.url = url
        self.deleted_cookies: list[tuple[str, str | None]] = []

    def delete_cookie(self, key: str, domain: str | None = None) -> None:
        self.deleted_cookies.append((key, domain))


class FakeSettings:
    def __init__(self, **values: object) -> None:
        self._values = dict(values)

    def __getattr__(self, name: str) -> object:
        try:
            return self._values[name]
        except KeyError as exc:
            raise AttributeError(name) from exc

    def set(self, **values: object) -> None:
        self._values.update(values)

    def clear(self) -> None:
        self._values.clear()


settings = FakeSettings()


def _module(name: str) -> types.ModuleType:
    mod = types.ModuleType(name)
    sys.modules[name] = mod
    return mod


def install_stubs() -> None:
    django = _module("django")
    django_conf = _module("django.conf")
    django_conf.settings = settings

    django_contrib = _module("django.contrib")
    auth = _module("django.contrib.auth")
    django_contrib.auth = auth
    auth.get_user_model = lambda: object
    auth.login = mock.Mock()
    auth.logout = mock.Mock()

    backends = _module("django.contrib.auth.backends")
    backends.ModelBackend = type("ModelBackend", (), {})

    http = _module("django.http")
    http.HttpRequest = type("HttpRequest", (), {})
    http.HttpResponse = FakeResponse
    http.HttpResponseRedirect = FakeResponse

    shortcuts = _module("django.shortcuts")
    shortcuts.redirect = lambda url: FakeResponse(url)

    urls = _module("django.urls")
    urls.reverse = lambda name: {
        "oidc_authentication_init": "/oidc/authenticate/",
    }[name]

    utils = _module("django.utils")
    crypto = _module("django.utils.crypto")
    utils.crypto = crypto
    crypto.get_random_string = lambda size: "x" * size

    requests = _module("requests")
    requests.ConnectionError = type("ConnectionError", (Exception,), {})
    requests.Timeout = type("Timeout", (Exception,), {})
    requests.RequestException = type("RequestException", (Exception,), {})
    requests.post = mock.Mock(side_effect=AssertionError("unexpected token request"))
    requests.get = mock.Mock(side_effect=AssertionError("unexpected userinfo request"))
    requests_auth = _module("requests.auth")
    requests_auth.HTTPBasicAuth = lambda *a, **kw: None
    requests.auth = requests_auth

    oidc = _module("mozilla_django_oidc")
    oidc_auth = _module("mozilla_django_oidc.auth")
    oidc_auth.OIDCAuthenticationBackend = type("OIDCAuthenticationBackend", (), {})

    oidc_utils = _module("mozilla_django_oidc.utils")
    oidc_utils.absolutify = lambda request, path: path
    oidc_utils.add_state_and_verifier_and_nonce_to_session = mock.Mock()
    oidc_utils.get_next_url = lambda request, name: (request.GET or {}).get(name)

    oidc_views = _module("mozilla_django_oidc.views")

    class BaseRequestView:
        OIDC_RP_CLIENT_ID = "test-satellite-client"
        OIDC_OP_AUTH_ENDPOINT = "https://iyou.me/openid/authorize/"

        @staticmethod
        def get_settings(key, default=None):
            return getattr(settings, key, default)

        def get_extra_params(self, request):
            return dict(getattr(settings, "OIDC_AUTH_REQUEST_EXTRA_PARAMS", {}) or {})

    class BaseCallbackView:
        def get(self, request):
            return self.login_failure()

        def login_failure(self):
            return FakeResponse(getattr(settings, "LOGIN_REDIRECT_URL_FAILURE", "/"))

        @property
        def success_url(self):
            return getattr(settings, "LOGIN_REDIRECT_URL", "/")

    oidc_views.OIDCAuthenticationRequestView = BaseRequestView
    oidc_views.OIDCAuthenticationCallbackView = BaseCallbackView
    oidc_views.OIDCLogoutView = type("OIDCLogoutView", (), {})
    oidc_views.get_next_url = oidc_utils.get_next_url
    oidc.auth = oidc_auth
    oidc.utils = oidc_utils
    oidc.views = oidc_views


install_stubs()
_spec = importlib.util.spec_from_file_location("auth_pkce_reference", REFERENCE)
assert _spec and _spec.loader
ref = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = ref
_spec.loader.exec_module(ref)


# ---------------------------------------------------------------------------
# Test doubles
# ---------------------------------------------------------------------------

class FakeSession(dict):
    def __init__(self, **values: object) -> None:
        super().__init__(values)
        self.saves = 0

    def save(self) -> None:
        self.saves += 1


class FakeUser:
    def __init__(self, authenticated: bool = False) -> None:
        self.is_authenticated = authenticated


class FakeRequest:
    def __init__(
        self,
        *,
        method: str = "GET",
        path: str = "/",
        query: dict | None = None,
        cookies: dict | None = None,
        authenticated: bool = False,
        session: FakeSession | None = None,
    ) -> None:
        self.method = method
        self.path = path
        self.GET = query or {}
        self.COOKIES = cookies or {}
        self.user = FakeUser(authenticated)
        self.session = session if session is not None else FakeSession()

    def get_full_path(self) -> str:
        return self.path


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class BaseTest(unittest.TestCase):
    def setUp(self) -> None:
        settings.clear()
        settings.set(
            IDP_BASE_PUBLIC_URL="https://iyou.me",
            IDP_LOGOUT_RETURN_URL="/",
            DEBUG=False,
            LOGIN_REDIRECT_URL="/",
            LOGIN_REDIRECT_URL_FAILURE="/oidc/failure",
        )


class FederatedLogoutTests(BaseTest):
    def test_get_and_post_chain_to_idp_and_clear_local_session(self):
        for method in ("get", "post"):
            with self.subTest(method=method):
                req = FakeRequest()
                with mock.patch.object(ref, "logout") as local_logout:
                    result = getattr(ref.PKCEOIDCLogoutView(), method)(req)
                self.assertEqual(
                    result.url, "https://iyou.me/auth/logout/?next=%2F"
                )
                local_logout.assert_called_once_with(req)
                self.assertEqual(
                    result.deleted_cookies,
                    [(ref.SSO_HINT_COOKIE, ".iyou.me")],
                )

    def test_debug_uses_host_only_cookie_and_custom_settings(self):
        settings.set(
            IDP_BASE_PUBLIC_URL="https://idp.example.test/",
            IDP_LOGOUT_RETURN_URL="https://iyou.me/",
            DEBUG=True,
        )
        req = FakeRequest()
        with mock.patch.object(ref, "logout"):
            result = ref.PKCEOIDCLogoutView().post(req)
        self.assertEqual(
            result.url,
            "https://idp.example.test/auth/logout/?next=https%3A%2F%2Fiyou.me%2F",
        )
        self.assertEqual(result.deleted_cookies, [(ref.SSO_HINT_COOKIE, None)])


class SilentSSOMiddlewareTests(BaseTest):
    def _middleware(self):
        seen = []
        mw = ref.SilentSSOMiddleware(lambda request: seen.append(request) or "passthrough")
        return mw, seen

    def test_probe_redirects_once_and_records_state(self):
        mw, seen = self._middleware()
        req = FakeRequest(cookies={ref.SSO_HINT_COOKIE: "1"})
        result = mw(req)
        self.assertEqual(result.url, "/oidc/authenticate/")
        self.assertTrue(req.session[ref.SESSION_KEY_SSO_SILENT_INFLIGHT])
        self.assertEqual(req.session[ref.SESSION_KEY_OIDC_LOGIN_NEXT], "/")
        self.assertEqual(req.session.saves, 1)
        self.assertEqual(seen, [])

    def test_no_probe_when_authenticated_or_cookie_missing(self):
        mw, seen = self._middleware()
        for req in (
            FakeRequest(authenticated=True, cookies={ref.SSO_HINT_COOKIE: "1"}),
            FakeRequest(),
        ):
            with self.subTest(req=req):
                self.assertEqual(mw(req), "passthrough")
                self.assertNotIn(ref.SESSION_KEY_SSO_SILENT_INFLIGHT, req.session)
        self.assertEqual(len(seen), 2)

    def test_no_probe_on_exempt_paths_post_or_error_query(self):
        mw, seen = self._middleware()
        cases = [
            FakeRequest(path=p, cookies={ref.SSO_HINT_COOKIE: "1"})
            for p in ref.SilentSSOMiddleware.EXEMPT_PREFIXES
        ]
        cases += [
            FakeRequest(method="POST", cookies={ref.SSO_HINT_COOKIE: "1"}),
            FakeRequest(query={"error": "login_required"}, cookies={ref.SSO_HINT_COOKIE: "1"}),
        ]
        for req in cases:
            with self.subTest(path=req.path, method=req.method):
                self.assertEqual(mw(req), "passthrough")
                self.assertNotIn(ref.SESSION_KEY_SSO_SILENT_INFLIGHT, req.session)
        self.assertEqual(len(seen), len(cases))

    def test_no_probe_when_attempted_or_inflight_latched(self):
        mw, seen = self._middleware()
        for key in (
            ref.SESSION_KEY_SSO_SILENT_ATTEMPTED,
            ref.SESSION_KEY_SSO_SILENT_INFLIGHT,
        ):
            req = FakeRequest(cookies={ref.SSO_HINT_COOKIE: "1"}, session=FakeSession(**{key: True}))
            with self.subTest(key=key):
                self.assertEqual(mw(req), "passthrough")
        self.assertEqual(len(seen), 2)

    def test_disabled_by_setting(self):
        settings.set(SSO_SILENT_ENABLED=False)
        mw, seen = self._middleware()
        req = FakeRequest(cookies={ref.SSO_HINT_COOKIE: "1"})
        self.assertEqual(mw(req), "passthrough")
        self.assertEqual(len(seen), 1)


class SilentRequestViewTests(BaseTest):
    def test_inflight_flag_adds_prompt_none_and_is_consumed(self):
        req = FakeRequest(session=FakeSession(**{ref.SESSION_KEY_SSO_SILENT_INFLIGHT: True}))
        params = ref.PKCEOIDCAuthenticationRequestView().get_extra_params(req)
        self.assertEqual(params, {"prompt": "none"})
        self.assertNotIn(ref.SESSION_KEY_SSO_SILENT_INFLIGHT, req.session)

    def test_interactive_request_has_no_prompt_and_settings_not_mutated(self):
        settings.set(OIDC_AUTH_REQUEST_EXTRA_PARAMS={"foo": "bar"})
        req = FakeRequest()
        view = ref.PKCEOIDCAuthenticationRequestView()
        first = view.get_extra_params(req)
        first["mutated"] = True
        second = view.get_extra_params(req)
        self.assertEqual(first, {"foo": "bar", "mutated": True})
        self.assertEqual(second, {"foo": "bar"})
        self.assertNotIn("prompt", second)


class SilentCallbackTests(BaseTest):
    def test_silent_error_returns_cleanly_without_banner(self):
        for error in sorted(ref.SILENT_SSO_ERRORS):
            with self.subTest(error=error):
                session = FakeSession(
                    **{
                        ref.SESSION_KEY_SSO_SILENT_INFLIGHT: True,
                        ref.SESSION_KEY_OIDC_LOGIN_NEXT: "/original?x=1",
                    }
                )
                req = FakeRequest(query={"error": error}, session=session)
                view = ref.PKCEOIDCAuthenticationCallbackView()
                view.request = req
                result = view.login_failure()
                self.assertEqual(result.url, "/original?x=1")
                self.assertTrue(session[ref.SESSION_KEY_SSO_SILENT_ATTEMPTED])
                self.assertNotIn(ref.SESSION_KEY_SSO_SILENT_INFLIGHT, session)

    def test_cookie_only_fallback_uses_default_redirect(self):
        req = FakeRequest(
            query={"error": "interaction_required"},
            cookies={ref.SSO_HINT_COOKIE: "1"},
        )
        view = ref.PKCEOIDCAuthenticationCallbackView()
        view.request = req
        result = view.login_failure()
        self.assertEqual(result.url, "/")
        self.assertTrue(req.session[ref.SESSION_KEY_SSO_SILENT_ATTEMPTED])

    def test_non_silent_error_delegates_to_library(self):
        req = FakeRequest(query={"error": "access_denied"})
        view = ref.PKCEOIDCAuthenticationCallbackView()
        view.request = req
        result = view.login_failure()
        self.assertEqual(result.url, "/oidc/failure")
        self.assertNotIn(ref.SESSION_KEY_SSO_SILENT_ATTEMPTED, req.session)

    def test_login_success_clears_silent_latches(self):
        session = FakeSession(
            **{
                ref.SESSION_KEY_SSO_SILENT_ATTEMPTED: True,
                ref.SESSION_KEY_SSO_SILENT_INFLIGHT: True,
            }
        )
        view = ref.PKCEOIDCAuthenticationCallbackView()
        view.request = FakeRequest(session=session)
        view.user = None
        view.login_success()
        self.assertNotIn(ref.SESSION_KEY_SSO_SILENT_ATTEMPTED, session)
        self.assertNotIn(ref.SESSION_KEY_SSO_SILENT_INFLIGHT, session)


class MirrorTests(unittest.TestCase):
    def test_core_and_utils_reference_are_byte_identical(self):
        self.assertEqual(REFERENCE.read_bytes(), MIRROR.read_bytes())


if __name__ == "__main__":
    unittest.main()
