"""Unit tests for Phase 3B — iyou_noti catalog registration, shared iyou_notify.py
client & Bell Token parity, Layer 1 Notification Bell Drawer markup, and
static/js/notification_bell.js runtime behavior.

Run with:
    .venv/bin/python -m unittest discover -s tests -v
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import types
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
NOTIFY_PATH = REPO_ROOT / "docs" / "ecosystem_shared" / "iyou_notify.py"
BELL_JS_PATH = REPO_ROOT / "static" / "js" / "notification_bell.js"
HEADER_PATH = REPO_ROOT / "templates" / "includes" / "_standard_header.html"
SIBLING_BELL_AUTH = REPO_ROOT.parent / "iyou_noti" / "apps" / "core" / "bell_auth.py"


def _load_module(name: str, path: Path) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


iyou_notify_mod = _load_module("iyou_notify_ssot", NOTIFY_PATH)

DID_L1 = "did:key:z6MkPersonaOne1111111111111111111111111111111111"
DID_L2 = "did:key:z6MkPersonaTwo2222222222222222222222222222222222"
DID_L0 = "did:key:z6MkRootAnchorZero000000000000000000000000000000"
PUB_HEX = "3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d"


class _FakeResponse:
    def __init__(self, status: int = 201) -> None:
        self.status = status

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        return False


class _FakeUser:
    def __init__(self, username: str = "", is_authenticated: bool = True) -> None:
        self.username = username
        self.is_authenticated = is_authenticated


class _FakeRequest:
    def __init__(self, user: Any = None, session: dict[str, Any] | None = None) -> None:
        self.user = user
        self.session = session if session is not None else {}


class IyouNotifyClientTests(unittest.TestCase):
    def setUp(self) -> None:
        self._orig_django_settings = iyou_notify_mod._django_settings
        iyou_notify_mod._django_settings = None

    def tearDown(self) -> None:
        iyou_notify_mod._django_settings = self._orig_django_settings

    def test_bell_token_matches_iyou_noti_verifier_and_format(self) -> None:
        secret = "phase3b-shared-bell-secret"
        exp = int(time.time()) + 600
        token = iyou_notify_mod.mint_noti_bell_token(
            DID_L1,
            derivation_level=1,
            secret=secret,
            exp=exp,
        )
        self.assertIsNotNone(token)
        assert token is not None

        # Verify exact payload + HMAC-SHA256 wire format
        parts = token.split(".")
        self.assertEqual(len(parts), 2)
        payload_b64, sig_b64 = parts
        expected_payload_bytes = json.dumps(
            {"did": DID_L1, "exp": exp, "level": 1},
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        expected_payload_b64 = base64.urlsafe_b64encode(expected_payload_bytes).rstrip(b"=").decode("ascii")
        self.assertEqual(payload_b64, expected_payload_b64)
        expected_sig = hmac.new(secret.encode("utf-8"), payload_b64.encode("ascii"), hashlib.sha256).digest()
        expected_sig_b64 = base64.urlsafe_b64encode(expected_sig).rstrip(b"=").decode("ascii")
        self.assertEqual(sig_b64, expected_sig_b64)

        # Cross-verify against sibling ../iyou_noti/apps/core/bell_auth.py if present on disk
        if SIBLING_BELL_AUTH.is_file():
            # Execute verify_bell_token in sibling iyou_noti's own virtualenv/Django test harness
            noti_root = SIBLING_BELL_AUTH.parents[2]
            noti_python = noti_root / ".venv" / "bin" / "python"
            if noti_python.is_file():
                check_code = "\n".join(
                    [
                        "import os, django",
                        "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')",
                        "django.setup()",
                        "from unittest import mock",
                        "from apps.core.bell_auth import sign_bell_token, verify_bell_token",
                        "from apps.notifications.models import PersonaIdentityIndex",
                        f"tok = {token!r}",
                        f"expected = sign_bell_token({DID_L1!r}, level=1, exp={exp!r}, secret={secret!r})",
                        "assert tok == expected, f'{tok} != {expected}'",
                        "with mock.patch.object(PersonaIdentityIndex.objects, 'filter') as mf:",
                        "    mf.return_value.values_list.return_value.first.return_value = None",
                        f"    claims = verify_bell_token(tok, secret={secret!r})",
                        f"assert claims == {{'did': {DID_L1!r}, 'level': 1, 'exp': {exp!r}}}",
                        "print('BELL_TOKEN_CROSS_VERIFIED_OK')",
                    ]
                )
                proc = subprocess.run(
                    [str(noti_python), "-c", check_code],
                    cwd=str(noti_root),
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(
                    proc.returncode,
                    0,
                    f"Cross-verification against iyou_noti/bell_auth.py failed:\n{proc.stdout}\n{proc.stderr}",
                )
                self.assertIn("BELL_TOKEN_CROSS_VERIFIED_OK", proc.stdout)

    def test_mint_bell_token_fails_closed_on_l0_invalid_did_or_missing_secret(self) -> None:
        self.assertIsNone(iyou_notify_mod.mint_noti_bell_token(DID_L0, derivation_level=0, secret="s"))
        self.assertIsNone(iyou_notify_mod.mint_noti_bell_token(DID_L1, derivation_level=-1, secret="s"))
        self.assertIsNone(iyou_notify_mod.mint_noti_bell_token(DID_L1, derivation_level=True, secret="s"))  # type: ignore[arg-type]
        self.assertIsNone(iyou_notify_mod.mint_noti_bell_token(DID_L1, derivation_level=1, secret="s", is_root_anchor=True))
        self.assertIsNone(iyou_notify_mod.mint_noti_bell_token("alice", derivation_level=1, secret="s"))
        self.assertIsNone(iyou_notify_mod.mint_noti_bell_token("did:key:", derivation_level=1, secret="s"))
        self.assertIsNone(iyou_notify_mod.mint_noti_bell_token("did:key:bad space", derivation_level=1, secret="s"))
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(iyou_notify_mod.mint_noti_bell_token(DID_L1, derivation_level=1))

    def test_noti_header_context_scopes_persona_and_blocks_l0(self) -> None:
        with mock.patch.dict(
            os.environ,
            {
                "NOTI_BELL_TOKEN_SECRET": "ctx-secret",
                "NOTI_PUBLIC_URL": "https://noti.iyou.me/",
            },
            clear=True,
        ):
            anon = iyou_notify_mod.noti_header_context(_FakeRequest(_FakeUser("", is_authenticated=False)))
            self.assertFalse(anon["noti_enabled"])
            self.assertEqual(anon["noti_bell_token"], "")
            self.assertEqual(anon["noti_base_url"], "https://noti.iyou.me")

            l0 = iyou_notify_mod.noti_header_context(
                _FakeRequest(_FakeUser(DID_L0, True), {"user_did": DID_L0, "derivation_level": 0})
            )
            self.assertFalse(l0["noti_enabled"])
            self.assertEqual(l0["noti_bell_token"], "")

            l2 = iyou_notify_mod.noti_header_context(
                _FakeRequest(_FakeUser(DID_L2, True), {"user_did": DID_L2, "derivation_level": 2})
            )
            self.assertTrue(l2["noti_enabled"])
            self.assertEqual(l2["noti_active_did"], DID_L2)
            self.assertTrue(l2["noti_bell_token"])

    def test_iyou_notify_fails_closed_on_l0_and_emits_canonical_envelope(self) -> None:
        with mock.patch.dict(
            os.environ,
            {
                "NOTI_SERVICE_TOKEN": "svc-tok-123",
                "NOTI_INTERNAL_URL": "http://iyou-noti.iyou-noti.svc.cluster.local:8032",
            },
            clear=True,
        ):
            with mock.patch.object(iyou_notify_mod.urllib.request, "urlopen") as m_open:
                # L0 blocked fail-closed without any HTTP call
                ok_l0 = iyou_notify_mod.iyou_notify(
                    event_id="evt:l0",
                    source_app="wun",
                    recipient_did=DID_L0,
                    category="system",
                    title="Should never send",
                    derivation_level=0,
                    async_send=False,
                )
                self.assertFalse(ok_l0)
                m_open.assert_not_called()

                # Valid L1 notification
                m_open.return_value = _FakeResponse(201)
                ok = iyou_notify_mod.iyou_notify(
                    event_id="wun:vote:99",
                    source_app="WUN",
                    recipient_did=DID_L1,
                    category="governance",
                    title="Proposal #99 open",
                    body="Cast your ballot before Friday.",
                    priority="urgent",
                    action_url="https://wun.iyou.me/proposals/99",
                    actor_did=DID_L2,
                    actor_label="@alice",
                    group_key="prop:99",
                    recipient_pubkey_hex=PUB_HEX.upper(),
                    metadata={"proposal_id": 99},
                    derivation_level=1,
                    async_send=False,
                )
                self.assertTrue(ok)
                m_open.assert_called_once()
                req = m_open.call_args.args[0]
                self.assertEqual(req.full_url, "http://iyou-noti.iyou-noti.svc.cluster.local:8032/api/v1/ingest/")
                self.assertEqual(req.get_header("X-iyou-service-token"), "svc-tok-123")
                sent = json.loads(req.data.decode("utf-8"))
                self.assertEqual(sent["event_id"], "wun:vote:99")
                self.assertEqual(sent["source_app"], "wun")
                self.assertEqual(sent["recipient_did"], DID_L1)
                self.assertEqual(sent["raw_priority"], "urgent")
                self.assertEqual(sent["category"], "governance")
                self.assertEqual(sent["recipient_pubkey_hex"], PUB_HEX)
                self.assertEqual(sent["derivation_level"], 1)
                self.assertEqual(sent["metadata"], {"proposal_id": 99})

    def test_sync_noti_identity_enforces_l0_and_hex64(self) -> None:
        with mock.patch.dict(
            os.environ,
            {"NOTI_SERVICE_TOKEN": "svc-tok-123", "NOTI_INTERNAL_URL": "http://127.0.0.1:8032"},
            clear=True,
        ):
            with mock.patch.object(iyou_notify_mod.urllib.request, "urlopen") as m_open:
                self.assertFalse(iyou_notify_mod.sync_noti_identity(DID_L0, PUB_HEX, derivation_level=0, async_send=False))
                self.assertFalse(iyou_notify_mod.sync_noti_identity(DID_L1, DID_L1, derivation_level=1, async_send=False))
                m_open.assert_not_called()

                m_open.return_value = _FakeResponse(200)
                self.assertTrue(iyou_notify_mod.sync_noti_identity(DID_L1, PUB_HEX.upper(), derivation_level=1, async_send=False))
                req = m_open.call_args.args[0]
                self.assertEqual(req.full_url, "http://127.0.0.1:8032/api/v1/identity/sync/")
                body = json.loads(req.data.decode("utf-8"))
                self.assertEqual(body, {"did": DID_L1, "nostr_pubkey_hex": PUB_HEX, "derivation_level": 1})


class NotificationBellHeaderAndControllerTests(unittest.TestCase):
    def test_standard_header_contains_bell_drawer_stacking_and_sync_registration(self) -> None:
        header = HEADER_PATH.read_text(encoding="utf-8")
        self.assertIn('id="layer-1-standard-header" class="relative z-30', header)
        self.assertIn('id="notification-bell-btn"', header)
        self.assertIn('data-noti-base-url="{{ noti_base_url|default:\'https://noti.iyou.me\' }}"', header)
        self.assertIn('data-noti-token="{{ noti_bell_token|default:\'\' }}"', header)
        self.assertIn('data-noti-did="{{ noti_active_did|default:\'\' }}"', header)
        self.assertIn('id="notification-bell-badge"', header)
        self.assertIn('id="notification-drawer"', header)
        self.assertIn('z-50', header)
        self.assertIn('id="noti-mark-all-btn"', header)
        self.assertIn('id="noti-drawer-list"', header)
        self.assertIn('data-noti-lane="urgent"', header)
        self.assertIn('Open Full Inbox ↗', header)
        self.assertIn('Focus &amp; Quiet Hours', header)
        self.assertIn("js/notification_bell.js", header)

        # Dry-run sync_ecosystem_specs.py resolves all sources & targets cleanly
        dry = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "sync_ecosystem_specs.py"), "--dry-run"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(dry.returncode, 0, f"sync_ecosystem_specs --dry-run failed:\n{dry.stdout}\n{dry.stderr}")
        self.assertIn("iyou_notify.py", dry.stdout)
        self.assertIn("notification_bell.js", dry.stdout)
        self.assertIn("static/js/notification_bell.js", dry.stdout)
        self.assertIn("iyou_noti", dry.stdout)

    def test_notification_bell_js_syntax_and_runtime_behavior(self) -> None:
        check = subprocess.run(["node", "--check", str(BELL_JS_PATH)], capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, f"node --check failed: {check.stderr}")

        node_script = r"""
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

