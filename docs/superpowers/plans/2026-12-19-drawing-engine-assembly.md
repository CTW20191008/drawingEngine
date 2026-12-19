# Drawing Engine Assembly Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Put every ordinary catalog card on one recipe generation path, with shared primitives and parts, while keeping published pictures looking the same.

**Architecture:** Tokens stay unchanged. New primitives cover rounded rectangles, hard rectangles, and labels. Repeated parts move into `asset_gen/parts/`. Remaining pixel drawers become recipes. `draw_icons` becomes a registry. Special cards stay vendored images.

**Tech Stack:** Python 3, Pillow, unittest. No new runtime dependencies.

## Global Constraints

- Entry point stays `scripts/generate_assets.py` calling `DRAWERS[item_id](draw, box)`.
- learnEnglish catalog, hotspots, packages, and runtime code stay unchanged.
- Silhouette, color, and composition must match the current published card to the eye. Stroke and shadow may snap to shared tokens.
- If a regenerated card looks different, stop on that card and fix the recipe before continuing.
- Work in `drawingEngine/dist` first. Do not export over learnEnglish PNGs, and do not commit, until the user asks.
- Judy's birthday cake card is a hand-drawn special and is not generated.
- Face-annotator kits stay unchanged.
- Test commands: `PYTHONPATH=. python3 -m unittest discover -s tests/asset_gen` and `PYTHONPATH=. python3 -m unittest discover -s tests/kits`.

---

### Task 1: Add `round_rect`, `rect`, and `label`

**Files:**
- Create: `asset_gen/primitives/round_rect.py`
- Create: `asset_gen/primitives/rect.py`
- Create: `asset_gen/primitives/label.py`
- Modify: `asset_gen/primitives/__init__.py`
- Test: `tests/asset_gen/test_rect_label.py`

**Interfaces:**
- Consumes: `Cell.map_point`, `Cell.map_radius`, `Cell.stroke_width`, `outline_style`
- Produces:
  - `round_rect(draw, cell, center, size, radius, fill, outline=True)`
  - `rect(draw, cell, left, top, right, bottom, fill, outline=True)`
  - `label(draw, cell, text, center=(0.0, 0.0), fill=(40, 36, 32), width_frac=0.7, rotate=0)`

- [ ] **Step 1: Write the failing test**

```python
import unittest

from asset_gen.geom.cell import Cell
from asset_gen.primitives import rect, round_rect


class _Draw:
    def __init__(self):
        self.rounded = []
        self.polygons = []

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1):
        self.rounded.append((list(xy), radius, fill, outline, width))

    def polygon(self, xy, fill=None, outline=None, width=1):
        self.polygons.append((list(xy), fill, outline, width))


class RectLabelTests(unittest.TestCase):
    def setUp(self):
        self.cell = Cell.from_box((0, 0, 100, 100))
        self.draw = _Draw()

    def test_round_rect_maps_normalized_box(self):
        fill = (210, 168, 120)
        round_rect(self.draw, self.cell, (0.0, 0.1), (0.8, 0.4), 0.08, fill)
        xy, radius, got_fill, outline, width = self.draw.rounded[0]
        x0, y0 = self.cell.map_point(-0.4, -0.1)
        x1, y1 = self.cell.map_point(0.4, 0.3)
        self.assertEqual(xy, [x0, y0, x1, y1])
        self.assertEqual(got_fill, fill)
        self.assertEqual(radius, self.cell.map_radius(0.08))
        self.assertEqual(width, self.cell.stroke_width())

    def test_rect_draws_hard_corners(self):
        fill = (140, 196, 220)
        rect(self.draw, self.cell, -0.2, -0.1, 0.2, 0.1, fill, outline=False)
        points, got_fill, outline, width = self.draw.polygons[0]
        self.assertEqual(got_fill, fill)
        self.assertIsNone(outline)
        self.assertEqual(len(points), 4)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd /Users/zhuhao/code/drawingEngine && PYTHONPATH=. python3 -m unittest tests.asset_gen.test_rect_label -v`  
