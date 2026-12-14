"""Unit tests for RFC-007 Unified Identity, Persona Enclave, Bridge & Trust Lens SSOT.

Run with:
    .venv/bin/python -m unittest discover -s tests -v
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import time
import types
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent


class _DictSession(dict):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.modified = False

    def save(self) -> None:
        pass


class _FakeUser:
    def __init__(self, username: str = "", is_authenticated: bool = True) -> None:
        self.username = username
        self.is_authenticated = is_authenticated


class _FakeRequest:
    def __init__(self, user: Any = None, session: _DictSession | None = None) -> None:
        self.user = user
        self.session = session if session is not None else _DictSession()


def _load_module(name: str, path: Path) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# Ensure test_auth_pkce stubs are available when loading auth_pkce / identity_context
import test_auth_pkce  # noqa: E402

identity_ctx = _load_module("rfc007_identity_context", REPO_ROOT / "templates" / "core" / "identity_context.py")
auth_pkce = test_auth_pkce.ref


class IdentityContextTests(unittest.TestCase):
    def setUp(self) -> None:
        identity_ctx.settings.IYOU_LINK_BY_DID_ENABLED = False
        identity_ctx.settings.IYOU_LINK_BASE_URL = "https://link.iyou.me"
        identity_ctx.settings.IYOU_LINK_HYDRATION_TTL_SECONDS = 300

    def test_hex_to_npub_nip19_vector(self) -> None:
        # Official NIP-19 test vector
        pubkey_hex = "3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d"
        expected_npub = "npub180cvv07tjdrrgpa0j7j7tmnyl2yr6yr7l8j4s3evf6u64th6gkwsyjh6w6"
        self.assertEqual(identity_ctx.hex_to_npub(pubkey_hex), expected_npub)
        self.assertEqual(identity_ctx.hex_to_npub(pubkey_hex.upper()), expected_npub)

    def test_hex_to_npub_rejects_invalid_and_ed25519_did(self) -> None:
        self.assertEqual(identity_ctx.hex_to_npub(""), "")
        self.assertEqual(identity_ctx.hex_to_npub("abcd"), "")
        self.assertEqual(identity_ctx.hex_to_npub("z" * 64), "")
        self.assertEqual(
            identity_ctx.hex_to_npub("did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND"),
            "",
        )

    def test_anonymous_user_returns_empty_defaults(self) -> None:
        req = _FakeRequest(user=_FakeUser("", is_authenticated=False))
        ctx = identity_ctx.omni_identity_context(req)
        self.assertEqual(ctx["user_did"], "")
        self.assertEqual(ctx["user_handle"], "")
        self.assertEqual(ctx["nostr_pubkey_hex"], "")
        self.assertEqual(ctx["user_npub"], "")
        self.assertEqual(ctx["enclave_protocol_identifiers"], [])
        self.assertTrue(ctx["is_custodial"])

    def test_display_priority_handle_over_name_over_did(self) -> None:
        did = "did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND"
        # 1. @handle wins
        req1 = _FakeRequest(
            user=_FakeUser(username=did),
            session=_DictSession(
                user_did=did,
                user_handle="@DCByers13[1]",
                user_display_name="Dan Byers",
            ),
        )
        ctx1 = identity_ctx.omni_identity_context(req1)
        self.assertEqual(ctx1["user_handle"], "dcbyers13[1]")
        self.assertEqual(ctx1["user_display_label"], "@dcbyers13[1]")
        self.assertEqual(ctx1["enclave_profile_slug"], "dcbyers13[1]")
        self.assertEqual(ctx1["account_tier"], "sovereign")
        self.assertFalse(ctx1["is_custodial"])

        # 2. display_name wins when handle absent; slug stays URL-safe DID
        req2 = _FakeRequest(
            user=_FakeUser(username=did),
            session=_DictSession(user_did=did, user_display_name="Dan Byers"),
        )
        ctx2 = identity_ctx.omni_identity_context(req2)
        self.assertEqual(ctx2["user_display_label"], "Dan Byers")
        self.assertEqual(ctx2["enclave_profile_slug"], did)

        # 3. truncated DID when both handle and display_name absent
        req3 = _FakeRequest(
            user=_FakeUser(username="3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d@iyou.me"),
            session=_DictSession(user_did=did),
        )
        ctx3 = identity_ctx.omni_identity_context(req3)
        self.assertEqual(ctx3["user_display_label"], f"{did[:16]}...")
        self.assertEqual(ctx3["enclave_profile_slug"], did)

    def test_refuses_to_derive_nostr_pubkey_from_ed25519_did_key(self) -> None:
        did = "did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND"
        req = _FakeRequest(
            user=_FakeUser(username=did),
            session=_DictSession(user_did=did, account_tier="sovereign"),
        )
        ctx = identity_ctx.omni_identity_context(req)
        self.assertEqual(ctx["nostr_pubkey_hex"], "")
        self.assertEqual(ctx["user_npub"], "")

    def test_valid_secp256k1_nostr_pubkey_produces_npub(self) -> None:
        did = "did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND"
        pk = "3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d"
        req = _FakeRequest(
            user=_FakeUser(username=did),
            session=_DictSession(user_did=did, nostr_pubkey_hex=pk),
        )
        ctx = identity_ctx.omni_identity_context(req)
        self.assertEqual(ctx["nostr_pubkey_hex"], pk)
        self.assertEqual(
            ctx["user_npub"],
            "npub180cvv07tjdrrgpa0j7j7tmnyl2yr6yr7l8j4s3evf6u64th6gkwsyjh6w6",
        )


class AuthPkceHydrationTests(unittest.TestCase):
    def setUp(self) -> None:
        auth_pkce.settings.IYOU_LINK_BY_DID_ENABLED = True
        auth_pkce.settings.IYOU_LINK_BASE_URL = "https://link.iyou.me"

    def tearDown(self) -> None:
        auth_pkce.settings.IYOU_LINK_BY_DID_ENABLED = True

    def test_sync_session_identity_meta_sets_user_did_and_claims(self) -> None:
        backend = auth_pkce.PKCEAuthenticationBackend()
        req = _FakeRequest()
        backend.request = req
        pk = "3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d"
        did = "did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND"

        auth_pkce.settings.IYOU_LINK_BY_DID_ENABLED = False
        backend._sync_session_identity_meta(
            {
                "sub": did,
                "account_tier": "sovereign",
                "derivation_level": 2,
                "nostr_pubkey_hex": pk.upper(),
            }
        )
        self.assertEqual(req.session["user_did"], did)
        self.assertEqual(req.session["custodial_did"], did)
        self.assertEqual(req.session["account_tier"], "sovereign")
        self.assertEqual(req.session["did_method"], "key")
        self.assertEqual(req.session["derivation_level"], 2)
        self.assertEqual(req.session["active_persona_level"], 2)
        self.assertEqual(req.session["nostr_pubkey_hex"], pk)

    def test_sync_session_identity_meta_managed_defaults_level_none(self) -> None:
        backend = auth_pkce.PKCEAuthenticationBackend()
        req = _FakeRequest()
        backend.request = req
        did = "did:web:iyou.me:users:alice"
        auth_pkce.settings.IYOU_LINK_BY_DID_ENABLED = False
        backend._sync_session_identity_meta({"sub": did})
        self.assertEqual(req.session["user_did"], did)
        self.assertEqual(req.session["custodial_did"], did)
        self.assertEqual(req.session["account_tier"], "managed_free")
        self.assertEqual(req.session["did_method"], "web")
        self.assertIsNone(req.session["derivation_level"])

    def test_hydrate_by_did_200_ok(self) -> None:
        req = _FakeRequest()
        did = "did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND"
        pk = "3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d"

        fake_resp = mock.Mock()
        fake_resp.status_code = 200
        fake_resp.json.return_value = {
            "handle": "@DCByers13[1]",
            "nip05": "dcbyers13_1@iyou.me",
            "display_name": "Dan Byers",
            "avatar_url": "https://cdn.iyou.me/a.png",
            "persona_level": 2,
            "nostr_pubkey_hex": pk,
        }

        with mock.patch.object(auth_pkce.requests, "get", return_value=fake_resp) as m_get:
            ok = auth_pkce._hydrate_session_profile_from_link(req, did)

        self.assertTrue(ok)
        m_get.assert_called_once()
        self.assertIn(f"/api/deck/by-did/{did}/", m_get.call_args.args[0])
        self.assertEqual(m_get.call_args.kwargs["timeout"], 1.5)
        self.assertEqual(req.session["user_handle"], "dcbyers13[1]")
        self.assertEqual(req.session["user_nip05"], "dcbyers13_1@iyou.me")
        self.assertEqual(req.session["user_display_name"], "Dan Byers")
        self.assertEqual(req.session["user_avatar_url"], "https://cdn.iyou.me/a.png")
        self.assertEqual(req.session["active_persona_level"], 2)
        self.assertEqual(req.session["nostr_pubkey_hex"], pk)
        self.assertIsInstance(req.session["identity_hydrated_at"], int)
        self.assertLessEqual(abs(req.session["identity_hydrated_at"] - int(time.time())), 5)

    def test_hydrate_by_did_404_fails_open(self) -> None:
        req = _FakeRequest()
        fake_resp = mock.Mock()
        fake_resp.status_code = 404

        with mock.patch.object(auth_pkce.requests, "get", return_value=fake_resp):
            ok = auth_pkce._hydrate_session_profile_from_link(req, "did:key:z6MkUnknown")

        self.assertFalse(ok)
        self.assertNotIn("user_handle", req.session)

    def test_hydrate_by_did_timeout_fails_open(self) -> None:
        req = _FakeRequest()
        with mock.patch.object(auth_pkce.requests, "get", side_effect=auth_pkce.requests.Timeout("timed out")):
            ok = auth_pkce._hydrate_session_profile_from_link(req, "did:key:z6MkTimeout")

        self.assertFalse(ok)
        self.assertNotIn("user_handle", req.session)

    def test_auth_pkce_mirror_is_byte_identical(self) -> None:
        core = (REPO_ROOT / "templates" / "core" / "auth_pkce.py").read_text()
        utils = (REPO_ROOT / "templates" / "utils" / "auth_pkce.py").read_text()
        self.assertEqual(core, utils)


class PersonaEnclaveAndSSOTConsistencyTests(unittest.TestCase):
    def test_persona_enclave_generator_matches_disk_and_contains_rfc007_hooks(self) -> None:
        sys.path.insert(0, str(REPO_ROOT / "scripts"))
        import generate_templates

        partial = generate_templates.PERSONA_ENCLAVE_PARTIAL
        hub_copy = (REPO_ROOT / "templates" / "includes" / "_persona_enclave.html").read_text()
        shared_copy = (REPO_ROOT / "docs" / "ecosystem_shared" / "_persona_enclave.html").read_text()

        self.assertEqual(partial, hub_copy)
        self.assertEqual(partial, shared_copy)

        required_tokens = [
            'id="persona-switcher-container"',
            'id="persona-switcher-btn"',
            'w-80 max-w-[calc(100vw-1rem)]',
            'id="persona-public-profile-link"',
            'wun.iyou.me/{% if user_handle %}@{{ user_handle }}{% else %}profile/{% firstof user_did user.username %}/{% endif %}',
            'profileLink.href = "https://" + host + "/@" + encodedHandle;',
            'profileLink.href = "https://" + host + "/profile/" + encodedDid + "/";',
            'id="persona-link-deck-manager"',
            "https://link.iyou.me/manager",
            'id="persona-account-settings-link"',
            "Account &amp; Emails (iyou.me)",
            'id="persona-protocol-identifiers"',
            "enclave_protocol_identifiers",
            "{% if user_jid %}",
            "{% if user_npub %}",
            'id="persona-identity-handle"',
            'id="persona-identity-nip05"',
            'id="persona-identity-did"',
            'id="copy-persona-did-btn"',
            'id="persona-bridge-status"',
            'id="persona-list-container"',
            'data-enclave-protocol="xmpp"',
            'data-enclave-protocol="nostr"',
            'data-enclave-protocol-copy="xmpp"',
            'data-enclave-protocol-copy="nostr"',
            "copyPersonaField",
            "omniHexToNpub",
            'id="enclave-sign-out-link"',
            "meshProfileSync",
            "data-session-did=",
            "data-session-handle=",
            "data-session-display-name=",
            "data-session-npub=",
            "data-idp-base-url=",
            "Mobile / Remote Session",
            "Switch Persona in iyou_mobile",
            "iyouauth://sign?ch=",
        ]
        for token in required_tokens:
            self.assertIn(token, partial, f"Missing required RFC-007 token: {token}")

        removed_tokens = [
            "w-72",
            "Central Vault",
            "Identity Vault",
            "Manage in iyou_home",
            "Local Enclave Offline (Read-Only Session)",
        ]
        for token in removed_tokens:
            self.assertNotIn(token, partial, f"Redundant token should be removed: {token}")

        # Verify SOVEREIGN_ENCLAVE_CORE_SPEC.md documents native bridge + sign-event
        core_spec = (REPO_ROOT / "docs" / "specs" / "SOVEREIGN_ENCLAVE_CORE_SPEC.md").read_text(encoding="utf-8")
        self.assertIn("window.__IYOU_NATIVE_BRIDGE__", core_spec)
        self.assertIn("iyouauth://sign-event", core_spec)
        self.assertIn("BRIDGE ONLINE", core_spec)
        self.assertNotIn("i" + "You", core_spec)
        self.assertNotIn("I" + "You", core_spec)
        self.assertNotIn("i" + "You", partial)
        self.assertNotIn("I" + "You", partial)

    def test_sync_ecosystem_specs_registers_rfc007_ssot_files(self) -> None:
        sys.path.insert(0, str(REPO_ROOT / "scripts"))
        import sync_ecosystem_specs

        spec_sources = {src for src, _ in sync_ecosystem_specs.SPEC_FILES}
        expected = {
            "docs/specs/RFC-007-unified-identity-enclave-and-trust-lens.md",
            "templates/core/identity_context.py",
            "templates/utils/bridge_client.js",
            "templates/utils/trust_lens.js",
        }
        self.assertTrue(expected.issubset(spec_sources))
        for src, _ in sync_ecosystem_specs.SPEC_FILES:
            self.assertTrue((REPO_ROOT / src).is_file(), f"Registered SSOT source missing: {src}")

    def test_js_syntax_and_static_invariants(self) -> None:
        bridge_path = REPO_ROOT / "templates" / "utils" / "bridge_client.js"
        trust_path = REPO_ROOT / "templates" / "utils" / "trust_lens.js"

        for js_path in (bridge_path, trust_path):
            proc = subprocess.run(
                ["node", "--check", str(js_path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"node --check failed for {js_path}: {proc.stderr}")

        bridge_src = bridge_path.read_text()
        static_bridge_src = (REPO_ROOT / "static" / "js" / "bridge_client.js").read_text()
        self.assertEqual(bridge_src, static_bridge_src)
        self.assertNotIn("wun_relays", bridge_src)
        self.assertNotIn("wun_active_persona", bridge_src)
        self.assertNotIn("wun_dashboard_active_tab", bridge_src)
        self.assertNotIn("window.togglePersonaDropdown =", bridge_src)
        self.assertNotIn("function togglePersonaDropdown", bridge_src)
        self.assertIn('new CustomEvent("meshProfileSync"', bridge_src)
        self.assertIn('new CustomEvent("persona:changed"', bridge_src)
        self.assertIn("MAX_RESOLVE_KEYS = 256", bridge_src)
        self.assertIn("window.omniHexToNpub = hexToNpub", bridge_src)

        trust_src = trust_path.read_text()
        self.assertNotIn("localStorage", trust_src)
        self.assertNotIn("sessionStorage", trust_src)
        self.assertIn("window.trustLens = api", trust_src)
        self.assertIn("window.TrustLens = api", trust_src)
        self.assertIn("Inner Circle · 0", trust_src)
        self.assertIn("Trusted Alliance · 0.5", trust_src)
        self.assertIn("Peer · 1", trust_src)
        self.assertIn("trustLensUpdated", trust_src)
        self.assertIn("trustLensBlocked", trust_src)
        self.assertIn("htmx:afterSwap", trust_src)

    def test_js_hex_to_npub_nip19_vector_and_profile_sync_enrichment(self) -> None:
        bridge_path = REPO_ROOT / "templates" / "utils" / "bridge_client.js"
        node_script = r"""
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

