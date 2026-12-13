"""Parameterized front-face sticker renderer (face_front/v1).

Attachment rules (head ellipse is the parent):
- Cow ears: root under cheek fill; outer lobe redrawn outside the head so the
  stroke never opens a gap.
- Pig ears: large flop lobes planted on the upper head arc, hanging down/out.
- Horns: short curved stubs planted on the forehead arc.
- Patch: large blotch clipped inside the head (not shrunk to a mole).
- Muzzle/snout: cow covers chin stroke; pig ellipse sits on mid-lower face,
  with eyes stacked just above the snout top.
- Whole face is fitted so ears/horns stay inside the panel.
"""

from __future__ import annotations

import math
from typing import Any

from PIL import Image, ImageDraw

from ..draw_common import mix
from ..geom.cell import Cell
from ..primitives import blob, ground_shadow, highlight, poly
from ..primitives.base import outline_style

WHITE = (255, 255, 255)
HORN_DEFAULT = (40, 40, 44)

# Pig flop tips ~±1.5 / cow horns above head → fit silhouette in panel.
_FACE_FIT = 0.48


class _FitCell:
    """Scale normalized face coords so ears/horns stay inside the panel."""

    def __init__(self, inner: Cell, fit: float = _FACE_FIT):
        self._inner = inner
        self.fit = fit
        self.tokens = inner.tokens
        self.x, self.y, self.w, self.h = inner.x, inner.y, inner.w, inner.h

    def map_point(self, nx, ny):
        return self._inner.map_point(nx * self.fit, ny * self.fit)

    def map_radius(self, nr):
        return self._inner.map_radius(nr * self.fit)

    def stroke_width(self):
        return self._inner.stroke_width()

    def shadow_bbox(self, footprint_width=0.5, y=0.78):
        return self._inner.shadow_bbox(footprint_width * self.fit, y * self.fit)


def _ellipse_y(x: float, cx: float, rx: float, cy: float, ry: float, *, top: bool) -> float:
    t = (x - cx) / max(rx, 1e-6)
    t = max(-1.0, min(1.0, t))
    half = ry * (1.0 - t * t) ** 0.5
    return cy - half if top else cy + half


