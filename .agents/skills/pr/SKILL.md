---
name: pr
description: Slash-only PR preparation (/pr). Runs Tier 3 pre-flight script (branch, diff cleanliness, commit format, OpenAPI drift, just check) and drafts a concise human-readable PR title, body, and git/gh commands.
disable-model-invocation: true
---

# /pr — Pre-Flight Gate & PR Packaging

## Steps
1. **Run the Tier 3 pre-flight script** (do not read the script into context unless debugging it):
   ```bash
   python3 .agents/skills/pr/scripts/check_pr_ready.py
   ```
2. **Fix or report any `FAIL`:**
   - Ensure no local files from `docs/tasks/` or `.env*` are staged.
   - If OpenAPI drifted, run `just contract` and re-check.
   - Stage changes with explicit file paths (`git add <file>`), never `git add .` / `-A` / `-u`.
3. **Draft human-readable PR package:**
   - **PR Title:** single line `type: description` in English (validated by `tools/git/check_message.py`, zero AI attribution).
   - **PR Body:** 3 short sections — *What changed*, *How it was verified*, *Not verified / follow-ups*.
   - **Commands:** output ready-to-run `git push` / `gh pr create` commands for the author (or execute only if explicitly requested and allowed by `.agents/rules/git-pr-policy.md`).
