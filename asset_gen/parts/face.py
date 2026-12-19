"""Child face used by action recipes."""

from ..draw_common import mix
from ..primitives import blob, poly

INK = (40, 36, 32)
SKIN = (240, 200, 168)
HAIR = (72, 48, 36)


def child_face(draw, cell, center, scale=1.0, sleep=False, sing=False):
    cx, cy = center
    blob(draw, cell, (cx, cy), 0.16 * scale, SKIN)
    blob(draw, cell, (cx, cy - 0.1 * scale), (0.15 * scale, 0.08 * scale), HAIR, outline=False)
    if sleep:
        poly(draw, cell, [(cx - 0.06 * scale, cy), (cx - 0.02 * scale, cy)], INK, closed=False, smooth=False)
        poly(draw, cell, [(cx + 0.02 * scale, cy), (cx + 0.06 * scale, cy)], INK, closed=False, smooth=False)
    else:
        blob(draw, cell, (cx - 0.05 * scale, cy - 0.01 * scale), 0.018 * scale, INK, outline=False)
        blob(draw, cell, (cx + 0.05 * scale, cy - 0.01 * scale), 0.018 * scale, INK, outline=False)
    if sing:
        blob(draw, cell, (cx, cy + 0.06 * scale), (0.03 * scale, 0.025 * scale), (196, 72, 72), outline=False)
    elif not sleep:
        poly(draw, cell, [(cx - 0.03 * scale, cy + 0.06 * scale), (cx + 0.03 * scale, cy + 0.06 * scale)], mix(SKIN, INK, 0.35), closed=False, smooth=False)