class FakeClassList {
  constructor(initial = []) { this.set = new Set(initial); }
  add(...xs) { xs.forEach((x) => this.set.add(x)); }
  remove(...xs) { xs.forEach((x) => this.set.delete(x)); }
  contains(x) { return this.set.has(x); }
}

class FakeElement {
  constructor(tag, id = '') {
    this.tagName = tag.toUpperCase();
    this.id = id;
    this.attrs = {};
    this.children = [];
    this.listeners = {};
    this.classList = new FakeClassList();
    this.className = '';
    this.textContent = '';
    this.disabled = false;
    this.parentNode = null;
  }
  get firstChild() { return this.children[0] || null; }
  appendChild(child) { child.parentNode = this; this.children.push(child); return child; }
  removeChild(child) { const i = this.children.indexOf(child); if (i !== -1) this.children.splice(i, 1); }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : ''; }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); }
  click() { (this.listeners.click || []).forEach((fn) => fn({ stopPropagation() {} })); }
  contains(target) {
    if (target === this) return true;
    return this.children.some((c) => c.contains && c.contains(target));
  }
  querySelectorAll(sel) {
    if (sel === '[data-noti-lane]') return this._lanePills || [];
    return [];
  }
}

async function main() {
  const dispatched = [];
  const winListeners = {};
  const docListeners = {};
  const fetchCalls = [];
  const esInstances = [];
  const bcMessages = [];
  const timeouts = [];

  const container = new FakeElement('div', 'notification-bell-container');
  const btn = new FakeElement('button', 'notification-bell-btn');
  btn.setAttribute('data-noti-base-url', 'https://noti.iyou.me');
  btn.setAttribute('data-noti-token', 'payload.sig');
  btn.setAttribute('data-noti-did', 'did:key:z6MkPersonaOne');

  const badge = new FakeElement('span', 'notification-bell-badge');
  badge.classList.add('hidden');
  const liveDot = new FakeElement('span', 'noti-live-dot');
  const drawer = new FakeElement('div', 'notification-drawer');
  drawer.classList.add('hidden');
  const listEl = new FakeElement('div', 'noti-drawer-list');
  const markAllBtn = new FakeElement('button', 'noti-mark-all-btn');
  const closeBtn = new FakeElement('button', 'noti-drawer-close-btn');
  const laneAll = new FakeElement('button'); laneAll.setAttribute('data-noti-lane', 'all');
  const laneUrgent = new FakeElement('button'); laneUrgent.setAttribute('data-noti-lane', 'urgent');
  drawer._lanePills = [laneAll, laneUrgent];
  container.appendChild(btn);
  container.appendChild(drawer);

  const byId = {
    'notification-bell-container': container,
    'notification-bell-btn': btn,
    'notification-bell-badge': badge,
    'noti-live-dot': liveDot,
    'notification-drawer': drawer,
    'noti-drawer-list': listEl,
    'noti-mark-all-btn': markAllBtn,
    'noti-drawer-close-btn': closeBtn
  };

  function FakeEventSource(url) {
    this.url = url;
    this.closed = false;
    this.listeners = {};
    esInstances.push(this);
  }
  FakeEventSource.prototype.addEventListener = function(type, fn) {
    (this.listeners[type] = this.listeners[type] || []).push(fn);
  };
  FakeEventSource.prototype.close = function() { this.closed = true; };
  FakeEventSource.prototype.emit = function(type, dataObj) {
    (this.listeners[type] || []).forEach((fn) => fn({ data: JSON.stringify(dataObj) }));
  };

  function FakeBroadcastChannel(name) {
    this.name = name;
    this.onmessage = null;
  }
  FakeBroadcastChannel.prototype.postMessage = function(msg) {
    bcMessages.push({ channel: this.name, msg });
  };

  async function fakeFetch(url, opts) {
    fetchCalls.push({ url, opts });
    if (url.includes('/api/v1/feed/')) {
      return {
        ok: true,
        status: 200,
        async json() {
          return {
            did: 'did:key:z6MkPersonaOne',
            items: [
              {
                id: 'uuid-1',
                grouped_ids: ['uuid-1', 'uuid-2'],
                group_count: 2,
                source_app: 'chat',
                effective_priority: 'urgent',
                title: '<img src=x onerror=alert(1)> Hello',
                body: '<b>body text</b>',
                action_url: 'https://chat.iyou.me/rooms/1',
                is_read: false,
                created_at: new Date().toISOString()
              }
            ]
          };
        }
      };
    }
    if (url.includes('/api/v1/read/')) {
      return {
        ok: true,
        status: 200,
        async json() {
          return { did: 'did:key:z6MkPersonaOne', unread_urgent: 0, unread_standard: 0, unread_quiet: 0, updated_count: 2 };
        }
      };
    }
    if (url.includes('/api/v1/summary/')) {
      return {
        ok: true,
        status: 200,
        async json() {
          return { did: 'did:key:z6MkPersonaOne', unread_urgent: 0, unread_standard: 3, unread_quiet: 0 };
        }
      };
    }
    return { ok: false, status: 404, async json() { return {}; } };
  }

  const sandbox = {
    console,
    fetch: fakeFetch,
    EventSource: FakeEventSource,
    BroadcastChannel: FakeBroadcastChannel,
    setTimeout: (fn, delay) => { const id = timeouts.length + 1; timeouts.push({ id, fn, delay }); return id; },
    clearTimeout: () => {},
    CustomEvent: function(type, init) { this.type = type; this.detail = init && init.detail; },
    document: {
      readyState: 'complete',
      visibilityState: 'visible',
      getElementById: (id) => byId[id] || null,
      createElement: (tag) => new FakeElement(tag),
      addEventListener: (type, fn) => { (docListeners[type] = docListeners[type] || []).push(fn); }
    },
    window: {
      location: { href: 'https://wun.iyou.me/' },
      addEventListener: (type, fn) => { (winListeners[type] = winListeners[type] || []).push(fn); },
      dispatchEvent: (ev) => {
        dispatched.push(ev);
        (winListeners[ev.type] || []).forEach((fn) => fn(ev));
      }
    }
  };
  sandbox.window.window = sandbox.window;
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), sandbox);

  // 1. SSE connects to /api/v1/stream/?token=...
  assert.strictEqual(esInstances.length, 1);
  assert.strictEqual(esInstances[0].url, 'https://noti.iyou.me/api/v1/stream/?token=payload.sig');

  // 2. Summary badge states: urgent -> rose, standard -> blue, quiet -> dot, wrong DID ignored
  esInstances[0].emit('summary', { did: 'did:key:z6MkOtherPersona', unread_urgent: 9, unread_standard: 0, unread_quiet: 0 });
  assert.strictEqual(badge.textContent, '', 'Must ignore summary for different persona DID');

  esInstances[0].emit('summary', { did: 'did:key:z6MkPersonaOne', unread_urgent: 2, unread_standard: 1, unread_quiet: 0 });
  assert.strictEqual(badge.textContent, '3');
  assert.ok(badge.className.includes('bg-rose-500'), 'Urgent unread must use rose accent');

  esInstances[0].emit('summary', { did: 'did:key:z6MkPersonaOne', unread_urgent: 0, unread_standard: 4, unread_quiet: 0 });
  assert.strictEqual(badge.textContent, '4');
  assert.ok(badge.className.includes('bg-blue-500'), 'Standard-only unread must use blue-500 accent');

  esInstances[0].emit('summary', { did: 'did:key:z6MkPersonaOne', unread_urgent: 0, unread_standard: 0, unread_quiet: 2 });
  assert.strictEqual(badge.textContent, '');
  assert.ok(badge.className.includes('w-2 h-2'), 'Quiet-only unread must render subtle dot');

  // 3. Opening drawer emits iyou:noti:state { open: true }, fetches feed, renders safely via textContent
  btn.click();
  await new Promise((r) => setImmediate(r));
  assert.ok(!drawer.classList.contains('hidden'));
  assert.ok(dispatched.some((e) => e.type === 'iyou:noti:state' && e.detail.open === true));
  const feedReq = fetchCalls.find((c) => c.url.includes('/api/v1/feed/?grouped=1&limit=20'));
  assert.ok(feedReq && feedReq.opts.headers.Authorization === 'Bearer payload.sig');
  assert.strictEqual(listEl.children.length, 1);
  const renderedTitle = listEl.children[0].children[1].children[1].textContent;
  assert.strictEqual(renderedTitle, '<img src=x onerror=alert(1)> Hello', 'Untrusted title must be textContent, not parsed HTML');

  // 4. Mutual exclusion: iyou:chat:state { open: true } closes #notification-drawer immediately
  sandbox.window.dispatchEvent(new sandbox.CustomEvent('iyou:chat:state', { detail: { open: true } }));
  assert.ok(drawer.classList.contains('hidden'), 'Notification drawer MUST close when chat dock opens');
  assert.ok(dispatched.some((e) => e.type === 'iyou:noti:state' && e.detail.open === false));

  // 5. Mark all read sends { all: true } and broadcasts across tabs
  btn.click();
  await new Promise((r) => setImmediate(r));
  markAllBtn.click();
  await new Promise((r) => setImmediate(r));
  const readAllCall = fetchCalls.find((c) => c.url.includes('/api/v1/read/') && c.opts.body === '{"all":true}');
  assert.ok(readAllCall, 'Mark all read must POST {"all":true}');
  assert.ok(bcMessages.some((m) => m.channel === 'iyou_noti_sync' && m.msg.type === 'summary_updated'));

  // 6. 3 consecutive SSE errors trigger 30s polling fallback
  esInstances[0].onerror();
  esInstances[0].onerror();
  esInstances[0].onerror();
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(esInstances[0].closed, true);
  assert.strictEqual(sandbox.window.IyouNotificationBell.getState().polling, true);
  assert.ok(fetchCalls.some((c) => c.url === 'https://noti.iyou.me/api/v1/summary/'));
  assert.ok(timeouts.some((t) => t.delay === 30000), 'Polling fallback must schedule 30s timer');

  console.log('NODE_NOTIFICATION_BELL_OK');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
        proc = subprocess.run(["node", "-e", node_script, str(BELL_JS_PATH)], capture_output=True, text=True)
        self.assertEqual(
            proc.returncode,
            0,
            f"Node notification_bell.js test failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )
        self.assertIn("NODE_NOTIFICATION_BELL_OK", proc.stdout)

    def test_zero_brand_casing_violations_in_phase3b_files(self) -> None:
        sys.path.insert(0, str(REPO_ROOT / "scripts"))
        import generate_templates as gt

        self.assertIn(("noti", "https://noti.iyou.me"), gt.ECOSYSTEM_LINKS)
        self.assertEqual(gt.APP_DESCRIPTORS["noti"], "NOTIFICATIONS")
        self.assertEqual(gt.APP_MISSIONS["noti"], "Cross-Ecosystem Notification Orchestrator & Focus Engine")
        self.assertTrue(gt.get_l1_config("noti")["dual_logo"])
        self.assertFalse(gt.get_l1_config("noti")["show_notifications"])

        noti_header = gt.generate_standard_header("noti", "blue", "NOTIFICATIONS")
        self.assertIn('id="layer-1-standard-header" class="relative z-30', noti_header)
        self.assertNotIn('id="notification-bell-btn"', noti_header)
        self.assertIn("text-blue-600 dark:text-blue-400 font-extrabold\">_noti<", noti_header)
        self.assertIn("img/logo_square_light.png", noti_header)
        self.assertIn("img/logo_square_dark.png", noti_header)

        noti_footer = gt.generate_footer("noti", "blue")
        self.assertIn("img/logo_square_light.png", noti_footer)
        self.assertIn("img/logo_square_dark.png", noti_footer)
        self.assertIn("noti.iyou.me", noti_footer)
        self.assertIn("wss://relay.iyou.me", noti_footer)
        self.assertIn("127.0.0.1:9001", noti_footer)
        self.assertIn("AGPL-3.0", noti_footer)
        self.assertIn("Cross-Ecosystem Notification Orchestrator & Focus Engine", noti_footer)

        pat = re.compile(r"(iYou|IYou)")
        for path in (
            NOTIFY_PATH,
            BELL_JS_PATH,
            HEADER_PATH,
            REPO_ROOT / "scripts" / "generate_templates.py",
            REPO_ROOT / "scripts" / "regenerate_all.py",
            REPO_ROOT / "scripts" / "sync_ecosystem_specs.py",
            REPO_ROOT / "AGENT.md",
            REPO_ROOT / "docs" / "satellite-coordination.md",
            REPO_ROOT / "docs" / "specs" / "NOTIFICATION_SSOT_SPEC.md",
            REPO_ROOT / "docs" / "ecosystem_shared" / "STANDARD_UI_SPECIFICATION.md",
            REPO_ROOT / "docs" / "ecosystem_shared" / "ONBOARD_APP.md",
            REPO_ROOT / "docs" / "OMNI_SOCIAL_PROTOCOL_V2.md",
            REPO_ROOT / "docs" / "OMNI_SOCIAL_DEVELOPER_GUIDE.md",
        ):
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(pat.search(text), f"Brand casing violation in {path}")


if __name__ == "__main__":
    unittest.main()
