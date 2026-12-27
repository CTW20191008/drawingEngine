from PIL import Image, ImageChops, ImageDraw, ImageFilter

from ..geom.cell import Cell
from ..primitives import blob, poly
from ..primitives.capsule import capsule_between as _capsule_between
from .camera import CAMERA, project_ground

INK = (28, 22, 18)
SKY = (126, 196, 232)
GRASS = (118, 176, 92)
SAND = (232, 206, 142)
SAND_RIM = (196, 158, 92)
WOOD = (168, 112, 64)
WOOD_DARK = (132, 84, 46)
METAL = (88, 108, 128)
RED = (212, 72, 64)
RED_DARK = (168, 52, 48)
BLUE = (64, 124, 196)
YELLOW = (236, 188, 64)
SKIN = (240, 200, 168)
SHIRT_KID = (220, 84, 72)
SHIRT_PARENT = (64, 124, 168)
SHIRT_KEEPER = (72, 148, 96)
WHITE = (255, 255, 255)
HAIR = (72, 48, 36)
PANTS = (56, 64, 80)
TREE_LEAF = (56, 140, 72)
TREE_LEAF_DARK = (40, 112, 58)
HORIZON = 0.30
PATH = (214, 168, 122)
# Darker than grass and path so the oval reads as contact, not a floating sticker.
CONTACT_SHADOW = (78, 108, 62)
TREE_PLACEMENTS = (
    (0.08, 0.42, 1.10),
    (0.92, 0.40, 1.05),
)


def capsule_between(draw, cell, p0, p1, thickness, fill, outline=True):
    """Scene capsules use outward caps so diagonal limbs do not pinch."""
    _capsule_between(draw, cell, p0, p1, thickness, fill, outline=outline, outward=True)


def scene_contact_shadow(draw, cell, footprint_width, feet_y, feet_x=0.0, tight=False):
    """Oval centered on the recipe feet so objects sit on grass or path."""
    cx, cy = cell.map_point(feet_x, feet_y)
    width_frac = 0.46 if tight else cell.tokens.SHADOW_WIDTH_FRAC
    height_frac = 0.040 if tight else cell.tokens.SHADOW_HEIGHT_FRAC
    rw = cell.map_radius(footprint_width) * width_frac
    rh = cell.h * height_frac
    draw.ellipse((cx - rw, cy - rh / 2, cx + rw, cy + rh / 2), fill=CONTACT_SHADOW)


def _inner_frame(size):
    margin = size * 0.022
    return margin + size * 0.012


def paint_playground_backdrop(draw, size):
    inner = _inner_frame(size)
    horizon = size * HORIZON
    draw.rectangle([inner, inner, size - inner, horizon], fill=SKY)
    draw.rectangle([inner, horizon, size - inner, size - inner], fill=GRASS)
    draw.ellipse([size * 0.12, size * 0.46, size * 0.88, size * 0.92], fill=PATH)


def paint_playground_trees(draw, size):
    inner = _inner_frame(size)
    for cx, cy, scale in TREE_PLACEMENTS:
        _paint_tree(draw, size, cx, cy, scale, inner)


def _camera_near(y):
    return 0.34 + 0.66 * y


def _tree_geometry(size, cx, cy, scale, inner):
    # Keep trees on the yard rim; the camera still sets depth and size.
    scale = scale * _camera_near(cy)
    x = size * cx
    _, y = project_ground(cx, cy, size)
    trunk_w = size * 0.012 * scale
    trunk_h = size * 0.055 * scale
    canopy_r = size * 0.038 * scale
    stroke = max(2, int(size * 0.003))
    left = max(inner + 2, x - trunk_w)
    right = min(size - inner - 2, x + trunk_w)
    # Flattened top plane plus a visible wall, seen from the elevated 3/4 camera.
    canopy_top = y - trunk_h - canopy_r * 1.48
    canopy_bottom = canopy_top + canopy_r * 2.28
    canopy_left = x - canopy_r * 1.34
    canopy_right = x + canopy_r * 1.40
    # Raise the trunk into the canopy so the two shapes overlap with no grass gap.
    overlap = max(stroke + 2, canopy_r * 0.32)
    top = canopy_bottom - overlap
    bottom = min(size - inner - 2, y + trunk_h)
    return {
        "x": x,
        "canopy_r": canopy_r,
        "canopy_top": canopy_top,
        "stroke": stroke,
        "trunk": (left, top, right, bottom),
        "canopy": (canopy_left, canopy_top, canopy_right, canopy_bottom),
    }


def _paint_tree(draw, size, cx, cy, scale, inner):
    geom = _tree_geometry(size, cx, cy, scale, inner)
    x = geom["x"]
    canopy_r = geom["canopy_r"]
    canopy_top = geom["canopy_top"]
    stroke = geom["stroke"]
    trunk_left, trunk_top, trunk_right, trunk_bottom = geom["trunk"]
    trunk_w = trunk_right - trunk_left
    side_w = max(3.0, trunk_w * 0.55)

    # Contact shadow sits on the ground under the trunk.
    shadow_rx = canopy_r * 0.72
    shadow_ry = max(3.0, canopy_r * 0.22)
    draw.ellipse(
        [
            x - shadow_rx,
            trunk_bottom - shadow_ry * 0.35,
            x + shadow_rx * 1.15,
            trunk_bottom + shadow_ry * 1.15,
        ],
        fill=CONTACT_SHADOW,
    )

    # Trunk from the elevated 3/4 camera: front face plus a visible right side.
    draw.polygon(
        [
            (trunk_right - 1, trunk_top),
            (trunk_right + side_w, trunk_top + side_w * 0.35),
            (trunk_right + side_w, trunk_bottom - side_w * 0.15),
            (trunk_right - 1, trunk_bottom),
        ],
        fill=WOOD_DARK,
        outline=INK,
    )
    draw.rectangle(list(geom["trunk"]), fill=WOOD, outline=INK, width=stroke)

    canopy_left, _, canopy_right, canopy_bottom = geom["canopy"]
    image = getattr(draw, "_image", None)
    if image is None:
        raise RuntimeError("tree canopy needs the destination image")

    # One canopy volume from the elevated 3/4 camera: organic top mass, not clover lobes.
    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    for box in (
        [canopy_left + canopy_r * 0.02, canopy_top + canopy_r * 0.42, canopy_right, canopy_bottom],
        [canopy_left, canopy_top + canopy_r * 0.16, x + canopy_r * 0.70, canopy_top + canopy_r * 1.38],
        [x - canopy_r * 0.52, canopy_top + canopy_r * 0.04, canopy_right - canopy_r * 0.02, canopy_top + canopy_r * 1.30],
        [canopy_left + canopy_r * 0.10, canopy_top, canopy_right - canopy_r * 0.12, canopy_top + canopy_r * 1.16],
    ):
        mask_draw.ellipse(box, fill=255)
    outline = mask.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    image.paste(Image.new("RGB", image.size, INK), mask=outline)

    fill = Image.new("RGB", image.size, TREE_LEAF_DARK)
    fill_draw = ImageDraw.Draw(fill)
    # Lit top plane sits on the darker front/side wall, like the carousel roof.
    fill_draw.ellipse(
        [
            canopy_left + canopy_r * 0.10,
            canopy_top - canopy_r * 0.02,
            canopy_right - canopy_r * 0.16,
            canopy_top + canopy_r * 1.08,
        ],
        fill=TREE_LEAF,
    )
    fill_draw.ellipse(
        [
            x + canopy_r * 0.22,
            canopy_top + canopy_r * 0.92,
            canopy_right + 2,
            canopy_bottom + 2,
        ],
        fill=TREE_LEAF_DARK,
    )
    image.paste(fill, mask=mask)

    # Keep the trunk rooted, then let the canopy overlap it with no grass gap.
    draw.polygon(
        [
            (trunk_right - 1, trunk_top),
            (trunk_right + side_w, trunk_top + side_w * 0.35),
            (trunk_right + side_w, trunk_bottom - side_w * 0.15),
            (trunk_right - 1, trunk_bottom),
        ],
        fill=WOOD_DARK,
        outline=INK,
    )
    draw.rectangle(list(geom["trunk"]), fill=WOOD, outline=INK, width=stroke)
    lip = Image.new("L", image.size, 0)
    ImageDraw.Draw(lip).rectangle([0, 0, size, trunk_top + canopy_r * 0.30], fill=255)
    image.paste(fill, mask=ImageChops.multiply(mask, lip))
    image.paste(Image.new("RGB", image.size, INK), mask=ImageChops.subtract(outline, mask))


