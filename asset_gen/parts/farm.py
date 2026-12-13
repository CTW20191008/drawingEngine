"""Farm-animal part kit: thick legs that read as attached to the body."""

from ..draw_common import mix
from ..primitives import blob, capsule, capsule_between


def hoof_pad(draw, cell, center, fill, width=0.11, height=0.055):
    hoof = mix(fill, cell.tokens.INK, 0.5)
    blob(draw, cell, center, (width, height), hoof, outline=False)


def leg_column(
    draw,
    cell,
    *,
    hip,
    foot_y,
    thickness,
    fill,
    with_hoof=True,
    hip_blob=True,
):
    """One vertical leg: hip join blob + thick capsule + optional hoof.

    ``hip`` is (x, y) at the belly; the capsule extends down to ``foot_y``.
    """
    hx, hy = hip
    length = abs(foot_y - hy)
    mid_y = hy + length * 0.5
    if hip_blob:
        blob(draw, cell, (hx, hy), (thickness * 0.72, thickness * 0.55), fill, outline=False)
    capsule(draw, cell, (hx, mid_y), length, thickness, fill, axis="y")
    if with_hoof:
        hoof_pad(draw, cell, (hx, foot_y + 0.02), fill, width=thickness * 0.85)


def quad_stance(
    draw,
    cell,
    xs,
    *,
    hip_y,
    foot_y,
    thickness,
    fill,
):
    """Four (or N) column legs under a side-view body."""
    for x in xs:
        leg_column(
            draw,
            cell,
            hip=(x, hip_y),
            foot_y=foot_y,
            thickness=thickness,
            fill=fill,
        )


def stub_feet(draw, cell, xs, *, y, fill, length=0.2, thickness=0.1):
    """Short bird/duck feet: upright stub + small horizontal pad."""
    for x in xs:
        capsule(draw, cell, (x, y), length, thickness, fill, axis="y")
        capsule(draw, cell, (x + thickness * 0.35, y + length * 0.35), thickness * 1.6, thickness * 0.55, fill, axis="x")
