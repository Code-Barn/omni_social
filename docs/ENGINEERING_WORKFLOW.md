# Omni-Social Engineering Workflow & Architectural Invariants

**Version:** 1.0.0  
**Status:** Irrevocable Canonical Standard  
**Applies to:** All Omni-Social Mesh Satellites, Core Hub (`omni_social`), and AI Coding Agents (BigPickle / Antigravity)

---

## 1. The Single-Repo Execution Invariant (Rule 0)

> [!IMPORTANT]
> **RULE 0 (Absolute Invariant):** IDE coding agents operate strictly within the physical boundaries of a **single workspace repository** at a time. Multi-repo agent prompts are strictly prohibited.

1. **Strict Context Isolation:**
   - Every coding agent task must be scoped, launched, and executed within exactly one repository working tree (e.g., `~/CODE_BASE/omni_social`, `~/CODE_BASE/iyou_wun`, or `~/CODE_BASE/iyou_home`).
   - Cross-repository mutations within a single agent session cause context pollution, untracked side effects, broken git histories, and cross-satellite regression failures.
2. **Decomposition Invariant:**
   - Multi-satellite initiatives (such as protocol updates, schema migrations, or subsystem extractions) must NEVER be presented to an agent as a multi-repo prompt.
   - The Lead Architect or orchestrator must decompose cross-repo initiatives into an ordered sequence of discrete, repo-labeled, atomic prompts.
   - Each prompt must specify its target repository explicitly and execute independently.
3. **Execution Boundary:**
   - Agents must never read or write outside their assigned target repository unless an explicit read-only cross-reference directive is granted during Stage 2 reconnaissance.
   - No file creation, editing, or deletion is permitted across repository boundaries.

---

## 2. The 5-Stage Mesh Development Loop

All engineering initiatives across the Omni-Social ecosystem adhere to this 5-stage lifecycle. No stage may be skipped.

```mermaid
flowchart TD
    S1["Stage 1: Strategy & Scope\n(Define Invariants, Ports, Crypto)"] --> S2["Stage 2: Read-Only Reconnaissance (AEP)\n(Strict Read-Only AST/Grep Audits)"]
    S2 --> S3["Stage 3: Synthesis & Review\n(Audit Analysis & Atomic Blueprints)"]
    S3 --> S4["Stage 4: Single-Repo Atomic Build\n(Sequential Per-Repo Execution & Lints)"]
    S4 --> S5["Stage 5: Verification & Regression\n(Socket Testing, Test Suites, Spec Sync)"]
```

### Stage 1: Strategy & Scope
- **Objective:** Establish architectural invariants, interface boundaries, network port allocations, and cryptographic models before touching any code.
- **Activities:**
  - Define data contracts, protocol boundaries (e.g., RFC 7395 XMPP over WebSocket, NIP-04/NIP-44, OMEMO X3DH).
  - Allocate non-colliding localhost ports, domain names, and cookie namespaces.
  - Document assumptions, failure modes, and threat models.
- **Output:** Architectural brief or RFC draft.

### Stage 2: Read-Only Reconnaissance / Architectural Exploration Phase (AEP)
- **Objective:** Map current implementations, catalog dependencies, and discover edge cases without altering system state.
- **Rules:**
  - **STRICTLY READ-ONLY:** Zero file modifications, writes, or deletions.
  - Agents inspect codebase via AST parsing, line-numbered code-walking, and targeted symbol searches.
  - Audit existing views, controllers, templates, scripts, models, network endpoints, and mock fallbacks.
- **Output:** Comprehensive **Diagnostics & Audit Report** cataloging all file paths, line ranges, wire formats, and architectural debt.

### Stage 3: Synthesis & Review
- **Objective:** Review findings and design an atomic migration roadmap.
- **Activities:**
  - Human Engineer and Lead Architect evaluate the Stage 2 Diagnostics Report.
  - Formulate decoupling surfaces, deprecation schedules, and extraction strategies.
  - Break down the implementation into independent, repo-isolated **Action Blueprints** adhering to Rule 0.
- **Output:** Phased execution blueprint with per-repo agent prompts.