def _destination_image(draw):
    image = getattr(draw, "_image", None)
    if image is None:
        raise RuntimeError("scene sticker needs the destination image")
    return image


def _sticker_layer(image, color):
    if image.mode == "RGBA":
        rgb = color[:3]
        return Image.new("RGBA", image.size, rgb + (255,))
    return Image.new("RGB", image.size, color[:3])


def _paste_mask(image, color, mask):
    image.paste(_sticker_layer(image, color), mask=mask)


def _union_mask(size, ellipses):
    mask = Image.new("L", size, 0)
    mask_draw = ImageDraw.Draw(mask)
    for box in ellipses:
        mask_draw.ellipse(box, fill=255)
    return mask


def _cam_ellipse(cell, x, z, h, rx, ry):
    cx, cy = cell.map_point(*_cam(x, z, h))
    return [cx - cell.map_radius(rx), cy - cell.map_radius(ry), cx + cell.map_radius(rx), cy + cell.map_radius(ry)]


def recipe_scene_tree(draw, box):
    """Park tree from the shared elevated 3/4 camera: trunk, side, leafy crown."""
    cell = Cell.from_box(box)
    image = _destination_image(draw)
    stroke = max(2, int(min(cell.w, cell.h) * 0.018))

    feet = _cam(0.00, 0.58, 0.00)
    scene_contact_shadow(draw, cell, footprint_width=0.78, feet_y=feet[1], feet_x=feet[0])

    def p(x, z, h):
        return cell.map_point(*_cam(x, z, h))

    def paint_trunk():
        trunk_front = [
            p(-0.12, 0.50, 0.46),
            p(0.08, 0.50, 0.46),
            p(0.12, 0.62, 0.00),
            p(-0.15, 0.62, 0.00),
        ]
        # Visible 3/4 side: extrude the front-right edge toward the camera-right.
        side_dx = max(4.0, cell.w * 0.035)
        side_dy = -max(2.0, cell.h * 0.012)
        trunk_side = [
            trunk_front[1],
            (trunk_front[1][0] + side_dx, trunk_front[1][1] + side_dy),
            (trunk_front[2][0] + side_dx, trunk_front[2][1] + side_dy),
            trunk_front[2],
        ]
        draw.polygon(trunk_side, fill=WOOD_DARK, outline=INK)
        draw.polygon(trunk_front, fill=WOOD, outline=INK)
        return trunk_front + trunk_side

    paint_trunk()

    # Overlapping leaf masses, wider than the trunk, with a lit top over a darker wall.
    masses = (
        _cam_ellipse(cell, -0.34, 0.44, 0.54, 0.26, 0.17),
        _cam_ellipse(cell, 0.36, 0.50, 0.56, 0.28, 0.18),
        _cam_ellipse(cell, -0.06, 0.38, 0.74, 0.30, 0.18),
        _cam_ellipse(cell, 0.10, 0.46, 0.70, 0.28, 0.16),
        _cam_ellipse(cell, -0.18, 0.62, 0.46, 0.28, 0.15),
        _cam_ellipse(cell, 0.20, 0.64, 0.48, 0.26, 0.15),
        _cam_ellipse(cell, 0.02, 0.54, 0.58, 0.32, 0.16),
    )
    mask = _union_mask(image.size, masses)
    outline = mask.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    _paste_mask(image, INK, outline)

    fill = _sticker_layer(image, TREE_LEAF_DARK)
    fill_draw = ImageDraw.Draw(fill)
    fill_draw.ellipse(_cam_ellipse(cell, -0.08, 0.42, 0.76, 0.28, 0.16), fill=TREE_LEAF)
    fill_draw.ellipse(_cam_ellipse(cell, 0.12, 0.44, 0.72, 0.24, 0.14), fill=TREE_LEAF)
    fill_draw.ellipse(_cam_ellipse(cell, 0.22, 0.64, 0.48, 0.22, 0.12), fill=TREE_LEAF_DARK)
    fill_draw.ellipse(_cam_ellipse(cell, -0.16, 0.64, 0.46, 0.20, 0.11), fill=TREE_LEAF_DARK)
    image.paste(fill, mask=mask)

    # Crown overlaps the trunk; redraw wood after the leaf lip so the side stays visible.
    trunk_pts = paint_trunk()
    lip = Image.new("L", image.size, 0)
    trunk_top = min(pt[1] for pt in trunk_pts)
    ImageDraw.Draw(lip).rectangle([0, 0, image.size[0], trunk_top + cell.map_radius(0.12)], fill=255)
    image.paste(fill, mask=ImageChops.multiply(mask, lip))
    _paste_mask(image, INK, ImageChops.subtract(outline, mask))
    paint_trunk()


def recipe_scene_cloud(draw, box):
    """Two or three overlapping white blobs with one sticker outline."""
    cell = Cell.from_box(box)
    image = _destination_image(draw)
    stroke = max(2, int(min(cell.w, cell.h) * 0.018))
    blobs = (
        _cam_ellipse(cell, -0.22, 0.48, 0.10, 0.28, 0.16),
        _cam_ellipse(cell, 0.24, 0.52, 0.08, 0.30, 0.15),
        _cam_ellipse(cell, 0.02, 0.46, 0.20, 0.26, 0.16),
    )
    mask = _union_mask(image.size, blobs)
    outline = mask.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    _paste_mask(image, INK, outline)
    _paste_mask(image, WHITE, mask)


def recipe_scene_grass(draw, box):
    """Grass stays in the backdrop; the drawer exists so generation can find the id."""
    return


