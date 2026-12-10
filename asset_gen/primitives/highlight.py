from ..draw_common import mix
from .blob import blob


def highlight(draw, cell, center, radii, base_fill, amount=0.42):
    """Soft sticker highlight (no outline), mixed from ``base_fill`` toward white."""
    color = mix(base_fill, (255, 255, 255), amount)
    blob(draw, cell, center, radii, color, outline=False)
