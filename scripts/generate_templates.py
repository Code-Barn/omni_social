#!/usr/bin/env python3
"""Generate ecosystem header templates for an iyou_ app.

20-App Ecosystem Roster (protocol order):
    idp / wun / poly / name / hive / ride / dctech / safe / talk / clar / play / blog / help / draw / life / walk / stay / dev / spot / baba

Usage:
    python generate_templates.py <app_slug> <color> [--output-dir DIR]

Example:
    python generate_templates.py play amber --output-dir ~/CODE_BASE/iyou_play/templates/includes/
    python generate_templates.py clar emerald --output-dir ~/CODE_BASE/iyou_clar/apps/core/templates/core/includes/

Colors must be valid Tailwind CSS color names (e.g., amber, purple, emerald, rose, cyan, etc.)
"""

import argparse
import sys
from pathlib import Path

# 20-App Canonical Roster with palette colors matching DOC.md.
# Default classes include dark-mode variants for the Layer 0 contrast
# inversion (drawer is crisp white in dark mode).
ECOSYSTEM_APPS = [
    ("idp", "https://iyou.me", "text-slate-400 hover:text-white dark:text-slate-500 dark:hover:text-slate-800"),
    ("wun", "https://wun.iyou.me", "text-violet-400 hover:text-violet-300 dark:text-violet-700 dark:hover:text-violet-600"),
    ("poly", "https://poly.iyou.me", "text-purple-400 hover:text-purple-300 dark:text-purple-700 dark:hover:text-purple-600"),
    ("name", "https://name.iyou.me", "text-teal-400 hover:text-teal-300 dark:text-teal-700 dark:hover:text-teal-600"),
    ("hive", "https://hive.iyou.me", "text-orange-400 hover:text-orange-300 dark:text-orange-700 dark:hover:text-orange-600"),
    ("ride", "https://ride.iyou.me", "text-lime-400 hover:text-lime-300 dark:text-lime-700 dark:hover:text-lime-600"),
    ("dctech", "https://dctech.iyou.me", "text-indigo-400 hover:text-indigo-300 dark:text-indigo-700 dark:hover:text-indigo-600"),
    ("safe", "https://safe.iyou.me", "text-rose-400 hover:text-rose-300 dark:text-rose-700 dark:hover:text-rose-600"),
    ("talk", "https://talk.iyou.me", "text-cyan-400 hover:text-cyan-300 dark:text-cyan-700 dark:hover:text-cyan-600"),
    ("clar", "https://clar.iyou.me", "text-emerald-400 hover:text-emerald-300 dark:text-emerald-700 dark:hover:text-emerald-600"),
    ("play", "https://play.iyou.me", "text-amber-400 hover:text-amber-300 dark:text-amber-700 dark:hover:text-amber-600"),
    ("blog", "https://blog.iyou.me", "text-sky-400 hover:text-sky-300 dark:text-sky-700 dark:hover:text-sky-600"),
    ("help", "https://help.iyou.me", "text-red-400 hover:text-red-300 dark:text-red-700 dark:hover:text-red-600"),
    ("draw", "https://draw.iyou.me", "text-fuchsia-400 hover:text-fuchsia-300 dark:text-fuchsia-700 dark:hover:text-fuchsia-600"),
    ("life", "https://life.iyou.me", "text-sky-400 hover:text-sky-300 dark:text-sky-700 dark:hover:text-sky-600"),
    ("walk", "https://walk.iyou.me", "text-green-400 hover:text-green-300 dark:text-green-700 dark:hover:text-green-600"),
    ("stay", "https://stay.iyou.me", "text-yellow-400 hover:text-yellow-300 dark:text-yellow-700 dark:hover:text-yellow-600"),
    ("dev", "https://dev.iyou.me", "text-zinc-400 hover:text-zinc-300 dark:text-zinc-600 dark:hover:text-zinc-900"),
    ("spot", "https://spot.iyou.me", "text-pink-400 hover:text-pink-300 dark:text-pink-700 dark:hover:text-pink-600"),
    ("baba", "https://baba.iyou.me", "text-blue-400 hover:text-blue-300 dark:text-blue-700 dark:hover:text-blue-600"),
]

# Canonical Brand Descriptors for Layer 1 unauthenticated brand cluster pill
APP_DESCRIPTORS = {
    "idp": "IDENTITY PROVIDER",
    "wun": "SOCIAL HUB",
    "poly": "CONSENSUS ENGINE",
    "name": "GENEALOGY REGISTRY",
    "hive": "LEGAL VAULT",
    "ride": "TRANSIT AUCTION",
    "dctech": "CORPORATE SITE",
    "safe": "CRISIS TRIAGE",
    "talk": "PEER SUPPORT",
    "clar": "DIRECTORY LEDGER",
    "play": "ATHLETICS MASTER",
    "blog": "SOVEREIGN PUBLISHING",
    "help": "HELP & SUPPORT",
    "draw": "CANVAS",
    "life": "LEGACY ARCHIVE",
    "walk": "PEDESTRIAN MESH",
    "stay": "HOSPITALITY",
    "dev": "DEVELOPER PORTAL",
    "spot": "LOCAL DISCOVERY",
    "baba": "STICKER VAULT",
}

APP_COLORS = {
    "idp": "purple", "wun": "violet", "poly": "purple", "name": "teal",
    "hive": "orange", "ride": "lime", "dctech": "indigo", "safe": "rose",
    "talk": "cyan", "clar": "emerald", "play": "amber", "blog": "sky",
    "help": "red", "draw": "fuchsia", "life": "sky", "walk": "green",
    "stay": "yellow", "dev": "zinc", "spot": "pink", "baba": "blue"
}

