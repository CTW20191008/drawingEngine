from .colors import INK


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def box_px(hotspot, size):
    return (
        hotspot["x"] / 100 * size,
        hotspot["y"] / 100 * size,
        hotspot["width"] / 100 * size,
        hotspot["height"] / 100 * size,
    )

def rounded_panel(draw, box, fill):
    x, y, w, h = box
    radius = min(w, h) * 0.08
    draw.rounded_rectangle(
        [x, y, x + w, y + h],
        radius=radius,
        fill=fill,
        outline=INK,
        width=max(4, int(min(w, h) * 0.012)),
    )

def sticker_circle(draw, cx, cy, radius, fill):
    edge = mix(fill, INK, 0.35)
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=fill, outline=edge, width=max(4, int(radius * 0.06)))
    highlight = mix(fill, (255, 255, 255), 0.55)
    draw.ellipse(
        [cx - radius * 0.72, cy - radius * 0.78, cx - radius * 0.18, cy - radius * 0.22],
        fill=highlight,
    )

def draw_shadow(draw, cx, cy, radius):
    draw.ellipse(
        [cx - radius * 0.72, cy + radius * 0.72, cx + radius * 0.72, cy + radius * 0.95],
        fill=(214, 196, 174),
    )

def center_of(box, scale=0.62):
    x, y, w, h = box
    radius = min(w, h) * scale / 2
    return x + w / 2, y + h / 2 + h * 0.02, radius

def draw_color(draw, box, fill):
    cx, cy, radius = center_of(box, 0.7)
    draw_shadow(draw, cx, cy, radius)
    sticker_circle(draw, cx, cy, radius, fill)
