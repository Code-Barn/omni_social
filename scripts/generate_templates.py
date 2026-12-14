#!/usr/bin/env python3
"""Generate ecosystem header templates for an iyou_ app.

30-App Ecosystem Roster (protocol order):
    idp / link / wun / chat / meet / poly / name / hive / show / hear / clar / muse / ride / dctech / safe / talk / play / blog / help / draw / life / walk / stay / dev / spot / baba / dine / peer / noti / file

Usage:
    python generate_templates.py <app_slug> <color> [--output-dir DIR]

Example:
    python generate_templates.py play amber --output-dir ~/CODE_BASE/iyou_play/templates/includes/
    python generate_templates.py clar emerald --output-dir ~/CODE_BASE/iyou_clar/apps/core/templates/core/includes/

Colors must be valid Tailwind CSS color names (e.g., amber, purple, emerald, rose, cyan, etc.)
"""

import argparse
import base64
from dataclasses import dataclass
import functools
import io
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageSequence
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# Repository root — the canonical SSOT lives in this repo.
REPO_ROOT = Path(__file__).resolve().parent.parent

# Application Lifecycle Statuses
STATUS_ACTIVE = "ACTIVE"
STATUS_BETA = "BETA"
STATUS_DEV_WIP = "DEV_WIP"
STATUS_INCUBATING = "INCUBATING"


@dataclass(frozen=True)
class AppConfig:
    slug: str
    name: str
    url: str
    descriptor: str
    mission: str
    color: str
    ring: str  # "gate" | "core" | "nucleus" | "ring1" | "ring2" | "ring3"
    status: str = STATUS_INCUBATING
    show_in_topbar: bool = True
    cardinal: str | None = None  # "N" | "E" | "S" | "W" for ring2
    provisional_note: str | None = None


@dataclass(frozen=True)
class EnclaveConfig:
    slug: str
    name: str
    descriptor: str
    mission: str
    enclave_type: str
    bridge: str | None = None
    platforms: tuple[str, ...] | None = None


# Native Hardware Key Vaults (Enclaves paired at Gatehouse Anchor)
ENCLAVE_CATALOG: dict[str, EnclaveConfig] = {
    "home": EnclaveConfig(
        slug="home",
        name="iyou_home",
        descriptor="DESKTOP ENCLAVE",
        mission="Local hardware key vault, SQLite vault & 127.0.0.1:9001 RPC bridge",
        enclave_type="Desktop Enclave",
        bridge="127.0.0.1:9001",
    ),
    "mobile": EnclaveConfig(
        slug="mobile",
        name="iyou_mobile",
        descriptor="POCKET ENCLAVE",
        mission="Mobile biometric secure enclave, offline key signer & push bridge",
        enclave_type="Pocket Enclave",
        platforms=("iOS", "Android"),
    ),
}