# Canonical Satellite Missions for Layer 3 Footer (§8.4)
APP_MISSIONS = {
    "idp": "Root Identity Provider & Sovereign Authentication",
    "wun": "Social Hub & Sovereign Profile Space",
    "poly": "Stateless Consensus Engine & Governance Ledger",
    "name": "Kinship Graph & Lineage Provenance Ledger",
    "hive": "Communal Vaults & Legal Proofs",
    "ride": "Sovereign Transport & Auction Dispatch",
    "dctech": "Corporate Portal & Security Hardening",
    "safe": "Key Escrow & Emergency Recovery",
    "talk": "P2P Encrypted Comms & Peer Support",
    "clar": "Verification & Auditing Ledger",
    "play": "Athletics Master & Sovereign Events",
    "blog": "Censorship-Resistant Sovereign Publishing",
    "help": "Help, Documentation & User Guidance",
    "draw": "Visual Creation Studio",
    "life": "Memorial & Sovereign Legacy Archive",
    "walk": "Pedestrian Navigation & Sovereign Mesh",
    "stay": "Hospitality & Sovereign Spaces",
    "dev": "Mesh Operations & Developer Portal",
    "spot": "Local Geolocation & Community Discovery",
    "baba": "Sovereign Sticker Vault & Curation Foundry",
}

# Companion Mascots (§8.3)
APP_MASCOTS = {
    "poly": "Polly the Consensus Parrot",
    "hive": "Hiver the Legal Vault Keeper",
}

# Approved Typographic Brandmarks & Glyphs (§3.2, §3.6, §8.3)
APP_GLYPHS = {
    "baba": "🏷️",
}

# App Domain Badge Registry — rectangular monospace domain badges for Layer 1.
# slug -> {name, color, badge, mission, glyph}
APP_METADATA = {
    slug: {
        "name": slug,
        "color": color,
        "badge": APP_DESCRIPTORS.get(slug, slug.upper()),
        "mission": APP_MISSIONS.get(slug, f"Sovereign {slug.capitalize()} Node"),
        "glyph": APP_GLYPHS.get(slug, ""),
    }
    for slug, color in APP_COLORS.items()
}

# PRESERVE_LAYER_1_APPS is emptied: all apps receive canonical Layer 1 header
PRESERVE_LAYER_1_APPS: set[str] = set()

# Legacy tuple alias
ECOSYSTEM_LINKS = [(slug, url) for slug, url, _ in ECOSYSTEM_APPS]

ECOSYSTEM_BAR_TEMPLATE = '''\
{% load static %}
<!-- Layer 0: Sovereign Ecosystem Bar (High-Contrast Inversion) -->
<div id="sovereign-ecosystem-topbar"
     class="fixed top-0 left-0 right-0 z-[9999] transition-transform duration-300 ease-in-out -translate-y-[calc(100%-4px)] sm:hover:translate-y-0 bg-[#0B0F19]/95 text-slate-300 border-b border-violet-500/50 dark:bg-slate-100 dark:text-slate-900 dark:border-b-2 dark:border-violet-600 shadow-2xl">

  <div class="max-w-7xl mx-auto px-3 sm:px-6 py-2">
    <!-- Top Row: Ecosystem Title & Close Trigger -->
    <div class="flex items-center justify-between text-[11px] font-mono text-slate-400 dark:text-slate-600 pb-1 mb-1 border-b border-slate-800 dark:border-slate-300">
      <span class="text-violet-400 dark:text-violet-700 font-bold tracking-wider">SOVEREIGN MESH ECOSYSTEM</span>
      <button type="button"
              id="close-ecosystem-bar"
              class="text-xs text-slate-400 hover:text-white dark:text-slate-600 dark:hover:text-slate-900 px-2 py-0.5 rounded bg-slate-800/80 dark:bg-slate-200 dark:hover:bg-slate-300 transition"
              onclick="closeEcosystemBar(event)">
        ✕ Close
      </button>
    </div>

    <!-- 20-App Links Flow -->
    <div class="flex flex-wrap items-center gap-x-3 gap-y-1.5 text-xs font-mono py-1">
<!--ECOSYSTEM_LINKS-->
    </div>
  </div>

  <!-- Mobile Tap / Pull Handle (4px visible lip + centered accent pill) -->
  <div class="h-2 w-full bg-__COLOR__-600 dark:bg-__COLOR__-500 cursor-pointer flex justify-center items-center select-none" onclick="toggleEcosystemBar(event)">
    <div class="w-8 h-1 bg-__COLOR__-200 dark:bg-__COLOR__-900 rounded-full opacity-80"></div>
  </div>
</div>

<script>
  function openEcosystemBar() {
    const bar = document.getElementById('sovereign-ecosystem-topbar');
    if (!bar) return;
    bar.classList.remove('-translate-y-[calc(100%-4px)]');
    bar.classList.add('translate-y-0');
  }

  function closeEcosystemBar(e) {
    if (e) e.stopPropagation();
    const bar = document.getElementById('sovereign-ecosystem-topbar');
    if (!bar) return;
    bar.classList.remove('translate-y-0');
    bar.classList.add('-translate-y-[calc(100%-4px)]');
    if (document.activeElement) document.activeElement.blur();
  }

  function toggleEcosystemBar(e) {
    if (e) e.stopPropagation();
    const bar = document.getElementById('sovereign-ecosystem-topbar');
    if (!bar) return;
    if (bar.classList.contains('translate-y-0')) {
      closeEcosystemBar(e);
    } else {
      openEcosystemBar();
    }
  }

  (function initEcosystemScopePreservation() {
    try {
      const host = window.location.hostname.toLowerCase();
      const match = host.match(/^([a-z0-9-]+(?:\\.[a-z0-9-]+)*)\\.(?:[a-z0-9_-]+)\\.iyou\\.me$/);
      if (!match) return;
      const scope = match[1];
      const reserved = ['api', 'admin', 'ws', 'relay', 'localhost', '127.0.0.1', 'auth', 'media', 'static', 'blossom'];
      if (reserved.includes(scope)) return;

      const applyScopeToAnchors = () => {
        const bar = document.getElementById('sovereign-ecosystem-topbar');
        if (!bar) return;
        const anchors = bar.querySelectorAll('a[data-app-slug]');
        anchors.forEach(a => {
          const targetSlug = a.getAttribute('data-app-slug');
          if (!targetSlug || targetSlug === 'idp' || targetSlug === 'dev') return;
          a.href = 'https://' + scope + '.' + targetSlug + '.iyou.me/';
        });
      };

      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', applyScopeToAnchors);
      } else {
        applyScopeToAnchors();
      }
    } catch (e) {}
  })();
</script>
'''

