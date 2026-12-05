---
name: review
description: Slash-only independent read-only review (/review). Inspects a fixed diff across 5 quality axes with anti-sycophancy rules and produces a 5-question delivery receipt including explicit evidence gaps.
disable-model-invocation: true
---

# /review — Independent Read-Only Review

Prefer running in a **clean session** separate from the implementing agent. **Do not modify repository files.**

## Steps
1. **Freeze scope:** inspect `git status` and `git diff main...HEAD` (or current working diff), then run `just check`.
2. **Audit across 5 axes:**
   - **Correctness & Edge Cases:** invariants, concurrency/locks, error paths, contract sync.
   - **Architecture & Scope:** hexagonal boundaries (`import-linter`/`depcruise`), no scope creep, no Red Flags from `.agents/rules/tactical-design.md`.
   - **Product & UX Safety:** checked against `.agents/rules/product-behavior.md`.
   - **Tests & Real-Stack Proof:** tests actually prove the changed behavior (no tautological mocks or weakened assertions).
   - **Security & Guardrails:** no `.env`/secrets exposure, no silent changes to `.agents/hooks/` or auth.
3. **Anti-Sycophancy & Evidence Rules:**
   - Never assume "looks clean" without reading the full diff.
   - Distinguish **confirmed blocker** (proven by code/test) from **tentative question** (never mark tentative as blocker).
   - *Coherent ≠ Causal:* require concrete file:line evidence for every finding.
4. **Output the 5-Question Delivery Receipt:**
   1. What changed and why?
   2. What was verified mechanically (`just check`, tests)?
   3. What ran on the real local stack vs mocked?
   4. What confirmed findings remain (or `None`)?
   5. **What was NOT verified / evidence gaps** (mandatory — never omit).
