def paint_park_backdrop(draw, size, sky, ground, path=None, horizon=0.30):
    margin = size * 0.022
    inner = margin + size * 0.012
    band = size * horizon
    draw.rectangle([inner, inner, size - inner, band], fill=sky)
    draw.rectangle([inner, band, size - inner, size - inner], fill=ground)
    if path is not None:
        color, box = path
        draw.ellipse(box, fill=color)
