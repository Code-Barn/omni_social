#!/usr/bin/env python3
"""ecosystem_integration.py — Onboard a new app into the iyou_ sovereign mesh.

Performs all mechanical integration steps in a single run:
  1. Register in generate_templates.py ECOSYSTEM_LINKS
  2. Register in sync_ecosystem_specs.py TARGET_REPOS
  3. Generate Layer 0 + Layer 1 templates
  4. Run spec propagation
  5. Update satellite-coordination.md
  6. Update AGENT.md
  7. Update DEVELOPER_GUIDE.md
  8. Patch base.html (ecosystem layers, static CSS, pt-[108px])
  9. Patch settings.py (Rule 1, scopes, admin DID, OIDC endpoints)
 10. Patch urls.py (Rule 5 logout view)

Usage:
    python ecosystem_integration.py <slug> <color> --repo-dir ~/CODE_BASE/iyou_<app>/

Example:
    python scripts/ecosystem_integration.py blog sky --repo-dir ~/CODE_BASE/iyou_blog/
    python ecosystem_integration.py nova blue --repo-dir ~/CODE_BASE/iyou_nova/
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

# ── Constants ───────────────────────────────────────────────────────────

HUB_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = HUB_ROOT / "scripts"

VALID_COLORS = [
    "amber", "purple", "emerald", "rose", "cyan", "teal",
    "indigo", "blue", "pink", "orange", "lime", "sky",
    "violet", "fuchsia", "red", "green", "yellow", "zinc",
]

PKCE_TICKET_TARGETS = [
    "Rule 1 — Proxy Header",
    "Rule 2 — Public Client",
    "Rule 3 — State Relay",
    "Rule 4 — Profile Anchoring",
    "Scope Alignment",
    "Privilege Evaluation",
    "Dirty-FFlag Pattern",
    "Exception Guard",
    "Secret Stripping",
    "Rule 5 — Logout View",
]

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


def _step(num: int, msg: str) -> None:
    print(_c("cyan", f"\n── Step {num} ── ") + _c("bold", msg))


def _ok(msg: str) -> None:
    print(_c("green", f"  ✓ {msg}"))


def _warn(msg: str) -> None:
    print(_c("yellow", f"  ⚠ {msg}"))


def _fail(msg: str) -> None:
    print(_c("red", f"  ✗ {msg}"))


# ── Repo layout detection ───────────────────────────────────────────────

def detect_layout(repo_dir: Path) -> str:
    """Detect template directory structure. Returns 'flat', 'django', or 'deep'."""
    if (repo_dir / "apps" / "core" / "templates" / "core").is_dir():
        return "deep"
    if (repo_dir / "apps" / "core" / "templates").is_dir():
        return "django"
    return "flat"


def includes_relpath(layout: str) -> str:
    """Return the relative path from repo root to the includes directory."""
    if layout == "deep":
        return "apps/core/templates/core/includes"
    if layout == "django":
        return "apps/core/templates/includes"
    return "templates/includes"


def template_include_path(layout: str) -> str:
    """Return the Django {% include %} path prefix for includes."""
    if layout == "deep":
        return "core/includes"
    return "includes"


def base_html_path(layout: str) -> Path:
    """Return the path to base.html relative to repo root."""
    if layout == "deep":
        return Path("apps/core/templates/core/base.html")
    if layout == "django":
        return Path("apps/core/templates/base.html")
    return Path("templates/base.html")


# ── File helpers ────────────────────────────────────────────────────────

def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _has_module(repo_dir: Path, module: str) -> bool:
    """True if `module` is importable in the repo's venv (or system python)."""
    python = repo_dir / ".venv" / "bin" / "python"
    if not python.exists():
        python = repo_dir / "venv" / "bin" / "python"
    cmd = [str(python), "-c", f"import {module}"]
    try:
        return subprocess.run(cmd, capture_output=True, timeout=30).returncode == 0
    except Exception:
        return False


def _write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def _insert_after(path: Path, anchor: str, lines: str) -> bool:
    """Insert `lines` after the first occurrence of `anchor` in file."""
    content = _read(path)
    if anchor not in content:
        return False
    content = content.replace(anchor, anchor + "\n" + lines, 1)
    _write(path, content)
    return True


def _replace(path: Path, old: str, new: str) -> bool:
    content = _read(path)
    if old not in content:
        return False
    content = content.replace(old, new, 1)
    _write(path, content)
    return True


def _replace_all(path: Path, old: str, new: str) -> int:
    content = _read(path)
    count = content.count(old)
    if count == 0:
        return 0
    content = content.replace(old, new)
    _write(path, content)
    return count


# ── Step 1: Register in generate_templates.py ──────────────────────────

