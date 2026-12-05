---
trigger: model_decision
description: Product and UX behavior invariants for British Parliamentary debate rounds in DebateMeet. Load when changing round logic, judge actions, room transitions, or UI visibility.
---

# Product & Behavior Invariants

Read `docs/spec.md` and `docs/design.md` before proposing product changes. Do not silently re-introduce rejected behaviors.

## Core Debate Rules (settled)
1. **No automatic moves or mutes:** the platform never moves participants between rooms and never mutes anyone automatically. There is no automatic state machine of round phases. Mute and recall exist only as manual judge actions.
2. **Judge flag lifecycle:** the judge flag is released immediately on disconnect and never auto-restores. Instead, show a prominent "take judge flag again" control. No hold timer.
3. **Group recall only:** the judge never moves individual participants — only `recall(room)` for a subroom and `recall_all`.
4. **No round reset:** one link = one round for its entire lifetime. Participants absent > 5 minutes are evicted from the active aggregate into the archive; the snapshot stays bounded (≤ 40 participants, ≤ 14 KiB).
5. **Link-based access:** no accounts, passwords, or organizer link in MVP. Link code = `round_id`; server-side moderation uses `just admin …`.

## UX Visibility & Action Safety
- Never hide, bury in submenus, or remove primary safety controls: mic toggle, camera/device preview, judge flag reclaim, room switch, and leave/disconnect.
- Any heuristic (e.g., audio level hint, stalled-entry retry) must fail harmlessly and remain undoable by the user.
- Keep personal volume capped at `0–100%` until physical acoustic echo testing is explicitly signed off.
- Glossary consistency: in code `room` is always a logical room (`base`, `OG`, `OO`, `CG`, `CO`, `judges`); a LiveKit room is always `MediaRoom`.
