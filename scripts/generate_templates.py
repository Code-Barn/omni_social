#!/usr/bin/env python3
"""Generate ecosystem header templates for an iyou_ app.

19-App Ecosystem Roster (protocol order):
    idp / wun / poly / name / hive / ride / dctech / safe / talk / clar / play / blog / help / draw / life / walk / stay / dev / spot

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

# 19-App Canonical Roster with palette colors matching DOC.md.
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
]

# App Domain Badge Registry — rectangular monospace domain badges for Layer 1.
# slug -> {name, color, badge}
APP_METADATA = {
    "idp": {"name": "idp", "color": "purple", "badge": "IDENTITY ROOT"},
    "wun": {"name": "wun", "color": "violet", "badge": "SOCIAL HUB"},
    "poly": {"name": "poly", "color": "purple", "badge": "CONSENSUS ENGINE"},
    "name": {"name": "name", "color": "teal", "badge": "SOVEREIGN"},
    "hive": {"name": "hive", "color": "orange", "badge": "EVIDENCE VAULT"},
    "ride": {"name": "ride", "color": "lime", "badge": "TRANSIT"},
    "dctech": {"name": "dctech", "color": "indigo", "badge": "HARDENING"},
    "safe": {"name": "safe", "color": "rose", "badge": "CRISIS TRIAGE"},
    "talk": {"name": "talk", "color": "cyan", "badge": "SUPPORT"},
    "clar": {"name": "clar", "color": "emerald", "badge": "DIRECTORY"},
    "play": {"name": "play", "color": "amber", "badge": "ATHLETICS"},
    "blog": {"name": "blog", "color": "sky", "badge": "PUBLISHING"},
    "help": {"name": "help", "color": "red", "badge": "COMMUNITY"},
    "draw": {"name": "draw", "color": "fuchsia", "badge": "CANVAS"},
    "life": {"name": "life", "color": "sky", "badge": "MEMORIAL"},
    "walk": {"name": "walk", "color": "green", "badge": "TRANSIT"},
    "stay": {"name": "stay", "color": "yellow", "badge": "HOSPITALITY"},
    "dev": {"name": "dev", "color": "zinc", "badge": "OPERATIONS"},
    "spot": {"name": "spot", "color": "pink", "badge": "EXPLORER"},
}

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

    <!-- 19-App Links Flow -->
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
      src="{{ user_avatar_url|default:user.profile.avatar_url|default:'' }}"
      alt=""
      class="mesh-user-avatar w-4 h-4 rounded-full object-cover shrink-0 {% if not user_avatar_url and not user.profile.avatar_url %}hidden{% endif %}"
      onerror="this.classList.add('hidden')"
      onload="this.classList.remove('hidden')"
    />
    <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse inline-block" id="active-persona-dot" title="Sovereign Key Active"></span>
    <span id="active-persona-display-name" class="mesh-user-handle truncate max-w-[140px] font-mono text-xs font-medium text-slate-700 dark:text-slate-200">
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
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 py-3.5 min-h-[64px] flex items-center justify-between" style="min-height: 64px;">

    <!-- Left: Brand Lockup & Sibling Domain Badge -->
    <div class="flex items-center gap-3">
      <a href="/" class="flex items-center gap-2 text-2xl font-bold tracking-tight hover:opacity-90 transition-opacity" title="iyou___SLUG__">
        <img
          src="{% static 'img/logo_square_sm.png' %}"
          onerror="this.onerror=null;this.src='{% static 'img/logo_square.png' %}';"
          alt="__SLUG__"
          class="h-8 w-8 aspect-square rounded-lg object-contain shadow-sm border border-slate-200 dark:border-slate-800 group-hover:scale-105 transition-transform duration-150"
        />
        <span class="flex items-center"><span class="text-slate-400 dark:text-slate-500 font-medium">iyou</span><span class="text-__COLOR__-600 dark:text-__COLOR__-400 font-extrabold">___SLUG__</span></span>
      </a>
      <span class="hidden sm:inline-block px-2 py-0.5 rounded text-[10px] font-mono uppercase tracking-wider bg-slate-100 dark:bg-slate-800/80 text-slate-500 dark:text-slate-400 border border-slate-200 dark:border-slate-700/60">
        __BADGE__
      </span>
    </div>

    <!-- Right: Identity & Utility Controls -->
    <div class="flex items-center gap-4">
      {% if user.is_authenticated or request.user.is_authenticated %}
        <!-- Notification Bell -->
        <button id="notification-bell-btn" type="button" class="relative p-1.5 text-slate-500 dark:text-slate-400 hover:text-__COLOR__-600 dark:hover:text-__COLOR__-400 transition rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800/60 focus:outline-none" onclick="typeof toggleNotificationDrawer === 'function' && toggleNotificationDrawer()" title="Activity Notifications">
          <span class="text-sm">🔔</span>
          <span id="notification-unread-dot" class="hidden absolute top-1 right-1 w-2 h-2 bg-__COLOR__-500 rounded-full animate-pulse"></span>
        </button>

        <!-- Persona Enclave Partial -->
        {% include "includes/_persona_enclave.html" %}

        <!-- Direct Actions -->
        <a href="{% url 'dashboard' %}" class="text-xs text-slate-400 hover:text-__COLOR__-500 dark:hover:text-__COLOR__-400 hidden sm:inline transition font-mono" title="Edit Profile & Settings">
          [ ⚙️ Edit ]
        </a>
        <a href="{% url 'oidc_logout' %}" class="text-xs font-mono text-slate-400 hover:text-rose-400 transition ml-1">
          Sign Out
        </a>
      {% else %}
        <!-- Logged-Out Block: Live Poly Structure -->
        <div class="flex items-center gap-2 text-xs">
          <div class="flex items-center gap-2 px-3 py-1.5 rounded-full border border-amber-500/20 bg-amber-50/50 dark:bg-amber-950/20 text-amber-800 dark:text-amber-300">
            <span class="w-2.5 h-2.5 rounded-full bg-amber-500 shrink-0"></span>
            <span class="italic text-xs text-slate-600 dark:text-slate-400">Sovereign Key Required</span>
          </div>
          <a href="{% url 'oidc_authentication_init' %}" class="px-3 py-1.5 rounded-lg bg-__COLOR__-600 hover:bg-__COLOR__-700 text-white font-medium text-xs shadow-sm transition-all flex items-center gap-1.5">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z"/>
            </svg>
            <span>Authenticate</span>
          </a>
        </div>
      {% endif %}

      <!-- Grey Outline Theme Switcher (Strictly Neutral Slate) -->
      <button id="theme-toggle" type="button" class="p-2 rounded-lg text-slate-400 hover:text-slate-600 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/80 transition-colors focus:outline-none" aria-label="Toggle theme">
        <svg id="icon-sun" class="w-4 h-4 block dark:hidden" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"/>
        </svg>
        <svg id="icon-moon" class="w-4 h-4 hidden dark:block" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/>
        </svg>
      </button>
    </div>

  </div>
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


def generate(
    slug: str,
    color: str,
    output_dir: Path,
    skip_header: bool = False,
    badge: str | None = None,
) -> None:
    if color not in VALID_COLORS:
        print(f"Warning: '{color}' is not a standard Tailwind color. Proceeding anyway.", file=sys.stderr)

    output_dir.mkdir(parents=True, exist_ok=True)

    if badge is None:
        badge = APP_METADATA.get(slug, {}).get("badge", "")

    # 19-App Multi-Colored Stream (DOC.md)
    link_items = []
    for link_slug, href, default_classes in ECOSYSTEM_APPS:
        if link_slug == slug:
            link_html = (
                f'<a href="{href}" '
                f'class="text-{color}-400 dark:text-{color}-700 font-bold underline">{link_slug}</a>'
            )
        else:
            link_html = f'<a href="{href}" class="{default_classes}">{link_slug}</a>'
        link_items.append(f"          {link_html}")
    eco_links_block = (
        '\n          <span class="text-slate-700 dark:text-slate-400">/</span>\n'
    ).join(link_items)

    eco_path = output_dir / "_ecosystem_bar.html"
    eco_path.write_text(
        ECOSYSTEM_BAR_TEMPLATE
        .replace("__COLOR__", color)
        .replace("<!--ECOSYSTEM_LINKS-->", eco_links_block)
    )
    print(f"Wrote {eco_path}")

    # Modular Persona Enclave Partial
    enclave_path = output_dir / "_persona_enclave.html"
    enclave_path.write_text(PERSONA_ENCLAVE_PARTIAL)
    print(f"Wrote {enclave_path}")

    # Standard Header (skipped if preserving custom layout)
    if not skip_header:
        header_path = output_dir / "_standard_header.html"
        header_content = (
            STANDARD_HEADER
            .replace("__COLOR__", color)
            .replace("___SLUG__", f"_{slug}")
            .replace("__SLUG__", slug)
            .replace("___APP_PREFIX__", f"_{slug}")
            .replace("__BADGE__", badge)
        )
        header_path.write_text(header_content)
        print(f"Wrote {header_path} (badge: {badge!r})")
    else:
        print(f"  ↳ SKIPPED _standard_header.html for '{slug}' (Preserving Custom Layout)")

    # Generate safe Tailwind initialization script
    color_hex = COLOR_HEX_MAP.get(color, "#6366f1")
    init_path = output_dir / "_tailwind_safe_init.html"
    init_path.write_text(
        TAILWIND_SAFE_INIT_TEMPLATE.replace("#__COLOR_HEX__", color_hex)
    )
    print(f"Wrote {init_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ecosystem header templates for an iyou_ app")
    parser.add_argument("slug", help="App slug. Roster: idp, wun, poly, name, hive, ride, dctech, safe, talk, clar, play, blog, help, draw, life, walk, stay, dev, spot")
    parser.add_argument("color", help=f"Tailwind color name. Options: {', '.join(VALID_COLORS)}")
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
    args = parser.parse_args()

    output_dir = args.output_dir or Path("templates/includes")
    generate(args.slug, args.color, output_dir, skip_header=args.skip_header, badge=args.badge)


if __name__ == "__main__":
    main()