def recipe_scene_sky(draw, box):
    """Sky stays in the backdrop; the drawer exists so generation can find the id."""
    return


def recipe_scene_ride_tap(draw, box):
    """Second tap id for a ride that is already drawn once."""
    return


def _cam(x, z, h=0.0):
    """Local elevated 3/4 camera. x left-right, z far-to-near, h up from the ground."""
    if CAMERA != "elevated_three_quarter":
        raise RuntimeError(CAMERA)
    sx = x + (z - 0.50) * 0.82
    sy = 0.60 + (z - 0.50) * 0.46 - h * 1.02
    return (sx, sy)


def _quad(draw, cell, points, fill, outline=True):
    poly(draw, cell, points, fill, outline=outline, smooth=False)


def recipe_slide(draw, box):
    cell = Cell.from_box(box)
    scene_contact_shadow(draw, cell, footprint_width=0.46, feet_y=0.50, feet_x=-0.52, tight=True)
    scene_contact_shadow(draw, cell, footprint_width=0.40, feet_y=0.80, feet_x=0.02, tight=True)

    left_x, right_x = -0.72, -0.30
    far_z, near_z = 0.10, 0.48
    deck_h, deck_bot = 0.56, 0.46

    # Far posts and rungs form the back of the ladder bay.
    for x in (left_x, right_x):
        capsule_between(draw, cell, _cam(x, far_z, 0.0), _cam(x, far_z, deck_h), 0.044, METAL)
    for h in (0.16, 0.30, 0.44):
        capsule_between(draw, cell, _cam(left_x, far_z, h), _cam(right_x, far_z, h), 0.028, YELLOW)
    for x in (left_x, right_x):
        capsule_between(draw, cell, _cam(x, far_z, 0.50), _cam(x, near_z, 0.50), 0.030, METAL)
        capsule_between(draw, cell, _cam(x, far_z, 0.08), _cam(x, near_z, 0.08), 0.026, METAL)

    # Platform faces share one plane each: top, near, then right.
    _quad(
        draw,
        cell,
        [
            _cam(left_x, far_z, deck_h),
            _cam(right_x, far_z, deck_h),
            _cam(right_x, near_z, deck_h),
            _cam(left_x, near_z, deck_h),
        ],
        YELLOW,
    )
    _quad(
        draw,
        cell,
        [
            _cam(left_x, near_z, deck_h),
            _cam(right_x, near_z, deck_h),
            _cam(right_x, near_z, deck_bot),
            _cam(left_x, near_z, deck_bot),
        ],
        WOOD,
    )
    _quad(
        draw,
        cell,
        [
            _cam(right_x, far_z, deck_h),
            _cam(right_x, near_z, deck_h),
            _cam(right_x, near_z, deck_bot),
            _cam(right_x, far_z, deck_bot),
        ],
        WOOD_DARK,
    )

    # Near ladder posts close the bay in front of the platform.
    for x in (left_x, right_x):
        capsule_between(draw, cell, _cam(x, near_z, 0.0), _cam(x, near_z, deck_h), 0.048, METAL)
    for h in (0.16, 0.30, 0.44):
        capsule_between(draw, cell, _cam(left_x, near_z, h), _cam(right_x, near_z, h), 0.032, YELLOW)
    capsule_between(draw, cell, _cam(left_x, near_z, deck_h), _cam(left_x, near_z, 0.80), 0.032, METAL)
    capsule_between(draw, cell, _cam(right_x, near_z, deck_h), _cam(right_x, near_z, 0.80), 0.032, METAL)
    capsule_between(draw, cell, _cam(left_x, near_z, 0.80), _cam(right_x, near_z, 0.80), 0.032, METAL)

    # Chute comes toward the camera: width across x, downhill along z.
    chute_top_left = _cam(-0.36, 0.46, 0.52)
    chute_top_right = _cam(0.06, 0.46, 0.52)
    chute_bot_left = _cam(-0.28, 0.98, 0.10)
    chute_bot_right = _cam(0.14, 0.98, 0.10)
    capsule_between(draw, cell, _cam(-0.07, 0.80, 0.10), _cam(-0.07, 0.80, 0.00), 0.040, METAL)
    _quad(
        draw,
        cell,
        [chute_top_left, chute_bot_left, _cam(-0.28, 0.98, 0.00), _cam(-0.36, 0.46, 0.40)],
        RED_DARK,
    )
    _quad(
        draw,
        cell,
        [chute_top_right, chute_bot_right, _cam(0.14, 0.98, 0.00), _cam(0.06, 0.46, 0.40)],
        RED_DARK,
    )
    _quad(draw, cell, [chute_top_left, chute_top_right, chute_bot_right, chute_bot_left], RED)
    _quad(
        draw,
        cell,
        [chute_bot_left, chute_bot_right, _cam(0.14, 0.98, 0.00), _cam(-0.28, 0.98, 0.00)],
        RED_DARK,
    )
    capsule_between(draw, cell, chute_top_left, chute_bot_left, 0.022, YELLOW)
    capsule_between(draw, cell, chute_top_right, chute_bot_right, 0.022, YELLOW)


def recipe_swing(draw, box):
    cell = Cell.from_box(box)
    scene_contact_shadow(draw, cell, footprint_width=0.96, feet_y=0.74)

    far_left = _cam(-0.28, 0.16, 0.0)
    far_right = _cam(0.28, 0.16, 0.0)
    near_left = _cam(-0.92, 0.90, 0.0)
    near_right = _cam(0.88, 0.90, 0.0)
    far_top_l = _cam(-0.14, 0.16, 0.94)
    far_top_r = _cam(0.14, 0.16, 0.94)
    near_top_l = _cam(-0.16, 0.88, 0.94)
    near_top_r = _cam(0.16, 0.88, 0.94)

    capsule_between(draw, cell, far_left, far_top_l, 0.046, METAL)
    capsule_between(draw, cell, far_right, far_top_r, 0.046, METAL)
    capsule_between(draw, cell, far_top_l, far_top_r, 0.040, METAL)
    capsule_between(draw, cell, far_top_l, near_top_l, 0.038, METAL)
    capsule_between(draw, cell, far_top_r, near_top_r, 0.038, METAL)
    capsule_between(draw, cell, near_left, near_top_l, 0.056, METAL)
    capsule_between(draw, cell, near_right, near_top_r, 0.056, METAL)
    capsule_between(draw, cell, near_top_l, near_top_r, 0.046, METAL)

    chain_l_top = _cam(-0.10, 0.54, 0.92)
    chain_r_top = _cam(0.10, 0.54, 0.92)
    chain_l_bot = _cam(-0.14, 0.54, 0.34)
    chain_r_bot = _cam(0.14, 0.54, 0.34)
    capsule_between(draw, cell, chain_l_top, chain_l_bot, 0.052, INK)
    capsule_between(draw, cell, chain_r_top, chain_r_bot, 0.052, INK)
    _quad(
        draw,
        cell,
        [
            _cam(-0.27, 0.42, 0.34),
            _cam(0.27, 0.42, 0.34),
            _cam(0.27, 0.66, 0.34),
            _cam(-0.27, 0.66, 0.34),
        ],
        WOOD,
    )
    _quad(
        draw,
        cell,
        [
            _cam(-0.27, 0.66, 0.34),
            _cam(0.27, 0.66, 0.34),
            _cam(0.27, 0.66, 0.26),
            _cam(-0.27, 0.66, 0.26),
        ],
        WOOD_DARK,
    )