Expected: FAIL with `ImportError` for `rect` / `round_rect`

- [ ] **Step 3: Write the primitives**

`asset_gen/primitives/round_rect.py`:

```python
from .base import outline_style


def round_rect(draw, cell, center, size, radius, fill, outline=True):
    cx, cy = cell.map_point(center[0], center[1])
    half_w = cell.map_radius(size[0] / 2)
    half_h = cell.map_radius(size[1] / 2)
    box = [cx - half_w, cy - half_h, cx + half_w, cy + half_h]
    color, width = outline_style(cell, fill, outline)
    px_radius = cell.map_radius(radius)
    if color is None:
        draw.rounded_rectangle(box, radius=px_radius, fill=fill)
    else:
        draw.rounded_rectangle(box, radius=px_radius, fill=fill, outline=color, width=width)
```

`asset_gen/primitives/rect.py`:

```python
from .poly import poly


def rect(draw, cell, left, top, right, bottom, fill, outline=True):
    poly(
        draw,
        cell,
        [(left, top), (right, top), (right, bottom), (left, bottom)],
        fill,
        smooth=False,
        outline=outline,
    )
```

`asset_gen/primitives/label.py`:

```python
from PIL import Image, ImageDraw, ImageFont

_FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def label(draw, cell, text, center=(0.0, 0.0), fill=(40, 36, 32), width_frac=0.7, rotate=0):
    target_w = cell.w * width_frac
    size = max(12, int(min(cell.w, cell.h) * 0.07))
    font = ImageFont.truetype(_FONT, size=size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    if tw > target_w and tw > 0:
        size = max(10, int(size * target_w / tw))
        font = ImageFont.truetype(_FONT, size=size)
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    cx, cy = cell.map_point(center[0], center[1])
    if not rotate:
        draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, fill=fill, font=font)
        return
    image = getattr(draw, "_image", None)
    if image is None:
        return
    pad = 6
    tile = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((pad - bbox[0], pad - bbox[1]), text, fill=fill + (255,), font=font)
    rotated = tile.rotate(rotate, expand=True, resample=Image.Resampling.BICUBIC)
    image.paste(rotated, (int(cx - rotated.width / 2), int(cy - rotated.height / 2)), rotated)
```

Export the three names from `asset_gen/primitives/__init__.py`.

- [ ] **Step 4: Run tests**

Run: `PYTHONPATH=. python3 -m unittest tests.asset_gen.test_rect_label tests.asset_gen.test_primitives -v`  
Expected: PASS

---

### Task 2: Extract reusable parts

**Files:**
- Create: `asset_gen/parts/vehicle.py`
- Create: `asset_gen/parts/place.py`
- Create: `asset_gen/parts/face.py`
- Create: `asset_gen/parts/bottle.py`
- Modify: `asset_gen/parts/__init__.py`
- Test: `tests/asset_gen/test_parts.py`

**Interfaces:**
- Consumes: `ring`, `rect`, `blob`, `round_rect`, `label`, `capsule`
- Produces:
  - `wheel(draw, cell, center, radius=0.12)`
  - `wall(draw, cell, fill, left, right, top, bottom)`
  - `roof(draw, cell, fill, left=-0.5, right=0.5, eaves=-0.28, peak=-0.58)`
  - `window_rect(draw, cell, cx, cy, fill, hw=0.045, hh=0.05)`
  - `window_oval(draw, cell, cx, cy, fill, rx=0.08, ry=0.1)`
  - `sign(draw, cell, text, center=(0.0, -0.45), fill=(40, 36, 32), width_frac=0.7)`
  - `child_face(draw, cell, center, scale=1.0, sleep=False, sing=False)`
  - `bottle_body(draw, cell, fill, center=(0.0, 0.16), size=(0.72, 1.16), radius=0.12)`

- [ ] **Step 1: Write the failing test**

