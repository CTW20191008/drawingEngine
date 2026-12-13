"""Pixel landmarks → face_front/v1 spec (normalized to head frame)."""

from __future__ import annotations

from typing import Any

from .species_profiles import get_profile

# Backward-compatible defaults (cow).
LANDMARK_ORDER = get_profile("cow")["order"]
REQUIRED = get_profile("cow")["required"]


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _ellipse_top_y(x: float, rx: float, ry: float) -> float:
    t = _clamp(x / max(rx, 1e-6), -1.0, 1.0)
    return -ry * (1.0 - t * t) ** 0.5


def _sanitize_horn(
    tip: tuple[float, float],
    base: tuple[float, float],
    head_ry: float,
    *,
    side: float,
) -> tuple[list[float], list[float]]:
    """Short stubs near the crown — not wide cheek spikes."""
    tx, ty = tip
    bx, by = base
    if by < ty:
        tx, ty, bx, by = bx, by, tx, ty

    bx = side * _clamp(abs(bx), 0.18, 0.36)
    tx = side * _clamp(abs(tx), 0.16, 0.34)

    surface = _ellipse_top_y(bx, 1.0, head_ry)
    base_y = surface + head_ry * 0.06
    length = _clamp(surface - ty if ty < surface else 0.28, 0.26, 0.38)
    tip_y = surface - length
    tip_x = side * _clamp(abs(tx) + 0.04, 0.2, 0.4)
    return [tip_x, tip_y], [bx, base_y]


def _ear_from_click(
    ex: float,
    ey: float,
    head_ry: float,
    *,
    style: str,
    fill: list[int],
) -> dict[str, Any]:
    side = -1.0 if ex < 0 else 1.0
    if style == "triangle":
        # Legacy pointed tips (kept for old specs).
        tip_x = side * _clamp(abs(ex), 0.55, 1.15)
        tip_y = _clamp(ey, -head_ry * 1.15, -head_ry * 0.55)
        return {
            "style": "triangle",
            "cx": tip_x * 0.75,
            "cy": tip_y + head_ry * 0.12,
            "tip": [tip_x, tip_y],
            "rx": 0.22,
            "ry": 0.28,
            "fill": list(fill),
        }

    outside = max(0.0, abs(ex) - 1.0)
    rx = _clamp(0.34 + outside * 0.45, 0.36, 0.5)
    ry = _clamp(rx * 0.7, 0.26, 0.36)
    cx = side * (1.0 + rx * 0.35)
    cy = _clamp(ey * 0.45, -head_ry * 0.12, head_ry * 0.12)
    return {
        "style": "oval",
        "cx": cx,
        "cy": cy,
        "rx": rx,
        "ry": ry,
        "fill": list(fill),
    }


def _flop_ear_from_base_tip(
    base: tuple[float, float],
    tip: tuple[float, float],
    head_ry: float,
    *,
    side: float,
    fill: list[int],
) -> dict[str, Any]:
    """Pig ear like a horn: keep annotated base/tip, lightly plant base on crown."""
    bx, by = base
    tx, ty = tip
    bx = side * _clamp(abs(bx), 0.28, 0.92)
    surface = _ellipse_top_y(bx, 1.0, head_ry)
    # Prefer annotated height if it's already near the crown; else snap to arc.
    base_y = surface + head_ry * 0.1
    if by < surface + head_ry * 0.35:
        base_y = _clamp(by, surface, surface + head_ry * 0.2)

    tip_x = side * _clamp(abs(tx), 0.55, 1.55)
    tip_y = ty
    if tip_y < base_y + 0.25:
        tip_y = base_y + _clamp(abs(ty - by), 0.35, 1.0)
    tip_y = _clamp(tip_y, base_y + 0.3, head_ry * 1.05)
    return {
        "style": "flop",
        "cx": (bx + tip_x) * 0.5,
        "cy": (base_y + tip_y) * 0.5,
        "base": [bx, base_y],
        "tip": [tip_x, tip_y],
        "rx": 0.45,
        "ry": 0.65,
        "fill": list(fill),
    }


