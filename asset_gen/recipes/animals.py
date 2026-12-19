"""Farm, ocean, and pet animal recipes on the Cell + primitive kit.

Farm Friends: the cow and pig are face-annotator renders of the published
``specs/faces/crow_002.json`` and ``specs/faces/pig_sculpt.json``; horse and
duck stay side views. On the animals3 sheet all four are placed the way the
annotator's cell autofit pasted them. Ocean animals stay side-view with a
soft shadow under the body. Pet Friends (cat, dog, bird, fish, rabbit, bear,
lion, elephant) keep the published min-side placement.
"""

import json
import math
from functools import lru_cache

from PIL import Image, ImageDraw

from ..colors import FILLS, INK, PANELS
from ..draw_common import mix
from ..geom.cell import Cell
from ..kits.face_front import render_face_front
from ..kits.species_profiles import get_profile
from ..parts.farm import quad_stance, stub_feet
from ..paths import ENGINE_ROOT
from ..primitives import (
    arc,
    bent_limb,
    blob,
    capsule,
    capsule_between,
    dots,
    ground_shadow,
    highlight,
    poly,
)

WHITE = (255, 255, 255)
BILL = (232, 120, 42)
SPRAY = (244, 250, 255)

_FACE_SPECS = {
    "cow": ENGINE_ROOT / "specs" / "faces" / "crow_002.json",
    "pig": ENGINE_ROOT / "specs" / "faces" / "pig_sculpt.json",
}
# render_species_cell draws the face in a 10% inset square; render_recipe_cell uses 8%.
_FACE_CELL_INSET = 0.1
_RECIPE_CELL_INSET = 0.08


def _eye(draw, cell, center, radius=0.05):
    blob(draw, cell, center, radius, WHITE, outline=False)
    blob(
        draw,
        cell,
        (center[0] + radius * 0.32, center[1] + radius * 0.06),
        radius * 0.46,
        cell.tokens.INK,
        outline=False,
    )


def _measure_cell(paint, panel, side, inset_frac):
    """Inset and content bbox of the annotator's working canvas for a ``side``-px cell."""
    # apply_learnenglish imports render, which imports the drawer table built from this module.
    from ..kits.apply_learnenglish import _content_bbox

    canvas = Image.new("RGB", (side, side), panel)
    inset = side * inset_frac
    paint(ImageDraw.Draw(canvas), (inset, inset, side - inset * 2, side - inset * 2))
    return inset, _content_bbox(canvas, panel)


def _autofit_box(box, side, inset, bbox, fill):
    """Box that replays the annotator's autofit paste inside a sheet cell.

    The published cell is the drawing in an inset square, cropped to its
    content bbox, scaled so that bbox spans ``fill`` of the cell, and
    centered. That is one uniform scale and offset, so the drawing can go
    straight into the returned box instead.
    """
    x, y, w, h = box
    x0, y0, x1, y1 = bbox
    fill = max(0.55, min(0.72, fill))
    cw, ch = x1 - x0, y1 - y0
    k = min(w, h) * fill / max(cw, ch)
    left = x + (w - cw * k) / 2 + (inset - x0) * k
    top = y + (h - ch * k) / 2 + (inset - y0) * k
    face = (side - inset * 2) * k
    return (left, top, face, face)