def step1_register_generate(slug: str, color: str) -> bool:
    _step(1, "Register in generate_templates.py")
    path = SCRIPT_DIR / "generate_templates.py"
    content = _read(path)

    # Check if already registered
    if f'("{slug}",' in content:
        _warn(f"'{slug}' already in ECOSYSTEM_LINKS, skipping")
        return True

    # Insert before the last entry (help) or append before the closing bracket
    # Find the last entry line (help)
    help_line = '    ("help", "https://help.iyou.me"),'
    new_line = f'    ("{slug}", "https://{slug}.iyou.me"),'
    if not _replace(path, help_line, new_line + "\n" + help_line):
        # Fallback: insert before closing bracket
        if not _replace(path, "]\n\nECOSYSTEM_BAR_TEMPLATE", new_line + "\n]\n\nECOSYSTEM_BAR_TEMPLATE"):
            _fail("Could not find insertion point in ECOSYSTEM_LINKS")
            return False

    # Update roster count in docstring
    content = _read(path)
    m = re.search(r"(\d+)-App Ecosystem Roster", content)
    if m:
        old_count = m.group(1)
        new_count = str(int(old_count) + 1)
        _replace(path, f"{old_count}-App Ecosystem Roster", f"{new_count}-App Ecosystem Roster")

    # Update roster line in docstring
    content = _read(path)
    roster_re = re.compile(r"((?:[a-z]+\s*/\s*)+[a-z]+)")
    m = roster_re.search(content)
    if m and m.group(1).startswith("idp /"):
        old_roster = m.group(1)
        slugs = [s.strip() for s in old_roster.split("/")]
        # Insert new slug before 'help' (last)
        if slug not in slugs:
            slugs.insert(-1, slug)  # before 'help'
            new_roster = " / ".join(slugs)
            _replace(path, old_roster, new_roster)

    # Update help text
    content = _read(path)
    m = re.search(r'Roster: ([^\"]+)', content)
    if m:
        old_roster_help = m.group(1)
        slugs = [s.strip() for s in old_roster_help.split(",")]
        if slug not in slugs:
            slugs.insert(-1, slug)  # before 'help'
            new_roster_help = ", ".join(slugs)
            _replace(path, old_roster_help, new_roster_help)

    _ok(f"Registered '{slug}' in ECOSYSTEM_LINKS")
    return True


# ── Step 2: Register in sync_ecosystem_specs.py ────────────────────────

def step2_register_sync(slug: str, repo_dir: Path) -> bool:
    _step(2, "Register in sync_ecosystem_specs.py")
    path = HUB_ROOT / "scripts" / "sync_ecosystem_specs.py"
    repo_path_str = str(repo_dir.resolve())

    content = _read(path)
    if repo_path_str in content:
        _warn(f"Repository path already in TARGET_REPOS, skipping")
        return True

    # Insert before the last entry or before the closing bracket
    # Find the last repo entry
    last_entry_pattern = re.compile(r'    "/Users/macuser/CODE_BASE/[^"]+",\n\]')
    m = last_entry_pattern.search(content)
    if m:
        insert_pos = m.start()
        new_entry = f'    "{repo_path_str}",\n'
        content = content[:insert_pos] + new_entry + content[insert_pos:]
        _write(path, content)
        _ok(f"Added {repo_dir.name} to TARGET_REPOS")
        return True

    _fail("Could not find insertion point in TARGET_REPOS")
    return False


# ── Step 3: Generate templates ─────────────────────────────────────────