def landmarks_to_spec(
    points: dict[str, tuple[float, float] | list[float]],
    image_size: tuple[int, int],
    *,
    species: str = "cow",
    source: str = "",
) -> dict[str, Any]:
    profile = get_profile(species)
    required = profile["required"]
    missing = [k for k in required if k not in points]
    if missing:
        raise ValueError(f"missing landmarks: {', '.join(missing)}")

    def xy(name: str) -> tuple[float, float]:
        p = points[name]
        return float(p[0]), float(p[1])

    cx, cy = xy("head_center")
    hx, hy = xy("head_right")
    head_rx_px = ((hx - cx) ** 2 + (hy - cy) ** 2) ** 0.5
    if head_rx_px < 1e-6:
        raise ValueError("head_right too close to head_center")

    def norm(name: str) -> tuple[float, float]:
        x, y = xy(name)
        return (x - cx) / head_rx_px, (y - cy) / head_rx_px

    def dist(a: str, b: str) -> float:
        ax, ay = norm(a)
        bx, by = norm(b)
        return ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5

    _, bottom_y = norm("head_bottom")
    bottom_y = abs(bottom_y)

    # Forehead top cue: horns for cow. Pig flop ears hang down — do NOT use
    # ear tips as crown (they'd squash the head into a circle).
    if profile["has_horns"]:
        top_y = (
            min(
                norm("horn_left_tip")[1],
                norm("horn_right_tip")[1],
                norm("horn_left_base")[1],
                norm("horn_right_base")[1],
            )
            - 0.06
        )
    elif species == "pig":
        # Flat wide head (width > height): crown from chin, not ear tips.
        top_y = -_clamp(bottom_y * 0.62, 0.55, 0.75)
    else:
        top_y = min(norm("ear_left")[1], norm("ear_right")[1], -0.7) - 0.04

    if top_y > -0.35:
        top_y = -_clamp(bottom_y * 0.85, 0.85, 1.15)

    geom_cy = (top_y + bottom_y) / 2.0
    if species == "pig":
        # rx is normalized to 1.0 → ry < 1 makes a wide flat ellipse.
        head_ry = _clamp((bottom_y - top_y) / 2.0, 0.62, 0.78)
    else:
        head_ry = _clamp((bottom_y - top_y) / 2.0, 0.88, 1.22)

    def shift(p: tuple[float, float]) -> tuple[float, float]:
        return p[0], p[1] - geom_cy

    mcx, mcy = shift(norm("muzzle_center"))
    muzzle_rx = _clamp(dist("muzzle_center", "muzzle_right"), 0.35, 0.88)
    if species == "pig":
        # Horizontal ellipse snout (wider than tall), mid-lower face.
        muzzle_rx = _clamp(muzzle_rx, 0.42, 0.78)
        muzzle_ry = _clamp(muzzle_rx * 0.68, 0.26, 0.42)
        mcy = _clamp(mcy, head_ry * 0.12, head_ry * 0.48)
    else:
        muzzle_ry = _clamp(muzzle_rx * 0.58, 0.3, 0.48)
        mcy = _clamp(mcy, head_ry * 0.25, head_ry * 0.62)

    elx, ely = shift(norm("eye_left"))
    erx, ery = shift(norm("eye_right"))
    ely = _clamp(ely, -head_ry * 0.25, head_ry * 0.2)
    ery = _clamp(ery, -head_ry * 0.25, head_ry * 0.2)
    eye_r = _clamp(dist("eye_left", "eye_right") * 0.15, 0.07, 0.13)
    if species == "pig":
        # Big cute eyes: tall vertical ellipses above the snout.
        eye_rx = _clamp(dist("eye_left", "eye_right") * 0.26, 0.16, 0.26)
        eye_ry = _clamp(eye_rx * 1.45, 0.22, 0.36)
        snout_top = mcy - muzzle_ry
        # Keep eyes clearly on the face, not clipped by the crown stroke.
        ely = _clamp(min(ely, snout_top - eye_ry * 0.85), -head_ry * 0.28, snout_top - eye_ry * 0.5)
        ery = _clamp(min(ery, snout_top - eye_ry * 0.85), -head_ry * 0.28, snout_top - eye_ry * 0.5)
        eyes_spec = [
            {"cx": elx, "cy": ely, "rx": eye_rx, "ry": eye_ry, "r": eye_rx},
            {"cx": erx, "cy": ery, "rx": eye_rx, "ry": eye_ry, "r": eye_rx},
        ]
    else:
        eyes_spec = [
            {"cx": elx, "cy": ely, "r": eye_r},
            {"cx": erx, "cy": ery, "r": eye_r},
        ]

    ear_fill = list(profile["ear_fill"])
    ear_style = profile["ear_style"]
    if ear_style == "flop":
        ears_spec = [
            _flop_ear_from_base_tip(
                shift(norm("ear_left_base")),
                shift(norm("ear_left_tip")),
                head_ry,
                side=-1.0,
                fill=ear_fill,
            ),
            _flop_ear_from_base_tip(
                shift(norm("ear_right_base")),
                shift(norm("ear_right_tip")),
                head_ry,
                side=1.0,
                fill=ear_fill,
            ),
        ]
    else:
        ears_spec = [
            _ear_from_click(*shift(norm("ear_left")), head_ry, style=ear_style, fill=ear_fill),
            _ear_from_click(*shift(norm("ear_right")), head_ry, style=ear_style, fill=ear_fill),
        ]

    spec: dict[str, Any] = {
        "schema": "face_front/v1",
        "species": species,
        "source": source,
        "image_size": [int(image_size[0]), int(image_size[1])],
        "head": {
            "cx": 0.0,
            "cy": 0.0,
            "rx": 1.0,
            "ry": head_ry,
            "fill": list(profile["head_fill"]),
        },
        "muzzle": {
            "cx": _clamp(mcx, -0.15, 0.15),
            "cy": mcy,
            "rx": muzzle_rx,
            "ry": muzzle_ry,
            "fill": list(profile["muzzle_fill"]),
        },
        "eyes": eyes_spec,
        "ears": ears_spec,
        "nostrils": {
            "offset_x": _clamp(muzzle_rx * (0.22 if species == "pig" else 0.28), 0.1, 0.26),
            "r": _clamp(muzzle_rx * (0.09 if species == "pig" else 0.065), 0.04, 0.08),
        },
    }

    if species == "pig":
        # Ellipse snout on mid-lower face; wide flat head (rx > ry).
        spec["muzzle"]["cy"] = _clamp(float(spec["muzzle"]["cy"]), head_ry * 0.1, head_ry * 0.55)
        spec["head"]["ry"] = _clamp(head_ry, 0.62, 0.78)
    else:
        spec["muzzle"]["cy"] = min(spec["muzzle"]["cy"], head_ry - muzzle_ry * 0.92)

    if profile["has_horns"]:
        hl_tip_s, hl_base_s = _sanitize_horn(
            shift(norm("horn_left_tip")),
            shift(norm("horn_left_base")),
            head_ry,
            side=-1.0,
        )
        hr_tip_s, hr_base_s = _sanitize_horn(
            shift(norm("horn_right_tip")),
            shift(norm("horn_right_base")),
            head_ry,
            side=1.0,
        )
        spec["horns"] = [
            {"tip": hl_tip_s, "base": hl_base_s, "fill": [40, 40, 44]},
            {"tip": hr_tip_s, "base": hr_base_s, "fill": [40, 40, 44]},
        ]
    else:
        spec["horns"] = []

    if profile["has_patch"]:
        if "patch_center" in points:
            pcx, pcy = shift(norm("patch_center"))
            if "patch_edge" in points:
                pr = dist("patch_center", "patch_edge")
            else:
                pr = 0.55
            pr = _clamp(pr, 0.45, 0.85)
            pcx = _clamp(pcx, 0.15, 0.62)
            pcy = _clamp(pcy, -head_ry * 0.45, head_ry * 0.2)
            spec["patch"] = {
                "cx": pcx,
                "cy": pcy,
                "rx": pr,
                "ry": pr * 1.25,
                "fill": [32, 32, 36],
            }
        else:
            spec["patch"] = {
                "cx": 0.38,
                "cy": -0.08,
                "rx": 0.52,
                "ry": 0.68,
                "fill": [32, 32, 36],
            }

    return spec