```python
import unittest

from asset_gen.geom.cell import Cell
from asset_gen.parts import wheel, window_rect


class _Draw:
    def __init__(self):
        self.ellipses = []
        self.polygons = []

    def ellipse(self, bbox, fill=None, outline=None, width=1):
        self.ellipses.append((tuple(bbox), fill, outline, width))

    def polygon(self, xy, fill=None, outline=None, width=1):
        self.polygons.append((list(xy), fill, outline, width))


class PartTests(unittest.TestCase):
    def test_wheel_draws_tire_and_hub(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        wheel(draw, cell, (0.0, 0.4), radius=0.12)
        self.assertEqual(len(draw.ellipses), 2)

    def test_window_rect_is_a_hard_quad(self):
        draw = _Draw()
        cell = Cell.from_box((0, 0, 100, 100))
        window_rect(draw, cell, 0.0, 0.1, (140, 196, 220))
        self.assertEqual(len(draw.polygons[0][0]), 4)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `PYTHONPATH=. python3 -m unittest tests.asset_gen.test_parts -v`  
Expected: FAIL with import error

- [ ] **Step 3: Implement the parts from the current helpers**

Move these existing helpers without changing their drawn result:

- `recipes/places.py`: `_building`, `_roof`, `_window`, `_rect`, `_sign_text`
- `recipes/actions.py`: `_face`
- `draw_icons/vehicles.py`: `_wheel`, rewritten onto `ring`
- daily bottle bodies that currently call `draw.rounded_rectangle`

`wheel` uses `ring` with tire `(36, 34, 32)` and hub `(210, 202, 186)`.

- [ ] **Step 4: Point current recipes at the parts**

Update `recipes/places.py`, `recipes/actions.py`, and the bottle recipes in `recipes/daily.py` to import the new parts. Keep each card's coordinates and colors.

- [ ] **Step 5: Run tests and regenerate the affected later cards into dist**

Run:

```bash
PYTHONPATH=. python3 -m unittest discover -s tests/asset_gen
python3 scripts/generate_assets.py --images-only --card card_place_01
python3 scripts/generate_assets.py --images-only --card card_action_01
python3 scripts/generate_assets.py --images-only --card card_daily_02
```

Compare `dist` output with the current learnEnglish PNGs. Stop if a card looks different.

---

### Task 3: Move color, fruit, and body leftovers to recipes

**Files:**
- Create: `asset_gen/recipes/colors.py`
- Modify: `asset_gen/recipes/fruits.py`
- Modify: `asset_gen/recipes/body.py`
- Modify: `asset_gen/draw_icons/colors.py`
- Modify: `asset_gen/draw_icons/fruits.py`
- Modify: `asset_gen/draw_icons/body.py`

**Interfaces:**
- Consumes: `blob`, `highlight`, `ground_shadow`, `stem_leaf`, `poly`, `FILLS`
- Produces: `recipe_color`, `recipe_apple`, `recipe_orange`, `recipe_grape`, `recipe_eye`, `recipe_ear`, `recipe_nose`, `recipe_mouth`

- [ ] **Step 1: Port each leftover drawer into a recipe that keeps the current silhouette**

Translate each current pixel drawer into Cell coordinates. Keep the same shapes, colors, and relative layout. Example for color:

```python
def recipe_color(draw, box, item_id):
    cell = Cell.from_box(box)
    fill = FILLS[item_id]
    ground_shadow(draw, cell, footprint_width=0.7, y=0.78)
    blob(draw, cell, (0.0, 0.0), 0.7, fill)
    highlight(draw, cell, (-0.22, -0.28), (0.22, 0.18), fill, amount=0.55)