TAILWIND_SAFE_INIT_TEMPLATE = '''\
<!-- Tailwind Safe Initialization - Prevents "Can't find variable: tailwind" errors -->
<script>
// Prevent script execution crashes if runtime tailwind variables are unresolved
if (typeof tailwind !== 'undefined') {
    tailwind.config = { 
        theme: { 
            extend: { 
                colors: { 
                    // App accent color for dynamic theming
                    'accent': 'var(--color-accent)'
                } 
            } 
        } 
    };
}
</script>
<style>
    :root {
        --color-accent: #__COLOR_HEX__;
    }
</style>
'''

PERSONA_ENCLAVE_PARTIAL = '''\
{% load static %}
<!-- Persona Enclave Quick-Switcher Partial -->
<div class="relative inline-block text-left font-mono" id="persona-switcher-container">
  <button
    type="button"
    id="persona-switcher-btn"
    class="flex items-center gap-2 px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/80 hover:bg-slate-100 dark:hover:bg-slate-800 transition text-xs font-mono focus:outline-none"
    aria-expanded="false"
    aria-haspopup="true"
    onclick="togglePersonaDropdown()"
  >
    <img
      src="{% firstof user_avatar_url '' %}"
      alt=""
      class="mesh-user-avatar w-4 h-4 rounded-full object-cover shrink-0 {% if not user_avatar_url %}hidden{% endif %}"
      onerror="this.classList.add('hidden')"
      onload="this.classList.remove('hidden')"
    />
    <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse inline-block" id="active-persona-dot" title="Sovereign Key Active"></span>
    <span id="active-persona-display-name" class="mesh-user-handle truncate max-w-[68px] xs:max-w-[90px] sm:max-w-[140px] font-mono text-xs font-medium text-slate-700 dark:text-slate-200">
      {{ user_display_label|default:user.username|truncatechars:18 }}
    </span>
    <span class="text-[10px] px-1 py-0.5 rounded font-bold transition-colors duration-150 {% if active_persona_level == 1 or not active_persona_level %}bg-violet-100 dark:bg-violet-950/80 text-violet-700 dark:text-violet-300{% else %}bg-amber-100 dark:bg-amber-950/80 text-amber-700 dark:text-amber-300{% endif %}" id="active-persona-level">
      L{{ active_persona_level|default:1 }}
    </span>
    <svg class="w-3.5 h-3.5 text-slate-400 transition-transform duration-200" id="persona-chevron" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
    </svg>
  </button>

  <!-- Flyout Menu -->
  <div
    id="persona-switcher-dropdown"
    class="hidden absolute right-0 mt-2 w-72 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-2xl z-50 overflow-hidden"
  >
    <!-- Public Profile Direct Action -->
    <div class="px-2 py-1.5 border-b border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50">
      <a href="https://wun.iyou.me/{{ user_display_label|default:user.username }}" target="_blank" class="flex items-center justify-between text-xs text-slate-700 dark:text-slate-200 hover:text-violet-500 dark:hover:text-violet-400 p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800/60 transition font-mono">
        <span class="flex items-center gap-1.5">👤 <span>View Public Profile</span></span>
        <span class="text-[10px] text-slate-400">↗</span>
      </a>
    </div>

    <div class="px-2 py-1.5 text-[10px] uppercase font-bold text-slate-400 tracking-wider flex items-center justify-between border-b border-slate-100 dark:border-slate-800/60">
      <span>Active Enclave Personas</span>
      <span id="persona-bridge-status" class="text-emerald-500 font-normal">Bridge Connected</span>
    </div>

    <!-- Persona List Target Container -->
    <div class="py-1 space-y-1" id="persona-list-container">
      <div class="px-2 py-2 text-slate-400 text-center text-[11px] animate-pulse">
        Querying local vault personas...
      </div>
    </div>

    <!-- Enclave Shortcut Footer -->
    <div class="pt-1.5 pb-1 px-2.5 flex items-center justify-between text-[11px] text-slate-400 border-t border-slate-100 dark:border-slate-800/60">
      <span class="truncate">Manage in iyou_home</span>
      <span class="text-violet-500">🔒 Enclave</span>
    </div>
  </div>
</div>

<script>
  function togglePersonaDropdown() {
    var dropdown = document.getElementById('persona-switcher-dropdown');
    var btn = document.getElementById('persona-switcher-btn');
    if (!dropdown) return;
    var isHidden = dropdown.classList.contains('hidden');
    if (isHidden) {
      dropdown.classList.remove('hidden');
      if (btn) btn.setAttribute('aria-expanded', 'true');
      if (window.bridgeClient && typeof window.bridgeClient.queryVaultPersonas === 'function') {
        window.bridgeClient.queryVaultPersonas();
      }
    } else {
      dropdown.classList.add('hidden');
      if (btn) btn.setAttribute('aria-expanded', 'false');
    }
  }
  window.togglePersonaDropdown = togglePersonaDropdown;

  document.addEventListener('click', function (e) {
    var container = document.getElementById('persona-switcher-container');
    var dropdown = document.getElementById('persona-switcher-dropdown');
    var btn = document.getElementById('persona-switcher-btn');
    if (dropdown && container && !container.contains(e.target)) {
      dropdown.classList.add('hidden');
      if (btn) btn.setAttribute('aria-expanded', 'false');
    }
  });

  if (!window.__meshProfileSyncBound) {
    window.__meshProfileSyncBound = true;
    window.addEventListener("meshProfileSync", function(e) {
      var p = e.detail;
      if (!p) return;
      var h = document.querySelectorAll(".mesh-user-handle");
      h.forEach(function(el) {
        if (p.handle) {
          el.textContent = "@" + String(p.handle).replace(/^@/, "");
        }
      });
      var a = document.querySelectorAll(".mesh-user-avatar");
      a.forEach(function(el) {
        if (p.avatar_url) {
          el.src = p.avatar_url;
          el.classList.remove("hidden");
        }
      });
    });
  }
</script>
'''

