from .poly import poly


def rect(draw, cell, left, top, right, bottom, fill, outline=True, width=None):
    """Hard-cornered box in normalized space.

    ``width`` is an optional normalized stroke; ``None`` keeps the token width.
    """
    poly(
        draw,
        cell,
        [(left, top), (right, top), (right, bottom), (left, bottom)],
        fill,
        smooth=False,
        outline=outline,
        width=width,
    )