def _point_in_ellipse(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> bool:
    return ((x - cx) / max(rx, 1e-6)) ** 2 + ((y - cy) / max(ry, 1e-6)) ** 2 <= 1.0


def _ear_pose(ear: dict[str, Any], hrx: float, hry: float) -> tuple[float, float, float, float, tuple]:
    fill = tuple(ear.get("fill") or (40, 40, 44))
    side = -1.0 if float(ear["cx"]) < 0 else 1.0
    erx = float(ear["rx"])
    ery = float(ear["ry"])
    ecx = side * (hrx + erx * 0.22)
    ecy = max(-hry * 0.1, min(hry * 0.1, float(ear["cy"])))
    return ecx, ecy, erx, ery, fill


def _draw_triangle_ear(draw, cell, ear, head):
    """Legacy upright triangle ear (old pig specs)."""
    hcx, hcy = float(head["cx"]), float(head["cy"])
    hrx, hry = float(head["rx"]), float(head["ry"])
    fill = tuple(ear.get("fill") or (236, 164, 172))
    tip = ear.get("tip")
    if tip:
        tip_x, tip_y = float(tip[0]), float(tip[1])
    else:
        tip_x = float(ear["cx"])
        tip_y = float(ear["cy"]) - float(ear.get("ry") or 0.25)
    side = 1.0 if tip_x >= 0 else -1.0
    base_x = _clamp_side(tip_x * 0.55, side, 0.25, 0.55)
    surface = _ellipse_y(base_x, hcx, hrx, hcy, hry, top=True)
    half = 0.16
    bl = (base_x - half, surface + hry * 0.06)
    br = (base_x + half, surface + hry * 0.06)
    tip_y = min(tip_y, surface - 0.28)
    tip_x = base_x + side * 0.12
    poly(draw, cell, [bl, (tip_x, tip_y), br], fill, smooth=True, outline=False, samples_per_seg=5)


def _flop_ear_polygon(ear, head) -> tuple[list[tuple[float, float]], tuple]:
    """Bezier ribbon base→tip. ``free`` ears trust sculpt handles (minimal clamp)."""
    hcx, hcy = float(head["cx"]), float(head["cy"])
    hrx, hry = float(head["rx"]), float(head["ry"])
    fill = tuple(ear.get("fill") or (236, 164, 172))
    free = bool(ear.get("free"))

    base = ear.get("base")
    tip = ear.get("tip")
    if base and tip:
        bx, by = float(base[0]), float(base[1])
        tx, ty = float(tip[0]), float(tip[1])
    else:
        tip = tip or [float(ear["cx"]), float(ear["cy"])]
        tx, ty = float(tip[0]), float(tip[1])
        bx, by = tx * 0.55, -hry * 0.55

    side = 1.0 if bx >= 0 else -1.0
    if free:
        # Sculpt mode: what you drag is what you get (soft safety only).
        bx = max(-1.6, min(1.6, bx))
        by = max(-1.4, min(1.0, by))
        tx = max(-1.8, min(1.8, tx))
        ty = max(-1.2, min(1.4, ty))
        p0x, p0y = bx, by
        p1x = (bx + tx) * 0.5 + side * 0.2
        p1y = (by + ty) * 0.45
        p2x, p2y = tx, ty
        base_half = float(ear.get("base_half") or 0.22)
        tip_half = float(ear.get("tip_half") or 0.08)
    else:
        bx = side * max(0.55, min(0.9, abs(bx)))
        surface = _ellipse_y(bx, hcx, hrx, hcy, hry, top=True)
        base_y = surface + hry * 0.06
        tx = side * max(hrx + 0.35, min(1.55, abs(tx)))
        ty = max(base_y + 0.45, min(hcy + hry * 1.05, ty))
        p0x, p0y = bx, base_y
        p1x = side * (hrx + 0.5)
        p1y = base_y + (ty - base_y) * 0.35
        p2x, p2y = tx, ty
        base_half, tip_half = 0.26, 0.09

    left, right = [], []
    steps = 16
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        cx = u * u * p0x + 2 * u * t * p1x + t * t * p2x
        cy = u * u * p0y + 2 * u * t * p1y + t * t * p2y
        dx = 2 * u * (p1x - p0x) + 2 * t * (p2x - p1x)
        dy = 2 * u * (p1y - p0y) + 2 * t * (p2y - p1y)
        seg = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        nx, ny = -dy / seg, dx / seg
        half = base_half * (1.0 - t) + tip_half * t
        left.append((cx - nx * half, cy - ny * half))
        right.append((cx + nx * half, cy + ny * half))
    return left + list(reversed(right)), fill


def _draw_flop_ear(draw, cell, ear, head):
    pts, fill = _flop_ear_polygon(ear, head)
    poly(draw, cell, pts, fill, smooth=False, outline=False)


def _draw_flop_ears_outside(draw, cell, ears, head):
    """Show only the ear mass outside the head (face stays clear for eyes)."""
    image = getattr(draw, "_image", None)
    if image is None:
        for ear in ears:
            _draw_flop_ear(draw, cell, ear, head)
        return

    hcx, hcy = float(head["cx"]), float(head["cy"])
    hrx, hry = float(head["rx"]), float(head["ry"])
    w, h = image.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer_draw = ImageDraw.Draw(layer)
    # poly() needs a draw with map_point — draw into a temp via cell coords manually.
    for ear in ears:
        pts, fill = _flop_ear_polygon(ear, head)
        pix = [cell.map_point(x, y) for x, y in pts]
        if len(pix) >= 3:
            layer_draw.polygon(pix, fill=(*fill, 255))

    head_mask = Image.new("L", (w, h), 0)
    hm = ImageDraw.Draw(head_mask)
    hx, hy = cell.map_point(hcx, hcy)
    prx, pry = cell.map_radius(hrx), cell.map_radius(hry)
    # Shrink head mask so ear redraw overlaps the stroke (no floating gap).
    inset = max(2, int(cell.stroke_width() * 0.85))
    hm.ellipse((hx - prx + inset, hy - pry + inset, hx + prx - inset, hy + pry - inset), fill=255)
    outside = Image.eval(head_mask, lambda p: 255 - p)
    alpha = layer.split()[-1]
    layer.putalpha(Image.composite(alpha, Image.new("L", (w, h), 0), outside))
    image.paste(layer, (0, 0), layer)


def _clamp_side(v: float, side: float, lo: float, hi: float) -> float:
    return side * max(lo, min(hi, abs(v)))


def _draw_ears_outside(draw, cell, ears, head):
    if ears and ears[0].get("style") in ("triangle", "flop"):
        drawer = _draw_flop_ear if ears[0].get("style") == "flop" else _draw_triangle_ear
        for ear in ears:
            drawer(draw, cell, ear, head)
        return

    image = getattr(draw, "_image", None)
    hcx, hcy = float(head["cx"]), float(head["cy"])
    hrx, hry = float(head["rx"]), float(head["ry"])
    if image is None:
        for ear in ears:
            ecx, ecy, erx, ery, fill = _ear_pose(ear, hrx, hry)
            blob(draw, cell, (ecx, ecy), (erx, ery), fill)
        return

    w, h = image.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer_draw = ImageDraw.Draw(layer)
    for ear in ears:
        ecx, ecy, erx, ery, fill = _ear_pose(ear, hrx, hry)
        cx, cy = cell.map_point(ecx, ecy)
        rx, ry = cell.map_radius(erx), cell.map_radius(ery)
        layer_draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(*fill, 255))

    head_mask = Image.new("L", (w, h), 0)
    hm = ImageDraw.Draw(head_mask)
    hx, hy = cell.map_point(hcx, hcy)
    prx, pry = cell.map_radius(hrx), cell.map_radius(hry)
    inset = max(1, int(cell.stroke_width() * 0.15))
    hm.ellipse((hx - prx + inset, hy - pry + inset, hx + prx - inset, hy + pry - inset), fill=255)
    outside = Image.eval(head_mask, lambda p: 255 - p)
    alpha = layer.split()[-1]
    layer.putalpha(Image.composite(alpha, Image.new("L", (w, h), 0), outside))
    image.paste(layer, (0, 0), layer)


