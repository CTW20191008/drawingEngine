from dataclasses import dataclass, field
from ..style import tokens as T


def _default_tokens():
    return T


@dataclass
class Cell:
    x: float
    y: float
    w: float
    h: float
    tokens: object = field(default_factory=_default_tokens)

    @classmethod
    def from_box(cls, box, tokens=None):
        x, y, w, h = box
        if tokens is None:
            return cls(x, y, w, h)
        return cls(x, y, w, h, tokens)

    def content_bounds(self):
        inset = self.tokens.SAFE_INSET
        return (
            self.x + self.w * inset,
            self.y + self.h * inset,
            self.x + self.w * (1 - inset),
            self.y + self.h * (1 - inset),
        )

    def _content_frame(self):
        """Optical center and half-extent of the mapped content square.

        Design: visual center sits slightly ABOVE geometric center (smaller Pillow Y), leaving the bottom band for shadow. The half-extent is the
        largest square still inside the safe-inset bounds around that center,
        so normalized ``[-1, 1]`` does not spill past the inset.
        """
        minx, miny, maxx, maxy = self.content_bounds()
        cx = (minx + maxx) / 2
        cy = (miny + maxy) / 2 - self.h * self.tokens.OPTICAL_Y_BIAS  # design: bias content UP
        half = min(cx - minx, maxx - cx, cy - miny, maxy - cy)
        return cx, cy, half

    def map_point(self, nx, ny):
        cx, cy, half = self._content_frame()
        return cx + nx * half, cy + ny * half

    def map_radius(self, nr):
        _, _, half = self._content_frame()
        return nr * half

    def box_center(self, scale=0.62):
        """Normalized center and radius for min-side icon placement.

        Pixel drawers used the box midpoint, nudged down by 2% of height, and
        radius ``min(width, height) * scale / 2``. Returning those values in
        Cell space lets a recipe keep that placement on both square hotspots
        and non-square cover boxes.
        """
        radius_px = min(self.w, self.h) * scale / 2.0
        px = self.x + self.w / 2.0
        py = self.y + self.h / 2.0 + self.h * 0.02
        ocx, ocy, half = self._content_frame()
        return (px - ocx) / half, (py - ocy) / half, radius_px / half

    def norm_stroke(self, pixels):
        """Normalized width that maps back to an integer pixel stroke."""
        return float(pixels) / self.map_radius(1.0)

    def radius_stroke(self, radius_norm, ratio, minimum=4):
        """Normalized stroke for ``max(minimum, int(pixel_radius * ratio))``."""
        pixels = max(minimum, int(self.map_radius(radius_norm) * ratio))
        return self.norm_stroke(pixels)

    def thinner_stroke(self, width, pixels=1, minimum=2):
        """Normalized stroke ``pixels`` thinner than ``width``, floored at ``minimum``.

        Recovers the integer pixel width with the same ``round`` that primitives
        use, then applies ``max(minimum, stroke - pixels)``.
        """
        current = int(round(self.map_radius(width)))
        return self.norm_stroke(max(minimum, current - pixels))

    def stroke_width(self):
        return max(2, int(min(self.w, self.h) * self.tokens.STROKE_RATIO))

    def shadow_bbox(self, footprint_width=0.5, y=0.78):
        """Pixel bbox for ground shadow from normalized footprint width and y."""
        cx, cy = self.map_point(0, y)
        rw = self.map_radius(footprint_width) * self.tokens.SHADOW_WIDTH_FRAC
        rh = self.h * self.tokens.SHADOW_HEIGHT_FRAC
        return (cx - rw, cy, cx + rw, cy + rh)

    def panel_contains_bbox(self, bbox):
        left, top, right, bottom = bbox
        return (
            left >= self.x
            and top >= self.y
            and right <= self.x + self.w
            and bottom <= self.y + self.h
        )
