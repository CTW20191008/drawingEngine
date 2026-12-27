from functools import lru_cache

from PIL import Image, ImageDraw

from ..colors import PAPER
from .layout import SCENE_PLACEMENTS, placement_box
from .playground import (
    GRASS,
    HORIZON,
    PATH,
    SCENE_DRAWERS,
    SKY,
    paint_carousel_canopy,
    paint_playground_backdrop,
)

KID_IDS = {"item_kid", "item_kid_slide", "item_kid_swing", "item_kid_02"}
# Tight pad so a kneeling or seated Kid stays tappable without swallowing the ride.
KID_MARGIN = 0.25
SPLIT_RIDE_PRIMARY = {
    "item_slide": "item_slide_02",
    "item_roller_coaster": "item_roller_coaster_02",
}
SPLIT_RIDE_SECONDARY = {
    secondary: primary for primary, secondary in SPLIT_RIDE_PRIMARY.items()
}
# 750-pixel grass corner beside the oval. Ride boxes must leave this tap to Grass.
GRASS_CORNER_750 = (150, 390)
GRASS_REGION_BY_ID = {
    "item_grass": "far",
    "item_grass_left": "left",
    "item_grass_right": "right",
    "item_grass_bottom": "bottom",
    "item_grass_left_upper": "left_upper",
    "item_grass_left_upper_02": "left_upper_02",
    "item_grass_left_upper_03": "left_upper_03",
    "item_grass_right_upper": "right_upper",
    "item_grass_right_upper_02": "right_upper_02",
    "item_grass_right_upper_03": "right_upper_03",
    "item_grass_left_lower": "left_lower",
    "item_grass_left_lower_02": "left_lower_02",
    "item_grass_left_lower_03": "left_lower_03",
    "item_grass_right_lower": "right_lower",
    "item_grass_right_lower_02": "right_lower_02",
    "item_grass_right_lower_03": "right_lower_03",
    "item_grass_02": "far",
    "item_grass_02_left": "left",
    "item_grass_02_right": "right",
    "item_grass_02_bottom": "bottom",
    "item_grass_02_left_upper": "left_upper",
    "item_grass_02_left_upper_02": "left_upper_02",
    "item_grass_02_left_upper_03": "left_upper_03",
    "item_grass_02_right_upper": "right_upper",
    "item_grass_02_right_upper_02": "right_upper_02",
    "item_grass_02_right_upper_03": "right_upper_03",
    "item_grass_02_left_lower": "left_lower",
    "item_grass_02_left_lower_02": "left_lower_02",
    "item_grass_02_left_lower_03": "left_lower_03",
    "item_grass_02_right_lower": "right_lower",
    "item_grass_02_right_lower_02": "right_lower_02",
    "item_grass_02_right_lower_03": "right_lower_03",
}
SHOULDER_BANDS = {
    "left_upper": ("left", "upper", 0),
    "left_upper_02": ("left", "upper", 1),
    "left_upper_03": ("left", "upper", 2),
    "right_upper": ("right", "upper", 0),
    "right_upper_02": ("right", "upper", 1),
    "right_upper_03": ("right", "upper", 2),
    "left_lower": ("left", "lower", 0),
    "left_lower_02": ("left", "lower", 1),
    "left_lower_03": ("left", "lower", 2),
    "right_lower": ("right", "lower", 0),
    "right_lower_02": ("right", "lower", 1),
    "right_lower_03": ("right", "lower", 2),
}
BACKGROUND_IDS = set(GRASS_REGION_BY_ID) | {"item_sky", "item_sky_02"}


def paint_scene(draw, size, card_id):
    paint_playground_backdrop(draw, size)
    jobs = []
    for item_id, placement in SCENE_PLACEMENTS[card_id].items():
        if item_id in BACKGROUND_IDS:
            continue
        jobs.append(
            (
                placement["base"],
                lambda item_id=item_id, placement=placement: SCENE_DRAWERS[item_id](
                    draw, placement_box(placement, size)
                ),
            )
        )
    for _, paint in sorted(jobs, key=lambda job: job[0]):
        paint()
    if card_id == "card_scene_02":
        paint_carousel_canopy(
            draw, placement_box(SCENE_PLACEMENTS[card_id]["item_carousel"], size)
        )