const dispatched = [];
const sandbox = {
  console,
  setTimeout,
  clearTimeout,
  setInterval,
  clearInterval,
  localStorage: { getItem: () => null, setItem: () => {} },
  CustomEvent: function(type, init) { this.type = type; this.detail = init && init.detail; },
  document: {
    readyState: 'complete',
    cookie: '',
    getElementById: () => null,
    querySelector: () => null,
    querySelectorAll: () => [],
    addEventListener: () => {}
  },
  window: {
    location: { protocol: 'https:', hostname: 'wun.iyou.me', pathname: '/' },
    dispatchEvent: (ev) => dispatched.push(ev),
    addEventListener: () => {}
  }
};
sandbox.window.window = sandbox.window;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), sandbox);

const hex = '3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d';
const expected = 'npub180cvv07tjdrrgpa0j7j7tmnyl2yr6yr7l8j4s3evf6u64th6gkwsyjh6w6';

assert.strictEqual(sandbox.window.omniHexToNpub(hex), expected);
assert.strictEqual(sandbox.window.omniHexToNpub(hex.toUpperCase()), expected);
assert.strictEqual(sandbox.window.bridgeClient.hexToNpub(hex), expected);
assert.strictEqual(sandbox.window.omniHexToNpub(''), '');
assert.strictEqual(sandbox.window.omniHexToNpub('abcd'), '');
assert.strictEqual(sandbox.window.omniHexToNpub('z'.repeat(64)), '');
assert.strictEqual(sandbox.window.omniHexToNpub('did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND'), '');

