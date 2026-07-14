# Information Security SWOT — iyou_ Ecosystem

**Source:** Third-party security analysis (Gemini, 2026-07)
**Reviewed by:** omni_social hub coordination
**Status:** Living document — items tracked in `SECURITY_HARDENING.md`

---

## Strengths (Internal Protections)

1. **Zero-Password Attack Surface** — Traditional relational-database passwords fully deprecated in favor of W3C DIDs and Verifiable Presentations. Eliminates credential stuffing, dictionary attacks, and mass password dumps.

2. **Cryptographic Layer Redundancy** — Three-tier verification pipeline (Python Ed25519 → Rust `verify_vp` → Emergency Bypass) provides defense-in-depth. If one path breaks, others prevent total ecosystem lockout.

3. **Enclave-Style Isolation (iyou_home)** — Private key bytes sealed inside compiled Rust backend (`ed25519-dalek` / `sha2`). Zero private material crosses Tauri IPC or WebSocket boundary to TypeScript frontend. Highly resilient against XSS targeting private variables.

4. **Clamped Cookie Security & Session Isolation** — Each satellite uses strictly bounded cookie spaces (`SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`, `SAMESITE="Lax"`). Cookie names derived from `APP_NAME_PREFIX` eliminate cross-subdomain session contamination.

5. **Immutable Master Admin Elevation** — Administrative privileges managed via environment-injected `ADMIN_DID`, bypassing SQL injection and database-level admin profile tampering.

6. **PKCE Secretless Ingress** — Phase 2 complete. All satellites verified. Eliminates plaintext `OIDC_RP_CLIENT_SECRET` storage vulnerability. *(Completed 2026-07-13)*

---

## Weaknesses (Internal Technical Liabilities)

1. **Tier 3 Emergency Bypass Risk** — Fallback accepts authentication purely via challenge-nonce match without cryptographic signature verification. If an attacker controls the Redis instance or exploits a race condition in state allocation, they can bypass verification entirely.

2. **Bundled Private Key Exposure** — In iyou_home, packaging the Let's Encrypt RSA private key (`production.key`) inside the public application bundle via `env!()` allows extraction by anyone who builds the companion app, enabling local MITM attacks on `wss://home.iyou.me:9001`.

3. **Submodule Interdependency Lock-in** — `did_rust` crate alignment requirement between `iyou_idp` and `iyou_home` creates a brittle testing vector. A single commit divergence breaks `serde_json` serialization key insertion order, causing silent authentication failures.

---

## Opportunities (Ecosystem Hardening Paths)

1. ~~Implement PKCE~~ — **DONE (2026-07-13).** All satellites verified.

2. **Migrate from Polling to Push Architecture** — Transition iyou_home and mobile verification loops from 1-second HTTP polling to message-driven push model. Reduces network chatter and shortens challenge-replay attack windows.

3. **Broaden DID Ledger Matrix** — Activate validation for `did:web` and `did:ethr` to interoperate with broader enterprise standards while maintaining home-baked authentication performance.

---

## Threats (External Vulnerabilities)

1. **DNS Hijacking / Loopback Arbitrage** — `home.iyou.me` resolves globally to `127.0.0.1`. A malicious local process or compromised router could intercept traffic to port 9001, tricking browsers into passing user context to an unauthorized listener.

2. **Rogue Browser Extensions** — Standard front-channel OIDC redirection relies on browser context. Malicious extensions with high-privilege tabs or network intercept permissions could observe callback sequences before code validation completes.

3. **Central Single Point of Failure (SPOF)** — Authentication depends entirely on central `iyou_idp` availability. If the primary OIDC deployment suffers infrastructure outage, every satellite loses its login gateway instantly.

---

## Auditor's Verdict Summary

> Your architecture is remarkably creative and highly secure against mainstream vectors. To move from sovereign experiment to enterprise-grade engineering:
>
> 1. Eliminate bundled TLS private key — use ephemeral, locally-generated self-signed certs
> 2. ~~Implement PKCE~~ — DONE
> 3. Enforce cryptographic validation — Tier 3 bypasses should require manual hard infrastructure flag, not auto-execute