def _eye(draw, cell, center, radius, on_dark=False, *, rx=None, ry=None):
    """Circular or elliptical eye. Pig uses taller rx/ry for a cute look."""
    erx = float(rx if rx is not None else radius)
    ery = float(ry if ry is not None else radius)
    scale = 1.12 if on_dark else 1.0
    blob(draw, cell, center, (erx * scale, ery * scale), WHITE, outline=False)
    blob(
        draw,
        cell,
        (center[0] + erx * 0.12, center[1] + ery * 0.06),
        (erx * 0.52, ery * 0.52),
        cell.tokens.INK,
        outline=False,
    )


def _horn_on_head(draw, cell, tip, base, fill, head):
    """Curved cow horn: wide at the forehead, tapering up, arcing outward."""
    hcx, hcy = float(head["cx"]), float(head["cy"])
    hrx, hry = float(head["rx"]), float(head["ry"])

    bx = float(base[0])
    if abs(bx) < 0.14:
        bx = 0.28 if bx >= 0 else -0.28
    else:
        bx = max(-0.4, min(0.4, bx))
    side = 1.0 if bx >= 0 else -1.0

    surface = _ellipse_y(bx, hcx, hrx, hcy, hry, top=True)
    # Dig base into the head; long tapering horns that arc outward.
    base_y = surface + hry * 0.07
    length = 0.62
    base_half = 0.175
    tip_half = 0.022

    # Centerline: base → outward belly → tip (up and out).
    p0x, p0y = bx, base_y
    p1x = bx + side * 0.32
    p1y = surface - length * 0.38
    p2x = bx + side * 0.24
    p2y = surface - length

    left, right = [], []
    steps = 14
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        # Point on Bezier
        cx = u * u * p0x + 2 * u * t * p1x + t * t * p2x
        cy = u * u * p0y + 2 * u * t * p1y + t * t * p2y
        # Tangent → outward normal
        tx = 2 * u * (p1x - p0x) + 2 * t * (p2x - p1x)
        ty = 2 * u * (p1y - p0y) + 2 * t * (p2y - p1y)
        seg = max(1e-6, (tx * tx + ty * ty) ** 0.5)
        nx, ny = -ty / seg, tx / seg
        half = base_half * (1.0 - t) + tip_half * t
        left.append((cx - nx * half, cy - ny * half))
        right.append((cx + nx * half, cy + ny * half))

    poly(
        draw,
        cell,
        left + list(reversed(right)),
        fill,
        smooth=False,
        outline=False,
    )


