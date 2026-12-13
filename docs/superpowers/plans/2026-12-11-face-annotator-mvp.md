# Face Landmark Annotator MVP Implementation Plan

> **For agentic workers:** Execute task-by-task. Commit only when the user asks.

**Goal:** Local UI to load a reference face image, click guided landmarks, press Done, and auto-render a `face_front` sticker beside the reference.

**Architecture:** Landmarks (pixel xy) → `landmarks_to_spec()` → versioned `face_front/v1` JSON → `render_face_front()` using existing Cell/primitives. Annotator is a tiny stdlib HTTP server + static HTML canvas (no React, no cloud).

**Tech Stack:** Python 3.10+, Pillow, `http.server`/`ThreadingHTTPServer`, vanilla JS canvas.

## Global Constraints

- Repo: `/Users/zhuhao/code/drawingEngine` only for this feature.
- No new primitives; use `blob`, `poly`, `capsule_between`, `dots`, `highlight`, `ground_shadow`.
- Spec schema version `face_front/v1`; unknown keys rejected.
- Cow pilot first; landmark list fixed in plan.
- Outputs under `specs/` and `dist/demos/`; do not export to learnEnglish until user asks.
- Commit only when user asks.

## File map

| Path | Role |
|------|------|
| `asset_gen/kits/face_front.py` | Part drawers + `render_face_front(draw, box, spec)` |
| `asset_gen/kits/landmarks.py` | `LANDMARK_ORDER`, `landmarks_to_spec(landmarks, img_size, meta)` |
| `asset_gen/kits/__init__.py` | Exports |
| `specs/schema/face_front_v1.md` | Human-readable field list (JSON Schema optional later) |
| `scripts/render_spec.py` | CLI: spec JSON → PNG |
| `tools/annotator/index.html` | UI |
| `tools/annotator/app.js` | Click flow + API calls |
| `tools/annotator/style.css` | Layout |
| `scripts/run_annotator.py` | Serves UI + `/api/render` |
| `tests/kits/test_landmarks_to_spec.py` | Ratio math unit tests |

---

### Task 1: Landmark → spec math

**Files:**
- Create: `asset_gen/kits/__init__.py`
- Create: `asset_gen/kits/landmarks.py`
- Create: `tests/kits/test_landmarks_to_spec.py`

**Interfaces:**
- Produces: `LANDMARK_ORDER: list[str]`, `landmarks_to_spec(points: dict[str, tuple[float,float]], image_size: tuple[int,int], *, species: str, source: str) -> dict`

Landmark order (required unless noted):

1. `head_center` 2. `head_right` 3. `muzzle_center` 4. `muzzle_right`  
5. `eye_left` 6. `eye_right` 7. `horn_left_tip` 8. `horn_right_tip`  
9. `patch_center` (optional)

Normalization: origin = `head_center`; unit = distance(`head_center`,`head_right`) as `head_rx`.  
Cell coords: `nx = (x - cx) / head_rx`, `ny = (y - cy) / head_rx` (y down in image → y up in cell by negating if needed — **use image y-down mapped to cell y-down then flip**: cell uses y+ downward in current recipes? Check Cell — typically y increases downward in our recipes looking at positive muzzle y. Image y increases downward; our recipes use +y downward toward muzzle. So **no flip**: `ny = (y - cy) / head_rx`.

- [x] Implement `landmarks_to_spec` with clamps:
  - `muzzle.rx` ∈ [0.35, 0.75] × derived
  - `eye` radius default `0.07 * head_rx` in cell units → `0.07`
- [x] Unit test: synthetic points → expected muzzle.cx ≈ 0, muzzle.rx ≈ 0.5

---

### Task 2: face_front renderer

**Files:**
- Create: `asset_gen/kits/face_front.py`
- Create: `scripts/render_spec.py`

**Interfaces:**
- Produces: `render_face_front(draw, box, spec) -> None`
- CLI: `python scripts/render_spec.py specs/faces/cow_from_03.json -o dist/demos/cow_from_spec.png`

Layer order: shadow → horns → ears → head → patch → highlight → muzzle → nostrils → eyes.

- [x] Defaults for missing optional patch
- [x] Colors from spec or FILLS fallbacks
- [x] Smoke render from a hand-written spec for cow #03

---

### Task 3: Annotator server + UI

**Files:**
- Create: `tools/annotator/index.html`
- Create: `tools/annotator/app.js`
- Create: `tools/annotator/style.css`
- Create: `scripts/run_annotator.py`

**API:**
- `GET /` → index.html  
- `POST /api/render` JSON body:

```json
{
  "species": "cow",
  "source_name": "03-front-face-anchor.png",
  "image_b64": "...",
  "landmarks": { "head_center": [x,y], "...": [x,y] }
}
```

Response: `{ "spec": {...}, "png_b64": "...", "spec_path": "specs/faces/...." }`

UI:
- File input loads image to canvas
- Banner shows next landmark label
- Click adds point; Undo pops
- Done calls `/api/render`, shows ref | result

- [x] `python scripts/run_annotator.py` listens on `127.0.0.1:8765`
- [x] Document in README: open http://127.0.0.1:8765

---

### Task 4: End-to-end smoke with cow #03

- [x] Either annotate via API with approximate landmarks measured from #03, or hand JSON
- [x] Save `specs/faces/cow_03_anchor.json` + `dist/demos/cow_03_from_spec.png`
- [x] Update `docs/plans/2026-12-11-reference-to-recipe-pipeline-design.md` status to MVP implemented
- [x] Link from root README

---

### Task 5 (optional overnight stretch)

- [x] Side-by-side PNG writer `scripts/compare_ref_render.py`
- [x] Ear landmarks if face feels incomplete
- [x] Do **not** push/commit unless user asked
