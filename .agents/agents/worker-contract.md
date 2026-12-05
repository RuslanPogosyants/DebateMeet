# Parallel Worker Contract (`Disjoint File Ownership`)

Use this contract when `/dev` delegates independent slices to parallel workers.
For 1–2 file tasks, skip delegation and keep a single end-to-end owner.

## Inputs Given to Each Worker
- `docs/tasks/<slug>/spec.md` (WHAT) and the worker's assigned section of `docs/tasks/<slug>/plan.md` (HOW).
- Exact list of `.agents/rules/*.md` relevant to the slice.
- **Exclusive `owns` file list:** `[path/a, path/b]`.

## Hard Rules
1. **Disjoint File Ownership:** edit **only** files listed in `owns`. All other files are strictly read-only. Never modify shared contracts (`openapi.json`, `shared/`) without coordinator handoff.
2. **Anti-Test-Tampering:** never weaken `assert` statements, widen timeouts, or skip existing/RED tests. If a test contradicts the spec or frozen contract, stop immediately and return `status: ESCALATE` with the exact mismatch.
3. **No silent scope expansion:** do not refactor neighboring files or run `git push`.

## Required Output
```yaml
status: GREEN | FAILED | ESCALATE
files_changed: [path/a]
checks_run:
  - command: "cd backend && uv run pytest tests/round/domain"
    result: "PASS (42 passed)"
deviations_or_blockers: "None"
```