def recipe_seesaw(draw, box):
    cell = Cell.from_box(box)
    scene_contact_shadow(draw, cell, footprint_width=0.94, feet_y=0.68)

    def board_h(x):
        t = (x + 0.86) / 1.72
        return 0.42 - 0.22 * t

    z_far, z_near = 0.40, 0.60
    # Fulcrum stays visible under the long board.
    _quad(
        draw,
        cell,
        [_cam(-0.10, 0.40, 0.0), _cam(0.10, 0.40, 0.0), _cam(0.08, 0.62, 0.0), _cam(-0.08, 0.62, 0.0)],
        WOOD_DARK,
    )
    _quad(
        draw,
        cell,
        [
            _cam(-0.08, 0.46, 0.0),
            _cam(0.08, 0.46, 0.0),
            _cam(0.05, 0.54, board_h(0.0) - 0.04),
            _cam(-0.05, 0.54, board_h(0.0) - 0.04),
        ],
        WOOD,
    )
    # Long board from the shared camera: top plane, then a thinner near lip.
    _quad(
        draw,
        cell,
        [
            _cam(-0.86, z_far, board_h(-0.86)),
            _cam(0.86, z_far, board_h(0.86)),
            _cam(0.86, z_near, board_h(0.86)),
            _cam(-0.86, z_near, board_h(-0.86)),
        ],
        YELLOW,
    )
    _quad(
        draw,
        cell,
        [
            _cam(-0.86, z_near, board_h(-0.86)),
            _cam(0.86, z_near, board_h(0.86)),
            _cam(0.86, z_near, board_h(0.86) - 0.055),
            _cam(-0.86, z_near, board_h(-0.86) - 0.055),
        ],
        WOOD,
    )
    # Seats sit on the board ends. Card-scale pads stay filled so the two seats read.
    for x, fill in ((-0.68, RED), (0.68, BLUE)):
        h = board_h(x)
        _quad(
            draw,
            cell,
            [
                _cam(x - 0.12, 0.42, h + 0.02),
                _cam(x + 0.12, 0.42, h + 0.02),
                _cam(x + 0.12, 0.58, h + 0.02),
                _cam(x - 0.12, 0.58, h + 0.02),
            ],
            fill,
            outline=False,
        )
        _quad(
            draw,
            cell,
            [
                _cam(x - 0.10, 0.42, h + 0.02),
                _cam(x + 0.10, 0.42, h + 0.02),
                _cam(x + 0.10, 0.42, h + 0.055),
                _cam(x - 0.10, 0.42, h + 0.055),
            ],
            fill,
            outline=False,
        )


def recipe_climbing_frame(draw, box):
    cell = Cell.from_box(box)
    scene_contact_shadow(draw, cell, footprint_width=0.96, feet_y=0.70)

    front_xs = (-0.64, -0.28, 0.10)
    side_zs = (0.12, 0.44, 0.78)
    height = 0.84

    # Side bay recedes first so the front face stays readable.
    for z in side_zs:
        capsule_between(draw, cell, _cam(0.10, z, 0.0), _cam(0.10, z, height), 0.044, METAL)
    for h in (0.20, 0.42, 0.64, 0.84):
        capsule_between(draw, cell, _cam(0.10, 0.12, h), _cam(0.10, 0.78, h), 0.038, RED)
        capsule_between(draw, cell, _cam(-0.64, 0.12, h), _cam(0.10, 0.12, h), 0.036, RED)

    for x in front_xs:
        capsule_between(draw, cell, _cam(x, 0.78, 0.0), _cam(x, 0.78, height), 0.050, METAL)
        capsule_between(draw, cell, _cam(x, 0.12, 0.0), _cam(x, 0.12, height), 0.042, METAL)
    for h in (0.20, 0.42, 0.64, 0.84):
        capsule_between(draw, cell, _cam(-0.64, 0.78, h), _cam(0.10, 0.78, h), 0.042, RED)
    capsule_between(draw, cell, _cam(-0.64, 0.12, height), _cam(-0.64, 0.78, height), 0.038, METAL)
    capsule_between(draw, cell, _cam(0.10, 0.12, height), _cam(0.10, 0.78, height), 0.038, METAL)


def recipe_sandpit(draw, box):
    cell = Cell.from_box(box)
    scene_contact_shadow(draw, cell, footprint_width=0.98, feet_y=0.64, tight=True)
    blob(draw, cell, (0.00, 0.54), (0.90, 0.30), WOOD)
    blob(draw, cell, (0.00, 0.53), (0.78, 0.24), SAND_RIM)
    blob(draw, cell, (0.00, 0.52), (0.66, 0.19), SAND)


def recipe_spring_rider(draw, box):
    cell = Cell.from_box(box)
    scene_contact_shadow(draw, cell, footprint_width=0.82, feet_y=0.72)
    blob(draw, cell, _cam(0.00, 0.54, 0.0), (0.32, 0.12), METAL)
    coil = [
        _cam(0.00, 0.54, 0.04),
        _cam(0.12, 0.50, 0.14),
        _cam(-0.12, 0.58, 0.24),
        _cam(0.12, 0.50, 0.34),
        _cam(-0.10, 0.58, 0.44),
        _cam(0.00, 0.54, 0.50),
    ]
    for a, b in zip(coil, coil[1:]):
        capsule_between(draw, cell, a, b, 0.052, METAL)

    # 3/4 rider: chest and head face the camera, rump sits back-left.
    blob(draw, cell, _cam(-0.10, 0.38, 0.54), (0.16, 0.12), RED)
    blob(draw, cell, _cam(-0.24, 0.32, 0.50), (0.055, 0.04), RED)
    _quad(
        draw,
        cell,
        [
            _cam(-0.16, 0.36, 0.64),
            _cam(0.12, 0.44, 0.64),
            _cam(0.16, 0.74, 0.60),
            _cam(-0.12, 0.66, 0.60),
        ],
        RED,
    )
    blob(draw, cell, _cam(0.08, 0.70, 0.54), (0.18, 0.15), RED)
    blob(draw, cell, _cam(0.02, 0.74, 0.50), (0.14, 0.10), RED)
    capsule_between(draw, cell, _cam(0.04, 0.72, 0.58), _cam(0.02, 0.74, 0.80), 0.14, RED)
    blob(draw, cell, _cam(0.00, 0.76, 0.88), (0.16, 0.14), RED)
    blob(draw, cell, _cam(0.10, 0.82, 0.84), (0.08, 0.065), RED)
    poly(
        draw,
        cell,
        [_cam(-0.10, 0.70, 0.98), _cam(-0.06, 0.74, 1.10), _cam(0.02, 0.76, 0.96)],
        RED,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [_cam(0.06, 0.76, 0.98), _cam(0.12, 0.80, 1.08), _cam(0.18, 0.82, 0.94)],
        RED,
        smooth=False,
    )
    blob(draw, cell, _cam(-0.05, 0.78, 0.88), 0.028, INK, outline=False)
    blob(draw, cell, _cam(0.06, 0.82, 0.86), 0.028, INK, outline=False)
    capsule_between(draw, cell, _cam(-0.12, 0.78, 0.66), _cam(-0.16, 0.82, 0.82), 0.036, YELLOW)
    capsule_between(draw, cell, _cam(0.08, 0.82, 0.64), _cam(0.12, 0.86, 0.80), 0.036, YELLOW)
    _quad(
        draw,
        cell,
        [
            _cam(-0.14, 0.44, 0.68),
            _cam(0.12, 0.52, 0.68),
            _cam(0.14, 0.74, 0.68),
            _cam(-0.12, 0.66, 0.68),
        ],
        YELLOW,
    )


