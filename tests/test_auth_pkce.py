"""Self-contained unit tests for the canonical PKCE reference module.

omni_social is a documentation hub with no Django runtime installed, so these
tests install minimal stdlib stand-ins for Django / mozilla_django_oidc before
loading ``templates/core/auth_pkce.py`` by file path.  Run with:

    .venv/bin/python -m unittest discover -s tests -v
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
import types
import unittest
from pathlib import Path
from typing import Any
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


class FakeJsonResponse(FakeResponse):
    def __init__(self, data: Any, status: int = 200, **kwargs: Any) -> None:
        super().__init__()
        self.data = data
        self.status_code = status

    @property
    def status(self) -> int:
        return self.status_code


class FakeCache:
    def __init__(self) -> None:
        self._storage: dict[str, str] = {}

    def add(self, key: str, value: str, timeout: int | None = None) -> bool:
        if key in self._storage:
            return False
        self._storage[key] = value
        return True

    def get(self, key: str, default: Any = None) -> Any:
        return self._storage.get(key, default)

    def set(self, key: str, value: str, timeout: int | None = None) -> None:
        self._storage[key] = value

    def clear(self) -> None:
        self._storage.clear()


fake_cache = FakeCache()


class FakeUserInstance:
    def __init__(self, username: str) -> None:
        self.username = username
        self.unusable_password = False
        self.saved = False
        self.backend = None

    def set_unusable_password(self) -> None:
        self.unusable_password = True

    def save(self, *args: Any, **kwargs: Any) -> None:
        self.saved = True


class FakeUserManager:
    def __init__(self) -> None:
        self.users: dict[str, FakeUserInstance] = {}
        self._target_username: str | None = None

    def filter(self, username: str | None = None, **kwargs: Any) -> FakeUserManager:
        self._target_username = username
        return self

    def first(self) -> FakeUserInstance | None:
        if self._target_username and self._target_username in self.users:
            return self.users[self._target_username]
        return None

    def create_user(self, username: str, **kwargs: Any) -> FakeUserInstance:
        user = FakeUserInstance(username)
        self.users[username] = user
        return user


fake_user_manager = FakeUserManager()


class FakeUserModel:
    objects = fake_user_manager

    def __init__(self, username: str) -> None:
        self.username = username
        self.unusable_password = False
        self.saved = False

    def set_unusable_password(self) -> None:
        self.unusable_password = True

    def save(self, *args: Any, **kwargs: Any) -> None:
        self.saved = True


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
    auth.get_user_model = lambda: FakeUserModel
    auth.login = mock.Mock()
    auth.logout = mock.Mock()

    backends = _module("django.contrib.auth.backends")
    backends.ModelBackend = type("ModelBackend", (), {})

    django_core = _module("django.core")
    django_core_cache = _module("django.core.cache")
    django_core_cache.cache = fake_cache
    django_core.cache = django_core_cache
    django.core = django_core

    class BaseView:
        @classmethod
        def as_view(cls, **initkwargs: Any):
            def view(request: Any, *args: Any, **kwargs: Any):
                self = cls(**initkwargs)
                return self.dispatch(request, *args, **kwargs)

            return view

        def dispatch(self, request: Any, *args: Any, **kwargs: Any):
            handler = getattr(self, request.method.lower(), None)
            if handler is None:
                return FakeJsonResponse({"error": "method_not_allowed"}, status=405)
            return handler(request, *args, **kwargs)

    django_views = _module("django.views")
    django_views.View = BaseView
    django_views_generic = _module("django.views.generic")
    django_views_generic.View = BaseView
    django_views.generic = django_views_generic

    django_views_decorators = _module("django.views.decorators")
    django_views_decorators_csrf = _module("django.views.decorators.csrf")
    django_views_decorators_csrf.csrf_exempt = lambda fn: fn
    django_views_decorators.csrf = django_views_decorators_csrf
    django_views.decorators = django_views_decorators
    django.views = django_views

    http = _module("django.http")
    http.HttpRequest = type("HttpRequest", (), {})
    http.HttpResponse = FakeResponse
    http.HttpResponseRedirect = FakeResponse
    http.JsonResponse = FakeJsonResponse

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

    django_utils_decorators = _module("django.utils.decorators")
    django_utils_decorators.method_decorator = lambda dec, name="dispatch": (lambda cls: cls)
    utils.decorators = django_utils_decorators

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
        self.modified = False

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
        body: bytes = b"",
    ) -> None:
        self.method = method
        self.path = path
        self.GET = query or {}
        self.COOKIES = cookies or {}
        self.user = FakeUser(authenticated)
        self.session = session if session is not None else FakeSession()
        self.body = body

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
            OIDC_RP_CLIENT_ID="test-satellite-client",
            OFFLINE_AUTH_FALLBACK_ENABLED=True,
        )
        fake_cache.clear()
        fake_user_manager.users.clear()
        ref.auth.login.reset_mock()
        ref.auth.logout.reset_mock()
        ref.logout.reset_mock()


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


def _b58encode(b: bytes) -> str:
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    n = int.from_bytes(b, "big")
    res = []
    while n > 0:
        n, r = divmod(n, 58)
        res.append(alphabet[r])
    pad = len(b) - len(b.lstrip(b"\x00"))
    return (alphabet[0] * pad) + "".join(reversed(res))


def _make_offline_vp(
    *,
    client_id: str = "test-satellite-client",
    challenge: str = "test_challenge_nonce_12345",
    issued_at: int | None = None,
    expires_at: int | None = None,
    holder_override: str | None = None,
    tamper_sig: bool = False,
    extra_vp_fields: dict | None = None,
):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    priv = Ed25519PrivateKey.generate()
    raw_pub = priv.public_key().public_bytes_raw()
    holder = holder_override or ("did:key:z" + _b58encode(b"\xed\x01" + raw_pub))

    now = int(time.time())
    iat = issued_at if issued_at is not None else now
    exp = expires_at if expires_at is not None else (iat + 300)

    vp: dict[str, Any] = {
        "@context": ["https://www.w3.org/2018/credentials/v1"],
        "type": ["VerifiablePresentation"],
        "holder": holder,
        "issuer": holder,
        "challenge": challenge,
        "audience": client_id,
        "issued_at": iat,
        "expires_at": exp,
        "verifiableCredential": [],
    }
    if extra_vp_fields:
        vp.update(extra_vp_fields)

    canon_keys = [
        "@context",
        "type",
        "holder",
        "challenge",
        "audience",
        "issued_at",
        "expires_at",
        "verifiableCredential",
        "issuer",
    ]
    canon_dict = {k: vp[k] for k in canon_keys if k in vp}
    canon_bytes = json.dumps(canon_dict, separators=(",", ":")).encode("utf-8")
    sig = priv.sign(canon_bytes)
    sig_val = "00" * 64 if tamper_sig else sig.hex()

    vp["proof"] = {
        "type": "Ed25519Signature2020",
        "proofValue": sig_val,
    }
    return priv, holder, challenge, vp


class PKCEOIDCOfflineFallbackViewTests(BaseTest):
    def test_valid_offline_vp_acceptance(self):
        priv, holder, challenge, vp = _make_offline_vp()
        body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")
        req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)

        view = ref.PKCEOIDCOfflineFallbackView.as_view()
        resp = view(req)

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data.get("status"), "ok")
        self.assertTrue(resp.data.get("authenticated"))
        self.assertEqual(resp.data.get("auth_method"), "did:offline_enclave")
        self.assertEqual(resp.data.get("account_tier"), "sovereign")
        self.assertEqual(resp.data.get("offline_session_expires_at"), vp["expires_at"])

        # Session assertions
        self.assertEqual(req.session.get("auth_method"), "did:offline_enclave")
        self.assertEqual(req.session.get("account_tier"), "sovereign")
        self.assertEqual(req.session.get("offline_session_expires_at"), vp["expires_at"])
        self.assertTrue(req.session.get("is_sovereign"))
        self.assertTrue(req.session.get("offline_enclave_active"))

        # Auth login called
        ref.auth.login.assert_called_once()

    def test_audience_mismatch_rejection(self):
        priv, holder, challenge, vp = _make_offline_vp(client_id="mismatched-client-id")
        body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")
        req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)

        resp = ref.PKCEOIDCOfflineFallbackView.as_view()(req)
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(resp.data.get("error"), "invalid_grant")
        self.assertIn("Audience mismatch", resp.data.get("message", ""))
        ref.auth.login.assert_not_called()

    def test_ttl_exceeding_300s_rejection(self):
        now = int(time.time())
        priv, holder, challenge, vp = _make_offline_vp(issued_at=now, expires_at=now + 301)
        body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")
        req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)

        resp = ref.PKCEOIDCOfflineFallbackView.as_view()(req)
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(resp.data.get("error"), "invalid_grant")
        self.assertIn("Assertion TTL", resp.data.get("message", ""))

    def test_expired_assertion_rejection(self):
        now = int(time.time())
        priv, holder, challenge, vp = _make_offline_vp(issued_at=now - 200, expires_at=now - 50)
        body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")
        req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)

        resp = ref.PKCEOIDCOfflineFallbackView.as_view()(req)
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(resp.data.get("error"), "invalid_grant")
        self.assertIn("expired", resp.data.get("message", "").lower())

    def test_nonce_replay_rejection(self):
        priv, holder, challenge, vp = _make_offline_vp(challenge="single_use_nonce_replay_test")
        body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")

        # First attempt: succeeds
        req1 = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)
        resp1 = ref.PKCEOIDCOfflineFallbackView.as_view()(req1)
        self.assertEqual(resp1.status_code, 200)

        # Second attempt with same challenge: fails closed
        req2 = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)
        resp2 = ref.PKCEOIDCOfflineFallbackView.as_view()(req2)
        self.assertEqual(resp2.status_code, 400)
        self.assertEqual(resp2.data.get("error"), "invalid_grant")
        self.assertIn("replay", resp2.data.get("message", "").lower())

    def test_tampered_signature_rejection(self):
        priv, holder, challenge, vp = _make_offline_vp(tamper_sig=True)
        body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")
        req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)

        resp = ref.PKCEOIDCOfflineFallbackView.as_view()(req)
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(resp.data.get("error"), "invalid_grant")
        self.assertIn("signature verification failed", resp.data.get("message", "").lower())

    def test_unsupported_did_method_rejection(self):
        for bad_did in ("did:web:iyou.me:user:123", "did:key:zQ3shokFsqAsjptSnj8UuqKDPK"):
            with self.subTest(did=bad_did):
                priv, holder, challenge, vp = _make_offline_vp(holder_override=bad_did)
                body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")
                req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)

                resp = ref.PKCEOIDCOfflineFallbackView.as_view()(req)
                self.assertEqual(resp.status_code, 400)
                self.assertEqual(resp.data.get("error"), "invalid_grant")

    def test_dependent_claims_fail_closed_rejection(self):
        # VP with dep.* top-level claim
        priv, holder, challenge, vp = _make_offline_vp(extra_vp_fields={"dep.guardian": "did:key:z6Mk..."})
        body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")
        req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)

        resp = ref.PKCEOIDCOfflineFallbackView.as_view()(req)
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(resp.data.get("error"), "dependent_claims_offline_prohibited")

        # VP with nested dep.* inside verifiableCredential
        priv, holder, challenge, vp2 = _make_offline_vp(
            extra_vp_fields={"verifiableCredential": [{"dep_minor_flag": True}]}
        )
        body2 = json.dumps({"vp": vp2, "challenge": challenge}).encode("utf-8")
        req2 = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body2)

        resp2 = ref.PKCEOIDCOfflineFallbackView.as_view()(req2)
        self.assertEqual(resp2.status_code, 403)
        self.assertEqual(resp2.data.get("error"), "dependent_claims_offline_prohibited")

        # VP with nested dep.* inside credentialSubject
        priv, holder, challenge, vp3 = _make_offline_vp(
            extra_vp_fields={
                "verifiableCredential": [
                    {"credentialSubject": {"dep.bracket": "U14"}}
                ]
            }
        )
        body3 = json.dumps({"vp": vp3, "challenge": challenge}).encode("utf-8")
        req3 = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body3)

        resp3 = ref.PKCEOIDCOfflineFallbackView.as_view()(req3)
        self.assertEqual(resp3.status_code, 403)
        self.assertEqual(resp3.data.get("error"), "dependent_claims_offline_prohibited")

        # VP carrying a DependentTokenSlot VC type marker
        priv, holder, challenge, vp4 = _make_offline_vp(
            extra_vp_fields={
                "verifiableCredential": [
                    {"type": ["VerifiableCredential", "DependentTokenSlot"]}
                ]
            }
        )
        body4 = json.dumps({"vp": vp4, "challenge": challenge}).encode("utf-8")
        req4 = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body4)

        resp4 = ref.PKCEOIDCOfflineFallbackView.as_view()(req4)
        self.assertEqual(resp4.status_code, 403)
        self.assertEqual(resp4.data.get("error"), "dependent_claims_offline_prohibited")

    def test_valid_offline_challenge_response_envelope_acceptance(self):
        priv, holder, challenge, vp = _make_offline_vp(
            challenge="offline_challenge_response_envelope_nonce"
        )
        body = json.dumps(
            {
                "type": "OFFLINE_CHALLENGE_RESPONSE",
                "verifiablePresentation": vp,
                "challenge": challenge,
            }
        ).encode("utf-8")
        req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)

        resp = ref.PKCEOIDCOfflineFallbackView.as_view()(req)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.data.get("authenticated"))
        self.assertEqual(resp.data.get("auth_method"), "did:offline_enclave")

    def test_dependent_session_keys_stripped(self):
        priv, holder, challenge, vp = _make_offline_vp()
        body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")
        session = FakeSession(
            **{
                "dep.slot_id": "slot_123",
                "dep_claims": {"age": "minor"},
                "dependent_claims": True,
                "keep_me": "persisted",
            }
        )
        req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body, session=session)

        resp = ref.PKCEOIDCOfflineFallbackView.as_view()(req)
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn("dep.slot_id", req.session)
        self.assertNotIn("dep_claims", req.session)
        self.assertNotIn("dependent_claims", req.session)
        self.assertEqual(req.session.get("keep_me"), "persisted")

    def test_disabled_by_setting(self):
        settings.set(OFFLINE_AUTH_FALLBACK_ENABLED=False)
        priv, holder, challenge, vp = _make_offline_vp()
        body = json.dumps({"vp": vp, "challenge": challenge}).encode("utf-8")
        req = FakeRequest(method="POST", path="/oidc/offline-verify/", body=body)

        resp = ref.PKCEOIDCOfflineFallbackView.as_view()(req)
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(resp.data.get("error"), "offline_fallback_disabled")


class OfflineSessionExpiryMiddlewareTests(BaseTest):
    def _middleware(self):
        seen = []
        mw = ref.OfflineSessionExpiryMiddleware(lambda request: seen.append(request) or "passthrough")
        return mw, seen

    def test_automatic_logout_upon_offline_session_expiry(self):
        mw, seen = self._middleware()
        expired_ts = time.time() - 10
        session = FakeSession(
            **{
                "auth_method": "did:offline_enclave",
                "offline_session_expires_at": expired_ts,
            }
        )
        req = FakeRequest(session=session)
        with mock.patch.object(ref, "logout") as local_logout:
            result = mw(req)
        self.assertEqual(result, "passthrough")
        local_logout.assert_called_once_with(req)

    def test_no_logout_when_offline_session_active(self):
        mw, seen = self._middleware()
        future_ts = time.time() + 200
        session = FakeSession(
            **{
                "auth_method": "did:offline_enclave",
                "offline_session_expires_at": future_ts,
            }
        )
        req = FakeRequest(session=session)
        with mock.patch.object(ref, "logout") as local_logout:
            result = mw(req)
        self.assertEqual(result, "passthrough")
        local_logout.assert_not_called()

    def test_no_logout_for_standard_sessions(self):
        mw, seen = self._middleware()
        session = FakeSession(
            **{
                "auth_method": "oidc",
                "offline_session_expires_at": time.time() - 10,
            }
        )
        req = FakeRequest(session=session)
        with mock.patch.object(ref, "logout") as local_logout:
            result = mw(req)
        self.assertEqual(result, "passthrough")
        local_logout.assert_not_called()

    def test_middleware_strips_dependent_session_keys_in_offline_session(self):
        mw, seen = self._middleware()
        future_ts = time.time() + 200
        session = FakeSession(
            **{
                "auth_method": "did:offline_enclave",
                "offline_session_expires_at": future_ts,
                "dep.role": "dependent",
                "dep_profile": "minor",
                "normal_key": "safe",
            }
        )
        req = FakeRequest(session=session)
        with mock.patch.object(ref, "logout"):
            mw(req)
        self.assertNotIn("dep.role", req.session)
        self.assertNotIn("dep_profile", req.session)
        self.assertEqual(req.session.get("normal_key"), "safe")


class MirrorTests(unittest.TestCase):
    def test_core_and_utils_reference_are_byte_identical(self):
        self.assertEqual(REFERENCE.read_bytes(), MIRROR.read_bytes())


if __name__ == "__main__":
    unittest.main()
