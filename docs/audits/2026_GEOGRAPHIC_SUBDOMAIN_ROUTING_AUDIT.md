# 2026 Canonical Multi-Level Subdomain & Geographic Routing Audit

**Author:** Antigravity Mesh Ecosystem Agent  
**Date:** 2026-10-01  
**Hub:** `omni_social`  
**Target:** Ecosystem-wide standardization (`iyou_*`, `dc_tech_website`, `k3s_vm`, `vps_1984`)

---

## 1. Executive Summary

This audit investigates the multi-tier geographic subdomain setup across the `iyou_` ecosystem. The goal is to determine the canonical, fully working multi-level subdomain routing architecture that functions dynamically without requiring explicit DNS records per locality, and to define the standardization roadmap for `omni_social` and its satellite applications.

### Key Audit Findings
1. **Canonical Middleware Implementation:** `iyou_poly` (`apps/core/middleware.py` + `geo_data.py`) contains the most architecturally robust, scalable, and secure implementation. It evaluates subdomain tokens right-to-left against ISO-3166-1 country codes and US postal state codes, exposes hierarchical jurisdiction levels (`ward`, `city`, `county`, `state`, `country`), bypasses cluster internal requests (`.cluster.local`, raw IPs, `/healthz`), and strictly fails closed (`Http404` / `HttpResponseNotFound`) upon invalid jurisdictions.
2. **Settings Contract:** `iyou_play` passed 13 test cases because its `ALLOWED_HOSTS` configuration employs Django's leading-dot wildcard convention (`.play.iyou.me`). This recursively allows all nested subdomains without manual enumeration. Neither `iyou_play` nor `iyou_talk` flattens host headers; dots are strictly preserved.
3. **DNS & Edge Infrastructure:**
   - **Authoritative DNS:** Managed at **1984.is** (Icelandic sovereign DNS), **not** Cloudflare (commercial DNS APIs are explicitly prohibited by sovereign mesh policy).
   - **Wildcard Resolution:** A single wildcard A record (`*.iyou.me. 900 IN A 89.127.234.121`) at 1984.is recursively resolves all arbitrary multi-tier subdomains (`dkc.il.us.play.iyou.me`, `us.play.iyou.me`, etc.) to the VPS edge IP under RFC 1034 / RFC 4592. No per-locality DNS records exist or are needed.
   - **VPS Edge Proxy:** VPS (89.127.234.121) runs an Nginx `stream` module with `ssl_preread` on port 443. All traffic (except `cdn.iyou.me`) passes through an encrypted WireGuard tunnel directly to K3s Traefik at `10.0.0.2:443`.
   - **TLS & ACME Reality:** TLS is terminated on K3s via `cert-manager` with Let's Encrypt HTTP-01 challenges (`letsencrypt-prod`). **Traefik does NOT handle on-demand ACME**, and HTTP-01 challenges **cannot** validate wildcard certificates (`*.iyou.me`). Furthermore, x509 wildcard certificates (RFC 6125) only match a single level of subdomain. Consequently, multi-dot locality subdomains (`dkc.il.us.play.iyou.me`) currently hit Traefik's fallback self-signed certificate unless explicitly requested or until DNS-01 validation at 1984.is is implemented.
   - **Traefik Routing:** Traefik uses `IngressRoute` CRD rules with `HostRegexp` (e.g. `{subdomain:[a-z0-9.-]+}.help.iyou.me` or `HostRegexp('^.+\\.poly\\.iyou\\.me$')`) to route multi-level subdomains to the appropriate service.

---

## 2. Inventory of Geographic Middleware Across Repositories

