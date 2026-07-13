#!/usr/bin/env python3
"""Generate ecosystem header templates for an iyou_ app.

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

ECOSYSTEM_BAR = '''\
<div id="sovereign-ecosystem-topbar"
     class="fixed top-0 left-0 w-full z-[9999] transform -translate-y-[calc(100%-4px)] hover:translate-y-0 transition-all duration-300 ease-in-out bg-slate-950 border-b border-__COLOR__-600/50 text-slate-400 px-4 py-1.5 shadow-2xl flex items-center space-x-6 text-[11px] font-mono">
    <span class="text-__COLOR__-400 font-bold tracking-wider uppercase">🌌 SOVEREIGN MESH:</span>
    <div class="flex items-center space-x-4">
        <a href="https://iyou.me" class="hover:text-white transition-colors duration-150">idp</a>
        <span class="text-slate-800">/</span>
        <a href="https://wun.iyou.me" class="hover:text-white transition-colors duration-150">wun</a>
        <span class="text-slate-800">/</span>
        <a href="https://poly.iyou.me" class="hover:text-white transition-colors duration-150">poly</a>
        <span class="text-slate-800">/</span>
        <a href="https://name.iyou.me" class="hover:text-white transition-colors duration-150">name</a>
        <span class="text-slate-800">/</span>
        <a href="https://hive.iyou.me" class="hover:text-white transition-colors duration-150">hive</a>
        <span class="text-slate-800">/</span>
        <a href="https://ride.iyou.me" class="hover:text-white transition-colors duration-150">ride</a>
        <span class="text-slate-800">/</span>
        <a href="https://dctech.iyou.me" class="hover:text-white transition-colors duration-150">dctech</a>
        <span class="text-slate-800">/</span>
        <a href="https://safe.iyou.me" class="hover:text-white transition-colors duration-150">safe</a>
        <span class="text-slate-800">/</span>
        <a href="https://talk.iyou.me" class="hover:text-white transition-colors duration-150">talk</a>
        <span class="text-slate-800">/</span>
        <a href="https://__SLUG__.iyou.me" class="text-white font-bold tracking-normal">__SLUG__</a>
    </div>
</div>
'''

STANDARD_HEADER = '''\
<header class="w-full border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 px-6 py-3 flex items-center justify-between font-mono text-sm shadow-sm pt-5">
    <div class="flex items-center space-x-2">
        <span class="font-bold tracking-tight text-__COLOR__-600 dark:text-__COLOR__-400">iyou_</span>
        <span class="text-slate-500 font-semibold">__APP_PREFIX__</span>
    </div>

    <div class="flex items-center space-x-4 text-xs">
        {% if request.user.is_authenticated %}
            <div class="flex items-center space-x-2 bg-slate-100 dark:bg-slate-800 px-3 py-1 rounded border border-slate-200 dark:border-slate-700">
                <span class="inline-block w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                <span class="text-slate-600 dark:text-slate-300 max-w-[240px] truncate" title="{{ request.user.username }}">{{ request.user.username }}</span>
            </div>
            <a href="{% url 'oidc_logout' %}" class="text-slate-400 hover:text-rose-500 transition-colors duration-150">Sign Out</a>
        {% else %}
            <div class="flex items-center space-x-2">
                <span class="inline-block w-1.5 h-1.5 rounded-full bg-amber-500"></span>
                <span class="text-slate-400 italic">Sovereign Key Required</span>
            </div>
            <a href="{% url 'oidc_authentication_init' %}" class="bg-__COLOR__-600 hover:bg-__COLOR__-500 text-white font-bold px-3 py-1 rounded transition-colors duration-150 shadow-sm">Sign In</a>
        {% endif %}
    </div>
</header>
'''

# Tailwind colors that work well for this purpose
VALID_COLORS = [
    "amber", "purple", "emerald", "rose", "cyan", "teal",
    "indigo", "blue", "pink", "orange", "lime", "sky",
    "violet", "fuchsia", "red", "green", "yellow",
]


def generate(slug: str, color: str, output_dir: Path) -> None:
    if color not in VALID_COLORS:
        print(f"Warning: '{color}' is not a standard Tailwind color. Proceeding anyway.", file=sys.stderr)

    output_dir.mkdir(parents=True, exist_ok=True)

    eco_path = output_dir / "_ecosystem_bar.html"
    eco_path.write_text(
        ECOSYSTEM_BAR.replace("__COLOR__", color).replace("__SLUG__", slug)
    )
    print(f"Wrote {eco_path}")

    header_path = output_dir / "_standard_header.html"
    header_path.write_text(
        STANDARD_HEADER.replace("__COLOR__", color).replace("__APP_PREFIX__", slug)
    )
    print(f"Wrote {header_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ecosystem header templates for an iyou_ app")
    parser.add_argument("slug", help="App slug (e.g., play, clar, hive)")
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
