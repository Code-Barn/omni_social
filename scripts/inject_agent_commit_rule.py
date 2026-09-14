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
1. **Never Ask Permission to Commit:** NEVER conclude a build, fix, refactor, or test task with questions like "Would you like me to commit?", "Should I stage changes?", or "Ready to commit?". If system checks and tests pass, staging and committing is an immutable requirement.
2. **Atomic Execution:** Immediately upon successful verification (clean linters, passing tests, zero runtime errors), stage all modified and added files relevant to the task (`git add <files>`).
3. **Conventional Commit Message:** Commit immediately using conventional commit semantics (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`) describing the exact change.
4. **Final Status Output:** Every final build report MUST end with the outputs of:
   - `git log -n 1 --oneline`
   - `git status --short`
"""

def update_agent_md(repo_path: Path):
    agent_file = repo_path / "AGENT.md"
    
    if not agent_file.exists():
        print(f"[-] {repo_path.name}: AGENT.md not found, creating file...")
        agent_file.write_text(f"# AGENT DIRECTIVES: {repo_path.name}\n" + INVARIANT_TEXT.strip() + "\n")
        return True

    content = agent_file.read_text()
    if RULE_MARKER in content:
        print(f"[=] {repo_path.name}: AGENT.md already contains rule, skipping.")
        return False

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