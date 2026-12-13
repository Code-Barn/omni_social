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


if __name__ == "__main__":
    unittest.main()
