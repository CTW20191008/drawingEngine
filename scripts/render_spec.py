#!/usr/bin/env python3
"""Render a face_front/v1 spec JSON to a demo PNG."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw

from asset_gen.colors import MAIN_SIZE, PAPER, RENDER_SCALE, PANELS
from asset_gen.draw_common import rounded_panel
from asset_gen.kits.face_front import render_face_front
from asset_gen.render import compact_png, draw_frame


def render_spec_to_image(spec: dict, size: int = MAIN_SIZE) -> Image.Image:
    scale = size * RENDER_SCALE
    canvas = Image.new("RGB", (scale, scale), PAPER)
    draw = ImageDraw.Draw(canvas)
    box = (scale * 0.1, scale * 0.1, scale * 0.8, scale * 0.8)
    panel_key = "item_cow"
    rounded_panel(draw, box, PANELS.get(panel_key, (230, 230, 235)))
    render_face_front(draw, box, spec)
    draw_frame(draw, scale)
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    img = render_spec_to_image(spec)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    compact_png(img).save(args.output, format="PNG", optimize=True)
    print(args.output, args.output.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
