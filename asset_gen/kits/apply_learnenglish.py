"""Paste a face_front animal into learnEnglish animals3 sheets."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from ..colors import COVER_SIZE, PANELS, PAPER, RENDER_SCALE
from ..draw_common import box_px, mix, rounded_panel
from ..paths import learnenglish_root, miniprogram_out
from ..render import compact_png, draw_frame
from .face_front import render_face_front
from .species_profiles import get_profile

MAIN_NAME = "animals3_main.png"
COVER_NAME = "animals3_cover.png"

# Default: silhouette span vs cell. Keep margin so ears/horns aren't clipped.
_DEFAULT_APPLY_FILL = 0.74


def _images_dir() -> Path:
    return learnenglish_root() / "miniprogram" / "assets" / "images"


_PAPER_RGB = (246, 241, 231)


def _near(c: tuple[int, int, int], ref: tuple[int, int, int], tol: int) -> bool:
    return (
        abs(c[0] - ref[0]) <= tol
        and abs(c[1] - ref[1]) <= tol
        and abs(c[2] - ref[2]) <= tol
    )


def _is_sheet_chrome(
    c: tuple[int, int, int],
    *,
    x: int | None = None,
    y: int | None = None,
    w: int | None = None,
    h: int | None = None,
) -> bool:
    """Paper / outer ink frame — not cow ears, horns, or face patch."""
    r, g, b = c
    if _near(c, _PAPER_RGB, 28) or _near(c, PAPER, 28):
        return True
    # Near-black only counts as frame near the image border (not interior ink).
    if r < 70 and g < 70 and b < 70 and w and h and x is not None and y is not None:
        m = max(3, int(min(w, h) * 0.07))
        if x < m or y < m or x >= w - m or y >= h - m:
            return True
    return False


def _content_bbox(
    img: Image.Image,
    panel: tuple[int, int, int],
    tol: int = 32,
) -> tuple[int, int, int, int]:
    """Tight bbox of the animal via background flood-fill from the corners."""
    from collections import deque

    px = img.load()
    w, h = img.size

    def is_bg(c: tuple[int, int, int], x: int, y: int) -> bool:
        return _is_sheet_chrome(c, x=x, y=y, w=w, h=h) or _near(c, panel, tol)

    seen = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()
    seeds = [
        (0, 0),
        (w - 1, 0),
        (0, h - 1),
        (w - 1, h - 1),
        (w // 2, 1),
        (1, h // 2),
        (w - 2, h // 2),
        (w // 2, h - 2),
    ]
    for sx, sy in seeds:
        c = px[sx, sy][:3]
        if is_bg(c, sx, sy) and not seen[sy][sx]:
            seen[sy][sx] = True
            q.append((sx, sy))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if nx < 0 or ny < 0 or nx >= w or ny >= h or seen[ny][nx]:
                continue
            if is_bg(px[nx, ny][:3], nx, ny):
                seen[ny][nx] = True
                q.append((nx, ny))

    min_x, min_y, max_x, max_y = w, h, -1, -1
    for y in range(h):
        row = seen[y]
        for x in range(w):
            if row[x]:
                continue
            if x < min_x:
                min_x = x
            if y < min_y:
                min_y = y
            if x > max_x:
                max_x = x
            if y > max_y:
                max_y = y
    if max_x < 0:
        m = max(4, int(min(w, h) * 0.08))
        return m, m, w - m, h - m
    pad = max(2, int(min(w, h) * 0.04))
    return (
        max(0, min_x - pad),
        max(0, min_y - pad),
        min(w, max_x + 1 + pad),
        min(h, max_y + 1 + pad),
    )


def _autofit_to_panel(
    src: Image.Image,
    panel: tuple[int, int, int],
    cell_w: int,
    cell_h: int,
    *,
    fill: float,
) -> Image.Image:
    """Scale animal content so its bbox fills ``fill`` of the cell, then center on panel."""
    x0, y0, x1, y1 = _content_bbox(src, panel)
    crop = src.crop((x0, y0, x1, y1))
    cw, ch = crop.size
    # Hard cap: clear gutter so side ears/horns stay inside the round panel.
    max_frac = 0.72
    max_span = min(cell_w, cell_h) * max_frac
    target = min(max_span, min(cell_w, cell_h) * max(0.55, min(max_frac, fill)))
    scale = target / max(cw, ch)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    if nw > cell_w * max_frac or nh > cell_h * max_frac:
        s2 = min((cell_w * max_frac) / nw, (cell_h * max_frac) / nh)
        nw = max(1, int(round(nw * s2)))
        nh = max(1, int(round(nh * s2)))
    fitted = crop.resize((nw, nh), Image.Resampling.LANCZOS)

    out = Image.new("RGB", (cell_w, cell_h), PAPER)
    draw = ImageDraw.Draw(out)
    margin = max(2, int(min(cell_w, cell_h) * 0.02))
    rounded_panel(draw, (margin, margin, cell_w - margin * 2, cell_h - margin * 2), panel)
    ox = (cell_w - nw) // 2
    oy = (cell_h - nh) // 2
    out.paste(fitted, (ox, oy))
    return out


def render_species_cell(spec: dict[str, Any], cell_w: int, cell_h: int) -> Image.Image:
    profile = get_profile(spec.get("species") or "cow")
    panel = tuple(profile.get("panel") or PANELS.get(profile["item_id"], (236, 236, 240)))
    fill = float(spec.get("apply_fill") or profile.get("apply_fill") or _DEFAULT_APPLY_FILL)
    face_fit = float(spec.get("face_fit") or profile.get("face_fit") or 0.5)

    scale = max(cell_w, cell_h) * RENDER_SCALE
    canvas = Image.new("RGB", (scale, scale), panel)
    draw = ImageDraw.Draw(canvas)
    draw._image = canvas
    # Extra inset so flop/side ears aren't clipped by the working canvas.
    inset = scale * 0.1
    box = (inset, inset, scale - inset * 2, scale - inset * 2)
    spec_draw = dict(spec)
    # Slightly smaller fit → more room for ears/horns inside the box.
    spec_draw["face_fit"] = min(face_fit, 0.5)
    render_face_front(draw, box, spec_draw)

    # Downscale working image then autofit content into the animals3 cell.
    mid = canvas.resize(
        (max(cell_w * 2, 128), max(cell_h * 2, 128)),
        Image.Resampling.LANCZOS,
    )
    return _autofit_to_panel(mid, panel, cell_w, cell_h, fill=fill)


def render_cover_hero(spec: dict[str, Any], size: int = COVER_SIZE) -> Image.Image:
    profile = get_profile(spec.get("species") or "cow")
    panel = tuple(profile.get("panel") or PANELS.get(profile["item_id"], (236, 236, 240)))
    scale = size * RENDER_SCALE
    canvas = Image.new("RGB", (scale, scale), PAPER)
    draw = ImageDraw.Draw(canvas)
    margin = scale * 0.08
    rounded_panel(
        draw,
        (margin, margin, scale - margin * 2, scale - margin * 2),
        mix(PAPER, panel, 0.12),
    )
    hero = (scale * 0.16, scale * 0.14, scale * 0.68, scale * 0.72)
    rounded_panel(draw, hero, panel)
    render_face_front(draw, hero, spec)
    draw_frame(draw, scale)
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def patch_animals3_main(spec: dict[str, Any], main_path: Path | None = None) -> Path:
    profile = get_profile(spec.get("species") or "cow")
    dest = main_path or (_images_dir() / MAIN_NAME)
    if not dest.is_file():
        raise FileNotFoundError(f"missing {dest}")

    sheet = Image.open(dest).convert("RGB")
    size = sheet.size[0]
    box = box_px(profile["hotspot"], size)
    x, y, w, h = [int(round(v)) for v in box]
    cell = render_species_cell(spec, w, h)
    sheet.paste(cell, (x, y))

    dest.parent.mkdir(parents=True, exist_ok=True)
    compact_png(sheet).save(dest, format="PNG", optimize=True)

    mirror = miniprogram_out() / "assets" / "images" / MAIN_NAME
    mirror.parent.mkdir(parents=True, exist_ok=True)
    compact_png(sheet).save(mirror, format="PNG", optimize=True)
    return dest


def patch_animals3_cover(spec: dict[str, Any], cover_path: Path | None = None) -> Path | None:
    profile = get_profile(spec.get("species") or "cow")
    if not profile.get("update_cover"):
        return None
    dest = cover_path or (_images_dir() / COVER_NAME)
    cover = render_cover_hero(spec, COVER_SIZE)
    dest.parent.mkdir(parents=True, exist_ok=True)
    compact_png(cover).save(dest, format="PNG", optimize=True)

    mirror = miniprogram_out() / "assets" / "images" / COVER_NAME
    mirror.parent.mkdir(parents=True, exist_ok=True)
    compact_png(cover).save(mirror, format="PNG", optimize=True)
    return dest


# Full animals3 2×2 — used to keep horse/duck visual mass near cow/pig.
_ANIMALS3_SLOTS: list[tuple[str, dict[str, float]]] = [
    ("item_cow", {"x": 5, "y": 5, "width": 42, "height": 42}),
    ("item_pig", {"x": 53, "y": 5, "width": 42, "height": 42}),
    ("item_horse", {"x": 5, "y": 53, "width": 42, "height": 42}),
    ("item_duck", {"x": 53, "y": 53, "width": 42, "height": 42}),
]


def render_recipe_cell(item_id: str, cell_w: int, cell_h: int, *, fill: float = _DEFAULT_APPLY_FILL) -> Image.Image:
    """Render a classic side/full-body recipe and autofit into the cell."""
    from ..draw_icons.animals import DRAWERS

    draw_fn = DRAWERS.get(item_id)
    if draw_fn is None:
        raise KeyError(f"no icon recipe for {item_id}")
    panel = tuple(PANELS.get(item_id) or (236, 236, 240))
    scale = max(cell_w, cell_h) * RENDER_SCALE
    canvas = Image.new("RGB", (scale, scale), panel)
    draw = ImageDraw.Draw(canvas)
    inset = scale * 0.08
    box = (inset, inset, scale - inset * 2, scale - inset * 2)
    draw_fn(draw, box)
    mid = canvas.resize((max(cell_w * 2, 128), max(cell_h * 2, 128)), Image.Resampling.LANCZOS)
    return _autofit_to_panel(mid, panel, cell_w, cell_h, fill=fill)


def rebuild_animals3_side_cells(
    main_path: Path | None = None,
    *,
    fill: float = _DEFAULT_APPLY_FILL,
) -> Path:
    """Re-render horse/duck so their visual mass matches cow/pig heads."""
    dest = main_path or (_images_dir() / MAIN_NAME)
    sheet = Image.open(dest).convert("RGB")
    size = sheet.size[0]
    for item_id, hotspot in _ANIMALS3_SLOTS:
        if item_id not in ("item_horse", "item_duck"):
            continue
        x, y, w, h = [int(round(v)) for v in box_px(hotspot, size)]
        cell = render_recipe_cell(item_id, w, h, fill=fill)
        sheet.paste(cell, (x, y))
    compact_png(sheet).save(dest, format="PNG", optimize=True)
    mirror = miniprogram_out() / "assets" / "images" / MAIN_NAME
    mirror.parent.mkdir(parents=True, exist_ok=True)
    compact_png(sheet).save(mirror, format="PNG", optimize=True)
    return dest


def apply_to_learnenglish(spec: dict[str, Any]) -> dict[str, str]:
    """Write current species into its animals3 slot (and cover if configured)."""
    main = patch_animals3_main(spec)
    # Keep full-body cells on the same fill scale as face cells.
    rebuild_animals3_side_cells(main)
    cover = patch_animals3_cover(spec)
    out = {
        "species": spec.get("species") or "cow",
        "main": str(main),
        "main_rel": f"miniprogram/assets/images/{MAIN_NAME}",
    }
    if cover:
        out["cover"] = str(cover)
        out["cover_rel"] = f"miniprogram/assets/images/{COVER_NAME}"
    return out


# Backward-compatible alias
def apply_cow_to_learnenglish(spec: dict[str, Any]) -> dict[str, str]:
    return apply_to_learnenglish(spec)