FOOTER_TEMPLATE = '''\
{% load static %}
<!-- Layer 3: Canonical Mascot Footer ("The Polly Pattern" §8) -->
<footer class="mt-auto border-t border-slate-200 dark:border-gray-800/80 bg-white/50 dark:bg-[#0B0F19]/50 backdrop-blur-sm py-10 transition-colors duration-200">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col items-center justify-center text-center">

    <!-- Prominent Mascot Presentation -->
__MASCOT_BLOCK__

    <!-- Brand & Mission Statement -->
    <div class="space-y-1 max-w-md">
      <div class="flex items-center justify-center gap-1.5 font-bold tracking-tight">
        <span class="text-slate-400 dark:text-slate-500">iyou</span><span class="text-__COLOR__-600 dark:text-__COLOR__-400 font-bold tracking-tight">___SLUG__</span>
        <span class="text-xs font-mono font-normal px-2 py-0.5 rounded-full bg-__COLOR__-100 text-__COLOR__-700 border border-__COLOR__-200 dark:bg-__COLOR__-950/60 dark:text-__COLOR__-300 dark:border-__COLOR__-800/60 ml-1">
          v1.0
        </span>
      </div>
      <p class="text-xs font-mono text-slate-500 dark:text-slate-400">
        __MISSION__
      </p>
    </div>

    <!-- Protocol & Network Metadata -->
    <div class="mt-6 max-w-xl mx-auto flex flex-wrap items-center justify-center gap-x-4 gap-y-1 text-[11px] font-mono text-slate-400 dark:text-slate-500">
      <span>Relay: <span class="text-slate-600 dark:text-slate-400 font-semibold">ws://127.0.0.1:9003</span></span>
      <span>•</span>
      <span>Enclave: <span class="text-slate-600 dark:text-slate-400 font-semibold">127.0.0.1:9001</span></span>
      <span>•</span>
      <span>License: <span class="text-slate-600 dark:text-slate-400 font-semibold">AGPL-3.0</span></span>
      <span>•</span>
      <span>Blossom: <span class="text-slate-600 dark:text-slate-400 font-semibold">cdn.iyou.me</span></span>
    </div>

  </div>
</footer>
'''

