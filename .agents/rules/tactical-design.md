---
trigger: model_decision
description: Tactical code design standards and AI-specific anti-patterns (Red Flags). Load before non-trivial implementation, refactoring, or code review.
---

# Tactical Design & Agent Red Flags

## Search Before Creating
- Before adding a new helper, adapter, type, or utility, search the codebase with `rg` for an existing implementation.

## 6 Agent Red Flags (reject in review)
1. **Flag-driven band-aids:** adding `skip_check=True`, `force=True`, or special-case booleans instead of fixing the root invariant.
2. **Premature abstraction:** introducing a base class, factory, or strategy interface for a single concrete implementation.
3. **Blind duplication:** copying a 20-line block with a 1-line tweak instead of extracting a clean cohesive helper.
4. **Defensive paranoia:** wrapping internal typed invariants in broad `except Exception: pass` that silently swallow bugs.
5. **Scope creep:** reformatting unrelated files, renaming symbols outside the task, or "improving" neighboring modules without request.
6. **Test tampering:** weakening assertions, widening timeouts, or adding `skip` to make a failing test pass instead of fixing the code.

## Clean Boundaries
- Keep functions small and single-purpose; separate pure domain decisions from side effects (I/O, timers, network).
- Never estimate work in hours; argue by technical risk, blast radius, and complexity.