def _shadow_at(draw, cell, x, z, footprint_width, tight=False, h=0.0):
    sx, sy = _cam(x, z, h)
    scene_contact_shadow(draw, cell, footprint_width=footprint_width, feet_y=sy, feet_x=sx, tight=tight)


def _shirt_side(shirt):
    return tuple(max(0, channel - 28) for channel in shirt)


def _turned_head(draw, cell, x, z, h, scale, hair, cap=None):
    """3/4 head turned toward the children on the right, not a front ID photo."""
    blob(draw, cell, _cam(x - 0.12 * scale, z - 0.04, h), 0.046 * scale, SKIN)
    blob(draw, cell, _cam(x, z, h), (0.17 * scale, 0.16 * scale), SKIN)
    blob(draw, cell, _cam(x + 0.125 * scale, z + 0.07, h - 0.018), (0.046 * scale, 0.036 * scale), SKIN)
    blob(draw, cell, _cam(x - 0.03 * scale, z - 0.02, h + 0.10 * scale), (0.16 * scale, 0.08 * scale), hair, outline=False)
    blob(draw, cell, _cam(x - 0.11 * scale, z - 0.05, h + 0.02), (0.075 * scale, 0.10 * scale), hair, outline=False)
    if cap is not None:
        blob(draw, cell, _cam(x - 0.02, z, h + 0.13 * scale), (0.175 * scale, 0.075 * scale), cap)
        blob(draw, cell, _cam(x + 0.11 * scale, z + 0.07, h + 0.09 * scale), (0.085 * scale, 0.038 * scale), cap)
    blob(draw, cell, _cam(x + 0.015 * scale, z + 0.045, h + 0.018), 0.020 * scale, INK, outline=False)
    blob(draw, cell, _cam(x + 0.070 * scale, z + 0.062, h + 0.006), 0.018 * scale, INK, outline=False)
    blob(draw, cell, _cam(x + 0.050 * scale, z + 0.072, h - 0.058), (0.032 * scale, 0.014 * scale), INK, outline=False)


def _draw_kid_torso(draw, cell, p, shirt, scale=1.0):
    """Rounded 3/4 chest: darker flank plus a taller front, not a flat board."""
    side = _shirt_side(shirt)
    blob(draw, cell, p(-0.10 * scale, 0.40, 0.42 * scale), (0.13 * scale, 0.16 * scale), side)
    capsule_between(
        draw,
        cell,
        p(-0.02 * scale, 0.50, 0.54 * scale),
        p(0.02 * scale, 0.54, 0.30 * scale),
        0.34 * scale,
        shirt,
    )
    blob(draw, cell, p(0.04 * scale, 0.56, 0.42 * scale), (0.16 * scale, 0.15 * scale), shirt)


def recipe_kid(draw, box):
    """Card 1 Kid kneels in the sandpit, reaching into the sand."""
    cell = Cell.from_box(box)
    # Locked placement puts the cell in front of the pit; sand contact is the camera height.
    # 0.42 only lifted the head onto the rim. Knees, hands, and the contact
    # shadow need this extra camera height to land on the sand in the composed card.
    sand = 1.12

    def p(x, z, h):
        return _cam(x, z, h + sand)

    _shadow_at(draw, cell, -0.06, 0.54, 0.98, tight=True, h=sand)

    # Folded shins sit behind the hips; both knees plant on the sand.
    capsule_between(draw, cell, p(-0.28, 0.36, 0.06), p(-0.08, 0.44, 0.04), 0.15, BLUE)
    capsule_between(draw, cell, p(0.00, 0.52, 0.06), p(0.18, 0.62, 0.04), 0.16, BLUE)
    blob(draw, cell, p(-0.16, 0.46, 0.05), 0.095, BLUE)
    blob(draw, cell, p(0.12, 0.60, 0.05), 0.100, BLUE)
    blob(draw, cell, p(-0.02, 0.52, 0.06), 0.10, BLUE)
    capsule_between(draw, cell, p(-0.16, 0.46, 0.05), p(-0.12, 0.46, 0.28), 0.15, BLUE)
    capsule_between(draw, cell, p(0.12, 0.58, 0.05), p(0.06, 0.52, 0.28), 0.16, BLUE)

    _draw_kid_torso(draw, cell, p, SHIRT_KID, 1.00)
    capsule_between(draw, cell, p(-0.18, 0.44, 0.38), p(-0.22, 0.58, 0.06), 0.082, SKIN)
    capsule_between(draw, cell, p(0.14, 0.56, 0.36), p(0.20, 0.66, 0.05), 0.088, SKIN)
    blob(draw, cell, p(-0.24, 0.60, 0.05), 0.062, SKIN)
    blob(draw, cell, p(0.22, 0.68, 0.04), 0.068, SKIN)
    capsule_between(draw, cell, p(0.00, 0.50, 0.54), p(0.06, 0.56, 0.64), 0.090, SKIN)
    _turned_head(draw, cell, 0.10, 0.58, 0.74 + sand, 1.22, HAIR)


def recipe_kid_carousel(draw, box):
    """Card 2 Kid sits astride a carousel horse; seat height is the contact."""
    cell = Cell.from_box(box)
    # Seat contact, not the path. Camera height places the rider onto the horse
    # in the composed card. Local +x sits the body on the nearer blue horse.
    seat = 1.70

    def p(x, z, h):
        return _cam(x, z, h + seat)

    # Far leg hangs on the left of the horse; near leg hangs on the right.
    capsule_between(draw, cell, p(-0.10, 0.42, 0.28), p(-0.30, 0.38, 0.12), 0.13, BLUE)
    capsule_between(draw, cell, p(-0.30, 0.38, 0.12), p(-0.28, 0.36, 0.02), 0.11, BLUE)
    blob(draw, cell, p(-0.28, 0.36, 0.00), 0.058, SKIN)
    capsule_between(draw, cell, p(0.12, 0.58, 0.26), p(0.32, 0.68, 0.10), 0.14, BLUE)
    capsule_between(draw, cell, p(0.32, 0.68, 0.10), p(0.30, 0.70, 0.00), 0.12, BLUE)
    blob(draw, cell, p(0.30, 0.70, -0.02), 0.060, SKIN)

    _draw_kid_torso(draw, cell, p, SHIRT_KID, 1.02)
    capsule_between(draw, cell, p(-0.14, 0.42, 0.46), p(-0.04, 0.52, 0.36), 0.080, SKIN)
    capsule_between(draw, cell, p(0.12, 0.58, 0.44), p(0.26, 0.72, 0.36), 0.088, SKIN)
    blob(draw, cell, p(-0.02, 0.54, 0.36), 0.054, SKIN)
    blob(draw, cell, p(0.28, 0.74, 0.36), 0.058, SKIN)
    capsule_between(draw, cell, p(-0.02, 0.50, 0.58), p(0.02, 0.54, 0.70), 0.090, SKIN)
    _turned_head(draw, cell, 0.04, 0.54, 0.80 + seat, 1.26, HAIR)


