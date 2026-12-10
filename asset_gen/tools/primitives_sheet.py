"""Labeled sample sheet of primitives. Visual QA only, not a card."""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ..geom.cell import Cell
from ..primitives import (
    bent_limb,
    blob,
    capsule,
    capsule_between,
    checker_band,
    crescent,
    dots,
    finger_fan,
    ground_shadow,
    highlight,
    poly,
    ring,
    stem_leaf,
    wedge,
)

PAPER = (244, 236, 224)
PANEL = (255, 250, 242)
PANEL_EDGE = (214, 196, 174)
INK = (36, 34, 32)

COLS = 5
ROWS = 3
CELL = 200
LABEL_H = 32
PAD = 28
GAP = 18
PANEL_INSET = 8

NAMES = (
    "blob",
    "capsule",
    "capsule_angle",
    "capsule_between",
    "bent_limb",
    "crescent",
    "wedge",
    "stem_leaf",
    "poly",
    "highlight",
    "finger_fan",
    "ring",
    "checker_band",
    "dots",
    "ground_shadow",
)


def sheet_size():
    width = PAD * 2 + COLS * CELL + (COLS - 1) * GAP
    height = PAD * 2 + ROWS * (CELL + LABEL_H) + (ROWS - 1) * GAP
    return width, height


def layout_boxes():
    boxes = []
    for index, name in enumerate(NAMES):
        col = index % COLS
        row = index // COLS
        x = PAD + col * (CELL + GAP)
        y = PAD + row * (CELL + LABEL_H + GAP)
        boxes.append(
            (
                name,
                (
                    x + PANEL_INSET,
                    y + PANEL_INSET,
                    x + CELL - PANEL_INSET,
                    y + CELL - PANEL_INSET,
                ),
            )
        )
    return boxes


def _blob(draw, cell):
    blob(draw, cell, (0, 0), (0.72, 0.56), (232, 120, 74))


def _capsule(draw, cell):
    capsule(draw, cell, (0, 0.04), 1.5, 0.52, (240, 196, 60))


def _capsule_angle(draw, cell):
    capsule(draw, cell, (0, 0), 1.4, 0.4, (90, 168, 96), angle=35)


def _capsule_between(draw, cell):
    capsule_between(draw, cell, (-0.7, -0.55), (0.7, 0.55), 0.36, (232, 120, 74))


def _bent_limb(draw, cell):
    bent_limb(draw, cell, (-0.65, -0.7), (-0.1, 0.05), (0.7, 0.55), 0.38, (216, 156, 116))


def _crescent(draw, cell):
    crescent(
        draw,
        cell,
        [(-0.2, -0.72), (0.28, -0.1), (0.02, 0.72)],
        lambda t: 0.12 + 0.16 * math.sin(t * math.pi),
        (240, 196, 60),
        highlight=(255, 244, 210),
    )


def _wedge(draw, cell):
    wedge(
        draw,
        cell,
        tip=(0.0, -0.7),
        left=(-0.82, 0.62),
        right=(0.82, 0.62),
        layers=[
            {"inset": 0.0, "fill": (46, 140, 78)},
            {"inset": 0.12, "fill": (236, 244, 214)},
            {"inset": 0.2, "fill": (232, 72, 88)},
        ],
    )


def _stem_leaf(draw, cell):
    stem_leaf(
        draw,
        cell,
        (0.0, 0.4),
        (0.08, -0.5),
        leaf_style="ellipse",
        fill_stem=(110, 68, 40),
        fill_leaf=(46, 140, 78),
    )


def _poly(draw, cell):
    poly(
        draw,
        cell,
        [
            (0.0, -0.75),
            (0.62, -0.32),
            (0.5, 0.5),
            (0.0, 0.78),
            (-0.5, 0.5),
            (-0.62, -0.32),
        ],
        (90, 168, 96),
    )


def _highlight(draw, cell):
    blob(draw, cell, (0, 0.1), 0.7, (216, 156, 116))
    highlight(draw, cell, (-0.2, -0.1), (0.28, 0.22), (216, 156, 116))


def _finger_fan(draw, cell):
    blob(draw, cell, (0.0, 0.45), (0.55, 0.4), (228, 168, 128))
    finger_fan(draw, cell, (228, 168, 128))


def _ring(draw, cell):
    ring(draw, cell, (0, 0), 0.68, 0.3, INK, (210, 202, 186))


def _checker_band(draw, cell):
    checker_band(
        draw,
        cell,
        (-0.9, -0.32),
        (1.8, 0.64),
        8,
        2,
        INK,
        (248, 236, 160),
    )


def _dots(draw, cell):
    dots(
        draw,
        cell,
        [(-0.45, -0.35), (0.0, -0.4), (0.45, -0.3), (-0.28, 0.1), (0.28, 0.12), (0.0, 0.48)],
        0.1,
        (176, 64, 52),
    )


def _ground_shadow(draw, cell):
    ground_shadow(draw, cell, footprint_width=0.85, y=0.0)


_PAINTERS = {
    "blob": _blob,
    "capsule": _capsule,
    "capsule_angle": _capsule_angle,
    "capsule_between": _capsule_between,
    "bent_limb": _bent_limb,
    "crescent": _crescent,
    "wedge": _wedge,
    "stem_leaf": _stem_leaf,
    "poly": _poly,
    "highlight": _highlight,
    "finger_fan": _finger_fan,
    "ring": _ring,
    "checker_band": _checker_band,
    "dots": _dots,
    "ground_shadow": _ground_shadow,
}


def render_sheet():
    image = Image.new("RGB", sheet_size(), PAPER)
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    for name, box in layout_boxes():
        x0, y0, x1, y1 = box
        panel = (
            x0 - PANEL_INSET,
            y0 - PANEL_INSET,
            x1 + PANEL_INSET,
            y1 + PANEL_INSET,
        )
        draw.rounded_rectangle(panel, radius=16, fill=PANEL, outline=PANEL_EDGE, width=2)
        cell = Cell.from_box((x0, y0, x1 - x0, y1 - y0))
        _PAINTERS[name](draw, cell)
        label_top = panel[3] + 6
        text_box = draw.textbbox((0, 0), name, font=font)
        tw = text_box[2] - text_box[0]
        tx = panel[0] + (CELL - tw) / 2 - text_box[0]
        draw.text((tx, label_top), name, fill=INK, font=font)
    return image


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render a primitives sample sheet.")
    parser.add_argument("--out", required=True, help="PNG path to write")
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    render_sheet().save(out)


if __name__ == "__main__":
    main()
