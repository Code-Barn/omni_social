#!/usr/bin/env python3
"""regenerate_all.py — Regenerate ecosystem templates for all satellite repos.

Reads the registered apps from generate_templates.py and regenerates
their Layer 0 + Layer 1 templates with the correct accent colors.

Usage:
    python regenerate_all.py                    # regenerate only
    python regenerate_all.py --commit           # regenerate + git commit in each repo
    python regenerate_all.py --dry-run          # show what would change without writing
    python regenerate_all.py --only blog,nova   # regenerate specific apps only
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

# ── Constants ───────────────────────────────────────────────────────────

HUB_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = HUB_ROOT / "scripts"
BASE_DIR = Path("/Users/macuser/CODE_BASE")

# Preserve custom Layer 1 headers for designated satellites
PRESERVE_LAYER_1_APPS: set[str] = {"clar", "show", "muse", "hear"}

sys.path.insert(0, str(SCRIPT_DIR))
from generate_templates import (  # noqa: E402
    APP_METADATA,
    export_canonical_roster_md,
    export_hive_registry,
)

# ── App Registry ────────────────────────────────────────────────────────
# slug: (color, repo_name, layout)
# layout: "flat" | "django" | "deep" | "react_spa" | "skip" (no local repo)
#
# To add a new app: add one line here. The script handles the rest.

APPS = {
    "idp":     ("",          "iyou_idp",         "skip"),
    "wun":     ("violet",    "iyou_wun",         "flat"),
    "poly":    ("purple",    "iyou_poly",        "flat"),
    "name":    ("teal",      "iyou_name",        "flat"),
    "hive":    ("orange",    "iyou_hive",        "react_spa"),
    "ride":    ("lime",      "iyou_ride",        "django"),
    "dctech":  ("indigo",    "dc_tech_website",  "deep"),
    "safe":    ("rose",      "iyou_safe",        "flat"),
    "talk":    ("cyan",      "iyou_talk",        "flat"),
    "clar":    ("emerald",   "iyou_clar",        "deep"),
    "play":    ("amber",     "iyou_play",        "flat"),
    "blog":    ("sky",       "iyou_blog",        "deep"),
    "help":    ("red",       "iyou_help",        "flat"),
    "draw":    ("fuchsia",   "iyou_draw",        "flat"),
    "life":    ("sky",       "iyou_life",        "flat"),
    "walk":    ("green",     "iyou_walk",        "flat"),
    "stay":    ("yellow",    "iyou_stay",        "flat"),
    "dev":     ("zinc",      "iyou_dev",         "flat"),
    "spot":    ("pink",      "iyou_spot",        "flat"),
    "baba":    ("blue",      "iyou_baba",        "flat"),
    "link":    ("violet",    "iyou_link",        "flat"),
    "chat":    ("blue",      "iyou_chat",        "flat"),
    "dine":    ("amber",     "iyou_dine",        "flat"),
    "peer":    ("emerald",   "iyou_peer",        "skip"),
    "show":    ("rose",      "iyou_show",        "flat"),
    "muse":    ("indigo",    "iyou_muse",        "flat"),
    "hear":    ("amber",     "iyou_hear",        "flat"),
    "meet":    ("emerald",   "iyou_meet",        "flat"),
    "noti":    ("blue",      "iyou_noti",        "flat", "NOTIFICATIONS"),
    "file":    ("cyan",      "iyou_file",        "flat"),
}

APP_REGISTRY = APPS

# ── Layout → include path mapping ──────────────────────────────────────

INCLUDES_PATH = {
    "flat":   "templates/includes",
    "django": "apps/core/templates/includes",
    "deep":   "apps/core/templates/core/includes",
}

# ── ANSI colours ────────────────────────────────────────────────────────

_COLORS = {
    "green": "\033[92m",
    "yellow": "\033[93m",
    "red": "\033[91m",
    "cyan": "\033[96m",
    "bold": "\033[1m",
    "reset": "\033[0m",
}


def _supports_colour() -> bool:
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


_USE_COLOUR = _supports_colour()


def _c(code: str, text: str) -> str:
    if not _USE_COLOUR:
        return text
    return f"{_COLORS[code]}{text}{_COLORS['reset']}"


# ── Helpers ─────────────────────────────────────────────────────────────

def _run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kwargs)


def _git(repo_dir: Path, *args: str) -> subprocess.CompletedProcess:
    return _run(["git", "-C", str(repo_dir)] + list(args))


def _has_changes(repo_dir: Path) -> bool:
    """Check if repo has uncommitted template changes."""
    result = _git(repo_dir, "diff", "--name-only")
    if result.returncode != 0:
        return False
    return bool(result.stdout.strip())


def _has_untracked(repo_dir: Path) -> bool:
    """Check if repo has untracked template files."""
    result = _git(repo_dir, "ls-files", "--others", "--exclude-standard")
    if result.returncode != 0:
        return False
    return bool(result.stdout.strip())


# ── Core ────────────────────────────────────────────────────────────────

def regenerate_app(
    slug: str,
    color: str,
    repo_dir: Path,
    includes_path: str,
    dry_run: bool = False,
    badge_override: str = "",
) -> tuple[bool, str]:
    """Regenerate templates for one app. Returns (changed, message)."""
    output_dir = repo_dir / includes_path

    if not repo_dir.is_dir():
        return False, f"repo not found at {repo_dir}"

    if not color:
        return False, "no color assigned (provider/root app)"

    badge = badge_override or APP_METADATA.get(slug, {}).get("badge", "")

    cmd = [
        sys.executable,
        str(SCRIPT_DIR / "generate_templates.py"),
        slug, color,
        "--output-dir", str(output_dir),
    ]
    if badge:
        cmd.extend(["--badge", badge])
    if slug in PRESERVE_LAYER_1_APPS:
        cmd.append("--skip-header")

    if dry_run:
        return False, f"would run: {' '.join(cmd)}"

    # Snapshot existing files for comparison
    existing = set()
    if output_dir.is_dir():
        existing = {f.name for f in output_dir.iterdir() if f.is_file()}

    result = _run(cmd)
    if result.returncode != 0:
        return False, f"generate failed: {result.stderr.strip()}"

    # Always ensure _persona_enclave.html is copied into <repo>/templates/includes/_persona_enclave.html
    import shutil

    canonical_includes = repo_dir / "templates/includes"
    if canonical_includes != output_dir and (output_dir / "_persona_enclave.html").is_file():
        canonical_includes.mkdir(parents=True, exist_ok=True)
        shutil.copy2(output_dir / "_persona_enclave.html", canonical_includes / "_persona_enclave.html")

    # Propagate canonical static/js/notification_bell.js into Django satellites' static/js/
    noti_bell_src = HUB_ROOT / "static" / "js" / "notification_bell.js"
    if noti_bell_src.is_file():
        static_js_targets: list[Path] = []
        if (repo_dir / "static").is_dir():
            static_js_targets.append(repo_dir / "static" / "js")
        if (repo_dir / "apps" / "core" / "static" / "js").is_dir() or (
            (repo_dir / "apps" / "core" / "static").is_dir() and not (repo_dir / "static").is_dir()
        ):
            static_js_targets.append(repo_dir / "apps" / "core" / "static" / "js")
        for target_dir in static_js_targets:
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(noti_bell_src, target_dir / "notification_bell.js")

    # Check what changed
    new_files = set()
    if output_dir.is_dir():
        new_files = {f.name for f in output_dir.iterdir() if f.is_file()}

    added = new_files - existing
    removed = existing - new_files

    if added or removed:
        parts = []
        if added:
            parts.append(f"added: {', '.join(sorted(added))}")
        if removed:
            parts.append(f"removed: {', '.join(sorted(removed))}")
        return True, "; ".join(parts)

    # Files exist but may have content changes — check git diff
    diff = _git(repo_dir, "diff", "--name-only", "--", str(output_dir.relative_to(repo_dir)))
    if diff.stdout.strip():
        changed_files = diff.stdout.strip().split("\n")
        return True, f"updated: {', '.join(changed_files)}"

    return False, "no changes"


def commit_app(repo_dir: Path, slug: str) -> tuple[bool, str]:
    """Stage and commit template changes in a repo."""
    # Stage the includes directory
    result = _git(repo_dir, "add", "-A")
    if result.returncode != 0:
        return False, f"git add failed: {result.stderr.strip()}"

    # Check if there's anything to commit
    result = _git(repo_dir, "diff", "--cached", "--quiet")
    if result.returncode == 0:
        return False, "nothing to commit"

    # Commit
    result = _git(repo_dir, "commit", "-m", f"chore: regenerate {slug} ecosystem templates")
    if result.returncode != 0:
        return False, f"git commit failed: {result.stderr.strip()}"

    return True, "committed"


# ── CLI ─────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Regenerate ecosystem templates for all satellite repos.",
    )
    parser.add_argument("--commit", action="store_true", help="git add + commit in each repo after regenerating")
    parser.add_argument("--dry-run", action="store_true", help="show what would change without writing files")
    parser.add_argument("--only", type=str, default="", help="comma-separated list of slugs to regenerate (e.g., blog,nova)")
    args = parser.parse_args()

    filter_slugs = set(args.only.split(",")) if args.only else set()

    print(_c("bold", "═" * 60))
    print(_c("bold", "  omni_social — Ecosystem Template Regeneration"))
    print(_c("bold", "═" * 60))
    if args.dry_run:
        print(_c("yellow", "  DRY RUN — no files will be modified"))
    print()

    results = []

    for slug, entry in APPS.items():
        color, repo_name, layout = entry[0], entry[1], entry[2]
        badge_override = entry[3] if len(entry) > 3 else ""
        if filter_slugs and slug not in filter_slugs:
            continue
        if layout == "skip":
            results.append((slug, "skipped", "no local repo"))
            continue

        repo_dir = BASE_DIR / repo_name

        if layout == "react_spa":
            results.append(
                (
                    slug,
                    "skipped",
                    "skipped: React 19 SPA (Layer 0/1 implemented as TSX "
                    "in frontend/src/components/layout/)",
                )
            )
            continue

        includes_path = INCLUDES_PATH[layout]

        changed, msg = regenerate_app(
            slug, color, repo_dir, includes_path, dry_run=args.dry_run, badge_override=badge_override
        )
        results.append((slug, "changed" if changed else "current", msg))

        if changed and args.commit and not args.dry_run:
            ok, commit_msg = commit_app(repo_dir, slug)
            if ok:
                results[-1] = (slug, "committed", f"{msg}; {commit_msg}")
            else:
                results[-1] = (slug, "changed", f"{msg}; {commit_msg}")

    # Export Hive ecosystem registry and refresh the canonical roster SSOT
    if not args.dry_run:
        export_hive_registry()
        roster_path = export_canonical_roster_md()
        print(_c("cyan", f"  Refreshed canonical roster: {roster_path}"))

    # Print report
    print()
    for slug, status, msg in results:
        if status == "skipped":
            icon = _c("yellow", "—")
        elif status == "changed":
            icon = _c("green", "✓")
        elif status == "committed":
            icon = _c("cyan", "✓")
        else:
            icon = _c("green", "·")
        print(f"  {icon}  {slug:8s}  {msg}")

    print()
    changed_count = sum(1 for _, s, _ in results if s in ("changed", "committed"))
    current_count = sum(1 for _, s, _ in results if s == "current")
    skipped_count = sum(1 for _, s, _ in results if s == "skipped")
    committed_count = sum(1 for s, _, _ in results if s == "committed")

    print(_c("bold", "─" * 60))
    parts = []
    if changed_count:
        parts.append(_c("green", f"Changed: {changed_count}"))
    if committed_count:
        parts.append(_c("cyan", f"Committed: {committed_count}"))
    parts.append(f"Current: {current_count}")
    if skipped_count:
        parts.append(_c("yellow", f"Skipped: {skipped_count}"))
    print("  ".join(parts))
    print(_c("bold", "─" * 60))

    if args.commit and changed_count > 0 and not args.dry_run:
        print()
        print(_c("bold", "  Next: push each repo"))
        print(_c("bold", "  for repo in ~/CODE_BASE/iyou_*/; do"))
        print(_c("bold", '    [ -d "$repo/.git" ] && git -C "$repo" push 2>/dev/null && echo "pushed $(basename $repo)"'))
        print(_c("bold", "  done"))


if __name__ == "__main__":
    main()