STANDARD_HEADER = '''\
{% load static %}
<script>
  window.CURRENT_SESSION_DID = "{{ current_session_did|default:user.username|escapejs }}";
  if (!window.__meshProfileSyncBound) {
    window.__meshProfileSyncBound = true;
    window.addEventListener("meshProfileSync", function(e) {
      var p = e.detail;
      if (!p) return;
      var h = document.querySelectorAll(".mesh-user-handle");
      h.forEach(function(el) {
        if (p.handle) {
          el.textContent = "@" + String(p.handle).replace(/^@/, "");
        }
      });
      var a = document.querySelectorAll(".mesh-user-avatar");
      a.forEach(function(el) {
        if (p.avatar_url) {
          el.src = p.avatar_url;
          el.classList.remove("hidden");
        }
      });
    });
  }
</script>
<header class="relative z-30 border-b backdrop-blur-sm transition-colors duration-200 bg-white/90 border-slate-200 text-slate-900 dark:bg-[#0B0F19]/90 dark:border-gray-800 dark:text-gray-100">
  <div class="w-full max-w-7xl mx-auto px-2 sm:px-4 h-16 flex items-center justify-between">

    <!-- Left: Brand Lockup & Sibling Domain Badge / Geographic Scope Capsule -->
    <div class="flex items-center gap-2 sm:gap-3 min-w-0">
      <a href="/" class="flex items-center gap-2 text-2xl font-bold tracking-tight hover:opacity-90 transition-opacity shrink-0 group focus:outline-none" title="iyou___SLUG__">
__BRAND_LOGO__
        <span class="flex items-center"><span class="text-slate-400 dark:text-slate-500 font-medium">iyou</span><span class="text-__COLOR__-600 dark:text-__COLOR__-400 font-extrabold">___SLUG__</span></span>
      </a>

      {% if user.is_authenticated or request.user.is_authenticated %}
        <!-- Geo-Scope Capsule (Authenticated Session) -->
        <div class="relative inline-block text-left shrink-0" id="geo-scope-container">
          <button type="button"
                  id="geo-scope-trigger-btn"
                  class="flex items-center gap-1 sm:gap-1.5 px-1.5 sm:px-2.5 py-0.5 sm:py-1 rounded-full text-xs font-mono border border-__COLOR__-300 dark:border-__COLOR__-800/60 bg-__COLOR__-50/70 dark:bg-__COLOR__-950/30 text-__COLOR__-700 dark:text-__COLOR__-300 hover:bg-__COLOR__-100 dark:hover:bg-__COLOR__-900/40 transition select-none focus:outline-none"
                  aria-expanded="false"
                  aria-haspopup="dialog"
                  onclick="toggleGeoScopeModal(event)">
            <span class="w-1.5 h-1.5 rounded-full bg-__COLOR__-500 animate-pulse shrink-0"></span>
            <span id="geo-scope-display-label" class="hidden sm:inline font-bold uppercase tracking-wider text-[10px]">
              {% if request.geographic_scope %}{{ request.geographic_scope|upper }}{% else %}GLOBAL MESH{% endif %}
            </span>
            <svg class="w-3 h-3 text-__COLOR__-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/>
            </svg>
          </button>
        </div>
      {% else %}
        <!-- Brandmark Descriptor Pill (Unauthenticated Session) -->
        <div id="brand-descriptor-pill"
             class="hidden sm:inline-flex items-center px-2 py-0.5 rounded-full border border-slate-200 dark:border-slate-800 bg-slate-100/80 dark:bg-slate-800/80 text-[10px] font-mono font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400 shrink-0 select-none">
          __APP_DESCRIPTOR__
        </div>
      {% endif %}
    </div>

    <!-- Right: Identity & Utility Controls -->
    <div class="flex items-center gap-1 sm:gap-2">
      {% if user.is_authenticated or request.user.is_authenticated %}
        <!-- Notification Bell -->
        <button id="notification-bell-btn" type="button" class="relative p-1.5 text-slate-500 dark:text-slate-400 hover:text-__COLOR__-600 dark:hover:text-__COLOR__-400 transition rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800/60 focus:outline-none shrink-0" onclick="typeof toggleNotificationDrawer === 'function' && toggleNotificationDrawer()" title="Activity Notifications">
          <span class="text-sm">🔔</span>
          <span id="notification-unread-dot" class="hidden absolute top-1 right-1 w-2 h-2 bg-__COLOR__-500 rounded-full animate-pulse"></span>
        </button>

        <!-- Persona Enclave Partial -->
        {% include "includes/_persona_enclave.html" %}

        <!-- Direct Actions -->
        {% url 'dashboard' as local_dashboard_url %}
        <a href="{% if local_dashboard_url %}{{ local_dashboard_url }}{% else %}https://wun.iyou.me/dashboard{% endif %}" class="hidden md:inline-flex text-xs text-slate-500 dark:text-slate-400 hover:text-__COLOR__-600 dark:hover:text-__COLOR__-400 transition font-mono" title="Edit Profile & Settings">
          [ ⚙️ Edit ]
        </a>
        <a href="{% url 'oidc_logout' %}" class="hidden md:inline-flex text-xs font-mono text-slate-500 dark:text-slate-400 hover:text-rose-600 dark:hover:text-rose-400 transition ml-1">
          Sign Out
        </a>
      {% else %}
        <!-- Logged-Out Block: Live Poly Structure -->
        <div class="flex items-center gap-1.5 sm:gap-2 text-xs shrink-0">
          <div class="flex items-center gap-1.5 sm:gap-2 px-2 sm:px-3 py-1 sm:py-1.5 rounded-full border border-amber-500/20 bg-amber-50/50 dark:bg-amber-950/20 text-amber-800 dark:text-amber-300 shrink-0">
            <span class="w-2 h-2 sm:w-2.5 sm:h-2.5 rounded-full bg-amber-500 shrink-0"></span>
            <span class="hidden sm:inline italic text-xs text-slate-600 dark:text-slate-400">Sovereign Key Required</span>
          </div>
          <a href="{% url 'oidc_authentication_init' %}" class="px-2.5 sm:px-3 py-1 sm:py-1.5 rounded-lg bg-__COLOR__-600 hover:bg-__COLOR__-700 text-white font-medium text-xs shadow-sm transition-all flex items-center gap-1 sm:gap-1.5 shrink-0">
            <svg class="w-3.5 h-3.5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z"/>
            </svg>
            <span>Authenticate</span>
          </a>
        </div>
      {% endif %}

      <!-- Persistent L2 Toggle (__L2_LABEL__ Restore) -->
      {% if SHOW_L2_TOGGLE %}
      <button id="l2-toggle-header-btn" type="button"
              onclick="toggleL2Header()"
              title="Toggle __L2_LABEL__ (L2)"
              aria-label="Toggle __L2_LABEL__"
              class="flex items-center justify-center p-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/80 hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-500 dark:text-slate-400 transition text-xs shrink-0">
        <svg class="w-4 h-4 stroke-current stroke-2" fill="none" viewBox="0 0 24 24">
          <path d="M4 6h16M4 12h16M4 18h7"/>
        </svg>
      </button>
      {% endif %}

      <!-- Grey Outline Theme Switcher (Strictly Neutral Slate) -->
      <button id="theme-toggle" type="button" class="p-2 rounded-lg text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/80 transition-colors focus:outline-none shrink-0" aria-label="Toggle theme">
        <svg id="icon-sun" class="w-4 h-4 block dark:hidden" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"/>
        </svg>
        <svg id="icon-moon" class="w-4 h-4 hidden dark:block" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/>
        </svg>
      </button>
    </div>

  </div>

  <!-- Geographic Scope Popover Ladder Modal -->
  <div id="geo-scope-modal"
       class="hidden fixed inset-0 z-[9998] flex items-start justify-center pt-20 px-4 bg-slate-950/40 backdrop-blur-xs font-mono text-xs">
    <div class="geo-scope-card w-full max-w-md rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-2xl overflow-hidden text-slate-800 dark:text-slate-100">
      
      <!-- Modal Header -->
      <div class="px-4 py-3 border-b border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-950/80 flex items-center justify-between">
        <div class="flex items-center gap-2">
          <span class="text-base">📍</span>
          <span class="font-bold tracking-wider uppercase text-slate-800 dark:text-slate-100">Geographic Scope</span>
        </div>
        <button type="button"
                id="close-geo-scope-modal"
                class="text-xs text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 px-2 py-0.5 rounded transition"
                onclick="toggleGeoScopeModal(event)">
          ✕
        </button>
      </div>

      <!-- Scope Search Input -->
      <div class="p-3 border-b border-slate-100 dark:border-slate-800/60 bg-white dark:bg-slate-900">
        <form onsubmit="event.preventDefault(); applyCustomGeoScope(document.getElementById('geo-scope-search-input').value);" class="flex gap-2">
          <input type="text"
                 id="geo-scope-search-input"
                 placeholder="Enter scope (e.g. dkc.il.us, austin.tx.us)..."
                 class="flex-1 px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 placeholder-slate-400 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-__COLOR__-500" />
          <button type="submit"
                  class="px-3 py-1.5 rounded-lg bg-__COLOR__-600 hover:bg-__COLOR__-700 text-white font-medium text-xs transition">
            Go
          </button>
        </form>
      </div>

      <!-- Hierarchical Ladder Container -->
      <div class="p-3 border-b border-slate-100 dark:border-slate-800/60 max-h-56 overflow-y-auto" id="geo-scope-ladder-container">
        <!-- Injected via renderGeoLadder() -->
      </div>

      <!-- Recent Visited Scopes Container -->
      <div class="p-3 bg-slate-50/50 dark:bg-slate-950/50" id="geo-scope-recent-container">
        <!-- Injected via renderRecentScopes() -->
      </div>

    </div>
  </div>

  <script>
    function toggleGeoScopeModal(e) {
      if (e) {
        e.preventDefault();
        e.stopPropagation();
      }
      const modal = document.getElementById('geo-scope-modal');
      if (!modal) return;
      const isHidden = modal.classList.contains('hidden');
      if (isHidden) {
        modal.classList.remove('hidden');
        renderGeoLadder();
        renderRecentScopes();
        const btn = document.getElementById('geo-scope-trigger-btn');
        if (btn) btn.setAttribute('aria-expanded', 'true');
        const input = document.getElementById('geo-scope-search-input');
        if (input) {
          setTimeout(() => input.focus(), 50);
        }
      } else {
        modal.classList.add('hidden');
        const btn = document.getElementById('geo-scope-trigger-btn');
        if (btn) btn.setAttribute('aria-expanded', 'false');
      }
    }

    function renderGeoLadder() {
      const container = document.getElementById('geo-scope-ladder-container');
      if (!container) return;
      const host = window.location.hostname.toLowerCase();
      const match = host.match(/^([a-z0-9-]+(?:\\.[a-z0-9-]+)*)\\.(?:[a-z0-9_-]+)\\.iyou\\.me$/);
      let activeScope = match ? match[1] : '';
      const reserved = ['api', 'admin', 'ws', 'relay', 'localhost', '127.0.0.1', 'auth', 'media', 'static', 'blossom'];
      if (reserved.includes(activeScope)) activeScope = '';

      const currentPath = window.location.pathname + window.location.search;
      let html = '<div class="text-[10px] uppercase font-bold text-slate-400 tracking-wider mb-2">Jurisdiction Hierarchy (Ladder)</div>';
      html += '<div class="space-y-1.5">';

      // Global Mesh Rung
      const isGlobalActive = !activeScope;
      const globalUrl = 'https://__SLUG__.iyou.me' + currentPath;
      html += `<div class="flex items-center justify-between p-2 rounded-lg transition ${
        isGlobalActive
          ? 'bg-__COLOR__-50 dark:bg-__COLOR__-950/40 border border-__COLOR__-300 dark:border-__COLOR__-800/60 text-__COLOR__-500 font-bold'
          : 'bg-slate-50/80 dark:bg-slate-800/50 hover:bg-slate-100 dark:hover:bg-slate-800 border border-slate-200/60 dark:border-slate-800 text-slate-700 dark:text-slate-300'
      }">
        <div class="flex items-center gap-2">
          <span>🌐</span>
          <span class="font-mono text-xs">GLOBAL MESH</span>
        </div>
        ${isGlobalActive
          ? '<span class="text-[10px] px-1.5 py-0.5 rounded bg-__COLOR__-200/60 dark:bg-__COLOR__-900/60 font-semibold">ACTIVE</span>'
          : `<a href="${globalUrl}" class="text-[11px] text-__COLOR__-600 dark:text-__COLOR__-400 hover:underline">Switch ↗</a>`
        }
      </div>`;

      if (activeScope) {
        const tokens = activeScope.split('.');
        // Render from country (tokens[tokens.length - 1]) down to active leaf scope
        for (let i = tokens.length - 1; i >= 0; i--) {
          const rungTokens = tokens.slice(i);
          const rungScope = rungTokens.join('.');
          const isRungActive = (i === 0);
          const rungUrl = 'https://' + rungScope + '.__SLUG__.iyou.me' + currentPath;
          const icon = isRungActive ? '📍' : '🏛️';

          html += `<div class="flex items-center justify-between p-2 rounded-lg transition ${
            isRungActive
              ? 'bg-__COLOR__-50 dark:bg-__COLOR__-950/40 border border-__COLOR__-300 dark:border-__COLOR__-800/60 text-__COLOR__-500 font-bold'
              : 'bg-slate-50/80 dark:bg-slate-800/50 hover:bg-slate-100 dark:hover:bg-slate-800 border border-slate-200/60 dark:border-slate-800 text-slate-700 dark:text-slate-300'
          }">
            <div class="flex items-center gap-2">
              <span>${icon}</span>
              <span class="font-mono text-xs uppercase">${rungScope}</span>
            </div>
            ${isRungActive
              ? '<span class="text-[10px] px-1.5 py-0.5 rounded bg-__COLOR__-200/60 dark:bg-__COLOR__-900/60 font-semibold">ACTIVE</span>'
              : `<a href="${rungUrl}" class="text-[11px] text-__COLOR__-600 dark:text-__COLOR__-400 hover:underline">Switch ↗</a>`
            }
          </div>`;
        }
      }

      html += '</div>';
      container.innerHTML = html;
    }

    function applyCustomGeoScope(scopeSlug) {
      if (!scopeSlug) return;
      let cleaned = scopeSlug.trim().toLowerCase().replace(/^https?:\\/\\//, '');
      cleaned = cleaned.replace(/[^a-z0-9.-]/g, '').replace(/^\\.+|\\.+$/g, '');
      if (!cleaned) return;

      try {
        const raw = localStorage.getItem('iyou_recent_scopes');
        let recent = raw ? JSON.parse(raw) : [];
        if (!Array.isArray(recent)) recent = [];
        recent = recent.filter(s => s !== cleaned && s !== 'global');
        recent.unshift(cleaned);
        if (recent.length > 5) recent = recent.slice(0, 5);
        localStorage.setItem('iyou_recent_scopes', JSON.stringify(recent));
      } catch (e) {}

      const currentPath = window.location.pathname + window.location.search;
      if (cleaned === 'global') {
        window.location.href = 'https://__SLUG__.iyou.me' + currentPath;
      } else {
        window.location.href = 'https://' + cleaned + '.__SLUG__.iyou.me' + currentPath;
      }
    }

    function renderRecentScopes() {
      const container = document.getElementById('geo-scope-recent-container');
      if (!container) return;
      let recent = [];
      try {
        const raw = localStorage.getItem('iyou_recent_scopes');
        if (raw) recent = JSON.parse(raw);
      } catch (e) {}
      if (!Array.isArray(recent) || recent.length === 0) {
        container.innerHTML = '<div class="text-[11px] text-slate-400 dark:text-slate-500 py-1 italic">No recent jurisdictions</div>';
        return;
      }
      let html = '<div class="text-[10px] uppercase font-bold text-slate-400 tracking-wider mb-1.5">Recent Scopes</div>';
      html += '<div class="flex flex-wrap gap-1.5">';
      recent.forEach(scope => {
        html += `<button type="button" class="px-2 py-1 rounded bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 font-mono text-[11px] transition flex items-center gap-1" onclick="applyCustomGeoScope('${scope}')"><span>📍</span><span>${scope.toUpperCase()}</span></button>`;
      });
      html += '</div>';
      container.innerHTML = html;
    }

    window.toggleGeoScopeModal = toggleGeoScopeModal;
    window.renderGeoLadder = renderGeoLadder;
    window.applyCustomGeoScope = applyCustomGeoScope;

    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape' || e.key === 'Esc') {
        const modal = document.getElementById('geo-scope-modal');
        if (modal && !modal.classList.contains('hidden')) {
          toggleGeoScopeModal();
        }
      }
    });

    document.addEventListener('click', function(e) {
      const modal = document.getElementById('geo-scope-modal');
      const trigger = document.getElementById('geo-scope-trigger-btn');
      if (!modal || modal.classList.contains('hidden')) return;
      const card = modal.querySelector('.geo-scope-card');
      if (card && !card.contains(e.target) && (!trigger || !trigger.contains(e.target))) {
        toggleGeoScopeModal();
      }
    });
  </script>
</header>
'''

