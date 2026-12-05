---
trigger: model_decision
description: Trunk-based Git workflow, commit format, attribution ban, and PR merge rules.
---

# Git & PR Policy

- **Trunk-based:** short-lived feature branches targeting `main`, squash merge only when `ci-ok` on PR head is green.
- **Commit & PR title format:** single line `type: description` in English (`feat|fix|refactor|docs|test|chore`), no body. Enforced by `tools/git/check_message.py` (lefthook `commit-msg`).
- **Zero AI attribution:** no `Co-Authored-By`, no "Generated with ...", no robot emoji, no agent names in commits or PRs.
- **Explicit staging only:** never use `git add .`, `git add -A`, or `git add -u` — stage explicit file paths.
- **Blocked operations:** never push to `main`, force-push, `--amend`, `--no-verify`, modify `core.hooksPath`, or merge with `--admin`/`--auto`/`--merge`/`--rebase`.
- **Guardrail PRs:** PRs touching `.agents/hooks/`, `.claude/`, `.opencode/`, `tools/git/`, or `lefthook.yml` are merged only by a human.
- **Stacked PRs:** retarget with `gh pr edit N --base main` and merge `main` in after the parent merges.