def step3_generate_templates(slug: str, color: str, repo_dir: Path, layout: str) -> bool:
    _step(3, "Generate templates")
    output_dir = repo_dir / includes_relpath(layout)

    result = subprocess.run(
        [sys.executable, str(SCRIPT_DIR / "generate_templates.py"),
         slug, color, "--output-dir", str(output_dir)],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        _fail(f"generate_templates.py failed:\n{result.stderr}")
        return False

    for line in result.stdout.strip().split("\n"):
        _ok(line)
    return True


# ── Step 4: Run spec propagation ───────────────────────────────────────

def step4_sync_specs() -> bool:
    _step(4, "Run spec propagation")
    result = subprocess.run(
        [sys.executable, str(HUB_ROOT / "scripts" / "sync_ecosystem_specs.py")],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        _fail(f"sync_ecosystem_specs.py failed:\n{result.stderr}")
        return False
    for line in result.stdout.strip().split("\n"):
        print(f"  {line}")
    return True


# ── Step 5: Update satellite-coordination.md ───────────────────────────

def step5_update_coordination(slug: str, color: str, repo_dir: Path, description: str) -> bool:
    _step(5, "Update satellite-coordination.md")
    path = HUB_ROOT / "docs" / "satellite-coordination.md"
    repo_name = repo_dir.name
    content = _read(path)

    # 5a: Update roster count (only if slug not already present)
    content = _read(path)
    if f"| {repo_name} |" not in content:
        m = re.search(r"(\d+)-App Ecosystem Roster", content)
        if m:
            old_count = m.group(1)
            new_count = str(int(old_count) + 1)
            _replace(path, f"{old_count}-App Ecosystem Roster", f"{new_count}-App Ecosystem Roster")

    # 5b: Add table row after iyou_blog (or after the last ecosystem bar app)
    todo_link = f"[TODO.md](../../../{repo_name}/TODO.md)"
    new_row = (
        f"| {repo_name} | `~/{repo_dir.parent.name}/{repo_name}/` | {todo_link} "
        f"| \U0001f7e1 Onboarding | {description} |"
    )

    # Find the last ecosystem bar app row and insert after (stop at Supporting Projects table)
    content = _read(path)
    lines = content.split("\n")
    insert_idx = None
    already_present = False
    for i, line in enumerate(lines):
        if line.strip().startswith("### Supporting Projects"):
            break
        if re.match(r"\| (iyou_|dc_)", line):
            insert_idx = i + 1
            if f"| {repo_name} |" in line:
                already_present = True

    if already_present:
        _warn(f"{repo_name} already in ecosystem bar table, skipping")
    elif insert_idx is not None:
        lines.insert(insert_idx, new_row)
        _write(path, "\n".join(lines))
        _ok(f"Added {repo_name} to ecosystem bar table")

    # 5c: Add slug to PKCE ticket target lists
    for ticket_name in PKCE_TICKET_TARGETS:
        # Find the line with this ticket and add slug to the target list
        content = _read(path)
        pattern = re.compile(
            rf"(\| {re.escape(ticket_name)} \| )([^|]*?)( \| Open \|)"
        )
        m = pattern.search(content)
        if m and slug not in m.group(2):
            old_targets = m.group(2).strip()
            new_targets = f"{old_targets}, {slug}"
            new_line = f"{m.group(1)}{new_targets}{m.group(3)}"
            content = content[:m.start()] + new_line + content[m.end():]
            _write(path, content)

    _ok("Updated PKCE ticket target lists")
    return True


# ── Step 6: Update AGENT.md ────────────────────────────────────────────

def step6_update_agent(slug: str, color: str, repo_dir: Path, description: str) -> bool:
    _step(6, "Update AGENT.md")
    path = HUB_ROOT / "AGENT.md"
    content = _read(path)
    repo_name = repo_dir.name

    # 6a: Update roster count (only if slug not already present)
    content = _read(path)
    if f"| {repo_name} |" not in content:
        m = re.search(r"(\d+)-App Ecosystem Roster", content)
        if m:
            old_count = m.group(1)
            new_count = str(int(old_count) + 1)
            _replace(path, f"{old_count}-App Ecosystem Roster", f"{new_count}-App Ecosystem Roster")

    # 6b: Update roster line
    content = _read(path)
    roster_re = re.compile(r"((?:[a-z]+\s*/\s*)+[a-z]+)")
    m = roster_re.search(content)
    if m and m.group(1).startswith("idp /"):
        old_roster = m.group(1)
        slugs = [s.strip() for s in old_roster.split("/")]
        if slug not in slugs:
            slugs.insert(-1, slug)
            new_roster = " / ".join(slugs)
            _replace(path, old_roster, new_roster)

    # 6c: Add to template locations
    layout = detect_layout(repo_dir)
    layout_label = {"flat": "Flat", "django": "Django project", "deep": "Django project (deep)"}[layout]
    includes = includes_relpath(layout)
    # Find the right category line and append the slug
    content = _read(path)
    pattern = re.compile(rf"(\*\*{layout_label}:\*\* `{includes}/` — )([^\n]+)")
    m = pattern.search(content)
    if m and slug not in m.group(2):
        old_list = m.group(2).strip()
        new_list = f"{old_list}, {slug}"
        _replace(path, m.group(0), f"{m.group(1)}{new_list}")

    # 6d: Add color assignment row
    content = _read(path)
    last_color_row = re.search(r"\| iyou_\w+ \| \w+ \| \w+ \| [^\n]+\n", content)
    if last_color_row and f"| {repo_name} |" not in content:
        insert_pos = last_color_row.end()
        new_row = f"| {repo_name} | {color} | {slug} | {description} |\n"
        content = content[:insert_pos] + new_row + content[insert_pos:]
        _write(path, content)

    # 6e: Remove the assigned color from "Available colors" list
    content = _read(path)
    avail_pattern = re.compile(r"(?:### Available colors for new apps\n)((?:`\w+`\s*)+)")
    m = avail_pattern.search(content)
    if m:
        colors = re.findall(r"`(\w+)`", m.group(1))
        if color in colors:
            colors.remove(color)
            new_colors_str = " ".join(f"`{c}`" for c in colors)
            _replace(path, m.group(0), f"### Available colors for new apps\n{new_colors_str}")

    # 6f: Add open issue
    content = _read(path)
    # Find the last numbered open issue
    issue_matches = list(re.finditer(r"^\d+\. \*\*[^*]+\*\*", content, re.MULTILINE))
    if issue_matches and f"**{repo_name}**" not in content:
        last_issue = issue_matches[-1]
        # Extract the number
        num_match = re.match(r"(\d+)", content[last_issue.start():])
        if num_match:
            next_num = int(num_match.group(1)) + 1
            insert_pos = content.index("\n", last_issue.end()) + 1
            new_issue = (
                f"{next_num}. **{repo_name}** — \U0001f7e1 Onboarding. "
                f"Needs PKCE migration, static Tailwind CSS, secret stripping.\n"
            )
            content = content[:insert_pos] + new_issue + content[insert_pos:]
            _write(path, content)

    _ok(f"Updated AGENT.md with {repo_name}")
    return True


# ── Step 7: Update DEVELOPER_GUIDE.md ──────────────────────────────────

def step7_update_devguide(slug: str, color: str, repo_dir: Path, description: str) -> bool:
    _step(7, "Update DEVELOPER_GUIDE.md")
    path = HUB_ROOT / "docs" / "OMNI_SOCIAL_DEVELOPER_GUIDE.md"
    content = _read(path)
    repo_name = repo_dir.name

    # 7a: Update satellite count in status line (only if slug not already present)
    content = _read(path)
    repo_name = repo_dir.name
    slug_present = f"| {repo_name} |" in content

    if not slug_present:
        m = re.search(r"All (\d+) satellite", content)
        if m:
            old_count = m.group(1)
            new_count = str(int(old_count) + 1)
            _replace(path, f"All {old_count} satellite", f"All {new_count} satellite")

    # 7b: Update ecosystem bar apps header count (only if slug not already present)
    if not slug_present:
        m = re.search(r"### Ecosystem Bar Apps \((\d+)", content)
        if m:
            old_count = m.group(1)
            new_count = str(int(old_count) + 1)
            _replace(path, f"### Ecosystem Bar Apps ({old_count}", f"### Ecosystem Bar Apps ({new_count}")

    # 7c: Add row to ecosystem bar apps table
    content = _read(path)
    last_app_row = re.search(r"\| \d+ \| (iyou_\w+|dc_\w+) \| [^\n]+\n", content)
    if last_app_row and f"| {repo_name} |" not in content:
        # Extract the last row number
        num_match = re.match(r"\| (\d+)", content[last_app_row.start():])
        if num_match:
            next_num = int(num_match.group(1)) + 1
            insert_pos = last_app_row.end()
            new_row = (
                f"| {next_num} | {repo_name} | `~/{repo_dir.parent.name}/{repo_name}/` "
                f"| Django | {slug} | {color} | {description} |\n"
            )
            content = content[:insert_pos] + new_row + content[insert_pos:]
            _write(path, content)

    # 7d: Update satellite count in Layer 1 description (only if slug not already present)
    if not slug_present:
        content = _read(path)
        m = re.search(r"All (\d+) satellite apps \(excluding", content)
        if m:
            old_count = m.group(1)
            new_count = str(int(old_count) + 1)
            _replace(path, f"All {old_count} satellite apps (excluding", f"All {new_count} satellite apps (excluding")

    # 7e: Add to template output paths table
    content = _read(path)
    last_output_row = re.search(r"\| (iyou_\w+|dc_\w+) \| `[^`]+` \|\n", content)
    if last_output_row and f"| {repo_name} |" not in content:
        insert_pos = last_output_row.end()
        new_row = f"| {repo_name} | `~/{repo_dir.parent.name}/{repo_name}/{includes_relpath(detect_layout(repo_dir))}/` |\n"
        content = content[:insert_pos] + new_row + content[insert_pos:]
        _write(path, content)

    # 7f: Add color assignment row
    content = _read(path)
    last_color_row = re.search(r"\| iyou_\w+ \| \w+ \| [^\n]+\n", content)
    if last_color_row and f"| {repo_name} |" not in content:
        insert_pos = last_color_row.end()
        new_row = f"| {repo_name} | {color} | {description} |\n"
        content = content[:insert_pos] + new_row + content[insert_pos:]
        _write(path, content)

    # 7g: Remove assigned color from "Available colors"
    content = _read(path)
    avail_pattern = re.compile(r"(?:1\. Pick an unused color from: )((?:`\w+`\s*)+)")
    m = avail_pattern.search(content)
    if m:
        colors = re.findall(r"`(\w+)`", m.group(1))
        if color in colors:
            colors.remove(color)
            new_colors_str = " ".join(f"`{c}`" for c in colors)
            _replace(path, m.group(0), f"1. Pick an unused color from: {new_colors_str}")

    # 7h: Add URL to ecosystem URLs block
    content = _read(path)
    if f"https://{slug}.iyou.me" not in content:
        # Find the last URL line
        url_pattern = re.compile(r"https://\w+\.iyou\.me\s+—\s+\w+\n")
        last_url = None
        for m in url_pattern.finditer(content):
            last_url = m
        if last_url:
            insert_pos = last_url.end()
            url = f"https://{slug}.iyou.me"
            new_url = f"{url}{' ' * max(1, 25 - len(url))}— {slug}\n"
            content = content[:insert_pos] + new_url + content[insert_pos:]
            _write(path, content)

    # 7i: Update ecosystem bar order line (anchored on the roster line starting with 'idp /')
    content = _read(path)
    bar_order_re = re.compile(r"((?:[a-z]+\s*/\s*)+[a-z]+)")
    # Find the one in the "Ecosystem bar order" section
    for m in bar_order_re.finditer(content):
        old_roster = m.group(1)
        if not old_roster.startswith("idp /"):
            continue
        slugs = [s.strip() for s in old_roster.split("/")]
        if slug not in slugs:
            slugs.insert(-1, slug)
            new_roster = " / ".join(slugs)
            _replace(path, old_roster, new_roster)
            break

    # 7j: Update clone command
    content = _read(path)
    if repo_name not in content:
        clone_pattern = re.compile(r"(iyou_play)( iyou_home)")
        m = clone_pattern.search(content)
        if m:
            _replace(path, m.group(0), f"{m.group(1)} {repo_name}{m.group(2)}")

    # 7k: Add to regenerating all satellites
    content = _read(path)
    if f"blog sky" not in content and f"{slug} {color}" not in content:
        # Find the last deep layout line
        deep_pattern = re.compile(r"python generate_templates\.py \w+ \w+ --output-dir [^\n]+/apps/core/templates/core/includes/\n")
        last_deep = None
        for m in deep_pattern.finditer(content):
            last_deep = m
        if last_deep:
            insert_pos = last_deep.end()
            new_cmd = f"python scripts/generate_templates.py {slug} {color} --output-dir ~/CODE_BASE/{repo_name}/{includes_relpath(detect_layout(repo_dir))}/\n"
            content = content[:insert_pos] + new_cmd + content[insert_pos:]
            _write(path, content)

    _ok(f"Updated DEVELOPER_GUIDE.md with {repo_name}")
    return True


# ── Step 8: Patch base.html ────────────────────────────────────────────

def step8_patch_base_html(slug: str, color: str, repo_dir: Path, layout: str) -> bool:
    _step(8, "Patch base.html")
    rel = base_html_path(layout)
    base_path = repo_dir / rel

    if not base_path.exists():
        _warn(f"base.html not found at {rel}, skipping patch")
        return False

    content = _read(base_path)
    include_prefix = template_include_path(layout)
    changed = False

    # 8a: Add {% load static %} if missing
    if "{% load static %}" not in content and "{% load static " not in content:
        # Insert after <html lang="en"> or at the top
        if '<html lang="en">' in content:
            content = content.replace(
                '<html lang="en">',
                '<html lang="en">\n{% load static %}',
            )
            changed = True
            _ok("Added {% load static %}")

    # 8b: Replace cdn.tailwindcss.com with static CSS reference
    if "cdn.tailwindcss.com" in content:
        # Comment out the CDN script
        content = content.replace(
            '<script src="https://cdn.tailwindcss.com"></script>',
            '<!-- REPLACE WITH STATIC TAILWIND CSS - Rule 7 compliance -->\n'
            '  <!-- <script src="https://cdn.tailwindcss.com"></script> -->\n'
            '  <link rel="stylesheet" href="{% static \'css/output.css\' %}">',
        )
        changed = True
        _ok("Replaced cdn.tailwindcss.com with static CSS reference")

        # Remove inline tailwind.config block if present
        config_pattern = re.compile(
            r"<script>\s*tailwind\.config\s*=\s*\{[^}]*\}[^<]*</script>",
            re.DOTALL,
        )
        if config_pattern.search(content):
            content = config_pattern.sub("", content)
            _ok("Removed inline tailwind.config block")

    # 8c: Add tailwind safe init include if missing
    if "_tailwind_safe_init.html" not in content:
        # Insert after the CSS link or after </style>
        insert_after_patterns = [
            ("<link rel=\"stylesheet\"",
             f'  {{% include "{include_prefix}/_tailwind_safe_init.html" %}}'),
            ("</style>",
             f'  {{% include "{include_prefix}/_tailwind_safe_init.html" %}}'),
        ]
        for anchor, insertion in insert_after_patterns:
            if anchor in content:
                content = content.replace(anchor, anchor + "\n" + insertion, 1)
                changed = True
                _ok("Added _tailwind_safe_init.html include")
                break

    # 8d: Add ecosystem bar + standard header includes if missing
    if "_ecosystem_bar.html" not in content:
        # Find <body> tag and insert after it
        body_patterns = [
            ("<body",
             f'<body class="bg-gray-100 min-h-screen">\n'
             f'  {{% include "{include_prefix}/_ecosystem_bar.html" %}}\n'
             f'  {{% include "{include_prefix}/_standard_header.html" %}}'),
            ("<body class=",
             None),  # handle separately
        ]

        # Try to replace existing <body ...> with ecosystem layers
        body_re = re.compile(r'<body[^>]*>')
        m = body_re.search(content)
        if m:
            new_body = (
                f'<body class="bg-gray-100 min-h-screen">\n'
                f'  {{% include "{include_prefix}/_ecosystem_bar.html" %}}\n'
                f'  {{% include "{include_prefix}/_standard_header.html" %}}'
            )
            content = content[:m.start()] + new_body + content[m.end():]
            changed = True
            _ok("Added ecosystem bar + standard header includes")

    # 8e: Add pt-[108px] to <main> if missing
    if "pt-[108px]" not in content:
        main_re = re.compile(r'<main([^>]*)>')
        m = main_re.search(content)
        if m:
            attrs = m.group(1)
            if "pt-" not in attrs:
                clean_attrs = attrs.strip().replace("class=", "").strip("\"' ")
                new_main = f'<main class="pt-[108px] {clean_attrs}">'
                content = content[:m.start()] + new_main + content[m.end():]
                changed = True
                _ok("Added pt-[108px] to <main>")
            else:
                _warn("<main> already has pt- classes, review manually")
        else:
            # No <main> found — insert before </body>
            if "</body>" in content:
                main_tag = (
                    f'\n  <main class="pt-[108px]">\n'
                    f'    {{% block content %}}{{% endblock %}}\n'
                    f'  </main>\n'
                )
                content = content.replace("</body>", main_tag + "</body>")
                changed = True
                _ok("Added <main> with pt-[108px]")

    if changed:
        _write(base_path, content)
        _ok(f"Patched {rel}")
    else:
        _ok(f"{rel} already compliant or no changes needed")

    return True


# ── Step 9: Patch settings.py ──────────────────────────────────────────

def step9_patch_settings(slug: str, repo_dir: Path) -> bool:
    _step(9, "Patch settings.py")
    settings_path = repo_dir / "config" / "settings.py"

    if not settings_path.exists():
        _warn("config/settings.py not found, skipping")
        return False

    content = _read(settings_path)
    changed = False

    # 9a: Add SECURE_PROXY_SSL_HEADER if missing
    if "SECURE_PROXY_SSL_HEADER" not in content:
        # Insert after the ALLOWED_HOSTS assignment (not inside environ.Env())
        anchor = 'ALLOWED_HOSTS = env("ALLOWED_HOSTS")'
        if anchor not in content:
            anchor = "ALLOWED_HOSTS"
        if anchor in content:
            _insert_after(
                settings_path,
                anchor,
                "\n\n# --- SSL / Proxy (Rule 1) ---\n"
                'SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")',
            )
            changed = True
            _ok("Added SECURE_PROXY_SSL_HEADER (Rule 1)")

    # 9b: Add OIDC_RP_SCOPES if missing
    content = _read(settings_path)
    if "OIDC_RP_SCOPES" not in content:
        # Insert after OIDC_RP_CLIENT_SECRET or OIDC_RP_CLIENT_ID
        for anchor in ["OIDC_RP_CLIENT_SECRET", "OIDC_RP_CLIENT_ID"]:
            if anchor in content:
                _insert_after(settings_path, anchor, '\nOIDC_RP_SCOPES = "openid profile email"')
                changed = True
                _ok("Added OIDC_RP_SCOPES")
                break

    # 9c: Add OIDC OP endpoints if missing
    content = _read(settings_path)
    for endpoint in ["OIDC_OP_LOGOUT_ENDPOINT", "OIDC_OP_JWKS_ENDPOINT"]:
        if endpoint not in content:
            # Insert after OIDC_OP_USER_ENDPOINT
            if "OIDC_OP_USER_ENDPOINT" in content:
                _insert_after(settings_path, "OIDC_OP_USER_ENDPOINT", f'\n{endpoint} = env("{endpoint}", default="")')
                changed = True
                _ok(f"Added {endpoint}")

    # 9d: Add OIDC_AUTHENTICATION_CALLBACK_URL if missing
    content = _read(settings_path)
    if "OIDC_AUTHENTICATION_CALLBACK_URL" not in content:
        if "OIDC_RP_SIGN_ALGO" in content:
            _insert_after(settings_path, "OIDC_RP_SIGN_ALGO", '\nOIDC_AUTHENTICATION_CALLBACK_URL = "oidc_authentication_callback"')
            changed = True
            _ok("Added OIDC_AUTHENTICATION_CALLBACK_URL")

    # 9e: Add ADMIN_DID if missing
    content = _read(settings_path)
    if "ADMIN_DID" not in content:
        if "LOGOUT_REDIRECT_URL" in content:
            _insert_after(settings_path, "LOGOUT_REDIRECT_URL", '\nADMIN_DID = env("ADMIN_DID", default="")')
            changed = True
            _ok("Added ADMIN_DID")

    # 9f: Update OIDC_RP_CLIENT_ID default to follow convention
    content = _read(settings_path)
    client_id_pattern = re.compile(r'OIDC_RP_CLIENT_ID\s*=\s*env\("OIDC_RP_CLIENT_ID",\s*default="[^"]*"\)')
    m = client_id_pattern.search(content)
    if m:
        new_default = f'{slug}-satellite-client'
        if new_default not in m.group(0):
            old_line = m.group(0)
            new_line = re.sub(r'default="[^"]*"', f'default="{new_default}"', old_line)
            _replace(settings_path, old_line, new_line)
            changed = True
            _ok(f"Updated OIDC_RP_CLIENT_ID default to '{new_default}'")

    if not changed:
        _ok("settings.py already compliant")
    return True


# ── Step 10: Patch urls.py ─────────────────────────────────────────────

def step10_patch_urls(slug: str, repo_dir: Path) -> bool:
    _step(10, "Patch urls.py")
    urls_path = repo_dir / "config" / "urls.py"

    if not urls_path.exists():
        _warn("config/urls.py not found, skipping")
        return False

    if not _has_module(repo_dir, "mozilla_django_oidc"):
        _warn("mozilla-django-oidc not installed in repo venv; skipping OIDC urls patch")
        return True

    content = _read(urls_path)
    changed = False

    # 10a: Add OIDCLogoutView import if missing
    if "OIDCLogoutView" not in content:
        if "from django.urls import" in content:
            content = content.replace(
                "from django.urls import",
                "from mozilla_django_oidc.views import OIDCLogoutView\nfrom django.urls import",
            )
            changed = True
            _ok("Added OIDCLogoutView import")

    # 10b: Add explicit logout path if missing
    if 'name="oidc_logout"' not in content:
        # Find the last urlpatterns entry
        if "urlpatterns" in content:
            # Insert before the closing bracket of urlpatterns
            close_bracket = content.rfind("]")
            if close_bracket != -1:
                logout_path = (
                    '    path("oidc/logout/", OIDCLogoutView.as_view(), name="oidc_logout"),\n'
                )
                content = content[:close_bracket] + logout_path + content[close_bracket:]
                changed = True
                _ok("Added oidc/logout/ path (Rule 5)")

    if changed:
        _write(urls_path, content)
    else:
        _ok("urls.py already compliant")

    return True


# ── Generate TODO.md for the target repo ───────────────────────────────

def generate_todo(slug: str, color: str, repo_dir: Path, layout: str) -> None:
    _step("T", "Generate TODO.md for target repo")
    todo_path = repo_dir / "TODO.md"
    repo_name = repo_dir.name

    if todo_path.exists():
        _warn("TODO.md already exists, skipping generation")
        return

    content = f"""# TODO.md — {repo_name}

**Ecosystem Status:** Onboarding
**Assigned Color:** {color}
**Layout:** {layout}
**Last updated:** Auto-generated by ecosystem_integration.py

---

## Layer 0 — Ecosystem Bar
- [x] `_ecosystem_bar.html` generated via `generate_templates.py`
- [x] `_standard_header.html` generated via `generate_templates.py`
- [x] `_tailwind_safe_init.html` generated via `generate_templates.py`
- [ ] Include templates in base.html
- [ ] Verify accent color renders correctly

## Layer 1 — PKCE Authentication
- [ ] Copy `auth_pkce.py` from `docs/ecosystem_shared/` into project
- [ ] Register `PKCEAuthenticationBackend` in AUTHENTICATION_BACKENDS
- [ ] Add PKCE URL routes (authorize, callback) to urls.py
- [ ] Remove `OIDC_RP_CLIENT_SECRET` from settings.py
- [ ] Verify `get_or_create(username=sub)` — no email fallback
- [ ] Verify `request.session.save()` before redirect

## Layer 2 — App-Specific
- [ ] Compile Tailwind CSS to `static/css/output.css` (Rule 7)
- [ ] Verify all auth state renders correctly (logged in/out)
- [ ] Test full OIDC login → callback → session flow

## Docs
- [ ] Create `AGENT.md` at repo root
- [ ] Create `README.md` at repo root if missing
- [ ] Verify `docs/ecosystem_shared/` populated

## Compliance
- [ ] Rule 1: SECURE_PROXY_SSL_HEADER in settings
- [ ] Rule 2: No OIDC_RP_CLIENT_SECRET
- [ ] Rule 3: Callback uses get_backend_kwargs()
- [ ] Rule 4: get_or_create(username=sub)
- [ ] Rule 5: oidc/logout/ in urls.py
- [ ] Rule 6: No ws://127.0.0.1 in templates
- [ ] Rule 7: No cdn.tailwindcss.com
- [ ] Rule 8: No hotlinked CDNs
- [ ] Rule 9: Backend inherits auth.Backend
"""

    _write(todo_path, content)
    _ok(f"Wrote TODO.md to {repo_dir.name}/")


def _safe_read(path: Path) -> str:
    """Read a file, returning '' if it does not exist."""
    try:
        return _read(path)
    except FileNotFoundError:
        return ""


def _exists_contains(path: Path, needle: str) -> str:
    """Return '✓' if file exists and contains needle, '⚠' if file exists but lacks it, '✗' if missing."""
    if not path.exists():
        return "✗"
    return "✓" if needle in _safe_read(path) else "⚠"


# ── Compliance report ──────────────────────────────────────────────────

def print_report(slug: str, color: str, repo_dir: Path, layout: str) -> None:
    print(_c("bold", "\n" + "═" * 60))
    print(_c("bold", f"  Integration Report: {repo_dir.name} ({slug}/{color})"))
    print(_c("bold", "═" * 60))

    report = [
        ("Hub: generate_templates.py", "✓" if f'("{slug}"' in _read(SCRIPT_DIR / "generate_templates.py") else "✗"),
        ("Hub: sync_ecosystem_specs.py", "✓" if str(repo_dir.resolve()) in _read(HUB_ROOT / "scripts" / "sync_ecosystem_specs.py") else "✗"),
        ("Hub: satellite-coordination.md", "✓" if slug in _read(HUB_ROOT / "docs" / "satellite-coordination.md") else "✗"),
        ("Hub: AGENT.md", "✓" if slug in _read(HUB_ROOT / "AGENT.md") else "✗"),
        ("Hub: DEVELOPER_GUIDE.md", "✓" if slug in _read(HUB_ROOT / "docs" / "OMNI_SOCIAL_DEVELOPER_GUIDE.md") else "✗"),
        (f"Repo: {includes_relpath(layout)}/_ecosystem_bar.html", "✓" if (repo_dir / includes_relpath(layout) / "_ecosystem_bar.html").exists() else "✗"),
        (f"Repo: {includes_relpath(layout)}/_standard_header.html", "✓" if (repo_dir / includes_relpath(layout) / "_standard_header.html").exists() else "✗"),
        (f"Repo: base.html patched", _exists_contains(repo_dir / base_html_path(layout), "_ecosystem_bar.html")),
        (f"Repo: settings.py patched", "✓" if "SECURE_PROXY_SSL_HEADER" in _safe_read(repo_dir / "config" / "settings.py") else "⚠"),
        (f"Repo: urls.py patched", "✓" if 'name="oidc_logout"' in _safe_read(repo_dir / "config" / "urls.py") else "⚠"),
        (f"Repo: TODO.md created", "✓" if (repo_dir / "TODO.md").exists() else "✗"),
    ]

    for item, status in report:
        icon = _c("green", status) if status == "✓" else _c("yellow", status) if status == "⚠" else _c("red", status)
        print(f"  {icon}  {item}")

    print(_c("bold", "─" * 60))
    print(_c("bold", "  Remaining manual tasks:"))
    print(f"    1. Compile Tailwind CSS → static/css/output.css")
    print(f"    2. Copy auth_pkce.py and wire PKCE backend")
    print(f"    3. Strip OIDC_RP_CLIENT_SECRET")
    print(f"    4. Test full OIDC flow")
    print(_c("bold", "═" * 60))


# ── Main ───────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Onboard a new app into the iyou_ sovereign mesh.",
        epilog="Example: python scripts/ecosystem_integration.py blog sky --repo-dir ~/CODE_BASE/iyou_blog/",
    )
    parser.add_argument("slug", help="App slug (e.g., blog, nova, pulse)")
    parser.add_argument("color", help=f"Tailwind color. Options: {', '.join(VALID_COLORS)}")
    parser.add_argument("--repo-dir", type=Path, required=True, help="Path to the satellite repo")
    parser.add_argument("--description", default="", help="Short description for tables (e.g., 'Sovereign Publishing on Nostr')")
    parser.add_argument("--skip-sync", action="store_true", help="Skip spec propagation (step 4)")
    args = parser.parse_args()

    if args.color not in VALID_COLORS:
        print(_c("yellow", f"Warning: '{args.color}' is not a standard Tailwind color."))

    repo_dir = args.repo_dir.resolve()
    if not repo_dir.is_dir():
        print(_c("red", f"Error: {repo_dir} does not exist"))
        sys.exit(1)

    layout = detect_layout(repo_dir)
    description = args.description or f"New ecosystem app ({args.slug})"

    print(_c("bold", "═" * 60))
    print(_c("bold", f"  Ecosystem Integration: {repo_dir.name}"))
    print(_c("bold", f"  Slug: {args.slug}  |  Color: {args.color}  |  Layout: {layout}"))
    print(_c("bold", "═" * 60))

    results = []

    # Hub-side steps (1-2)
    results.append(("Step 1: Register in generate_templates.py", step1_register_generate(args.slug, args.color)))
    results.append(("Step 2: Register in sync_ecosystem_specs.py", step2_register_sync(args.slug, repo_dir)))

    # Generation + sync (3-4)
    results.append(("Step 3: Generate templates", step3_generate_templates(args.slug, args.color, repo_dir, layout)))
    if not args.skip_sync:
        results.append(("Step 4: Spec propagation", step4_sync_specs()))

    # Hub docs (5-7)
    results.append(("Step 5: Update satellite-coordination.md", step5_update_coordination(args.slug, args.color, repo_dir, description)))
    results.append(("Step 6: Update AGENT.md", step6_update_agent(args.slug, args.color, repo_dir, description)))
    results.append(("Step 7: Update DEVELOPER_GUIDE.md", step7_update_devguide(args.slug, args.color, repo_dir, description)))

    # Satellite-side steps (8-10)
    results.append(("Step 8: Patch base.html", step8_patch_base_html(args.slug, args.color, repo_dir, layout)))
    results.append(("Step 9: Patch settings.py", step9_patch_settings(args.slug, repo_dir)))
    results.append(("Step 10: Patch urls.py", step10_patch_urls(args.slug, repo_dir)))

    # Generate TODO.md
    generate_todo(args.slug, args.color, repo_dir, layout)

    # Report
    print_report(args.slug, args.color, repo_dir, layout)


if __name__ == "__main__":
    main()
