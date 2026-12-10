def checker_band(draw, cell, origin, size, cols, rows, fill_a, fill_b):
    """Checker rectangle for stripes such as a taxi band.

    ``origin`` is the top-left corner in normalized coords (Pillow +Y down).
    ``size`` is ``(width, height)`` in the same units. Cell ``(0, 0)`` uses
    ``fill_a``; neighbors alternate with ``fill_b``.
    """
    if cols < 1 or rows < 1:
        raise ValueError("cols and rows must be >= 1")
    width, height = size
    x0, y0 = cell.map_point(origin[0], origin[1])
    x1, y1 = cell.map_point(origin[0] + width, origin[1] + height)
    left, right = (x0, x1) if x0 <= x1 else (x1, x0)
    top, bottom = (y0, y1) if y0 <= y1 else (y1, y0)
    cell_w = (right - left) / cols
    cell_h = (bottom - top) / rows
    for row in range(rows):
        for col in range(cols):
            fill = fill_a if (row + col) % 2 == 0 else fill_b
            draw.rectangle(
                (
                    left + col * cell_w,
                    top + row * cell_h,
                    left + (col + 1) * cell_w,
                    top + (row + 1) * cell_h,
                ),
                fill=fill,
            )
