"""Unit tests for templates/utils/bridge_client.js event-driven open queue,
signEvent Promise return, 60s OMNI_SIGN_REQUEST ballot timeout, and push frame
handlers (enclave_lock_state, signing_pending).

Run with:
    .venv/bin/python -m unittest discover -s tests -v
"""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BRIDGE_SRC = REPO_ROOT / "templates" / "utils" / "bridge_client.js"
STATIC_BRIDGE_SRC = REPO_ROOT / "static" / "js" / "bridge_client.js"


class BridgeClientBehaviorTests(unittest.TestCase):
    def test_no_setinterval_polling_and_mirror_identical(self) -> None:
        src = BRIDGE_SRC.read_text(encoding="utf-8")
        static_src = STATIC_BRIDGE_SRC.read_text(encoding="utf-8")
        self.assertEqual(src, static_src)
        self.assertNotIn("setInterval", src, "bridge_client.js must not use setInterval polling")
        self.assertIn("_whenSocketOpen", src)
        self.assertIn("_openWaiters", src)
        self.assertIn("OMNI_SIGN_TIMEOUT_MS = 60000", src)
        self.assertIn("enclave_lock_state", src)
        self.assertIn("signing_pending", src)

    def test_event_driven_open_queue_sign_promise_ballot_timeout_and_push_frames(self) -> None:
        node_script = r"""
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

async function main() {
  const dispatched = [];
  const timeouts = [];
  const clearedTimeouts = new Set();
  let nextTimerId = 1;
  let wsInstances = [];
  const statusEl = { textContent: '', className: '' };

  function FakeWebSocket(url) {
    this.url = url;
    this.readyState = FakeWebSocket.CONNECTING;
    this.sent = [];
    this.closed = false;
    wsInstances.push(this);
  }
  FakeWebSocket.CONNECTING = 0;
  FakeWebSocket.OPEN = 1;
  FakeWebSocket.CLOSING = 2;
  FakeWebSocket.CLOSED = 3;
  FakeWebSocket.prototype.send = function(data) {
    this.sent.push(JSON.parse(data));
  };
  FakeWebSocket.prototype.close = function() {
    this.closed = true;
    this.readyState = FakeWebSocket.CLOSED;
  };
  FakeWebSocket.prototype.triggerOpen = function() {
    this.readyState = FakeWebSocket.OPEN;
    if (typeof this.onopen === 'function') this.onopen();
  };
  FakeWebSocket.prototype.triggerError = function() {
    if (typeof this.onerror === 'function') this.onerror(new Error('ws err'));
  };
  FakeWebSocket.prototype.triggerMessage = function(obj) {
    if (typeof this.onmessage === 'function') {
      this.onmessage({ data: JSON.stringify(obj) });
    }
  };

  function fakeSetTimeout(fn, delay) {
    const id = nextTimerId++;
    timeouts.push({ id, fn, delay });
    return id;
  }
  function fakeClearTimeout(id) {
    clearedTimeouts.add(id);
  }

  const sandbox = {
    console,
    WebSocket: FakeWebSocket,
    setTimeout: fakeSetTimeout,
    clearTimeout: fakeClearTimeout,
    setInterval: () => { throw new Error('setInterval must never be called'); },
    clearInterval: () => {},
    localStorage: { getItem: () => null, setItem: () => {} },
    CustomEvent: function(type, init) { this.type = type; this.detail = init && init.detail; },
    document: {
      readyState: 'complete',
      cookie: '',
      getElementById: (id) => (id === 'persona-bridge-status' ? statusEl : null),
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

  const client = sandbox.window.bridgeClient;

  // 1. Multiple concurrent _whenSocketOpen() waiters queue into _openWaiters and drain on socket.onopen
  const w1 = client._whenSocketOpen(6000);
  const w2 = client._whenSocketOpen(6000);
  assert.strictEqual(wsInstances.length, 1, 'connect() should open only one WebSocket');
  assert.strictEqual(client._openWaiters.length, 2, '_openWaiters should hold both waiters');
  wsInstances[0].triggerOpen();
  const [s1, s2] = await Promise.all([w1, w2]);
  assert.strictEqual(s1, wsInstances[0]);
  assert.strictEqual(s2, wsInstances[0]);
  assert.strictEqual(client._openWaiters.length, 0, '_openWaiters should be drained after onopen');

  // 2. signEvent() returns a Promise that resolves with signed event fields
  const unsigned = { kind: 1, content: 'hello sovereign world', tags: [] };
  const signPromise = client.signEvent(unsigned);
  assert.ok(signPromise && typeof signPromise.then === 'function', 'signEvent must return a Promise');
  await Promise.resolve();
  const signFrame = wsInstances[0].sent.find((m) => m.type === 'sign_event');
  assert.ok(signFrame, 'sign_event frame should be sent over open socket');
  assert.ok(signFrame.req_id, 'sign_event frame should carry req_id');

  // 2b. signing_pending push frame extends timeout to 60000ms and dispatches event cleanly
  const beforePendingCount = timeouts.length;
  wsInstances[0].triggerMessage({
    type: 'signing_pending',
    req_id: signFrame.req_id,
    action: 'sign_event',
    reason: 'explicit_confirmation'
  });
  const pendingEv = dispatched.find((e) => e.type === 'enclave:signing_pending');
  assert.ok(pendingEv, 'enclave:signing_pending event should be dispatched');
  assert.strictEqual(pendingEv.detail.req_id, signFrame.req_id);
  const extendedTimers = timeouts.slice(beforePendingCount).filter((t) => t.delay === 60000);
  assert.strictEqual(extendedTimers.length, 1, 'signing_pending should extend sign_event timer to 60000ms');

  wsInstances[0].triggerMessage({
    type: 'signed_event',
    req_id: signFrame.req_id,
    event: { id: 'ev_123', sig: 'sig_abc', pubkey: 'a'.repeat(64) }
  });
  const signedResult = await signPromise;
  assert.strictEqual(signedResult.id, 'ev_123');
  assert.strictEqual(signedResult.sig, 'sig_abc');
  assert.strictEqual(client._signingPending, null);

  // 3. OMNI_SIGN_REQUEST uses 60000ms timeout and resolves on OMNI_SIGN_RESPONSE
  const beforeOmniTimers = timeouts.length;
  const omniPromise = client.omniSignRequest({
    protocol: 'POLY_V2',
    poll_id: 'poll-42',
    option_id: 'opt-yes',
    timestamp: 1795123200
  });
  await Promise.resolve();
  const omniTimers = timeouts.slice(beforeOmniTimers);
  assert.ok(
    omniTimers.some((t) => t.delay === 60000),
    'OMNI_SIGN_REQUEST must arm a 60000ms response timeout'
  );
  const omniFrame = wsInstances[0].sent.find((m) => m.type === 'OMNI_SIGN_REQUEST');
  assert.ok(omniFrame, 'OMNI_SIGN_REQUEST frame should be dispatched');
  assert.strictEqual(omniFrame.protocol, 'POLY_V2');
  assert.strictEqual(omniFrame.payload.poll_id, 'poll-42');

  wsInstances[0].triggerMessage({
    type: 'OMNI_SIGN_RESPONSE',
    protocol: 'POLY_V2',
    req_id: omniFrame.req_id,
    envelope: {
      voter_did: 'did:key:z6MkVoter',
      sig: 'ballot_sig_hex',
      content: '{"poll_id":"poll-42"}'
    }
  });
  const omniRes = await omniPromise;
  assert.strictEqual(omniRes.voter_did, 'did:key:z6MkVoter');
  assert.strictEqual(omniRes.signature, 'ballot_sig_hex');

  // 4. enclave_lock_state push frames update state, DOM pill, and dispatch events
  wsInstances[0].triggerMessage({ type: 'enclave_lock_state', locked: true, reason: 'idle_timeout' });
  assert.strictEqual(client._enclaveLocked, true);
  assert.strictEqual(sandbox.window.enclaveLocked, true);
  assert.strictEqual(statusEl.textContent, 'Enclave Locked');
  const lockEv = dispatched.find((e) => e.type === 'enclave:lock_state' && e.detail.locked === true);
  assert.ok(lockEv, 'enclave:lock_state (locked=true) should be dispatched');

  wsInstances[0].triggerMessage({ type: 'enclave_lock_state', locked: false, grace_remaining_secs: 300 });
  assert.strictEqual(client._enclaveLocked, false);
  assert.strictEqual(statusEl.textContent, 'Bridge Connected');
  const unlockEv = dispatched.find((e) => e.type === 'enclave:lock_state' && e.detail.locked === false);
  assert.ok(unlockEv, 'enclave:lock_state (locked=false) should be dispatched');
  assert.strictEqual(unlockEv.detail.grace_remaining_secs, 300);

  // 5. _whenSocketOpen rejects cleanly on socket.onerror when offline
  wsInstances[0].onclose();
  assert.strictEqual(client.socket, null);
  const errWait = client._whenSocketOpen(6000);
  assert.strictEqual(wsInstances.length, 2);
  wsInstances[1].triggerError();
  await assert.rejects(errWait, /Bridge WebSocket connection error/);
  assert.strictEqual(client._openWaiters.length, 0);

  // 6. _flushAliasQueue uses _whenSocketOpen (resolves cleanly on onopen without polling)
  const aliasPromise = client.resolvePeerAliases(['b'.repeat(64)]);
  const aliasTimer = timeouts[timeouts.length - 1];
  aliasTimer.fn(); // trigger ALIAS_DEBOUNCE_MS -> _flushAliasQueue
  assert.strictEqual(wsInstances.length, 3);
  wsInstances[2].triggerOpen();
  await Promise.resolve();
  await Promise.resolve();
  const aliasFrame = wsInstances[2].sent.find((m) => m.type === 'RESOLVE_PEER_ALIASES');
  assert.ok(aliasFrame, 'RESOLVE_PEER_ALIASES should be dispatched via _whenSocketOpen');
  wsInstances[2].triggerMessage({
    type: 'peer_aliases_resolved',
    matches: { ['b'.repeat(64)]: { nickname: 'Alice', trust_level: 0 } },
    unknown: []
  });
  const aliases = await aliasPromise;
  assert.strictEqual(aliases['b'.repeat(64)].nickname, 'Alice');

  // 7. _whenSocketOpen rejects cleanly on timeout if socket never opens
  wsInstances[2].onclose();
  const beforeTimeoutCount = timeouts.length;
  const timeoutWait = client._whenSocketOpen(1234);
  const openTimeoutEntry = timeouts.slice(beforeTimeoutCount).find((t) => t.delay === 1234);
  assert.ok(openTimeoutEntry, '_whenSocketOpen should arm timeoutMs timer');
  openTimeoutEntry.fn();
  await assert.rejects(timeoutWait, /timed out after 1234ms/);
  assert.strictEqual(client._openWaiters.length, 0);

  console.log('NODE_BRIDGE_CLIENT_BEHAVIOR_OK');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
        proc = subprocess.run(
            ["node", "-e", node_script, str(BRIDGE_SRC)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"Node bridge_client behavior test failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )
        self.assertIn("NODE_BRIDGE_CLIENT_BEHAVIOR_OK", proc.stdout)

    def test_native_mobile_bridge_adapter_routes_all_rpcs_without_websocket(self) -> None:
        node_script = r"""
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