def fit_hotspot(pixel_bounds, size, margin=1.5):
    left, top, right, bottom = pixel_bounds
    x = max(0.0, left / size * 100 - margin)
    y = max(0.0, top / size * 100 - margin)
    right_pct = min(100.0, right / size * 100 + margin)
    bottom_pct = min(100.0, bottom / size * 100 + margin)
    return {
        "shape": "rect",
        "x": round(x, 2),
        "y": round(y, 2),
        "width": round(right_pct - x, 2),
        "height": round(bottom_pct - y, 2),
    }


def _opaque_bounds(image):
    alpha = image.getchannel("A")
    return alpha.getbbox()


def _item_layer(card_id, item_id, size):
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    SCENE_DRAWERS[item_id](
        ImageDraw.Draw(layer),
        placement_box(SCENE_PLACEMENTS[card_id][item_id], size),
    )
    return layer


def _composed_visible_bounds(scene, layer):
    visible = Image.new("L", scene.size, 0)
    scene_px = scene.load()
    layer_px = layer.load()
    visible_px = visible.load()
    width, height = scene.size
    for y in range(height):
        for x in range(width):
            pixel = layer_px[x, y]
            if pixel[3] > 0 and scene_px[x, y] == pixel[:3]:
                visible_px[x, y] = 255
    return visible.getbbox()


def _composed_scene(card_id, size):
    scene = Image.new("RGB", (size, size), PAPER)
    paint_scene(ImageDraw.Draw(scene), size, card_id)
    return scene


def _color_bounds(scene, color):
    px = scene.load()
    width, height = scene.size
    hits = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if px[x, y] == color
    ]
    if not hits:
        return None
    xs = [x for x, _ in hits]
    ys = [y for _, y in hits]
    return (min(xs), min(ys), max(xs) + 1, max(ys) + 1)


def _largest_color_rect(scene, color):
    """Largest axis-aligned rectangle whose pixels all stay on one color."""
    px = scene.load()
    width, height = scene.size
    heights = [0] * width
    best_area = 0
    best = None
    for y in range(height):
        for x in range(width):
            heights[x] = heights[x] + 1 if px[x, y] == color else 0
        stack = []
        for i, value in enumerate(heights + [0]):
            start = i
            while stack and stack[-1][1] > value:
                idx, rect_h = stack.pop()
                area = rect_h * (i - idx)
                if area > best_area:
                    best_area = area
                    top = y - rect_h + 1
                    best = (idx, top, i, y + 1)
                start = idx
            stack.append((start, value))
    return best


def _lawn_backdrop(size):
    lawn = Image.new("RGB", (size, size), PAPER)
    paint_playground_backdrop(ImageDraw.Draw(lawn), size)
    return lawn


def _inset_bounds(bounds, inset=2):
    left, top, right, bottom = bounds
    if right - left > inset * 2 and bottom - top > inset * 2:
        return (left + inset, top + inset, right - inset, bottom - inset)
    return bounds


def _path_edges_by_row(lawn):
    px = lawn.load()
    width, height = lawn.size
    edges = {}
    for y in range(height):
        xs = [x for x in range(width) if px[x, y] == PATH]
        if xs:
            edges[y] = (min(xs), max(xs))
    return edges


def _split_three_bands(y0, y1, gap=1):
    usable = (y1 - y0) - 2 * gap
    if usable < 3:
        raise RuntimeError((y0, y1, usable))
    height = usable // 3
    bands = []
    y = y0
    for index in range(3):
        top = y
        bottom = y1 if index == 2 else y + height
        bands.append((top, bottom))
        y = bottom + gap
    return bands


