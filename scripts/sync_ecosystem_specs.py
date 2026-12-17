#!/usr/bin/env python3
"""
sync_ecosystem_specs.py — Push-propagate canonical specs from omni_social
to satellite repos.

Mirrors designated master files into each target repo's docs/ecosystem_shared/
directory, overwriting old copies to eliminate manual drift.

Usage:
    python scripts/sync_ecosystem_specs.py                    # live sync all repos
    python scripts/sync_ecosystem_specs.py --dry-run          # preview operations only
    python scripts/sync_ecosystem_specs.py --repo iyou_hive   # sync a specific repo
"""

import argparse
import shutil
import sys
from pathlib import Path

# ── Execution Matrix ────────────────────────────────────────────────────

# Source files relative to omni_social root.
# Each entry: (source_path, destination_filename)
SPEC_FILES = [
    ("docs/ECOSYSTEM_CANONICAL_ROSTER.md", "ECOSYSTEM_CANONICAL_ROSTER.md"),
    ("docs/AUTH_FLOW_SPECIFICATION.md", "AUTH_FLOW_SPECIFICATION.md"),
    ("docs/OMNI_SOCIAL_AUTH_STANDARDIZATION.md", "OMNI_SOCIAL_AUTH_STANDARDIZATION.md"),
    ("docs/OMNI_SOCIAL_PROTOCOL_V2.md", "OMNI_SOCIAL_PROTOCOL_V2.md"),
    ("docs/PROJECT_ZERO_SPEC.md", "PROJECT_ZERO_SPEC.md"),
    ("docs/OMNI_SOCIAL_PEER_FEDERATION_SPEC.md", "OMNI_SOCIAL_PEER_FEDERATION_SPEC.md"),
    ("docs/specs/DEPENDENT_IDENTITY_AND_GRADUATION_SPEC.md", "DEPENDENT_IDENTITY_AND_GRADUATION_SPEC.md"),
    ("docs/specs/RFC-006-universal-profile-metadata.md", "RFC-006-universal-profile-metadata.md"),
    ("docs/specs/RFC-007-unified-identity-enclave-and-trust-lens.md", "RFC-007-unified-identity-enclave-and-trust-lens.md"),
    ("docs/DEVELOPER_TRANSLATION_MANUAL.md", "DEVELOPER_TRANSLATION_MANUAL.md"),
    ("docs/satellite-coordination.md", "satellite-coordination.md"),
    ("docs/ecosystem_shared/LONG_TERM_AUTH_TOPOLOGY.md", "LONG_TERM_AUTH_TOPOLOGY.md"),
    ("docs/ecosystem_shared/MULTI_TIER_IDENTITY_LIFECYCLE.md", "MULTI_TIER_IDENTITY_LIFECYCLE.md"),
    ("docs/ecosystem_shared/STANDARD_UI_SPECIFICATION.md", "STANDARD_UI_SPECIFICATION.md"),
    ("docs/ecosystem_shared/ONBOARD_APP.md", "ONBOARD_APP.md"),
    ("docs/ecosystem_shared/BRAND_TRADEMARK_HYGIENE_SPEC.md", "BRAND_TRADEMARK_HYGIENE_SPEC.md"),
    ("docs/strategy/PROTOCOL_INTEGRITY_AND_POST_MORTEM_GOVERNANCE.md", "PROTOCOL_INTEGRITY_AND_POST_MORTEM_GOVERNANCE.md"),
    ("docs/strategy/IMMEDIATE_INTEGRITY_EXECUTION_PLAN.md", "IMMEDIATE_INTEGRITY_EXECUTION_PLAN.md"),
    ("docs/strategy/ECOSYSTEM_VISION_AND_DUAL_ENTITY_CHARTER.md", "ECOSYSTEM_VISION_AND_DUAL_ENTITY_CHARTER.md"),
    ("docs/strategy/MISSION_MONETIZATION_AND_PPT_BRIDGE.md", "MISSION_MONETIZATION_AND_PPT_BRIDGE.md"),
    ("docs/strategy/SECURITY_HARDENING.md", "SECURITY_HARDENING.md"),
    ("docs/specs/CANONICAL_GEOGRAPHIC_ROUTING_SPEC.md", "CANONICAL_GEOGRAPHIC_ROUTING_SPEC.md"),
    ("docs/specs/BRAND_ASSET_STANDARDIZATION_SPEC.md", "BRAND_ASSET_STANDARDIZATION_SPEC.md"),
    ("docs/specs/CREATOR_ECOSYSTEM_SPEC.md", "CREATOR_ECOSYSTEM_SPEC.md"),
    ("docs/specs/COMMUNICATION_ESCALATION_SPEC.md", "COMMUNICATION_ESCALATION_SPEC.md"),
    ("docs/specs/SOVEREIGN_ENCLAVE_CORE_SPEC.md", "SOVEREIGN_ENCLAVE_CORE_SPEC.md"),
    ("docs/specs/ENCLAVE_VISUAL_LANGUAGE_SPEC.md", "ENCLAVE_VISUAL_LANGUAGE_SPEC.md"),
    ("docs/specs/MOBILE_STRATEGY_AND_EXPANSIVE_ROADMAP.md", "MOBILE_STRATEGY_AND_EXPANSIVE_ROADMAP.md"),
    ("docs/specs/NOTIFICATION_SSOT_SPEC.md", "NOTIFICATION_SSOT_SPEC.md"),
    ("templates/core/auth_pkce.py", "auth_pkce.py"),
    ("templates/core/identity_context.py", "identity_context.py"),
    ("templates/includes/_persona_enclave.html", "_persona_enclave.html"),
    ("templates/utils/bridge_client.js", "bridge_client.js"),
    ("templates/utils/trust_lens.js", "trust_lens.js"),
    ("docs/ecosystem_shared/iyou_notify.py", "iyou_notify.py"),
    ("static/js/notification_bell.js", "notification_bell.js"),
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
    "/Users/macuser/CODE_BASE/iyou_mobile_swift",
    "/Users/macuser/CODE_BASE/iyou_mobile_kotlin",
    "/Users/macuser/CODE_BASE/iyou_draw",
    "/Users/macuser/CODE_BASE/iyou_life",
    "/Users/macuser/CODE_BASE/iyou_walk",
    "/Users/macuser/CODE_BASE/iyou_baba",
    "/Users/macuser/CODE_BASE/iyou_chat",
    "/Users/macuser/CODE_BASE/iyou_dine",  # ../iyou_dine
    "/Users/macuser/CODE_BASE/iyou_show",  # ../iyou_show
    "/Users/macuser/CODE_BASE/iyou_muse",  # ../iyou_muse
    "/Users/macuser/CODE_BASE/iyou_hear",  # ../iyou_hear
    "/Users/macuser/CODE_BASE/iyou_meet",  # ../iyou_meet
    "/Users/macuser/CODE_BASE/iyou_link",
    "/Users/macuser/CODE_BASE/iyou_noti",
    "/Users/macuser/CODE_BASE/iyou_file",
    "/Users/macuser/CODE_BASE/k3s_vm",
]

