# Farm Cow — Reference Anchor & Reusable Rules

**Date:** 2026-12-11  
**Status:** Active  
**Anchor chosen:** `#03` front-face icon (`docs/references/farm-cow/03-front-face-anchor.png`)

## Why this doc exists

Keep intermediate analysis so later farm animals (pig/horse/duck) reuse the same
grammar instead of rediscovering it through failed iterations.

## Reference set (user-approved “这些都不错”)

| Id | File | View | Notes |
|----|------|------|-------|
| 01 | `docs/references/farm-cow/01-side-outline.png` | Side | Clear stroke; pillar legs; big pink muzzle |
| 02 | `docs/references/farm-cow/02-three-quarter-soft.png` | ¾ | Soft / almost no outline; stub peg legs |
| **03** | `docs/references/farm-cow/03-front-face-anchor.png` | **Front** | **Primary anchor — simplest** |
| 04 | `docs/references/farm-cow/04-chibi-sticker.png` | ¾ full | Big eyes, lashes, glossy; harder for engine |
| 05 | `docs/references/farm-cow/05-side-scene.png` | Side + props | Grass/scene; defer |

## Shared “what looked good” (all five)

Reusable across species, not cow-only:

1. **Species tell first** — cow = large pink muzzle disk + Holstein black patches. Without these, “fewer shapes” fails recognition.
2. **Cute proportions** — head large relative to body (when body exists); features oversized, anatomy simplified.
3. **Legs are separate shapes** (when drawn) — tucked under body by layer order; **no hip weld blobs**. Separation comes from outline or value, not a join sphere.
4. **Enough cues, simple shapes** — horns, ears, nostrils, spots stay; each cue is 1–2 primitives. Do **not** optimize by deleting cues.
5. **Soft ground ellipse** — grounds the sticker; keep inside safe inset.
6. **Flat (or nearly flat) fill** — cell shading optional; avoid muddy overlaps.

## Failed approaches to remember (do not repeat)

| Attempt | Lesson |
|---------|--------|
| Stick-thin side legs | Reads as broken stick figure |
| Generic round headshots without species proportions | Cute but not identifiable |
| Thick legs + hip blobs | Joints look swollen |
| Ultra-minimal ≤6 masses / 2 legs only | Removed tells → less recognizable |

## Anchor #03 — part decomposition (engine mapping)

Target silhouette: **front face only** (no legs this card recipe path for cow pilot).

| Layer (back→front) | Part | Primitive | Notes from ref |
|--------------------|------|-----------|----------------|
| 0 | Ground shadow | `ground_shadow` | Optional on face-only; small ellipse under chin if used |
| 1 | Horns | `poly` or `capsule_between` | Small, dark, inward curve, sit on top of skull |
| 2 | Ears | `blob` / `poly` | Sideways; outer dark; one ear can sit in the face patch |
| 3 | Head disk | `blob` | Slightly wide oval, white/light fill, strong outline |
| 4 | Face patch | `blob`/`poly` | One large black patch covering viewer-right eye+ear region |
| 5 | Muzzle | `blob` | **Dominant** pink horizontal oval (~ bottom half of face width) |
| 6 | Nostrils | `dots` or small `blob` | Two dark marks, slightly comma/oval |
| 7 | Eyes | white `blob` + ink pupil | Simple; left eye on white fur, right eye may sit on patch (invert or keep white sclera) |
| 8 | Highlight | `highlight` | Small sheen on upper-left of head (optional, keep subtle) |

### Proportion checklist (cell coords, head centered ~ origin)

- Head radius ≈ **0.55–0.62** of cell half-width  
- Muzzle width ≈ **0.55–0.70** of head width; vertical center ≈ **+0.28–0.38**  
- Eyes on/near horizontal midline; spacing wide  
- Horns short; tips above head by ~0.15–0.25  
- One asymmetric patch is enough (do not scatter many tiny spots)

### Style knobs for #03

- **Outline:** on (matches ref stroke) — use existing token outline on blobs  
- **Shading:** off or one soft belly/face shade max  
- **Expression:** neutral; nostrils + eyes only (no smile required)

## How to use this later

- Pig / horse / duck: write the same table (species tell, layers, proportions) **before** coding.  
- Demo output for #03 pilot: `dist/demos/cow_front_anchor.png`  
- Catalog integration only after user OK on demo vs `03-front-face-anchor.png`.  
- Longer-term automation (ref → measured spec → render): see  
  `docs/plans/2026-12-11-reference-to-recipe-pipeline-design.md`.

## Non-goals (this pass)

- Do not port #04 gloss/lashes or #05 grass.  
- Do not mix side-body legs into the #03 cow pilot.  
- Do not invent new primitives for this face.


## Annotator landmark lesson (2026-12-11 evening)

User feedback after calibrated #03-style ref:

- Need **more landmarks**: ear centers, horn **bases**, chin (`head_bottom`) for **long** face (ry>rx), patch edge for spot size.
- Flat face (ry≈0.9) looked wrong vs reference vertical oval.
- Horns drawn under head were invisible; bases must be annotated and horns drawn on top.
