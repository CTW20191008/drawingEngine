# Pig Part Sculpt (direct manipulation) — design

## Problem

Landmark → sanitized `landmarks_to_spec` → recipe redraw fights the user. Pig ears/eyes became an endless tune loop.

## Goal

For **pig first**: edit the `face_front/v1` spec by dragging the parts that are actually drawn. No landmark inference on the sculpt path.

## Approach

1. Start from a **default pig spec** (flat head, flop ears with `free: true`, modest eyes).
2. Canvas overlay shows handles: head bottom (ry), muzzle center/right, eye centers + eye size, ear base/tip ×2.
3. Drag updates the spec fields directly; throttled `POST /api/sculpt` re-renders with Pillow.
4. Save JSON / apply to learnEnglish animals3 top-right — same apply path, trusted spec.

## Non-goals (this MVP)

- Cow stays on landmark annotator.
- No animation/rig yet (spec structure stays animation-friendly).
- No AI generation.

## Success

Can reshape pig ears and eye size in under a minute without editing Python, and write the result into learnEnglish.