DEST_DIR = "docs/ecosystem_shared"

# Canonical static JS assets copied into Django satellites' static/js/ directories
# so {% static 'js/<filename>' %} resolves with HTTP 200 without manual copying.
STATIC_JS_ASSETS = [
    ("static/js/notification_bell.js", "notification_bell.js"),
]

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

def sync(root: Path, dry_run: bool = False, target_filter: str | None = None) -> None:
    repo_root = root.resolve()

    # Validate source files exist
    missing_sources = [
        s for s, _ in (SPEC_FILES + STATIC_JS_ASSETS) if not (repo_root / s).is_file()
    ]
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

    repos_to_sync = TARGET_REPOS
    if target_filter:
        filter_path = Path(target_filter)
        filter_name = filter_path.name
        filtered = [
            r for r in TARGET_REPOS
            if Path(r).name == filter_name or (filter_path.is_absolute() and Path(r).resolve() == filter_path.resolve())
        ]
        if not filtered:
            resolved_candidate = (repo_root.parent / target_filter).resolve() if not filter_path.is_absolute() else filter_path.resolve()
            if resolved_candidate.is_dir():
                filtered = [str(resolved_candidate)]
            else:
                print(_c("red", f"  ✗ Target repo not found in TARGET_REPOS or filesystem: {target_filter}"))
                sys.exit(1)
        repos_to_sync = filtered

    for repo_path in repos_to_sync:
        repo = Path(repo_path)
        if not repo.is_dir():
            alt_repo = repo_root.parent / repo.name
            if alt_repo.is_dir():
                repo = alt_repo
            else:
                print(_c("yellow", f"  ⚠ {repo.name:24s} — path not found, skipping"))
                warned += 1
                continue
        repo_name = repo.name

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

        # Propagate canonical static JS assets into Django satellites' static/js/
        static_targets: list[Path] = []
        if (repo / "static").is_dir():
            static_targets.append(repo / "static" / "js")
        if (repo / "apps" / "core" / "static" / "js").is_dir() or (
            (repo / "apps" / "core" / "static").is_dir() and not (repo / "static").is_dir()
        ):
            static_targets.append(repo / "apps" / "core" / "static" / "js")

        static_copied = 0
        for static_dir in static_targets:
            if not dry_run:
                static_dir.mkdir(parents=True, exist_ok=True)
            for src_rel, dest_name in STATIC_JS_ASSETS:
                src = repo_root / src_rel
                dst = static_dir / dest_name
                if dry_run:
                    print(_c("cyan", f"    → {dst}"))
                else:
                    shutil.copy2(src, dst)
                static_copied += 1
                copied += 1

        suffix = f"{repo_copied} files → {DEST_DIR}/"
        if static_copied:
            suffix += f" + {static_copied} static/js"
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
    parser.add_argument(
        "--repo",
        "--only",
        dest="repo",
        type=str,
        default=None,
        help="Target a specific repo by name (e.g. iyou_hive) or path (e.g. ../iyou_hive).",
    )
    args = parser.parse_args()
    sync(Path(__file__).resolve().parent.parent, dry_run=args.dry_run, target_filter=args.repo)