```

Apple keeps the red disk, highlight, stem, and leaf. Orange keeps the disk, leaf, and the eight dots from `random.Random(3)`. Grape keeps the nine-circle cluster, stem, and leaf. Eye, ear, nose, and mouth keep the current geometry from `draw_icons/body.py`.

- [ ] **Step 2: Point the drawers at those recipes**

`draw_icons/colors.py`, `fruits.py`, and `body.py` become registries.

- [ ] **Step 3: Regenerate and compare**

```bash
python3 scripts/generate_assets.py --images-only --card card_color_01
python3 scripts/generate_assets.py --images-only --card card_color_02
python3 scripts/generate_assets.py --images-only --card card_fruit_01
python3 scripts/generate_assets.py --images-only --card card_body_01
```

---

### Task 4: Move pets, food, vehicles, and numbers to recipes

**Files:**
- Modify: `asset_gen/recipes/animals.py`
- Create: `asset_gen/recipes/food.py`
- Create: `asset_gen/recipes/vehicles.py`
- Create: `asset_gen/recipes/numbers.py`
- Modify: `asset_gen/draw_icons/animals.py`
- Modify: `asset_gen/draw_icons/food.py`
- Modify: `asset_gen/draw_icons/vehicles.py`
- Modify: `asset_gen/draw_icons/numbers.py`
- Test: `tests/asset_gen/test_numbers.py`

**Interfaces:**
- Consumes: Task 1 primitives, Task 2 `wheel`, existing number glyph tables
- Produces: one `recipe_<word>` per remaining ordinary item, plus `recipe_number(draw, box, item_id)`

- [ ] **Step 1: Port pets**

Cat, dog, bird, fish, rabbit, bear, lion, elephant keep the current head-shot silhouettes.

- [ ] **Step 2: Port food**

Bread, milk, egg, rice, cake, cookie, candy, juice keep the current shapes.

- [ ] **Step 3: Port vehicles**

Car, bus, bike, taxi, plane, ship, train, truck use `wheel` where the current icon has wheels, and keep body shapes.

- [ ] **Step 4: Port numbers**

Move `_PATTERN`, `_DIGIT`, `_VALUE`, and `_draw_digit` into `recipes/numbers.py`. Keep the sticker circle and the current seven-segment glyphs. `draw_icons/numbers.py` maps `item_one` through `item_twenty` to the recipe.

- [ ] **Step 5: Regenerate and compare each card**

```bash
for card in card_animal_01 card_animal_02 card_food_01 card_food_02 card_vehicle_01 card_vehicle_02 card_number_01 card_number_02 card_number_03 card_number_04 card_number_05; do
  python3 scripts/generate_assets.py --images-only --card "$card"
done
PYTHONPATH=. python3 -m unittest tests.asset_gen.test_numbers -v
```

---

### Task 5: Collapse the registry and skip special cards on purpose

**Files:**
- Modify: `asset_gen/draw_icons/__init__.py` and every `asset_gen/draw_icons/*.py`
- Modify: `scripts/generate_assets.py`
- Test: `tests/asset_gen/test_drawers.py`

**Interfaces:**
- Consumes: every `recipe_*`
- Produces: `DRAWERS` containing every ordinary `item_id`; `generate_assets.py` skips cards whose `category` is `Special` or whose `ext.special` is true

- [ ] **Step 1: Write the failing test**

```python
import unittest

from asset_gen.cards_loader import load_cards
from asset_gen.draw_icons import DRAWERS
from asset_gen.paths import cards_path


class DrawerRegistryTests(unittest.TestCase):
    def test_every_ordinary_item_has_a_recipe(self):
        cards = load_cards(cards_path())
        missing = []
        for card in cards:
            if card.get("category") == "Special" or (card.get("ext") or {}).get("special"):
                continue
            for item in card["items"]:
                if item["id"] not in DRAWERS:
                    missing.append(item["id"])
        self.assertEqual(missing, [])
```

- [ ] **Step 2: Make every ordinary drawer a one-line recipe alias**

Follow `draw_icons/geometry.py`.

- [ ] **Step 3: Skip special cards in `generate_assets.py`**

If the card is special, print `skip {cardId}: special card` and continue.

- [ ] **Step 4: Run the full engine tests**

```bash
PYTHONPATH=. python3 -m unittest discover -s tests/asset_gen
PYTHONPATH=. python3 -m unittest discover -s tests/kits
python3 scripts/generate_assets.py --images-only
```

Confirm Judy cake files are not required for generation to succeed.

---

## Execution notes

- Compare regenerated `dist` images with the current learnEnglish PNGs after each card batch.
- Do not run `scripts/export_to_learnenglish.py` until the user asks.
- Do not commit until the user asks.