def _draw_patch_clipped(draw, cell, patch, fill, head):
    """Draw a large blotch; clip to head instead of shrinking to a mole."""
    hcx, hcy = float(head["cx"]), float(head["cy"])
    hrx, hry = float(head["rx"]), float(head["ry"])
    pcx = float(patch["cx"])
    pcy = float(patch["cy"])
    # Enforce a readable cow blotch size (never a 痣).
    prx = max(0.5, float(patch["rx"]))
    pry = max(0.62, float(patch["ry"]))

    image = getattr(draw, "_image", None)
    if image is None:
        blob(draw, cell, (pcx, pcy), (prx, pry), fill, outline=False)
        return {"cx": pcx, "cy": pcy, "rx": prx, "ry": pry}

    w, h = image.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer_draw = ImageDraw.Draw(layer)
    cx, cy = cell.map_point(pcx, pcy)
    rx = cell.map_radius(prx)
    ry = cell.map_radius(pry)
    layer_draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(*fill, 255))

    mask = Image.new("L", (w, h), 0)
    mask_draw = ImageDraw.Draw(mask)
    hx, hy = cell.map_point(hcx, hcy)
    mrx = cell.map_radius(hrx)
    mry = cell.map_radius(hry)
    inset = max(1, int(cell.stroke_width() * 0.35))
    mask_draw.ellipse(
        (hx - mrx + inset, hy - mry + inset, hx + mrx - inset, hy + mry - inset),
        fill=255,
    )
    alpha = layer.split()[-1]
    layer.putalpha(Image.composite(alpha, Image.new("L", (w, h), 0), mask))
    image.paste(layer, (0, 0), layer)
    return {"cx": pcx, "cy": pcy, "rx": prx, "ry": pry}