# 30-App Canonical Protocol Roster & Ecosystem Catalog
ECOSYSTEM_CATALOG: list[AppConfig] = [
    # Gatehouse Root Anchor
    AppConfig(
        slug="idp",
        name="iyou_idp",
        url="https://iyou.me",
        descriptor="IDENTITY PROVIDER",
        mission="Root Identity Provider & Sovereign Authentication",
        color="purple",
        ring="gate",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    # Core Hub: Universal @handle Registrar & Link Deck at (0, 0)
    AppConfig(
        slug="link",
        name="iyou_link",
        url="https://link.iyou.me",
        descriptor="LINK DECK",
        mission="Sovereign Link Deck, Profile Projection & Universal Routing",
        color="violet",
        ring="core",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    # Nucleus: Center Comms Trio (120° spokes around Core)
    AppConfig(
        slug="wun",
        name="iyou_wun",
        url="https://wun.iyou.me",
        descriptor="SOCIAL HUB",
        mission="Social Hub & Sovereign Profile Space",
        color="violet",
        ring="nucleus",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="chat",
        name="iyou_chat",
        url="https://chat.iyou.me",
        descriptor="MESSENGER HUB",
        mission="Sovereign Messenger Hub, MAM Archive & Standalone Dock",
        color="blue",
        ring="nucleus",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="meet",
        name="iyou_meet",
        url="https://meet.iyou.me",
        descriptor="VIDEO & RENDEZVOUS",
        mission="Sovereign Video Conferencing & Physical Meetup Orchestration",
        color="emerald",
        ring="nucleus",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    # Ring 1: Core Services Trio (120° intervals, interlocked 60° phase offset)
    AppConfig(
        slug="poly",
        name="iyou_poly",
        url="https://poly.iyou.me",
        descriptor="CONSENSUS ENGINE",
        mission="Stateless Consensus Engine & Governance Ledger",
        color="purple",
        ring="ring1",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="name",
        name="iyou_name",
        url="https://name.iyou.me",
        descriptor="GENEALOGY REGISTRY",
        mission="Kinship Graph & Lineage Provenance Ledger",
        color="teal",
        ring="ring1",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="hive",
        name="iyou_hive",
        url="https://hive.iyou.me",
        descriptor="LEGAL VAULT",
        mission="Communal Vaults & Legal Proofs",
        color="orange",
        ring="ring1",
        status=STATUS_BETA,
        show_in_topbar=True,
    ),
    # Ring 2: Cardinal Creativity Cross (Zodiac-Aligned, 4 nodes)
    AppConfig(
        slug="show",
        name="iyou_show",
        url="https://show.iyou.me",
        descriptor="VIDEO INDEX",
        mission="Zero-Custody Video Channel Indexer & Multi-Source Player",
        color="rose",
        ring="ring2",
        cardinal="N",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="hear",
        name="iyou_hear",
        url="https://hear.iyou.me",
        descriptor="AUDIO & V4V",
        mission="Sovereign Audio, Podcast & Value-for-Value Stream Router",
        color="amber",
        ring="ring2",
        cardinal="E",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="clar",
        name="iyou_clar",
        url="https://clar.iyou.me",
        descriptor="DIRECTORY LEDGER",
        mission="Curated Ledger of Authority & Ranking",
        color="emerald",
        ring="ring2",
        cardinal="S",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="muse",
        name="iyou_muse",
        url="https://muse.iyou.me",
        descriptor="EXHIBITION",
        mission="Attribution-First Public Exhibition Gallery",
        color="indigo",
        ring="ring2",
        cardinal="W",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    # Ring 3: Outer Federation Orbit (16 nodes)
    AppConfig(
        slug="ride",
        name="iyou_ride",
        url="https://ride.iyou.me",
        descriptor="TRANSIT AUCTION",
        mission="Sovereign Transport & Auction Dispatch",
        color="lime",
        ring="ring3",
        status=STATUS_DEV_WIP,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="dctech",
        name="iyou_dctech",
        url="https://dctech.iyou.me",
        descriptor="CORPORATE SITE",
        mission="Corporate Portal & Security Hardening",
        color="indigo",
        ring="ring3",
        status=STATUS_DEV_WIP,
        show_in_topbar=True,
        provisional_note="Corporate affiliate portal — evaluate keeping vs. removing before public v1.0 release.",
    ),
    AppConfig(
        slug="safe",
        name="iyou_safe",
        url="https://safe.iyou.me",
        descriptor="CRISIS TRIAGE",
        mission="Key Escrow & Emergency Recovery",
        color="rose",
        ring="ring3",
        status=STATUS_DEV_WIP,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="talk",
        name="iyou_talk",
        url="https://talk.iyou.me",
        descriptor="PEER SUPPORT",
        mission="P2P Encrypted Comms & Peer Support",
        color="cyan",
        ring="ring3",
        status=STATUS_INCUBATING,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="play",
        name="iyou_play",
        url="https://play.iyou.me",
        descriptor="ATHLETICS MASTER",
        mission="Athletics Master & Sovereign Events",
        color="amber",
        ring="ring3",
        status=STATUS_INCUBATING,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="blog",
        name="iyou_blog",
        url="https://blog.iyou.me",
        descriptor="SOVEREIGN PUBLISHING",
        mission="Censorship-Resistant Sovereign Publishing",
        color="sky",
        ring="ring3",
        status=STATUS_INCUBATING,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="help",
        name="iyou_help",
        url="https://help.iyou.me",
        descriptor="HELP & SUPPORT",
        mission="Help, Documentation & User Guidance",
        color="red",
        ring="ring3",
        status=STATUS_INCUBATING,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="draw",
        name="iyou_draw",
        url="https://draw.iyou.me",
        descriptor="CANVAS",
        mission="Visual Creation Studio",
        color="fuchsia",
        ring="ring3",
        status=STATUS_BETA,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="life",
        name="iyou_life",
        url="https://life.iyou.me",
        descriptor="LEGACY ARCHIVE",
        mission="Memorial & Sovereign Legacy Archive",
        color="sky",
        ring="ring3",
        status=STATUS_DEV_WIP,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="walk",
        name="iyou_walk",
        url="https://walk.iyou.me",
        descriptor="PEDESTRIAN MESH",
        mission="Pedestrian Navigation & Sovereign Mesh",
        color="green",
        ring="ring3",
        status=STATUS_INCUBATING,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="stay",
        name="iyou_stay",
        url="https://stay.iyou.me",
        descriptor="HOSPITALITY",
        mission="Hospitality & Sovereign Spaces",
        color="yellow",
        ring="ring3",
        status=STATUS_DEV_WIP,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="dev",
        name="iyou_dev",
        url="https://dev.iyou.me",
        descriptor="DEVELOPER PORTAL",
        mission="Mesh Operations & Developer Portal",
        color="zinc",
        ring="ring3",
        status=STATUS_INCUBATING,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="spot",
        name="iyou_spot",
        url="https://spot.iyou.me",
        descriptor="LOCAL DISCOVERY",
        mission="Local Geolocation & Community Discovery",
        color="pink",
        ring="ring3",
        status=STATUS_DEV_WIP,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="baba",
        name="iyou_baba",
        url="https://baba.iyou.me",
        descriptor="STICKER VAULT",
        mission="Sovereign Sticker Vault & Curation Foundry",
        color="blue",
        ring="ring3",
        status=STATUS_INCUBATING,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="dine",
        name="iyou_dine",
        url="https://dine.iyou.me",
        descriptor="RESTAURANT OS",
        mission="Sovereign Restaurant Operating System, 0% Take-Rate Settlement & Line-to-Floor Telemetry",
        color="amber",
        ring="ring3",
        status=STATUS_INCUBATING,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="peer",
        name="iyou_peer",
        url="https://peer.iyou.me",
        descriptor="P2P MESH",
        mission="Autonomous Peer-to-Peer Mesh & Gossip Federation",
        color="emerald",
        ring="ring3",
        status=STATUS_INCUBATING,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="noti",
        name="iyou_noti",
        url="https://noti.iyou.me",
        descriptor="NOTIFICATIONS",
        mission="Cross-Ecosystem Notification Orchestrator & Focus Engine",
        color="blue",
        ring="ring3",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
    AppConfig(
        slug="file",
        name="iyou_file",
        url="https://file.iyou.me",
        descriptor="Sovereign File Vault",
        mission="Zero-Knowledge Sovereign File Vault & Encrypted Transfer",
        color="cyan",
        ring="ring3",
        status=STATUS_ACTIVE,
        show_in_topbar=True,
    ),
]


def _tailwind_classes_for_app(slug: str, color: str) -> str:
    if slug == "idp":
        return "text-slate-400 hover:text-white dark:text-slate-500 dark:hover:text-slate-800"
    if color == "zinc":
        return "text-zinc-400 hover:text-zinc-300 dark:text-zinc-600 dark:hover:text-zinc-900"
    return f"text-{color}-400 hover:text-{color}-300 dark:text-{color}-700 dark:hover:text-{color}-600"


# Backward Compatibility: Derived Registries
ECOSYSTEM_APPS = [
    (app.slug, app.url, _tailwind_classes_for_app(app.slug, app.color))
    for app in ECOSYSTEM_CATALOG
    if app.show_in_topbar
]

APP_DESCRIPTORS = {app.slug: app.descriptor for app in ECOSYSTEM_CATALOG}
APP_MISSIONS = {app.slug: app.mission for app in ECOSYSTEM_CATALOG}
APP_COLORS = {app.slug: app.color for app in ECOSYSTEM_CATALOG}
APP_STATUS = {app.slug: app.status for app in ECOSYSTEM_CATALOG}

# ── Map Ring & Roster Configuration (Layer 0 Extension) ─────────────────────
# Experimental toggle: when True, prefers animated dark-mode .gif emblems
# (e.g., logo_square_dark.gif) before static .png fallbacks.
MAP_ALLOW_ANIMATED_LOGOS = True

MAP_GATE_SLUG = "idp"
MAP_CORE_SLUG = "link"
MAP_ENCLAVE_REPOS = ["iyou_home", "iyou_mobile_swift", "iyou_mobile_kotlin"]
MAP_EXCLUDED_REPOS = {"byers_brands_portal"}
MAP_NUCLEUS_SLUGS = [app.slug for app in ECOSYSTEM_CATALOG if app.ring == "nucleus"]
MAP_RING_1_SLUGS = [app.slug for app in ECOSYSTEM_CATALOG if app.ring == "ring1"]
MAP_RING_2_CARDINAL = {
    "N": {"slug": "show", "angle": 270, "sign": "Cancer", "element": "Water"},
    "E": {"slug": "hear", "angle": 0,   "sign": "Aries",  "element": "Fire"},
    "S": {"slug": "clar", "angle": 90,  "sign": "Capricorn", "element": "Earth"},
    "W": {"slug": "muse", "angle": 180, "sign": "Libra",  "element": "Air"},
}

MAP_SUPPLEMENTARY_NODES: dict[str, dict] = {}


ECOSYSTEM_LINKS = [(app.slug, app.url) for app in ECOSYSTEM_CATALOG if app.show_in_topbar]


@functools.lru_cache(maxsize=None)
def harvest_app_logo_data_uri(slug: str) -> str | None:
    """Scan sibling ../iyou_{slug} (or ../dc_tech_website for dctech, ../iyou_home for home,
    ../iyou_mobile for mobile) repo for canonical logo assets.
    Downscales raster images to (64, 64) via Pillow Lanczos and returns an embedded data: URI,
    or None for vector monogram fallback. If MAP_ALLOW_ANIMATED_LOGOS is True, prefers animated GIFs.
    """
    base_dir = Path(__file__).resolve().parent.parent.parent
    if slug == "dctech":
        repo_dirs = [base_dir / "dc_tech_website"]
    elif slug == "home":
        repo_dirs = [base_dir / "iyou_home"]
    elif slug == "mobile":
        repo_dirs = [
            base_dir / "iyou_mobile",
            base_dir / "iyou_mobile_swift",
            base_dir / "iyou_mobile_kotlin",
        ]
    else:
        repo_dirs = [base_dir / f"iyou_{slug}"]

    candidate_rel_paths = []
    if MAP_ALLOW_ANIMATED_LOGOS:
        candidate_rel_paths.extend([
            "static/img/logo_square_dark.gif",
            "static/img/DARK_mode_LOGO.gif",
            "apps/core/static/img/logo_square_dark.gif",
            "apps/core/static/img/DARK_mode_LOGO.gif",
            "frontend/public/logo_square_dark.gif",
        ])

    candidate_rel_paths.extend([
        "static/img/logo_square_dark.png",
        "static/img/DARK_mode_LOGO.png",
        "static/img/logo_square.png",
        "static/img/logo_square_light.png",
        "static/img/tinynamelogo.png",
        f"static/img/iyou_{slug}_symbol.png",
        f"static/img/iyou_{slug}_symbol_sm.png",
        "apps/core/static/img/logo_square_dark.png",
        "apps/core/static/img/logo_square.png",
        "apps/core/static/images/M_LOGO.png",
        "apps/core/static/images/icon.png",
        "apps/core/static/core/icon-192x192.png",
        "src-tauri/icons/Square150x150Logo.png",
        "src-tauri/icons/icon.png",
        "frontend/public/logo_square_dark.png",
        "frontend/public/DARK_mode_LOGO.png",
        "frontend/public/logo_square.png",
        "auth_bridge/static/auth_bridge/img/logo_square.png",
    ])

    for repo_path in repo_dirs:
        if not repo_path.is_dir():
            continue
        for rel_path in candidate_rel_paths:
            file_path = repo_path / rel_path
            if file_path.is_file():
                try:
                    suffix = file_path.suffix.lower()
                    raw_bytes = file_path.read_bytes()
                    if suffix == ".gif":
                        if HAS_PIL and MAP_ALLOW_ANIMATED_LOGOS:
                            try:
                                with Image.open(io.BytesIO(raw_bytes)) as im:
                                    frames = []
                                    durations = []
                                    disposals = []
                                    for frame in ImageSequence.Iterator(im):
                                        durations.append(frame.info.get("duration", 100))
                                        disposals.append(frame.info.get("disposal", 2))
                                        f = frame.copy().convert("RGBA")
                                        f.thumbnail((96, 96), Image.Resampling.LANCZOS)
                                        frames.append(f)
                                    if frames:
                                        buf = io.BytesIO()
                                        frames[0].save(
                                            buf,
                                            format="GIF",
                                            save_all=True,
                                            append_images=frames[1:],
                                            duration=durations,
                                            disposal=disposals,
                                            loop=0,
                                            optimize=True,
                                        )
                                        raw_bytes = buf.getvalue()
                            except Exception as err:
                                print(f"[map-harvester] Warning: could not downscale GIF {rel_path}: {err}")
                        size_kb = len(raw_bytes) / 1024
                        print(f"[map-harvester] {slug}: embedded animated GIF {rel_path} ({size_kb:.1f} KB)")
                        if size_kb > 300:
                            print(f"[map-harvester] WARNING: {slug} GIF exceeds 300 KB ({size_kb:.1f} KB) - Layer 0 payload will be enlarged across all satellites")
                        b64 = base64.b64encode(raw_bytes).decode("ascii")
                        return f"data:image/gif;base64,{b64}"
                    elif suffix == ".svg":
                        b64 = base64.b64encode(raw_bytes).decode("ascii")
                        return f"data:image/svg+xml;base64,{b64}"
                    elif suffix in [".png", ".webp", ".jpg", ".jpeg"]:
                        if HAS_PIL:
                            with Image.open(io.BytesIO(raw_bytes)) as img:
                                img = img.convert("RGBA")
                                img.thumbnail((64, 64), Image.Resampling.LANCZOS)
                                buf = io.BytesIO()
                                img.save(buf, format="PNG", optimize=True)
                                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                                return f"data:image/png;base64,{b64}"
                        else:
                            mime = "image/png" if suffix == ".png" else ("image/webp" if suffix == ".webp" else "image/jpeg")
                            b64 = base64.b64encode(raw_bytes).decode("ascii")
                            return f"data:{mime};base64,{b64}"
                except Exception:
                    continue

    return None


def get_map_ring_3_slugs() -> list[str]:
    """Derive Ring 3 automatically from ECOSYSTEM_CATALOG in protocol order."""
    return [app.slug for app in ECOSYSTEM_CATALOG if app.ring == "ring3"]


def get_map_layout_data() -> dict:
    """Generate layout configuration structure for the radial ecosystem map."""
    home_logo = harvest_app_logo_data_uri("home")
    mobile_logo = harvest_app_logo_data_uri("mobile")
    return {
        "gatehouse": {
            "slug": MAP_GATE_SLUG,
            "name": f"iyou_{MAP_GATE_SLUG}",
            "url": "https://iyou.me",
            "label": "Identity Gate",
        },
        "enclaves": {
            "home": {
                "slug": "home",
                "name": ENCLAVE_CATALOG["home"].name,
                "type": ENCLAVE_CATALOG["home"].enclave_type,
                "bridge": ENCLAVE_CATALOG["home"].bridge,
                "descriptor": ENCLAVE_CATALOG["home"].descriptor,
                "mission": ENCLAVE_CATALOG["home"].mission,
                "logo_data_uri": home_logo,
            },
            "mobile": {
                "slug": "mobile",
                "name": ENCLAVE_CATALOG["mobile"].name,
                "type": ENCLAVE_CATALOG["mobile"].enclave_type,
                "platforms": list(ENCLAVE_CATALOG["mobile"].platforms or ()),
                "descriptor": ENCLAVE_CATALOG["mobile"].descriptor,
                "mission": ENCLAVE_CATALOG["mobile"].mission,
                "logo_data_uri": mobile_logo,
            },
        },
        "core": MAP_CORE_SLUG,
        "nucleus": MAP_NUCLEUS_SLUGS,
        "ring1": MAP_RING_1_SLUGS,
        "ring2": MAP_RING_2_CARDINAL,
        "ring3": get_map_ring_3_slugs(),
    }


APP_REPOS = {
    app.slug: (
        "https://github.com/iyou-mesh/dc_tech_website"
        if app.slug == "dctech"
        else f"https://github.com/iyou-mesh/iyou_{app.slug}"
    )
    for app in ECOSYSTEM_CATALOG
}

APP_TECH_STACK = {
    "idp": "Django 6.0 / Rust did_rust / PostgreSQL / Redis",
    "wun": "Django 5.2 / Nostr NIP-01/10/65 / XMPP",
    "poly": "Django 6.0 / Pure-Python poly_engine / SSE",
    "name": "Django 6.0 / PyO3 Rust Chart Kernel / Wand",
    "hive": "React 18 SPA / Vite / Django REST / LanceDB",
    "ride": "Django 5.2 / BIP-340 Schnorr / SSE",
    "dctech": "Django 6.0 / WhiteNoise / Defensive Cyber-Grit",
    "safe": "Django 5.2 / Ed25519 / Crisis Triage",
    "talk": "Django 5.2 / Prosody XMPP / Jitsi Meet",
    "clar": "Django 5.2 / SQLite / Attestation Ledger",
    "play": "Django 5.2 / Geohash / Athletic Coordination",
    "blog": "Django 6.0 / Blossom / Kind 30023 Markdown",
    "help": "Django 6.0 / WhiteNoise / Diagnostic Reports",
    "draw": "Django 5.2 / Konva Canvas / Blossom Media",
    "life": "Django 5.2 / Legacy Archive / SQLite",
    "walk": "Django 5.2 / Pedestrian Mesh / Geohash",
    "stay": "Django 5.2 / Sovereign Spaces / SQLite",
    "dev": "Django 5.2 / Developer Portal / API Hub",
    "spot": "Django 5.2 / Discovery / Geolocation",
    "baba": "Django 5.2 / Sticker Vault & Foundry",
    "link": "Django 6.1 / OIDC / SQLite",
    "chat": "Django 5.2 / XMPP WebSocket / MAM Archive",
    "dine": "Django 6.0 / 0% Take-Rate POS / Line-to-Floor Telemetry",
    "peer": "Python 3.12 / P2P Mesh Protocol",
    "show": "Django 6.1 / Plyr.js / Blossom Video / Zero-Custody",
    "muse": "Django 6.1 / Blossom BUD-01 / Kind 1063 Exhibition",
    "hear": "Django 6.1 / Howler.js / Blossom Audio / V4V Router",
    "meet": "Django 6.1 / WebRTC (Jitsi Meet API) / Geohash Rendezvous",
    "noti": "Django 6.1 / SSE / Focus Engine / Nostr Ingress",
    "file": "Django 6.1 / AES-GCM 4MiB / Blossom BUD-01/02",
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
    app.slug: {
        "name": app.slug,
        "color": app.color,
        "badge": app.descriptor,
        "mission": app.mission,
        "glyph": APP_GLYPHS.get(app.slug, ""),
    }
    for app in ECOSYSTEM_CATALOG
}

# Preserve custom Layer 1 headers for designated satellites
PRESERVE_LAYER_1_APPS: set[str] = {"clar", "show", "muse", "hear"}

# Satellites that emit dual light/dark logo crests in the Polly Pattern footer
DUAL_LOGO_APPS: set[str] = {"clar", "show", "muse", "hear"}

# ── Modular Layer 1 Slot Architecture (§3.1, v2.2.0) ─────────────────────
# Layer 1 is a strict 12-slot sequence (left → right):
#   1 Left Brand Lockup → 2 Domain Badge → 3 [Search] → 4 [Geo Scope] →
#   5 [Shopping Cart] → 6 [Notifications] → 7 [Persona Enclave] →
#   8 [Edit] → 9 [Sign Out] → 10 [L2 Toggle] → 11 [Theme Switcher] →
#   12 Logged-Out Auth Block (unauthenticated alternative)
# Slot 12 is the authenticated/unauthenticated alternative state, preserving
# the total 12-slot contract (11 slots + 1 alternative state).
#
# Zero Regressions / Backward Compatibility: DEFAULT_L1_CONFIG reproduces
# the current exact Layer 1 output for every satellite. App-specific
# specialization is opt-in via APP_FEATURE_MATRIX (see
# docs/ecosystem_shared/STANDARD_UI_SPECIFICATION.md §3.1–§3.2).
DEFAULT_L1_CONFIG = {
    "domain_badge": None,
    "show_geo_scope": True,
    "show_search": False,
    "show_cart": False,
    "show_notifications": True,
    "show_persona": True,
    "show_profile_edit": True,
    "show_sign_out": True,
    "show_l2_toggle": False,
    "show_theme_toggle": True,
    "dual_logo": False,
    "logo_light_src": "img/logo_light.png",
    "logo_dark_src": "img/logo_dark.png",
    "logo_header_class_light": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 block dark:hidden",
    "logo_header_class_dark": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 hidden dark:block",
    "logo_footer_class_light": "block dark:hidden h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-contain shadow-md border border-slate-200 group-hover:scale-105 transition-transform duration-200",
    "logo_footer_class_dark": "hidden dark:block h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-contain shadow-md border border-slate-800 group-hover:scale-105 transition-transform duration-200",
}

# Opt-in per-app overrides merged over DEFAULT_L1_CONFIG in
# get_l1_config(). Keys not listed inherit DEFAULT_L1_CONFIG. Satellite
# templates are customized centrally here in omni_social (no forked headers).
APP_FEATURE_MATRIX = {
    "dine": {
        "domain_badge": "RESTAURANT OS",
        "show_cart": True,
        "show_notifications": False,
        "show_profile_edit": False,
        "show_geo_scope": True,
        "dual_logo": True,
    },
    "wun": {
        "domain_badge": "SOCIAL HUB",
        # Verified in iyou_wun @14f4c32: the L1 L2-toggle button was removed
        # because it collided with the brand/persona lockup on narrow phones.
        # L2 is still toggled from #l2-collapse-btn and the collapsed pill bar.
        "omit_l2_toggle": True,
    },
    "poly": {
        "domain_badge": "CONSENSUS",
        "show_geo_scope": False,
        "show_notifications": False,
    },
    "chat": {
        "domain_badge": "MESSENGER",
        "show_geo_scope": False,
        "show_profile_edit": False,
    },
    "link": {
        "show_notifications": False,
    },
    "noti": {
        "domain_badge": "NOTIFICATIONS",
        "show_geo_scope": False,
        "show_notifications": False,
        "show_profile_edit": False,
        "dual_logo": True,
        "logo_light_src": "img/logo_square_light.png",
        "logo_dark_src": "img/logo_square_dark.png",
        "logo_header_class_light": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 block dark:hidden",
        "logo_header_class_dark": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 hidden dark:block",
        "logo_footer_class_light": "block dark:hidden h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-md border border-slate-200 dark:border-transparent group-hover:scale-105 transition-transform duration-200 select-none",
        "logo_footer_class_dark": "hidden dark:block h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-lg border border-transparent dark:border-gray-800 group-hover:scale-105 transition-transform duration-200 select-none",
    },
    "clar": {
        "domain_badge": "DIRECTORY LEDGER",
        "dual_logo": True,
        "logo_light_src": "img/logo_square_light.png",
        "logo_dark_src": "img/logo_square_dark.png",
        "logo_header_class_light": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 block dark:hidden",
        "logo_header_class_dark": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 hidden dark:block",
        "logo_footer_class_light": "block dark:hidden h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-md border border-slate-200 dark:border-transparent group-hover:scale-105 transition-transform duration-200 select-none",
        "logo_footer_class_dark": "hidden dark:block h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-lg border border-transparent dark:border-gray-800 group-hover:scale-105 transition-transform duration-200 select-none",
    },
    "show": {
        "domain_badge": "VIDEO INDEX",
        "dual_logo": True,
        "logo_light_src": "img/logo_square_light.png",
        "logo_dark_src": "img/logo_square_dark.png",
        "logo_header_class_light": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 block dark:hidden",
        "logo_header_class_dark": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 hidden dark:block",
        "logo_footer_class_light": "block dark:hidden h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-md border border-slate-200 dark:border-transparent group-hover:scale-105 transition-transform duration-200 select-none",
        "logo_footer_class_dark": "hidden dark:block h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-lg border border-transparent dark:border-gray-800 group-hover:scale-105 transition-transform duration-200 select-none",
    },
    "muse": {
        "domain_badge": "EXHIBITION",
        "dual_logo": True,
        "logo_light_src": "img/logo_square_light.png",
        "logo_dark_src": "img/logo_square_dark.png",
        "logo_header_class_light": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 block dark:hidden",
        "logo_header_class_dark": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 hidden dark:block",
        "logo_footer_class_light": "block dark:hidden h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-md border border-slate-200 dark:border-transparent group-hover:scale-105 transition-transform duration-200 select-none",
        "logo_footer_class_dark": "hidden dark:block h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-lg border border-transparent dark:border-gray-800 group-hover:scale-105 transition-transform duration-200 select-none",
    },
    "hear": {
        "domain_badge": "AUDIO & V4V",
        "dual_logo": True,
        "logo_light_src": "img/logo_square_light.png",
        "logo_dark_src": "img/logo_square_dark.png",
        "logo_header_class_light": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 block dark:hidden",
        "logo_header_class_dark": "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 hidden dark:block",
        "logo_footer_class_light": "block dark:hidden h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-md border border-slate-200 dark:border-transparent group-hover:scale-105 transition-transform duration-200 select-none",
        "logo_footer_class_dark": "hidden dark:block h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-lg border border-transparent dark:border-gray-800 group-hover:scale-105 transition-transform duration-200 select-none",
    },
}


def get_l1_config(slug: str) -> dict:
    """Return the merged Layer 1 slot config for ``slug``.

    Merges DEFAULT_L1_CONFIG with any APP_FEATURE_MATRIX overrides for the
    slug. Apps with no matrix entry receive the default (backward-compatible)
    configuration byte-for-byte at the visual level.
    """
    config = dict(DEFAULT_L1_CONFIG)
    config.update(APP_FEATURE_MATRIX.get(slug, {}))
    return config


# Legacy tuple alias
ECOSYSTEM_LINKS = [(slug, url) for slug, url, _ in ECOSYSTEM_APPS]

ECOSYSTEM_BAR_TEMPLATE = '''\
{% load static %}
<style>
  /* Mobile bottom nav owns the fixed bottom chrome. Hide only the floating Map
     pill and the collapsed chat dock bar where that nav is rendered so the
     outer #iyou-chat-dock container and #iyou-chat-dock-panel remain mounted
     and can slide out from the right edge when triggered by the mobile bottom
     navigation bar. Desktop and views without a bottom nav keep both overlays. */
  @media (max-width: 767px) {
    body.has-mobile-bottom-nav #iyou-map-launcher,
    body.has-mobile-bottom-nav #iyou-chat-dock-bar {
      display: none !important;
    }
  }
  /* Theme-adaptive Radial Map SVG styling (high-contrast inversion: dark drawer
     in light mode, crisp light drawer in dark mode). */
  #iyou-map-svg .map-guide-ring,
  #iyou-map-svg .map-cardinal-spoke {
    stroke: rgba(148, 163, 184, 0.16);
  }
  #iyou-map-svg .map-guide-track {
    stroke: rgba(148, 163, 184, 0.06);
  }
  #iyou-map-svg .map-ring-caption {
    fill: #64748b;
    paint-order: stroke fill;
    stroke: #070A11;
    stroke-width: 3.5px;
    stroke-linejoin: round;
  }
  #iyou-map-svg .map-compass-marker {
    fill: #64748b;
  }
  #iyou-map-svg .map-core-aura {
    stroke: rgba(139, 92, 246, 0.45);
  }
  #iyou-map-svg .map-core-spoke {
    stroke: rgba(139, 92, 246, 0.55);
  }
  #iyou-map-svg .map-nucleus-halo {
    stroke: rgba(139, 92, 246, 0.40);
  }
  #iyou-map-svg .map-node-label-live {
    fill: #e2e8f0;
  }
  #iyou-map-svg .map-node-label-incubating {
    fill: #94a3b8;
  }
  #iyou-map-svg .map-zodiac-medallion {
    fill: rgba(15, 23, 42, 0.72);
    stroke: rgba(148, 163, 184, 0.22);
  }
  #iyou-map-svg .map-zodiac-glyph {
    color: rgba(148, 163, 184, 0.42);
  }
  #iyou-map-svg .map-zodiac-tick {
    stroke: rgba(148, 163, 184, 0.20);
  }
  .dark #iyou-map-svg .map-guide-ring,
  .dark #iyou-map-svg .map-cardinal-spoke {
    stroke: rgba(100, 116, 139, 0.24);
  }
  .dark #iyou-map-svg .map-guide-track {
    stroke: rgba(100, 116, 139, 0.12);
  }
  .dark #iyou-map-svg .map-ring-caption {
    fill: #475569;
    stroke: #f1f5f9;
  }
  .dark #iyou-map-svg .map-compass-marker {
    fill: #475569;
  }
  .dark #iyou-map-svg .map-core-aura {
    stroke: rgba(109, 40, 217, 0.42);
  }
  .dark #iyou-map-svg .map-core-spoke {
    stroke: rgba(109, 40, 217, 0.50);
  }
  .dark #iyou-map-svg .map-nucleus-halo {
    stroke: rgba(109, 40, 217, 0.36);
  }
  .dark #iyou-map-svg .map-node-label-live {
    fill: #0f172a;
  }
  .dark #iyou-map-svg .map-node-label-incubating {
    fill: #475569;
  }
  .dark #iyou-map-svg .map-zodiac-medallion {
    fill: rgba(248, 250, 252, 0.88);
    stroke: rgba(100, 116, 139, 0.26);
  }
  .dark #iyou-map-svg .map-zodiac-glyph {
    color: rgba(71, 85, 105, 0.48);
  }
  .dark #iyou-map-svg .map-zodiac-tick {
    stroke: rgba(100, 116, 139, 0.28);
  }__CHAT_MAP_SUPPRESSION_CSS__
</style>
<!-- Layer 0: Sovereign Ecosystem Bar (High-Contrast Inversion, id="layer-0-ecosystem-bar") -->
<div id="sovereign-ecosystem-topbar"
     class="fixed top-0 left-0 right-0 z-[9999] transition-transform duration-300 ease-in-out -translate-y-[calc(100%-4px)] sm:hover:translate-y-0 bg-slate-900 text-slate-100 border-b border-slate-800 dark:bg-slate-100 dark:text-slate-900 dark:border-b-2 dark:border-__COLOR__-500 shadow-2xl">

  <div class="max-w-7xl mx-auto px-3 sm:px-6 py-2">
    <!-- Top Row: Ecosystem Title & Close Trigger -->
    <div class="flex items-center justify-between text-[11px] font-mono text-slate-400 dark:text-slate-600 pb-1 mb-1 border-b border-slate-800 dark:border-slate-300">
      <span class="text-violet-400 dark:text-violet-700 font-bold tracking-wider">SOVEREIGN MESH ECOSYSTEM</span>
      <div class="flex items-center gap-1.5">
        <button type="button"
                onclick="closeEcosystemBar(event); openEcosystemMapDrawer();"
                class="text-xs text-__COLOR__-400 hover:text-white dark:text-__COLOR__-700 dark:hover:text-slate-900 px-2 py-0.5 rounded bg-slate-800/80 dark:bg-slate-200 dark:hover:bg-slate-300 transition inline-flex items-center gap-1 cursor-pointer"
                title="Open Radial Ecosystem Map (M)">
          <span>🗺️</span><span>Map</span>
        </button>
        <button type="button"
                id="close-ecosystem-bar"
                class="text-xs text-slate-400 hover:text-white dark:text-slate-600 dark:hover:text-slate-900 px-2 py-0.5 rounded bg-slate-800/80 dark:bg-slate-200 dark:hover:bg-slate-300 transition cursor-pointer"
                onclick="closeEcosystemBar(event)">
          ✕ Close
        </button>
      </div>
    </div>

    <!-- 28-App Links Flow -->
    <div class="flex flex-wrap items-center gap-x-3 gap-y-1.5 text-xs font-mono py-1">
<!--ECOSYSTEM_LINKS-->
    </div>
  </div>

  <!-- Mobile Tap / Pull Handle (4px visible lip + centered accent pill) -->
  <div class="h-2 w-full bg-__COLOR__-600 dark:bg-__COLOR__-500 cursor-pointer flex justify-center items-center select-none" onclick="toggleEcosystemBar(event)">
    <div class="w-8 h-1 bg-__COLOR__-200 dark:bg-__COLOR__-900 rounded-full opacity-80"></div>
  </div>

  <!-- Sovereign Contributor & Intercept Modal (Layer 0) -->
  <div id="ecosystem-intercept-modal"
       class="hidden fixed inset-0 z-[10000] flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-sm transition-opacity duration-200"
       onclick="handleModalBackdropClick(event)">
    <div class="relative w-full max-w-md rounded-2xl border border-slate-700/60 dark:border-slate-300/60 bg-[#0B0F19] text-slate-100 dark:bg-white dark:text-slate-900 shadow-2xl p-6 font-mono text-xs"
         onclick="event.stopPropagation()">
      <!-- Modal Header -->
      <div class="flex items-center justify-between pb-3 border-b border-slate-800 dark:border-slate-200">
        <div class="flex items-center gap-2">
          <span id="eco-modal-accent-pip" class="w-2.5 h-2.5 rounded-full bg-violet-500"></span>
          <span class="font-bold text-sm tracking-wide text-slate-200 dark:text-slate-900">
            iyou_<span id="eco-modal-slug" class="font-extrabold text-violet-400">slug</span>
          </span>
          <span id="eco-modal-badge" class="px-1.5 py-0.5 rounded text-[10px] uppercase font-bold tracking-wider">
            STATUS
          </span>
        </div>
        <button type="button"
                id="close-eco-modal-btn"
                onclick="closeEcosystemModal(event)"
                class="text-slate-400 hover:text-white dark:text-slate-500 dark:hover:text-slate-900 p-1 transition text-sm cursor-pointer">
          ✕
        </button>
      </div>

      <!-- Modal Body -->
      <div class="py-4 space-y-3">
        <div id="eco-modal-headline" class="text-xs font-semibold text-violet-400 dark:text-violet-600 uppercase tracking-wider">
          Under Sovereign Construction
        </div>
        <p id="eco-modal-mission" class="text-slate-300 dark:text-slate-600 leading-relaxed font-sans text-xs">
          Mission statement.
        </p>
        <div class="p-2.5 rounded-lg bg-slate-900/80 dark:bg-slate-100 border border-slate-800 dark:border-slate-200 text-[11px] text-slate-400 dark:text-slate-600 font-mono space-y-1">
          <div><strong class="text-slate-300 dark:text-slate-700">Status:</strong> <span id="eco-modal-status-text">Seeking Co-Developers</span></div>
          <div><strong class="text-slate-300 dark:text-slate-700">Stack:</strong> <span id="eco-modal-stack-text">Django 5.2 / Rust / SQLite</span></div>
        </div>
      </div>

      <!-- Actions Footer -->
      <div class="pt-3 border-t border-slate-800 dark:border-slate-200 flex flex-col gap-2">
        <div class="flex items-center justify-between gap-2">
          <a id="eco-modal-repo-link"
             href="https://github.com/iyou-mesh"
             target="_blank"
             rel="noreferrer"
             class="flex-1 text-center py-2 px-3 rounded-lg bg-violet-600 hover:bg-violet-700 text-white font-medium transition text-xs shadow-sm">
            GitHub Repository ↗
          </a>
          <a href="https://github.com/iyou-mesh/omni_social/blob/main/docs/DEVELOPER_TRANSLATION_MANUAL.md"
             target="_blank"
             rel="noreferrer"
             class="py-2 px-3 rounded-lg border border-slate-700 dark:border-slate-300 text-slate-300 dark:text-slate-700 hover:bg-slate-800 dark:hover:bg-slate-100 transition text-xs text-center">
            Guide
          </a>
        </div>

        <!-- Admin Bypass Section -->
        <div id="eco-modal-admin-container" class="mt-1 pt-2 border-t border-slate-800/60 dark:border-slate-200/60 flex items-center justify-between text-[11px]">
        </div>
      </div>
    </div>
  </div>
</div>

<!-- Bottom-Left Ecosystem Map Trigger Pill (Layer 0 Extension — High-Contrast Inversion) -->
<button
  type="button"
  id="iyou-map-launcher"
  onclick="toggleMapDrawer(event)"
  title="Toggle Ecosystem Map (shortcut: m)"
  aria-label="Toggle Ecosystem Map"
  class="fixed bottom-4 left-4 z-[9980] flex items-center gap-2 px-3 py-2 rounded-full bg-slate-950/90 hover:bg-slate-900 text-slate-200 hover:text-white border border-slate-700/80 hover:border-__COLOR__-500/60 shadow-xl shadow-slate-950/30 dark:bg-white/95 dark:hover:bg-slate-50 dark:text-slate-900 dark:hover:text-slate-950 dark:border-slate-300 dark:hover:border-__COLOR__-500/70 dark:shadow-xl dark:shadow-black/40 backdrop-blur-md transition-all duration-200 cursor-pointer select-none group focus:outline-none focus:ring-2 focus:ring-__COLOR__-500/50"
>
  <svg class="w-4 h-4 text-__COLOR__-400 dark:text-__COLOR__-600 group-hover:scale-110 transition-transform duration-200 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <circle cx="12" cy="12" r="9" stroke-width="1.6" stroke-opacity="0.6"/>
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 3c3.5 3 5 6 5 9s-1.5 6-5 9m0-18C8.5 6 7 9 7 12s1.5 6 5 9M3 12h18"/>
  </svg>
  <span class="text-xs font-mono font-medium tracking-wide text-slate-100 dark:text-slate-900">
    <span class="hidden sm:inline">Ecosystem </span>Map
  </span>
  <span class="hidden md:inline-block text-[10px] font-mono px-1.5 py-0.2 rounded bg-slate-800 text-slate-400 border border-slate-700 dark:bg-slate-200 dark:text-slate-600 dark:border-slate-300">m</span>
</button>

<!-- Interactive Radial Ecosystem Map Drawer (Layer 0 Extension — High-Contrast Inversion) -->
<div
  id="iyou-ecosystem-map-drawer"
  class="fixed inset-0 z-[9990] flex items-center justify-center p-2 sm:p-4 bg-slate-950/80 backdrop-blur-md transition-all duration-300 opacity-0 pointer-events-none hidden"
  onclick="handleMapDrawerBackdropClick(event)"
  aria-hidden="true"
>
  <div
    id="iyou-map-modal-frame"
    class="relative flex flex-col w-[96vw] h-[86vh] sm:w-[min(88vw,86vh)] sm:h-[min(88vw,86vh)] max-w-[780px] max-h-[780px] rounded-2xl bg-[#0B0F19]/95 text-slate-100 border border-slate-800 shadow-2xl dark:bg-slate-50/95 dark:text-slate-900 dark:border-slate-300 dark:shadow-2xl overflow-hidden transition-transform duration-300 translate-y-full"
    onclick="event.stopPropagation()"
  >
    <!-- Top Gatehouse & Control Header inside Drawer -->
    <div class="px-4 py-3 border-b border-slate-800/80 dark:border-slate-200 bg-[#0F1422] dark:bg-white/95 shrink-0 space-y-2">
      <!-- Row 1: Title, Gatehouse Anchor, Enclave Cluster & Controls -->
      <div class="flex items-center justify-between gap-2">
        <div class="flex items-center gap-2 flex-wrap min-w-0">
          <div class="flex items-center gap-2 shrink-0">
            <svg class="w-4 h-4 text-__COLOR__-400 dark:text-__COLOR__-600 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="9" stroke-width="1.6" stroke-opacity="0.6"/>
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 3c3.5 3 5 6 5 9s-1.5 6-5 9m0-18C8.5 6 7 9 7 12s1.5 6 5 9M3 12h18"/>
            </svg>
            <span class="font-bold text-xs sm:text-sm text-slate-100 dark:text-slate-900 tracking-wide font-mono shrink-0">iyou_ Federation Map</span>
          </div>

          <!-- Gatehouse Anchor Pill: iyou_idp -->
          <a
            href="https://iyou.me"
            target="_blank"
            rel="noreferrer"
            class="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full border border-purple-500/40 dark:border-purple-300 bg-purple-500/10 dark:bg-purple-50 hover:bg-purple-500/20 dark:hover:bg-purple-100 text-purple-300 dark:text-purple-700 text-[11px] font-mono transition shrink-0"
            title="iyou_idp (Root Identity Gatekeeper)"
          >
            <span class="w-1.5 h-1.5 rounded-full bg-purple-400 dark:bg-purple-600"></span>
            <span class="font-bold">iyou_idp</span>
            <span class="text-[9px] text-purple-400/80 dark:text-purple-600/80 hidden sm:inline">· Identity Gate</span>
          </a>

          <!-- Sovereign Enclave Cluster Badge -->
          <div class="inline-flex items-center gap-1 p-0.5 rounded-full border border-slate-700/80 dark:border-slate-300 bg-slate-900/90 dark:bg-white text-[11px] font-mono text-slate-300 dark:text-slate-700 shrink-0">
            <!-- iyou_home bridge status button -->
            <button
              type="button"
              id="map-enclave-bridge-pill"
              data-enclave-slug="home"
              onclick="handleEnclavePillClick('home', event)"
              onmouseenter="handleEnclavePillMouseEnter('home', event)"
              onmouseleave="handleEnclavePillMouseLeave('home')"
              class="enclave-pill-btn flex items-center gap-1 px-2 py-0.5 rounded-full border border-transparent cursor-pointer hover:border-emerald-500/60 hover:bg-slate-800 hover:text-white dark:hover:bg-slate-200 dark:hover:text-slate-950 focus:outline-none focus:ring-1 focus:ring-emerald-400 transition select-none"
              title="iyou_home Desktop Enclave (127.0.0.1:9001 bridge)"
            >
              __ENCLAVE_HOME_ICON__<span id="map-enclave-dot" class="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span>
              <span class="font-semibold text-slate-200 dark:text-slate-800">home</span>
              <span id="map-enclave-port" class="text-[9px] text-slate-400 dark:text-slate-600 hidden md:inline">:9001</span>
            </button>
            <span class="text-slate-600 dark:text-slate-300 select-none">|</span>
            <!-- iyou_mobile badge button -->
            <button
              type="button"
              id="map-enclave-mobile-pill"
              data-enclave-slug="mobile"
              onclick="handleEnclavePillClick('mobile', event)"
              onmouseenter="handleEnclavePillMouseEnter('mobile', event)"
              onmouseleave="handleEnclavePillMouseLeave('mobile')"
              class="enclave-pill-btn flex items-center gap-1 px-2 py-0.5 rounded-full border border-transparent cursor-pointer hover:border-cyan-500/60 hover:bg-slate-800 hover:text-white dark:hover:bg-slate-200 dark:hover:text-slate-950 focus:outline-none focus:ring-1 focus:ring-cyan-400 transition select-none"
              title="iyou_mobile (iOS & Android Pocket Enclaves)"
            >
              __ENCLAVE_MOBILE_ICON__<span class="font-semibold text-slate-200 dark:text-slate-800">mobile</span>
              <span class="text-[9px] text-slate-400 dark:text-slate-600 hidden lg:inline">(iOS/Android)</span>
            </button>
          </div>
        </div>

        <!-- Right Controls: Reset View & Close -->
        <div class="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onclick="resetMapView()"
            class="px-2 py-1 rounded bg-slate-900/90 dark:bg-white hover:bg-slate-800 dark:hover:bg-slate-200 border border-slate-700/80 dark:border-slate-300 text-[11px] font-mono text-slate-300 dark:text-slate-700 hover:text-white dark:hover:text-slate-950 transition flex items-center gap-1 cursor-pointer"
            title="Reset pan and zoom"
          >
            <span>⊙</span>
            <span class="hidden sm:inline">Reset</span>
          </button>
          <button
            type="button"
            onclick="closeMapDrawer(event)"
            class="p-1 rounded text-slate-400 dark:text-slate-600 hover:text-white dark:hover:text-slate-950 hover:bg-slate-800 dark:hover:bg-slate-200 transition text-sm leading-none cursor-pointer"
            title="Close Map (Esc)"
          >
            ✕
          </button>
        </div>
      </div>

      <!-- Row 2: Sub-bar with Filter Input & Category Chips -->
      <div class="flex items-center justify-between gap-2 flex-wrap pt-1 border-t border-slate-800/80 dark:border-slate-200">
        <!-- Filter Search Input -->
        <div class="relative flex-1 min-w-[140px] max-w-[240px]">
          <input
            type="text"
            id="map-filter-input"
            placeholder="/ Find app..."
            oninput="handleMapFilterChange(this.value)"
            class="w-full pl-7 pr-2 py-0.5 rounded-lg bg-slate-900/90 border border-slate-700/80 text-[11px] text-slate-100 placeholder-slate-500 dark:bg-white dark:border-slate-300 dark:text-slate-900 dark:placeholder-slate-400 font-mono focus:outline-none focus:border-__COLOR__-500 transition"
          />
          <svg class="w-3.5 h-3.5 absolute left-2 top-1.5 text-slate-500 dark:text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35M17 10.5a6.5 6.5 0 11-13 0 6.5 6.5 0 0113 0z"/>
          </svg>
        </div>

        <!-- Category Chips -->
        <div class="flex items-center gap-1 text-[11px] font-mono flex-wrap">
          <button type="button" data-cat="all" onclick="setMapCategory('all')" class="map-cat-btn px-2 py-0.5 rounded-full border bg-__COLOR__-500/20 text-__COLOR__-300 border-__COLOR__-500/50 dark:bg-__COLOR__-600 dark:text-white dark:border-__COLOR__-600 font-semibold transition cursor-pointer">All</button>
          <button type="button" data-cat="live" onclick="setMapCategory('live')" class="map-cat-btn px-2 py-0.5 rounded-full border bg-slate-900/80 text-slate-400 border-slate-800 hover:text-white dark:bg-white dark:text-slate-600 dark:border-slate-300 dark:hover:text-slate-900 transition cursor-pointer">Live</button>
          <button type="button" data-cat="creative" onclick="setMapCategory('creative')" class="map-cat-btn px-2 py-0.5 rounded-full border bg-slate-900/80 text-slate-400 border-slate-800 hover:text-white dark:bg-white dark:text-slate-600 dark:border-slate-300 dark:hover:text-slate-900 transition cursor-pointer">Creative</button>
          <button type="button" data-cat="incubating" onclick="setMapCategory('incubating')" class="map-cat-btn px-2 py-0.5 rounded-full border bg-slate-900/80 text-slate-400 border-slate-800 hover:text-white dark:bg-white dark:text-slate-600 dark:border-slate-300 dark:hover:text-slate-900 transition cursor-pointer">Incubating</button>
        </div>
      </div>
    </div>

    <!-- SVG Canvas Stage Container -->
    <div id="iyou-map-canvas-container" class="relative flex-1 w-full h-full overflow-hidden select-none bg-[#070A11] dark:bg-slate-100 cursor-grab active:cursor-grabbing">
      <svg id="iyou-map-svg" class="w-full h-full select-none" style="touch-action: none;"></svg>

      <!-- Docked / Floating Tooltip Card -->
      <div
        id="iyou-map-tooltip"
        class="absolute pointer-events-none opacity-0 transition-opacity duration-150 z-20 px-3 py-2 rounded-xl bg-slate-900/95 border border-slate-700/90 text-slate-100 dark:bg-white/95 dark:border-slate-300 dark:text-slate-900 shadow-2xl backdrop-blur-md max-w-[260px] text-xs font-mono"
        style="bottom: 12px; right: 12px;"
      >
        <div class="flex items-center justify-between gap-2 pb-1 border-b border-slate-800 dark:border-slate-200">
          <div class="flex items-center gap-1.5">
            <span id="map-tip-pip" class="w-2 h-2 rounded-full"></span>
            <span id="map-tip-slug" class="font-bold text-slate-100 dark:text-slate-900">iyou_wun</span>
          </div>
          <span id="map-tip-status" class="px-1.5 py-0.2 rounded text-[9px] font-bold">ACTIVE</span>
        </div>
        <div id="map-tip-desc" class="text-[10px] text-__COLOR__-400 dark:text-__COLOR__-600 font-semibold uppercase tracking-wider mt-1">SOCIAL HUB</div>
        <p id="map-tip-mission" class="text-[11px] text-slate-400 dark:text-slate-600 font-sans leading-snug my-1 line-clamp-2">Mission</p>
        <div class="text-[9px] text-slate-400 dark:text-slate-600 font-mono flex items-center justify-between pt-1 border-t border-slate-800/60 dark:border-slate-200 gap-1">
          <span id="map-tip-stack" class="truncate max-w-[150px]">Stack</span>
          <span id="map-tip-action" class="text-__COLOR__-400 dark:text-__COLOR__-600 font-bold shrink-0">Enter ↗</span>
        </div>
      </div>
    </div>

    <!-- Docked Bottom Node Inspector Bar (Layer 0 Extension) -->
    <div id="iyou-node-inspector"
         class="px-3 sm:px-4 py-2 sm:py-2.5 bg-[#0F1422] dark:bg-white/95 border-t border-slate-800/80 dark:border-slate-200 shrink-0 flex items-center justify-between gap-3 text-xs font-mono select-none z-10">
      <!-- Left: Emblem / Monogram (28x28) + Title + Status Pill + Descriptor -->
      <div class="flex items-center gap-2.5 min-w-0">
        <div id="inspector-emblem" class="w-7 h-7 rounded-lg overflow-hidden shrink-0 border border-slate-700/80 dark:border-slate-300 bg-[#0f172a] flex items-center justify-center">
          <!-- Dynamically populated -->
        </div>
        <div class="flex flex-col min-w-0">
          <div class="flex items-center gap-2 flex-wrap">
            <span id="inspector-slug" class="font-bold text-slate-100 dark:text-slate-900 text-xs sm:text-sm">iyou___SLUG__</span>
            <span id="inspector-status-badge" class="px-1.5 py-0.2 rounded text-[9px] font-bold">STATUS</span>
            <span id="inspector-descriptor" class="hidden sm:inline text-[10px] font-bold text-__COLOR__-400 dark:text-__COLOR__-600 uppercase tracking-wider">DESCRIPTOR</span>
          </div>
          <p id="inspector-mission" class="text-[11px] text-slate-400 dark:text-slate-600 font-sans truncate max-w-[180px] sm:max-w-xs md:max-w-md">Mission</p>
        </div>
      </div>

      <!-- Right: Action Button -->
      <div class="shrink-0 flex items-center gap-2">
        <button type="button"
                id="inspector-action-btn"
                onclick="handleInspectorActionClick(event)"
                class="px-3 py-1.5 rounded-lg font-mono text-xs font-bold transition shadow-md cursor-pointer flex items-center gap-1.5">
          <span id="inspector-action-label">Launch App</span>
          <span id="inspector-action-icon">↗</span>
        </button>
      </div>
    </div>
  </div>
</div>

<script type="application/json" id="iyou-ecosystem-registry-data">__ECOSYSTEM_REGISTRY_JSON__</script>
<script type="application/json" id="iyou-map-layout-data">__MAP_LAYOUT_DATA_JSON__</script>

<script>
  window.IS_STAFF_ADMIN = {% if user.is_staff or request.user.is_staff %}true{% else %}false{% endif %};
  const CURRENT_APP_SLUG = '__SLUG__';
  let isBridgeConnected = false;

  let _ecosystemRegistryCache = null;
  function getEcosystemRegistry() {
    if (!_ecosystemRegistryCache) {
      const el = document.getElementById("iyou-ecosystem-registry-data");
      _ecosystemRegistryCache = el ? JSON.parse(el.textContent) : {};
    }
    return _ecosystemRegistryCache;
  }

  let _mapLayoutCache = null;
  function getMapLayoutData() {
    if (!_mapLayoutCache) {
      const el = document.getElementById("iyou-map-layout-data");
      _mapLayoutCache = el ? JSON.parse(el.textContent) : {};
    }
    return _mapLayoutCache;
  }

  function getEnclaveRegistry() {
    const mapData = getMapLayoutData();
    return (mapData && mapData.enclaves) || {};
  }

  function getIdpBaseUrl() {
    const reg = getEcosystemRegistry();
    return ((reg.idp && reg.idp.url) || 'https://iyou.me').replace(/\\/+$/, '');
  }

  function openEcosystemModal(slug, e) {
    if (e) {
      e.preventDefault();
      e.stopPropagation();
    }
    const meta = getEcosystemRegistry()[slug];
    if (!meta) return;

    const modal = document.getElementById('ecosystem-intercept-modal');
    if (!modal) return;

    document.getElementById('eco-modal-slug').textContent = slug;
    document.getElementById('eco-modal-mission').textContent = meta.mission;
    document.getElementById('eco-modal-repo-link').href = meta.repo;
    document.getElementById('eco-modal-stack-text').textContent = meta.stack;

    const isIncubating = meta.status === 'INCUBATING';
    const headline = document.getElementById('eco-modal-headline');
    const badge = document.getElementById('eco-modal-badge');
    const statusText = document.getElementById('eco-modal-status-text');

    if (isIncubating) {
      headline.textContent = 'Seeking Sovereign Co-Developers';
      badge.textContent = 'INCUBATING';
      badge.className = 'px-1.5 py-0.5 rounded text-[10px] font-bold bg-teal-500/20 text-teal-400 dark:bg-teal-500/30 dark:text-teal-600 border border-teal-500/30';
      statusText.textContent = 'Incubating • Seeking Co-Developers';
    } else {
      headline.textContent = 'Under Sovereign Construction';
      badge.textContent = 'DEV_WIP';
      badge.className = 'px-1.5 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-400 dark:bg-amber-500/30 dark:text-amber-600 border border-amber-500/30';
      statusText.textContent = 'Under Active Sovereign Construction';
    }

    let targetUrl = meta.url;
    try {
      const host = window.location.hostname.toLowerCase();
      const match = host.match(/^([a-z0-9-]+(?:\\.[a-z0-9-]+)*)\\.(?:[a-z0-9_-]+)\\.iyou\\.me$/);
      if (match) {
        const scope = match[1];
        const reserved = ['api', 'admin', 'ws', 'relay', 'localhost', '127.0.0.1', 'auth', 'media', 'static', 'blossom'];
        if (!reserved.includes(scope) && slug !== 'idp' && slug !== 'dev') {
          targetUrl = 'https://' + scope + '.' + slug + '.iyou.me/';
        }
      }
    } catch (err) {}

    const adminContainer = document.getElementById('eco-modal-admin-container');
    if (adminContainer) {
      if (window.IS_STAFF_ADMIN) {
        adminContainer.innerHTML = `
          <span class="text-emerald-500 font-semibold flex items-center gap-1">
            <span>●</span> Staff / Admin Key Verified
          </span>
          <a href="${targetUrl}" class="text-violet-400 hover:text-violet-300 dark:text-violet-600 underline font-bold">
            Admin Bypass: Enter Node ↗
          </a>
        `;
      } else {
        adminContainer.innerHTML = `
          <span class="text-slate-500 dark:text-slate-400 italic">Admin Key required for early access</span>
          <a href="https://iyou.me/" class="text-slate-400 hover:text-slate-200 dark:text-slate-600 dark:hover:text-slate-900 underline font-bold">
            Authenticate 🔑
          </a>
        `;
      }
    }

    const bar = document.getElementById('sovereign-ecosystem-topbar');
    if (bar) {
      bar.style.transform = 'none';
    }
    modal.classList.remove('hidden');
  }

  function closeEcosystemModal(e) {
    if (e) e.stopPropagation();
    const modal = document.getElementById('ecosystem-intercept-modal');
    if (modal) modal.classList.add('hidden');
    const bar = document.getElementById('sovereign-ecosystem-topbar');
    if (bar) {
      bar.style.transform = '';
    }
  }

  function handleModalBackdropClick(e) {
    if (e.target.id === 'ecosystem-intercept-modal') {
      closeEcosystemModal();
    }
  }

  function openEcosystemBar() {
    const bar = document.getElementById('sovereign-ecosystem-topbar');
    if (!bar) return;
    bar.classList.remove('-translate-y-[calc(100%-4px)]');
    bar.classList.add('translate-y-0');
  }

  function closeEcosystemBar(e) {
    if (e) e.stopPropagation();
    const modal = document.getElementById('ecosystem-intercept-modal');
    if (modal && !modal.classList.contains('hidden')) return;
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

  /* ── Interactive Ecosystem Map Drawer Logic ── */

  let defaultViewBox = { x: -385, y: -385, w: 770, h: 770 };
  let currentViewBox = { ...defaultViewBox };
  let currentMapCategory = 'all';
  let selectedNode = { type: 'app', slug: CURRENT_APP_SLUG };
  let lockedNode = { type: 'app', slug: CURRENT_APP_SLUG };
  let selectedSlug = CURRENT_APP_SLUG;
  let lockedSlug = CURRENT_APP_SLUG;
  let nodeCoords = {};
  // Shared with the map pan/zoom state machine: true once a pointer drag
  // crosses the 4px threshold. Consumed by the node click handler so panning
  // never fires an accidental node selection.
  let didDrag = false;

  function updateEnclavePillHighlights(activeEnclaveSlug) {
    const homeBtn = document.getElementById('map-enclave-bridge-pill');
    const mobileBtn = document.getElementById('map-enclave-mobile-pill');
    if (homeBtn) {
      if (activeEnclaveSlug === 'home') {
        homeBtn.classList.add('bg-slate-800', 'dark:bg-slate-200', 'border-emerald-500/70', 'ring-1', 'ring-emerald-400/50');
      } else {
        homeBtn.classList.remove('bg-slate-800', 'dark:bg-slate-200', 'border-emerald-500/70', 'ring-1', 'ring-emerald-400/50');
      }
    }
    if (mobileBtn) {
      if (activeEnclaveSlug === 'mobile') {
        mobileBtn.classList.add('bg-slate-800', 'dark:bg-slate-200', 'border-cyan-500/70', 'ring-1', 'ring-cyan-400/50');
      } else {
        mobileBtn.classList.remove('bg-slate-800', 'dark:bg-slate-200', 'border-cyan-500/70', 'ring-1', 'ring-cyan-400/50');
      }
    }
  }

  function executeEnclaveAction(enclaveSlug, e) {
    if (e) e.stopPropagation();
    const modalParam = (enclaveSlug === 'home') ? 'download-home' : 'download-mobile';
    window.open(`${getIdpBaseUrl()}/?modal=${modalParam}`, '_blank', 'noopener,noreferrer');
  }

  function handleEnclavePillClick(enclaveSlug, e) {
    if (e) e.stopPropagation();
    if (lockedNode && lockedNode.type === 'enclave' && lockedNode.slug === enclaveSlug) {
      executeEnclaveAction(enclaveSlug, e);
    } else {
      lockedNode = { type: 'enclave', slug: enclaveSlug };
      selectedNode = { type: 'enclave', slug: enclaveSlug };
      selectedSlug = enclaveSlug;
      lockedSlug = enclaveSlug;
      updateNodeInspectorEnclave(enclaveSlug);
      updateSelectionRing(null, false);
      updateEnclavePillHighlights(enclaveSlug);
    }
  }

  function handleEnclavePillMouseEnter(enclaveSlug, e) {
    selectedNode = { type: 'enclave', slug: enclaveSlug };
    selectedSlug = enclaveSlug;
    updateNodeInspectorEnclave(enclaveSlug);
    updateSelectionRing(null, true);
    updateEnclavePillHighlights(enclaveSlug);
  }

  function handleEnclavePillMouseLeave(enclaveSlug) {
    if (lockedNode) {
      selectedNode = { ...lockedNode };
      selectedSlug = lockedNode.slug;
      if (lockedNode.type === 'enclave') {
        updateNodeInspectorEnclave(lockedNode.slug);
        updateSelectionRing(null, false);
        updateEnclavePillHighlights(lockedNode.slug);
      } else {
        updateNodeInspector(lockedNode.slug);
        updateSelectionRing(lockedNode.slug, false);
        updateEnclavePillHighlights(null);
      }
    }
  }

  function renderEcosystemMap() {
    const svg = document.getElementById('iyou-map-svg');
    if (!svg) return;

    nodeCoords = {};
    const layout = getMapLayoutData();
    const coreSlug = layout.core || "link";
    const ring3Slugs = layout.ring3 || [];
    const ring3Count = ring3Slugs.length;
    const R3 = Math.max(300, (ring3Count * 58) / (2 * Math.PI));
    const pad = 85;
    defaultViewBox = {
      x: -R3 - pad,
      y: -R3 - pad,
      w: (R3 + pad) * 2,
      h: (R3 + pad) * 2
    };
    currentViewBox = { ...defaultViewBox };
    svg.setAttribute('viewBox', `${defaultViewBox.x} ${defaultViewBox.y} ${defaultViewBox.w} ${defaultViewBox.h}`);

    const R_inner = 105;
    const R_cardinal = 195;

    let svgHtml = '';

    // Defs: background glow
    svgHtml += `
      <defs>
        <radialGradient id="map-bg-glow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#8B5CF6" stop-opacity="0.08"/>
          <stop offset="60%" stop-color="#3B82F6" stop-opacity="0.03"/>
          <stop offset="100%" stop-color="#070A11" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <circle cx="0" cy="0" r="${R3 + 30}" fill="url(#map-bg-glow)" pointer-events="none"/>
    `;

    // Concentric orbital guide rings (3 orbits around Core: R_inner, R_cardinal, R3)
    svgHtml += `
      <circle cx="0" cy="0" r="${R_inner}" fill="none" class="map-guide-ring" stroke-dasharray="4 4" stroke-width="1"/>
      <circle cx="0" cy="0" r="${R_cardinal}" fill="none" class="map-guide-ring" stroke-dasharray="4 4" stroke-width="1.2"/>
      <circle cx="0" cy="0" r="${R3}" fill="none" class="map-guide-ring" stroke-dasharray="5 5" stroke-width="1.2"/>
      <circle cx="0" cy="0" r="${R3 - 24}" fill="none" class="map-guide-track" stroke-width="1"/>
      <circle cx="0" cy="0" r="${R3 + 24}" fill="none" class="map-guide-track" stroke-width="1"/>
    `;

    // Cardinal spokes and markers
    svgHtml += `
      <line x1="0" y1="${-R3 - 48}" x2="0" y2="${R3 + 48}" class="map-cardinal-spoke" stroke-width="1" stroke-dasharray="2 3"/>
      <line x1="${-R3 - 48}" y1="0" x2="${R3 + 48}" y2="0" class="map-cardinal-spoke" stroke-width="1" stroke-dasharray="2 3"/>
      <text x="0" y="${-R3 - 54}" text-anchor="middle" dominant-baseline="central" class="map-compass-marker" font-family="monospace" font-size="11" font-weight="bold">N</text>
      <text x="${R3 + 54}" y="0" text-anchor="middle" dominant-baseline="central" class="map-compass-marker" font-family="monospace" font-size="11" font-weight="bold">E</text>
      <text x="0" y="${R3 + 54}" text-anchor="middle" dominant-baseline="central" class="map-compass-marker" font-family="monospace" font-size="11" font-weight="bold">S</text>
      <text x="${-R3 - 54}" y="0" text-anchor="middle" dominant-baseline="central" class="map-compass-marker" font-family="monospace" font-size="11" font-weight="bold">W</text>
    `;

    // Core aura, 120° Y-spokes to comms trio (210°, 330°, 90°), and primary comms halos
    const nucleusSlugs = layout.nucleus || ["wun", "chat", "meet"];
    const nucleusAngles = [210, 330, 90];
    const spokeRStart = 32;
    const spokeREnd = R_inner - 24;
    svgHtml += `<g pointer-events="none">`;
    svgHtml += `<circle cx="0" cy="0" r="32" fill="none" class="map-core-aura" stroke-width="1.25" stroke-dasharray="3 3"/>`;
    nucleusAngles.forEach(angleDeg => {
      const rad = angleDeg * Math.PI / 180;
      const x1 = Math.round(spokeRStart * Math.cos(rad) * 10) / 10;
      const y1 = Math.round(spokeRStart * Math.sin(rad) * 10) / 10;
      const x2 = Math.round(spokeREnd * Math.cos(rad) * 10) / 10;
      const y2 = Math.round(spokeREnd * Math.sin(rad) * 10) / 10;
      const hx = Math.round(R_inner * Math.cos(rad) * 10) / 10;
      const hy = Math.round(R_inner * Math.sin(rad) * 10) / 10;
      svgHtml += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="map-core-spoke" stroke-width="1.5"/>`;
      svgHtml += `<circle cx="${hx}" cy="${hy}" r="26" fill="none" class="map-nucleus-halo" stroke-width="1.25" stroke-dasharray="3 2"/>`;
    });
    svgHtml += `</g>`;

    // Subtle 12-Sign Zodiac Backdrop Wheel on Cardinal Creativity Orbit (R_cardinal = 195)
    // Pure geometric 24x24 SVG paths (no Unicode zodiac characters) in astronomical counter-clockwise order.
    const ZODIAC_PATHS = {
      aries: 'M12 20V10C12 6.5 9.8 4.5 7.5 4.5C5.2 4.5 4 6.2 4 8M12 10C12 6.5 14.2 4.5 16.5 4.5C18.8 4.5 20 6.2 20 8',
      taurus: 'M6 4.5C6 7.5 8.5 9.5 12 9.5C15.5 9.5 18 7.5 18 4.5M12 9.5A5 5 0 1 0 12 19.5A5 5 0 1 0 12 9.5',
      gemini: 'M5 5.5C8.5 7 15.5 7 19 5.5M5 18.5C8.5 17 15.5 17 19 18.5M9 6.5V17.5M15 6.5V17.5',
      cancer: 'M7.5 6.5A2.5 2.5 0 1 0 7.5 11.5A2.5 2.5 0 1 0 7.5 6.5M7.5 6.5C12.5 5 17.5 6.5 19.5 10.5M16.5 17.5A2.5 2.5 0 1 0 16.5 12.5A2.5 2.5 0 1 0 16.5 17.5M16.5 17.5C11.5 19 6.5 17.5 4.5 13.5',
      leo: 'M7.5 12A2.5 2.5 0 1 0 7.5 17A2.5 2.5 0 1 0 7.5 12M9.2 12.6C8.5 7.5 11 5 14 5C17 5 18.5 7.5 17 11.5L15.2 15.8C14.5 17.5 15.5 19 17.2 19C18.3 19 19.2 18.3 19.5 17.2',
      virgo: 'M4.5 6.5V16.5M4.5 9.5C4.5 7 6.5 6 8 6C9.5 6 10.5 7.2 10.5 9.5V16.5M10.5 9.5C10.5 7 12.5 6 14 6C15.5 6 16.5 7.2 16.5 9.5V15.5C16.5 17.5 17.8 19 19.5 19M16.5 9.5C18.5 8.5 20 10 19.5 12.5C19 15 16.5 17.5 13.5 19',
      libra: 'M4.5 18H19.5M4.5 14H9.1A3.8 3.8 0 1 1 14.9 14H19.5',
      scorpio: 'M4.5 6.5V16.5M4.5 9.5C4.5 7 6.5 6 8 6C9.5 6 10.5 7.2 10.5 9.5V16.5M10.5 9.5C10.5 7 12.5 6 14 6C15.5 6 16.5 7.2 16.5 9.5V16C16.5 17.8 18 18.2 19.8 16.4M17.5 16.2L19.8 16.4L19.6 18.7',
      sagittarius: 'M5.5 18.5L18.5 5.5M12.5 5.5H18.5V11.5M7 12L12 17',
      capricorn: 'M4.5 6.5L8.5 16L12 7C13 5.5 15 6 15 8.5V15.5C15 18 17 19 18.8 18C20.2 17.2 20.2 14.8 18.5 13.8C16.8 12.8 14.8 14.2 13.8 16.5C13 18.2 11.5 19.2 9.5 19.5',
      aquarius: 'M4 9.5L7.2 6.8L10.4 9.5L13.6 6.8L16.8 9.5L20 6.8M4 16.5L7.2 13.8L10.4 16.5L13.6 13.8L16.8 16.5L20 13.8',
      pisces: 'M6.5 5C9.8 8.5 9.8 15.5 6.5 19M17.5 5C14.2 8.5 14.2 15.5 17.5 19M5 12H19',
    };
    const ZODIAC_WHEEL = [
      { id: 'aries', angle: 0, cardinal: true },
      { id: 'taurus', angle: 330, cardinal: false },
      { id: 'gemini', angle: 300, cardinal: false },
      { id: 'cancer', angle: 270, cardinal: true },
      { id: 'leo', angle: 240, cardinal: false },
      { id: 'virgo', angle: 210, cardinal: false },
      { id: 'libra', angle: 180, cardinal: true },
      { id: 'scorpio', angle: 150, cardinal: false },
      { id: 'sagittarius', angle: 120, cardinal: false },
      { id: 'capricorn', angle: 90, cardinal: true },
      { id: 'aquarius', angle: 60, cardinal: false },
      { id: 'pisces', angle: 30, cardinal: false },
    ];
    svgHtml += `<g class="map-zodiac-wheel" pointer-events="none">`;
    // 12 house-cusp radial degree ticks along R_cardinal (15° offset between stations)
    for (let i = 0; i < 12; i++) {
      const tickRad = ((15 + i * 30) * Math.PI) / 180;
      const tx1 = Math.round((R_cardinal - 5) * Math.cos(tickRad) * 10) / 10;
      const ty1 = Math.round((R_cardinal - 5) * Math.sin(tickRad) * 10) / 10;
      const tx2 = Math.round((R_cardinal + 5) * Math.cos(tickRad) * 10) / 10;
      const ty2 = Math.round((R_cardinal + 5) * Math.sin(tickRad) * 10) / 10;
      svgHtml += `<line x1="${tx1}" y1="${ty1}" x2="${tx2}" y2="${ty2}" class="map-zodiac-tick" stroke-width="1"/>`;
    }
    ZODIAC_WHEEL.forEach(sign => {
      const pathD = ZODIAC_PATHS[sign.id];
      if (sign.cardinal) {
        // Miniature outboard cardinal crest (r = 9, 10x10 glyph) at R_cardinal + 32 (227px),
        // offset slightly on South 90° so it clears iyou_clar's bottom label cleanly.
        const crestAngle = sign.angle === 90 ? 80 : sign.angle;
        const rad = (crestAngle * Math.PI) / 180;
        const crestOrbit = R_cardinal + 32;
        const cx = Math.round(crestOrbit * Math.cos(rad) * 10) / 10;
        const cy = Math.round(crestOrbit * Math.sin(rad) * 10) / 10;
        svgHtml += `
          <g data-zodiac-sign="${sign.id}">
            <circle cx="${cx}" cy="${cy}" r="9" class="map-zodiac-medallion" stroke-width="0.9" stroke-dasharray="2 1.8"/>
            <svg x="${Math.round((cx - 5) * 10) / 10}" y="${Math.round((cy - 5) * 10) / 10}" width="10" height="10" viewBox="0 0 24 24" class="map-zodiac-glyph">
              <path d="${pathD}" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </g>
        `;
      } else {
        const rad = (sign.angle * Math.PI) / 180;
        const mx = Math.round(R_cardinal * Math.cos(rad) * 10) / 10;
        const my = Math.round(R_cardinal * Math.sin(rad) * 10) / 10;
        const inX1 = Math.round((R_cardinal - 17) * Math.cos(rad) * 10) / 10;
        const inY1 = Math.round((R_cardinal - 17) * Math.sin(rad) * 10) / 10;
        const inX2 = Math.round((R_cardinal - 13.5) * Math.cos(rad) * 10) / 10;
        const inY2 = Math.round((R_cardinal - 13.5) * Math.sin(rad) * 10) / 10;
        const outX1 = Math.round((R_cardinal + 13.5) * Math.cos(rad) * 10) / 10;
        const outY1 = Math.round((R_cardinal + 13.5) * Math.sin(rad) * 10) / 10;
        const outX2 = Math.round((R_cardinal + 17) * Math.cos(rad) * 10) / 10;
        const outY2 = Math.round((R_cardinal + 17) * Math.sin(rad) * 10) / 10;
        svgHtml += `
          <g data-zodiac-sign="${sign.id}">
            <line x1="${inX1}" y1="${inY1}" x2="${inX2}" y2="${inY2}" class="map-zodiac-tick" stroke-width="0.9"/>
            <line x1="${outX1}" y1="${outY1}" x2="${outX2}" y2="${outY2}" class="map-zodiac-tick" stroke-width="0.9"/>
            <circle cx="${mx}" cy="${my}" r="13" class="map-zodiac-medallion" stroke-width="1" stroke-dasharray="2.5 2"/>
            <svg x="${Math.round((mx - 7) * 10) / 10}" y="${Math.round((my - 7) * 10) / 10}" width="14" height="14" viewBox="0 0 24 24" class="map-zodiac-glyph">
              <path d="${pathD}" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </g>
        `;
      }
    });
    svgHtml += `</g>`;

    // Orbital ring caption metadata preserved for a future ecosystem settings toggle.
    // Disabled by default (SHOW_MAP_RING_CAPTIONS = false) to avoid colliding with
    // the YOU ARE HERE beacon and the 12-sign zodiac backdrop wheel.
    const SHOW_MAP_RING_CAPTIONS = false;
    const MAP_RING_CAPTIONS = [
      { id: 'inner', radius: R_inner, angle: 240, rotation: -30, fontSize: 7, letterSpacing: 1.4, label: 'CORE · COMMS &amp; SERVICES' },
      { id: 'cardinal', radius: 168, angle: 240, rotation: -30, fontSize: 7.5, letterSpacing: 1.5, label: 'CARDINAL CREATIVITY' },
      { id: 'outer', radius: R3, angle: 240, rotation: -30, fontSize: 7.5, letterSpacing: 1.5, label: 'FEDERATION MESH' },
    ];
    if (SHOW_MAP_RING_CAPTIONS || Boolean(window.IYOU_MAP_SHOW_RING_LABELS)) {
      MAP_RING_CAPTIONS.forEach(cap => {
        const rad = (cap.angle * Math.PI) / 180;
        const cx = Math.round(cap.radius * Math.cos(rad) * 10) / 10;
        const cy = Math.round(cap.radius * Math.sin(rad) * 10) / 10;
        svgHtml += `<text x="${cx}" y="${cy}" transform="rotate(${cap.rotation} ${cx} ${cy})" text-anchor="middle" dominant-baseline="central" class="map-ring-caption" font-family="monospace" font-size="${cap.fontSize}" font-weight="600" letter-spacing="${cap.letterSpacing}">${cap.label}</text>`;
      });
    }

    function makeNodeMarkup(slug, x, y, rNode) {
      nodeCoords[slug] = { x, y, r: rNode };
      const meta = getEcosystemRegistry()[slug] || {};
      const status = meta.status || 'DEV_WIP';
      const colorHex = meta.color_hex || '#8B5CF6';
      const isCurrent = (slug === CURRENT_APP_SLUG);
      const isBeta = (status === 'BETA');
      const isLive = (status === 'ACTIVE' || status === 'BETA');

      let nodeMarkup = `
        <g class="map-node group cursor-pointer transition-opacity duration-200"
           data-slug="${slug}"
           data-status="${status}"
           onclick="handleMapNodeClick('${slug}', event)"
           onmouseenter="handleMapNodeMouseEnter('${slug}', ${x}, ${y}, event)"
           onmouseleave="handleMapNodeMouseLeave()">
      `;

      if (isCurrent) {
        nodeMarkup += `
          <circle cx="${x}" cy="${y}" r="${rNode + 9}" fill="none" stroke="${colorHex}" stroke-width="2" class="animate-ping" opacity="0.6"/>
          <circle cx="${x}" cy="${y}" r="${rNode + 5}" fill="none" stroke="${colorHex}" stroke-width="1.5" opacity="0.9"/>
          <text x="${x}" y="${y - rNode - 8}" text-anchor="middle" fill="${colorHex}" font-size="7" font-family="monospace" font-weight="bold" letter-spacing="1">YOU ARE HERE</text>
        `;
      }

      const strokeColor = isLive ? colorHex : 'rgba(148, 163, 184, 0.4)';
      const strokeDash = isBeta ? 'stroke-dasharray="3 3"' : '';
      const strokeWidth = (status === 'ACTIVE') ? '2.5' : '1.8';
      const baseOpacity = isLive ? '1.0' : '0.65';

      nodeMarkup += `
        <circle cx="${x}" cy="${y}" r="${rNode}"
                fill="#0f172a"
                stroke="${strokeColor}"
                stroke-width="${strokeWidth}"
                ${strokeDash}
                opacity="${baseOpacity}"
                class="transition-transform duration-200 group-hover:scale-110"
                style="transform-origin: ${x}px ${y}px;"/>
        <circle cx="${x}" cy="${y}" r="${rNode - 1.5}"
                fill="#0f172a"
                stroke="rgba(255,255,255,0.14)"
                stroke-width="1"/>
        <clipPath id="map-clip-${slug}">
          <circle cx="${x}" cy="${y}" r="${rNode - 2}"/>
        </clipPath>
      `;

      if (meta.logo_data_uri) {
        nodeMarkup += `
          <image href="${meta.logo_data_uri}"
                 x="${x - rNode + 2}" y="${y - rNode + 2}"
                 width="${(rNode - 2) * 2}" height="${(rNode - 2) * 2}"
                 clip-path="url(#map-clip-${slug})"
                 preserveAspectRatio="xMidYMid slice"
                 class="transition-transform duration-200 group-hover:scale-110"
                 style="transform-origin: ${x}px ${y}px;"/>
        `;
      } else {
        nodeMarkup += `
          <g clip-path="url(#map-clip-${slug})">
            <rect x="${x - rNode}" y="${y - rNode}" width="${rNode * 2}" height="${rNode * 2}" fill="${colorHex}" fill-opacity="0.25"/>
            <text x="${x}" y="${y + 3.5}" text-anchor="middle" dominant-baseline="central" fill="${colorHex}" font-size="${rNode > 20 ? 10.5 : 9}" font-family="monospace" font-weight="bold">${slug.slice(0, 3).toUpperCase()}</text>
          </g>
        `;
      }

      if (isBeta) {
        nodeMarkup += `
          <rect x="${x + rNode - 11}" y="${y - rNode - 2}" width="18" height="9" rx="3" fill="#F97316" fill-opacity="0.95"/>
          <text x="${x + rNode - 2}" y="${y - rNode + 4.5}" text-anchor="middle" dominant-baseline="central" fill="#FFFFFF" font-size="6.5" font-family="monospace" font-weight="bold">BETA</text>
        `;
      }

      const labelClass = isLive ? 'map-node-label-live' : 'map-node-label-incubating';
      nodeMarkup += `
        <text x="${x}" y="${y + rNode + 11}" text-anchor="middle" font-size="${rNode > 20 ? 9 : 8}" font-family="monospace" font-weight="600" letter-spacing="0.3" class="select-none pointer-events-none ${labelClass}">iyou_${slug}</text>
        </g>
      `;
      return nodeMarkup;
    }

    // 0. Core Hub: iyou_link at (0, 0) (r = 26 hero badge)
    svgHtml += makeNodeMarkup(coreSlug, 0, 0, 26);

    // 1. Unified 6-Node Inner Orbit (R_inner = 105):
    //    - Primary Comms Trio (wun 210°, chat 330°, meet 90°) with Y-spokes to Core
    //    - Interleaved Services Trio (poly 270°, name 150°, hive 30°) in the 60° gaps
    nucleusSlugs.forEach((slug, idx) => {
      const angleDeg = nucleusAngles[idx % nucleusAngles.length];
      const rad = angleDeg * Math.PI / 180;
      const x = Math.round(R_inner * Math.cos(rad) * 10) / 10;
      const y = Math.round(R_inner * Math.sin(rad) * 10) / 10;
      svgHtml += makeNodeMarkup(slug, x, y, 22);
    });

    const ring1Slugs = layout.ring1 || ["poly", "name", "hive"];
    const ring1Angles = [270, 150, 30];
    ring1Slugs.forEach((slug, idx) => {
      const angleDeg = ring1Angles[idx % ring1Angles.length];
      const rad = angleDeg * Math.PI / 180;
      const x = Math.round(R_inner * Math.cos(rad) * 10) / 10;
      const y = Math.round(R_inner * Math.sin(rad) * 10) / 10;
      svgHtml += makeNodeMarkup(slug, x, y, 22);
    });

    // 2. Cardinal Creativity Cross (R_cardinal = 195: show, hear, clar, muse)
    const ring2Config = layout.ring2 || {};
    Object.keys(ring2Config).forEach(cardinalKey => {
      const item = ring2Config[cardinalKey];
      const slug = item.slug;
      const angleDeg = item.angle;
      const rad = angleDeg * Math.PI / 180;
      const x = Math.round(R_cardinal * Math.cos(rad) * 10) / 10;
      const y = Math.round(R_cardinal * Math.sin(rad) * 10) / 10;
      svgHtml += makeNodeMarkup(slug, x, y, 22);
    });

    // 3. Outer Federation Mesh (16+ nodes with staggered dual-track offset ±24px)
    ring3Slugs.forEach((slug, idx) => {
      const angleDeg = -90 + ((idx + 0.5) * 360 / ring3Count);
      const rStaggered = (idx % 2 === 0) ? (R3 - 24) : (R3 + 24);
      const rad = angleDeg * Math.PI / 180;
      const x = Math.round(rStaggered * Math.cos(rad) * 10) / 10;
      const y = Math.round(rStaggered * Math.sin(rad) * 10) / 10;
      svgHtml += makeNodeMarkup(slug, x, y, 19);
    });

    // Selection Ring Layer
    svgHtml += `<g id="map-selection-layer" pointer-events="none"></g>`;

    svg.innerHTML = svgHtml;
    updateMapFilters();
    updateNodeInspector(selectedSlug);
    updateSelectionRing(selectedSlug, false);
  }

  function updateNodeInspectorEnclave(enclaveSlug) {
    const meta = (getEnclaveRegistry() && getEnclaveRegistry()[enclaveSlug]) || {};
    selectedNode = { type: 'enclave', slug: enclaveSlug };
    selectedSlug = enclaveSlug;

    const emblemEl = document.getElementById('inspector-emblem');
    const slugEl = document.getElementById('inspector-slug');
    const badgeEl = document.getElementById('inspector-status-badge');
    const descEl = document.getElementById('inspector-descriptor');
    const missionEl = document.getElementById('inspector-mission');
    const actionBtn = document.getElementById('inspector-action-btn');
    const actionLabel = document.getElementById('inspector-action-label');
    const actionIcon = document.getElementById('inspector-action-icon');

    if (emblemEl) {
      if (meta.logo_data_uri) {
        emblemEl.innerHTML = `<img src="${meta.logo_data_uri}" alt="${enclaveSlug}" class="w-full h-full object-cover"/>`;
      } else if (enclaveSlug === 'home') {
        emblemEl.innerHTML = `<div class="w-full h-full flex items-center justify-center font-bold text-xs text-emerald-400 bg-emerald-500/20">🏠</div>`;
      } else {
        emblemEl.innerHTML = `<div class="w-full h-full flex items-center justify-center font-bold text-xs text-cyan-400 bg-cyan-500/20">📱</div>`;
      }
    }

    if (slugEl) slugEl.textContent = meta.name || `iyou_${enclaveSlug}`;

    if (descEl) {
      descEl.textContent = meta.descriptor || (enclaveSlug === 'home' ? 'DESKTOP ENCLAVE' : 'POCKET ENCLAVE');
      descEl.style.color = (enclaveSlug === 'home') ? '#10B981' : '#38BDF8';
    }

    if (missionEl) {
      missionEl.textContent = meta.mission || '';
    }

    if (enclaveSlug === 'home') {
      if (badgeEl) {
        if (isBridgeConnected) {
          badgeEl.textContent = 'BRIDGE ACTIVE :9001';
          badgeEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 dark:bg-emerald-100 dark:text-emerald-700 dark:border-emerald-300';
        } else {
          badgeEl.textContent = 'OFFLINE / INSTALL';
          badgeEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-slate-700/50 text-slate-400 border border-slate-600/30 dark:bg-slate-200 dark:text-slate-700 dark:border-slate-300';
        }
      }
      if (actionBtn && actionLabel && actionIcon) {
        actionLabel.textContent = isBridgeConnected ? 'Download / Update' : 'Get Desktop Enclave';
        actionIcon.textContent = '↗';
        actionBtn.className = 'px-3 py-1.5 rounded-lg font-mono text-xs font-bold transition shadow-md cursor-pointer flex items-center gap-1.5 bg-emerald-600 hover:bg-emerald-500 text-white';
      }
    } else {
      if (badgeEl) {
        badgeEl.textContent = 'iOS & ANDROID';
        badgeEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 dark:bg-cyan-100 dark:text-cyan-700 dark:border-cyan-300';
      }
      if (actionBtn && actionLabel && actionIcon) {
        actionLabel.textContent = 'Get Pocket Enclave';
        actionIcon.textContent = '↗';
        actionBtn.className = 'px-3 py-1.5 rounded-lg font-mono text-xs font-bold transition shadow-md cursor-pointer flex items-center gap-1.5 bg-cyan-600 hover:bg-cyan-500 text-white';
      }
    }
  }

  function updateNodeInspector(slug) {
    if (slug === 'home' || slug === 'mobile') {
      return updateNodeInspectorEnclave(slug);
    }
    const meta = getEcosystemRegistry()[slug];
    if (!meta) return;

    selectedNode = { type: 'app', slug: slug };
    selectedSlug = slug;
    const emblemEl = document.getElementById('inspector-emblem');
    const slugEl = document.getElementById('inspector-slug');
    const badgeEl = document.getElementById('inspector-status-badge');
    const descEl = document.getElementById('inspector-descriptor');
    const missionEl = document.getElementById('inspector-mission');
    const actionBtn = document.getElementById('inspector-action-btn');
    const actionLabel = document.getElementById('inspector-action-label');
    const actionIcon = document.getElementById('inspector-action-icon');

    const colorHex = meta.color_hex || '#8B5CF6';
    const status = meta.status || 'DEV_WIP';
    const isLive = (status === 'ACTIVE' || status === 'BETA');

    if (emblemEl) {
      if (meta.logo_data_uri) {
        emblemEl.innerHTML = `<img src="${meta.logo_data_uri}" alt="${slug}" class="w-full h-full object-cover"/>`;
      } else {
        emblemEl.innerHTML = `<div class="w-full h-full flex items-center justify-center font-bold text-[10px]" style="background-color: ${colorHex}33; color: ${colorHex};">${slug.slice(0, 3).toUpperCase()}</div>`;
      }
    }

    if (slugEl) slugEl.textContent = `iyou_${slug}`;

    if (badgeEl) {
      badgeEl.textContent = status;
      if (status === 'ACTIVE') {
        badgeEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 dark:bg-emerald-100 dark:text-emerald-700 dark:border-emerald-300';
      } else if (status === 'BETA') {
        badgeEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-orange-500/20 text-orange-400 border border-orange-500/30 dark:bg-orange-100 dark:text-orange-700 dark:border-orange-300';
      } else if (status === 'INCUBATING') {
        badgeEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-teal-500/20 text-teal-400 border border-teal-500/30 dark:bg-teal-100 dark:text-teal-700 dark:border-teal-300';
      } else {
        badgeEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-slate-700/50 text-slate-400 border border-slate-600/30 dark:bg-slate-200 dark:text-slate-700 dark:border-slate-300';
      }
    }

    if (descEl) {
      descEl.textContent = meta.descriptor || slug.toUpperCase();
      descEl.style.color = colorHex;
    }

    if (missionEl) {
      missionEl.textContent = meta.mission || '';
    }

    if (actionBtn && actionLabel && actionIcon) {
      if (isLive) {
        actionLabel.textContent = 'Launch App';
        actionIcon.textContent = '↗';
        actionBtn.className = 'px-3 py-1.5 rounded-lg font-mono text-xs font-bold transition shadow-md cursor-pointer flex items-center gap-1.5 bg-violet-600 hover:bg-violet-500 text-white';
      } else {
        actionLabel.textContent = 'View Status';
        actionIcon.textContent = '🛠️';
        actionBtn.className = 'px-3 py-1.5 rounded-lg font-mono text-xs font-bold transition shadow-md cursor-pointer flex items-center gap-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 dark:bg-slate-200 dark:hover:bg-slate-300 dark:text-slate-800 dark:border-slate-300';
      }
    }
  }

  function updateSelectionRing(slug, isPreview) {
    const layer = document.getElementById('map-selection-layer');
    if (!layer) return;
    if (!slug || slug === 'home' || slug === 'mobile') {
      layer.innerHTML = '';
      return;
    }
    const coords = nodeCoords[slug];
    if (!coords) {
      layer.innerHTML = '';
      return;
    }
    const meta = getEcosystemRegistry()[slug] || {};
    const colorHex = meta.color_hex || '#8B5CF6';
    const r = coords.r + 5;
    const strokeDash = isPreview ? 'stroke-dasharray="3 3"' : '';
    const opacity = isPreview ? '0.7' : '1.0';
    layer.innerHTML = `
      <circle cx="${coords.x}" cy="${coords.y}" r="${r + 4}" fill="none" stroke="${colorHex}" stroke-width="1.5" opacity="0.35" class="animate-ping"/>
      <circle cx="${coords.x}" cy="${coords.y}" r="${r}" fill="none" stroke="${colorHex}" stroke-width="2.2" ${strokeDash} opacity="${opacity}"/>
    `;
  }

  function handleMapNodeMouseEnter(slug, x, y, e) {
    showMapTooltip(slug, x, y, e);
    selectedNode = { type: 'app', slug: slug };
    selectedSlug = slug;
    updateNodeInspector(slug);
    updateSelectionRing(slug, true);
    updateEnclavePillHighlights(null);
  }

  function handleMapNodeMouseLeave() {
    hideMapTooltip();
    if (lockedNode) {
      selectedNode = { ...lockedNode };
      selectedSlug = lockedNode.slug;
      if (lockedNode.type === 'enclave') {
        updateNodeInspectorEnclave(lockedNode.slug);
        updateSelectionRing(null, false);
        updateEnclavePillHighlights(lockedNode.slug);
      } else {
        updateNodeInspector(lockedNode.slug);
        updateSelectionRing(lockedNode.slug, false);
        updateEnclavePillHighlights(null);
      }
    }
  }

  function getScopedSatelliteUrl(slug) {
    const meta = getEcosystemRegistry()[slug];
    if (!meta) return 'https://' + slug + '.iyou.me';
    let targetUrl = meta.url;
    try {
      const host = window.location.hostname.toLowerCase();
      const match = host.match(/^([a-z0-9-]+(?:\\.[a-z0-9-]+)*)\\.(?:[a-z0-9_-]+)\\.iyou\\.me$/);
      if (match) {
        const scope = match[1];
        const reserved = ['api', 'admin', 'ws', 'relay', 'localhost', '127.0.0.1', 'auth', 'media', 'static', 'blossom'];
        if (!reserved.includes(scope) && slug !== 'idp' && slug !== 'dev') {
          targetUrl = 'https://' + scope + '.' + slug + '.iyou.me/';
        }
      }
    } catch (err) {}
    return targetUrl;
  }

  function executeSatelliteAction(slug, e) {
    if (e) e.stopPropagation();
    const meta = getEcosystemRegistry()[slug];
    if (!meta) return;

    if (meta.status === 'ACTIVE' || meta.status === 'BETA') {
      window.location.href = getScopedSatelliteUrl(slug);
    } else {
      openEcosystemModal(slug, e);
    }
  }

  function handleMapNodeClick(slug, e) {
    if (e) e.stopPropagation();
    // A pan (drag > 4px) retargets the click to the SVG; never select a node.
    if (didDrag) { didDrag = false; return; }
    // Clicking any satellite node clears the Gatehouse enclave selection so
    // mouseleave restores this node instead of reverting to home / mobile.
    if (lockedNode && lockedNode.type === 'app' && lockedNode.slug === slug) {
      executeSatelliteAction(slug, e);
    } else {
      lockedNode = { type: 'app', slug: slug };
      selectedNode = { type: 'app', slug: slug };
      lockedSlug = slug;
      selectedSlug = slug;
      updateNodeInspector(slug);
      updateSelectionRing(slug, false);
      updateEnclavePillHighlights(null);
    }
  }

  function handleInspectorActionClick(e) {
    if (e) e.stopPropagation();
    if (selectedNode && selectedNode.type === 'enclave') {
      executeEnclaveAction(selectedNode.slug, e);
    } else {
      executeSatelliteAction(selectedSlug, e);
    }
  }

  /* Pan & Pinch-to-Zoom Direct ViewBox Mutation */
  let _panZoomInitialized = false;
  function initMapPanZoomOnce() {
    if (_panZoomInitialized) return;
    const container = document.getElementById('iyou-map-canvas-container');
    const svg = document.getElementById('iyou-map-svg');
    if (!container || !svg) return;
    _panZoomInitialized = true;

    let isPointerDown = false;
    let hasCapturedPointer = false;
    let startPoint = { x: 0, y: 0 };
    let startViewBox = { ...currentViewBox };
    const minVbSize = defaultViewBox.w / 2.5; // Max zoom: 2.5x
    const maxVbSize = defaultViewBox.w / 0.6; // Min zoom: 0.6x
    const maxPan = 800;

    const clamp = (val, min, max) => Math.max(min, Math.min(max, val));

    function clientToSvg(clientX, clientY) {
      const rect = svg.getBoundingClientRect();
      const renderedSize = Math.min(rect.width, rect.height) || 1;
      const offsetX = (rect.width - renderedSize) / 2;
      const offsetY = (rect.height - renderedSize) / 2;
      const normX = (clientX - rect.left - offsetX) / renderedSize;
      const normY = (clientY - rect.top - offsetY) / renderedSize;
      return {
        x: currentViewBox.x + normX * currentViewBox.w,
        y: currentViewBox.y + normY * currentViewBox.h,
        scale: currentViewBox.w / renderedSize,
        normX,
        normY
      };
    }

    /* Mouse / Pen Pointer Events (ignore touch pointers to avoid double-handling) */
    svg.addEventListener('pointerdown', (e) => {
      if (e.pointerType === 'touch') return;
      if (e.button !== 0) return;
      // Defer pointer capture until movement crosses the drag threshold.
      // Capturing on pointerdown makes desktop browsers (notably Safari)
      // retarget the subsequent click to <svg> instead of the clicked node.
      isPointerDown = true;
      hasCapturedPointer = false;
      didDrag = false;
      startPoint = { x: e.clientX, y: e.clientY };
      startViewBox = { ...currentViewBox };
    });

    svg.addEventListener('pointermove', (e) => {
      if (e.pointerType === 'touch') return;
      if (!isPointerDown) return;
      const dist = Math.hypot(e.clientX - startPoint.x, e.clientY - startPoint.y);
      if (dist <= 4) return;
      didDrag = true;
      if (!hasCapturedPointer) {
        try { svg.setPointerCapture(e.pointerId); } catch(err) {}
        hasCapturedPointer = true;
      }
      const rect = svg.getBoundingClientRect();
      const renderedSize = Math.min(rect.width, rect.height) || 1;
      const scale = startViewBox.w / renderedSize;
      const dx = (e.clientX - startPoint.x) * scale;
      const dy = (e.clientY - startPoint.y) * scale;
      currentViewBox.x = clamp(startViewBox.x - dx, -maxPan, maxPan - currentViewBox.w);
      currentViewBox.y = clamp(startViewBox.y - dy, -maxPan, maxPan - currentViewBox.h);
      svg.setAttribute('viewBox', `${currentViewBox.x} ${currentViewBox.y} ${currentViewBox.w} ${currentViewBox.h}`);
    });

    function endPointer(e) {
      if (e.pointerType === 'touch') return;
      if (hasCapturedPointer) {
        try { svg.releasePointerCapture(e.pointerId); } catch(err) {}
        hasCapturedPointer = false;
      }
      isPointerDown = false;
    }

    svg.addEventListener('pointerup', endPointer);
    svg.addEventListener('pointercancel', endPointer);

    svg.addEventListener('wheel', (e) => {
      e.preventDefault();
      const pt = clientToSvg(e.clientX, e.clientY);
      const zoomFactor = e.deltaY < 0 ? 0.9 : 1.1;
      const newW = clamp(currentViewBox.w * zoomFactor, minVbSize, maxVbSize);
      const newH = newW;
      currentViewBox.x = clamp(pt.x - pt.normX * newW, -maxPan, maxPan - newW);
      currentViewBox.y = clamp(pt.y - pt.normY * newH, -maxPan, maxPan - newH);
      currentViewBox.w = newW;
      currentViewBox.h = newH;
      svg.setAttribute('viewBox', `${currentViewBox.x} ${currentViewBox.y} ${currentViewBox.w} ${currentViewBox.h}`);
    }, { passive: false });

    /* Touch Pan & Pinch-Zoom */
    let gestureMode = "none";
    let panStartClient = { x: 0, y: 0 };
    let panStartVb = { x: 0, y: 0 };
    let pinchStartDist = 0;
    let pinchStartVb = { ...currentViewBox };
    let pinchWorldAnchor = { x: 0, y: 0 };

    svg.addEventListener('touchstart', (e) => {
      if (e.touches.length === 1) {
        gestureMode = "pan";
        const t0 = e.touches[0];
        panStartClient = { x: t0.clientX, y: t0.clientY };
        panStartVb = { x: currentViewBox.x, y: currentViewBox.y };
      } else if (e.touches.length === 2) {
        e.preventDefault();
        gestureMode = "pinch";
        const t0 = e.touches[0];
        const t1 = e.touches[1];
        pinchStartDist = Math.hypot(t1.clientX - t0.clientX, t1.clientY - t0.clientY);
        const mid0 = { x: (t0.clientX + t1.clientX) / 2, y: (t0.clientY + t1.clientY) / 2 };
        pinchWorldAnchor = clientToSvg(mid0.x, mid0.y);
        pinchStartVb = { ...currentViewBox };
      }
    }, { passive: false });

    svg.addEventListener('touchmove', (e) => {
      if (gestureMode === "pinch" && e.touches.length === 2) {
        e.preventDefault();
        const t0 = e.touches[0];
        const t1 = e.touches[1];
        const currDist = Math.hypot(t1.clientX - t0.clientX, t1.clientY - t0.clientY);
        const currMid = { x: (t0.clientX + t1.clientX) / 2, y: (t0.clientY + t1.clientY) / 2 };
        const midSvg = clientToSvg(currMid.x, currMid.y);
        const newW = clamp(pinchStartVb.w * (pinchStartDist / Math.max(10, currDist)), minVbSize, maxVbSize);
        const newH = newW;
        currentViewBox.x = clamp(pinchWorldAnchor.x - midSvg.normX * newW, -maxPan, maxPan - newW);
        currentViewBox.y = clamp(pinchWorldAnchor.y - midSvg.normY * newH, -maxPan, maxPan - newH);
        currentViewBox.w = newW;
        currentViewBox.h = newH;
        svg.setAttribute('viewBox', `${currentViewBox.x} ${currentViewBox.y} ${currentViewBox.w} ${currentViewBox.h}`);
      } else if (gestureMode === "pan" && e.touches.length === 1) {
        e.preventDefault();
        const t0 = e.touches[0];
        const rect = svg.getBoundingClientRect();
        const renderedSize = Math.min(rect.width, rect.height) || 1;
        const scale = currentViewBox.w / renderedSize;
        const dx = (t0.clientX - panStartClient.x) * scale;
        const dy = (t0.clientY - panStartClient.y) * scale;
        currentViewBox.x = clamp(panStartVb.x - dx, -maxPan, maxPan - currentViewBox.w);
        currentViewBox.y = clamp(panStartVb.y - dy, -maxPan, maxPan - currentViewBox.h);
        svg.setAttribute('viewBox', `${currentViewBox.x} ${currentViewBox.y} ${currentViewBox.w} ${currentViewBox.h}`);
      }
    }, { passive: false });

    function handleTouchEnd(e) {
      if (e.touches.length === 1) {
        gestureMode = "pan";
        panStartClient = { x: e.touches[0].clientX, y: e.touches[0].clientY };
        panStartVb = { x: currentViewBox.x, y: currentViewBox.y };
      } else if (e.touches.length === 0) {
        gestureMode = "none";
      }
    }

    svg.addEventListener('touchend', handleTouchEnd, { passive: true });
    svg.addEventListener('touchcancel', handleTouchEnd, { passive: true });
  }

  function resetMapView() {
    currentViewBox = { ...defaultViewBox };
    const svg = document.getElementById('iyou-map-svg');
    if (svg) {
      svg.setAttribute('viewBox', `${defaultViewBox.x} ${defaultViewBox.y} ${defaultViewBox.w} ${defaultViewBox.h}`);
    }
  }

  function showMapTooltip(slug, x, y, e) {
    const meta = getEcosystemRegistry()[slug];
    if (!meta) return;
    const tip = document.getElementById('iyou-map-tooltip');
    if (!tip) return;

    const pip = document.getElementById('map-tip-pip');
    const slugEl = document.getElementById('map-tip-slug');
    const statusEl = document.getElementById('map-tip-status');
    const descEl = document.getElementById('map-tip-desc');
    const missionEl = document.getElementById('map-tip-mission');
    const stackEl = document.getElementById('map-tip-stack');
    const actionEl = document.getElementById('map-tip-action');

    const colorHex = meta.color_hex || '#8B5CF6';
    const status = meta.status || 'DEV_WIP';
    const isLive = (status === 'ACTIVE' || status === 'BETA');

    if (pip) pip.style.backgroundColor = colorHex;
    if (slugEl) slugEl.textContent = `iyou_${slug}`;
    if (statusEl) {
      statusEl.textContent = status;
      if (status === 'ACTIVE') {
        statusEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 dark:bg-emerald-100 dark:text-emerald-700 dark:border-emerald-300';
      } else if (status === 'BETA') {
        statusEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-orange-500/20 text-orange-400 border border-orange-500/30 dark:bg-orange-100 dark:text-orange-700 dark:border-orange-300';
      } else {
        statusEl.className = 'px-1.5 py-0.2 rounded text-[9px] font-bold bg-slate-700/50 text-slate-400 border border-slate-600/30 dark:bg-slate-200 dark:text-slate-700 dark:border-slate-300';
      }
    }
    if (descEl) {
      descEl.textContent = meta.descriptor || slug.toUpperCase();
      descEl.style.color = colorHex;
    }
    if (missionEl) missionEl.textContent = meta.mission || '';
    if (stackEl) stackEl.textContent = meta.stack || 'Django / Python';
    if (actionEl) {
      actionEl.textContent = isLive ? 'Enter Satellite ↗' : 'Inspect Roadmap 🛠️';
      actionEl.style.color = colorHex;
    }

    tip.style.opacity = '1';
  }

  function hideMapTooltip() {
    const tip = document.getElementById('iyou-map-tooltip');
    if (tip) tip.style.opacity = '0';
  }

  let _drawerCloseTimer = null;

  function openMapDrawer(targetSlug) {
    const drawer = document.getElementById('iyou-ecosystem-map-drawer');
    const frame = document.getElementById('iyou-map-modal-frame');
    if (!drawer || !frame) return;

    if (_drawerCloseTimer) {
      clearTimeout(_drawerCloseTimer);
      _drawerCloseTimer = null;
    }

    drawer.classList.remove('hidden');

    const svg = document.getElementById('iyou-map-svg');
    if (svg && svg.children.length === 0) {
      renderEcosystemMap();
      initMapPanZoomOnce();
    }

    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        drawer.classList.remove('opacity-0', 'pointer-events-none');
        drawer.classList.add('opacity-100', 'pointer-events-auto');
        frame.classList.remove('translate-y-full');
        frame.classList.add('translate-y-0');
        drawer.setAttribute('aria-hidden', 'false');
      });
    });

    probeEnclaveBridge();

    const isEnclave = (targetSlug === 'home' || targetSlug === 'mobile');
    const effectiveSlug = (targetSlug && (getEcosystemRegistry()[targetSlug] || (getEnclaveRegistry() && getEnclaveRegistry()[targetSlug])))
      ? targetSlug
      : CURRENT_APP_SLUG;

    if (isEnclave) {
      lockedNode = { type: 'enclave', slug: targetSlug };
      selectedNode = { type: 'enclave', slug: targetSlug };
      lockedSlug = targetSlug;
      selectedSlug = targetSlug;
    } else {
      lockedNode = { type: 'app', slug: effectiveSlug };
      selectedNode = { type: 'app', slug: effectiveSlug };
      lockedSlug = effectiveSlug;
      selectedSlug = effectiveSlug;
    }

    if (isEnclave) {
      updateNodeInspectorEnclave(targetSlug);
      updateSelectionRing(null, false);
      updateEnclavePillHighlights(targetSlug);
    } else {
      updateNodeInspector(effectiveSlug);
      updateSelectionRing(effectiveSlug, false);
      updateEnclavePillHighlights(null);
    }
  }

  function openEcosystemMapDrawer(targetSlug) {
    openMapDrawer(targetSlug);
  }

  function closeMapDrawer(e) {
    if (e) e.stopPropagation();
    const drawer = document.getElementById('iyou-ecosystem-map-drawer');
    const frame = document.getElementById('iyou-map-modal-frame');
    if (!drawer || !frame) return;

    drawer.classList.remove('opacity-100', 'pointer-events-auto');
    drawer.classList.add('opacity-0', 'pointer-events-none');
    frame.classList.remove('translate-y-0');
    frame.classList.add('translate-y-full');
    drawer.setAttribute('aria-hidden', 'true');
    hideMapTooltip();

    if (_drawerCloseTimer) {
      clearTimeout(_drawerCloseTimer);
    }
    _drawerCloseTimer = setTimeout(() => {
      if (drawer.getAttribute('aria-hidden') === 'true') {
        drawer.classList.add('hidden');
      }
      _drawerCloseTimer = null;
    }, 320);
  }

  function toggleMapDrawer(e) {
    if (e) e.stopPropagation();
    const drawer = document.getElementById('iyou-ecosystem-map-drawer');
    if (!drawer) return;
    if (!drawer.classList.contains('hidden') && drawer.classList.contains('opacity-100')) {
      closeMapDrawer(e);
    } else {
      openMapDrawer();
    }
  }

  function handleMapDrawerBackdropClick(e) {
    if (e.target.id === 'iyou-ecosystem-map-drawer') {
      closeMapDrawer(e);
    }
  }

  function setMapCategory(cat) {
    currentMapCategory = cat;
    const chips = document.querySelectorAll('.map-cat-btn');
    chips.forEach(btn => {
      const bCat = btn.getAttribute('data-cat');
      if (bCat === cat) {
        btn.className = 'map-cat-btn px-2 py-0.5 rounded-full border bg-__COLOR__-500/20 text-__COLOR__-300 border-__COLOR__-500/50 dark:bg-__COLOR__-600 dark:text-white dark:border-__COLOR__-600 font-semibold transition cursor-pointer';
      } else {
        btn.className = 'map-cat-btn px-2 py-0.5 rounded-full border bg-slate-900/80 text-slate-400 border-slate-800 hover:text-white dark:bg-white dark:text-slate-600 dark:border-slate-300 dark:hover:text-slate-900 transition cursor-pointer';
      }
    });
    updateMapFilters();
  }

  function handleMapFilterChange(val) {
    updateMapFilters();
  }

  function updateMapFilters() {
    const input = document.getElementById('map-filter-input');
    const query = input ? (input.value || '').trim().toLowerCase() : '';
    const creativeSlugs = new Set(['show', 'hear', 'clar', 'muse', 'draw']);

    const nodes = document.querySelectorAll('.map-node');
    nodes.forEach(node => {
      const slug = node.getAttribute('data-slug');
      const meta = getEcosystemRegistry()[slug] || {};
      const status = meta.status || 'DEV_WIP';

      let matchCategory = true;
      if (currentMapCategory === 'live') {
        matchCategory = (status === 'ACTIVE' || status === 'BETA');
      } else if (currentMapCategory === 'creative') {
        matchCategory = creativeSlugs.has(slug);
      } else if (currentMapCategory === 'incubating') {
        matchCategory = (status === 'DEV_WIP' || status === 'INCUBATING');
      }

      let matchQuery = true;
      if (query) {
        const s = slug.toLowerCase();
        const d = (meta.descriptor || '').toLowerCase();
        const m = (meta.mission || '').toLowerCase();
        matchQuery = s.includes(query) || d.includes(query) || m.includes(query);
      }

      if (matchCategory && matchQuery) {
        node.style.opacity = (status === 'DEV_WIP' || status === 'INCUBATING') ? '0.65' : '1.0';
        node.style.pointerEvents = 'auto';
      } else {
        node.style.opacity = '0.16';
        node.style.pointerEvents = 'none';
      }
    });
  }

  function probeEnclaveBridge() {
    const dot = document.getElementById('map-enclave-dot');
    const port = document.getElementById('map-enclave-port');
    if (!dot) return;

    if (window.bridgeClient && window.bridgeClient.socket && window.bridgeClient.socket.readyState === 1) {
      isBridgeConnected = true;
      dot.className = 'w-1.5 h-1.5 rounded-full bg-emerald-400';
      if (port) port.textContent = ':9001 Live';
      if (selectedNode && selectedNode.type === 'enclave' && selectedNode.slug === 'home') {
        updateNodeInspectorEnclave('home');
      }
      return;
    }

    try {
      const wsUrl = (window.location && window.location.protocol === 'https:') ? 'wss://home.iyou.me:9001/' : 'ws://127.0.0.1:9001/';
      const ws = new WebSocket(wsUrl);
      ws.onopen = function() {
        isBridgeConnected = true;
        dot.className = 'w-1.5 h-1.5 rounded-full bg-emerald-400';
        if (port) port.textContent = ':9001 Live';
        if (selectedNode && selectedNode.type === 'enclave' && selectedNode.slug === 'home') {
          updateNodeInspectorEnclave('home');
        }
        try { ws.close(); } catch(e) {}
      };
      ws.onerror = function() {
        isBridgeConnected = false;
        dot.className = 'w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse';
        if (port) port.textContent = ':9001 Standby';
        if (selectedNode && selectedNode.type === 'enclave' && selectedNode.slug === 'home') {
          updateNodeInspectorEnclave('home');
        }
      };
    } catch(err) {
      isBridgeConnected = false;
      dot.className = 'w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse';
      if (port) port.textContent = ':9001 Standby';
      if (selectedNode && selectedNode.type === 'enclave' && selectedNode.slug === 'home') {
        updateNodeInspectorEnclave('home');
      }
    }
  }

  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' || e.key === 'Esc') {
      const interceptModal = document.getElementById('ecosystem-intercept-modal');
      if (interceptModal && !interceptModal.classList.contains('hidden')) {
        closeEcosystemModal();
        return;
      }
      closeMapDrawer();
      return;
    }
    if (e.key === 'm' || e.key === 'M') {
      const active = document.activeElement;
      const tag = active ? active.tagName.toLowerCase() : '';
      const isInput = tag === 'input' || tag === 'textarea' || tag === 'select' || (active && active.isContentEditable);
      if (!isInput) {
        toggleMapDrawer();
      }
    }
  });

  (function initMapDeepLinkAndAutoOpen() {
    try {
      const urlParams = new URLSearchParams(window.location.search);
      const deepLinkOpen = urlParams.get('map') === 'open' || window.location.hash === '#map';
      const focusSlug = (urlParams.get('focus') || '').trim().toLowerCase();

      if (deepLinkOpen) {
        setTimeout(function() {
          openMapDrawer(focusSlug || undefined);
          try { localStorage.setItem('iyou_ecosystem_map_seen', '1'); } catch(e) {}
        }, 120);

        urlParams.delete('map');
        urlParams.delete('focus');
        const cleanQuery = urlParams.toString();
        const cleanHash = window.location.hash === '#map' ? '' : window.location.hash;
        const cleanUrl = window.location.pathname + (cleanQuery ? '?' + cleanQuery : '') + cleanHash;
        window.history.replaceState({}, document.title, cleanUrl);
        return;
      }

      if (CURRENT_APP_SLUG === 'wun') {
        if (!localStorage.getItem('iyou_ecosystem_map_seen')) {
          setTimeout(function() {
            openMapDrawer();
            try { localStorage.setItem('iyou_ecosystem_map_seen', '1'); } catch(e) {}
          }, 450);
        }
      }
    } catch (err) {}
  })();

  window.openEcosystemModal = openEcosystemModal;
  window.closeEcosystemModal = closeEcosystemModal;
  window.handleModalBackdropClick = handleModalBackdropClick;
  window.openEcosystemBar = openEcosystemBar;
  window.closeEcosystemBar = closeEcosystemBar;
  window.toggleEcosystemBar = toggleEcosystemBar;
  window.openMapDrawer = openMapDrawer;
  window.openEcosystemMapDrawer = openEcosystemMapDrawer;
  window.closeMapDrawer = closeMapDrawer;
  window.toggleMapDrawer = toggleMapDrawer;
  window.handleMapDrawerBackdropClick = handleMapDrawerBackdropClick;
  window.resetMapView = resetMapView;
  window.setMapCategory = setMapCategory;
  window.handleMapFilterChange = handleMapFilterChange;
  window.handleMapNodeClick = handleMapNodeClick;
  window.handleInspectorActionClick = handleInspectorActionClick;
  window.getEcosystemRegistry = getEcosystemRegistry;
  window.getMapLayoutData = getMapLayoutData;
  window.getEnclaveRegistry = getEnclaveRegistry;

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
<!-- Persona Enclave Quick-Switcher Partial (RFC-007 / OMNI-IDENTITY-ENCLAVE-V1) -->
<div class="relative inline-block text-left font-mono"
     id="persona-switcher-container"
     data-account-tier="{% if request.session.account_tier != 'sovereign' or is_custodial %}managed{% else %}sovereign{% endif %}"
     data-session-did="{% firstof user_did current_session_did user.username %}"
     data-session-handle="{{ user_handle|default:'' }}"
     data-session-display-name="{% firstof user_display_label user_display_name '' %}"
     data-session-npub="{{ user_npub|default:'' }}"
     data-session-level="{{ active_persona_level|default:1 }}"
     data-idp-base-url="{% firstof idp_base_public_url IDP_BASE_PUBLIC_URL 'https://iyou.me' %}"
     data-link-base-url="{% firstof iyou_link_base_url IYOU_LINK_BASE_URL 'https://link.iyou.me' %}">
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
    {% if request.session.account_tier != "sovereign" or is_custodial %}
    <span class="w-2 h-2 rounded-full bg-amber-500 inline-block" id="active-persona-dot" title="Tier 1 Managed (did:web)"></span>
    {% else %}
    <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse inline-block" id="active-persona-dot" title="Sovereign Key Active"></span>
    {% endif %}
    <span class="sm:hidden text-xs leading-none" aria-hidden="true">🪪</span>
    <span id="active-persona-display-name" class="mesh-user-handle hidden sm:inline truncate max-w-[180px] font-mono text-xs font-medium text-slate-700 dark:text-slate-200">
      {% if user_handle %}@{{ user_handle }}{% elif user_display_label %}{{ user_display_label|truncatechars:18 }}{% elif user_did %}{{ user_did|truncatechars:18 }}{% else %}Sovereign Key{% endif %}
    </span>
    {% if request.session.account_tier != "sovereign" or is_custodial %}
    <span class="text-[10px] px-1 py-0.5 rounded font-bold transition-colors duration-150 bg-amber-100 dark:bg-amber-950/80 text-amber-700 dark:text-amber-300" id="active-persona-level" title="Tier 1 Managed (did:web)">T1</span>
    {% else %}
    <span class="text-[10px] px-1 py-0.5 rounded font-bold transition-colors duration-150 {% if active_persona_level == 1 or not active_persona_level %}bg-violet-100 dark:bg-violet-950/80 text-violet-700 dark:text-violet-300{% else %}bg-amber-100 dark:bg-amber-950/80 text-amber-700 dark:text-amber-300{% endif %}" id="active-persona-level" title="Sovereign Persona">L{{ active_persona_level|default:1 }}</span>
    {% endif %}
    <svg class="w-3.5 h-3.5 text-slate-400 transition-transform duration-200" id="persona-chevron" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
    </svg>
  </button>

  <!-- Flyout Menu -->
  <div
    id="persona-switcher-dropdown"
    class="hidden absolute right-0 mt-2 w-80 max-w-[calc(100vw-1rem)] rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-2xl z-50 overflow-hidden"
  >
    <!-- Signed-In Identity Card -->
    <div class="px-3 py-2.5 border-b border-slate-200 dark:border-slate-800 bg-violet-50/50 dark:bg-violet-950/20">
      <div class="text-[10px] uppercase font-bold tracking-wider text-slate-400 mb-1">Signed-In Identity</div>

      <!-- Optional Human Handle & NIP-05 (hidden when empty; unhidden live by meshProfileSync) -->
      <div id="persona-identity-handle" class="mesh-user-handle text-xs font-mono font-bold text-slate-900 dark:text-slate-100 truncate {% if not user_handle %}hidden{% endif %}">{% if user_handle %}@{{ user_handle }}{% endif %}</div>
      <div id="persona-identity-nip05" class="text-[10px] font-mono text-slate-500 dark:text-slate-400 truncate mb-1.5 {% if not user_nip05 %}hidden{% endif %}">{% if user_nip05 %}{{ user_nip05 }}{% endif %}</div>

      <!-- Root DID Row -->
      <div class="text-[9px] uppercase font-bold tracking-wider text-slate-400 mt-1">Root DID</div>
      <div id="persona-identity-did" class="break-all text-[11px] font-mono text-slate-800 dark:text-slate-100">
        {% firstof user_did current_session_did user.username %}
      </div>
      <div class="mt-2 flex items-center justify-between gap-2">
        <span class="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded {% if request.session.account_tier != 'sovereign' or is_custodial %}bg-amber-100 dark:bg-amber-950/80 text-amber-700 dark:text-amber-300{% else %}bg-emerald-100 dark:bg-emerald-950/80 text-emerald-700 dark:text-emerald-300{% endif %}">
          {% if request.session.account_tier != "sovereign" or is_custodial %}T1 Managed{% else %}Sovereign · L{{ active_persona_level|default:1 }}{% endif %}
        </span>
        <button type="button" id="copy-persona-did-btn" onclick="copyPersonaDid()"
                class="px-2 py-1 rounded-lg text-[10px] font-mono font-semibold text-violet-700 dark:text-violet-300 border border-violet-200 dark:border-violet-800 hover:bg-violet-100 dark:hover:bg-violet-950/60 transition">
          Copy DID
        </button>
      </div>
    </div>

    <!-- Extensible Protocol Identifiers Section -->
    <div id="persona-protocol-identifiers" class="{% if not enclave_protocol_identifiers and not user_jid and not user_npub %}hidden {% endif %}px-3 py-2 border-b border-slate-200 dark:border-slate-800 bg-slate-50/40 dark:bg-slate-950/40 space-y-2">
      {% if enclave_protocol_identifiers %}
        {% for item in enclave_protocol_identifiers %}
        <div data-enclave-protocol-row="{{ item.id }}">
          <div class="flex items-center justify-between gap-2 mb-1">
            <div class="text-[9px] uppercase font-bold tracking-wider text-slate-400">{{ item.label }}</div>
            {% if item.copyable %}
            <button type="button"
                    data-enclave-protocol-copy="{{ item.id }}"
                    onclick="copyPersonaField('persona-identity-{{ item.id }}', this)"
                    class="{% if item.status == 'unlinked' or not item.value %}hidden {% endif %}shrink-0 px-1.5 py-0.5 rounded text-[10px] font-mono font-semibold text-violet-700 dark:text-violet-300 border border-violet-200 dark:border-violet-800 hover:bg-violet-100 dark:hover:bg-violet-950/60 transition">
              Copy
            </button>
            {% endif %}
          </div>
          {% if item.status == "unlinked" or not item.value %}
          <div id="persona-identity-{{ item.id }}" data-enclave-protocol="{{ item.id }}" class="break-all text-[11px] font-mono italic text-slate-400">{{ item.hint|default:"Unlinked" }}</div>
          {% else %}
          <div id="persona-identity-{{ item.id }}" data-enclave-protocol="{{ item.id }}" class="break-all text-[11px] font-mono text-slate-700 dark:text-slate-200">{{ item.value }}</div>
          {% endif %}
        </div>
        {% endfor %}
      {% else %}
        {% if user_jid %}
        <div data-enclave-protocol-row="xmpp">
          <div class="flex items-center justify-between gap-2 mb-1">
            <div class="text-[9px] uppercase font-bold tracking-wider text-slate-400">XMPP Address</div>
            <button type="button"
                    data-enclave-protocol-copy="xmpp"
                    onclick="copyPersonaField('persona-identity-xmpp', this)"
                    class="shrink-0 px-1.5 py-0.5 rounded text-[10px] font-mono font-semibold text-violet-700 dark:text-violet-300 border border-violet-200 dark:border-violet-800 hover:bg-violet-100 dark:hover:bg-violet-950/60 transition">
              Copy
            </button>
          </div>
          <div id="persona-identity-xmpp" data-enclave-protocol="xmpp" class="break-all text-[11px] font-mono text-slate-700 dark:text-slate-200">{{ user_jid }}</div>
        </div>
        {% endif %}
        {% if user_npub %}
        <div data-enclave-protocol-row="nostr">
          <div class="flex items-center justify-between gap-2 mb-1">
            <div class="text-[9px] uppercase font-bold tracking-wider text-slate-400">Nostr (npub)</div>
            <button type="button"
                    data-enclave-protocol-copy="nostr"
                    onclick="copyPersonaField('persona-identity-nostr', this)"
                    class="shrink-0 px-1.5 py-0.5 rounded text-[10px] font-mono font-semibold text-violet-700 dark:text-violet-300 border border-violet-200 dark:border-violet-800 hover:bg-violet-100 dark:hover:bg-violet-950/60 transition">
              Copy
            </button>
          </div>
          <div id="persona-identity-nostr" data-enclave-protocol="nostr" class="break-all text-[11px] font-mono text-slate-700 dark:text-slate-200">{{ user_npub }}</div>
        </div>
        {% endif %}
      {% endif %}
    </div>

    <!-- Consolidated Account, Profile & Link Deck Actions -->
    <div class="px-2 py-1.5 border-b border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50 space-y-0.5">
      <a id="persona-public-profile-link"
         data-geo-scope="{% if request.geographic_scope %}{{ request.geographic_scope }}{% endif %}"
         href="https://{% if request.geographic_scope %}{{ request.geographic_scope }}.{% endif %}wun.iyou.me/{% if user_handle %}@{{ user_handle }}{% else %}profile/{% firstof user_did user.username %}/{% endif %}"
         target="_blank"
         rel="noopener noreferrer"
         class="flex items-center justify-between text-xs text-slate-700 dark:text-slate-200 hover:text-violet-500 dark:hover:text-violet-400 p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800/60 transition font-mono">
        <span class="flex items-center gap-1.5">👤 <span>View Public Profile</span></span>
        <span class="text-[10px] text-slate-400">↗</span>
      </a>
      <a id="persona-link-deck-manager"
         href="https://link.iyou.me/manager"
         target="_blank"
         rel="noopener noreferrer"
         class="flex items-center justify-between text-[11px] text-slate-600 dark:text-slate-300 hover:text-violet-500 dark:hover:text-violet-400 px-1.5 py-1 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800/60 transition font-mono">
        <span class="flex items-center gap-1.5">🔗 <span>Manage @handle &amp; Link Deck</span></span>
        <span class="text-[10px] text-slate-400">↗</span>
      </a>
      <a id="persona-account-settings-link"
         href="https://iyou.me/"
         target="_blank"
         rel="noopener noreferrer"
         class="flex items-center justify-between text-[11px] text-slate-600 dark:text-slate-300 hover:text-violet-500 dark:hover:text-violet-400 px-1.5 py-1 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800/60 transition font-mono">
        <span class="flex items-center gap-1.5">🔐 <span>Account &amp; Emails (iyou.me)</span></span>
        <span class="text-[10px] text-slate-400">↗</span>
      </a>
    </div>

    <div class="px-2 py-1.5 text-[10px] uppercase font-bold text-slate-400 tracking-wider flex items-center justify-between border-b border-slate-100 dark:border-slate-800/60">
      <span>Active Enclave Personas</span>
      {% if request.session.account_tier != "sovereign" or is_custodial %}
      <span id="persona-bridge-status" class="text-amber-500 font-normal">T1 Managed</span>
      {% else %}
      <span id="persona-bridge-status" class="text-emerald-500 font-normal">Bridge Connected</span>
      {% endif %}
    </div>

    <!-- Persona List Target Container -->
    <div class="py-1 space-y-1" id="persona-list-container">
      <noscript>
        <div class="px-2.5 py-2 space-y-2" id="persona-mobile-remote-session-card" data-remote-session="true">
          <div class="flex items-center justify-between gap-2">
            <span class="flex items-center gap-1.5 text-[10px] uppercase font-bold tracking-wider text-slate-500 dark:text-slate-400">
              <span class="w-1.5 h-1.5 rounded-full bg-amber-500 inline-block"></span>
              <span>Mobile / Remote Session</span>
            </span>
            <span class="text-[10px] px-1.5 py-0.5 rounded font-bold {% if request.session.account_tier != 'sovereign' or is_custodial %}bg-amber-100 dark:bg-amber-950/80 text-amber-700 dark:text-amber-300{% else %}bg-violet-100 dark:bg-violet-950/80 text-violet-700 dark:text-violet-300{% endif %}">
              {% if request.session.account_tier != "sovereign" or is_custodial %}T1{% else %}L{{ active_persona_level|default:1 }}{% endif %}
            </span>
          </div>
          <div class="p-2 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-950/60 space-y-1">
            <div class="text-xs font-mono font-semibold text-slate-900 dark:text-slate-100 truncate">
              {% if user_handle %}@{{ user_handle }}{% elif user_display_label %}{{ user_display_label }}{% else %}{% firstof user_did current_session_did user.username %}{% endif %}
            </div>
            <div class="text-[10px] font-mono text-slate-500 dark:text-slate-400 truncate">
              {% firstof user_did current_session_did user.username %}
            </div>
            {% if user_npub %}
            <div class="text-[10px] font-mono text-slate-500 dark:text-slate-400 truncate">{{ user_npub }}</div>
            {% endif %}
          </div>
          <p class="text-[10px] text-slate-500 dark:text-slate-400 leading-snug text-center">
            Open inside iyou_mobile&#39;s Mesh Browser for live 1-tap persona switching, or sign actions via iyou_mobile handoff.
          </p>
        </div>
      </noscript>
      <div class="px-2 py-2 text-slate-400 text-center text-[11px] animate-pulse">
        Querying local vault personas...
      </div>
    </div>

    <!-- Universal Sign Out Footer -->
    <div class="p-1.5 border-t border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50">
      <a
        id="enclave-sign-out-link"
        href="{% url 'oidc_logout' %}"
        class="w-full flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/40 font-mono text-xs font-semibold transition"
      >
        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
        </svg>
        <span>Sign Out</span>
      </a>
    </div>
  </div>
</div>

<script>
  function _enclaveEscHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  function _enclaveTruncate(val, head, tail) {
    var raw = String(val == null ? '' : val).trim();
    if (!raw) return '';
    if (raw.length <= head + tail + 3) return raw;
    return raw.slice(0, head) + '...' + raw.slice(-tail);
  }

  function _enclaveBase64Url(str) {
    var text = String(str == null ? '' : str);
    var bytes;
    if (typeof TextEncoder !== 'undefined') {
      bytes = new TextEncoder().encode(text);
    } else {
      var utf8 = unescape(encodeURIComponent(text));
      bytes = new Uint8Array(utf8.length);
      for (var i = 0; i < utf8.length; i++) bytes[i] = utf8.charCodeAt(i);
    }
    var bin = '';
    for (var j = 0; j < bytes.length; j++) bin += String.fromCharCode(bytes[j]);
    return btoa(bin).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, '');
  }

  function launchMobilePersonaSwitchFallback(btnEl) {
    if (window.bridgeClient && typeof window.bridgeClient.launchMobilePersonaSwitch === 'function') {
      return window.bridgeClient.launchMobilePersonaSwitch(btnEl);
    }
    var wrapper = document.getElementById('persona-switcher-container');
    var idpBase = ((wrapper && wrapper.getAttribute('data-idp-base-url')) || window.IDP_BASE_PUBLIC_URL || 'https://iyou.me').replace(/\\/+$/, '');
    var idpOrigin = idpBase;
    try { idpOrigin = new URL(idpBase).origin; } catch (e) {}
    var nextUrl = window.location.href;
    var origLabel = btnEl ? (btnEl.getAttribute('data-orig-label') || btnEl.textContent.trim()) : '';
    if (btnEl) {
      if (!btnEl.getAttribute('data-orig-label')) btnEl.setAttribute('data-orig-label', origLabel);
      btnEl.disabled = true;
      btnEl.textContent = 'Opening iyou_mobile...';
    }
    var restore = function () {
      if (!btnEl) return;
      btnEl.disabled = false;
      btnEl.textContent = origLabel || 'Switch Persona in iyou_mobile';
    };
    return fetch(idpBase + '/auth/challenge/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify({ next: nextUrl })
    })
      .then(function (res) {
        if (!res || !res.ok) throw new Error('Challenge mint failed');
        return res.json();
      })
      .then(function (data) {
        var ch = data && (data.challenge || data.challenge_id || data.id || data.uuid);
        if (!ch) throw new Error('Missing challenge UUID');
        var deepLink = 'iyouauth://sign?ch=' + encodeURIComponent(String(ch)) +
          '&url=' + encodeURIComponent(idpOrigin) +
          '&next=' + encodeURIComponent(_enclaveBase64Url(nextUrl));
        window.location.href = deepLink;
        setTimeout(restore, 1500);
      })
      .catch(function () {
        restore();
      });
  }
  window.iyouSwitchPersonaInMobile = window.iyouSwitchPersonaInMobile || launchMobilePersonaSwitchFallback;

  function markEnclaveOffline() {
    if (window.bridgeClient && typeof window.bridgeClient.markPersonaBridgeOffline === 'function') {
      window.bridgeClient.markPersonaBridgeOffline();
      return;
    }
    var pill = document.getElementById('persona-bridge-status');
    if (pill && pill.textContent.indexOf('Managed') === -1 && pill.textContent.indexOf('Custodial') === -1) {
      pill.textContent = 'BRIDGE OFFLINE';
      pill.className = 'text-amber-500 font-normal';
    }
    var wrapper = document.getElementById('persona-switcher-container');
    var container = document.getElementById('persona-list-container');
    if (!container) return;

    var did = (wrapper && wrapper.getAttribute('data-session-did')) || (document.getElementById('persona-identity-did') ? document.getElementById('persona-identity-did').textContent.trim() : '');
    var handle = ((wrapper && wrapper.getAttribute('data-session-handle')) || '').replace(/^@/, '').trim();
    var displayName = (wrapper && wrapper.getAttribute('data-session-display-name')) || '';
    var npub = (wrapper && wrapper.getAttribute('data-session-npub')) || '';
    var accountTier = (wrapper && wrapper.getAttribute('data-account-tier')) || 'sovereign';
    var levelNum = parseInt((wrapper && wrapper.getAttribute('data-session-level')) || '1', 10) || 1;
    var isManaged = accountTier !== 'sovereign';
    var tierBadge = isManaged ? 'T1' : ('L' + levelNum);
    var badgeClass = (isManaged || levelNum > 1)
      ? 'bg-amber-100 dark:bg-amber-950/80 text-amber-700 dark:text-amber-300'
      : 'bg-violet-100 dark:bg-violet-950/80 text-violet-700 dark:text-violet-300';
    var primaryLabel = handle ? ('@' + handle) : (displayName || (did ? _enclaveTruncate(did, 18, 6) : 'Active Session'));
    var truncatedDid = did ? _enclaveTruncate(did, 18, 6) : 'No DID in session';
    var truncatedNpub = npub ? _enclaveTruncate(npub, 14, 6) : '';

    container.innerHTML =
      '<div class="px-2.5 py-2 space-y-2" id="persona-mobile-remote-session-card" data-remote-session="true">' +
        '<div class="flex items-center justify-between gap-2">' +
          '<span class="flex items-center gap-1.5 text-[10px] uppercase font-bold tracking-wider text-slate-500 dark:text-slate-400">' +
            '<span class="w-1.5 h-1.5 rounded-full bg-amber-500 inline-block"></span>' +
            '<span>Mobile / Remote Session</span>' +
          '</span>' +
          '<span class="text-[10px] px-1.5 py-0.5 rounded font-bold ' + badgeClass + '">' + _enclaveEscHtml(tierBadge) + '</span>' +
        '</div>' +
        '<div class="p-2 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-950/60 space-y-1">' +
          '<div class="flex items-start justify-between gap-2">' +
            '<div class="min-w-0">' +
              '<div id="remote-session-display-name" class="text-xs font-mono font-semibold text-slate-900 dark:text-slate-100 truncate">' + _enclaveEscHtml(primaryLabel) + '</div>' +
              '<div id="remote-session-did" title="' + _enclaveEscHtml(did) + '" class="text-[10px] font-mono text-slate-500 dark:text-slate-400 truncate">' + _enclaveEscHtml(truncatedDid) + '</div>' +
              (truncatedNpub ? '<div id="remote-session-npub" title="' + _enclaveEscHtml(npub) + '" class="text-[10px] font-mono text-slate-500 dark:text-slate-400 truncate">' + _enclaveEscHtml(truncatedNpub) + '</div>' : '') +
            '</div>' +
            (did ? '<button type="button" id="remote-session-copy-did-btn" onclick="copyPersonaDid()" class="shrink-0 px-2 py-1 rounded-lg text-[10px] font-mono font-semibold text-violet-700 dark:text-violet-300 border border-violet-200 dark:border-violet-800 hover:bg-violet-100 dark:hover:bg-violet-950/60 transition">Copy DID</button>' : '') +
          '</div>' +
        '</div>' +
        '<button type="button" id="switch-persona-mobile-btn" onclick="window.iyouSwitchPersonaInMobile(this)" class="w-full flex items-center justify-center gap-1.5 px-3 py-2 rounded-lg bg-violet-600 hover:bg-violet-500 text-white font-mono text-[11px] font-semibold shadow-sm transition">' +
          '<span>Switch Persona in iyou_mobile</span>' +
        '</button>' +
        '<p class="text-[10px] text-slate-500 dark:text-slate-400 leading-snug text-center">' +
          'Open inside iyou_mobile&#39;s Mesh Browser for live 1-tap persona switching, or sign actions via iyou_mobile handoff.' +
        '</p>' +
      '</div>';

    if (did && typeof fetch === 'function' && !window.__omniRemoteDeckFetchedDid) {
      window.__omniRemoteDeckFetchedDid = did;
      var linkBase = ((wrapper && wrapper.getAttribute('data-link-base-url')) || window.IYOU_LINK_BASE_URL || 'https://link.iyou.me').replace(/\\/+$/, '');
      var encodedDid = encodeURIComponent(did).replace(/%3A/gi, ':');
      fetch(linkBase + '/api/deck/by-did/' + encodedDid + '/', { headers: { 'Accept': 'application/json' } })
        .then(function (res) { return res && res.ok ? res.json() : null; })
        .then(function (data) {
          if (!data || typeof data !== 'object') return;
          var nextHandle = data.handle ? String(data.handle).replace(/^@/, '').trim() : '';
          var nextName = data.display_name ? String(data.display_name).trim() : '';
          var nameEl = document.getElementById('remote-session-display-name');
          if (nameEl && (nextHandle || nextName)) {
            nameEl.textContent = nextHandle ? ('@' + nextHandle) : nextName;
          }
          window.dispatchEvent(new CustomEvent('meshProfileSync', {
            detail: {
              did: did,
              handle: nextHandle,
              display_name: nextName,
              nip05: data.nip05 || '',
              avatar_url: data.avatar_url || '',
              nostr_pubkey_hex: data.nostr_pubkey_hex || ''
            }
          }));
        })
        .catch(function () {});
    }
  }
  window.markEnclaveOffline = markEnclaveOffline;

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
      } else {
        markEnclaveOffline();
      }
    } else {
      dropdown.classList.add('hidden');
      if (btn) btn.setAttribute('aria-expanded', 'false');
    }
  }
  window.togglePersonaDropdown = togglePersonaDropdown;

  function copyPersonaField(elId, btnEl) {
    var el = document.getElementById(elId);
    var value = el ? el.textContent.trim() : '';
    if (!value) return;
    var origLabel = btnEl ? (btnEl.getAttribute('data-orig-label') || btnEl.textContent.trim()) : '';
    if (btnEl && !btnEl.getAttribute('data-orig-label')) {
      btnEl.setAttribute('data-orig-label', origLabel);
    }
    var flash = function () {
      if (!btnEl) return;
      btnEl.textContent = 'Copied';
      setTimeout(function () { btnEl.textContent = origLabel || 'Copy'; }, 1500);
    };
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      navigator.clipboard.writeText(value).then(flash).catch(function () {});
      return;
    }
    try {
      var scratch = document.createElement('textarea');
      scratch.value = value;
      scratch.style.position = 'fixed';
      scratch.style.opacity = '0';
      document.body.appendChild(scratch);
      scratch.select();
      document.execCommand('copy');
      document.body.removeChild(scratch);
      flash();
    } catch (e) { /* clipboard unavailable */ }
  }
  window.copyPersonaField = copyPersonaField;

  function copyPersonaDid() {
    var didEl = document.getElementById('persona-identity-did');
    var did = didEl ? didEl.textContent.trim() : (window.USER_DID || window.CURRENT_SESSION_DID || '');
    if (!did) return;
    var btn = document.getElementById('copy-persona-did-btn');
    if (didEl) {
      copyPersonaField('persona-identity-did', btn);
      return;
    }
    var flash = function () {
      if (!btn) return;
      btn.textContent = 'Copied';
      setTimeout(function () { btn.textContent = 'Copy DID'; }, 1500);
    };
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      navigator.clipboard.writeText(did).then(flash).catch(function () {});
    }
  }
  window.copyPersonaDid = copyPersonaDid;

  if (!window.__omniPersonaDismissBound) {
    window.__omniPersonaDismissBound = true;
    document.addEventListener('click', function (e) {
      var container = document.getElementById('persona-switcher-container');
      var dropdown = document.getElementById('persona-switcher-dropdown');
      var btn = document.getElementById('persona-switcher-btn');
      if (dropdown && container && !container.contains(e.target)) {
        dropdown.classList.add('hidden');
        if (btn) btn.setAttribute('aria-expanded', 'false');
      }
    });
  }

  if (!window.__meshProfileSyncBound || !window.__meshProfileSyncV7Bound) {
    window.__meshProfileSyncBound = true;
    window.__meshProfileSyncV7Bound = true;
    window.addEventListener("meshProfileSync", function (e) {
      var p = e.detail;
      if (!p) return;

      if (p.handle) {
        var cleanHandle = String(p.handle).replace(/^@/, "");
        document.querySelectorAll(".mesh-user-handle").forEach(function (el) {
          el.textContent = "@" + cleanHandle;
        });
        var handleEl = document.getElementById("persona-identity-handle");
        if (handleEl) {
          handleEl.textContent = "@" + cleanHandle;
          handleEl.classList.remove("hidden");
        }
      }

      if (p.nip05) {
        var nipEl = document.getElementById("persona-identity-nip05");
        if (nipEl) {
          nipEl.textContent = String(p.nip05);
          nipEl.classList.remove("hidden");
        }
      }

      if (p.avatar_url) {
        document.querySelectorAll(".mesh-user-avatar").forEach(function (el) {
          el.src = p.avatar_url;
          el.classList.remove("hidden");
        });
      }

      if (p.did) {
        var didEl = document.getElementById("persona-identity-did");
        if (didEl) didEl.textContent = String(p.did);
      }

      var container = document.getElementById("persona-switcher-container");
      if (container) {
        if (p.did) container.setAttribute("data-session-did", String(p.did));
        if (p.handle) container.setAttribute("data-session-handle", String(p.handle).replace(/^@/, ""));
        if (p.display_name || p.name) container.setAttribute("data-session-display-name", String(p.display_name || p.name));
      }
      var isSovereign = !container || container.getAttribute("data-account-tier") === "sovereign";
      var rawLevel = (p.level !== undefined && p.level !== null) ? p.level : p.persona_level;
      if (isSovereign && rawLevel !== undefined && rawLevel !== null) {
        var levelNum = parseInt(rawLevel, 10);
        if (levelNum >= 1) {
          var levelEl = document.getElementById("active-persona-level");
          if (levelEl) {
            levelEl.textContent = "L" + levelNum;
            levelEl.className = "text-[10px] px-1 py-0.5 rounded font-bold transition-colors duration-150 " +
              (levelNum === 1
                ? "bg-violet-100 dark:bg-violet-950/80 text-violet-700 dark:text-violet-300"
                : "bg-amber-100 dark:bg-amber-950/80 text-amber-700 dark:text-amber-300");
          }
        }
      }

      var profileLink = document.getElementById("persona-public-profile-link");
      if (profileLink && (p.handle || p.did)) {
        var geo = profileLink.getAttribute("data-geo-scope") || "";
        var host = (geo ? geo + "." : "") + "wun.iyou.me";
        var profileHandle = p.handle ? String(p.handle).replace(/^@/, "").trim() : "";
        if (profileHandle) {
          var encodedHandle = encodeURIComponent(profileHandle)
            .replace(/%5B/gi, "[")
            .replace(/%5D/gi, "]");
          profileLink.href = "https://" + host + "/@" + encodedHandle;
        } else if (p.did) {
          var encodedDid = encodeURIComponent(String(p.did)).replace(/%3A/gi, ":");
          profileLink.href = "https://" + host + "/profile/" + encodedDid + "/";
        }
      }

      var liveNpub = p.npub || (p.nostr_pubkey_hex && typeof window.omniHexToNpub === "function" ? window.omniHexToNpub(p.nostr_pubkey_hex) : "");
      if (liveNpub) {
        if (container) container.setAttribute("data-session-npub", String(liveNpub));
        var protoWrap = document.getElementById("persona-protocol-identifiers");
        var nostrEls = document.querySelectorAll('[data-enclave-protocol="nostr"]');
        nostrEls.forEach(function (el) {
          el.textContent = String(liveNpub);
          el.classList.remove("italic", "text-slate-400");
          el.classList.add("text-slate-700", "dark:text-slate-200");
          var row = el.closest("[data-enclave-protocol-row]");
          if (row) {
            row.classList.remove("hidden");
            var copyBtn = row.querySelector('[data-enclave-protocol-copy="nostr"], [data-enclave-protocol-copy]');
            if (copyBtn) copyBtn.classList.remove("hidden");
          }
        });
        if (protoWrap && nostrEls.length > 0) {
          protoWrap.classList.remove("hidden");
        }
      }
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
    <div class="mt-6 max-w-2xl mx-auto flex flex-wrap items-center justify-center gap-x-3 gap-y-1 text-[11px] font-mono text-slate-400 dark:text-slate-500">
      <span>Node: <span class="text-slate-600 dark:text-slate-400 font-semibold">__SLUG__.iyou.me</span></span>
      <span>•</span>
      <span>Relay: <span class="text-slate-600 dark:text-slate-400 font-semibold">wss://relay.iyou.me</span></span>
      <span>•</span>
      <span>Enclave Bridge: <span class="text-slate-600 dark:text-slate-400 font-semibold">127.0.0.1:9001</span></span>
      <span>•</span>
      <span>License: <span class="text-slate-600 dark:text-slate-400 font-semibold">AGPL-3.0</span></span>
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
<style>
  /* Narrow-phone brand/persona collision guard. The live label is
     #active-persona-display-name; #active-persona-label is the legacy alias
     still probed by bridge_client.js. */
  @media (max-width: 639px) {
    #active-persona-display-name, #active-persona-label { max-width: 82px; }
  }
  @media (min-width: 640px) {
    #active-persona-display-name, #active-persona-label { max-width: 180px; }
  }
</style>
<header id="layer-1-standard-header" class="relative z-30 border-b backdrop-blur-md transition-colors duration-200 bg-white/95 border-slate-200 text-slate-900 dark:bg-[#0B0F19]/95 dark:border-gray-800 dark:text-gray-100">
  <div class="w-full max-w-7xl mx-auto px-2 sm:px-3 h-16 flex items-center justify-between gap-1.5 sm:gap-3">

    <!-- Left: Brand Lockup & Sibling Domain Badge / Geographic Scope Capsule -->
    <div class="flex items-center gap-2 sm:gap-3 min-w-0">
      <a href="/" class="flex items-center gap-2 text-2xl font-bold tracking-tight hover:opacity-90 transition-opacity shrink-0 group focus:outline-none" title="iyou___SLUG__">
__BRAND_LOGO__
        <span class="flex items-center"><span class="text-slate-400 dark:text-slate-500 font-medium">iyou</span><span class="text-__COLOR__-600 dark:text-__COLOR__-400 font-extrabold">___SLUG__</span></span>
      </a>

__SLOT_SEARCH__
      {% if user.is_authenticated or request.user.is_authenticated %}
__SLOT_GEO_SCOPE__
      {% else %}
__SLOT_DESCRIPTOR_PILL__
      {% endif %}
    </div>

    <!-- Right: Identity & Utility Controls -->
    <div class="flex items-center gap-1.5 sm:gap-3 min-w-0 shrink">
      {% if user.is_authenticated or request.user.is_authenticated %}
__SLOT_CART__
__SLOT_NOTIFICATIONS__

__SLOT_PERSONA__

        <!-- Direct Actions -->
        {% url 'dashboard' as local_dashboard_url %}{% if not local_dashboard_url %}{% url 'deck_manager' as local_dashboard_url %}{% endif %}
__SLOT_PROFILE_EDIT__
__SLOT_SIGN_OUT__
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

__SLOT_L2__

__SLOT_THEME__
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
    "cyan": "#0891B2",
    "teal": "#14B8A6",
    "indigo": "#6366F1",
    "blue": "#3B82F6",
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


def export_canonical_roster_md(output_path: Path | None = None) -> Path:
    """Auto-generate the canonical ecosystem roster SSOT markdown.

    The sole data source is ECOSYSTEM_CATALOG + ENCLAVE_CATALOG above. Every
    repository receives a copy via scripts/sync_ecosystem_specs.py, so no agent
    ever needs to guess or paraphrase canonical app copy.
    """
    if output_path is None:
        output_path = REPO_ROOT / "docs" / "ECOSYSTEM_CANONICAL_ROSTER.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    banner = (
        "<!-- AUTO-GENERATED FROM scripts/generate_templates.py "
        "(ECOSYSTEM_CATALOG) — DO NOT EDIT MANUALLY -->"
    )
    lines = [
        banner,
        "",
        "# Canonical Ecosystem Roster",
        "",
        "## §0 Zero-CamelCase Brand Invariant",
        "",
        "**The CamelCase brand form — a lowercase `i` immediately followed by an "
        "uppercase `Y` (`i` + `You`) — is STRICTLY BANNED across the entire "
        "federation.** No UI copy, template, generated artifact, source string, "
        "config, spec, or documentation may contain that form. Always use "
        "lowercase `iyou`, `iyou_`, or `iyou.me`.",
        "",
        "- The federation map title is ALWAYS `iyou_ Federation Map`.",
        "- The ecosystem descriptor is ALWAYS `iyou_ ecosystem`.",
        "- App brands are ALWAYS lowercase snake_case: `iyou_clar`, `iyou_wun`, "
        "`iyou_idp`, `iyou_home`, `iyou_mobile`, `iyou_hive`, etc.",
        "- Valid lowercase URLs (`https://iyou.me`, `wss://...`), cryptographic "
        "prefixes, and external third-party identifiers are unaffected.",
        "",
        "## §1 Governance & Immutable Copy Rule",
        "",
        "**This document is the Single Source of Truth (SSOT) for canonical "
        "ecosystem copy.** It is generated directly from `ECOSYSTEM_CATALOG` and "
        "`ENCLAVE_CATALOG` in `omni_social/scripts/generate_templates.py`.",
        "",
        "- `descriptor` is the **canonical uppercase tagline**; `mission` is the "
        "**canonical footer/map subtitle**. Both are owned by the user and are "
        "immutable copy.",
        "- Agents must **never** rewrite, reword, shorten, capitalize differently, "
        "or otherwise 'improve' any `descriptor` or `mission` string without an "
        "explicit word-for-word instruction from the user.",
        "- Agents must **never** hand-edit generated template artifacts: "
        "`_ecosystem_bar.html`, `_standard_header.html`, `_footer.html`, "
        "`_persona_enclave.html`, `_tailwind_safe_init.html`. Read canonical "
        "metadata from `docs/ecosystem_shared/ECOSYSTEM_CANONICAL_ROSTER.md` "
        "instead.",
        "",
        "## §2 Canonical Satellite Roster Table",
        "",
        "Protocol order, all 28 registered satellites:",
        "",
        "| # | Slug | App Name | URL | Ring / Axis | Status | Color | "
        "Canonical Tagline (descriptor) | Canonical Mission (mission) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for index, app in enumerate(ECOSYSTEM_CATALOG, start=1):
        axis = f"{app.ring} ({app.cardinal})" if app.cardinal else app.ring
        lines.append(
            f"| {index} | {app.slug} | {app.name} | {app.url} | {axis} | "
            f"{app.status} | {app.color} | {app.descriptor} | {app.mission} |"
        )

    idp = next(app for app in ECOSYSTEM_CATALOG if app.slug == "idp")
    home = ENCLAVE_CATALOG["home"]
    mobile = ENCLAVE_CATALOG["mobile"]
    lines += [
        "",
        "## §3 Gatehouse & Native Enclaves Table",
        "",
        "| App | Descriptor | Mission | Bridge / Platform Role |",
        "| --- | --- | --- | --- |",
        f"| {idp.name} | {idp.descriptor} | {idp.mission} | "
        f"Gatehouse root identity anchor ({idp.url}) |",
        f"| {home.name} | {home.descriptor} | {home.mission} | "
        f"Desktop enclave — loopback bridge `{home.bridge}` |",
        f"| {mobile.name} | {mobile.descriptor} | {mobile.mission} | "
        f"Pocket enclave — platforms {', '.join(mobile.platforms or ())} |",
        "",
        "## §4 Central Update Workflow (How to Apply Approved Changes)",
        "",
        "All approved copy/metadata changes are applied centrally in `omni_social` "
        "only. Never patch a satellite template or a shared doc by hand.",
        "",
        "```bash",
        "cd ~/CODE_BASE/omni_social",
        "# 1. Edit ECOSYSTEM_CATALOG in scripts/generate_templates.py "
        "(the sole source of truth).",
        "# 2. Regenerate all 25 satellite templates, refresh this roster file, "
        "and export the hive registry:",
        ".venv/bin/python scripts/regenerate_all.py",
        "# 3. Propagate this roster into docs/ecosystem_shared/ across all "
        "repositories:",
        ".venv/bin/python scripts/sync_ecosystem_specs.py",
        "```",
        "",
        "Step 2 regenerates `_ecosystem_bar.html` and `_footer.html` across all 25 "
        "active satellites and refreshes "
        "`../iyou_hive/frontend/src/data/ecosystemRegistry.generated.ts`. Step 3 "
        "pushes this file into every repository's `docs/ecosystem_shared/` so no "
        "satellite agent can drift from the canonical copy.",
        "",
    ]
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def export_hive_registry(target_path: Path | None = None) -> Path | None:
    """Auto-generate ecosystemRegistry.generated.ts for iyou_hive.

    Exports typed ECOSYSTEM_REGISTRY, ENCLAVE_REGISTRY, MAP_LAYOUT_DATA,
    and MESH_APPS with all harvested base64 logos and ground-truth missions.
    """
    if target_path is None:
        target_path = (
            Path(__file__).resolve().parent.parent.parent
            / "iyou_hive"
            / "frontend"
            / "src"
            / "data"
            / "ecosystemRegistry.generated.ts"
        )

    try:
        target_path.parent.mkdir(parents=True, exist_ok=True)
    except Exception as err:
        print(f"Warning: Could not create hive data directory {target_path.parent}: {err}")
        return None

    registry_items = {}
    for app in ECOSYSTEM_CATALOG:
        logo = harvest_app_logo_data_uri(app.slug)
        registry_items[app.slug] = {
            "slug": app.slug,
            "name": app.name,
            "url": app.url,
            "status": app.status,
            "repo": APP_REPOS.get(app.slug, f"https://github.com/iyou-mesh/iyou_{app.slug}"),
            "stack": APP_TECH_STACK.get(app.slug, "Django / Python"),
            "mission": app.mission,
            "color": app.color,
            "colorHex": COLOR_HEX_MAP.get(app.color, "#8B5CF6"),
            "descriptor": app.descriptor,
            "ring": app.ring,
            "cardinal": app.cardinal,
            "provisionalNote": app.provisional_note,
            "logoDataUri": logo,
        }

    home_logo = harvest_app_logo_data_uri("home")
    mobile_logo = harvest_app_logo_data_uri("mobile")
    enclaves = {
        "home": {
            "slug": "home",
            "name": ENCLAVE_CATALOG["home"].name,
            "descriptor": ENCLAVE_CATALOG["home"].descriptor,
            "mission": ENCLAVE_CATALOG["home"].mission,
            "repo": "https://github.com/iyou-mesh/iyou_home",
            "stack": "Rust / Tauri 2.0 / SQLite / Loopback 127.0.0.1:9001",
            "status": STATUS_ACTIVE,
            "colorHex": "#10B981",
            "logoDataUri": home_logo,
        },
        "mobile": {
            "slug": "mobile",
            "name": ENCLAVE_CATALOG["mobile"].name,
            "descriptor": ENCLAVE_CATALOG["mobile"].descriptor,
            "mission": ENCLAVE_CATALOG["mobile"].mission,
            "repo": "https://github.com/iyou-mesh/iyou_mobile_swift",
            "stack": "Swift 6 / Kotlin Multiplatform / Biometric Keychain",
            "status": STATUS_DEV_WIP,
            "colorHex": "#38BDF8",
            "logoDataUri": mobile_logo,
        },
    }

    mesh_apps = [
        {"slug": slug, "href": href, "className": classes}
        for slug, href, classes in ECOSYSTEM_APPS
    ]

    ring2_cardinal = {
        k: {
            "slug": v["slug"],
            "angle": v["angle"],
            "sign": v["sign"],
            "element": v["element"],
        }
        for k, v in MAP_RING_2_CARDINAL.items()
    }

    ts_content = f'''/**
 * AUTO-GENERATED FILE — DO NOT EDIT DIRECTLY.
 * Generated by omni_social/scripts/generate_templates.py
 * Run `python3 scripts/generate_templates.py --sync-hive` to regenerate.
 */

export type AppStatus = 'ACTIVE' | 'BETA' | 'DEV_WIP' | 'INCUBATING';

export interface AppMetadata {{
  slug: string;
  name: string;
  url: string;
  status: AppStatus;
  repo: string;
  stack: string;
  mission: string;
  color: string;
  colorHex: string;
  descriptor: string;
  ring: 'gate' | 'core' | 'nucleus' | 'ring1' | 'ring2' | 'ring3';
  cardinal?: 'N' | 'E' | 'S' | 'W' | null;
  provisionalNote?: string | null;
  logoDataUri?: string | null;
}}

export interface EnclaveMetadata {{
  slug: string;
  name: string;
  descriptor: string;
  mission: string;
  repo: string;
  stack: string;
  status: AppStatus;
  colorHex: string;
  logoDataUri?: string | null;
}}

export interface MeshApp {{
  slug: string;
  href: string;
  className: string;
}}

export const MAP_GATE_SLUG = '{MAP_GATE_SLUG}';
export const MAP_CORE_SLUG = '{MAP_CORE_SLUG}';
export const MAP_ENCLAVE_REPOS = {json.dumps(MAP_ENCLAVE_REPOS)};
export const MAP_EXCLUDED_REPOS = {json.dumps(sorted(list(MAP_EXCLUDED_REPOS)))};
export const MAP_NUCLEUS_SLUGS = {json.dumps(MAP_NUCLEUS_SLUGS)};
export const MAP_RING_1_SLUGS = {json.dumps(MAP_RING_1_SLUGS)};
export const MAP_RING_2_CARDINAL = {json.dumps(ring2_cardinal, indent=2)};
export const MAP_RING_3_SLUGS = {json.dumps(get_map_ring_3_slugs())};

export const ECOSYSTEM_REGISTRY: Record<string, AppMetadata> = {json.dumps(registry_items, indent=2)};

export const ENCLAVE_REGISTRY: Record<string, EnclaveMetadata> = {json.dumps(enclaves, indent=2)};

export const MESH_APPS: MeshApp[] = {json.dumps(mesh_apps, indent=2)};
'''
    try:
        target_path.write_text(ts_content, encoding="utf-8")
        print(f"Exported Hive ecosystem registry to {target_path}")
        return target_path
    except Exception as err:
        print(f"Warning: Failed to write {target_path}: {err}")
        return None


def generate_ecosystem_bar(slug: str, color: str) -> str:
    """Generate Layer 0 Sovereign Ecosystem Bar partial with status gating."""
    link_items = []
    for link_slug, href, default_classes in ECOSYSTEM_APPS:
        status = APP_STATUS.get(link_slug, STATUS_DEV_WIP)
        link_color = APP_COLORS.get(link_slug, color)

        if status == STATUS_ACTIVE:
            if link_slug == slug:
                link_html = (
                    f'<a href="{href}" data-app-slug="{link_slug}" '
                    f'class="text-{color}-400 hover:text-{color}-300 dark:text-{color}-700 dark:hover:text-{color}-600 font-bold underline">{link_slug}</a>'
                )
            else:
                link_html = f'<a href="{href}" data-app-slug="{link_slug}" class="{default_classes}">{link_slug}</a>'
        elif status == STATUS_BETA:
            active_style = f" text-{color}-400 font-bold underline" if link_slug == slug else ""
            link_html = (
                f'<a href="{href}" data-app-slug="{link_slug}" class="{default_classes}{active_style} inline-flex items-center">\n'
                f'            <span>{link_slug}</span>\n'
                f'            <span class="ml-1 text-[9px] font-sans font-semibold px-1 py-0.2 rounded bg-{link_color}-500/20 text-{link_color}-400 dark:bg-{link_color}-500/30 dark:text-{link_color}-600 border border-{link_color}-500/30 leading-tight">beta</span>\n'
                f'          </a>'
            )
        elif status == STATUS_DEV_WIP:
            link_html = (
                f'<button type="button" onclick="openEcosystemModal(\'{link_slug}\', event)" data-app-slug="{link_slug}" class="opacity-50 hover:opacity-90 text-slate-400 hover:text-slate-200 dark:text-slate-500 dark:hover:text-slate-700 transition cursor-pointer select-none inline-flex items-center gap-1 font-mono">\n'
                f'            <span>{link_slug}</span>\n'
                f'            <span class="text-[9px] text-slate-500 dark:text-slate-400 font-mono">[wip]</span>\n'
                f'          </button>'
            )
        elif status == STATUS_INCUBATING:
            link_html = (
                f'<button type="button" onclick="openEcosystemModal(\'{link_slug}\', event)" data-app-slug="{link_slug}" class="text-{link_color}-400 hover:text-{link_color}-300 dark:text-{link_color}-600 dark:hover:text-{link_color}-500 transition cursor-pointer inline-flex items-center gap-1 group font-mono">\n'
                f'            <span>{link_slug}</span>\n'
                f'            <span class="w-1.5 h-1.5 rounded-full bg-{link_color}-400 animate-pulse group-hover:scale-125 transition-transform"></span>\n'
                f'          </button>'
            )
        else:
            link_html = f'<a href="{href}" data-app-slug="{link_slug}" class="{default_classes}">{link_slug}</a>'

        link_items.append(f"          {link_html}")

    eco_links_block = (
        '\n          <span class="text-slate-700 dark:text-slate-400">/</span>\n'
    ).join(link_items)

    map_layout_data = get_map_layout_data()
    map_layout_json = json.dumps(map_layout_data).replace("</", "<\\/")

    registry_data = {
        app.slug: {
            "slug": app.slug,
            "url": app.url,
            "status": app.status,
            "repo": APP_REPOS.get(app.slug, f"https://github.com/iyou-mesh/iyou_{app.slug}"),
            "stack": APP_TECH_STACK.get(app.slug, "Django / Python"),
            "mission": app.mission,
            "color": app.color,
            "color_hex": COLOR_HEX_MAP.get(app.color, "#8B5CF6"),
            "descriptor": app.descriptor,
            "logo_data_uri": harvest_app_logo_data_uri(app.slug),
        }
        for app in ECOSYSTEM_CATALOG
    }
    registry_json = json.dumps(registry_data).replace("</", "<\\/")

    home_logo = harvest_app_logo_data_uri("home")
    mobile_logo = harvest_app_logo_data_uri("mobile")
    home_icon_html = (
        f'<img src="{home_logo}" class="w-4 h-4 rounded object-cover shrink-0" alt="home" />'
        if home_logo
        else ""
    )
    mobile_icon_html = (
        f'<img src="{mobile_logo}" class="w-4 h-4 rounded object-cover shrink-0" alt="mobile" />'
        if mobile_logo
        else '<span class="text-slate-400">📱</span>'
    )

    chat_map_suppression_css = (
        "\n"
        "  /* iyou_chat: suppress bottom-left floating Map pill so it never overlaps\n"
        "     bottom-left composer controls (📎 and 🌟) on mobile viewports. */\n"
        "  #iyou-map-launcher {\n"
        "    display: none !important;\n"
        "    visibility: hidden !important;\n"
        "    pointer-events: none !important;\n"
        "  }"
        if slug == "chat"
        else ""
    )

    return (
        ECOSYSTEM_BAR_TEMPLATE
        .replace("__CHAT_MAP_SUPPRESSION_CSS__", chat_map_suppression_css)
        .replace("__COLOR__", color)
        .replace("___SLUG__", f"_{slug}")
        .replace("__SLUG__", slug)
        .replace("<!--ECOSYSTEM_LINKS-->", eco_links_block)
        .replace("__ENCLAVE_HOME_ICON__", home_icon_html)
        .replace("__ENCLAVE_MOBILE_ICON__", mobile_icon_html)
        .replace("__ECOSYSTEM_REGISTRY_JSON__", registry_json)
        .replace("/*__ECOSYSTEM_REGISTRY_JSON__*/", registry_json)
        .replace("__MAP_LAYOUT_DATA_JSON__", map_layout_json)
        .replace("/*__MAP_LAYOUT_DATA_JSON__*/", map_layout_json)
    )


def generate_standard_header(slug: str, color: str, descriptor: str = "") -> str:
    """Generate Layer 1 Standard Header partial matching Section 3.1 & 3.2.

    Implements the Modular Layer 1 Slot Architecture (v2.2.0): merges
    DEFAULT_L1_CONFIG with APP_FEATURE_MATRIX overrides via get_l1_config()
    and conditionally renders each slot in strict left→right order:
      1 Left Brand Lockup → 2 Domain Badge → 3 [Search] → 4 [Geo Scope] →
      5 [Shopping Cart] → 6 [Notifications] → 7 [Persona Enclave] →
      8 [Edit] → 9 [Sign Out] → 10 [L2 Toggle] → 11 [Theme Switcher] →
      12 Logged-Out Auth Block (unauthenticated alternative).
    Default configuration reproduces the pre-v2.2.0 output exactly.
    """
    if not descriptor:
        descriptor = APP_DESCRIPTORS.get(slug, APP_METADATA.get(slug, {}).get("badge", slug.upper()))

    config = get_l1_config(slug)
    domain_badge = config.get("domain_badge")
    # Canonical L1 Domain Badge — restored per git audit (pre-c33):
    # dine=RESTAURANT OS (never COMMONS), wun=SOCIAL HUB, poly=CONSENSUS,
    # chat=MESSENGER from APP_FEATURE_MATRIX; all other apps inherit
    # APP_DESCRIPTORS via the descriptor pill. Matrix domain_badge wins
    # over the descriptor registry for the badge slot.
    domain_badge_text = domain_badge if domain_badge else None

    if config.get("dual_logo"):
        # Dual Light/Dark Logo: pure-CSS block dark:hidden /
        # hidden dark:block swap using the unified 44-48px (w-11 h-11 sm:w-12 sm:h-12)
        # iyou_wun standard stamp across all satellites.
        light_src = config.get("logo_light_src", "img/logo_light.png")
        dark_src = config.get("logo_dark_src", "img/logo_dark.png")
        cls_light = config.get(
            "logo_header_class_light",
            "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 block dark:hidden",
        )
        cls_dark = config.get(
            "logo_header_class_dark",
            "w-11 h-11 sm:w-12 sm:h-12 rounded-xl object-cover shadow-sm border border-slate-200 dark:border-slate-800 shrink-0 group-hover:scale-105 transition-transform duration-150 hidden dark:block",
        )
        logo_markup = (
            f'''        <img src="{{% static '{light_src}' %}}" class="{cls_light}" alt="{slug}">\n'''
            f'''        <img src="{{% static '{dark_src}' %}}" class="{cls_dark}" alt="{slug}">'''
        )
    elif slug in APP_GLYPHS:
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

    # ── Slot markups (with __COLOR__ / __APP_DESCRIPTOR__ / __L2_LABEL__ placeholders) ──
    # Domain Badge (Slot 2) vs. Geo Scope (Slot 4) — Global Scope Mutual Exclusion
    # (restored per git audit): badge and geo pill MUST NEVER sit side-by-side.
    # Logged-out / No Scope → RESTAURANT OS badge; Logged-in / Scope Active →
    # [ ● GLOBAL MESH ▾ ] only, badge hidden. Implemented via Django branches.
    _badge_markup = (
        f'        <!-- Domain Badge (Modular Slot 2) -->\n'
        f'        <span id="domain-badge" class="hidden sm:inline-flex items-center px-2 py-0.5 rounded border border-__COLOR__-300 dark:border-__COLOR__-800/60 bg-__COLOR__-50/80 dark:bg-__COLOR__-950/40 text-[10px] font-mono font-bold uppercase tracking-widest text-__COLOR__-700 dark:text-__COLOR__-300 shrink-0 select-none">\n'
        f'          {domain_badge_text}\n'
        f'        </span>'
    )

    # Search — opt-in trigger (Slot 3), placed before Geo Scope to preserve order.
    slot_search = (
        '        <!-- Search Trigger (Modular Slot 3) -->\n'
        '        <button id="header-search-btn" type="button" class="relative p-2 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition active:scale-95 shrink-0" title="Search" aria-label="Search">\n'
        '          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">\n'
        '            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35M17 10.5a6.5 6.5 0 11-13 0 6.5 6.5 0 0113 0z" />\n'
        '          </svg>\n'
        '        </button>'
        if config.get("show_search")
        else ""
    )

    _geo_capsule = (
        '        <!-- Geo-Scope Capsule (Authenticated Session) -->\n'
        '        <div class="relative inline-block text-left shrink-0" id="geo-scope-container">\n'
        '          <button type="button"\n'
        '                  id="geo-scope-trigger-btn"\n'
        '                  class="flex items-center gap-1 sm:gap-1.5 px-1.5 sm:px-2.5 py-0.5 sm:py-1 rounded-full text-xs font-mono border border-__COLOR__-300 dark:border-__COLOR__-800/60 bg-__COLOR__-50/70 dark:bg-__COLOR__-950/30 text-__COLOR__-700 dark:text-__COLOR__-300 hover:bg-__COLOR__-100 dark:hover:bg-__COLOR__-900/40 transition select-none focus:outline-none"\n'
        '                  aria-expanded="false"\n'
        '                  aria-haspopup="dialog"\n'
        '                  onclick="toggleGeoScopeModal(event)">\n'
        '            <span class="w-1.5 h-1.5 rounded-full bg-__COLOR__-500 animate-pulse shrink-0"></span>\n'
        '            <span id="geo-scope-display-label" class="hidden sm:inline font-bold uppercase tracking-wider text-[10px]">\n'
        '              {% if request.geographic_scope %}{{ request.geographic_scope|upper }}{% else %}GLOBAL MESH{% endif %}\n'
        '            </span>\n'
        '            <svg class="w-3 h-3 text-__COLOR__-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">\n'
        '              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"/>\n'
        '            </svg>\n'
        '          </button>\n'
        '        </div>'
    )
    if config.get("show_geo_scope"):
        slot_geo_scope = _geo_capsule
    elif domain_badge_text:
        # Geo pruned (e.g. poly/chat): authenticated branch falls back to badge
        # so domain context is retained — still never side-by-side with geo.
        slot_geo_scope = _badge_markup
    else:
        slot_geo_scope = ""

    slot_descriptor_pill = (
        _badge_markup
        if domain_badge_text
        else '        <!-- Brandmark Descriptor Pill (Unauthenticated Session) -->\n'
        '        <div id="brand-descriptor-pill"\n'
        '             class="hidden sm:inline-flex items-center px-2 py-0.5 rounded-full border border-slate-200 dark:border-slate-800 bg-slate-100/80 dark:bg-slate-800/80 text-[10px] font-mono font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400 shrink-0 select-none">\n'
        '          __APP_DESCRIPTOR__\n'
        '        </div>'
    )

    # Shopping Cart — opt-in Drawer Trigger (Slot 5), before Notifications.
    slot_cart = (
        '        <!-- Shopping Cart Drawer Trigger -->\n'
        '        <button\n'
        '          id="header-cart-btn"\n'
        '          type="button"\n'
        '          class="relative p-2 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition active:scale-95"\n'
        '          title="Open Order Tray"\n'
        '          aria-label="Shopping Cart"\n'
        '        >\n'
        '          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">\n'
        '            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />\n'
        '          </svg>\n'
        '          <span\n'
        '            id="cart-count-badge"\n'
        '            class="hidden absolute -top-0.5 -right-0.5 min-w-[18px] h-[18px] px-1 rounded-full bg-__COLOR__-500 text-white dark:text-slate-950 text-[10px] font-mono font-bold items-center justify-center shadow-sm"\n'
        '          >0</span>\n'
        '        </button>'
        if config.get("show_cart")
        else ""
    )

    slot_notifications = (
        '        <!-- Layer 1 Notification Bell & Drawer (iyou_noti) -->\n'
        '        <div id="notification-bell-container" class="relative inline-block text-left shrink-0">\n'
        '          <button\n'
        '            id="notification-bell-btn"\n'
        '            type="button"\n'
        '            data-noti-base-url="{{ noti_base_url|default:\'https://noti.iyou.me\' }}"\n'
        '            data-noti-token="{{ noti_bell_token|default:\'\' }}"\n'
        '            data-noti-did="{{ noti_active_did|default:\'\' }}"\n'
        '            aria-label="Notifications"\n'
        '            aria-expanded="false"\n'
        '            aria-controls="notification-drawer"\n'
        '            aria-haspopup="dialog"\n'
        '            title="Notifications"\n'
        '            class="relative p-1.5 text-slate-500 dark:text-slate-400 hover:text-__COLOR__-600 dark:hover:text-__COLOR__-400 transition rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800/60 focus:outline-none shrink-0"\n'
        '          >\n'
        '            <svg class="w-4 h-4 sm:w-5 sm:h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2" aria-hidden="true">\n'
        '              <path stroke-linecap="round" stroke-linejoin="round" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"/>\n'
        '            </svg>\n'
        '            <span\n'
        '              id="notification-bell-badge"\n'
        '              class="hidden absolute -top-0.5 -right-0.5 min-w-[16px] h-4 px-1 rounded-full bg-blue-500 text-white text-[10px] font-mono font-bold leading-4 items-center justify-center shadow-sm pointer-events-none"\n'
        '            ></span>\n'
        '          </button>\n'
        '\n'
        '          <!-- Notification Drawer (z-50; mutually exclusive with #iyou-chat-dock-panel) -->\n'
        '          <div\n'
        '            id="notification-drawer"\n'
        '            role="dialog"\n'
        '            aria-label="Notifications"\n'
        '            aria-hidden="true"\n'
        '            class="hidden fixed inset-x-2 top-[4.25rem] sm:absolute sm:inset-x-auto sm:right-0 sm:top-auto sm:mt-2 sm:w-96 max-w-[calc(100vw-1rem)] z-50 rounded-xl bg-white dark:bg-[#0B0F19] border border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 shadow-2xl overflow-hidden font-mono"\n'
        '          >\n'
        '            <!-- Drawer Header -->\n'
        '            <div class="px-3 py-2.5 border-b border-slate-200 dark:border-slate-800 bg-slate-50/90 dark:bg-slate-950/80 flex items-center justify-between gap-2">\n'
        '              <div class="flex items-center gap-2 min-w-0">\n'
        '                <span id="noti-live-dot" class="w-2 h-2 rounded-full bg-slate-400 shrink-0" title="Connection status"></span>\n'
        '                <span class="text-xs font-bold tracking-wider uppercase text-slate-800 dark:text-slate-100 truncate">Notifications</span>\n'
        '              </div>\n'
        '              <div class="flex items-center gap-1.5 shrink-0">\n'
        '                <button\n'
        '                  id="noti-mark-all-btn"\n'
        '                  type="button"\n'
        '                  class="px-2 py-1 rounded-md text-[10px] font-semibold text-blue-600 dark:text-blue-400 hover:bg-blue-50 dark:hover:bg-blue-950/50 transition"\n'
        '                >\n'
        '                  Mark all read\n'
        '                </button>\n'
        '                <button\n'
        '                  id="noti-drawer-close-btn"\n'
        '                  type="button"\n'
        '                  aria-label="Close notifications"\n'
        '                  class="px-1.5 py-0.5 rounded-md text-xs text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition"\n'
        '                >\n'
        '                  ✕\n'
        '                </button>\n'
        '              </div>\n'
        '            </div>\n'
        '\n'
        '            <!-- Lane Filter Pills -->\n'
        '            <div class="px-3 py-2 border-b border-slate-100 dark:border-slate-800/80 bg-white dark:bg-[#0B0F19] flex items-center gap-1.5 overflow-x-auto" role="tablist" aria-label="Notification priority lanes">\n'
        '              <button type="button" data-noti-lane="all" aria-pressed="true" class="noti-lane-pill px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-blue-500 text-white transition shrink-0">All</button>\n'
        '              <button type="button" data-noti-lane="urgent" aria-pressed="false" class="noti-lane-pill px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-slate-100 dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-800 transition shrink-0">Urgent</button>\n'
        '              <button type="button" data-noti-lane="standard" aria-pressed="false" class="noti-lane-pill px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-slate-100 dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-800 transition shrink-0">Standard</button>\n'
        '              <button type="button" data-noti-lane="quiet" aria-pressed="false" class="noti-lane-pill px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider bg-slate-100 dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-800 transition shrink-0">Quiet</button>\n'
        '            </div>\n'
        '\n'
        '            <!-- Scrollable Feed Container -->\n'
        '            <div id="noti-drawer-list" class="max-h-96 overflow-y-auto divide-y divide-slate-100 dark:divide-slate-800/70 bg-white dark:bg-[#0B0F19]" role="region" aria-live="polite">\n'
        '              <div class="px-4 py-6 text-center text-[11px] text-slate-400">Loading notifications...</div>\n'
        '            </div>\n'
        '\n'
        '            <!-- Drawer Footer -->\n'
        '            <div class="px-3 py-2 border-t border-slate-200 dark:border-slate-800 bg-slate-50/90 dark:bg-slate-950/80 flex items-center justify-between gap-2 text-[11px]">\n'
        '              <a\n'
        '                id="noti-open-inbox-link"\n'
        '                href="{{ noti_base_url|default:\'https://noti.iyou.me\' }}/"\n'
        '                target="_blank"\n'
        '                rel="noopener noreferrer"\n'
        '                class="font-semibold text-blue-600 dark:text-blue-400 hover:underline"\n'
        '              >\n'
        '                Open Full Inbox ↗\n'
        '              </a>\n'
        '              <a\n'
        '                id="noti-preferences-link"\n'
        '                href="{{ noti_base_url|default:\'https://noti.iyou.me\' }}/preferences/"\n'
        '                target="_blank"\n'
        '                rel="noopener noreferrer"\n'
        '                class="text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 hover:underline"\n'
        '              >\n'
        '                Focus &amp; Quiet Hours\n'
        '              </a>\n'
        '            </div>\n'
        '          </div>\n'
        '        </div>\n'
        '        <script defer src="{% static \'js/notification_bell.js\' %}"></script>'
        if config.get("show_notifications")
        else ""
    )

    slot_persona = (
        '        <!-- Persona Enclave Partial -->\n'
        '        {% include "includes/_persona_enclave.html" %}'
        if config.get("show_persona")
        else ""
    )

    slot_profile_edit = (
        '        <a href="{% if local_dashboard_url %}{{ local_dashboard_url }}{% else %}https://wun.iyou.me/dashboard{% endif %}" class="hidden md:inline-flex text-xs text-slate-500 dark:text-slate-400 hover:text-__COLOR__-600 dark:hover:text-__COLOR__-400 transition font-mono" title="Edit Profile & Settings">\n'
        '          [ ⚙️ Edit ]\n'
        '        </a>'
        if config.get("show_profile_edit")
        else ""
    )

    slot_sign_out = (
        '        <a href="{% url \'oidc_logout\' %}" class="hidden md:inline-flex text-xs font-mono text-slate-500 dark:text-slate-400 hover:text-rose-600 dark:hover:text-rose-400 transition ml-1">\n'
        '          Sign Out\n'
        '        </a>'
        if config.get("show_sign_out")
        else ""
    )

    # L2 Toggle — baked statically when show_l2_toggle is True (matrix opt-in);
    # otherwise retain the Django {% if SHOW_L2_TOGGLE %} gate for backward
    # compatibility with runtime env overrides.
    l2_button_inner = (
        '      <button id="l2-toggle-header-btn" type="button"\n'
        '              onclick="toggleL2Header()"\n'
        '              title="Toggle __L2_LABEL__ (L2)"\n'
        '              aria-label="Toggle __L2_LABEL__"\n'
        '              class="flex items-center justify-center p-1.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/80 hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-500 dark:text-slate-400 transition text-xs shrink-0">\n'
        '        <svg class="w-4 h-4 stroke-current stroke-2" fill="none" viewBox="0 0 24 24">\n'
        '          <path d="M4 6h16M4 12h16M4 18h7"/>\n'
        '        </svg>\n'
        '      </button>'
    )
    if config.get("show_l2_toggle"):
        slot_l2 = (
            '      <!-- Persistent L2 Toggle (__L2_LABEL__ Restore) -->\n'
            + l2_button_inner
        )
    else:
        slot_l2 = (
            '      <!-- Persistent L2 Toggle (__L2_LABEL__ Restore) -->\n'
            '      {% if SHOW_L2_TOGGLE %}\n'
            + l2_button_inner
            + '\n      {% endif %}'
        )

    # Deactivated L1 L2-toggle (verified in iyou_wun @14f4c32): the ≡ button
    # collided with the brand/persona lockup on narrow phones. Satellites that
    # still opt in keep the {% if SHOW_L2_TOGGLE %} gate above; wun emits only
    # the explanatory marker so no #l2-toggle-header-btn is ever rendered.
    if config.get("omit_l2_toggle"):
        slot_l2 = (
            '      <!-- L2 is collapsed from #l2-collapse-btn on Layer 2 and restored from the\n'
            '           Toolbar button in #collapsed-circle-pill-bar. No L1 collapser here:\n'
            '           the ≡ button collided with the brand/persona lockup on narrow phones.\n'
            '           window.toggleL2Header remains intact for both surviving controls. -->'
        )

    slot_theme = (
        '      <!-- Grey Outline Theme Switcher (Strictly Neutral Slate) -->\n'
        '      <button id="theme-toggle" type="button" class="p-2 rounded-lg text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/80 transition-colors focus:outline-none shrink-0" aria-label="Toggle theme">\n'
        '        <svg id="icon-sun" class="w-4 h-4 block dark:hidden" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2">\n'
        '          <path stroke-linecap="round" stroke-linejoin="round" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"/>\n'
        '        </svg>\n'
        '        <svg id="icon-moon" class="w-4 h-4 hidden dark:block" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2">\n'
        '          <path stroke-linecap="round" stroke-linejoin="round" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/>\n'
        '        </svg>\n'
        '      </button>'
        if config.get("show_theme_toggle")
        else ""
    )

    slots = {
        "__SLOT_SEARCH__": slot_search,
        "__SLOT_GEO_SCOPE__": slot_geo_scope,
        "__SLOT_DESCRIPTOR_PILL__": slot_descriptor_pill,
        "__SLOT_CART__": slot_cart,
        "__SLOT_NOTIFICATIONS__": slot_notifications,
        "__SLOT_PERSONA__": slot_persona,
        "__SLOT_PROFILE_EDIT__": slot_profile_edit,
        "__SLOT_SIGN_OUT__": slot_sign_out,
        "__SLOT_L2__": slot_l2,
        "__SLOT_THEME__": slot_theme,
    }

    html = STANDARD_HEADER
    for placeholder, expansion in slots.items():
        if expansion:
            html = html.replace(placeholder, expansion)
        else:
            # Remove the whole placeholder line so disabled slots leave no
            # blank-line residue (visual byte-equivalence for defaults).
            html = html.replace(placeholder + "\n", "")
            html = html.replace(placeholder, "")

    return (
        html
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

    config = get_l1_config(slug)
    if slug in DUAL_LOGO_APPS or config.get("dual_logo"):
        # Dual Light/Dark Logo — footer mirrors the header pair at
        # footer scale with pure-CSS theme toggling.
        light_src = config.get("logo_light_src", "img/logo_square_light.png")
        dark_src = config.get("logo_dark_src", "img/logo_square_dark.png")
        if slug in DUAL_LOGO_APPS:
            repo_root = Path(__file__).resolve().parent.parent.parent / f"iyou_{slug}"
            if (repo_root / "static/img/logo_square_dark.gif").is_file() or (repo_root / "apps/core/static/img/logo_square_dark.gif").is_file():
                dark_src = "img/logo_square_dark.gif"
        cls_footer_light = config.get(
            "logo_footer_class_light",
            "block dark:hidden h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-md border border-slate-200 dark:border-transparent group-hover:scale-105 transition-transform duration-200 select-none",
        )
        cls_footer_dark = config.get(
            "logo_footer_class_dark",
            "hidden dark:block h-20 w-20 sm:h-24 sm:w-24 rounded-2xl object-cover shadow-lg border border-transparent dark:border-gray-800 group-hover:scale-105 transition-transform duration-200 select-none",
        )
        mascot_block = f'''    <div class="relative group mb-4">
      <img src="{{% static '{light_src}' %}}" alt="{slug}" class="{cls_footer_light}" />
      <img src="{{% static '{dark_src}' %}}" alt="{slug}" class="{cls_footer_dark}" />
    </div>'''
    elif slug in APP_MASCOTS:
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
    if not skip_header and slug not in PRESERVE_LAYER_1_APPS:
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

    # Synchronize hive ecosystem registry
    if not dry_run:
        export_hive_registry()


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ecosystem header templates for an iyou_ app")
    parser.add_argument("slug", nargs="?", default="wun", help="App slug (default: wun). Roster: idp, link, wun, chat, meet, poly, name, hive, show, hear, clar, muse, ride, dctech, safe, talk, play, blog, help, draw, life, walk, stay, dev, spot, baba, dine, peer, noti, file")
    parser.add_argument("color", nargs="?", default=None, help=f"Tailwind color name (default: auto from slug). Options: {', '.join(VALID_COLORS)}")
    parser.add_argument("output_dir_pos", nargs="?", type=Path, default=None, help="Optional positional output directory (default: templates/includes/)")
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
    parser.add_argument(
        "--sync-hive",
        action="store_true",
        help="Export ecosystemRegistry.generated.ts to iyou_hive frontend",
    )
    args = parser.parse_args()

    # Keep the canonical roster SSOT byte-synchronized on every generation run.
    export_canonical_roster_md()

    if args.sync_hive:
        export_hive_registry()
        if not args.color and not args.output_dir and not args.output_dir_pos and args.slug == "wun":
            return

    slug = args.slug
    color = args.color or APP_COLORS.get(slug, "violet")
    output_dir = args.output_dir or args.output_dir_pos or Path("templates/includes")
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
