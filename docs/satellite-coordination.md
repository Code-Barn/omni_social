# Satellite Coordination Index

**Hub:** `omni_social`
**Last synced:** 2026-07-13

Each satellite repo has a `TODO.md` in its root, orchestrated from this central hub.
Edit tasks here first, then propagate to the satellite repos via their agents.

---

## TODO Registry

| App | Repo | TODO.md | Status | Key Items |
|:---|:---|:---|:---|:---|
| iyou_idp | `~/CODE_BASE/iyou_idp/` | [TODO.md](../../../iyou_idp/TODO.md) | — | System root. No accent color. |
| iyou_wun | `~/CODE_BASE/iyou_wun/` | [TODO.md](../../../iyou_wun/TODO.md) | — | Social Hub. violet. |
| iyou_poly | `~/CODE_BASE/iyou_poly/` | [TODO.md](../../../iyou_poly/TODO.md) | — | Ecosystem Core. purple. |
| iyou_name | `~/CODE_BASE/iyou_name/` | [TODO.md](../../../iyou_name/TODO.md) | Active | Bootstrap→Tailwind eval, ecosystem bar gap drift fix |
| iyou_hive | `~/CODE_BASE/iyou_hive/` | [TODO.md](../../../iyou_hive/TODO.md) | — | Legal Vault. orange. |
| iyou_ride | `~/CODE_BASE/iyou_ride/` | [TODO.md](../../../iyou_ride/TODO.md) | — | Transit Auction. lime. |
| dc_tech_website | `~/CODE_BASE/dc_tech_website/` | [TODO.md](../../../dc_tech_website/TODO.md) | — | Corporate Hardening. indigo. |
| iyou_safe | `~/CODE_BASE/iyou_safe/` | [TODO.md](../../../iyou_safe/TODO.md) | — | Crisis Triage. rose. |
| iyou_talk | `~/CODE_BASE/iyou_talk/` | [TODO.md](../../../iyou_talk/TODO.md) | — | Mental Support. cyan. |
| iyou_clar | `~/CODE_BASE/iyou_clar/` | [TODO.md](../../../iyou_clar/TODO.md) | — | Directory Ledger. emerald. |
| iyou_play | `~/CODE_BASE/iyou_play/` | [TODO.md](../../../iyou_play/TODO.md) | — | Athletics Master. amber. Reference implementation. |
| iyou_home | `~/CODE_BASE/iyou_home/` | [TODO.md](../../../iyou_home/TODO.md) | — | Tauri/Rust local enclave. No accent. |

---

## Active Coordinations

| Ticket | Target Repo | Assigned | Status | Notes |
|:---|:---|:---|:---|:---|
| Ecosystem bar gap drift | iyou_name | — | Open | Bootstrap CSS interference with Tailwind `gap-4`. Scoped reset needed. |
| Bootstrap→Tailwind eval | iyou_name | — | Potential | Not committed — pending decision. |
| SEC-001 | iyou_idp | — | Open | Tier 3 emergency bypass lockdown. Require manual infrastructure flag. |
| SEC-002 | iyou_home | — | Open | Remove bundled Let's Encrypt private key. Replace with ephemeral self-signed certs. |
| SEC-003 | iyou_idp, iyou_home | — | Open | did_rust submodule commit-hash alignment enforcement. |
| SEC-004 | iyou_idp, iyou_home | — | Open | Central SPOF mitigation — offline auth fallback. |
| SEC-005 | iyou_home | — | Open | Polling → Push migration (WebSocket/SSE). |
| SEC-006 | iyou_home | — | Open | DNS hijack mitigation — cert pinning for wss://home.iyou.me:9001. |

---

## Protocol

1. **Edit tasks here first** in this index.
2. **Propagate** to the satellite's `TODO.md` by editing the file directly.
3. **Agents** in each repo pick up tasks from their local `TODO.md`.
4. **Status updates** flow back: agent marks `[x]` in local TODO, hub syncs this index.