def _shoulder_region_bounds(lawn, size, region):
    """Fit one of three grass bands beside the oval, off the path and outer boxes."""
    side, half, band = SHOULDER_BANDS[region]
    left = _grass_region_bounds(size, "left")
    right = _grass_region_bounds(size, "right")
    if left is None or right is None:
        return None
    edges = _path_edges_by_row(lawn)
    # Three pixels keep the inclusive percent box off the tan oval after rounding.
    path_gap = 3
    box_gap = 1
    min_width = max(1, int(round(0.04 * size)))
    left_x0 = left[2] + box_gap
    right_x1 = right[0] - box_gap
    side_top, side_bottom = left[1], left[3]

    def row_width(y):
        if y not in edges:
            return right_x1 - left_x0
        path_left, path_right = edges[y]
        if side == "left":
            return (path_left - path_gap) - left_x0
        return right_x1 - (path_right + path_gap + 1)

    if half == "upper":
        y0 = side_top
        y1 = side_top
        for y in range(side_top, side_bottom):
            if row_width(y) >= min_width:
                y1 = y + 1
            else:
                break
    else:
        y1 = side_bottom
        y0 = side_bottom
        for y in range(side_bottom - 1, side_top - 1, -1):
            if row_width(y) >= min_width:
                y0 = y
            else:
                break
    bands = _split_three_bands(y0, y1, gap=box_gap)
    top, bottom = bands[band]
    path_rows = [edges[y] for y in range(top, bottom) if y in edges]
    if not path_rows:
        raise RuntimeError(region)
    if side == "left":
        path_left = min(edge[0] for edge in path_rows)
        return (left_x0, top, path_left - path_gap, bottom)
    path_right = max(edge[1] for edge in path_rows)
    return (path_right + path_gap + 1, top, right_x1, bottom)


def _grass_region_bounds(size, region):
    """Fit one grass-only lawn rect. The tan path stays outside every Grass box."""
    lawn = _lawn_backdrop(size)
    far = _largest_color_rect(lawn, GRASS)
    path = _color_bounds(lawn, PATH)
    grass = _color_bounds(lawn, GRASS)
    if far is None or path is None or grass is None:
        return None
    far = _inset_bounds(far)
    grass = _inset_bounds(grass)
    if region == "far":
        return far
    path_left, path_top, path_right, path_bottom = path
    grass_left, grass_top, grass_right, grass_bottom = grass
    far_bottom = far[3]
    # Keep a two-pixel gap from the path so percent rounding cannot land on tan.
    gap = 2
    # Start below the far band so percent rounding cannot overlap that box.
    side_top = far_bottom + 1
    if region == "left":
        return (grass_left, side_top, path_left - gap, path_bottom)
    if region == "right":
        return (path_right + gap, side_top, grass_right, path_bottom)
    if region == "bottom":
        return (grass_left, path_bottom + gap, grass_right, grass_bottom)
    if region in SHOULDER_BANDS:
        return _shoulder_region_bounds(lawn, size, region)
    raise RuntimeError(region)


def _background_bounds(scene, item_id):
    """Fit grass or sky from the park lawn, keeping one WeChat rect."""
    if "sky" in item_id:
        # Clouds are not sky-colored, so the remaining sky pixels still span the band.
        bounds = _color_bounds(scene, SKY)
        if bounds is None:
            return None
        left, top, right, bottom = bounds
        # First grass row sits on the horizon. Keep the sky box above that row.
        horizon_y = int(round(scene.size[1] * HORIZON))
        return (left, top, right, min(bottom, horizon_y))
    # Objects sit on the lawn, so measure the backdrop grass in four regions.
    return _grass_region_bounds(scene.size[0], GRASS_REGION_BY_ID[item_id])


def _opaque_pixels(layer):
    px = layer.load()
    width, height = layer.size
    return [
        (x, y)
        for y in range(height)
        for x in range(width)
        if px[x, y][3] > 0
    ]