@lru_cache(maxsize=None)
def _published_face_spec(species):
    return json.loads(_FACE_SPECS[species].read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _face_cell_spec(species):
    """Spec as ``render_species_cell`` passes it: face_fit capped at 0.5."""
    spec = _published_face_spec(species)
    face_fit = float(spec.get("face_fit") or get_profile(species).get("face_fit") or 0.5)
    return {**spec, "face_fit": min(face_fit, 0.5)}


@lru_cache(maxsize=8)
def _face_cell_reference(species, side):
    spec = _face_cell_spec(species)
    return _measure_cell(
        lambda draw, box: render_face_front(draw, box, spec),
        tuple(get_profile(species)["panel"]),
        side,
        _FACE_CELL_INSET,
    )


def _face_cell_box(box, species):
    """Face box for ``render_species_cell`` placement inside a sheet hotspot."""
    _, _, w, h = box
    side = int(round(max(w, h)))
    inset, bbox = _face_cell_reference(species, side)
    fill = float(_published_face_spec(species).get("apply_fill") or get_profile(species)["apply_fill"])
    return _autofit_box(box, side, inset, bbox, fill)


@lru_cache(maxsize=8)
def _recipe_cell_reference(paint, item_id, side):
    panel = tuple(PANELS.get(item_id) or (236, 236, 240))
    return _measure_cell(paint, panel, side, _RECIPE_CELL_INSET)


def _recipe_cell_box(box, paint, item_id):
    """Drawing box for ``render_recipe_cell`` placement inside a sheet hotspot.

    ``paint`` must be the inner drawing, not the ``DRAWERS`` entry: the kit
    looks recipes up in ``DRAWERS``, so going through it would recurse.
    """
    from ..kits.apply_learnenglish import _DEFAULT_APPLY_FILL

    _, _, w, h = box
    side = int(round(max(w, h)))
    inset, bbox = _recipe_cell_reference(paint, item_id, side)
    return _autofit_box(box, side, inset, bbox, _DEFAULT_APPLY_FILL)


def recipe_cow(draw, box):
    """Front cow head-shot: the face-annotator render of the published spec."""
    _, _, w, h = box
    # Square sheet hotspots were published through the annotator's cell autofit;
    # the taller cover hero box had the face drawn straight in.
    if abs(w - h) < 1:
        render_face_front(draw, _face_cell_box(box, "cow"), _face_cell_spec("cow"))
    else:
        render_face_front(draw, box, _published_face_spec("cow"))


def recipe_pig(draw, box):
    """Front pig head-shot: the face-annotator render of the published spec."""
    render_face_front(draw, _face_cell_box(box, "pig"), _face_cell_spec("pig"))


def _draw_horse(draw, box):
    """Side horse: long neck/face, mane, taller thicker legs."""
    cell = Cell.from_box(box)
    fill = FILLS["item_horse"]
    ink = cell.tokens.INK
    mane = mix(fill, ink, 0.5)
    ground_shadow(draw, cell, footprint_width=0.84, y=0.88)
    quad_stance(
        draw,
        cell,
        (-0.36, -0.12, 0.2, 0.42),
        hip_y=0.18,
        foot_y=0.8,
        thickness=0.2,
        fill=fill,
    )
    poly(
        draw,
        cell,
        [(-0.42, -0.06), (-0.78, -0.08), (-0.72, 0.42), (-0.52, 0.38), (-0.46, 0.08)],
        mane,
        samples_per_seg=5,
    )
    poly(
        draw,
        cell,
        [
            (0.92, -0.18),
            (0.72, -0.28),
            (0.54, -0.54),
            (0.36, -0.4),
            (0.16, -0.22),
            (-0.12, -0.3),
            (-0.48, -0.14),
            (-0.56, 0.1),
            (-0.18, 0.24),
            (0.22, 0.26),
            (0.42, 0.04),
            (0.5, -0.14),
            (0.7, -0.1),
            (0.92, -0.06),
        ],
        fill,
        samples_per_seg=6,
    )
    poly(
        draw,
        cell,
        [
            (0.5, -0.48),
            (0.36, -0.68),
            (0.24, -0.42),
            (0.1, -0.58),
            (0.0, -0.32),
            (0.14, -0.28),
            (0.3, -0.36),
            (0.44, -0.4),
        ],
        mane,
        smooth=False,
    )
    poly(draw, cell, [(0.4, -0.42), (0.32, -0.68), (0.52, -0.46)], fill, smooth=False)
    blob(draw, cell, (0.74, -0.28), (0.05, 0.13), mix(fill, WHITE, 0.62), outline=False)
    highlight(draw, cell, (-0.22, -0.18), (0.09, 0.06), fill, amount=0.28)
    dots(draw, cell, [(0.86, -0.12)], 0.02, ink)
    _eye(draw, cell, (0.58, -0.32), 0.048)


def recipe_horse(draw, box):
    """Side horse placed the way the annotator's recipe-cell autofit pasted it."""
    _draw_horse(draw, _recipe_cell_box(box, _draw_horse, "item_horse"))


def _draw_duck(draw, box):
    """Side duck: round body/head, flat bill, short stub feet (no T-sticks)."""
    cell = Cell.from_box(box)
    fill = FILLS["item_duck"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.66, y=0.82)
    stub_feet(draw, cell, (0.0, 0.24), y=0.42, fill=BILL, length=0.22, thickness=0.12)
    poly(
        draw,
        cell,
        [(-0.38, 0.02), (-0.64, -0.06), (-0.6, 0.16), (-0.32, 0.14)],
        fill,
        smooth=False,
    )
    capsule_between(draw, cell, (0.08, 0.02), (0.3, -0.22), 0.2, fill)
    blob(draw, cell, (-0.06, 0.12), (0.42, 0.3), fill)
    blob(draw, cell, (0.34, -0.32), (0.24, 0.22), fill)
    blob(draw, cell, (-0.04, 0.1), (0.18, 0.12), mix(fill, ink, 0.16), outline=False)
    poly(
        draw,
        cell,
        [(0.46, -0.38), (0.92, -0.34), (0.94, -0.18), (0.46, -0.2)],
        BILL,
        smooth=False,
    )
    dots(draw, cell, [(0.8, -0.28)], 0.016, ink)
    highlight(draw, cell, (0.22, -0.4), (0.09, 0.07), fill)
    _eye(draw, cell, (0.4, -0.32), 0.05)


def recipe_duck(draw, box):
    """Side duck placed the way the annotator's recipe-cell autofit pasted it."""
    _draw_duck(draw, _recipe_cell_box(box, _draw_duck, "item_duck"))


def recipe_whale(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_whale"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.72, y=0.58)
    # Shallow wide fluke — a tall fork reads as a fish tail.
    poly(
        draw,
        cell,
        [(-0.55, -0.02), (-0.94, -0.16), (-0.76, 0.0), (-0.94, 0.14), (-0.52, 0.04)],
        fill,
        smooth=False,
    )
    # Square head, heavy front, narrow peduncle.
    poly(
        draw,
        cell,
        [
            (0.55, -0.36),
            (0.78, -0.28),
            (0.88, -0.06),
            (0.88, 0.18),
            (0.62, 0.34),
            (0.18, 0.28),
            (-0.22, 0.12),
            (-0.62, 0.02),
            (-0.55, -0.08),
            (-0.22, -0.26),
            (0.18, -0.4),
        ],
        fill,
        samples_per_seg=5,
    )
    poly(draw, cell, [(0.15, 0.08), (0.42, 0.28), (0.05, 0.26)], fill, smooth=False)
    blob(draw, cell, (0.28, 0.12), (0.28, 0.12), mix(fill, WHITE, 0.55), outline=False)
    dots(draw, cell, [(0.42, -0.28)], 0.02, ink)
    for center, radius in (
        ((0.4, -0.52), 0.05),
        ((0.5, -0.68), 0.065),
        ((0.32, -0.66), 0.045),
        ((0.42, -0.84), 0.055),
    ):
        blob(draw, cell, center, radius, SPRAY, outline=False)
    highlight(draw, cell, (0.35, -0.16), (0.16, 0.1), fill)
    _eye(draw, cell, (0.62, -0.04), 0.04)


def recipe_shark(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_shark"]
    ink = cell.tokens.INK
    gill = mix(fill, ink, 0.45)
    ground_shadow(draw, cell, footprint_width=0.72, y=0.58)
    poly(
        draw,
        cell,
        [(-0.5, -0.02), (-0.92, -0.4), (-0.66, 0.02), (-0.9, 0.26), (-0.46, 0.08)],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [
            (0.9, 0.0),
            (0.55, -0.18),
            (0.05, -0.14),
            (-0.42, -0.04),
            (-0.62, 0.02),
            (-0.38, 0.12),
            (0.12, 0.24),
            (0.58, 0.14),
            (0.88, 0.08),
        ],
        fill,
        samples_per_seg=5,
    )
    # Tall triangle dorsal is the shark cue; belly and gills keep it from reading as a whale.
    poly(draw, cell, [(0.22, -0.12), (0.02, -0.68), (-0.16, -0.08)], fill, smooth=False)
    poly(draw, cell, [(0.12, 0.08), (0.38, 0.28), (0.02, 0.3)], fill, smooth=False)
    blob(draw, cell, (0.12, 0.1), (0.36, 0.08), mix(fill, WHITE, 0.78), outline=False)
    for x in (0.48, 0.38, 0.28):
        poly(draw, cell, [(x, -0.06), (x - 0.02, 0.08)], gill, closed=False, outline=False, smooth=False)
    poly(draw, cell, [(0.62, 0.06), (0.84, 0.1), (0.64, 0.14)], gill, smooth=False)
    highlight(draw, cell, (0.2, -0.08), (0.12, 0.06), fill)
    _eye(draw, cell, (0.62, -0.08), 0.04)


def recipe_dolphin(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_dolphin"]
    ground_shadow(draw, cell, footprint_width=0.68, y=0.52)
    poly(
        draw,
        cell,
        [(-0.42, 0.0), (-0.82, -0.26), (-0.56, 0.02), (-0.84, 0.22), (-0.4, 0.08)],
        fill,
        smooth=False,
    )
    # Long beak and a short curved dorsal — slimmer than the whale, softer than the shark.
    poly(
        draw,
        cell,
        [
            (0.92, -0.02),
            (0.66, -0.1),
            (0.48, -0.3),
            (0.18, -0.18),
            (-0.22, -0.06),
            (-0.5, 0.0),
            (-0.28, 0.12),
            (0.2, 0.2),
            (0.55, 0.06),
            (0.78, 0.04),
        ],
        fill,
        samples_per_seg=5,
    )
    poly(draw, cell, [(0.08, -0.14), (-0.02, -0.48), (-0.16, -0.08)], fill, smooth=False)
    blob(draw, cell, (0.15, 0.08), (0.28, 0.08), mix(fill, WHITE, 0.5), outline=False)
    poly(
        draw,
        cell,
        [(0.58, 0.0), (0.72, 0.05), (0.86, 0.0)],
        mix(fill, cell.tokens.INK, 0.35),
        closed=False,
        outline=False,
        smooth=True,
        samples_per_seg=4,
    )
    highlight(draw, cell, (0.15, -0.14), (0.12, 0.08), fill)
    _eye(draw, cell, (0.5, -0.16), 0.042)


def recipe_seal(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_seal"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.7, y=0.62)
    # Sausage body, dog-like nose, whiskers, flippers — no dorsal fin.
    poly(
        draw,
        cell,
        [
            (0.72, 0.02),
            (0.5, -0.22),
            (0.16, -0.26),
            (-0.28, -0.14),
            (-0.68, 0.04),
            (-0.48, 0.24),
            (0.08, 0.34),
            (0.5, 0.22),
            (0.76, 0.1),
        ],
        fill,
        samples_per_seg=6,
    )
    poly(draw, cell, [(0.2, 0.12), (0.52, 0.32), (0.22, 0.42), (0.02, 0.22)], fill, smooth=False)
    poly(draw, cell, [(-0.55, 0.08), (-0.82, -0.02), (-0.78, 0.2), (-0.5, 0.18)], fill, smooth=False)
    blob(draw, cell, (0.12, 0.16), (0.28, 0.1), mix(fill, WHITE, 0.45), outline=False)
    blob(draw, cell, (0.7, 0.04), (0.06, 0.045), ink, outline=False)
    for dy in (-0.04, 0.02, 0.08):
        poly(
            draw,
            cell,
            [(0.64, 0.02 + dy), (0.9, dy)],
            ink,
            closed=False,
            outline=False,
            smooth=False,
        )
    highlight(draw, cell, (0.05, -0.1), (0.16, 0.08), fill)
    _eye(draw, cell, (0.42, -0.08), 0.055)


def recipe_crab(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_crab"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.8, y=0.72)
    for side in (-1, 1):
        for y0, x1, y1 in ((-0.02, 0.78, -0.22), (0.12, 0.84, 0.16), (0.24, 0.7, 0.48)):
            capsule_between(draw, cell, (side * 0.28, y0), (side * x1, y1), 0.07, fill)
        # Open pincer: two tips with a notch between them.
        poly(
            draw,
            cell,
            [
                (side * 0.22, -0.08),
                (side * 0.5, -0.32),
                (side * 0.78, -0.52),
                (side * 0.58, -0.28),
                (side * 0.86, -0.16),
                (side * 0.48, -0.08),
                (side * 0.24, 0.06),
            ],
            fill,
            smooth=False,
        )
    blob(draw, cell, (0.0, 0.08), (0.38, 0.28), fill)
    highlight(draw, cell, (-0.12, -0.02), (0.12, 0.08), fill)
    for side in (-1, 1):
        capsule_between(draw, cell, (side * 0.1, -0.12), (side * 0.16, -0.42), 0.055, fill)
        _eye(draw, cell, (side * 0.17, -0.48), 0.05)
    dots(draw, cell, [(0.0, 0.12)], 0.03, mix(fill, ink, 0.35))


def recipe_turtle(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_turtle"]
    ink = cell.tokens.INK
    limb = mix(fill, ink, 0.22)
    ground_shadow(draw, cell, footprint_width=0.7, y=0.78)
    for center in ((-0.42, -0.16), (0.42, -0.16), (-0.46, 0.28), (0.46, 0.28)):
        blob(draw, cell, center, (0.16, 0.11), limb)
    capsule(draw, cell, (0.0, 0.55), 0.16, 0.08, limb, axis="y")
    capsule_between(draw, cell, (0.0, -0.28), (0.0, -0.46), 0.12, fill)
    blob(draw, cell, (0.0, -0.52), (0.16, 0.13), fill)
    _eye(draw, cell, (-0.06, -0.54), 0.032)
    _eye(draw, cell, (0.06, -0.54), 0.032)
    # Domed shell covers the limb roots. A plain dome stays a shell; seam lines were reading as a face.
    blob(draw, cell, (0.0, 0.05), (0.48, 0.38), fill)
    blob(draw, cell, (0.0, 0.04), (0.3, 0.22), mix(fill, WHITE, 0.18), outline=False)
    highlight(draw, cell, (-0.12, -0.06), (0.1, 0.08), fill)


def recipe_octopus(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_octopus"]
    sucker = mix(fill, WHITE, 0.62)
    ground_shadow(draw, cell, footprint_width=0.62, y=0.86)
    arms = (
        ((-0.28, -0.08), (-0.62, -0.02), (-0.88, 0.18)),
        ((-0.2, -0.02), (-0.48, 0.22), (-0.62, 0.62)),
        ((-0.1, 0.02), (-0.22, 0.4), (-0.28, 0.88)),
        ((-0.02, 0.04), (-0.02, 0.46), (0.02, 0.9)),
        ((0.08, 0.02), (0.2, 0.42), (0.22, 0.86)),
        ((0.16, -0.02), (0.42, 0.28), (0.55, 0.68)),
        ((0.24, -0.06), (0.58, 0.08), (0.86, 0.28)),
        ((0.3, -0.12), (0.7, -0.08), (0.9, 0.05)),
    )
    for root, mid, tip in arms:
        bent_limb(
            draw,
            cell,
            a=root,
            b=mid,
            c=tip,
            thickness=0.11,
            fill=fill,
            join=0.45,
            ends=0.35,
        )
    blob(draw, cell, (0.0, -0.38), (0.4, 0.34), fill)
    highlight(draw, cell, (-0.14, -0.5), (0.14, 0.1), fill)
    _eye(draw, cell, (-0.12, -0.32), 0.055)
    _eye(draw, cell, (0.12, -0.32), 0.055)
    poly(
        draw,
        cell,
        [(-0.1, -0.16), (0.0, -0.08), (0.1, -0.16)],
        mix(fill, cell.tokens.INK, 0.35),
        closed=False,
        outline=False,
        smooth=True,
        samples_per_seg=4,
    )


def recipe_starfish(draw, box):
    cell = Cell.from_box(box)
    fill = FILLS["item_starfish"]
    ink = cell.tokens.INK
    ground_shadow(draw, cell, footprint_width=0.55, y=0.72)
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        radius = 0.84 if i % 2 == 0 else 0.34
        points.append((math.cos(angle) * radius, math.sin(angle) * radius))
    poly(draw, cell, points, fill, smooth=False)
    blob(draw, cell, (0.0, 0.02), 0.16, mix(fill, WHITE, 0.35), outline=False)
    arm_dots = []
    for i in range(5):
        angle = -math.pi / 2 + i * 2 * math.pi / 5
        arm_dots.append((math.cos(angle) * 0.5, math.sin(angle) * 0.5))
        arm_dots.append((math.cos(angle) * 0.68, math.sin(angle) * 0.68))
    dots(draw, cell, arm_dots, 0.035, mix(fill, ink, 0.28))
    highlight(draw, cell, (-0.08, -0.1), (0.1, 0.08), fill)
    _eye(draw, cell, (-0.1, -0.06), 0.04)
    _eye(draw, cell, (0.1, -0.06), 0.04)


def recipe_cat(draw, box):
    """Pet head-shot: pointed ears, oval eyes, whiskers."""
    cell = Cell.from_box(box)
    fur = FILLS["item_cat"]
    dark = mix(fur, INK, 0.25)
    inner = (244, 176, 166)
    cx, cy, s = cell.box_center(0.78)
    hairline = cell.norm_stroke(1)
    poly(
        draw,
        cell,
        [
            (cx - s * 0.55, cy - s * 0.05),
            (cx - s * 0.32, cy - s * 0.95),
            (cx - s * 0.02, cy - s * 0.18),
        ],
        fur,
        outline=dark,
        smooth=False,
        width=hairline,
    )
    poly(
        draw,
        cell,
        [
            (cx + s * 0.55, cy - s * 0.05),
            (cx + s * 0.32, cy - s * 0.95),
            (cx + s * 0.02, cy - s * 0.18),
        ],
        fur,
        outline=dark,
        smooth=False,
        width=hairline,
    )
    poly(
        draw,
        cell,
        [
            (cx - s * 0.42, cy - s * 0.08),
            (cx - s * 0.28, cy - s * 0.62),
            (cx - s * 0.12, cy - s * 0.16),
        ],
        inner,
        outline=False,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [
            (cx + s * 0.42, cy - s * 0.08),
            (cx + s * 0.28, cy - s * 0.62),
            (cx + s * 0.12, cy - s * 0.16),
        ],
        inner,
        outline=False,
        smooth=False,
    )
    blob(
        draw,
        cell,
        (cx, cy + s * 0.10),
        (s * 0.62, s * 0.52),
        fur,
        outline=dark,
        width=cell.norm_stroke(4),
    )
    blob(draw, cell, (cx - s * 0.21, cy + s * 0.07), (s * 0.13, s * 0.15), INK, outline=False)
    blob(draw, cell, (cx + s * 0.21, cy + s * 0.07), (s * 0.13, s * 0.15), INK, outline=False)
    blob(
        draw,
        cell,
        (cx - s * 0.21, cy + s * 0.04),
        (s * 0.05, s * 0.06),
        (255, 248, 240),
        outline=False,
    )
    blob(
        draw,
        cell,
        (cx + s * 0.21, cy + s * 0.04),
        (s * 0.05, s * 0.06),
        (255, 248, 240),
        outline=False,
    )
    poly(
        draw,
        cell,
        [(cx, cy + s * 0.18), (cx - s * 0.1, cy + s * 0.32), (cx + s * 0.1, cy + s * 0.32)],
        (214, 112, 122),
        outline=False,
        smooth=False,
    )
    whisker = cell.norm_stroke(3)
    for side in (-1, 1):
        for offset in (0.08, 0.2, 0.32):
            poly(
                draw,
                cell,
                [
                    (cx + side * s * 0.12, cy + s * offset),
                    (cx + side * s * 0.72, cy + s * (offset - 0.08)),
                ],
                INK,
                closed=False,
                outline=False,
                smooth=False,
                width=whisker,
            )


def recipe_dog(draw, box):
    """Pet head-shot: floppy ears, tan muzzle, tongue."""
    cell = Cell.from_box(box)
    fur = FILLS["item_dog"]
    dark = mix(fur, INK, 0.28)
    cx, cy, s = cell.box_center(0.8)
    stroke = cell.norm_stroke(4)
    blob(
        draw,
        cell,
        (cx - s * 0.60, cy + s * 0.285),
        (s * 0.35, s * 0.435),
        fur,
        outline=dark,
        width=stroke,
    )
    blob(
        draw,
        cell,
        (cx + s * 0.60, cy + s * 0.285),
        (s * 0.35, s * 0.435),
        fur,
        outline=dark,
        width=stroke,
    )
    blob(
        draw,
        cell,
        (cx, cy + s * 0.07),
        (s * 0.58, s * 0.55),
        fur,
        outline=dark,
        width=stroke,
    )
    blob(draw, cell, (cx, cy + s * 0.25), (s * 0.28, s * 0.23), (244, 214, 186), outline=False)
    blob(draw, cell, (cx - s * 0.12, cy), (s * 0.10, s * 0.12), INK, outline=False)
    blob(draw, cell, (cx + s * 0.12, cy), (s * 0.10, s * 0.12), INK, outline=False)
    blob(draw, cell, (cx, cy + s * 0.24), (s * 0.08, s * 0.08), INK, outline=False)
    blob(draw, cell, (cx, cy + s * 0.40), (s * 0.16, s * 0.10), (214, 96, 110), outline=False)


def recipe_bird(draw, box):
    """Pet side bird: tail, belly, beak, stick legs."""
    cell = Cell.from_box(box)
    body = FILLS["item_bird"]
    dark = mix(body, INK, 0.3)
    belly = mix(body, (255, 248, 236), 0.72)
    cx, cy, s = cell.box_center(0.82)
    stroke = cell.norm_stroke(4)
    poly(
        draw,
        cell,
        [
            (cx - s * 0.15, cy - s * 0.05),
            (cx - s * 0.85, cy - s * 0.28),
            (cx - s * 0.72, cy + s * 0.08),
            (cx - s * 0.2, cy + s * 0.12),
        ],
        dark,
        outline=False,
        smooth=False,
    )
    blob(
        draw,
        cell,
        (cx + s * 0.10, cy + s * 0.10),
        (s * 0.52, s * 0.38),
        body,
        outline=dark,
        width=stroke,
    )
    blob(draw, cell, (cx + s * 0.215, cy + s * 0.20), (s * 0.265, s * 0.22), belly, outline=False)
    blob(
        draw,
        cell,
        (cx + s * 0.53, cy - s * 0.42),
        (s * 0.25, s * 0.30),
        body,
        outline=dark,
        width=stroke,
    )
    poly(
        draw,
        cell,
        [
            (cx + s * 0.7, cy - s * 0.48),
            (cx + s * 1.05, cy - s * 0.38),
            (cx + s * 0.7, cy - s * 0.28),
        ],
        (232, 164, 54),
        outline=False,
        smooth=False,
    )
    blob(draw, cell, (cx + s * 0.55, cy - s * 0.50), (s * 0.07, s * 0.08), INK, outline=False)
    blob(
        draw,
        cell,
        (cx + s * 0.545, cy - s * 0.515),
        (s * 0.025, s * 0.035),
        (255, 248, 240),
        outline=False,
    )
    blob(
        draw,
        cell,
        (cx + s * 0.165, cy - s * 0.05),
        (s * 0.215, s * 0.17),
        mix(body, (255, 255, 255), 0.25),
        outline=False,
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.42, cy + s * 0.48), (cx + s * 0.32, cy + s * 0.78)],
        dark,
        closed=False,
        outline=False,
        smooth=False,
        width=stroke,
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.55, cy + s * 0.46), (cx + s * 0.62, cy + s * 0.78)],
        dark,
        closed=False,
        outline=False,
        smooth=False,
        width=stroke,
    )


def recipe_fish(draw, box):
    """Pet side fish: forked tail, fins, pale eye."""
    cell = Cell.from_box(box)
    body = FILLS["item_fish"]
    dark = mix(body, INK, 0.28)
    cx, cy, s = cell.box_center(0.86)
    poly(
        draw,
        cell,
        [(cx - s * 0.35, cy), (cx - s * 0.95, cy - s * 0.38), (cx - s * 0.95, cy + s * 0.38)],
        dark,
        outline=False,
        smooth=False,
    )
    blob(
        draw,
        cell,
        (cx + s * 0.085, cy),
        (s * 0.635, s * 0.38),
        body,
        outline=dark,
        width=cell.norm_stroke(4),
    )
    poly(
        draw,
        cell,
        [(cx + s * 0.05, cy - s * 0.36), (cx + s * 0.28, cy - s * 0.68), (cx + s * 0.42, cy - s * 0.2)],
        dark,
        outline=False,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [(cx - s * 0.05, cy + s * 0.28), (cx + s * 0.18, cy + s * 0.58), (cx + s * 0.32, cy + s * 0.22)],
        dark,
        outline=False,
        smooth=False,
    )
    blob(draw, cell, (cx + s * 0.38, cy - s * 0.01), (s * 0.10, s * 0.11), (255, 248, 240), outline=False)
    blob(draw, cell, (cx + s * 0.41, cy + s * 0.01), (s * 0.05, s * 0.05), INK, outline=False)
    arc(
        draw,
        cell,
        cx - s * 0.2,
        cy - s * 0.22,
        cx + s * 0.15,
        cy + s * 0.28,
        300,
        70,
        mix(body, (255, 255, 255), 0.45),
        width=cell.norm_stroke(6),
    )


def recipe_rabbit(draw, box):
    """Pet head-shot: tall ears, pink nose, smile."""
    cell = Cell.from_box(box)
    fur = FILLS["item_rabbit"]
    dark = mix(fur, INK, 0.28)
    inner = (244, 176, 186)
    cx, cy, s = cell.box_center(0.72)
    stroke = cell.norm_stroke(4)
    for side in (-1, 1):
        blob(
            draw,
            cell,
            (cx + side * s * 0.28, cy - s * 0.60),
            (s * 0.16, s * 0.55),
            fur,
            outline=dark,
            width=stroke,
        )
        blob(
            draw,
            cell,
            (cx + side * s * 0.28, cy - s * 0.565),
            (s * 0.08, s * 0.385),
            inner,
            outline=False,
        )
    blob(
        draw,
        cell,
        (cx, cy + s * 0.10),
        (s * 0.58, s * 0.52),
        fur,
        outline=dark,
        width=stroke,
    )
    blob(draw, cell, (cx - s * 0.18, cy + s * 0.04), (s * 0.10, s * 0.12), INK, outline=False)
    blob(draw, cell, (cx + s * 0.18, cy + s * 0.04), (s * 0.10, s * 0.12), INK, outline=False)
    blob(draw, cell, (cx, cy + s * 0.26), (s * 0.10, s * 0.08), (214, 112, 122), outline=False)
    arc(
        draw,
        cell,
        cx - s * 0.22,
        cy + s * 0.28,
        cx + s * 0.22,
        cy + s * 0.52,
        20,
        160,
        INK,
        width=cell.norm_stroke(3),
    )


def recipe_bear(draw, box):
    """Pet head-shot: round ears and tan snout."""
    cell = Cell.from_box(box)
    fur = FILLS["item_bear"]
    dark = mix(fur, INK, 0.28)
    snout = (232, 206, 172)
    cx, cy, s = cell.box_center(0.78)
    stroke = cell.norm_stroke(4)
    blob(
        draw,
        cell,
        (cx - s * 0.47, cy - s * 0.50),
        (s * 0.25, s * 0.28),
        fur,
        outline=dark,
        width=stroke,
    )
    blob(
        draw,
        cell,
        (cx + s * 0.47, cy - s * 0.50),
        (s * 0.25, s * 0.28),
        fur,
        outline=dark,
        width=stroke,
    )
    blob(
        draw,
        cell,
        (cx, cy + s * 0.10),
        (s * 0.62, s * 0.52),
        fur,
        outline=dark,
        width=stroke,
    )
    blob(
        draw,
        cell,
        (cx, cy + s * 0.25),
        (s * 0.32, s * 0.23),
        snout,
        outline=dark,
        width=cell.norm_stroke(3),
    )
    blob(draw, cell, (cx - s * 0.12, cy + s * 0.03), (s * 0.10, s * 0.11), INK, outline=False)
    blob(draw, cell, (cx + s * 0.12, cy + s * 0.03), (s * 0.10, s * 0.11), INK, outline=False)
    blob(draw, cell, (cx, cy + s * 0.24), (s * 0.10, s * 0.08), INK, outline=False)


def recipe_lion(draw, box):
    """Pet head-shot: mane disk, face, smile."""
    cell = Cell.from_box(box)
    mane = (186, 112, 36)
    face = FILLS["item_lion"]
    dark = mix(face, INK, 0.28)
    cx, cy, s = cell.box_center(0.7)
    stroke = cell.norm_stroke(4)
    blob(draw, cell, (cx, cy), (s * 1.05, s * 1.0), mane, outline=dark, width=stroke)
    blob(
        draw,
        cell,
        (cx, cy + s * 0.05),
        (s * 0.58, s * 0.53),
        face,
        outline=dark,
        width=stroke,
    )
    blob(draw, cell, (cx - s * 0.15, cy + s * 0.04), (s * 0.11, s * 0.12), INK, outline=False)
    blob(draw, cell, (cx + s * 0.15, cy + s * 0.04), (s * 0.11, s * 0.12), INK, outline=False)
    poly(
        draw,
        cell,
        [(cx, cy + s * 0.18), (cx - s * 0.1, cy + s * 0.32), (cx + s * 0.1, cy + s * 0.32)],
        (196, 96, 72),
        outline=False,
        smooth=False,
    )
    arc(
        draw,
        cell,
        cx - s * 0.28,
        cy + s * 0.22,
        cx + s * 0.28,
        cy + s * 0.5,
        15,
        165,
        INK,
        width=cell.norm_stroke(3),
    )


def recipe_elephant(draw, box):
    """Pet head-shot: wide ears and hanging trunk."""
    cell = Cell.from_box(box)
    hide = FILLS["item_elephant"]
    dark = mix(hide, INK, 0.3)
    cx, cy, s = cell.box_center(0.78)
    stroke = cell.norm_stroke(4)
    hairline = cell.norm_stroke(1)
    blob(
        draw,
        cell,
        (cx, cy),
        (s * 0.70, s * 0.55),
        hide,
        outline=dark,
        width=stroke,
    )
    blob(
        draw,
        cell,
        (cx - s * 0.70, cy - s * 0.05),
        (s * 0.25, s * 0.30),
        hide,
        outline=dark,
        width=stroke,
    )
    blob(
        draw,
        cell,
        (cx + s * 0.70, cy - s * 0.05),
        (s * 0.25, s * 0.30),
        hide,
        outline=dark,
        width=stroke,
    )
    poly(
        draw,
        cell,
        [
            (cx - s * 0.08, cy + s * 0.2),
            (cx + s * 0.12, cy + s * 0.15),
            (cx + s * 0.05, cy + s * 0.95),
            (cx - s * 0.18, cy + s * 0.9),
        ],
        hide,
        outline=dark,
        smooth=False,
        width=hairline,
    )
    blob(draw, cell, (cx - s * 0.12, cy), (s * 0.10, s * 0.12), INK, outline=False)
    blob(draw, cell, (cx + s * 0.12, cy), (s * 0.10, s * 0.12), INK, outline=False)