# Tailwind colors that work well for this purpose
VALID_COLORS = [
    "amber", "purple", "emerald", "rose", "cyan", "teal",
    "indigo", "blue", "pink", "orange", "lime", "sky",
    "violet", "fuchsia", "red", "green", "yellow", "zinc",
]

# Tailwind color to hex mapping for CSS variables
COLOR_HEX_MAP = {
    "amber": "#F59E0B",
    "purple": "#A855F7",
    "emerald": "#10B981",
    "rose": "#F43F5E",
    "cyan": "#06B6D4",
    "teal": "#14B8A6",
    "indigo": "#6366F1",
    "blue": "#2563eb",
    "pink": "#EC4899",
    "orange": "#F97316",
    "lime": "#84CC16",
    "sky": "#0EA5E9",
    "violet": "#8B5CF6",
    "fuchsia": "#D946EF",
    "red": "#EF4444",
    "green": "#22C55E",
    "yellow": "#EAB308",
    "zinc": "#71717A",
}


def generate_ecosystem_bar(slug: str, color: str) -> str:
    """Generate Layer 0 Sovereign Ecosystem Bar partial matching Section 2.4."""
    link_items = []
    for link_slug, href, default_classes in ECOSYSTEM_APPS:
        if link_slug == slug:
            link_html = (
                f'<a href="{href}" data-app-slug="{link_slug}" '
                f'class="text-{color}-400 hover:text-{color}-300 dark:text-{color}-700 dark:hover:text-{color}-600 font-bold underline">{link_slug}</a>'
            )
        else:
            link_html = f'<a href="{href}" data-app-slug="{link_slug}" class="{default_classes}">{link_slug}</a>'
        link_items.append(f"          {link_html}")
    eco_links_block = (
        '\n          <span class="text-slate-700 dark:text-slate-400">/</span>\n'
    ).join(link_items)

    return (
        ECOSYSTEM_BAR_TEMPLATE
        .replace("__COLOR__", color)
        .replace("<!--ECOSYSTEM_LINKS-->", eco_links_block)
    )