// Verify profile_sync with nostr_pubkey_hex auto-attaches prof.npub
sandbox.window.bridgeClient._handleMessage(JSON.stringify({
  type: 'profile_sync',
  profile: { did: 'did:key:z6MkTest', handle: 'dcbyers13', nostr_pubkey_hex: hex }
}));
const syncEv = dispatched.find((e) => e.type === 'meshProfileSync');
assert.ok(syncEv, 'meshProfileSync event should be dispatched');
assert.strictEqual(syncEv.detail.npub, expected);
console.log('NODE_HEX_TO_NPUB_OK');
"""
        proc = subprocess.run(
            ["node", "-e", node_script, str(bridge_path)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, f"Node hexToNpub test failed:\n{proc.stderr}\n{proc.stdout}")
        self.assertIn("NODE_HEX_TO_NPUB_OK", proc.stdout)

    def test_enclave_inline_mesh_profile_sync_public_profile_link_rewrite(self) -> None:
        enclave_path = REPO_ROOT / "templates" / "includes" / "_persona_enclave.html"
        node_script = r"""
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

const html = fs.readFileSync(process.argv[1], 'utf8');
const match = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(match, 'inline <script> block missing');

const listeners = {};
let geoScope = '';
const profileLink = {
  href: '',
  getAttribute: (k) => (k === 'data-geo-scope' ? geoScope : '')
};