def _pixel_bounds(pixels):
    xs = [x for x, _ in pixels]
    ys = [y for _, y in pixels]
    return (min(xs), min(ys), max(xs) + 1, max(ys) + 1)


def _box_contains_pixel(box, x, y, size):
    left = box["x"] / 100 * size
    top = box["y"] / 100 * size
    right = (box["x"] + box["width"]) / 100 * size
    bottom = (box["y"] + box["height"]) / 100 * size
    return left <= x <= right and top <= y <= bottom


def _boxes_overlap(left, right):
    return (
        left["x"] < right["x"] + right["width"]
        and left["x"] + left["width"] > right["x"]
        and left["y"] < right["y"] + right["height"]
        and left["y"] + left["height"] > right["y"]
    )


def _covers_pixels(box, pixels, size):
    return all(_box_contains_pixel(box, x, y, size) for x, y in pixels)


def _grass_corner(size):
    scale = size / 750
    return (int(round(GRASS_CORNER_750[0] * scale)), int(round(GRASS_CORNER_750[1] * scale)))


def _nudge_box(box, size, pixels, corner):
    """Keep a stored rect covering its pixels, off the grass corner, inside the image."""
    nudged = dict(box)
    for _ in range(40):
        missed = [
            (x, y)
            for x, y in pixels
            if not _box_contains_pixel(nudged, x, y, size)
        ]
        if missed:
            left = min(x for x, _ in missed)
            top = min(y for _, y in missed)
            right = max(x for x, _ in missed)
            bottom = max(y for _, y in missed)
            if nudged["x"] / 100 * size > left:
                nudged["x"] = round(max(0.0, nudged["x"] - 0.01), 2)
                nudged["width"] = round(nudged["width"] + 0.01, 2)
            elif (nudged["x"] + nudged["width"]) / 100 * size < right:
                nudged["width"] = round(nudged["width"] + 0.01, 2)
            elif nudged["y"] / 100 * size > top:
                nudged["y"] = round(max(0.0, nudged["y"] - 0.01), 2)
                nudged["height"] = round(nudged["height"] + 0.01, 2)
            elif (nudged["y"] + nudged["height"]) / 100 * size < bottom:
                nudged["height"] = round(nudged["height"] + 0.01, 2)
            else:
                break
            continue
        if _box_contains_pixel(nudged, corner[0], corner[1], size):
            box_left = nudged["x"] / 100 * size
            box_top = nudged["y"] / 100 * size
            box_right = (nudged["x"] + nudged["width"]) / 100 * size
            box_bottom = (nudged["y"] + nudged["height"]) / 100 * size
            max_x = max(x for x, _ in pixels)
            max_y = max(y for _, y in pixels)
            min_x = min(x for x, _ in pixels)
            min_y = min(y for _, y in pixels)
            if max_y < corner[1] and box_bottom >= corner[1]:
                nudged["height"] = round(nudged["height"] - 0.01, 2)
            elif min_x > corner[0] and box_left <= corner[0]:
                nudged["x"] = round(nudged["x"] + 0.01, 2)
                nudged["width"] = round(nudged["width"] - 0.01, 2)
            elif max_x < corner[0] and box_right >= corner[0]:
                nudged["width"] = round(nudged["width"] - 0.01, 2)
            elif min_y > corner[1] and box_top <= corner[1]:
                nudged["y"] = round(nudged["y"] + 0.01, 2)
                nudged["height"] = round(nudged["height"] - 0.01, 2)
            else:
                return None
            continue
        if nudged["width"] <= 0 or nudged["height"] <= 0:
            return None
        if nudged["x"] < 0 or nudged["y"] < 0:
            return None
        if nudged["x"] + nudged["width"] > 100 or nudged["y"] + nudged["height"] > 100:
            return None
        return nudged
    return None