def generate_standard_header(slug: str, color: str, descriptor: str = "") -> str:
    """Generate Layer 1 Standard Header partial matching Section 3.1 & 3.2."""
    if not descriptor:
        descriptor = APP_DESCRIPTORS.get(slug, APP_METADATA.get(slug, {}).get("badge", slug.upper()))

    if slug in APP_GLYPHS:
        glyph = APP_GLYPHS[slug]
        logo_markup = f'''        <div class="w-11 h-11 sm:w-12 sm:h-12 rounded-xl bg-{color}-500/10 dark:bg-{color}-500/20 border border-{color}-500/30 dark:border-{color}-500/50 flex items-center justify-center text-{color}-600 dark:text-{color}-400 font-extrabold text-xl sm:text-2xl shadow-sm shrink-0 group-hover:scale-105 transition-transform duration-150 select-none">
          <span>{glyph}</span>
        </div>'''
    else:
        logo_markup = f"""        <img
          src="{{% static 'img/logo_square_sm.png' %}}"
          onerror="this.onerror=null;this.src='{{% static 'img/logo_square.png' %}}';"
          alt="{slug}"
          class="w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150"
        />"""

    l2_label = "Circles & App Toolbar" if slug == "wun" else "App Ribbon"

    return (
        STANDARD_HEADER
        .replace("__COLOR__", color)
        .replace("___SLUG__", f"_{slug}")
        .replace("__SLUG__", slug)
        .replace("___APP_PREFIX__", f"_{slug}")
        .replace("__BADGE__", descriptor)
        .replace("__APP_DESCRIPTOR__", descriptor)
        .replace("__L2_LABEL__", l2_label)
        .replace("__BRAND_LOGO__\n", f"{logo_markup}\n")
    )