const sandbox = {
  console,
  setTimeout,
  clearTimeout,
  document: {
    getElementById: (id) => (id === 'persona-public-profile-link' ? profileLink : null),
    querySelectorAll: () => [],
    addEventListener: () => {}
  },
  window: {
    addEventListener: (name, fn) => { listeners[name] = fn; },
    dispatchEvent: () => {}
  }
};
sandbox.window.window = sandbox.window;
vm.createContext(sandbox);
vm.runInContext(match[1], sandbox);

assert.strictEqual(typeof listeners.meshProfileSync, 'function');

// 1. Handle with brackets -> canonical /@<handle> preserving [ ]
listeners.meshProfileSync({ detail: { handle: '@dcbyers13[1]', did: 'did:key:z6MkTest1' } });
assert.strictEqual(profileLink.href, 'https://wun.iyou.me/@dcbyers13[1]');

// 2. Handleless -> /profile/<did>/ preserving colons
listeners.meshProfileSync({ detail: { handle: '', did: 'did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND' } });
assert.strictEqual(profileLink.href, 'https://wun.iyou.me/profile/did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND/');

// 3. Geo-scoped handle -> https://<geo>.wun.iyou.me/@<handle>
geoScope = 'us-tx';
listeners.meshProfileSync({ detail: { handle: 'dcbyers13', did: 'did:key:z6MkTest1' } });
assert.strictEqual(profileLink.href, 'https://us-tx.wun.iyou.me/@dcbyers13');

console.log('NODE_PROFILE_LINK_REWRITE_OK');
"""
        proc = subprocess.run(
            ["node", "-e", node_script, str(enclave_path)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, f"Node profile link rewrite test failed:\n{proc.stderr}\n{proc.stdout}")
        self.assertIn("NODE_PROFILE_LINK_REWRITE_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