def render_face_front(draw, box, spec: dict[str, Any]) -> None:
    if spec.get("schema") != "face_front/v1":
        raise ValueError(f"unsupported schema: {spec.get('schema')}")

    fit = float(spec.get("face_fit") or _FACE_FIT)
    cell = _FitCell(Cell.from_box(box), fit=fit)
    ink = cell.tokens.INK

    ground_shadow(draw, cell, footprint_width=0.7, y=1.05)

    head = spec["head"]
    head_fill = tuple(head.get("fill") or (252, 252, 254))
    hcx, hcy = float(head["cx"]), float(head["cy"])
    hrx, hry = float(head["rx"]), float(head["ry"])
    ears = list(spec.get("ears") or [])

    # Oval ears behind head; pig flop/triangle ears drawn after stroke.
    styled = ("triangle", "flop")
    oval_ears = [e for e in ears if e.get("style") not in styled]
    pig_ears = [e for e in ears if e.get("style") in styled]
    for ear in oval_ears:
        ecx, ecy, erx, ery, fill = _ear_pose(ear, hrx, hry)
        blob(draw, cell, (ecx, ecy), (erx, ery), fill)

    flop_ears = [e for e in pig_ears if e.get("style") == "flop"]
    tri_ears = [e for e in pig_ears if e.get("style") == "triangle"]
    free_flops = [e for e in flop_ears if e.get("free")]
    bound_flops = [e for e in flop_ears if not e.get("free")]
    # Bound ears: root under head. Free (sculpt) ears drawn after stroke as-is.
    for ear in bound_flops:
        _draw_flop_ear(draw, cell, ear, head)

    blob(draw, cell, (hcx, hcy), (hrx, hry), head_fill, outline=False)

    patch = spec.get("patch")
    patch_fill = None
    fitted_patch = None
    if patch:
        patch_fill = tuple(patch.get("fill") or (32, 32, 36))
        fitted_patch = _draw_patch_clipped(draw, cell, patch, patch_fill, head)

    species = (spec.get("species") or "cow").lower()
    # Soft forehead highlight for cow only — pig face stays clean pink.
    if species != "pig":
        hl_cx = hcx - 0.32
        if not fitted_patch or hl_cx + 0.2 < fitted_patch["cx"] - fitted_patch["rx"] * 0.55:
            highlight(
                draw,
                cell,
                (hl_cx, hcy - hry * 0.35),
                (0.14, 0.1),
                head_fill,
                amount=0.22,
            )
    muzzle = spec["muzzle"]
    mfill = tuple(muzzle.get("fill") or (244, 176, 186))
    mrx = float(muzzle["rx"])
    mry = float(muzzle["ry"])
    mcx = float(muzzle["cx"])
    if species == "pig":
        # Horizontal ellipse snout (not a circle disk).
        mrx = min(0.72, max(0.4, mrx))
        mry = min(mrx * 0.75, max(0.24, min(0.42, mry)))
        if mry > mrx * 0.8:
            mry = mrx * 0.68
        mcy = max(hry * 0.08, min(hry * 0.45, float(muzzle["cy"])))
    else:
        mrx = min(0.94, max(0.72, mrx))
        mcy = min(float(muzzle["cy"]), hcy + hry - mry * 0.88)
        mcy = max(mcy, hcy + hry * 0.2)
        blob(draw, cell, (mcx, mcy), (mrx, mry), mfill, outline=False)
        blob(draw, cell, (mcx, mcy), (mrx, mry), mfill, outline=True)

    stroke_color, stroke_w = outline_style(cell, head_fill, True)
    if stroke_color is not None:
        if species == "pig":
            hx, hy = cell.map_point(hcx, hcy)
            prx, pry = cell.map_radius(hrx), cell.map_radius(hry)
            draw.ellipse(
                (hx - prx, hy - pry, hx + prx, hy + pry),
                outline=stroke_color,
                width=stroke_w,
            )
        else:
            chin_cut = mcy - mry * 0.55
            pts = []
            for i in range(0, 361, 2):
                a = math.radians(i)
                x = hcx + hrx * math.cos(a)
                y = hcy + hry * math.sin(a)
                if y <= chin_cut:
                    pts.append(cell.map_point(x, y))
                elif pts:
                    if len(pts) >= 2:
                        draw.line(pts, fill=stroke_color, width=stroke_w, joint="curve")
                    pts = []
            if len(pts) >= 2:
                draw.line(pts, fill=stroke_color, width=stroke_w, joint="curve")

    if oval_ears:
        _draw_ears_outside(draw, cell, oval_ears, head)
    if bound_flops:
        _draw_flop_ears_outside(draw, cell, bound_flops, head)
    for ear in free_flops:
        _draw_flop_ear(draw, cell, ear, head)
    for ear in tri_ears:
        _draw_triangle_ear(draw, cell, ear, head)

    for horn in spec.get("horns") or []:
        tip = horn["tip"]
        base = horn.get("base") or [tip[0] * 0.4, -hry * 0.75]
        fill = tuple(horn.get("fill") or HORN_DEFAULT)
        _horn_on_head(draw, cell, tip, base, fill, head)

    # Pig snout on top of head stroke; soft pad ties snout to the face plane.
    if species == "pig":
        pad = mix(head_fill, mfill, 0.45)
        blob(
            draw,
            cell,
            (mcx, mcy - mry * 0.15),
            (mrx * 1.12, mry * 1.35),
            pad,
            outline=False,
        )
        blob(draw, cell, (mcx, mcy), (mrx, mry), mfill, outline=False)
        blob(draw, cell, (mcx, mcy), (mrx, mry), mfill, outline=True)

    nostrils = spec.get("nostrils") or {}
    ox = float(nostrils.get("offset_x") or 0.16)
    nr = float(nostrils.get("r") or 0.05)
    nfill = mix(mfill, ink, 0.55)
    blob(draw, cell, (mcx - ox, mcy), (nr, nr * 0.75), nfill, outline=False)
    blob(draw, cell, (mcx + ox, mcy), (nr, nr * 0.75), nfill, outline=False)

    for eye in spec.get("eyes") or []:
        on_dark = False
        if patch_fill and fitted_patch:
            if abs(eye["cx"] - fitted_patch["cx"]) < fitted_patch["rx"] * 0.95 and abs(
                eye["cy"] - fitted_patch["cy"]
            ) < fitted_patch["ry"] * 0.95:
                on_dark = True
        r = float(eye.get("r") or 0.1)
        _eye(
            draw,
            cell,
            (eye["cx"], eye["cy"]),
            r,
            on_dark=on_dark,
            rx=eye.get("rx"),
            ry=eye.get("ry"),
        )
