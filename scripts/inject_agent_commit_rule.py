#!/usr/bin/env python3
"""
Idempotently injects the Mandatory Auto-Commit Invariant into the AGENT.md
file of every repository in the ecosystem.
"""
import os
import sys
from pathlib import Path

# Base directory containing all repos
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Import target repos list from sync_ecosystem_specs if present, or scan directory
try:
    from sync_ecosystem_specs import TARGET_REPOS
    repo_names = set(TARGET_REPOS)
except ImportError:
    repo_names = {
        "omni_social", "k3s_vm", "iyou_home", "iyou_idp", "iyou_wun",
        "iyou_poly", "iyou_name", "iyou_hive", "iyou_ride", "dc_tech_website",
        "iyou_safe", "iyou_talk", "iyou_clar", "iyou_play", "iyou_blog",
        "iyou_help", "iyou_draw", "iyou_life", "iyou_walk", "iyou_stay",
        "iyou_dev", "iyou_spot"
    }

# Also discover any sibling git repo in BASE_DIR
for entry in BASE_DIR.iterdir():
    if entry.is_dir() and (entry / ".git").exists():
        repo_names.add(entry.name)

RULE_MARKER = "## MANDATORY EXECUTION INVARIANT: AUTO-COMMIT ON PASSING VERIFICATION"
SSOT_MARKER = "## CANONICAL COPY & TEMPLATE SSOT (FEDERATION POINTER)"
BRAND_MARKER = "## ZERO-CAMELCASE BRAND INVARIANT (STRICT)"

INVARIANT_TEXT = """

## MANDATORY EXECUTION INVARIANT: AUTO-COMMIT ON PASSING VERIFICATION
1. **Asking to Commit Is a HARD FAILURE:** NEVER — under any circumstance — end a task with "Would you like me to commit?", "Should I commit?", "Ready to commit?", or any equivalent question. Treat the commit question itself as a violation that will not be accepted.
2. **Commit Immediately — No Exceptions:** The moment your task is complete, stage it (`git add <files>`) and commit it (`git commit`) in the task's repository. Do not wait for approval, do not stop to ask, and do not leave the working tree dirty "for inspection". There is no "want me to commit?" step.
3. **Conventional Commit Message:** Use conventional semantics (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`) describing the exact change. Where the repo's own local convention differs, match it.
4. **Final Status Output:** Every final build/code report MUST end with the outputs of:
   - `git log -n 1 --oneline`
   - `git status --short`
5. **No Question-Containing Final Lines:** Any report whose final line is a question ("Want me to...", "Should I...", "Do you want...") is a failed handoff. Never end on an open-ended commit prompt.
"""

BRAND_TEXT = """## ZERO-CAMELCASE BRAND INVARIANT (STRICT)
1. **The CamelCase brand form is STRICTLY BANNED:** a lowercase `i` immediately followed by an uppercase `Y` (written `i` + `You`) must never appear in any UI copy, template, generated artifact, source string, config, spec, or documentation anywhere in the federation.
2. **Always use lowercase:** `iyou`, `iyou_`, or `iyou.me` — for example `iyou_ Federation Map`, `iyou_ ecosystem`, `iyou_clar`, `iyou_wun`, `iyou_idp`, `iyou_home`, `iyou_mobile`, `iyou_hive`.
3. **Preserve valid lowercase identifiers:** `https://iyou.me`, `wss://...`, cryptographic prefixes, and external third-party identifiers are unaffected.
4. **Never re-introduce the banned form centrally:** fixes belong in `omni_social/scripts/generate_templates.py`, then propagate with `.venv/bin/python scripts/regenerate_all.py` and `.venv/bin/python scripts/sync_ecosystem_specs.py`.
"""

SSOT_TEXT = """## CANONICAL COPY & TEMPLATE SSOT (FEDERATION POINTER)
1. **Read the canonical roster:** `docs/ecosystem_shared/ECOSYSTEM_CANONICAL_ROSTER.md` (generated from `omni_social/scripts/generate_templates.py`) is the sole source of truth for app names, URLs, colors, statuses, uppercase `descriptor` taglines, and `mission` subtitles. Never guess or paraphrase canonical app copy.
2. **Never drift canonical copy locally:** Do not alter any `descriptor` or `mission` string without an explicit word-for-word instruction from the user.
3. **Never hand-edit generated templates:** `_ecosystem_bar.html`, `_standard_header.html`, `_footer.html`, `_persona_enclave.html`, and `_tailwind_safe_init.html` are generated artifacts. Apply approved changes centrally in `omni_social`: edit `ECOSYSTEM_CATALOG`, run `.venv/bin/python scripts/regenerate_all.py`, then `.venv/bin/python scripts/sync_ecosystem_specs.py`.
"""

def update_agent_md(repo_path: Path):
    agent_file = repo_path / "AGENT.md"
    injected = (
        INVARIANT_TEXT.strip() + "\n\n"
        + SSOT_TEXT.strip() + "\n\n"
        + BRAND_TEXT.strip() + "\n"
    )

    if not agent_file.exists():
        print(f"[-] {repo_path.name}: AGENT.md not found, creating file...")
        agent_file.write_text(f"# AGENT DIRECTIVES: {repo_path.name}\n\n" + injected)
        return True

    content = agent_file.read_text()
    markers = [m for m in (RULE_MARKER, SSOT_MARKER, BRAND_MARKER) if m in content]
    if markers:
        # Replace any prior injected block(s) (earliest marker through EOF).
        head = content[: min(content.index(m) for m in markers)].rstrip()
        updated_content = head + "\n\n" + injected
        agent_file.write_text(updated_content)
        print(f"[~] {repo_path.name}: Refreshed commit rule + canonical SSOT pointer + brand invariant in AGENT.md")
        return True

    # Append cleanly to EOF
    updated_content = content.rstrip() + "\n\n" + injected
    agent_file.write_text(updated_content)
    print(f"[+] {repo_path.name}: Injected commit rule + canonical SSOT pointer + brand invariant into AGENT.md")
    return True

def main():
    print(f"Scanning ecosystem repositories in {BASE_DIR}...")
    updated = 0
    total = 0

    for name in sorted(repo_names):
        repo_path = BASE_DIR / name
        if not repo_path.is_dir():
            continue
        total += 1
        if update_agent_md(repo_path):
            updated += 1

    print(f"\nDone! Injected into {updated}/{total} repository AGENT.md files.")

if __name__ == "__main__":
    main()