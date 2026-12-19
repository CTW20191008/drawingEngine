"""Bottle body: rounded rectangle in normalized space."""

from ..colors import INK
from ..primitives import round_rect


def bottle_body(draw, cell, fill, center=(0.0, 0.16), size=(0.72, 1.16), radius=0.12):
    """Ink-outlined pump-bottle silhouette. Defaults match the shampoo body."""
    round_rect(draw, cell, center, size, radius, fill, outline=INK)
