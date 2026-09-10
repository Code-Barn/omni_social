#!/usr/bin/env python3
"""
sync_ecosystem_specs.py — Push-propagate canonical specs from omni_social
to satellite repos.

Mirrors designated master files into each target repo's docs/ecosystem_shared/
directory, overwriting old copies to eliminate manual drift.

Usage:
    python scripts/sync_ecosystem_specs.py            # live sync
    python scripts/sync_ecosystem_specs.py --dry-run  # preview operations only
"""

import argparse
import shutil
import sys
from pathlib import Path

# ── Execution Matrix ────────────────────────────────────────────────────

# Source files relative to omni_social root.
# Each entry: (source_path, destination_filename)
SPEC_FILES = [
    ("docs/AUTH_FLOW_SPECIFICATION.md", "AUTH_FLOW_SPECIFICATION.md"),
    ("docs/OMNI_SOCIAL_AUTH_STANDARDIZATION.md", "OMNI_SOCIAL_AUTH_STANDARDIZATION.md"),
    ("docs/PROJECT_ZERO_SPEC.md", "PROJECT_ZERO_SPEC.md"),
    ("docs/OMNI_SOCIAL_PEER_FEDERATION_SPEC.md", "OMNI_SOCIAL_PEER_FEDERATION_SPEC.md"),
    ("docs/specs/DEPENDENT_IDENTITY_AND_GRADUATION_SPEC.md", "DEPENDENT_IDENTITY_AND_GRADUATION_SPEC.md"),
    ("docs/DEVELOPER_TRANSLATION_MANUAL.md", "DEVELOPER_TRANSLATION_MANUAL.md"),
    ("docs/satellite-coordination.md", "satellite-coordination.md"),
    ("docs/ecosystem_shared/LONG_TERM_AUTH_TOPOLOGY.md", "LONG_TERM_AUTH_TOPOLOGY.md"),
    ("docs/ecosystem_shared/STANDARD_UI_SPECIFICATION.md", "STANDARD_UI_SPECIFICATION.md"),
    ("docs/strategy/PROTOCOL_INTEGRITY_AND_POST_MORTEM_GOVERNANCE.md", "PROTOCOL_INTEGRITY_AND_POST_MORTEM_GOVERNANCE.md"),
    ("docs/strategy/IMMEDIATE_INTEGRITY_EXECUTION_PLAN.md", "IMMEDIATE_INTEGRITY_EXECUTION_PLAN.md"),
    ("templates/utils/auth_pkce.py", "auth_pkce.py"),
    ("templates/includes/_persona_enclave.html", "_persona_enclave.html"),
]

# Target repos — absolute paths.  The script skips any that don't exist
# on the local filesystem and prints a warning.
TARGET_REPOS = [
    "/Users/macuser/CODE_BASE/iyou_idp",
    "/Users/macuser/CODE_BASE/iyou_wun",
    "/Users/macuser/CODE_BASE/iyou_poly",
    "/Users/macuser/CODE_BASE/iyou_name",
    "/Users/macuser/CODE_BASE/iyou_hive",
    "/Users/macuser/CODE_BASE/iyou_ride",
    "/Users/macuser/CODE_BASE/dc_tech_website",
    "/Users/macuser/CODE_BASE/iyou_dev",
    "/Users/macuser/CODE_BASE/iyou_spot",
    "/Users/macuser/CODE_BASE/iyou_stay",
    "/Users/macuser/CODE_BASE/iyou_safe",
    "/Users/macuser/CODE_BASE/iyou_talk",
    "/Users/macuser/CODE_BASE/iyou_clar",
    "/Users/macuser/CODE_BASE/iyou_play",
    "/Users/macuser/CODE_BASE/iyou_blog",
    "/Users/macuser/CODE_BASE/iyou_help",
    "/Users/macuser/CODE_BASE/iyou_home",
    "/Users/macuser/CODE_BASE/did_rust",
    "/Users/macuser/CODE_BASE/iyou_mobile",
    "/Users/macuser/CODE_BASE/iyou_draw",
    "/Users/macuser/CODE_BASE/iyou_life",
    "/Users/macuser/CODE_BASE/iyou_walk",
    "/Users/macuser/CODE_BASE/k3s_vm",
]

DEST_DIR = "docs/ecosystem_shared"

# ── Colours (ANSI, graceful fallback on dumb terminals) ─────────────────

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


# ── Core logic ──────────────────────────────────────────────────────────

def sync(root: Path, dry_run: bool = False) -> None:
    repo_root = root.resolve()

    # Validate source files exist
    missing_sources = [s for s, _ in SPEC_FILES if not (repo_root / s).is_file()]
    if missing_sources:
        for m in missing_sources:
            print(_c("red", f"  ✗ Source file not found: {m}"))
        sys.exit(1)

    print(_c("bold", "═" * 60))
    print(
        _c("bold", "  omni_social — Ecosystem Spec Propagation")
        + (_c("yellow", "  [DRY RUN]") if dry_run else "")
    )
    print(_c("bold", "═" * 60))
    print()

    copied = 0
    warned = 0

    for repo_path in TARGET_REPOS:
        repo = Path(repo_path)
        repo_name = repo.name

        if not repo.is_dir():
            print(_c("yellow", f"  ⚠ {repo_name:24s} — path not found, skipping"))
            warned += 1
            continue

        dest = repo / DEST_DIR

        # Handle stale files blocking the destination path.
        # Walk each component and remove any that are files (not dirs).
        parts = dest.relative_to(repo).parts
        blocker = repo
        for part in parts:
            blocker = blocker / part
            if blocker.exists() and not blocker.is_dir():
                if dry_run:
                    print(
                        _c("yellow",
                           f"  ⚠ {repo_name:24s} — would remove stale file at "
                           f"{'/'.join(blocker.relative_to(repo).parts)}")
                    )
                else:
                    blocker.unlink()
                    print(
                        _c("yellow",
                           f"  ⚠ {repo_name:24s} — removed stale file at "
                           f"{'/'.join(blocker.relative_to(repo).parts)}")
                    )

        if not dry_run:
            dest.mkdir(parents=True, exist_ok=True)

        repo_copied = 0
        for src_rel, dest_name in SPEC_FILES:
            src = repo_root / src_rel
            dst = dest / dest_name
            if dry_run:
                print(_c("cyan", f"    → {dst}"))
            else:
                shutil.copy2(src, dst)
            repo_copied += 1
            copied += 1

        suffix = f"{repo_copied} files → {DEST_DIR}/"
        if dry_run:
            print(_c("green", f"  ✓ {repo_name:24s}") + _c("cyan", f" {suffix} (dry run)"))
        else:
            print(_c("green", f"  ✓ {repo_name:24s}") + _c("cyan", f" {suffix}"))

    print()
    print(_c("bold", "─" * 60))
    label = "Would copy:" if dry_run else "Copied:"
    print(
        _c("green", f"  {label} {copied} files")
        + "  |  "
        + (_c("yellow", f"Skipped: {warned} repos") if warned else "Skipped: 0 repos")
    )
    print(_c("bold", "─" * 60))


# ── Entry point ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Propagate canonical specs from omni_social to satellite repos."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview source/destination targets without writing any files.",
    )
    args = parser.parse_args()
    sync(Path(__file__).resolve().parent.parent, dry_run=args.dry_run)