def recipe_kid_slide(draw, box):
    """Card 1 Kid sits on the chute and faces down the slide."""
    cell = Cell.from_box(box)
    # The locked cell sits in front of the slide; camera height places the
    # seated body onto the chute in the composed card.
    chute = 1.28

    def p(x, z, h):
        return _cam(x, z, h + chute)

    # Seat on the chute, legs pointing down the near end and spread for a sit.
    capsule_between(draw, cell, p(-0.06, 0.42, 0.22), p(-0.28, 0.58, 0.10), 0.13, BLUE)
    capsule_between(draw, cell, p(-0.28, 0.58, 0.10), p(-0.30, 0.64, 0.02), 0.11, BLUE)
    blob(draw, cell, p(-0.30, 0.66, 0.00), 0.055, BLUE)
    capsule_between(draw, cell, p(0.10, 0.50, 0.22), p(0.30, 0.68, 0.10), 0.14, BLUE)
    capsule_between(draw, cell, p(0.30, 0.68, 0.10), p(0.32, 0.74, 0.02), 0.12, BLUE)
    blob(draw, cell, p(0.32, 0.76, 0.00), 0.058, BLUE)
    blob(draw, cell, p(0.02, 0.52, 0.22), (0.18, 0.10), BLUE)

    _draw_kid_torso(draw, cell, p, SHIRT_KID, 1.00)
    capsule_between(draw, cell, p(-0.14, 0.42, 0.42), p(-0.22, 0.50, 0.26), 0.078, SKIN)
    capsule_between(draw, cell, p(0.12, 0.56, 0.40), p(0.22, 0.66, 0.26), 0.084, SKIN)
    blob(draw, cell, p(-0.24, 0.52, 0.26), 0.052, SKIN)
    blob(draw, cell, p(0.24, 0.68, 0.26), 0.056, SKIN)
    capsule_between(draw, cell, p(0.00, 0.50, 0.56), p(0.04, 0.56, 0.68), 0.088, SKIN)
    # Head looks down the chute, toward the near camera.
    _turned_head(draw, cell, 0.06, 0.62, 0.78 + chute, 1.22, HAIR)


def recipe_kid_swing(draw, box):
    """Card 1 Kid sits on the swing seat with both hands on the chains."""
    cell = Cell.from_box(box)
    # Seat contact. Camera height places the child onto the swing in the composed card.
    seat = 1.14

    def p(x, z, h):
        return _cam(x, z, h + seat)

    # Legs bend forward from the seat: knees toward the camera, shins hanging down.
    capsule_between(draw, cell, p(-0.04, 0.50, 0.20), p(-0.10, 0.74, 0.12), 0.09, BLUE)
    capsule_between(draw, cell, p(-0.10, 0.74, 0.12), p(-0.08, 0.76, 0.01), 0.07, BLUE)
    blob(draw, cell, p(-0.08, 0.76, -0.01), 0.038, BLUE)
    capsule_between(draw, cell, p(0.10, 0.56, 0.20), p(0.28, 0.82, 0.10), 0.12, BLUE)
    capsule_between(draw, cell, p(0.28, 0.82, 0.10), p(0.30, 0.84, -0.01), 0.10, BLUE)
    blob(draw, cell, p(0.32, 0.84, -0.03), 0.050, BLUE)
    blob(draw, cell, p(0.04, 0.54, 0.20), (0.10, 0.05), BLUE)

    def p_torso(x, z, h):
        return _cam(x + 0.06, z, h + seat)

    _draw_kid_torso(draw, cell, p_torso, SHIRT_KID, 0.70)
    # Hands grip the chains beside the seat; keep them below the head.
    capsule_between(draw, cell, p(-0.04, 0.48, 0.32), p(-0.14, 0.52, 0.38), 0.050, SKIN)
    capsule_between(draw, cell, p(0.14, 0.58, 0.30), p(0.18, 0.54, 0.38), 0.074, SKIN)
    blob(draw, cell, p(-0.14, 0.52, 0.38), 0.046, SKIN)
    blob(draw, cell, p(0.18, 0.54, 0.38), 0.056, SKIN)
    capsule_between(draw, cell, p(0.04, 0.52, 0.44), p(0.06, 0.54, 0.54), 0.068, SKIN)
    _turned_head(draw, cell, 0.06, 0.54, 0.62 + seat, 1.20, HAIR)
    blob(draw, cell, p(-0.16, 0.48, 0.66), (0.09, 0.05), HAIR)


def _draw_watcher(draw, box, shirt, hair, cap=None):
    """Standing 3/4 watcher with a rounded chest, skin arms, and separate legs."""
    cell = Cell.from_box(box)
    # Shift the joined body right so the keeper stays off the card-2 path sample.
    dx = 0.12

    def w(x, z, h=0.0):
        return _cam(x + dx, z, h)

    _shadow_at(draw, cell, -0.02 + dx, 0.52, 0.68)
    side = _shirt_side(shirt)

    # Far leg starts at the hip of the joined torso; the nearer leg steps forward.
    capsule_between(draw, cell, w(-0.06, 0.46, 0.40), w(-0.12, 0.38, 0.03), 0.096, PANTS)
    blob(draw, cell, w(-0.12, 0.38, 0.02), (0.054, 0.028), PANTS)
    capsule_between(draw, cell, w(0.04, 0.60, 0.40), w(0.10, 0.72, 0.02), 0.138, PANTS)
    blob(draw, cell, w(0.10, 0.72, 0.02), (0.092, 0.048), PANTS)

    # Far arm sits behind the flank and stays a skin limb.
    capsule_between(draw, cell, w(-0.16, 0.36, 0.54), w(-0.24, 0.28, 0.42), 0.068, SKIN)
    blob(draw, cell, w(-0.26, 0.26, 0.38), 0.040, SKIN)

    # One torso: darker far side, then a front chest that overlaps the join.
    blob(draw, cell, w(-0.10, 0.44, 0.58), (0.18, 0.25), side)
    capsule_between(draw, cell, w(-0.08, 0.46, 0.76), w(-0.04, 0.50, 0.40), 0.30, side)
    capsule_between(draw, cell, w(0.02, 0.52, 0.78), w(0.06, 0.56, 0.40), 0.48, shirt)
    blob(draw, cell, w(0.06, 0.56, 0.60), (0.22, 0.22), shirt)
    # Cover the inner outlines so the side fill meets the chest fill.
    blob(draw, cell, w(-0.08, 0.46, 0.58), (0.14, 0.22), side, outline=False)
    capsule_between(draw, cell, w(-0.06, 0.48, 0.74), w(-0.01, 0.52, 0.42), 0.18, side, outline=False)
    blob(draw, cell, w(0.04, 0.54, 0.60), (0.16, 0.18), shirt, outline=False)
    capsule_between(draw, cell, w(0.06, 0.58, 0.54), w(0.16, 0.70, 0.38), 0.082, SKIN)
    blob(draw, cell, w(0.18, 0.72, 0.34), 0.062, SKIN)
    capsule_between(draw, cell, w(-0.02, 0.48, 0.72), w(0.02, 0.54, 0.88), 0.10, SKIN)
    _turned_head(draw, cell, 0.02 + dx, 0.54, 0.94, 1.18, hair, cap=cap)