async function main() {
  const dispatched = [];
  const nativeCalls = [];
  let wsConstructed = 0;

  const statusEl = {
    textContent: '',
    className: '',
    attrs: {},
    setAttribute(k, v) { this.attrs[k] = v; },
    getAttribute(k) { return this.attrs[k] || ''; }
  };
  const listContainer = { innerHTML: '' };
  const dropdownEl = { classList: { add() {}, remove() {} } };
  const btnEl = { setAttribute() {} };

  function FailingWebSocket() {
    wsConstructed++;
    throw new Error('WebSocket must NOT be opened when __IYOU_NATIVE_BRIDGE__ is injected');
  }
  FailingWebSocket.CONNECTING = 0;
  FailingWebSocket.OPEN = 1;
  FailingWebSocket.CLOSING = 2;
  FailingWebSocket.CLOSED = 3;

  const pk1 = '3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d';
  const pk2 = 'a'.repeat(64);
  const peerHex = 'b'.repeat(64);

  const nativeBridge = {
    async request(payload) {
      nativeCalls.push(payload);
      switch (payload.type) {
        case 'get_profile':
          return {
            type: 'profile_sync',
            profile: {
              id: 'p-l1',
              name: 'Primary',
              handle: 'dcbyers13',
              level: 1,
              did: 'did:key:z6MkPrimary11111111111111111111111111111111111',
              nostr_pubkey_hex: pk1
            }
          };
        case 'list_profiles':
        case 'LIST_PERSONAS':
          return {
            type: 'personas_list',
            personas: [
              { id: 'p-l0', name: 'ANCHOR', level: 0, derivation_index: 0, is_anchor: true, did: 'did:key:z6MkAnchor' },
              { id: 'p-l1', name: 'Primary', handle: 'dcbyers13', level: 1, derivation_index: 1, did: 'did:key:z6MkPrimary11111111111111111111111111111111111', nostr_pubkey_hex: pk1 },
              { id: 'p-l2', name: 'Work', handle: 'dcbyers13[1]', level: 2, derivation_index: 2, did: 'did:key:z6MkWork2222222222222222222222222222222222222', nostr_pubkey_hex: pk2 }
            ]
          };
        case 'set_active_profile':
          return {
            type: 'profile_sync',
            profile: {
              id: payload.profile_id,
              name: 'Work',
              handle: 'dcbyers13[1]',
              level: 2,
              did: 'did:key:z6MkWork2222222222222222222222222222222222222',
              nostr_pubkey_hex: pk2
            }
          };
        case 'sign':
          return {
            type: 'signed',
            req_id: payload.req_id,
            vp: { challenge: payload.challenge, proof: { jws: 'ed25519_sig' } }
          };
        case 'sign_event':
          return {
            type: 'signed_event',
            req_id: payload.req_id,
            event: { id: 'native_ev_id', sig: 'native_sig_hex', pubkey: pk1 }
          };
        case 'NIP04_ENCRYPT':
          return {
            type: 'NIP04_ENCRYPT_RESPONSE',
            peer_pubkey: payload.peer_pubkey,
            encrypted_payload: 'ciphertext_b64?iv=iv_b64'
          };
        case 'NIP04_DECRYPT':
          return {
            type: 'NIP04_DECRYPT_RESPONSE',
            peer_pubkey: payload.peer_pubkey,
            plaintext: 'decrypted secret'
          };
        case 'POLY_CREDENTIAL_REQUEST':
          return {
            type: 'POLY_CREDENTIAL_PRESENTATION',
            req_id: payload.req_id,
            presentation: { type: ['VerifiablePresentation'], holder: 'did:key:z6MkPrimary11111111111111111111111111111111111' }
          };
        default:
          return { type: 'error', code: 'UNKNOWN_RPC', message: 'Unexpected RPC: ' + payload.type };
      }
    }
  };

  const sandbox = {
    console,
    WebSocket: FailingWebSocket,
    setTimeout,
    clearTimeout,
    TextEncoder,
    TextDecoder,
    btoa: (s) => Buffer.from(s, 'binary').toString('base64'),
    atob: (s) => Buffer.from(s, 'base64').toString('binary'),
    localStorage: { getItem: () => null, setItem: () => {} },
    CustomEvent: function(type, init) { this.type = type; this.detail = init && init.detail; },
    document: {
      readyState: 'complete',
      cookie: '',
      getElementById: (id) => {
        if (id === 'persona-bridge-status') return statusEl;
        if (id === 'persona-list-container') return listContainer;
        if (id === 'persona-switcher-dropdown') return dropdownEl;
        if (id === 'persona-switcher-btn') return btnEl;
        return null;
      },
      querySelector: () => null,
      querySelectorAll: () => [],
      addEventListener: () => {}
    },
    window: {
      __IYOU_NATIVE_BRIDGE__: nativeBridge,
      location: { protocol: 'https:', hostname: 'wun.iyou.me', pathname: '/', href: 'https://wun.iyou.me/feed' },
      dispatchEvent: (ev) => dispatched.push(ev),
      addEventListener: () => {}
    }
  };
  sandbox.window.window = sandbox.window;
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), sandbox);

  // Let auto-connect hydration promises settle
  await new Promise((r) => setTimeout(r, 20));

  assert.strictEqual(wsConstructed, 0, 'Must never instantiate WebSocket when native bridge is present');
  assert.ok(statusEl.textContent.includes('BRIDGE ONLINE'), 'Pill must indicate BRIDGE ONLINE');
  assert.ok(statusEl.textContent.includes('MOBILE ENCLAVE'), 'Pill must indicate MOBILE ENCLAVE');
  assert.strictEqual(sandbox.window.enclavePersonas.length, 2, 'L0 anchor must be excluded, keeping L1 + L2+');
  assert.ok(listContainer.innerHTML.includes('@dcbyers13'), 'L1 persona rendered');
  assert.ok(listContainer.innerHTML.includes('@dcbyers13[1]'), 'L2+ persona rendered');
  assert.ok(!listContainer.innerHTML.includes('ANCHOR'), 'L0 anchor never rendered');

  // set_active_profile via window.switchPersona
  sandbox.window.switchPersona('p-l2');
  await new Promise((r) => setTimeout(r, 15));
  assert.strictEqual(sandbox.window.activeProfile.handle, 'dcbyers13[1]');

  // sign RPC
  const signRes = await sandbox.window.bridgeClient.signChallenge('challenge-uuid-1');
  assert.strictEqual(signRes.vp.challenge, 'challenge-uuid-1');

  // sign_event via iyouSignEventWithFallback (connected native path)
  const signedEv = await sandbox.window.iyouSignEventWithFallback({ kind: 1, content: 'hello from mobile browser', tags: [] });
  assert.strictEqual(signedEv.id, 'native_ev_id');
  assert.strictEqual(signedEv.sig, 'native_sig_hex');

  // NIP04_ENCRYPT & NIP04_DECRYPT
  const enc = await sandbox.window.bridgeClient.nip04Encrypt(peerHex, 'top secret');
  assert.strictEqual(enc, 'ciphertext_b64?iv=iv_b64');
  const dec = await sandbox.window.bridgeClient.nip04Decrypt(peerHex, enc);
  assert.strictEqual(dec, 'decrypted secret');

  // POLY_CREDENTIAL_REQUEST
  const polyRes = await sandbox.window.bridgeClient.requestPolyCredential({
    required_credential_type: 'KinshipAttestation',
    challenge: 'kin-ch-1'
  });
  assert.strictEqual(polyRes.type, 'POLY_CREDENTIAL_PRESENTATION');

  const types = new Set(nativeCalls.map((c) => c.type));
  for (const expectedType of ['get_profile', 'list_profiles', 'set_active_profile', 'sign', 'sign_event', 'NIP04_ENCRYPT', 'NIP04_DECRYPT', 'POLY_CREDENTIAL_REQUEST']) {
    assert.ok(types.has(expectedType), 'Missing native RPC type: ' + expectedType);
  }
  assert.strictEqual(wsConstructed, 0, 'WebSocket still never opened');
  console.log('NODE_NATIVE_BRIDGE_OK');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
        proc = subprocess.run(
            ["node", "-e", node_script, str(BRIDGE_SRC)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"Node native mobile bridge test failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )
        self.assertIn("NODE_NATIVE_BRIDGE_OK", proc.stdout)

    def test_mobile_safari_remote_session_card_handoff_and_deeplink_sign_event(self) -> None:
        node_script = r"""
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

async function main() {
  const dispatched = [];
  const fetchCalls = [];
  const navigatedUrls = [];

  const statusEl = {
    textContent: 'Bridge Connected',
    className: '',
    attrs: {},
    setAttribute(k, v) { this.attrs[k] = v; },
    getAttribute(k) { return this.attrs[k] || ''; }
  };
  const listContainer = { innerHTML: '' };
  const wrapperAttrs = {
    'data-account-tier': 'sovereign',
    'data-session-did': 'did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND',
    'data-session-handle': '',
    'data-session-display-name': 'Dan Byers',
    'data-session-npub': '',
    'data-session-level': '1',
    'data-idp-base-url': 'https://iyou.me',
    'data-link-base-url': 'https://link.iyou.me'
  };
  const wrapperEl = {
    getAttribute(k) { return wrapperAttrs[k] || ''; },
    setAttribute(k, v) { wrapperAttrs[k] = v; }
  };

  const pkHex = '3bf0c63fcb93463407af97a5e5ee64fa883d107ef9e558472c4eb9aaaefa459d';
  const expectedNpub = 'npub180cvv07tjdrrgpa0j7j7tmnyl2yr6yr7l8j4s3evf6u64th6gkwsyjh6w6';

  async function fakeFetch(url, opts) {
    fetchCalls.push({ url, opts });
    if (url.includes('/api/deck/by-did/')) {
      return {
        ok: true,
        status: 200,
        async json() {
          return {
            handle: '@dcbyers13',
            display_name: 'Dan Byers',
            nip05: 'dcbyers13@iyou.me',
            nostr_pubkey_hex: pkHex
          };
        }
      };
    }
    if (url === 'https://iyou.me/auth/challenge/' && opts && opts.method === 'POST') {
      const body = JSON.parse(opts.body);
      assert.strictEqual(body.next, 'https://wun.iyou.me/post/42?tab=votes');
      return {
        ok: true,
        status: 200,
        async json() {
          return { challenge: '11111111-2222-3333-4444-555555555555' };
        }
      };
    }
    return { ok: false, status: 404, async json() { return {}; } };
  }

  const sandbox = {
    console,
    URL,
    AbortController,
    fetch: fakeFetch,
    setTimeout,
    clearTimeout,
    TextEncoder,
    TextDecoder,
    btoa: (s) => Buffer.from(s, 'binary').toString('base64'),
    atob: (s) => Buffer.from(s, 'base64').toString('binary'),
    localStorage: { getItem: () => null, setItem: () => {} },
    CustomEvent: function(type, init) { this.type = type; this.detail = init && init.detail; },
    document: {
      readyState: 'complete',
      cookie: '',
      getElementById: (id) => {
        if (id === 'persona-bridge-status') return statusEl;
        if (id === 'persona-list-container') return listContainer;
        if (id === 'persona-switcher-container') return wrapperEl;
        if (id === 'persona-mobile-remote-session-card') {
          return listContainer.innerHTML.includes('persona-mobile-remote-session-card') ? {} : null;
        }
        return null;
      },
      querySelector: () => null,
      querySelectorAll: () => [],
      addEventListener: () => {}
    },
    window: {
      location: {
        protocol: 'https:',
        hostname: 'wun.iyou.me',
        pathname: '/post/42',
        href: 'https://wun.iyou.me/post/42?tab=votes'
      },
      dispatchEvent: (ev) => dispatched.push(ev),
      addEventListener: () => {}
    }
  };
  sandbox.window.window = sandbox.window;
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), sandbox);

  // 1. Offline degradation renders Mobile / Remote Session card + by-did enrichment
  sandbox.window.bridgeClient.markPersonaBridgeOffline();
  assert.ok(listContainer.innerHTML.includes('Mobile / Remote Session'), 'Should render Mobile / Remote Session card');
  assert.ok(listContainer.innerHTML.includes('Dan Byers'), 'Should preserve active session display name');
  assert.ok(listContainer.innerHTML.includes('Copy DID'), 'Should include 1-click Copy DID button');
  assert.ok(listContainer.innerHTML.includes('Switch Persona in iyou_mobile'), 'Should include Switch Persona in iyou_mobile CTA');
  assert.ok(listContainer.innerHTML.includes("Open inside iyou_mobile&#39;s Mesh Browser for live 1-tap persona switching, or sign actions via iyou_mobile handoff."));
  assert.ok(!listContainer.innerHTML.includes('Local Enclave Offline (Read-Only Session)'), 'Must not render passive read-only notice');

  // Wait for best-effort by-did enrichment
  await new Promise((r) => setTimeout(r, 20));
  assert.ok(fetchCalls.some((c) => c.url.includes('https://link.iyou.me/api/deck/by-did/did:key:z6MkujsSdMm1j7QqUNaZo8U8kkcJNfFNikUQYJzmZX4wwgND/')));
  assert.ok(listContainer.innerHTML.includes('@dcbyers13'), 'Card should hydrate @handle from by-did');
  assert.ok(listContainer.innerHTML.includes(expectedNpub.slice(0, 14)), 'Card should show truncated npub from by-did');
  assert.ok(dispatched.some((e) => e.type === 'meshProfileSync' && e.detail.handle === 'dcbyers13'));

  // 2. Switch Persona in iyou_mobile mints /auth/challenge/ and launches iyouauth://sign
  const switchResult = await sandbox.window.iyouSwitchPersonaInMobile(null, {
    navigate: (url) => navigatedUrls.push(url)
  });
  assert.strictEqual(switchResult.challenge, '11111111-2222-3333-4444-555555555555');
  assert.strictEqual(navigatedUrls.length, 1);
  const signUrl = new URL(navigatedUrls[0]);
  assert.strictEqual(signUrl.protocol, 'iyouauth:');
  assert.strictEqual(signUrl.hostname, 'sign');
  assert.strictEqual(signUrl.searchParams.get('ch'), '11111111-2222-3333-4444-555555555555');
  assert.strictEqual(signUrl.searchParams.get('url'), 'https://iyou.me');
  const decodedNext = Buffer.from(signUrl.searchParams.get('next'), 'base64url').toString('utf8');
  assert.strictEqual(decodedNext, 'https://wun.iyou.me/post/42?tab=votes');

  // 3. window.iyouSignEventWithFallback falls back to iyouauth://sign-event with base64url unsigned Nostr event
  const signEventResult = await sandbox.window.iyouSignEventWithFallback(
    { kind: 1, created_at: 1765650000, tags: [['t', 'sovereign']], content: 'Hello 🌍 mesh!' },
    { navigate: (url) => navigatedUrls.push(url) }
  );
  assert.strictEqual(signEventResult.handedOff, true);
  assert.strictEqual(signEventResult.transport, 'deep_link');
  assert.strictEqual(navigatedUrls.length, 2);
  const evUrl = new URL(navigatedUrls[1]);
  assert.strictEqual(evUrl.protocol, 'iyouauth:');
  assert.strictEqual(evUrl.hostname, 'sign-event');
  assert.strictEqual(evUrl.searchParams.get('return_url'), 'https://wun.iyou.me/post/42?tab=votes');
  const decodedEv = JSON.parse(Buffer.from(evUrl.searchParams.get('event'), 'base64url').toString('utf8'));
  assert.deepStrictEqual(decodedEv, {
    kind: 1,
    created_at: 1765650000,
    tags: [['t', 'sovereign']],
    content: 'Hello 🌍 mesh!'
  });

  console.log('NODE_MOBILE_SAFARI_HANDOFF_OK');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
        proc = subprocess.run(
            ["node", "-e", node_script, str(BRIDGE_SRC)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"Node mobile Safari handoff test failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )
        self.assertIn("NODE_MOBILE_SAFARI_HANDOFF_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
