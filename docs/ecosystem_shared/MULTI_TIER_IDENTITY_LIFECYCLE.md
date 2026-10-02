# Multi-Tier Identity Lifecycle & Cross-Device Mobility Spec
**Identifier:** OMNI-AUTH-TIERS-V2
**Hub:** omni_social
**Status:** Living Canonical Standard

## 1. The Three Tiers Defined
* **Tier 3 (Desktop Enclave):** Direct loopback signing via `iyou_home` (ws://127.0.0.1:9001). Full sovereignty, air-gapped root seed, Project Zero vault hierarchy.
* **Tier 2 (Mobile Authenticator):** Out-of-band (OOB) QR challenge signing via `iyou_mobile`. Hardware-backed keys in Secure Enclave / StrongBox.
* **Tier 1 (Managed Convenience):** Cloud-assisted onboarding via WebAuthn Passkeys, verified email OTP, and OAuth2 federation. Custodial `did:web` anchored in HashiCorp Vault until graduation.

## 2. Cross-Tier Ingress Invariants
1. **Tier 3 <-> Tier 2 Parity:** A user holding a self-custodied `did:key` must be able to authenticate seamlessly via Tier 3 (loopback) on desktop or Tier 2 (QR scan) on mobile without database mutations.
2. **Post-Graduation Ingress:** Graduation shreds the Vault-held private seed. It converts the account tier to `sovereign`. Post-graduation ingress MUST support:
   - Tier 3 WebSocket verification.
   - Tier 2 Mobile QR verification.
   - Hardware-bound Passkey assertion (WebAuthn), asserting identity without server-side key escrow.
3. **Zero Cleartext Passwords:** No tier may persist cleartext or hashed passwords in PostgreSQL. All user records enforce `set_unusable_password()`.
