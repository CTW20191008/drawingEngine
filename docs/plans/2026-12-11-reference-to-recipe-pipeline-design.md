# Reference → Analysis → Recipe Pipeline (Design)

**Date:** 2026-12-11  
**Status:** MVP implemented — landmark UI + face_front/v1 render (2026-12-11 overnight)  
**Depends on:** `2026-12-11-farm-cow-reference-anchor.md`

## Problem

Manual loops (look → guess coords → redraw) do not scale. We want:

1. User drops reference image(s)  
2. System **analyzes** important elements and **measures proportions**  
3. Analysis is **saved** as structured data  
4. Drawing engine **consumes** that data and emits a sticker PNG  

Questions to answer: what can be automated, what must stay human/AI-assisted, and how analysis actually drives pixels.

## Key insight

**Analysis cannot be free-form “redraw this picture.”**  
It must fill a **slot grammar** the engine already knows how to draw.

```
Reference image
    → Analysis (detect slots + measure ratios + colors)
    → Spec JSON (versioned schema)
    → Parameterized recipe (fixed part inventory)
    → PNG
```

If the engine has no `muzzle_disk` slot, “detected muzzle” has nowhere to go.  
So automation has two halves:

| Half | Role |
|------|------|
| **Grammar / kit** | Named parts + draw functions (`head`, `muzzle`, `patch`, `horn_l/r`, `ear_l/r`, `eye_l/r`, …) |
| **Analysis** | For a ref image, estimate parameters for those slots |

## What “important elements” means

For a chosen **template** (e.g. `face_front_cow`):

1. Start from the **slot list** in the kit (not from raw pixels).  
2. For each slot, find in the reference: presence, approximate center, size, color, z-order hint.  
3. Rank by **species tell** (cow: muzzle, patch, horns) vs decoration (highlight).

Automation options for step 2:

| Method | Automated? | Strength | Weakness |
|--------|------------|----------|----------|
| A. Vision-LLM → JSON | Semi (API call) | Semantics (knows “horn”) | Needs schema validation; nondeterministic |
| B. Landmark UI (click points) | Semi | Precise, cheap | Manual effort |
| C. Classical CV (contours, color cluster) | Yes | Deterministic | Poor at naming parts on flat cartoons |
| D. Hybrid: CV boxes + LLM labels | Semi | Best accuracy/effort | More moving parts |

**Recommendation:** **A + schema validation**, with **B** as fallback/calibration. Pure C is not enough for “which blob is the muzzle.”

## What “measure proportions” means (codeable)

All measures in **normalized face box** coordinates: origin = head center, scale = head half-width (or face bbox).

Example fields (illustrative):

```json
{
  "schema": "face_front/v1",
  "species": "cow",
  "source": "docs/references/farm-cow/03-front-face-anchor.png",
  "head": { "cx": 0.0, "cy": 0.02, "rx": 0.58, "ry": 0.54, "fill": [245,245,245] },
  "muzzle": { "cx": 0.0, "cy": 0.36, "rx": 0.42, "ry": 0.28, "fill": [244,176,186] },
  "patch": { "cx": 0.30, "cy": 0.0, "rx": 0.34, "ry": 0.38, "fill": [30,30,30] },
  "eyes": [
    { "cx": -0.28, "cy": -0.05, "r": 0.07 },
    { "cx": 0.26, "cy": -0.05, "r": 0.07 }
  ],
  "horns": [ { "poly": [...] }, { "poly": [...] } ],
  "meta": { "analyzer": "vision-llm+validate", "created": "2026-12-11" }
}
```

Proportions that matter are **ratios of head size** (muzzle_width / head_width, eye_y / head_ry, …), not absolute pixels.

**Codeable:** yes — once slots exist, ratios are plain numbers.  
**Fully automatic from pixels alone:** only reliable with vision assistance or landmarks; classical CV alone is brittle on flat icons.

## How analysis acts on drawing (the binding)

Do **not** interpret JSON as arbitrary draw commands. Bind like this:

```text
Spec JSON  --validate-->  FaceFrontSpec
                |
                v
     recipe_face_front(draw, box, spec)
                |
                v
     for part in LAYER_ORDER:
         PART_DRAWERS[part](draw, cell, spec[part])
```

Rules:

1. **Unknown keys ignored / rejected** (schema version).  
2. **Missing required tells fail loud** (cow without muzzle → error).  
3. **Clamp ranges** (e.g. muzzle.rx ∈ [0.35, 0.55]) so bad analysis cannot explode layout.  
4. **Layer order fixed by template**, not by the model.  
5. Spec files live under `docs/analyses/` or `specs/faces/` and are committed like code.

This is how analysis “acts”: it is **parameters to an existing recipe**, not a second renderer.

## Proposed pipeline stages (MVP)

1. **`kits/face_front.py`** — part drawers + `LAYER_ORDER` + defaults.  
2. **`specs/schema/face_front_v1.json`** — JSON Schema.  
3. **`scripts/analyze_reference.py`** — input PNG → write `specs/…json`  
   - MVP implementation: Vision-LLM structured output **or** hand-filled JSON from a checklist.  
4. **`scripts/render_spec.py`** — spec → `dist/demos/….png`.  
5. **`scripts/compare_side_by_side.py`** — ref | render for review.  

Human gate: approve spec before it becomes the catalog recipe default.

## What should stay human

- Choosing **template** (front face vs side body).  
- Approving analysis when the model mis-labels.  
- Deciding style knobs (outline on/off) that refs disagree on.

## Non-goals (MVP)

- Full instance segmentation of any animal.  
- Gradient / lash / scene prop cloning (#04/#05).  
- Replacing recipes with raw path traces of copyrighted art (use measures + our parts only).

## Success criteria

- Dropping `03-front-face-anchor.png` produces a spec JSON that renders a cow face **closer** than hand-tuned coords without measuring.  
- Same `face_front` kit + different spec can sketch pig face with only slot param changes.  
- Every accepted analysis is a file on disk (reproducible).

## Approach choices (pick one to implement first)

| Id | Approach | Effort | Automation |
|----|----------|--------|------------|
| **P1** | Schema + hand/AI-filled JSON + render_spec (no CV) | Low | Semi |
| **P2** | P1 + Vision-LLM analyzer script | Medium | Semi-auto |
| **P3** | Landmark clicker → ratios → spec | Medium | Semi |
| P4 | Classical CV only | High risk | Auto but weak |

**Recommend P1 then P2:** lock the binding (schema ↔ recipe) before investing in detectors.

---

## User direction (2026-12-11): Landmark UI first

Human clicks are acceptable; the product shape should be:

1. Load reference image in a **calibration UI**  
2. Click named landmarks in order (guided)  
3. Press **Done**  
4. System writes spec JSON → runs recipe → **shows render beside (or below) the reference**

### MVP UI behavior

| Step | UI |
|------|-----|
| Open | Local page/app; file picker for PNG/JPG |
| Guide | Top banner: “Click: head center” → next landmark name |
| Click | Store `(x,y)` in image pixel space; draw crosshair + label |
| Undo | Remove last point |
| Done | Enabled only when required landmarks exist |
| Result | Split view: Reference \| Engine render；spec saved under `specs/` |

### Required landmarks for `face_front/v1` (cow pilot)

Ordered click list (normalized later to head frame):

1. `head_center`  
2. `head_right` (right edge of head → defines head radius)  
3. `muzzle_center`  
4. `muzzle_right`  
5. `eye_left`  
6. `eye_right`  
7. `horn_left_tip`  
8. `horn_right_tip`  
9. `patch_center` (optional but recommended for cow)  

Derived automatically (no extra clicks): `head.rx`, `muzzle.rx`, eye radii defaults, layer order.

### Tech sketch (MVP)

- `tools/annotator/` — static HTML canvas + minimal local server (`scripts/run_annotator.py`)  
- POST landmarks → `landmarks_to_spec()` → `render_spec()` → return PNG + save JSON  
- No cloud dependency for annotate/render loop  

### Still need before UI is useful

- `face_front` part kit + `render_spec` (P1 binding) — otherwise Done has nothing to draw.