def recipe_parent(draw, box):
    _draw_watcher(draw, box, SHIRT_PARENT, HAIR)


def recipe_playground_keeper(draw, box):
    _draw_watcher(draw, box, SHIRT_KEEPER, (48, 88, 56), cap=(48, 88, 56))


def _carousel_horse(draw, cell, x, z, fill, scale=1.0):
    s = scale
    capsule_between(draw, cell, _cam(x, z, 0.10), _cam(x, z, 0.74), 0.024, METAL)
    # Body runs far-to-near so the chest faces the camera instead of a side silhouette.
    capsule_between(
        draw,
        cell,
        _cam(x - 0.06 * s, z - 0.18 * s, 0.30),
        _cam(x - 0.07 * s, z - 0.18 * s, 0.14),
        0.024 * s,
        fill,
    )
    capsule_between(
        draw,
        cell,
        _cam(x + 0.06 * s, z - 0.16 * s, 0.30),
        _cam(x + 0.06 * s, z - 0.16 * s, 0.14),
        0.024 * s,
        fill,
    )
    blob(draw, cell, _cam(x + 0.00 * s, z - 0.18 * s, 0.36), (0.12 * s, 0.08 * s), fill)
    blob(draw, cell, _cam(x - 0.08 * s, z - 0.20 * s, 0.40), (0.045 * s, 0.03 * s), fill)
    _quad(
        draw,
        cell,
        [
            _cam(x - 0.09 * s, z - 0.18 * s, 0.44),
            _cam(x + 0.09 * s, z - 0.16 * s, 0.44),
            _cam(x + 0.10 * s, z + 0.12 * s, 0.36),
            _cam(x - 0.08 * s, z + 0.10 * s, 0.36),
        ],
        fill,
    )
    blob(draw, cell, _cam(x + 0.01 * s, z + 0.14 * s, 0.34), (0.16 * s, 0.12 * s), fill)
    capsule_between(
        draw,
        cell,
        _cam(x - 0.06 * s, z + 0.12 * s, 0.28),
        _cam(x - 0.07 * s, z + 0.14 * s, 0.10),
        0.032 * s,
        fill,
    )
    capsule_between(
        draw,
        cell,
        _cam(x + 0.07 * s, z + 0.16 * s, 0.28),
        _cam(x + 0.08 * s, z + 0.18 * s, 0.10),
        0.032 * s,
        fill,
    )
    capsule_between(
        draw,
        cell,
        _cam(x + 0.01 * s, z + 0.14 * s, 0.40),
        _cam(x + 0.02 * s, z + 0.20 * s, 0.56),
        0.060 * s,
        fill,
    )
    blob(draw, cell, _cam(x + 0.02 * s, z + 0.22 * s, 0.58), (0.12 * s, 0.10 * s), fill)
    blob(draw, cell, _cam(x + 0.05 * s, z + 0.28 * s, 0.54), (0.07 * s, 0.05 * s), fill)
    poly(
        draw,
        cell,
        [
            _cam(x - 0.06 * s, z + 0.18 * s, 0.64),
            _cam(x - 0.04 * s, z + 0.20 * s, 0.76),
            _cam(x + 0.02 * s, z + 0.22 * s, 0.62),
        ],
        fill,
        smooth=False,
    )
    poly(
        draw,
        cell,
        [
            _cam(x + 0.04 * s, z + 0.20 * s, 0.64),
            _cam(x + 0.08 * s, z + 0.22 * s, 0.76),
            _cam(x + 0.12 * s, z + 0.24 * s, 0.62),
        ],
        fill,
        smooth=False,
    )
    blob(draw, cell, _cam(x - 0.03 * s, z + 0.24 * s, 0.59), 0.024 * s, INK, outline=False)
    blob(draw, cell, _cam(x + 0.06 * s, z + 0.27 * s, 0.57), 0.024 * s, INK, outline=False)


def paint_carousel_canopy(draw, box):
    cell = Cell.from_box(box)
    # Darker rim first, then the lit top, so the canopy is seen from above.
    blob(draw, cell, _cam(0.00, 0.52, 0.78), (0.76, 0.25), RED_DARK)
    blob(draw, cell, _cam(0.00, 0.52, 0.86), (0.64, 0.19), RED)
    blob(draw, cell, _cam(0.00, 0.52, 0.92), (0.20, 0.09), YELLOW)


def recipe_carousel(draw, box):
    cell = Cell.from_box(box)
    scene_contact_shadow(draw, cell, footprint_width=0.90, feet_y=0.68, tight=True)
    blob(draw, cell, _cam(0.00, 0.52, 0.02), (0.76, 0.24), WOOD)
    blob(draw, cell, _cam(0.00, 0.52, 0.07), (0.68, 0.20), WOOD_DARK)
    capsule_between(draw, cell, _cam(0.00, 0.52, 0.07), _cam(0.00, 0.52, 0.76), 0.058, METAL)
    _carousel_horse(draw, cell, -0.34, 0.44, YELLOW, scale=1.00)
    _carousel_horse(draw, cell, 0.22, 0.74, BLUE, scale=1.12)
    paint_carousel_canopy(draw, box)


def _track_rails(track, half_width):
    """Offset rails perpendicular to the local track direction on the ground."""
    left = []
    right = []
    last = len(track) - 1
    for i, (x, z, h) in enumerate(track):
        if i == 0:
            dx = track[1][0] - x
            dz = track[1][1] - z
        elif i == last:
            dx = x - track[i - 1][0]
            dz = z - track[i - 1][1]
        else:
            dx = track[i + 1][0] - track[i - 1][0]
            dz = track[i + 1][1] - track[i - 1][1]
        length = (dx * dx + dz * dz) ** 0.5 or 1.0
        perp_x = -dz / length
        perp_z = dx / length
        left.append((x + perp_x * half_width, z + perp_z * half_width, h))
        right.append((x - perp_x * half_width, z - perp_z * half_width, h))
    return left, right