### Stage 4: Single-Repo Atomic Build
- **Objective:** Implement changes incrementally, one repository at a time.
- **Rules:**
  - Execute prompts strictly per target repository.
  - Write atomic, test-covered code conforming to local framework patterns (Django, React, Tauri/Rust).
  - Run local linters, compilers, and unit tests (`cargo test`, `pytest`, `npm test`, `ruff check`) before finalizing the session.
  - Automatically commit clean, passing state with conventional commit semantics (`feat:`, `fix:`, `refactor:`, `docs:`).

### Stage 5: Verification & Multi-Node Regression
- **Objective:** Validate cross-satellite interoperability across the sovereign mesh.
- **Activities:**
  - Live socket and wire testing across local daemons (Signature Bridge `:9001`, Blossom `:9002`, Nostr `:9003`, XMPP `:5222`/`:5281`).
  - End-to-end authentication, token exchange, and cryptographic payload round-trip verification.
  - Multi-node automated test suites and contract synchronization across hub docs (`docs/satellite-coordination.md`, `DEVELOPER_GUIDE.md`).
- **Output:** Production-ready release verification and spec synchronization.

---

## 3. Subsystem Extraction Protocol

When extracting coupled functionality out of parent satellites (e.g., extracting real-time chat out of `iyou_wun` and `iyou_home` into `iyou_chat`), follow this 4-step protocol:

```mermaid
flowchart LR
    A["1. Inventory & Wire Audit\n(Stage 2 AEP)"] --> B["2. Standalone Hub Greenfield\n(New Satellite Setup)"]
    B --> C["3. Consumer Hooks & Embeds\n(Dual-Run / Shim Layer)"]
    C --> D["4. Deprecation & Cleansing\n(Prune Dead Scaffolding)"]
```

### 1. Inventory & Wire Audit (Stage 2)
- Map every coupled touchpoint across parent satellites:
  - URLs and views handling session bootstrap or stanzas.
  - DOM elements, floating dock markup, stylesheets, and third-party scripts.
  - In-process services, child processes, ports, and certificates.
  - JID formats, authentication credentials, and encryption shims.

### 2. Standalone Hub Greenfield Build (Stage 4)
- Initialize the target standalone satellite (e.g., `iyou_chat`).
- Implement the protocol server/client natively with production-grade dependencies:
  - Standardized XMPP server (e.g., containerized Prosody with `mod_websocket`, `mod_mam`) or dedicated relay service.
  - Real cryptographic implementations (e.g., Signal Protocol / OMEMO Double Ratchet) replacing any mock AES/SHA scaffolds.
  - Full-featured standalone web UI and embeddable dock bundle (`<iyou-chat-dock>`).
- Register the new satellite across hub indices (`omni_social`).

### 3. Consumer Hooks & Embeds (Stage 4)
- Update parent satellites to consume the new service without breaking existing flows:
  - Replace hardcoded in-page chat engines with lightweight consumer hooks (deep-links, postMessage shims, or single `<script>` embed docks).
  - Preserve action triggers (e.g., "💬 Chat" buttons on user profiles and contact lists) while updating their event handlers to point to the new satellite.
  - Retain unread badge listeners mirroring status from the new hub.

### 4. Deprecation & Cleansing (Stage 4 & 5)
- Safely prune dead, coupled code from parent satellites:
  - Delete legacy inline views, dead CDN assets, mock fallback scripts, and dormant sockets.
  - Update automated test suites to test integration contracts rather than deleted internal implementations.
  - Verify that regression suites pass with zero orphaned files or broken imports.

---

## 4. Architectural Invariant Checklist

Before declaring any engineering task complete, verify compliance:
- [ ] **Rule 0 Respected:** Task was executed in exactly one repository working tree.
- [ ] **No Mixed-Content Sockets:** WebSockets over HTTPS always use `wss://` on validated ports; plain `ws://127.0.0.1` is restricted to local HTTP development.
- [ ] **RFC 7622 Compliance:** User and peer JIDs strictly enforce lowercase hex localparts without raw colons or multibase prefixes (`did:key:...`).
- [ ] **Zero Synthetic Ciphers:** All E2EE payloads use standardized cryptographic suites (X3DH + Double Ratchet or Secp256k1 ECDH), never static hash scaffolds.
- [ ] **Auto-Commit Verification:** Working tree is clean, linters pass, and changes are committed under conventional semantics.
