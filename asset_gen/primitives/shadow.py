def ground_shadow(draw, cell, footprint_width=0.5, y=0.78):
    """Footprint oval under the subject. Bbox comes from ``Cell.shadow_bbox``."""
    bbox = cell.shadow_bbox(footprint_width=footprint_width, y=y)
    draw.ellipse(bbox, fill=cell.tokens.SHADOW_FILL)