def generate_footer(slug: str, color: str, descriptor: str = "", mission: str = "") -> str:
    """Generate Layer 3 Canonical Mascot Footer partial (The Polly Pattern §8)."""
    if not descriptor:
        descriptor = APP_DESCRIPTORS.get(slug, APP_METADATA.get(slug, {}).get("badge", slug.upper()))
    if not mission:
        mission = APP_MISSIONS.get(slug, APP_METADATA.get(slug, {}).get("mission", f"Sovereign {slug.capitalize()} Node"))

    if slug in APP_MASCOTS:
        mascot_alt = APP_MASCOTS[slug]
        mascot_block = f'''    <div class="relative group mb-4">
      <!-- Light Mode Mascot -->
      <img 
        src="{{% static 'img/{slug}_mascot_light.png' %}}" 
        alt="{mascot_alt}" 
        class="h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-md border border-slate-200 dark:border-transparent block dark:hidden group-hover:scale-105 transition-transform duration-200" 
      />
      <!-- Dark Mode Mascot -->
      <img 
        src="{{% static 'img/{slug}_mascot_dark.png' %}}" 
        alt="{mascot_alt}" 
        class="h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-lg border border-transparent dark:border-gray-800 hidden dark:block group-hover:scale-105 transition-transform duration-200" 
      />
    </div>'''
    elif slug in APP_GLYPHS:
        glyph = APP_GLYPHS[slug]
        mascot_block = f'''    <div class="relative group mb-4">
      <div class="h-20 w-20 sm:h-24 sm:w-24 rounded-2xl bg-{color}-500/10 dark:bg-{color}-500/20 border border-{color}-500/20 dark:border-{color}-500/40 flex items-center justify-center text-3xl sm:text-4xl shadow-md group-hover:scale-105 transition-transform duration-200 select-none">
        <span>{glyph}</span>
      </div>
    </div>'''
    else:
        mascot_block = f"""    <div class="relative group mb-4">
      <img 
        src="{{% static 'img/logo_square.png' %}}" 
        alt="{slug}" 
        class="h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-md border border-slate-200 dark:border-gray-800 group-hover:scale-105 transition-transform duration-200 select-none"
        onerror="this.onerror=null;this.src='{{% static 'img/logo_square_sm.png' %}}';"
      />
    </div>"""

    return (
        FOOTER_TEMPLATE
        .replace("__COLOR__", color)
        .replace("___SLUG__", f"_{slug}")
        .replace("__SLUG__", slug)
        .replace("__MISSION__", mission)
        .replace("__MASCOT_BLOCK__\n", f"{mascot_block}\n")
    )


def generate(
    slug: str,
    color: str,
    output_dir: Path,
    skip_header: bool = False,
    badge: str | None = None,
    mission: str | None = None,
    dry_run: bool = False,
) -> None:
    if color not in VALID_COLORS:
        print(f"Warning: '{color}' is not a standard Tailwind color. Proceeding anyway.", file=sys.stderr)

    if not dry_run:
        output_dir.mkdir(parents=True, exist_ok=True)

    if badge is None:
        badge = APP_DESCRIPTORS.get(slug, APP_METADATA.get(slug, {}).get("badge", slug.upper()))
    if mission is None:
        mission = APP_MISSIONS.get(slug, APP_METADATA.get(slug, {}).get("mission", f"Sovereign {slug.capitalize()} Node"))

    # Layer 0: Sovereign Ecosystem Bar
    eco_path = output_dir / "_ecosystem_bar.html"
    eco_content = generate_ecosystem_bar(slug, color)
    if dry_run:
        print(f"[dry-run] Would write {eco_path}")
    else:
        eco_path.write_text(eco_content)
        print(f"Wrote {eco_path}")

    # Modular Persona Enclave Partial
    enclave_path = output_dir / "_persona_enclave.html"
    if dry_run:
        print(f"[dry-run] Would write {enclave_path}")
    else:
        enclave_path.write_text(PERSONA_ENCLAVE_PARTIAL)
        print(f"Wrote {enclave_path}")

    # Layer 1: Standard Header (skipped if preserving custom layout)
    if not skip_header:
        header_path = output_dir / "_standard_header.html"
        header_content = generate_standard_header(slug, color, badge)
        if dry_run:
            print(f"[dry-run] Would write {header_path} (badge: {badge!r})")
        else:
            header_path.write_text(header_content)
            print(f"Wrote {header_path} (badge: {badge!r})")
    else:
        print(f"  ↳ SKIPPED _standard_header.html for '{slug}' (Preserving Custom Layout)")

    # Layer 3: Canonical Mascot Footer ("The Polly Pattern" §8)
    footer_path = output_dir / "_footer.html"
    footer_content = generate_footer(slug, color, badge, mission)
    if dry_run:
        print(f"[dry-run] Would write {footer_path}")
    else:
        footer_path.write_text(footer_content)
        print(f"Wrote {footer_path}")

    # Generate safe Tailwind initialization script
    color_hex = COLOR_HEX_MAP.get(color, "#6366f1")
    init_path = output_dir / "_tailwind_safe_init.html"
    init_content = TAILWIND_SAFE_INIT_TEMPLATE.replace("#__COLOR_HEX__", color_hex)
    if dry_run:
        print(f"[dry-run] Would write {init_path}")
    else:
        init_path.write_text(init_content)
        print(f"Wrote {init_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ecosystem header templates for an iyou_ app")
    parser.add_argument("slug", nargs="?", default="wun", help="App slug (default: wun). Roster: idp, wun, poly, name, hive, ride, dctech, safe, talk, clar, play, blog, help, draw, life, walk, stay, dev, spot, baba")
    parser.add_argument("color", nargs="?", default=None, help=f"Tailwind color name (default: auto from slug). Options: {', '.join(VALID_COLORS)}")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Output directory (default: templates/includes/)",
    )
    parser.add_argument(
        "--skip-header",
        action="store_true",
        help="Skip generating _standard_header.html (preserve custom layout)",
    )
    parser.add_argument(
        "--badge",
        default=None,
        help="Domain badge label (e.g., 'SOCIAL HUB'). Defaults to APP_METADATA lookup.",
    )
    parser.add_argument(
        "--mission",
        default=None,
        help="Application mission statement for footer. Defaults to APP_MISSIONS lookup.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate template generation without writing to disk",
    )
    args = parser.parse_args()

    slug = args.slug
    color = args.color or APP_COLORS.get(slug, "violet")
    output_dir = args.output_dir or Path("templates/includes")
    generate(
        slug,
        color,
        output_dir,
        skip_header=args.skip_header,
        badge=args.badge,
        mission=args.mission,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
