"""Rows of plump digits (fingers / toes) for body icons."""

from .capsule import capsule


def digit_row(draw, cell, specs, fill, outline=True, axis="y", angle=None):
    """Draw capsules from ``specs``: iterable of ``(center, length, thickness)``.

    ``center`` is normalized ``(x, y)``. Optional shared ``angle`` (degrees).
    """
    for center, length, thickness in specs:
        capsule(
            draw,
            cell,
            center,
            length,
            thickness,
            fill,
            outline=outline,
            axis=axis,
            angle=angle,
        )


def finger_fan(draw, cell, fill, outline=True):
    """Default four-finger fan above a palm."""
    digit_row(
        draw,
        cell,
        (
            ((-0.32, -0.42), 0.7, 0.26),
            ((-0.06, -0.52), 0.82, 0.28),
            ((0.2, -0.48), 0.76, 0.26),
            ((0.42, -0.32), 0.58, 0.24),
        ),
        fill,
        outline=outline,
        axis="y",
    )


def toe_tips(draw, cell, fill, outline=True):
    """Three short toe capsules at the front of a side-view foot."""
    digit_row(
        draw,
        cell,
        (
            ((0.55, 0.22), 0.3, 0.16),
            ((0.72, 0.2), 0.34, 0.17),
            ((0.88, 0.24), 0.28, 0.15),
        ),
        fill,
        outline=outline,
        axis="y",
    )