def _separate_split_boxes(box_a, box_b, pix_a, pix_b, size, corner):
    if not _boxes_overlap(box_a, box_b):
        return box_a, box_b
    cuts = []
    if max(y for _, y in pix_a) < min(y for _, y in pix_b):
        cuts.append(("y", max(y for _, y in pix_a), min(y for _, y in pix_b), True))
    if max(y for _, y in pix_b) < min(y for _, y in pix_a):
        cuts.append(("y", max(y for _, y in pix_b), min(y for _, y in pix_a), False))
    if max(x for x, _ in pix_a) < min(x for x, _ in pix_b):
        cuts.append(("x", max(x for x, _ in pix_a), min(x for x, _ in pix_b), True))
    if max(x for x, _ in pix_b) < min(x for x, _ in pix_a):
        cuts.append(("x", max(x for x, _ in pix_b), min(x for x, _ in pix_a), False))
    for axis, first_edge, second_edge, a_is_first in cuts:
        cut = (first_edge + second_edge) / 2
        if axis == "y":
            if a_is_first:
                next_a = dict(box_a)
                next_a["height"] = round(cut / size * 100 - next_a["y"], 2)
                next_b = dict(box_b)
                next_b["height"] = round(next_b["y"] + next_b["height"] - cut / size * 100, 2)
                next_b["y"] = round(cut / size * 100, 2)
            else:
                next_b = dict(box_b)
                next_b["height"] = round(cut / size * 100 - next_b["y"], 2)
                next_a = dict(box_a)
                next_a["height"] = round(next_a["y"] + next_a["height"] - cut / size * 100, 2)
                next_a["y"] = round(cut / size * 100, 2)
        else:
            if a_is_first:
                next_a = dict(box_a)
                next_a["width"] = round(cut / size * 100 - next_a["x"], 2)
                next_b = dict(box_b)
                next_b["width"] = round(next_b["x"] + next_b["width"] - cut / size * 100, 2)
                next_b["x"] = round(cut / size * 100, 2)
            else:
                next_b = dict(box_b)
                next_b["width"] = round(cut / size * 100 - next_b["x"], 2)
                next_a = dict(box_a)
                next_a["width"] = round(next_a["x"] + next_a["width"] - cut / size * 100, 2)
                next_a["x"] = round(cut / size * 100, 2)
        next_a = _nudge_box(next_a, size, pix_a, corner)
        next_b = _nudge_box(next_b, size, pix_b, corner)
        if next_a is None or next_b is None:
            continue
        if _boxes_overlap(next_a, next_b):
            continue
        return next_a, next_b
    return None


def _split_candidate(pixels, size, margin, axis, split, corner):
    if axis == "y":
        first = [pixel for pixel in pixels if pixel[1] < split]
        second = [pixel for pixel in pixels if pixel[1] >= split]
    else:
        first = [pixel for pixel in pixels if pixel[0] < split]
        second = [pixel for pixel in pixels if pixel[0] >= split]
    if len(first) < 80 or len(second) < 80:
        return None
    box_a = fit_hotspot(_pixel_bounds(first), size, margin=margin)
    box_b = fit_hotspot(_pixel_bounds(second), size, margin=margin)
    box_a = _nudge_box(box_a, size, first, corner)
    box_b = _nudge_box(box_b, size, second, corner)
    if box_a is None or box_b is None:
        return None
    separated = _separate_split_boxes(box_a, box_b, first, second, size, corner)
    if separated is None:
        return None
    box_a, box_b = separated
    if _boxes_overlap(box_a, box_b):
        return None
    if _box_contains_pixel(box_a, corner[0], corner[1], size):
        return None
    if _box_contains_pixel(box_b, corner[0], corner[1], size):
        return None
    if not _covers_pixels(box_a, first, size) or not _covers_pixels(box_b, second, size):
        return None
    if not all(
        _box_contains_pixel(box_a, x, y, size) or _box_contains_pixel(box_b, x, y, size)
        for x, y in pixels
    ):
        return None
    return box_a, box_b, min(len(first), len(second))