def _track_screen_rails(track, half_width):
    """Offset rails perpendicular to the projected track so width stays even."""
    pts = [_cam(x, z, h) for x, z, h in track]
    left = []
    right = []
    last = len(pts) - 1
    for i, (sx, sy) in enumerate(pts):
        if i == 0:
            dx = pts[1][0] - sx
            dy = pts[1][1] - sy
        elif i == last:
            dx = sx - pts[i - 1][0]
            dy = sy - pts[i - 1][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        length = (dx * dx + dy * dy) ** 0.5 or 1.0
        px, py = -dy / length, dx / length
        left.append((sx + px * half_width, sy + py * half_width))
        right.append((sx - px * half_width, sy - py * half_width))
    # Keep the lower rail as the near lip from this elevated camera.
    if sum(p[1] for p in left) < sum(p[1] for p in right):
        left, right = right, left
    return left, right


def recipe_roller_coaster(draw, box):
    cell = Cell.from_box(box)
    scene_contact_shadow(draw, cell, footprint_width=0.96, feet_y=0.74, tight=True)

    # One readable 3/4 hill: climb from the left, crest, then descend to the right.
    track = [
        (-0.86, 0.80, 0.16),
        (-0.68, 0.68, 0.30),
        (-0.48, 0.54, 0.50),
        (-0.28, 0.42, 0.70),
        (-0.08, 0.34, 0.82),
        (0.12, 0.34, 0.82),
        (0.32, 0.42, 0.66),
        (0.50, 0.54, 0.46),
        (0.68, 0.66, 0.28),
        (0.84, 0.78, 0.16),
    ]
    far, near = _track_screen_rails(track, 0.11)
    for x, z, h in (track[0], track[3], track[5], track[8], track[9]):
        capsule_between(draw, cell, _cam(x, z, 0.0), _cam(x, z, h), 0.046, WOOD)
        blob(draw, cell, _cam(x, z, 0.0), (0.08, 0.04), WOOD_DARK)

    # Paint the deck as short quads so climb, crest, and descent keep one width.
    for i in range(len(track) - 1):
        _quad(draw, cell, [far[i], far[i + 1], near[i + 1], near[i]], WOOD)
        _quad(
            draw,
            cell,
            [
                near[i],
                near[i + 1],
                (near[i + 1][0], near[i + 1][1] + 0.045),
                (near[i][0], near[i][1] + 0.045),
            ],
            WOOD_DARK,
        )
    for a, b in zip(far, far[1:]):
        capsule_between(draw, cell, a, b, 0.036, METAL)
    for a, b in zip(near, near[1:]):
        capsule_between(draw, cell, a, b, 0.040, METAL)
    for i in range(0, len(track), 2):
        capsule_between(draw, cell, far[i], near[i], 0.024, WOOD)

    cars = (
        (-0.18, 0.36, 0.90, RED),
        (0.22, 0.38, 0.80, BLUE),
        (0.02, 0.34, 0.92, YELLOW),
    )
    for x, z, h, fill in cars:
        # Wider open cars sit on the rails so the hill does not read as a ramp.
        _quad(
            draw,
            cell,
            [
                _cam(x - 0.13, z - 0.10, h),
                _cam(x + 0.13, z - 0.10, h),
                _cam(x + 0.13, z + 0.12, h),
                _cam(x - 0.13, z + 0.12, h),
            ],
            fill,
        )
        _quad(
            draw,
            cell,
            [
                _cam(x - 0.13, z + 0.12, h),
                _cam(x + 0.13, z + 0.12, h),
                _cam(x + 0.13, z + 0.12, h - 0.15),
                _cam(x - 0.13, z + 0.12, h - 0.15),
            ],
            fill,
        )
        blob(draw, cell, _cam(x, z + 0.02, h + 0.02), (0.048, 0.028), WHITE, outline=False)


SCENE_DRAWERS = {
    "item_slide": recipe_slide,
    "item_slide_02": recipe_scene_ride_tap,
    "item_swing": recipe_swing,
    "item_seesaw": recipe_seesaw,
    "item_climbing_frame": recipe_climbing_frame,
    "item_sandpit": recipe_sandpit,
    "item_spring_rider": recipe_spring_rider,
    "item_spring_rider_02": recipe_spring_rider,
    "item_kid": recipe_kid,
    "item_kid_slide": recipe_kid_slide,
    "item_kid_swing": recipe_kid_swing,
    "item_kid_02": recipe_kid_carousel,
    "item_parent": recipe_parent,
    "item_parent_02": recipe_parent,
    "item_carousel": recipe_carousel,
    "item_roller_coaster": recipe_roller_coaster,
    "item_roller_coaster_02": recipe_scene_ride_tap,
    "item_playground_keeper": recipe_playground_keeper,
    "item_tree": recipe_scene_tree,
    "item_tree_02": recipe_scene_tree,
    "item_tree_03": recipe_scene_tree,
    "item_tree_04": recipe_scene_tree,
    "item_cloud": recipe_scene_cloud,
    "item_cloud_02": recipe_scene_cloud,
    "item_cloud_03": recipe_scene_cloud,
    "item_cloud_04": recipe_scene_cloud,
    "item_grass": recipe_scene_grass,
    "item_grass_left": recipe_scene_grass,
    "item_grass_right": recipe_scene_grass,
    "item_grass_bottom": recipe_scene_grass,
    "item_grass_left_upper": recipe_scene_grass,
    "item_grass_left_upper_02": recipe_scene_grass,
    "item_grass_left_upper_03": recipe_scene_grass,
    "item_grass_right_upper": recipe_scene_grass,
    "item_grass_right_upper_02": recipe_scene_grass,
    "item_grass_right_upper_03": recipe_scene_grass,
    "item_grass_left_lower": recipe_scene_grass,
    "item_grass_left_lower_02": recipe_scene_grass,
    "item_grass_left_lower_03": recipe_scene_grass,
    "item_grass_right_lower": recipe_scene_grass,
    "item_grass_right_lower_02": recipe_scene_grass,
    "item_grass_right_lower_03": recipe_scene_grass,
    "item_grass_02": recipe_scene_grass,
    "item_grass_02_left": recipe_scene_grass,
    "item_grass_02_right": recipe_scene_grass,
    "item_grass_02_bottom": recipe_scene_grass,
    "item_grass_02_left_upper": recipe_scene_grass,
    "item_grass_02_left_upper_02": recipe_scene_grass,
    "item_grass_02_left_upper_03": recipe_scene_grass,
    "item_grass_02_right_upper": recipe_scene_grass,
    "item_grass_02_right_upper_02": recipe_scene_grass,
    "item_grass_02_right_upper_03": recipe_scene_grass,
    "item_grass_02_left_lower": recipe_scene_grass,
    "item_grass_02_left_lower_02": recipe_scene_grass,
    "item_grass_02_left_lower_03": recipe_scene_grass,
    "item_grass_02_right_lower": recipe_scene_grass,
    "item_grass_02_right_lower_02": recipe_scene_grass,
    "item_grass_02_right_lower_03": recipe_scene_grass,
    "item_sky": recipe_scene_sky,
    "item_sky_02": recipe_scene_sky,
}