| Repository | Middleware Class | File Location | Right-to-Left Strategy | 404 on Invalid? | System Subdomain Bypass | Exposed Attributes |
|:---|:---|:---|:---|:---|:---|:---|
| [`iyou_poly`](file:///Users/macuser/CODE_BASE/iyou_poly/apps/core/middleware.py) | `GeographicRoutingMiddleware` | `apps/core/middleware.py` + `geo_data.py` | Slices against `POLY_BASE_DOMAIN`. Validates `tokens[-1]` (country) and `tokens[-2]` (state). | **Yes** (404) | `api`, `admin`, `static`, `media`, `ws`, `relay`, `auth`, `blossom` | `request.geographic_scope`<br>`request.scope_tokens`<br>`request.jurisdiction_level` |
| [`iyou_play`](file:///Users/macuser/CODE_BASE/iyou_play/apps/core/middleware.py) | `GeographicRoutingMiddleware` | `apps/core/middleware.py` | Slices against hardcoded `BASE_DOMAINS`. Validates `tokens[-1]` (country), `tokens[-2]` (state), and `tokens[-3]` (county). | **Yes** (404) | `admin`, `api`, `mods`, `devs` | `request.geographic_scope` |
| [`iyou_talk`](file:///Users/macuser/CODE_BASE/iyou_talk/apps/core/middleware.py) | `GeographicRoutingMiddleware` | `apps/core/middleware.py` | Strips `.TALK_BASE_DOMAIN`, filters keywords (`www`, `api`, `admin`, `m`), joins remaining. | **No** (returns `None`) | `www`, `api`, `admin`, `m` | `request.geographic_scope` |
| [`iyou_life`](file:///Users/macuser/CODE_BASE/iyou_life/apps/core/middleware.py) | `GeographicRoutingMiddleware` | `apps/core/middleware.py` | Strips `LIFE_BASE_DOMAIN` suffix. | **No** (returns `None`) | None | `request.geographic_scope` |
| [`iyou_safe`](file:///Users/macuser/CODE_BASE/iyou_safe/apps/core/middleware.py) | `GeographicRoutingMiddleware` | `apps/core/middleware.py` | Searches for `"safe"` token, slices `parts[:safe_index]`, assigns `geo_parts[0]`. | **No** (returns `"global"`) | None | `request.geo_scope`<br>`request.geo_scope_list`<br>`request.subdomain_namespace` |
| [`iyou_clar`](file:///Users/macuser/CODE_BASE/iyou_clar/apps/core/middleware.py) | `EcosystemLocalityMiddleware` | `apps/core/middleware.py` | Slices against `CLAR_BASE_DOMAIN`. Assigns `extra_parts[-1]` (country), `extra_parts[-2]` (state), `extra_parts[-3]` (locality). | **No** (returns dict with `None`) | None | `request.locality` (dict) |
| [`iyou_ride`](file:///Users/macuser/CODE_BASE/iyou_ride/apps/core/middleware.py) | `GeographicRoutingMiddleware` | `apps/core/middleware.py` | Searches for `"ride"` token, assigns `prefix_parts[-1]` (country), `[-2]` (state), `[-3]` (locality). | **No** (silent bypass) | `admin`, `api`, `static`, `media`, `health` | `request.scope_context` (dict) |
| [`iyou_walk`](file:///Users/macuser/CODE_BASE/iyou_walk/apps/core/middleware.py) | `GeographicRoutingMiddleware` | `apps/core/middleware.py` | Strips `WALK_BASE_DOMAIN` suffix. | **No** (returns `None`) | None | `request.geographic_scope` |
| [`iyou_stay`](file:///Users/macuser/CODE_BASE/iyou_stay/apps/core/middleware.py) | `GeographicRoutingMiddleware` | `apps/core/middleware.py` | Strips `STAY_BASE_DOMAIN` suffix (via `MiddlewareMixin`). | **No** (returns `None`) | None | `request.geographic_scope` |
| [`iyou_help`](file:///Users/macuser/CODE_BASE/iyou_help/apps/core/middleware/geographic.py) | `GeographicRoutingMiddleware` | `apps/core/middleware/geographic.py` | Strips `HELP_BASE_DOMAIN` suffix. | **No** (returns `"global"`) | None | `request.geographic_scope` |
| [`iyou_wun`](file:///Users/macuser/CODE_BASE/iyou_wun) | **None** | — | Not implemented. | — | — | — |
| [`dc_tech_website`](file:///Users/macuser/CODE_BASE/dc_tech_website) | **None** | — | Corporate landing site; geographic routing not required. | — | — | — |

---

## 3. Right-to-Left Parsing Comparison: Five Target Middlewares

### 3.1 `iyou_play` (`apps/core/middleware.py`)
- **Host Extraction:** `host = request.get_host().split(":")[0]`. Strips leading `www.`.
- **Base Domain Check:** Matches against hardcoded tuple `BASE_DOMAINS = ("play.iyou.me", "localhost")`. If `host == domain`, scope is `None`. If `host.endswith("." + domain)`, extracts prefix.
- **Right-to-Left Logic:**
  ```python
  tokens = subdomain.split(".")
  rightmost = tokens[-1]
  if rightmost in SYSTEM_KEYWORDS:
      request.geographic_scope = None
  elif rightmost in VALID_ISO_CODES:
      _validate_tiers(tokens)
      request.geographic_scope = subdomain
  else:
      raise Http404("Unrecognized subdomain structure")
  ```
- **Tier Validation (`_validate_tiers`):**
  - Depth $\ge 3$: `county = tokens[-3]`, `state = tokens[-2]`, `country = tokens[-1]`. Validates country in `VALID_ISO_CODES`, state in `VALID_US_STATES`, county in `VALID_COUNTIES`.
  - Depth $= 2$: `state = tokens[-2]`, `country = tokens[-1]`.
  - Depth $= 1$: `country = tokens[0]`.
- **Limitations:**
  - `VALID_COUNTIES` is hardcoded to a tiny static set of 20 Illinois counties (`dkc`, `cook`, `lake`, `dupage`, `will`, `kane`, `mchenry`, etc.). Any valid county in another state raises `Http404`.
  - `BASE_DOMAINS` is hardcoded at the module top level rather than being dynamically sourced from `django.conf.settings.PLAY_BASE_DOMAIN`.

### 3.2 `iyou_talk` (`apps/core/middleware.py`)
- **Host Extraction:** `host = request.get_host().split(":")[0]`.
- **Base Domain Check:** Dynamically reads `base = getattr(settings, "TALK_BASE_DOMAIN", "talk.iyou.me")`.
- **Right-to-Left Logic:**
  ```python
  if host == base or host.startswith(("127.", "192.168.", "10.")) or host == "localhost":
      request.geographic_scope = None
  elif host.endswith("." + base):
      prefix = host.removesuffix("." + base)
      parts = [p for p in prefix.split(".") if p not in ("www", "api", "admin", "m")]
      request.geographic_scope = ".".join(parts) if parts else None
  else:
      request.geographic_scope = None
  ```
- **Limitations:**
  - Performs **no** geographic verification (does not validate against ISO country or US state tables). An arbitrary string like `nonexistent.talk.iyou.me` is accepted as `geographic_scope = "nonexistent"`.
  - Does **not** raise `Http404` for invalid or malicious host prefixes.
  - Slices left-to-right to filter system words rather than strictly checking whether the rightmost anchor is a system endpoint.

### 3.3 `iyou_life` (`apps/core/middleware.py`)
- **Host Extraction:** `host = request.get_host().split(":")[0]`.
- **Base Domain Check:** Reads `base_domain = getattr(settings, "LIFE_BASE_DOMAIN", "life.iyou.me")`.
- **Right-to-Left Logic:**
  ```python
  if host == base_domain or host == "localhost" or host == "127.0.0.1":
      request.geographic_scope = None
  elif host.endswith("." + base_domain):
      prefix = host[: -(len(base_domain) + 1)]
      request.geographic_scope = prefix
  else:
      request.geographic_scope = None
  ```
- **Limitations:**
  - Minimal string slicing with zero token validation.
  - Does not strip `www.` or bypass system keywords (`api`, `admin`).
  - Does not fail closed with `Http404`.

### 3.4 `iyou_safe` (`apps/core/middleware.py`)
- **Host Extraction:** `host = request.get_host().split(":")[0]`.
- **Right-to-Left Logic:**
  ```python
  parts = host.split(".")
  request.geo_scope = "global"
  request.geo_scope_list = ["global"]
  request.subdomain_namespace = None
  if len(parts) > 3:
      try:
          safe_index = parts.index("safe")
          if safe_index >= 1:
              geo_parts = parts[:safe_index]
              request.geo_scope_list = geo_parts
              request.geo_scope = geo_parts[0]
      except ValueError:
          pass
  ```
- **Limitations:**
  - Non-standard attribute naming: attaches `request.geo_scope` instead of `request.geographic_scope`.
  - Sets `request.geo_scope = geo_parts[0]` (the leftmost token, e.g. `"dkc"`), ignoring state and country!
  - Hardcodes search for the token `"safe"`, failing if the domain is customized.
  - No 404 validation.

### 3.5 `iyou_clar` (`apps/core/middleware.py`)
- **Host Extraction:** `host = request.META.get("HTTP_HOST", "")` (does not strip port, does not use `get_host()`).
- **Right-to-Left Logic:**
  ```python
  base_parts = settings.CLAR_BASE_DOMAIN.split(".")
  host_parts = host.split(".")
  locality = {"country": None, "state": None, "locality": None}
  if len(host_parts) > len(base_parts):
      extra_parts = host_parts[: -len(base_parts)]
      if len(extra_parts) >= 1:
          locality["country"] = extra_parts[-1]
      if len(extra_parts) >= 2:
          locality["state"] = extra_parts[-2]
      if len(extra_parts) >= 3:
          locality["locality"] = extra_parts[-3]
  request.locality = locality
  ```
- **Limitations:**
  - Class name is `EcosystemLocalityMiddleware`, diverging from `GeographicRoutingMiddleware`.
  - Exposes `request.locality` as a dictionary instead of `request.geographic_scope` as a dot-string.
  - Does not handle port numbers in `HTTP_HOST`.
  - No 404 validation.

---

## 4. In-Depth Analysis: `iyou_play` vs `iyou_talk` Settings

### 4.1 `ALLOWED_HOSTS`
- **`iyou_play`:**
  ```python
  env = environ.Env(
      DJANGO_DEBUG=(bool, False),
      DJANGO_ALLOWED_HOSTS=(list, [".play.iyou.me", "localhost", "127.0.0.1", ".localhost"]),
  )
  ALLOWED_HOSTS = env("DJANGO_ALLOWED_HOSTS")
  ```
  **Why it works:** Django's `validate_host()` treats any pattern beginning with a dot (`.play.iyou.me`) as a wildcard matching both the exact domain (`play.iyou.me`) and any arbitrary subdomain (`us.play.iyou.me`, `il.us.play.iyou.me`, `dkc.il.us.play.iyou.me`). This is the key reason `iyou_play` passed all 13 test cases without explicit host entries.
- **`iyou_talk`:**
  ```python
  env = environ.Env(
      DEBUG=(bool, False),
      ALLOWED_HOSTS=(list, []),
  )
  ALLOWED_HOSTS = env("ALLOWED_HOSTS")
  ```
  In `iyou_talk/.env`: `ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0`
  In `k3s_vm/apps/iyou-talk/values.yaml`: `allowedHosts: "talk.iyou.me,127.0.0.1,localhost"`
  **Defect:** `iyou_talk` omits the leading dot (`.talk.iyou.me`). In production, incoming requests for `dkc.il.us.talk.iyou.me` are blocked with `DisallowedHost` (HTTP 400) before reaching `GeographicRoutingMiddleware`.

### 4.2 `CSRF_TRUSTED_ORIGINS`
- Neither `iyou_play` nor `iyou_talk` configures `CSRF_TRUSTED_ORIGINS` in `config/settings.py`.
- **Ecosystem Requirement:** Under Django 4.0+, cross-subdomain form POSTs require `CSRF_TRUSTED_ORIGINS = ["https://*.play.iyou.me", "https://play.iyou.me"]`. This must be added to the standard contract.

### 4.3 Base Domain Settings
- **`iyou_play`:** Missing `PLAY_BASE_DOMAIN` in `config/settings.py`. Hardcoded in `apps/core/middleware.py` as `BASE_DOMAINS = ("play.iyou.me", "localhost")`.
- **`iyou_talk`:** Configured properly in `config/settings.py`:
  ```python
  TALK_BASE_DOMAIN = env("TALK_BASE_DOMAIN", default="talk.iyou.me")
  ```

### 4.4 Host Header Flattening vs Dot Preservation
- Both applications set:
  ```python
  SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
  USE_X_FORWARDED_HOST = True
  ```
- Neither application flattens host headers. In `request.get_host()`, `HTTP_X_FORWARDED_HOST` / `HTTP_HOST` retains every period (`dkc.il.us.play.iyou.me`). The middleware splits on `.` directly.

### 4.5 Cookie Domain Scoping
- **`iyou_play`:**
  ```python
  SESSION_COOKIE_DOMAIN = ".play.iyou.me"
  CSRF_COOKIE_DOMAIN = ".play.iyou.me"
  ```
  Permits session and CSRF cookie sharing across all geographic subdomains within `iyou_play` while adhering to `OMNI_SOCIAL_PEER_FEDERATION_SPEC` §8.2 (forbidding apex `.iyou.me` cookie scoping).
- **`iyou_talk`:** Neither `SESSION_COOKIE_DOMAIN` nor `CSRF_COOKIE_DOMAIN` is set (defaults to exact host, preventing session persistence across locality hops).

---

## 5. DNS & Subdomain Routing Across the Ecosystem

### 5.1 Authoritative DNS Architecture (1984.is)
- Verified via live query against authoritative nameservers (`ns1.1984.is`, `ns0.1984.is`):
  ```
  dig @ns1.1984.is "*.iyou.me" A +noall +answer
  *.iyou.me.  900  IN  A  89.127.234.121
  ```
- Under RFC 1034 (§4.3.3) and RFC 4592, the single wildcard label `*.iyou.me` matches **any** un-delegated subdomain at **any** depth:
  - `play.iyou.me` $\rightarrow$ `89.127.234.121`
  - `us.play.iyou.me` $\rightarrow$ `89.127.234.121`
  - `dkc.il.us.play.iyou.me` $\rightarrow$ `89.127.234.121`
  - `anything.random.subdomain.iyou.me` $\rightarrow$ `89.127.234.121`
- Multi-label wildcards (`*.*.*.iyou.me`) do **not** exist in standard DNS and are not configured.
- Cloudflare is **not** used for `iyou.me`. Per `k3s_vm/AGENT.md` (line 361): *"Sovereign network policy: Cloudflare and commercial DNS API integrations are explicitly rejected."*

### 5.2 VPS Edge Routing (`vps_1984`)
- Node IP: `89.127.234.121`
- Nginx configuration (`ansible/roles/vps_edge_node/templates/nginx.conf.j2`):
  ```nginx
  stream {
      map $ssl_preread_server_name $backend_443 {
          cdn.iyou.me    127.0.0.1:8443;
          default        10.0.0.2:443;
      }
      server {
          listen 80;
          proxy_pass 10.0.0.2:80;
      }
      server {
          listen 443;
          ssl_preread on;
          proxy_pass $backend_443;
      }
  }
  ```
- **Port 80**: Blind Layer 4 TCP proxy to K3s cluster over WireGuard (`10.0.0.2:80`).
- **Port 443**: SNI preread. Directs `cdn.iyou.me` to local IPFS cache; all other hostnames (default) pass through to K3s Traefik at `10.0.0.2:443`.

### 5.3 K3s Ingress, Traefik & ACME
- **TLS Issuance:** Managed by `cert-manager` with `letsencrypt-prod` ClusterIssuer using **HTTP-01** challenges.
- **On-Demand ACME:** Traefik does **not** perform on-demand ACME.
- **Wildcard ACME Limitation:** Let's Encrypt HTTP-01 challenges **cannot** validate wildcard domains (`*.iyou.me` or `*.play.iyou.me`). Wildcard certs require DNS-01, which is not yet automated on 1984.is.
- **x509 Single-Level Wildcard Limitation (RFC 6125):** Even with DNS-01, a wildcard certificate `*.play.iyou.me` matches only one label (`us.play.iyou.me`). It does **not** match `dkc.il.us.play.iyou.me`.
- **Live Edge Test Verification:**
  - `play.iyou.me` $\rightarrow$ Valid Let's Encrypt certificate (`SAN: play.iyou.me, us.play.iyou.me`)
  - `us.play.iyou.me` $\rightarrow$ Valid Let's Encrypt certificate (`SAN: play.iyou.me, us.play.iyou.me`)
  - `dkc.il.us.play.iyou.me` $\rightarrow$ Returns **Traefik Default Self-Signed Certificate** (`TRAEFIK DEFAULT CERT`) because no matching certificate is provisioned in the cluster.
- **Traefik IngressRoute Routing:**
  In `k3s_vm/apps/iyou-help/templates/wildcard-ingressroute.yaml` and `iyou-walk`:
  ```yaml
  apiVersion: traefik.io/v1alpha1
  kind: IngressRoute
  metadata:
    name: iyou-help-wildcard
  spec:
    entryPoints:
      - websecure
    routes:
      - match: HostRegexp(`{subdomain:[a-z0-9.-]+}.help.iyou.me`)
        kind: Rule
        services:
          - name: iyou-help
            port: 80
  ```
  In `k3s_vm/apps/iyou-poly`:
  ```yaml
  match: "Host(`poly.iyou.me`) || HostRegexp(`^.+\\.poly\\.iyou\\.me$`)"
  ```
  This Traefik regex route correctly matches multi-dot subdomains and forwards them to the pod.

---

## 6. Comparative Diff: `iyou_play` / `iyou_talk` vs `iyou_poly` / `iyou_wun`

```
┌─────────────────────────┬──────────────────────┬──────────────────────┬──────────────────────┬──────────────────────┐
│ Vector                  │ iyou_play            │ iyou_talk            │ iyou_poly            │ iyou_wun            │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ Middleware              │ apps.core.middleware │ apps.core.middleware │ apps.core.middleware │ None (Absent)        │
│                         │ GeographicRoutingMW  │ GeographicRoutingMW  │ GeographicRoutingMW  │                      │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ Validation Data Source  │ Hardcoded in file    │ No validation        │ Separate module      │ N/A                  │
│                         │ (20 IL counties)     │                      │ (apps/core/geo_data) │                      │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ Country Scope           │ 59 ISO codes         │ None (permissive)    │ 41 ISO codes         │ N/A                  │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ State Scope             │ 56 US states/terrs   │ None (permissive)    │ 56 US states/terrs   │ N/A                  │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ County Scope            │ Hardcoded IL set     │ Permissive           │ Open string          │ N/A                  │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ Request Attributes      │ .geographic_scope    │ .geographic_scope    │ .geographic_scope    │ N/A                  │
│                         │                      │                      │ .scope_tokens        │                      │
│                         │                      │                      │ .jurisdiction_level  │                      │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ Failure Mode            │ Http404              │ Silent None          │ HttpResponseNotFound │ N/A                  │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ Base Domain Setting     │ Hardcoded tuple      │ TALK_BASE_DOMAIN     │ POLY_BASE_DOMAIN     │ None                 │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ Cluster/Health Bypass   │ None                 │ IP prefix match      │ /health/, /healthz,  │ N/A                  │
│                         │                      │                      │ .cluster.local, IPs  │                      │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ Leading-Dot ALLOWED_HOST│ Yes (.play.iyou.me)  │ No (talk.iyou.me)    │ Yes (.poly.iyou.me)  │ No (wun.iyou.me)     │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ IngressRoute Wildcard   │ Ingress only         │ Ingress only         │ IngressRoute regexp  │ Ingress only         │
├─────────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┼──────────────────────┤
│ Test Coverage           │ 13 unit tests        │ 12 unit tests        │ 9 unit tests         │ 0 tests              │
│                         │ (Django/pytest)      │ (Django TestCase)    │ (pytest)             │                      │
└─────────────────────────┴──────────────────────┴──────────────────────┴──────────────────────┴──────────────────────┘
```

### Synthesis of Best Patterns
- **`iyou_poly`** provides the most mature, decoupled architecture: `geo_data.py` separates country/state definitions; it attaches parsed tokens and jurisdiction levels; it bypasses internal Kubernetes health checks; and it rejects invalid countries/states with 404.
- **`iyou_play`** provides the complete test matrix (13 test cases) and demonstrates why `ALLOWED_HOSTS = [".play.iyou.me", ...]` is required for Django multi-level subdomain routing.
- **`iyou_talk`** demonstrates how dynamic base domain settings (`TALK_BASE_DOMAIN`) and view filtering (`SupportGroup` COGS vs POGS) consume the geographic scope.
- **`iyou_wun`** has zero geographic routing logic and must be upgraded to support regional federated timelines.

---

## 7. Action Plan for Ecosystem Standardization

1. **Codify Canonical Specification:** Create `docs/specs/CANONICAL_GEOGRAPHIC_ROUTING_SPEC.md` in `omni_social`.
2. **Standardize Satellite Implementation:**
   - Package canonical `GeographicRoutingMiddleware` and `geo_data.py` as ecosystem standards.
   - Enforce settings:
     ```python
     <APP>_BASE_DOMAIN = env("<APP>_BASE_DOMAIN", default="<app>.iyou.me")
     ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=[f".{<APP>_BASE_DOMAIN}", "localhost", "127.0.0.1", ".localhost"])
     CSRF_TRUSTED_ORIGINS = [f"https://*.{<APP>_BASE_DOMAIN}", f"https://{<APP>_BASE_DOMAIN}"]
     SESSION_COOKIE_DOMAIN = f".{<APP>_BASE_DOMAIN}"
     CSRF_COOKIE_DOMAIN = f".{<APP>_BASE_DOMAIN}"
     USE_X_FORWARDED_HOST = True
     SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
     ```
3. **Harmonize Helm Charts in `k3s_vm`:**
   - Add Traefik `wildcard-ingressroute.yaml` with `HostRegexp('{subdomain:[a-z0-9.-]+}.<app>.iyou.me')` to all satellites supporting geographic routing (`play`, `talk`, `wun`, `life`, `safe`, `stay`, `clar`).
4. **Implement On-Demand ACME or 1984.is DNS-01:**
   - Progress SEC-006 / DNS-01 milestone with 1984.is API to allow automated issuance of wildcard certificates or multi-domain certificates.