def _split_ride_hotspots(layer, size, margin):
    """Fit two non-overlapping ride boxes that leave the oval grass corner tappable."""
    pixels = _opaque_pixels(layer)
    if not pixels:
        raise RuntimeError("ride painted no pixels")
    corner = _grass_corner(size)
    xs = sorted(x for x, _ in pixels)
    ys = sorted(y for _, y in pixels)
    splits = {"x": set(), "y": set()}
    for axis, values in (("x", xs), ("y", ys)):
        for frac in (0.30, 0.40, 0.50, 0.60, 0.70):
            splits[axis].add(values[int((len(values) - 1) * frac)])
        mid = values[len(values) // 2]
        for delta in range(-12, 13):
            splits[axis].add(mid + delta)
    best = None
    for axis in ("x", "y"):
        for split in sorted(splits[axis]):
            candidate = _split_candidate(pixels, size, margin, axis, split, corner)
            if candidate is None:
                continue
            if best is None or candidate[2] > best[2]:
                best = candidate
    if best is None:
        # Fall back to a full search if the sampled cuts cannot leave the corner.
        xs_all = [x for x, _ in pixels]
        ys_all = [y for _, y in pixels]
        for axis, start, stop in (
            ("y", min(ys_all) + 1, max(ys_all)),
            ("x", min(xs_all) + 1, max(xs_all)),
        ):
            for split in range(start, stop):
                candidate = _split_candidate(pixels, size, margin, axis, split, corner)
                if candidate is None:
                    continue
                if best is None or candidate[2] > best[2]:
                    best = candidate
    if best is None:
        raise RuntimeError("could not split ride hotspots")
    first, second = best[0], best[1]
    # Keep the upper or left box on the primary id.
    first_key = (first["y"], first["x"])
    second_key = (second["y"], second["x"])
    if second_key < first_key:
        return second, first
    return first, second


@lru_cache(maxsize=8)
def _measure_scene_hotspots_cached(card_id, size=750):
    boxes = {}
    scene = None
    split_boxes = {}
    for item_id, placement in SCENE_PLACEMENTS[card_id].items():
        if item_id in BACKGROUND_IDS:
            if scene is None:
                scene = _composed_scene(card_id, size)
            bounds = _background_bounds(scene, item_id)
            margin = 0.0
        elif item_id in SPLIT_RIDE_PRIMARY or item_id in SPLIT_RIDE_SECONDARY:
            primary = item_id if item_id in SPLIT_RIDE_PRIMARY else SPLIT_RIDE_SECONDARY[item_id]
            if primary not in split_boxes:
                layer = _item_layer(card_id, primary, size)
                margin = 1.0 if primary == "item_slide" else 1.5
                split_boxes[primary] = _split_ride_hotspots(layer, size, margin)
            boxes[item_id] = dict(
                split_boxes[primary][0 if item_id == primary else 1]
            )
            continue
        else:
            layer = _item_layer(card_id, item_id, size)
            if item_id in KID_IDS:
                if scene is None:
                    scene = _composed_scene(card_id, size)
                bounds = _composed_visible_bounds(scene, layer)
                margin = KID_MARGIN
            else:
                bounds = _opaque_bounds(layer)
                margin = 1.0 if item_id == "item_slide" else 1.5
        if bounds is None:
            raise RuntimeError(f"{item_id} painted no pixels")
        box = fit_hotspot(bounds, size, margin=margin)
        if "sky" in item_id and box["y"] + box["height"] >= HORIZON * 100:
            # Inclusive taps on HORIZON would otherwise land on the first grass row.
            box["height"] = round(HORIZON * 100 - 0.01 - box["y"], 2)
        boxes[item_id] = box
    return boxes


def measure_scene_hotspots(card_id, size=750):
    return {
        item_id: dict(box)
        for item_id, box in _measure_scene_hotspots_cached(card_id, size).items()
    }
