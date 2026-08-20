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

ECOSYSTEM_LINKS = [
    ("idp", "https://iyou.me"),
    ("wun", "https://wun.iyou.me"),
    ("poly", "https://poly.iyou.me"),
    ("name", "https://name.iyou.me"),
    ("hive", "https://hive.iyou.me"),
    ("ride", "https://ride.iyou.me"),
    ("dctech", "https://dctech.iyou.me"),
    ("safe", "https://safe.iyou.me"),
    ("talk", "https://talk.iyou.me"),
    ("clar", "https://clar.iyou.me"),
    ("play", "https://play.iyou.me"),
    ("blog", "https://blog.iyou.me"),
    ("help", "https://help.iyou.me"),
    ("draw", "https://draw.iyou.me"),
    ("life", "https://life.iyou.me"),
    ("walk", "https://walk.iyou.me"),
    ("stay", "https://stay.iyou.me"),
    ("dev", "https://dev.iyou.me"),
    ("spot", "https://spot.iyou.me"),
]

ECOSYSTEM_BAR_TEMPLATE = '''\
<style>
    #sovereign-ecosystem-topbar .sovereign-scroll::-webkit-scrollbar { display: none; }
    #sovereign-ecosystem-topbar .sovereign-scroll { scrollbar-width: none; }
</style>
<div id="sovereign-ecosystem-topbar"
     class="fixed top-0 left-0 w-full z-[9999] transform -translate-y-[calc(100%-4px)] hover:translate-y-0 transition-all duration-300 ease-in-out bg-slate-950 border-b border-__COLOR__-600/50 text-slate-400 px-4 py-1.5 shadow-2xl flex items-center h-9 min-h-[36px] max-h-[40px] font-mono text-[11px]">
    <span class="text-__COLOR__-400 font-bold tracking-wider uppercase shrink-0 mr-3">SOVEREIGN MESH:</span>
    <div class="sovereign-scroll flex items-center gap-4 overflow-x-auto whitespace-nowrap snap-x snap-mandatory scroll-smooth flex-1 min-w-0 -mb-px pb-px">
<!--ECOSYSTEM_LINKS-->
        <span class="text-slate-800 shrink-0">/</span>
        <a href="https://__SLUG__.iyou.me" class="text-white font-bold tracking-normal snap-start shrink-0">__SLUG__</a>
    </div>
</div>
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

STANDARD_HEADER = '''\
{% load static %}
<header class="sticky top-0 z-50 border-b backdrop-blur-sm transition-colors duration-200 bg-white/90 border-slate-200 text-slate-900 dark:bg-[#0B0F19]/90 dark:border-gray-800 dark:text-gray-100">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3 flex items-center justify-between">
    
    <a href="/" class="flex items-center gap-2 group transition-transform active:scale-95">
      <span class="text-xl font-bold tracking-tight">
        <span class="text-slate-400 dark:text-gray-400 group-hover:text-slate-600 dark:group-hover:text-gray-200 transition-colors">iyou</span><span class="text-__COLOR__-400">___APP_PREFIX__</span>
      </span>
    </a>

    <div class="flex items-center gap-4">
      {% if user.is_authenticated or request.user.is_authenticated %}
        <span class="flex items-center gap-1.5 text-xs font-mono text-slate-600 dark:text-gray-400">
          <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse inline-block" title="Sovereign Key Active"></span>
          <span class="max-w-[140px] sm:max-w-[220px] truncate" title="{{ user.username|default:request.user.username }}">
            {{ user.username|default:request.user.username|truncatechars:24 }}
          </span>
        </span>
        <a href="{% url 'oidc_logout' %}" class="text-sm text-slate-400 hover:text-__COLOR__-400 dark:text-gray-400 dark:hover:text-__COLOR__-400 transition">Sign Out</a>
      {% else %}
        <span class="flex items-center gap-1.5 text-xs text-slate-400 dark:text-gray-500">
          <span class="w-2 h-2 rounded-full bg-amber-500 inline-block" title="Sovereign Key Required"></span>
          <span class="hidden sm:inline italic">Sovereign Key Required</span>
        </span>
        <a href="{% url 'oidc_authentication_init' %}" class="text-sm text-__COLOR__-400 hover:text-__COLOR__-300 font-medium transition">Sign In</a>
      {% endif %}

      <button id="theme-toggle" type="button" class="text-slate-400 hover:text-__COLOR__-400 dark:text-gray-400 dark:hover:text-__COLOR__-400 transition focus:outline-none" aria-label="Toggle theme">
        <svg id="icon-sun" class="w-5 h-5 hidden" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"/>
        </svg>
        <svg id="icon-moon" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/>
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


def generate(slug: str, color: str, output_dir: Path) -> None:
    if color not in VALID_COLORS:
        print(f"Warning: '{color}' is not a standard Tailwind color. Proceeding anyway.", file=sys.stderr)

    output_dir.mkdir(parents=True, exist_ok=True)

    # Build ecosystem bar dynamically — skip the current app from the
    # link list to avoid duplicate entries.
    link_items = []
    for link_slug, href in ECOSYSTEM_LINKS:
        if link_slug == slug:
            continue
        link_items.append(
            f'        <a href="{href}" class="hover:text-white transition-colors duration-150 snap-start shrink-0">{link_slug}</a>\n'
            f'        <span class="text-slate-800 shrink-0">/</span>'
        )
    # Remove trailing separator from the last link
    if link_items:
        link_items[-1] = link_items[-1].rsplit('\n', 1)[0]

    eco_links_block = "\n".join(link_items)
    eco_path = output_dir / "_ecosystem_bar.html"
    eco_path.write_text(
        ECOSYSTEM_BAR_TEMPLATE
        .replace("__COLOR__", color)
        .replace("__SLUG__", slug)
        .replace("<!--ECOSYSTEM_LINKS-->", eco_links_block)
    )
    print(f"Wrote {eco_path}")

    header_path = output_dir / "_standard_header.html"
    header_path.write_text(
        STANDARD_HEADER.replace("__COLOR__", color).replace("__APP_PREFIX__", slug)
    )
    print(f"Wrote {header_path}")

    # Generate safe Tailwind initialization script
    color_hex = COLOR_HEX_MAP.get(color, "#6366f1")  # Default to indigo if color not found (with #)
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
    args = parser.parse_args()

    output_dir = args.output_dir or Path("templates/includes")
    generate(args.slug, args.color, output_dir)


if __name__ == "__main__":
    main()
