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

def update_agent_md(repo_path: Path):
    agent_file = repo_path / "AGENT.md"
    
    if not agent_file.exists():
        print(f"[-] {repo_path.name}: AGENT.md not found, creating file...")
        agent_file.write_text(f"# AGENT DIRECTIVES: {repo_path.name}\n" + INVARIANT_TEXT.strip() + "\n")
        return True

    content = agent_file.read_text()
    if RULE_MARKER in content:
        # Replace any prior injected block (marker through EOF) with the current text
        head = content[: content.index(RULE_MARKER)].rstrip()
        updated_content = head + "\n" + INVARIANT_TEXT.rstrip() + "\n"
        agent_file.write_text(updated_content)
        print(f"[~] {repo_path.name}: Replaced commit rule in AGENT.md with current text")
        return True

    # Append cleanly to EOF
    updated_content = content.rstrip() + "\n" + INVARIANT_TEXT
    agent_file.write_text(updated_content)
    print(f"[+] {repo_path.name}: Injected commit rule into AGENT.md")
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