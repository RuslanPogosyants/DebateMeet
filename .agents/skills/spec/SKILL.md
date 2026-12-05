---
name: spec
description: Slash-only specification workflow (/spec). Investigates code and docs to root truth, runs a short grill-me interview on ambiguous decisions, and writes WHAT to build (no code) into git-ignored docs/tasks/<slug>/spec.md.
disable-model-invocation: true
---

# /spec — Task Specification (WHAT, zero code)

Strict read-only phase. **Do not edit source code.**

## Steps
1. **Read to root truth:** inspect the relevant code paths, `docs/spec.md`, `.agents/rules/product-behavior.md`, and `.agents/memory/gotchas.md`.
2. **Grill-me alignment (2–4 questions):** surface hidden ambiguities, edge cases, and trade-offs. Offer a concrete `[default]` recommendation for every question so the author can confirm quickly.
3. **Write `docs/tasks/<slug>/spec.md`** (git-ignored) with 5 compact blocks:
   - **Goal & User Pain** (1–2 sentences)
   - **Acceptance Criteria** (machine-checkable behaviors + edge cases)
   - **Out of Scope / Do Not Touch** (explicit boundaries)
   - **Product & UX Invariants** (checked against `.agents/rules/product-behavior.md`)
   - **Verification Proof** (which real-stack check or test proves done)
4. **STOP:** present a 1-screen summary and wait for explicit approval before moving to `/plan` or `/dev`.
