import unittest

from PIL import Image, ImageDraw

from asset_gen.colors import PAPER
from asset_gen.scenes import SCENE_DRAWERS, SCENE_PLACEMENTS, is_scene_card
from asset_gen.scenes.hitmap import compose_scene_hitmap, scene_hit_ids


EQUIPMENT = {
    "item_slide", "item_swing", "item_seesaw", "item_climbing_frame",
    "item_sandpit", "item_spring_rider", "item_carousel",
    "item_roller_coaster", "item_spring_rider_02",
}
RIDE_IDS = {
    "card_scene_01": "item_slide",
    "card_scene_02": "item_roller_coaster",
}
GRASS_IDS = {"item_grass", "item_grass_02"}
BACKGROUND_IDS = GRASS_IDS | {"item_sky", "item_sky_02"}
CARD_GRASS_IDS = {
    "card_scene_01": ("item_grass",),
    "card_scene_02": ("item_grass_02",),
}


class SceneLayoutTests(unittest.TestCase):
    def test_scene_card_flag(self):
        self.assertTrue(is_scene_card({"category": "Scenes"}))
        self.assertTrue(is_scene_card({"ext": {"scene": True}}))
        self.assertFalse(is_scene_card({"category": "Animals"}))

    def test_card_one_hotspots_cover_eight_words(self):
        ids = set(scene_hit_ids("card_scene_01").values())
        self.assertTrue(
            {
                "item_slide",
                "item_climbing_frame",
                "item_swing",
                "item_seesaw",
                "item_sandpit",
                "item_spring_rider",
                "item_kid",
                "item_parent",
            }.issubset(ids)
        )

    def test_card_two_hotspots_cover_six_words(self):
        ids = set(scene_hit_ids("card_scene_02").values())
        self.assertTrue(
            {
                "item_carousel",
                "item_roller_coaster",
                "item_spring_rider_02",
                "item_playground_keeper",
                "item_kid_02",
                "item_parent_02",
            }.issubset(ids)
        )

    def test_card_one_children_play_on_three_rides(self):
        self.assertIn("item_kid_slide", SCENE_DRAWERS)
        self.assertIn("item_kid_swing", SCENE_DRAWERS)
        self.assertIsNot(SCENE_DRAWERS["item_kid"], SCENE_DRAWERS["item_kid_slide"])
        self.assertIsNot(SCENE_DRAWERS["item_kid_slide"], SCENE_DRAWERS["item_kid_swing"])

    def test_split_ride_ids_keep_one_drawing(self):
        self.assertNotIn("item_slide_02", SCENE_DRAWERS)
        self.assertNotIn("item_roller_coaster_02", SCENE_DRAWERS)
        self.assertNotIn("item_slide_02", SCENE_PLACEMENTS["card_scene_01"])
        self.assertNotIn("item_roller_coaster_02", SCENE_PLACEMENTS["card_scene_02"])

    def test_person_has_head_shirt_and_limbs(self):
        from asset_gen.scenes.playground import PANTS, SHIRT_PARENT, SKIN

        image = Image.new("RGB", (180, 180), PAPER)
        SCENE_DRAWERS["item_parent"](ImageDraw.Draw(image), (10, 10, 170, 170))
        colors = image.getcolors(maxcolors=2000)
        fills = {color for _, color in colors}
        self.assertIn(SKIN, fills)
        self.assertIn(SHIRT_PARENT, fills)
        self.assertIn(PANTS, fills)

    def test_card_one_has_tappable_park_props(self):
        ids = set(scene_hit_ids("card_scene_01").values())
        for item_id in (
            "item_tree", "item_tree_02", "item_cloud", "item_cloud_02",
            "item_grass", "item_sky",
        ):
            self.assertIn(item_id, ids)
            self.assertIn(item_id, SCENE_DRAWERS)

    def test_card_two_has_tappable_park_props(self):
        ids = set(scene_hit_ids("card_scene_02").values())
        for item_id in (
            "item_tree_03", "item_tree_04", "item_cloud_03", "item_cloud_04",
            "item_grass_02", "item_sky_02",
        ):
            self.assertIn(item_id, ids)
            self.assertIn(item_id, SCENE_DRAWERS)

    def test_tree_has_trunk_and_crown(self):
        image = Image.new("RGB", (200, 200), PAPER)
        SCENE_DRAWERS["item_tree"](ImageDraw.Draw(image), (20, 20, 160, 180))
        colors = {image.getpixel((x, y)) for x in range(200) for y in range(200)}
        self.assertTrue(any(c[1] > c[0] + 20 and c[1] > 80 for c in colors))
        self.assertTrue(any(c[0] > 90 and c[1] < 90 and c[2] < 70 for c in colors))

    def test_hotspots_stay_inside(self):
        for card_id in ("card_scene_01", "card_scene_02"):
            hit = compose_scene_hitmap(card_id)
            self.assertEqual(hit.size, (750, 750))
            self.assertEqual(hit.mode, "P")
            present = set(hit.getdata())
            self.assertIn(0, present)
            for index in scene_hit_ids(card_id):
                self.assertIn(index, present)

    def test_same_layer_scene_hotspots_do_not_overlap(self):
        for card_id in ("card_scene_01", "card_scene_02"):
            ids = scene_hit_ids(card_id)
            self.assertEqual(len(ids), len(set(ids.values())))
            self.assertEqual(set(ids.values()), set(SCENE_PLACEMENTS[card_id]))

    def test_stored_hotspots_match_measured_object_bounds(self):
        from asset_gen.cards_loader import load_cards
        from asset_gen.paths import cards_path

        cards = {card["cardId"]: card for card in load_cards(cards_path())}
        for card_id in ("card_scene_01", "card_scene_02"):
            hit_ids = {
                int(index): item_id
                for index, item_id in cards[card_id]["ext"]["hitIds"].items()
            }
            self.assertEqual(scene_hit_ids(card_id), hit_ids)


from PIL import Image, ImageDraw

from asset_gen.scenes import SCENE_DRAWERS
from asset_gen.scenes.playground import (
    CONTACT_SHADOW,
    GRASS,
    INK,
    PATH,
    RED,
    RED_DARK,
    SAND,
    SHIRT_KEEPER,
    SHIRT_KID,
    SHIRT_PARENT,
    TREE_LEAF,
    TREE_LEAF_DARK,
    TREE_PLACEMENTS,
    WOOD,
    WOOD_DARK,
    _inner_frame,
    _tree_geometry,
    paint_playground_backdrop,
    paint_playground_trees,
)


class SceneDrawerTests(unittest.TestCase):
    def test_every_layout_item_has_a_drawer(self):
        for card_id in ("card_scene_01", "card_scene_02"):
            missing = [item_id for item_id in scene_hit_ids(card_id).values() if item_id not in SCENE_DRAWERS]
            self.assertEqual(missing, [])

    def test_each_drawer_paints_pixels(self):
        image = Image.new("RGB", (200, 200), (246, 241, 231))
        draw = ImageDraw.Draw(image)
        before = image.tobytes()
        SCENE_DRAWERS["item_slide"](draw, (10, 10, 80, 80))
        self.assertNotEqual(image.tobytes(), before)

    def test_backdrop_paints_sky_and_ground(self):
        image = Image.new("RGB", (200, 200), (246, 241, 231))
        draw = ImageDraw.Draw(image)
        paint_playground_backdrop(draw, 200)
        self.assertNotEqual(image.getpixel((100, 20)), (246, 241, 231))
        self.assertNotEqual(image.getpixel((100, 180)), (246, 241, 231))

    def test_playground_tree_canopy_overlaps_trunk(self):
        leaf = {TREE_LEAF, TREE_LEAF_DARK}
        for size in (640, 750):
            image = Image.new("RGB", (size, size), (246, 241, 231))
            draw = ImageDraw.Draw(image)
            paint_playground_backdrop(draw, size)
            paint_playground_trees(draw, size)
            inner = _inner_frame(size)
            for cx, cy, scale in TREE_PLACEMENTS:
                geom = _tree_geometry(size, cx, cy, scale, inner)
                canopy_bottom = geom["canopy"][3]
                trunk_top = geom["trunk"][1]
                self.assertLess(
                    trunk_top,
                    canopy_bottom,
                    (size, cx, cy, scale, trunk_top, canopy_bottom),
                )
                x = int(round(size * cx))
                leaf_ys = []
                wood_ys = []
                for y in range(size):
                    pixel = image.getpixel((x, y))
                    if pixel in leaf:
                        leaf_ys.append(y)
                    elif pixel == WOOD:
                        wood_ys.append(y)
                self.assertTrue(leaf_ys, (size, cx, cy, scale, "canopy"))
                self.assertTrue(wood_ys, (size, cx, cy, scale, "trunk"))
                painted_canopy_bottom = max(leaf_ys)
                painted_trunk_top = min(wood_ys)
                grass_gap = [
                    y
                    for y in range(painted_canopy_bottom + 1, painted_trunk_top)
                    if image.getpixel((x, y)) == GRASS
                ]
                self.assertEqual(grass_gap, [], (size, cx, cy, scale, grass_gap))
                self.assertLessEqual(
                    painted_trunk_top,
                    painted_canopy_bottom + max(3, int(size * 0.006)),
                    (size, cx, cy, scale, painted_canopy_bottom, painted_trunk_top),
                )

    def test_playground_trees_follow_the_elevated_camera(self):
        size = 750
        image = Image.new("RGB", (size, size), (246, 241, 231))
        draw = ImageDraw.Draw(image)
        paint_playground_backdrop(draw, size)
        paint_playground_trees(draw, size)
        inner = _inner_frame(size)
        for cx, cy, scale in TREE_PLACEMENTS:
            geom = _tree_geometry(size, cx, cy, scale, inner)
            x0 = int(geom["canopy"][0]) - 10
            x1 = int(geom["canopy"][2]) + 12
            y0 = int(geom["canopy"][1]) - 4
            y1 = int(geom["trunk"][3]) + 18
            lit = []
            shade = []
            wood = []
            wood_side = []
            shadow = []
            for y in range(max(0, y0), min(size, y1)):
                for x in range(max(0, x0), min(size, x1)):
                    pixel = image.getpixel((x, y))
                    if pixel == TREE_LEAF:
                        lit.append((x, y))
                    elif pixel == TREE_LEAF_DARK:
                        shade.append((x, y))
                    elif pixel == WOOD:
                        wood.append((x, y))
                    elif pixel == WOOD_DARK:
                        wood_side.append((x, y))
                    elif pixel == CONTACT_SHADOW:
                        shadow.append((x, y))
            self.assertTrue(lit, (cx, "lit canopy"))
            self.assertTrue(shade, (cx, "canopy volume"))
            lit_y = sum(y for _, y in lit) / len(lit)
            shade_y = sum(y for _, y in shade) / len(shade)
            self.assertLess(lit_y, shade_y - 2, (cx, lit_y, shade_y))
            canopy_w = max(x for x, _ in lit + shade) - min(x for x, _ in lit + shade) + 1
            canopy_h = max(y for _, y in lit + shade) - min(y for _, y in lit + shade) + 1
            self.assertGreater(canopy_w / canopy_h, 1.12, (cx, canopy_w, canopy_h))
            self.assertTrue(wood, (cx, "trunk front"))
            self.assertGreater(len(wood_side), 18, (cx, len(wood_side)))
            wood_right = max(x for x, _ in wood)
            side_right = max(x for x, _ in wood_side)
            self.assertGreaterEqual(side_right, wood_right, (cx, wood_right, side_right))
            self.assertGreater(len(shadow), 20, (cx, len(shadow)))
            shadow_y = sum(y for _, y in shadow) / len(shadow)
            trunk_bottom = max(y for _, y in wood + wood_side)
            self.assertGreater(shadow_y, trunk_bottom - 6, (cx, shadow_y, trunk_bottom))

    def test_playground_tree_canopy_silhouette_is_a_three_quarter_volume(self):
        # Clover lobes facing the camera leave interior circle seams and a
        # scalloped top. A 3/4 canopy is one top mass over a side wall.
        leaf = {TREE_LEAF, TREE_LEAF_DARK}
        for size in (640, 750):
            image = Image.new("RGB", (size, size), (246, 241, 231))
            draw = ImageDraw.Draw(image)
            paint_playground_backdrop(draw, size)
            paint_playground_trees(draw, size)
            inner = _inner_frame(size)
            for cx, cy, scale in TREE_PLACEMENTS:
                geom = _tree_geometry(size, cx, cy, scale, inner)
                x0 = int(geom["canopy"][0]) - 16
                x1 = int(geom["canopy"][2]) + 20
                y0 = int(geom["canopy"][1]) - 8
                y1 = int(geom["canopy"][3]) + 10
                canopy = []
                for y in range(max(0, y0), min(size, y1)):
                    for x in range(max(0, x0), min(size, x1)):
                        if image.getpixel((x, y)) in leaf:
                            canopy.append((x, y))
                self.assertTrue(canopy, (size, cx, "canopy"))
                left = min(x for x, _ in canopy)
                right = max(x for x, _ in canopy)
                top = min(y for _, y in canopy)
                bottom = max(y for _, y in canopy)
                seam_reach = max(4, int(size * 0.008))
                interior_seams = 0
                for y in range(top, bottom + 1):
                    for x in range(left, right + 1):
                        if image.getpixel((x, y)) != INK:
                            continue
                        left_leaf = any(
                            image.getpixel((x - d, y)) in leaf
                            for d in range(1, seam_reach + 1)
                            if x - d >= 0
                        )
                        right_leaf = any(
                            image.getpixel((x + d, y)) in leaf
                            for d in range(1, seam_reach + 1)
                            if x + d < size
                        )
                        if left_leaf and right_leaf:
                            interior_seams += 1
                self.assertLess(
                    interior_seams,
                    48,
                    (size, cx, "clover lobe seams", interior_seams),
                )
                top_by_x = {}
                for x, y in canopy:
                    top_by_x[x] = min(top_by_x.get(x, y), y)
                xs = sorted(top_by_x)
                seq = [top_by_x[x] for x in xs]
                peaks = []
                i = 1
                while i < len(seq) - 1:
                    if seq[i] <= seq[i - 1] and seq[i] <= seq[i + 1] and (
                        seq[i] < seq[i - 1] or seq[i] < seq[i + 1]
                    ):
                        j = i
                        while j + 1 < len(seq) and seq[j + 1] == seq[i]:
                            j += 1
                        left_base = max(seq[max(0, i - 10) : i]) if i else seq[i]
                        right_base = (
                            max(seq[j + 1 : min(len(seq), j + 11)])
                            if j + 1 < len(seq)
                            else seq[j]
                        )
                        prominence = min(left_base, right_base) - seq[i]
                        if prominence >= 3:
                            peaks.append((xs[i], seq[i], prominence))
                        i = j
                    i += 1
                self.assertLessEqual(
                    len(peaks),
                    1,
                    (size, cx, "scalloped clover top", peaks),
                )
                canopy_h = bottom - top + 1
                canopy_w = right - left + 1
                top_band = top + max(1, int(canopy_h * 0.22))
                top_band_w = 0
                lit_top = 0
                shade_top = 0
                for y in range(top, top_band + 1):
                    row = [x for x, yy in canopy if yy == y]
                    if row:
                        top_band_w = max(top_band_w, max(row) - min(row) + 1)
                    for x in range(left, right + 1):
                        pixel = image.getpixel((x, y))
                        if pixel == TREE_LEAF:
                            lit_top += 1
                        elif pixel == TREE_LEAF_DARK:
                            shade_top += 1
                self.assertGreater(
                    top_band_w / canopy_w,
                    0.78,
                    (size, cx, "top plane width", top_band_w, canopy_w),
                )
                self.assertGreater(
                    lit_top,
                    shade_top * 3,
                    (size, cx, "lit top mass", lit_top, shade_top),
                )
                wall_top = top + int(canopy_h * 0.58)
                shade_wall = 0
                lit_wall = 0
                for y in range(wall_top, bottom + 1):
                    for x in range(left, right + 1):
                        pixel = image.getpixel((x, y))
                        if pixel == TREE_LEAF_DARK:
                            shade_wall += 1
                        elif pixel == TREE_LEAF:
                            lit_wall += 1
                self.assertGreater(
                    shade_wall,
                    40 if size == 750 else 28,
                    (size, cx, "side wall", shade_wall),
                )
                self.assertGreater(
                    shade_wall,
                    lit_wall,
                    (size, cx, "darker side wall", shade_wall, lit_wall),
                )


from asset_gen.cards_loader import load_cards
from asset_gen.colors import COVER_SIZE, MAIN_SIZE, PAPER
from asset_gen.paths import cards_path
from asset_gen.render import draw_frame, draw_scene_cover, draw_scene_main, render_canvas


def _scene_card(card_id):
    return {
        "cardId": card_id,
        "category": "Scenes",
        "items": [{"id": item_id} for item_id in scene_hit_ids(card_id).values()],
    }


def _backdrop_only(size):
    def paint(draw, canvas_size):
        paint_playground_backdrop(draw, canvas_size)
        draw_frame(draw, canvas_size)

    return render_canvas(size, paint)


class SceneRenderTests(unittest.TestCase):
    def test_scene_main_is_square_and_not_blank(self):
        image = draw_scene_main(_scene_card("card_scene_01"))
        self.assertEqual(image.size, (750, 750))
        self.assertNotEqual(image.getpixel((40, 40)), image.getpixel((375, 700)))

    def test_both_cards_render_at_main_and_cover_size(self):
        for card_id in ("card_scene_01", "card_scene_02"):
            card = _scene_card(card_id)
            main = draw_scene_main(card)
            cover = draw_scene_cover(card)
            self.assertEqual(main.size, (MAIN_SIZE, MAIN_SIZE))
            self.assertEqual(cover.size, (COVER_SIZE, COVER_SIZE))
            self.assertEqual(main.getpixel((2, 2)), PAPER)
            self.assertEqual(cover.getpixel((2, 2)), PAPER)

    def test_each_hotspot_differs_from_backdrop_only(self):
        for card_id in ("card_scene_01", "card_scene_02"):
            card = _scene_card(card_id)
            hit = compose_scene_hitmap(card_id)
            ids = scene_hit_ids(card_id)
            present = set(hit.getdata())
            for index, item_id in ids.items():
                if item_id in BACKGROUND_IDS:
                    continue
                self.assertIn(index, present, (card_id, item_id))
            main = draw_scene_main(card)
            backdrop = _backdrop_only(MAIN_SIZE)
            self.assertNotEqual(main.tobytes(), backdrop.tobytes(), card_id)

    def test_scene_hotspots_match_learnenglish_cards(self):
        cards = {card["cardId"]: card for card in load_cards(cards_path())}
        for card_id in ("card_scene_01", "card_scene_02"):
            card = cards[card_id]
            expected = {
                int(index): item_id
                for index, item_id in card["ext"]["hitIds"].items()
            }
            self.assertEqual(scene_hit_ids(card_id), expected, card_id)
            catalog_ids = [item["id"] for item in card["items"]]
            self.assertEqual(list(expected.values()), catalog_ids, card_id)
            for item in card["items"]:
                self.assertIsNone(item.get("hotspot"), item["id"])

    def test_layer_compose_matches_paint_scene(self):
        from asset_gen.scenes.compose import paint_scene
        from asset_gen.scenes.layers import paint_scene_from_layers
        from PIL import Image, ImageDraw

        for card_id in ("card_scene_01", "card_scene_02"):
            left = Image.new("RGB", (300, 300), (246, 241, 231))
            right = Image.new("RGB", (300, 300), (246, 241, 231))
            paint_scene(ImageDraw.Draw(left), 300, card_id)
            paint_scene_from_layers(ImageDraw.Draw(right), 300, card_id)
            self.assertEqual(left.tobytes(), right.tobytes())


from asset_gen.scenes.layout import SCENE_PLACEMENTS, placement_box
from asset_gen.scenes.compose import paint_scene
from asset_gen.scenes.camera import CAMERA, project_ground
from asset_gen.scenes.playground import paint_playground_backdrop, GRASS, PATH, SKY, HORIZON


class ScenePlacementTests(unittest.TestCase):
    def test_every_scene_item_has_a_placement(self):
        self.assertEqual(set(SCENE_PLACEMENTS["card_scene_01"]), {
            "item_slide", "item_climbing_frame", "item_swing", "item_seesaw",
            "item_sandpit", "item_spring_rider", "item_kid", "item_kid_slide",
            "item_kid_swing", "item_parent",
            "item_tree", "item_tree_02", "item_cloud", "item_cloud_02",
            "item_grass", "item_sky",
        })
        self.assertEqual(set(SCENE_PLACEMENTS["card_scene_02"]), {
            "item_carousel", "item_roller_coaster",
            "item_spring_rider_02",
            "item_playground_keeper", "item_kid_02", "item_parent_02",
            "item_tree_03", "item_tree_04", "item_cloud_03", "item_cloud_04",
            "item_grass_02", "item_sky_02",
        })

    def test_foreground_objects_are_larger_than_background_objects(self):
        card = SCENE_PLACEMENTS["card_scene_01"]
        self.assertGreater(card["item_slide"]["scale"], card["item_climbing_frame"]["scale"])
        self.assertGreater(card["item_kid"]["base"], card["item_slide"]["base"])

    def test_measured_hotspots_cover_every_item(self):
        for card_id in ("card_scene_01", "card_scene_02"):
            hit = compose_scene_hitmap(card_id)
            ids = scene_hit_ids(card_id)
            present = set(hit.getdata())
            self.assertEqual(set(ids.values()), set(SCENE_PLACEMENTS[card_id]))
            for index, item_id in ids.items():
                self.assertIn(index, present, (card_id, item_id))

    def _composed(self, card_id, size=750):
        image = Image.new("RGB", (size, size), PAPER)
        paint_scene(ImageDraw.Draw(image), size, card_id)
        return image

    def test_grass_and_sky_are_measured_from_the_composed_scene(self):
        size = 750
        cases = (
            ("card_scene_01", "item_sky", "item_grass"),
            ("card_scene_02", "item_sky_02", "item_grass_02"),
        )
        for card_id, sky_id, grass_id in cases:
            image = self._composed(card_id, size)
            hit = compose_scene_hitmap(card_id, size)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            sky_index = ids[sky_id]
            grass_index = ids[grass_id]
            sky_hits = 0
            grass_hits = 0
            sky_pixels = 0
            sky_covered = 0
            px = image.load()
            for y in range(size):
                for x in range(size):
                    color = px[x, y]
                    index = hit.getpixel((x, y))
                    if color == SKY:
                        sky_pixels += 1
                        if index == sky_index:
                            sky_covered += 1
                            sky_hits += 1
                    if index == grass_index:
                        grass_hits += 1
            self.assertGreater(sky_hits, 1000, (card_id, sky_hits))
            self.assertGreater(grass_hits, 1000, (card_id, grass_hits))
            self.assertEqual(hit.getpixel((375, 520)), 0, card_id)
            self.assertGreater(sky_covered / sky_pixels, 0.70, (card_id, sky_covered, sky_pixels))

    def test_sky_box_does_not_include_the_first_grass_row(self):
        size = 750
        first_grass_row = int(HORIZON * size)
        cases = (
            ("card_scene_01", "item_sky", "item_grass"),
            ("card_scene_02", "item_sky_02", "item_grass_02"),
        )
        for card_id, sky_id, grass_id in cases:
            image = self._composed(card_id, size)
            hit = compose_scene_hitmap(card_id, size)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            grass_in_sky = [
                (x, y)
                for y in range(size)
                for x in range(size)
                if image.getpixel((x, y)) == GRASS
                and hit.getpixel((x, y)) == ids[sky_id]
            ]
            self.assertEqual(grass_in_sky, [], (card_id, sky_id, grass_in_sky[:8]))
            horizon_hits = [
                x
                for x in range(size)
                if image.getpixel((x, first_grass_row)) == GRASS
                and hit.getpixel((x, first_grass_row)) == ids[sky_id]
            ]
            self.assertEqual(horizon_hits, [], (card_id, sky_id, first_grass_row))
            self.assertEqual(hit.getpixel((150, first_grass_row + 2)), ids[grass_id])

    def test_exposed_grass_taps_cover_a_tappable_lawn(self):
        size = 750
        samples = {
            "far": (450, 250),
            "left": (int(size * 0.07), int(size * 0.67)),
            "right": (int(size * 0.93), int(size * 0.67)),
            "bottom": (int(size * 0.50), int(size * 0.95)),
        }
        for card_id, grass_ids in CARD_GRASS_IDS.items():
            grass_id = grass_ids[0]
            image = self._composed(card_id, size)
            hit = compose_scene_hitmap(card_id, size)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            grass = ids[grass_id]
            px = image.load()
            for name, (x, y) in samples.items():
                self.assertEqual(px[x, y], GRASS, (card_id, name, (x, y), px[x, y]))
                self.assertEqual(hit.getpixel((x, y)), grass, (card_id, name, (x, y)))
            exposed = [
                (x, y)
                for y in range(size)
                for x in range(size)
                if px[x, y] == GRASS
            ]
            covered = [
                (x, y)
                for x, y in exposed
                if hit.getpixel((x, y)) == grass
            ]
            self.assertGreaterEqual(
                len(covered) / len(exposed),
                0.85,
                (card_id, len(covered), len(exposed)),
            )

    def test_shoulder_grass_taps_beside_the_oval_select_grass(self):
        size = 750
        samples = ((150, 390), (600, 390), (150, 640), (600, 640))
        for card_id, grass_ids in CARD_GRASS_IDS.items():
            grass_id = grass_ids[0]
            image = self._composed(card_id, size)
            hit = compose_scene_hitmap(card_id, size)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            grass = ids[grass_id]
            px = image.load()
            for x, y in samples:
                self.assertEqual(px[x, y], GRASS, (card_id, (x, y), px[x, y]))
                self.assertEqual(hit.getpixel((x, y)), grass, (card_id, (x, y)))

    def test_split_ride_boxes_cover_the_drawn_ride_and_leave_the_grass_corner(self):
        size = 750
        corner = (150, 390)
        for card_id, ride_id in RIDE_IDS.items():
            grass_id = CARD_GRASS_IDS[card_id][0]
            image = self._composed(card_id, size)
            layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            SCENE_DRAWERS[ride_id](
                ImageDraw.Draw(layer),
                placement_box(SCENE_PLACEMENTS[card_id][ride_id], size),
            )
            layer_px = layer.load()
            ride_pixels = [
                (x, y)
                for y in range(size)
                for x in range(size)
                if layer_px[x, y][3] > 0
            ]
            self.assertGreater(len(ride_pixels), 400, (card_id, len(ride_pixels)))
            composed_px = image.load()
            visible_ride = [
                (x, y)
                for x, y in ride_pixels
                if composed_px[x, y] == layer_px[x, y][:3]
            ]
            self.assertGreater(len(visible_ride), 400, (card_id, len(visible_ride)))
            hit = compose_scene_hitmap(card_id, size)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            self.assertEqual(hit.getpixel(corner), ids[grass_id], (card_id, corner))
            ride_taps = sum(
                1 for x, y in visible_ride if hit.getpixel((x, y)) == ids[ride_id]
            )
            self.assertGreater(ride_taps, 80, (card_id, ride_taps))

    def test_tan_path_taps_do_not_select_grass(self):
        size = 750
        for card_id, grass_ids in CARD_GRASS_IDS.items():
            grass_id = grass_ids[0]
            image = self._composed(card_id, size)
            hit = compose_scene_hitmap(card_id, size)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            px = image.load()
            path_pixels = [
                (x, y)
                for y in range(0, size, 3)
                for x in range(0, size, 3)
                if px[x, y] == PATH
            ]
            self.assertGreater(len(path_pixels), 200, (card_id, len(path_pixels)))
            self.assertEqual(hit.getpixel((375, 520)), 0, card_id)
            grass_hits = [
                (x, y)
                for x, y in path_pixels
                if hit.getpixel((x, y)) == ids[grass_id]
            ]
            self.assertLess(
                len(grass_hits) / len(path_pixels),
                0.05,
                (card_id, grass_hits[:8], len(grass_hits), len(path_pixels)),
            )


class SceneComposeTests(unittest.TestCase):
    def _assert_shared_park_ground(self, card_id, grass_xy, path_xy):
        image = Image.new("RGB", (750, 750), PAPER)
        draw = ImageDraw.Draw(image)
        paint_scene(draw, 750, card_id)
        self.assertEqual(image.getpixel(grass_xy), GRASS, (card_id, grass_xy))
        self.assertEqual(image.getpixel(path_xy), PATH, (card_id, path_xy))
        inner = int(_inner_frame(750)) + 2
        paper_hits = [
            (x, y)
            for y in range(inner, 750 - inner, 5)
            for x in range(inner, 750 - inner, 5)
            if image.getpixel((x, y)) == PAPER
        ]
        self.assertEqual(paper_hits, [], card_id)

    def test_paint_scene_uses_shared_ground_not_object_panels(self):
        # Empty park pixels must be real grass or path, not paper or object panels.
        self._assert_shared_park_ground("card_scene_01", (375, 340), (300, 500))
        self._assert_shared_park_ground("card_scene_02", (375, 340), (375, 520))

    def test_background_and_foreground_objects_both_paint(self):
        image = Image.new("RGB", (750, 750), PAPER)
        draw = ImageDraw.Draw(image)
        paint_scene(draw, 750, "card_scene_01")
        slide = placement_box(SCENE_PLACEMENTS["card_scene_01"]["item_slide"], 750)
        frame = placement_box(SCENE_PLACEMENTS["card_scene_01"]["item_climbing_frame"], 750)
        self.assertNotEqual(image.getpixel((int(slide[0] + slide[2] / 2), int(slide[1] + slide[3] / 2))), PAPER)
        self.assertNotEqual(image.getpixel((int(frame[0] + frame[2] / 2), int(frame[1] + frame[3] / 2))), PAPER)

        image = Image.new("RGB", (750, 750), PAPER)
        draw = ImageDraw.Draw(image)
        paint_scene(draw, 750, "card_scene_02")
        coaster = placement_box(SCENE_PLACEMENTS["card_scene_02"]["item_roller_coaster"], 750)
        carousel = placement_box(SCENE_PLACEMENTS["card_scene_02"]["item_carousel"], 750)
        self.assertNotEqual(image.getpixel((int(coaster[0] + coaster[2] / 2), int(coaster[1] + coaster[3] / 2))), PAPER)
        self.assertNotEqual(image.getpixel((int(carousel[0] + carousel[2] / 2), int(carousel[1] + carousel[3] / 2))), PAPER)

    def test_paint_scene_sorts_trees_and_objects_by_projected_ground(self):
        import inspect
        from asset_gen.scenes import compose as compose_mod

        from asset_gen.scenes import layers as layers_mod

        source = inspect.getsource(layers_mod.compose_scene_layers)
        self.assertIn("SCENE_PLACEMENTS", source)
        self.assertIn("SCENE_DRAWERS", inspect.getsource(layers_mod))
        self.assertNotIn("TREE_PLACEMENTS", source)
        self.assertIn("paint_scene_from_layers", inspect.getsource(compose_mod.paint_scene))
        tree_base = SCENE_PLACEMENTS["card_scene_01"]["item_tree"]["base"]
        climbing_base = SCENE_PLACEMENTS["card_scene_01"]["item_climbing_frame"]["base"]
        self.assertLess(tree_base, climbing_base, (tree_base, climbing_base))
        slide_base = SCENE_PLACEMENTS["card_scene_01"]["item_slide"]["base"]
        self.assertGreater(slide_base, tree_base, (slide_base, tree_base))
        cloud_base = SCENE_PLACEMENTS["card_scene_01"]["item_cloud"]["base"]
        self.assertLess(cloud_base, tree_base, (cloud_base, tree_base))

    def test_slide_hotspot_does_not_cover_the_left_tree(self):
        from asset_gen.scenes.playground import TREE_LEAF, TREE_LEAF_DARK

        size = 750
        image = Image.new("RGB", (size, size), PAPER)
        paint_scene(ImageDraw.Draw(image), size, "card_scene_01")
        hit = compose_scene_hitmap("card_scene_01", size)
        ids = {item_id: index for index, item_id in scene_hit_ids("card_scene_01").items()}
        tree_pixels = []
        px = image.load()
        tree_colors = {TREE_LEAF, TREE_LEAF_DARK, WOOD, WOOD_DARK}
        for y in range(size):
            for x in range(int(size * 0.16)):
                if px[x, y] in tree_colors:
                    tree_pixels.append((x, y))
        self.assertGreater(len(tree_pixels), 200, len(tree_pixels))
        covered = [
            (x, y)
            for x, y in tree_pixels
            if hit.getpixel((x, y)) == ids["item_slide"]
        ]
        self.assertEqual(covered, [], covered[:8])
        self.assertLess(SCENE_PLACEMENTS["card_scene_01"]["item_tree"]["cx"], 0.20)

    def test_equipment_hotspots_do_not_cover_tree_pixels(self):
        from asset_gen.scenes.playground import (
            TREE_LEAF,
            TREE_LEAF_DARK,
            WOOD,
            WOOD_DARK,
            paint_playground_backdrop,
        )

        size = 750
        tree_colors = {TREE_LEAF, TREE_LEAF_DARK, WOOD, WOOD_DARK}
        tree_ids = {
            "card_scene_01": ("item_tree", "item_tree_02"),
            "card_scene_02": ("item_tree_03", "item_tree_04"),
        }
        for card_id in ("card_scene_01", "card_scene_02"):
            trees = Image.new("RGB", (size, size), PAPER)
            tree_draw = ImageDraw.Draw(trees)
            paint_playground_backdrop(tree_draw, size)
            for item_id in tree_ids[card_id]:
                SCENE_DRAWERS[item_id](
                    tree_draw,
                    placement_box(SCENE_PLACEMENTS[card_id][item_id], size),
                )
            composed = Image.new("RGB", (size, size), PAPER)
            paint_scene(ImageDraw.Draw(composed), size, card_id)
            tree_px = trees.load()
            composed_px = composed.load()
            visible_tree = [
                (x, y)
                for y in range(size)
                for x in range(size)
                if tree_px[x, y] in tree_colors and composed_px[x, y] == tree_px[x, y]
            ]
            self.assertGreater(len(visible_tree), 400, (card_id, len(visible_tree)))
            hit = compose_scene_hitmap(card_id, size)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            equipment_indexes = {ids[item_id] for item_id in EQUIPMENT if item_id in ids}
            covered = [
                (x, y)
                for x, y in visible_tree
                if hit.getpixel((x, y)) in equipment_indexes
            ]
            self.assertEqual(covered, [], (card_id, covered[:8]))

    def _scene_layer(self, item_id, card_id, size):
        image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        SCENE_DRAWERS[item_id](
            ImageDraw.Draw(image),
            placement_box(SCENE_PLACEMENTS[card_id][item_id], size),
        )
        return image

    def test_exposed_equipment_outside_kid_selects_the_equipment(self):
        size = 750
        cases = (
            ("card_scene_01", "item_kid", "item_sandpit"),
            ("card_scene_01", "item_kid_slide", "item_slide"),
            ("card_scene_01", "item_kid_swing", "item_swing"),
            ("card_scene_02", "item_kid_02", "item_carousel"),
        )
        for card_id, kid_id, equip_id in cases:
            composed = Image.new("RGB", (size, size), PAPER)
            paint_scene(ImageDraw.Draw(composed), size, card_id)
            kid = self._scene_layer(kid_id, card_id, size)
            equip = self._scene_layer(equip_id, card_id, size)
            composed_px = composed.load()
            kid_px = kid.load()
            equip_px = equip.load()
            kid_silhouette = set()
            visible_kid = []
            exposed = []
            for y in range(size):
                for x in range(size):
                    kid_pixel = kid_px[x, y]
                    if kid_pixel[3] > 0:
                        kid_silhouette.add((x, y))
                        if composed_px[x, y] == kid_pixel[:3]:
                            visible_kid.append((x, y))
                    equip_pixel = equip_px[x, y]
                    if equip_pixel[3] == 0:
                        continue
                    if (x, y) in kid_silhouette:
                        continue
                    if composed_px[x, y] != equip_pixel[:3]:
                        continue
                    exposed.append((x, y))
            self.assertGreater(len(visible_kid), 400, (card_id, len(visible_kid)))
            self.assertGreater(len(exposed), 400, (card_id, len(exposed)))
            hit = compose_scene_hitmap(card_id, size)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            missed_kid = [
                (x, y)
                for x, y in visible_kid
                if hit.getpixel((x, y)) != ids[kid_id]
            ]
            self.assertLess(
                len(missed_kid) / len(visible_kid),
                0.20,
                (card_id, "kid tap", missed_kid[:8], len(missed_kid), len(visible_kid)),
            )
            ride_index = ids[equip_id]
            stolen = [
                (x, y)
                for x, y in exposed
                if hit.getpixel((x, y)) != ride_index
            ]
            self.assertLess(
                len(stolen) / len(exposed),
                0.20,
                (card_id, equip_id, stolen[:8], len(stolen), len(exposed)),
            )


class SceneCameraTests(unittest.TestCase):
    def test_camera_is_elevated_three_quarter(self):
        self.assertEqual(CAMERA, "elevated_three_quarter")

    def test_ground_projection_moves_near_points_down(self):
        far = project_ground(0.50, 0.40, 750)
        near = project_ground(0.50, 0.90, 750)
        self.assertGreater(near[1], far[1])

    def test_play_yard_is_not_only_horizontal_bands(self):
        image = Image.new("RGB", (750, 750), (246, 241, 231))
        draw = ImageDraw.Draw(image)
        paint_playground_backdrop(draw, 750)
        self.assertEqual(image.getpixel((80, 80)), SKY)
        self.assertEqual(image.getpixel((375, 520)), PATH)
        left_edge = image.getpixel((70, 520))
        self.assertEqual(left_edge, GRASS)

    def test_nearer_yard_trees_are_larger_than_farther_trees(self):
        inner = _inner_frame(750)
        far = _tree_geometry(750, 0.12, 0.36, 1.0, inner)
        near = _tree_geometry(750, 0.12, 0.78, 1.0, inner)
        self.assertGreater(near["canopy_r"], far["canopy_r"])


class SceneFacilityCameraTests(unittest.TestCase):
    def test_seesaw_has_board_and_fulcrum(self):
        image = Image.new("RGB", (220, 220), PAPER)
        SCENE_DRAWERS["item_seesaw"](ImageDraw.Draw(image), (10, 10, 210, 210))
        self.assertGreater(image.getbbox()[2] - image.getbbox()[0], 80)

    def test_slide_has_chute_and_ladder(self):
        image = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
        SCENE_DRAWERS["item_slide"](ImageDraw.Draw(image), (10, 10, 210, 210))
        reds = sum(1 for px in image.getdata() if px[0] > 160 and px[1] < 100)
        self.assertGreater(reds, 80)

    def test_seesaw_seats_read_at_card_scale(self):
        image = Image.new("RGBA", (750, 750), (0, 0, 0, 0))
        SCENE_DRAWERS["item_seesaw"](
            ImageDraw.Draw(image),
            placement_box(SCENE_PLACEMENTS["card_scene_01"]["item_seesaw"], 750),
        )
        red = blue = 0
        px = image.load()
        for y in range(750):
            for x in range(750):
                pixel = px[x, y]
                if pixel[3] == 0:
                    continue
                if pixel[0] > 180 and pixel[1] < 110 and pixel[2] < 90:
                    red += 1
                elif pixel[2] > 150 and pixel[0] < 90 and 80 < pixel[1] < 160:
                    blue += 1
        self.assertGreater(red, 40, red)
        self.assertGreater(blue, 40, blue)

    def test_swing_chains_and_seat_stay_visible(self):
        image = self._paint("item_swing")
        seat = chains = 0
        px = image.load()
        width, height = image.size
        for y in range(height):
            for x in range(width):
                pixel = px[x, y]
                if pixel[3] == 0:
                    continue
                if pixel[0] > 90 and pixel[1] < 140 and pixel[2] < 90 and pixel[0] > pixel[2] + 20:
                    seat += 1
                if pixel[0] < 50 and pixel[1] < 50 and pixel[2] < 50:
                    chains += 1
        self.assertGreater(seat, 280, seat)
        self.assertGreater(chains, 280, chains)

    def test_roller_coaster_cars_read_as_cars(self):
        image = self._paint("item_roller_coaster")
        cars = {
            "red": self._pixels(image, lambda p: p[3] > 0 and p[0] > 190 and p[1] < 100 and p[2] < 90),
            "yellow": self._pixels(image, lambda p: p[3] > 0 and p[0] > 210 and p[1] > 160 and p[2] < 100),
            "blue": self._pixels(image, lambda p: p[3] > 0 and p[2] > 150 and p[0] < 90 and 80 < p[1] < 160),
        }
        for name, hits in cars.items():
            self.assertGreater(len(hits), 110, (name, len(hits)))
            xs = [x for x, _ in hits]
            ys = [y for _, y in hits]
            self.assertGreaterEqual(max(ys) - min(ys) + 1, 14, (name, max(ys) - min(ys) + 1))
            self.assertGreaterEqual(max(xs) - min(xs) + 1, 16, (name, max(xs) - min(xs) + 1))

    def _paint(self, item_id):
        image = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
        SCENE_DRAWERS[item_id](ImageDraw.Draw(image), (20, 20, 200, 200))
        return image

    def _bounds(self, item_id):
        return self._paint(item_id).getchannel("A").getbbox()

    def _row_span(self, image, y, left, right):
        xs = [x for x in range(left, right) if image.getpixel((x, y))[3] > 0]
        if not xs:
            return 0
        return max(xs) - min(xs) + 1

    def test_sandpit_reads_as_a_ground_pit(self):
        left, top, right, bottom = self._bounds("item_sandpit")
        self.assertGreater((right - left) / (bottom - top), 1.35)

    def test_sandpit_is_an_ellipse_not_a_standing_box(self):
        image = self._paint("item_sandpit")
        left, top, right, bottom = image.getchannel("A").getbbox()
        inset_x = max(2, int((right - left) * 0.08))
        inset_y = max(2, int((bottom - top) * 0.08))
        corners = (
            (left + inset_x, top + inset_y),
            (right - inset_x - 1, top + inset_y),
            (left + inset_x, bottom - inset_y - 1),
            (right - inset_x - 1, bottom - inset_y - 1),
        )
        opaque = [point for point in corners if image.getpixel(point)[3] > 0]
        self.assertEqual(opaque, [])
        self.assertLess(bottom - top, 58)

    def test_swing_and_slide_keep_depth(self):
        swing = self._bounds("item_swing")
        slide = self._bounds("item_slide")
        self.assertGreater(swing[2] - swing[0], 80)
        self.assertGreater(slide[2] - slide[0], 90)

    def test_climbing_frame_shows_a_side_bay(self):
        left, top, right, bottom = self._bounds("item_climbing_frame")
        self.assertGreater(right - left, 100)

    def test_carousel_canopy_is_an_oval_not_a_triangle(self):
        image = self._paint("item_carousel")
        left, top, right, bottom = image.getchannel("A").getbbox()
        y = top + max(2, int((bottom - top) * 0.08))
        self.assertGreater(self._row_span(image, y, left, right), 36)

    def _pixels(self, image, pred):
        hits = []
        px = image.load()
        width, height = image.size
        for y in range(height):
            for x in range(width):
                if pred(px[x, y]):
                    hits.append((x, y))
        return hits

    def _max_run(self, hits, axis="x"):
        groups = {}
        for x, y in hits:
            key = y if axis == "x" else x
            val = x if axis == "x" else y
            groups.setdefault(key, []).append(val)
        best = 0
        for vals in groups.values():
            vals.sort()
            run = local = 1 if vals else 0
            for a, b in zip(vals, vals[1:]):
                if b == a + 1:
                    local += 1
                    run = max(run, local)
                else:
                    local = 1
            best = max(best, run)
        return best

    def _metalish(self, pixel):
        r, g, b, a = pixel
        return a > 0 and 50 < r < 120 and 70 < g < 140 and 80 < b < 160

    def _foot_clusters(self, image):
        bottoms = []
        px = image.load()
        width, height = image.size
        for x in range(width):
            ys = [y for y in range(height) if self._metalish(px[x, y])]
            if ys:
                bottoms.append((x, max(ys)))
        feet = []
        for x, y in bottoms:
            window = [yy for xx, yy in bottoms if abs(xx - x) <= 4]
            if y >= max(window) - 1 and y > 140:
                feet.append((x, y))
        clusters = []
        for x, y in feet:
            if not clusters or x - clusters[-1][-1][0] > 6:
                clusters.append([(x, y)])
            else:
                clusters[-1].append((x, y))
        packed = []
        for cluster in clusters:
            xs = [p[0] for p in cluster]
            ys = [p[1] for p in cluster]
            packed.append((min(xs), max(xs), max(ys)))
        return packed

    def _column_spans(self, hits):
        cols = {}
        for x, y in hits:
            cols.setdefault(x, []).append(y)
        spans = []
        for x, ys in cols.items():
            spans.append((x, max(ys) - min(ys) + 1))
        spans.sort()
        return spans

    def test_slide_chute_is_a_plane(self):
        image = self._paint("item_slide")
        top = self._pixels(
            image,
            lambda p: p[3] > 0 and p[0] > 190 and 50 < p[1] < 100 and p[2] < 90,
        )
        lip = self._pixels(
            image,
            lambda p: p[3] > 0 and 158 <= p[0] <= 178 and 42 <= p[1] <= 62 and 38 <= p[2] <= 58,
        )
        self.assertGreaterEqual(self._max_run(top, "x"), 16)
        self.assertGreater(len(lip), 80)
        lip_ys = [y for _, y in lip]
        self.assertGreaterEqual(max(lip_ys) - min(lip_ys) + 1, 12)

    def test_slide_chute_is_a_wide_slanted_plane(self):
        image = self._paint("item_slide")
        top = self._pixels(
            image,
            lambda p: p[3] > 0 and p[0] > 190 and 50 < p[1] < 100 and p[2] < 90,
        )
        spans = self._column_spans(top)
        self.assertTrue(spans)
        ordered = sorted(span for _, span in spans)
        median = ordered[len(ordered) // 2]
        self.assertGreaterEqual(median, 14, spans)
        xs = [x for x, _ in spans]
        mid = [(x, span) for x, span in spans if xs[len(xs) // 4] <= x <= xs[(3 * len(xs)) // 4]]
        thick = [span for _, span in mid if span >= 16]
        self.assertGreaterEqual(len(thick), 18, mid)

    def _horse_hits(self, image, pred):
        return self._pixels(image, pred)

    def _ink_clusters(self, image, hits, pad=3):
        if not hits:
            return []
        xs = [x for x, _ in hits]
        ys = [y for _, y in hits]
        left, right, top, bottom = min(xs), max(xs), min(ys), max(ys)
        ink = []
        px = image.load()
        width, height = image.size
        for y in range(max(0, top - pad), min(height, bottom + pad + 1)):
            for x in range(max(0, left - pad), min(width, right + pad + 1)):
                r, g, b, a = px[x, y]
                if a > 0 and r < 50 and g < 50 and b < 50:
                    ink.append((x, y))
        clusters = []
        for point in ink:
            placed = False
            for cluster in clusters:
                if any(abs(point[0] - qx) <= 2 and abs(point[1] - qy) <= 2 for qx, qy in cluster):
                    cluster.append(point)
                    placed = True
                    break
            if not placed:
                clusters.append([point])
        return [cluster for cluster in clusters if len(cluster) >= 2]

    def _assert_horse_is_three_quarter(self, image, hits, label):
        self.assertGreater(len(hits), 180, label)
        xs = [x for x, _ in hits]
        ys = [y for _, y in hits]
        left, right, top, bottom = min(xs), max(xs), min(ys), max(ys)
        width = right - left + 1
        height = bottom - top + 1
        self.assertGreaterEqual(height, 22, (label, width, height))
        self.assertGreater(height / width, 0.52, (label, width, height))
        eyes = self._ink_clusters(image, hits)
        self.assertGreaterEqual(len(eyes), 2, (label, eyes))
        cols = {}
        for x, y in hits:
            cols[x] = max(cols.get(x, 0), y)
        leg_bottoms = [y for y in cols.values() if y >= top + height * 0.50]
        self.assertTrue(leg_bottoms, label)
        near_feet = max(leg_bottoms)
        far_feet = min(leg_bottoms)
        self.assertGreaterEqual(near_feet - far_feet, 4, (label, far_feet, near_feet))
        eye_xs = [sum(p[0] for p in cluster) / len(cluster) for cluster in eyes]
        self.assertGreaterEqual(max(eye_xs) - min(eye_xs), 5, (label, eye_xs))

    def test_carousel_horses_are_three_quarter(self):
        image = self._paint("item_carousel")
        yellow = self._horse_hits(
            image,
            lambda p: p[3] > 0 and p[0] > 210 and p[1] > 160 and p[2] < 100,
        )
        canopy_bottom = max(
            y
            for y in range(image.size[1])
            for x in range(image.size[0])
            if image.getpixel((x, y))[3] > 0
            and image.getpixel((x, y))[0] > 190
            and image.getpixel((x, y))[1] < 100
            and image.getpixel((x, y))[2] < 90
        )
        yellow_horse = [point for point in yellow if point[1] > canopy_bottom - 2]
        blue_horse = self._horse_hits(
            image,
            lambda p: p[3] > 0 and p[2] > 150 and p[0] < 90 and 80 < p[1] < 160,
        )
        self._assert_horse_is_three_quarter(image, yellow_horse, "yellow")
        self._assert_horse_is_three_quarter(image, blue_horse, "blue")
        yellow_ys = [y for _, y in yellow_horse]
        self.assertGreater(min(yellow_ys), canopy_bottom - 8)
        self.assertGreater(max(yellow_ys) - min(yellow_ys) + 1, 22)

    def test_swing_near_legs_are_lower_and_wider(self):
        image = self._paint("item_swing")
        clusters = self._foot_clusters(image)
        self.assertGreaterEqual(len(clusters), 3)
        lowest = max(cluster[2] for cluster in clusters)
        near = [cluster for cluster in clusters if cluster[2] >= lowest - 6]
        far = [cluster for cluster in clusters if cluster[2] <= lowest - 12]
        self.assertTrue(near)
        self.assertTrue(far)
        self.assertGreater(min(cluster[2] for cluster in near), max(cluster[2] for cluster in far) + 10)
        near_span = max(cluster[1] for cluster in near) - min(cluster[0] for cluster in near) + 1
        far_span = max(cluster[1] for cluster in far) - min(cluster[0] for cluster in far) + 1
        self.assertGreater(near_span, far_span + 16)
        self.assertGreater(near_span, 80)

    def test_seesaw_board_is_seen_from_above_front(self):
        image = self._paint("item_seesaw")
        yellow = self._pixels(
            image,
            lambda p: p[3] > 0 and p[0] > 210 and p[1] > 160 and p[2] < 100,
        )
        wood = self._pixels(
            image,
            lambda p: p[3] > 0 and 150 <= p[0] <= 180 and 95 <= p[1] <= 125 and 50 <= p[2] <= 80,
        )
        red = self._pixels(
            image,
            lambda p: p[3] > 0 and p[0] > 180 and p[1] < 110 and p[2] < 90,
        )
        blue = self._pixels(
            image,
            lambda p: p[3] > 0 and p[2] > 150 and p[0] < 90 and 80 < p[1] < 160,
        )
        self.assertGreater(len(yellow), 200)
        yellow_left = min(x for x, _ in yellow)
        yellow_right = max(x for x, _ in yellow)
        yellow_top = min(y for _, y in yellow)
        yellow_bottom = max(y for _, y in yellow)
        yellow_w = yellow_right - yellow_left + 1
        yellow_h = yellow_bottom - yellow_top + 1
        # A table-like slab is nearly as deep as it is long. A seesaw board is long.
        self.assertGreater(yellow_w / yellow_h, 5.0, (yellow_w, yellow_h))
        self.assertLessEqual(self._max_run(yellow, "y"), 14, self._max_run(yellow, "y"))
        self.assertGreaterEqual(yellow_w, 90, yellow_w)
        # Top plane plus a thinner near lip, so this is not a private side icon.
        self.assertGreaterEqual(yellow_h, 10, yellow_h)
        lip = [point for point in wood if point[1] >= yellow_bottom - 6]
        self.assertGreater(len(lip), 24, len(lip))
        lip_h = max(y for _, y in lip) - min(y for _, y in lip) + 1
        self.assertGreaterEqual(lip_h, 4, lip_h)
        self.assertLess(lip_h, yellow_h, (lip_h, yellow_h))
        # Fulcrum sits under the board, not hidden inside a thick table lip.
        cx = (yellow_left + yellow_right) / 2
        fulcrum = [point for point in wood if abs(point[0] - cx) <= 16]
        self.assertGreater(len(fulcrum), 20, len(fulcrum))
        self.assertGreater(max(y for _, y in fulcrum), yellow_bottom + 8, (max(y for _, y in fulcrum), yellow_bottom))
        self.assertGreater(len(red), 12, len(red))
        self.assertGreater(len(blue), 12, len(blue))
        red_cx = sum(x for x, _ in red) / len(red)
        blue_cx = sum(x for x, _ in blue) / len(blue)
        self.assertLess(red_cx, cx - 20, (red_cx, cx))
        self.assertGreater(blue_cx, cx + 20, (blue_cx, cx))

    def test_carousel_canopy_shows_the_lit_top(self):
        image = self._paint("item_carousel")
        box = image.getchannel("A").getbbox()
        band_bottom = box[1] + int((box[3] - box[1]) * 0.30)
        canopy = []
        for y in range(box[1], band_bottom + 1):
            for x in range(box[0], box[2] + 1):
                pixel = image.getpixel((x, y))
                if pixel[3] == 0:
                    continue
                rgb = pixel[:3]
                if rgb[0] > 210 and rgb[1] > 160 and rgb[2] < 100:
                    continue
                if rgb in (RED, RED_DARK) or (rgb[0] > 140 and rgb[1] < 110 and rgb[2] < 90):
                    canopy.append((x, y, rgb))
        self.assertGreater(len(canopy), 400, len(canopy))
        xs = [x for x, _, _ in canopy]
        ys = [y for _, y, _ in canopy]
        left, right, top, bottom = min(xs), max(xs), min(ys), max(ys)
        cx = (left + right) / 2
        cy = (top + bottom) / 2
        rx = max((right - left) / 2, 1)
        ry = max((bottom - top) / 2, 1)
        interior_lit = interior_dark = rim_dark = 0
        for x, y, rgb in canopy:
            radius = (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** 0.5
            lit = rgb == RED or (rgb[0] > 190 and rgb[1] < 100)
            dark = rgb == RED_DARK or rgb[0] < 190
            if radius < 0.55:
                if lit:
                    interior_lit += 1
                elif dark:
                    interior_dark += 1
            elif radius > 0.82 and dark:
                rim_dark += 1
        self.assertGreater(interior_lit, interior_dark, (interior_lit, interior_dark))
        self.assertGreater(rim_dark, 40, rim_dark)
        self.assertGreater(interior_lit, 80, interior_lit)

    def _is_coaster_track(self, pixel):
        if pixel[3] == 0:
            return False
        rgb = pixel[:3]
        if rgb in (WOOD, WOOD_DARK):
            return True
        r, g, b = rgb
        return 50 < r < 120 and 70 < g < 140 and 80 < b < 160

    def test_roller_coaster_track_is_a_continuous_three_quarter_ribbon(self):
        import inspect
        from asset_gen.scenes import playground as playground_mod

        source = inspect.getsource(playground_mod.recipe_roller_coaster)
        helper = inspect.getsource(playground_mod._track_rails)
        joined = source + "\n" + helper
        self.assertNotIn("z - 0.14", joined)
        self.assertNotIn("z + 0.14", joined)
        self.assertIn("perp_x", helper)
        self.assertIn("perp_z", helper)

        image = self._paint("item_roller_coaster")
        left, top, right, bottom = image.getchannel("A").getbbox()
        width = right - left
        thirds = (
            (left, left + width // 3),
            (left + width // 3, left + 2 * width // 3),
            (left + 2 * width // 3, right + 1),
        )
        for start, end in thirds:
            track = [
                (x, y)
                for y in range(top, bottom + 1)
                for x in range(start, end)
                if self._is_coaster_track(image.getpixel((x, y)))
            ]
            self.assertGreater(len(track), 180, (start, end, len(track)))

        track_xs = [x for x, _ in track]
        track_left, track_right = min(track_xs), max(track_xs)
        peak_y = min(y for _, y in track)
        right_track = [(x, y) for x, y in track if x >= track_left + int((track_right - track_left) * 0.72)]
        self.assertTrue(right_track)
        right_mid_y = sum(y for _, y in right_track) / len(right_track)
        self.assertGreater(right_mid_y, peak_y + 18, (right_mid_y, peak_y))
        mid_x = (min(x for x, _ in right_track) + max(x for x, _ in right_track)) // 2
        mid_y = (min(y for _, y in right_track) + max(y for _, y in right_track)) // 2
        self.assertTrue(self._is_coaster_track(image.getpixel((mid_x, mid_y))), (mid_x, mid_y, image.getpixel((mid_x, mid_y))))

        cars = {
            "red": self._pixels(image, lambda p: p[3] > 0 and p[0] > 190 and p[1] < 100 and p[2] < 90),
            "yellow": self._pixels(image, lambda p: p[3] > 0 and p[0] > 210 and p[1] > 160 and p[2] < 100),
            "blue": self._pixels(image, lambda p: p[3] > 0 and p[2] > 150 and p[0] < 90 and 80 < p[1] < 160),
        }
        track = [
            (x, y)
            for y in range(top, bottom + 1)
            for x in range(left, right + 1)
            if self._is_coaster_track(image.getpixel((x, y)))
        ]
        track_set = set(track)
        for name, hits in cars.items():
            self.assertGreater(len(hits), 40, name)
            near_track = 0
            for x, y in hits:
                if any((x + dx, y + dy) in track_set for dx in range(-4, 5) for dy in range(-2, 8)):
                    near_track += 1
            self.assertGreater(near_track / len(hits), 0.45, (name, near_track, len(hits)))

    def test_roller_coaster_climb_and_descent_keep_similar_track_width(self):
        image = self._paint("item_roller_coaster")
        left, top, right, bottom = image.getchannel("A").getbbox()
        width = right - left
        thirds = {
            "climb": (left, left + width // 3),
            "descent": (left + 2 * width // 3, right + 1),
        }
        spans = {}
        wood_means = {}
        for name, (start, end) in thirds.items():
            col_spans = []
            wood_counts = []
            for x in range(start, end):
                ys = [
                    y
                    for y in range(top, bottom + 1)
                    if self._is_coaster_track(image.getpixel((x, y)))
                ]
                if not ys:
                    continue
                col_spans.append(max(ys) - min(ys) + 1)
                wood_counts.append(
                    sum(
                        1
                        for y in ys
                        if image.getpixel((x, y))[:3] in (WOOD, WOOD_DARK)
                    )
                )
            self.assertTrue(col_spans, name)
            col_spans.sort()
            spans[name] = col_spans[len(col_spans) // 2]
            wood_means[name] = sum(wood_counts) / len(wood_counts)
        self.assertGreater(spans["climb"], 16, spans)
        self.assertGreater(spans["descent"], 16, spans)
        self.assertGreater(spans["descent"] / spans["climb"], 0.55, spans)
        self.assertLess(spans["descent"] / spans["climb"], 1.70, spans)
        self.assertGreater(wood_means["descent"], 8, wood_means)
        self.assertGreater(wood_means["climb"], 8, wood_means)


class ScenePeopleCameraTests(unittest.TestCase):
    SHADOW = (78, 108, 62)
    SKIN = (240, 200, 168)
    PLAN_PLACEMENTS = {
        "card_scene_01": {
            "item_climbing_frame": {"cx": 0.50, "base": 0.46, "scale": 0.28},
            "item_swing": {"cx": 0.74, "base": 0.48, "scale": 0.30},
            "item_slide": {"cx": 0.285, "base": 0.62, "scale": 0.40},
            "item_seesaw": {"cx": 0.44, "base": 0.72, "scale": 0.30},
            "item_sandpit": {"cx": 0.70, "base": 0.68, "scale": 0.30},
            "item_spring_rider": {"cx": 0.82, "base": 0.88, "scale": 0.32},
            "item_kid": {"cx": 0.68, "base": 0.74, "scale": 0.22},
            "item_kid_slide": {"cx": 0.305, "base": 0.66, "scale": 0.20},
            "item_kid_swing": {"cx": 0.74, "base": 0.54, "scale": 0.23},
            "item_parent": {"cx": 0.28, "base": 0.90, "scale": 0.34},
            "item_tree": {"cx": 0.09, "base": 0.38, "scale": 0.18},
            "item_tree_02": {"cx": 0.925, "base": 0.36, "scale": 0.155},
            "item_cloud": {"cx": 0.26, "base": 0.16, "scale": 0.22},
            "item_cloud_02": {"cx": 0.70, "base": 0.15, "scale": 0.24},
            "item_grass": {"cx": 0.50, "base": 0.98, "scale": 0.96},
            "item_sky": {"cx": 0.50, "base": 0.30, "scale": 0.96},
        },
        "card_scene_02": {
            "item_roller_coaster": {"cx": 0.30, "base": 0.62, "scale": 0.48},
            "item_carousel": {"cx": 0.74, "base": 0.58, "scale": 0.38},
            "item_spring_rider_02": {"cx": 0.80, "base": 0.88, "scale": 0.34},
            "item_kid_02": {"cx": 0.79, "base": 0.66, "scale": 0.22},
            "item_parent_02": {"cx": 0.22, "base": 0.90, "scale": 0.34},
            "item_playground_keeper": {"cx": 0.52, "base": 0.84, "scale": 0.32},
            "item_tree_03": {"cx": 0.09, "base": 0.38, "scale": 0.18},
            "item_tree_04": {"cx": 0.925, "base": 0.36, "scale": 0.155},
            "item_cloud_03": {"cx": 0.26, "base": 0.16, "scale": 0.22},
            "item_cloud_04": {"cx": 0.70, "base": 0.15, "scale": 0.24},
            "item_grass_02": {"cx": 0.50, "base": 0.98, "scale": 0.96},
            "item_sky_02": {"cx": 0.50, "base": 0.30, "scale": 0.96},
        },
    }

    def test_kid_pose_is_not_a_standing_portrait(self):
        image = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        SCENE_DRAWERS["item_kid"](ImageDraw.Draw(image), (20, 20, 160, 160))
        box = image.getchannel("A").getbbox()
        self.assertGreater((box[2] - box[0]) / (box[3] - box[1]), 0.72)

    def test_card_one_kid_plays_in_the_sandpit(self):
        kid = SCENE_PLACEMENTS["card_scene_01"]["item_kid"]
        pit = SCENE_PLACEMENTS["card_scene_01"]["item_sandpit"]
        self.assertLess(abs(kid["cx"] - pit["cx"]), 0.08)
        self.assertLess(abs(kid["base"] - pit["base"]), 0.10)

    def _paint(self, item_id):
        # Extra headroom so a seat-height carousel pose stays measurable.
        image = Image.new("RGBA", (280, 320), (0, 0, 0, 0))
        SCENE_DRAWERS[item_id](ImageDraw.Draw(image), (40, 80, 200, 200))
        return image

    def _close(self, pixel, color, tol=22):
        return pixel[3] > 0 and all(abs(pixel[i] - color[i]) <= tol for i in range(3))

    def _body_points(self, image):
        px = image.load()
        width, height = image.size
        return [
            (x, y)
            for y in range(height)
            for x in range(width)
            if px[x, y][3] > 0 and not self._close(px[x, y], self.SHADOW, 8)
        ]

    def _color_points(self, image, pred):
        px = image.load()
        width, height = image.size
        return [(x, y) for y in range(height) for x in range(width) if pred(px[x, y])]

    def _kid_pants(self, pixel):
        r, g, b, a = pixel
        return a > 0 and r < 90 and 80 < g < 150 and b > 120

    def _adult_pants(self, pixel):
        r, g, b, a = pixel
        return a > 0 and r < 80 and g < 90 and 40 < b < 100 and abs(r - g) < 24

    def _bbox(self, points):
        xs = [x for x, _ in points]
        ys = [y for _, y in points]
        return min(xs), min(ys), max(xs), max(ys)

    def _symmetry(self, points):
        left, _, right, _ = self._bbox(points)
        mid = (left + right) / 2
        left_mass = sum(1 for x, _ in points if x < mid)
        right_mass = sum(1 for x, _ in points if x >= mid)
        return min(left_mass, right_mass) / max(left_mass, right_mass)

    def _standing_leg_gap(self, image):
        body = self._body_points(image)
        _, _, _, bottom = self._bbox(body)
        xs = sorted({x for x, y in body if y >= bottom - 6})
        if len(xs) < 2:
            return 0
        gaps = [b - a for a, b in zip(xs, xs[1:]) if b - a > 1]
        return max(gaps) if gaps else 0

    def _head_and_eyes(self, image):
        body = self._body_points(image)
        left, top, right, bottom = self._bbox(body)
        head_cut = top + int((bottom - top) * 0.42)
        skin = self._color_points(image, lambda p: self._close(p, self.SKIN, 24))
        head_skin = [point for point in skin if point[1] < head_cut]
        eyes = self._color_points(
            image,
            lambda p: p[3] > 0 and p[0] < 50 and p[1] < 50 and p[2] < 50,
        )
        eyes = [point for point in eyes if top <= point[1] < head_cut and left <= point[0] <= right]
        return head_skin, eyes, (left, top, right, bottom)

    def _assert_compact_play_pose(self, item_id):
        image = self._paint(item_id)
        body = self._body_points(image)
        left, top, right, bottom = self._bbox(body)
        width = right - left + 1
        height = bottom - top + 1
        self.assertGreater(width / height, 0.78, (item_id, width, height))
        self.assertLess(height, 104, (item_id, height))
        pants = self._color_points(image, self._kid_pants)
        self.assertGreater(len(pants), 80, item_id)
        self.assertLess(self._symmetry(body), 0.92, item_id)
        return image, body, pants

    def test_card_one_kid_sits_or_kneels(self):
        image, body, pants = self._assert_compact_play_pose("item_kid")
        _, _, _, bottom = self._bbox(body)
        pants_left, pants_top, pants_right, pants_bottom = self._bbox(pants)
        pants_w = pants_right - pants_left + 1
        pants_h = pants_bottom - pants_top + 1
        self.assertGreater(pants_w / pants_h, 1.05, (pants_w, pants_h))
        self.assertLess(self._standing_leg_gap(image), 8)
        skin = self._color_points(image, lambda p: self._close(p, self.SKIN, 24))
        lowest_skin = max(y for _, y in skin)
        self.assertLess(bottom - lowest_skin, 26, (bottom, lowest_skin))

    def test_card_two_kid_sits_on_the_carousel(self):
        self.assertIsNot(SCENE_DRAWERS["item_kid"], SCENE_DRAWERS["item_kid_02"])
        kid = SCENE_PLACEMENTS["card_scene_02"]["item_kid_02"]
        carousel = SCENE_PLACEMENTS["card_scene_02"]["item_carousel"]
        self.assertLess(abs(kid["cx"] - carousel["cx"]), 0.08)
        self.assertLess(abs(kid["base"] - carousel["base"]), 0.12)
        image, body, pants = self._assert_compact_play_pose("item_kid_02")
        box = image.getchannel("A").getbbox()
        self.assertGreater((box[2] - box[0]) / (box[3] - box[1]), 0.72)
        pants_left, pants_top, pants_right, pants_bottom = self._bbox(pants)
        pants_h = pants_bottom - pants_top + 1
        _, body_top, _, body_bottom = self._bbox(body)
        self.assertLess(pants_h / (body_bottom - body_top + 1), 0.42)
        # Bent seated legs change direction; standing columns keep one vertical run.
        cols = {}
        for x, y in pants:
            cols.setdefault(x, []).append(y)
        long_runs = 0
        for ys in cols.values():
            ys.sort()
            run = local = 1
            for a, b in zip(ys, ys[1:]):
                if b == a + 1:
                    local += 1
                    run = max(run, local)
                else:
                    local = 1
            if run >= 18:
                long_runs += 1
        self.assertLess(long_runs, 5, long_runs)

    def _assert_three_quarter_watcher(self, item_id):
        image = self._paint(item_id)
        body = self._body_points(image)
        self.assertLess(self._symmetry(body), 0.90, item_id)
        head_skin, eyes, (left, top, right, bottom) = self._head_and_eyes(image)
        self.assertGreater(len(head_skin), 40, item_id)
        self.assertGreater(len(eyes), 8, item_id)
        head_cx = sum(x for x, _ in head_skin) / len(head_skin)
        eye_cx = sum(x for x, _ in eyes) / len(eyes)
        body_cx = (left + right) / 2
        self.assertGreater(abs(head_cx - body_cx), 3.0, (item_id, head_cx, body_cx))
        self.assertGreater(abs(eye_cx - head_cx), 2.0, (item_id, eye_cx, head_cx))
        eye_xs = [x for x, _ in eyes]
        self.assertGreater(max(eye_xs) - min(eye_xs), 4, item_id)
        self._assert_face_eyes_and_mouth(item_id, image, head_skin, eyes)
        pants = self._color_points(image, self._adult_pants)
        self.assertGreater(len(pants), 80, item_id)
        pants_left, pants_top, pants_right, pants_bottom = self._bbox(pants)
        self.assertGreater(pants_bottom - pants_top, 22, item_id)
        self.assertGreater((bottom - top) / (right - left + 1), 1.05, item_id)
        self._assert_three_quarter_torso_and_limbs(item_id, image)

    def _shirt_colors(self, item_id):
        if item_id == "item_playground_keeper":
            return SHIRT_KEEPER
        return SHIRT_PARENT

    def _leg_clusters(self, pants):
        bottoms = {}
        for x, y in pants:
            bottoms[x] = max(bottoms.get(x, 0), y)
        xs = sorted(bottoms)
        self.assertGreaterEqual(len(xs), 8, xs)
        gap, idx = max((xs[i + 1] - xs[i], i) for i in range(len(xs) - 1))
        self.assertGreaterEqual(gap, 4, (gap, xs))
        clusters = []
        for group in (xs[: idx + 1], xs[idx + 1 :]):
            members = set(group)
            pixels = [(x, y) for x, y in pants if x in members]
            clusters.append(
                {
                    "bottom": max(y for _, y in pixels),
                    "width": max(group) - min(group) + 1,
                    "count": len(pixels),
                }
            )
        clusters.sort(key=lambda leg: leg["bottom"])
        return clusters[0], clusters[1]

    def _assert_three_quarter_torso_and_limbs(self, item_id, image):
        shirt = self._shirt_colors(item_id)
        side = tuple(max(0, channel - 28) for channel in shirt)
        front = self._color_points(image, lambda p: self._close(p, shirt, 12))
        flank = self._color_points(image, lambda p: self._close(p, side, 12))
        self.assertGreater(len(front), 80, item_id)
        self.assertGreater(len(flank), 80, item_id)
        self.assertGreater(len(flank) / len(front), 0.40, (item_id, len(flank), len(front)))
        front_left, front_top, front_right, front_bottom = self._bbox(front)
        front_w = front_right - front_left + 1
        front_h = front_bottom - front_top + 1
        self.assertLess(front_w / front_h, 1.85, (item_id, front_w, front_h))
        flank_left, _, flank_right, _ = self._bbox(flank)
        flank_w = flank_right - flank_left + 1
        self.assertGreaterEqual(flank_w, 22, (item_id, flank_w))
        self.assertGreater(flank_w / front_w, 0.38, (item_id, flank_w, front_w))
        pants = self._color_points(image, self._adult_pants)
        far_leg, near_leg = self._leg_clusters(pants)
        self.assertGreaterEqual(near_leg["bottom"] - far_leg["bottom"], 12, (item_id, far_leg, near_leg))
        self.assertGreater(near_leg["width"], far_leg["width"], (item_id, far_leg, near_leg))
        skin = self._color_points(image, lambda p: self._close(p, self.SKIN, 24))
        _, top, _, bottom = self._bbox(self._body_points(image))
        hands = [point for point in skin if point[1] >= top + int((bottom - top) * 0.42)]
        self.assertGreater(len(hands), 12, item_id)
        mid_x = (front_left + front_right) / 2
        left_hand = [point for point in hands if point[0] < mid_x]
        right_hand = [point for point in hands if point[0] >= mid_x]
        self.assertTrue(left_hand and right_hand, (item_id, len(left_hand), len(right_hand)))
        smaller = min(len(left_hand), len(right_hand))
        larger = max(len(left_hand), len(right_hand))
        self.assertLess(smaller / larger, 0.62, (item_id, len(left_hand), len(right_hand)))

    def _assert_face_eyes_and_mouth(self, item_id, image, head_skin, eyes):
        self.assertGreater(len(head_skin), 40, item_id)
        self.assertGreater(len(eyes), 8, item_id)
        left, top, right, bottom = self._bbox(head_skin)
        width = right - left + 1
        eye_cx = sum(x for x, _ in eyes) / len(eyes)
        # Turned head: eyes sit on the face, and the nose still sticks out past them.
        self.assertLess((eye_cx - left) / width, 0.68, (item_id, eye_cx, left, right))
        self.assertGreater(right - max(x for x, _ in eyes), 3, (item_id, right, max(x for x, _ in eyes)))
        eye_cy = sum(y for _, y in eyes) / len(eyes)
        mouth = [
            (x, y)
            for y in range(int(eye_cy) + 2, bottom + 3)
            for x in range(left, right + 1)
            if image.getpixel((x, y))[3] > 0
            and image.getpixel((x, y))[0] < 90
            and image.getpixel((x, y))[1] < 80
            and image.getpixel((x, y))[2] < 80
        ]
        self.assertGreater(len(mouth), 4, (item_id, len(mouth)))
        mouth_cy = sum(y for _, y in mouth) / len(mouth)
        self.assertGreater(mouth_cy, eye_cy, item_id)

    def test_scene_people_faces_keep_eyes_on_the_head(self):
        for item_id in (
            "item_kid",
            "item_kid_slide",
            "item_kid_swing",
            "item_kid_02",
            "item_parent",
            "item_parent_02",
            "item_playground_keeper",
        ):
            image = self._paint(item_id)
            head_skin, eyes, _ = self._head_and_eyes(image)
            self._assert_face_eyes_and_mouth(item_id, image, head_skin, eyes)

    def test_parent_and_keeper_are_three_quarter_watching_poses(self):
        self._assert_three_quarter_watcher("item_parent")
        self._assert_three_quarter_watcher("item_parent_02")
        self._assert_three_quarter_watcher("item_playground_keeper")

    def test_watcher_side_volume_joins_the_chest(self):
        from asset_gen.scenes.playground import SHIRT_KEEPER, SHIRT_PARENT

        for item_id, shirt in (
            ("item_parent", SHIRT_PARENT),
            ("item_parent_02", SHIRT_PARENT),
            ("item_playground_keeper", SHIRT_KEEPER),
        ):
            image = self._paint(item_id)
            side = tuple(max(0, channel - 28) for channel in shirt)
            px = image.load()
            width, height = image.size
            gap_rows = []
            joined_rows = 0
            for y in range(height):
                flank = [x for x in range(width) if self._close(px[x, y], side, 12)]
                front = [x for x in range(width) if self._close(px[x, y], shirt, 12)]
                if not flank or not front:
                    continue
                flank_right = max(flank)
                front_left = min(front)
                if front_left <= flank_right + 1:
                    joined_rows += 1
                    continue
                background = [
                    x
                    for x in range(flank_right + 1, front_left)
                    if px[x, y][3] == 0
                ]
                if background:
                    gap_rows.append((y, flank_right, front_left, background[:6]))
            self.assertGreater(joined_rows, 8, (item_id, joined_rows, gap_rows[:6]))
            self.assertEqual(gap_rows, [], (item_id, gap_rows[:8]))

    def test_watcher_far_leg_starts_at_the_hip(self):
        from asset_gen.scenes.playground import SHIRT_KEEPER, SHIRT_PARENT

        for item_id, shirt in (
            ("item_parent", SHIRT_PARENT),
            ("item_parent_02", SHIRT_PARENT),
            ("item_playground_keeper", SHIRT_KEEPER),
        ):
            image = self._paint(item_id)
            front = self._color_points(image, lambda p, shirt=shirt: self._close(p, shirt, 12))
            pants = self._color_points(image, self._adult_pants)
            self.assertGreater(len(front), 80, item_id)
            self.assertGreater(len(pants), 80, item_id)
            front_left, _, front_right, front_bottom = self._bbox(front)
            hip = [
                (x, y)
                for x, y in front
                if y >= front_bottom - 10 and front_left <= x <= front_right
            ]
            self.assertGreater(len(hip), 12, (item_id, len(hip)))
            far_leg, _ = self._leg_clusters(pants)
            far_xs = set()
            bottoms = {}
            for x, y in pants:
                bottoms[x] = max(bottoms.get(x, 0), y)
            xs = sorted(bottoms)
            gap, idx = max((xs[i + 1] - xs[i], i) for i in range(len(xs) - 1))
            self.assertGreaterEqual(gap, 4, (item_id, gap, xs))
            far_xs = set(xs[: idx + 1])
            far_pants = [(x, y) for x, y in pants if x in far_xs]
            far_top = min(y for _, y in far_pants)
            far_hip = [(x, y) for x, y in far_pants if y <= far_top + 5]
            self.assertTrue(far_hip, item_id)
            near_hip = 0
            for x, y in far_hip:
                if any(abs(x - hx) <= 6 and abs(y - hy) <= 8 for hx, hy in hip):
                    near_hip += 1
            self.assertGreater(
                near_hip / len(far_hip),
                0.45,
                (item_id, near_hip, len(far_hip), far_top, front_bottom, far_leg),
            )

    def _layer(self, item_id, card_id, size=750):
        image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        SCENE_DRAWERS[item_id](ImageDraw.Draw(image), placement_box(SCENE_PLACEMENTS[card_id][item_id], size))
        return image

    def _opaque_body(self, layer):
        px = layer.load()
        width, height = layer.size
        body = []
        shadow = []
        for y in range(height):
            for x in range(width):
                pixel = px[x, y]
                if pixel[3] == 0:
                    continue
                if self._close(pixel, self.SHADOW, 10):
                    shadow.append((x, y))
                else:
                    body.append((x, y))
        return body, shadow

    def test_card_one_composed_kid_kneels_in_the_sandpit(self):
        size = 750
        image = Image.new("RGB", (size, size), (246, 241, 231))
        paint_scene(ImageDraw.Draw(image), size, "card_scene_01")
        kid = self._layer("item_kid", "card_scene_01", size)
        pit = self._layer("item_sandpit", "card_scene_01", size)
        body, shadow = self._opaque_body(kid)
        self.assertTrue(body)
        pit_px = pit.load()
        on_pit = sum(1 for x, y in body if pit_px[x, y][3] > 0)
        self.assertGreater(on_pit / len(body), 0.50, (on_pit, len(body)))
        shirt = [(x, y) for x, y in body if self._close(kid.getpixel((x, y)), SHIRT_KID, 16)]
        self.assertTrue(shirt)
        shirt_cx = sum(x for x, _ in shirt) / len(shirt)
        shirt_cy = sum(y for _, y in shirt) / len(shirt)
        pit_box = pit.getchannel("A").getbbox()
        self.assertGreaterEqual(shirt_cx, pit_box[0])
        self.assertLessEqual(shirt_cx, pit_box[2])
        self.assertGreaterEqual(shirt_cy, pit_box[1] - 8)
        self.assertLessEqual(shirt_cy, pit_box[3] + 8)

        sand = {
            (x, y)
            for y in range(size)
            for x in range(size)
            if pit_px[x, y][3] > 0 and self._close(pit_px[x, y], SAND, 18)
        }
        self.assertGreater(len(sand), 400, len(sand))
        pants = [(x, y) for x, y in body if self._kid_pants(kid.getpixel((x, y)))]
        self.assertGreater(len(pants), 80, len(pants))
        pants_bottom = max(y for _, y in pants)
        knees = [(x, y) for x, y in pants if y >= pants_bottom - 8]
        self.assertGreater(len(knees), 24, len(knees))
        knees_on_sand = sum(1 for point in knees if point in sand)
        self.assertGreater(
            knees_on_sand / len(knees),
            0.70,
            ("knees", knees_on_sand, len(knees), pants_bottom),
        )
        pants_on_sand = sum(1 for point in pants if point in sand)
        self.assertGreater(pants_on_sand / len(pants), 0.55, ("pants", pants_on_sand, len(pants)))
        skin = [(x, y) for x, y in body if self._close(kid.getpixel((x, y)), self.SKIN, 24)]
        hands = [point for point in skin if point[1] >= shirt_cy]
        self.assertGreater(len(hands), 12, len(hands))
        hands_on_sand = sum(1 for point in hands if point in sand)
        self.assertGreater(hands_on_sand / len(hands), 0.70, ("hands", hands_on_sand, len(hands)))
        self.assertTrue(shadow)
        shadow_on_sand = sum(1 for point in shadow if point in sand)
        self.assertGreater(
            shadow_on_sand / len(shadow),
            0.55,
            ("shadow", shadow_on_sand, len(shadow)),
        )
        path_contact = [
            (x, y)
            for x, y in knees + hands + shadow
            if pit_px[x, y][3] == 0 or image.getpixel((x, y)) == PATH
        ]
        self.assertEqual(path_contact, [], path_contact[:8])
        below_knees = [
            (x, pants_bottom + 3)
            for x, y in knees
            if pants_bottom + 3 < size and image.getpixel((x, pants_bottom + 3)) == PATH
        ]
        self.assertEqual(below_knees, [], below_knees[:8])

    def test_card_two_composed_kid_rides_the_carousel(self):
        size = 750
        image = Image.new("RGB", (size, size), (246, 241, 231))
        paint_scene(ImageDraw.Draw(image), size, "card_scene_02")
        kid = self._layer("item_kid_02", "card_scene_02", size)
        carousel = self._layer("item_carousel", "card_scene_02", size)
        body, shadow = self._opaque_body(kid)
        self.assertTrue(body)
        car_px = carousel.load()
        ride = []
        car_ys = []
        for y in range(size):
            for x in range(size):
                pixel = car_px[x, y]
                if pixel[3] == 0:
                    continue
                car_ys.append(y)
                if pixel[0] > 180 and pixel[1] < 110 and pixel[2] < 90:
                    continue
                ride.append((x, y))
        self.assertTrue(ride)
        ride_set = set(ride)
        on_ride = sum(1 for point in body if point in ride_set)
        self.assertGreater(on_ride / len(body), 0.62, (on_ride, len(body)))
        car_bottom = max(car_ys)
        below = [point for point in body if point[1] > car_bottom + 2]
        self.assertLess(len(below) / len(body), 0.10, (len(below), len(body), car_bottom))
        shirt = [(x, y) for x, y in body if self._close(kid.getpixel((x, y)), SHIRT_KID, 10)]
        self.assertGreater(len(shirt), 40)
        shirt_cy = sum(y for _, y in shirt) / len(shirt)
        ride_top = min(y for _, y in ride)
        ride_bottom = max(y for _, y in ride)
        self.assertGreaterEqual(shirt_cy, ride_top)
        self.assertLessEqual(shirt_cy, ride_bottom - 4)
        path_shadow = [
            (x, y)
            for x, y in shadow
            if image.getpixel((x, y)) == PATH or (x, y) not in ride_set
        ]
        self.assertEqual(path_shadow, [], path_shadow[:8])
        composed_shirt = [
            (x, y)
            for y in range(size)
            for x in range(size)
            if all(abs(image.getpixel((x, y))[i] - SHIRT_KID[i]) <= 8 for i in range(3))
        ]
        self.assertGreater(len(composed_shirt), 40)
        composed_cy = sum(y for _, y in composed_shirt) / len(composed_shirt)
        self.assertLessEqual(composed_cy, ride_bottom - 4)

    def test_card_two_kid_sits_under_the_carousel_roof(self):
        size = 750
        image = Image.new("RGB", (size, size), (246, 241, 231))
        paint_scene(ImageDraw.Draw(image), size, "card_scene_02")
        kid = self._layer("item_kid_02", "card_scene_02", size)
        carousel = self._layer("item_carousel", "card_scene_02", size)
        kid_box = kid.getchannel("A").getbbox()
        car_box = carousel.getchannel("A").getbbox()
        self.assertIsNotNone(kid_box)
        self.assertIsNotNone(car_box)
        roof_bottom = car_box[1] + int((car_box[3] - car_box[1]) * 0.45)
        roof = set()
        car_px = carousel.load()
        for y in range(car_box[1], roof_bottom + 1):
            for x in range(car_box[0], car_box[2] + 1):
                pixel = car_px[x, y]
                if pixel[3] == 0:
                    continue
                if pixel[0] > 140 and pixel[1] < 110 and pixel[2] < 90:
                    roof.add((x, y))
        self.assertGreater(len(roof), 400, len(roof))
        head_cut = kid_box[1] + int((kid_box[3] - kid_box[1]) * 0.42)
        kid_px = kid.load()
        overlap = [
            (x, y)
            for y in range(kid_box[1], head_cut + 1)
            for x in range(kid_box[0], kid_box[2] + 1)
            if kid_px[x, y][3] > 0 and (x, y) in roof
        ]
        self.assertGreater(len(overlap), 20, len(overlap))
        covered = 0
        for x, y in overlap:
            pixel = image.getpixel((x, y))
            if pixel[0] > 140 and pixel[1] < 110 and pixel[2] < 90:
                covered += 1
        self.assertGreater(covered / len(overlap), 0.85, (covered, len(overlap)))

    def test_card_two_composed_kid_sits_on_a_carousel_horse(self):
        size = 750
        kid = self._layer("item_kid_02", "card_scene_02", size)
        carousel = self._layer("item_carousel", "card_scene_02", size)
        body, _ = self._opaque_body(kid)
        shirt = [(x, y) for x, y in body if self._close(kid.getpixel((x, y)), SHIRT_KID, 16)]
        self.assertGreater(len(shirt), 40, len(shirt))
        yellow = set()
        blue = set()
        car_px = carousel.load()
        for y in range(size):
            for x in range(size):
                pixel = car_px[x, y]
                if pixel[3] == 0:
                    continue
                if pixel[0] > 210 and pixel[1] > 160 and pixel[2] < 100:
                    yellow.add((x, y))
                elif pixel[2] > 150 and pixel[0] < 90 and 80 < pixel[1] < 160:
                    blue.add((x, y))
        self.assertGreater(len(yellow) + len(blue), 200, (len(yellow), len(blue)))
        shirt_cx = sum(x for x, _ in shirt) / len(shirt)
        shirt_cy = sum(y for _, y in shirt) / len(shirt)

        def _covers(points):
            if not points:
                return False
            left = min(x for x, _ in points)
            right = max(x for x, _ in points)
            return left - 4 <= shirt_cx <= right + 4

        horse = blue if _covers(blue) else yellow
        self.assertTrue(_covers(horse), (shirt_cx, "kid is between the horses"))
        horse_top = min(y for _, y in horse)
        horse_bottom = max(y for _, y in horse)
        self.assertGreaterEqual(shirt_cy, horse_top - 18, (shirt_cy, horse_top))
        self.assertLessEqual(shirt_cy, horse_top + 28, (shirt_cy, horse_top, horse_bottom))
        near_horse = 0
        for x, y in body:
            if any((x + dx, y + dy) in horse for dx in range(-6, 7) for dy in range(-6, 7)):
                near_horse += 1
        self.assertGreater(near_horse / len(body), 0.22, (near_horse, len(body)))

    def test_carousel_kid_has_no_ground_contact_shadow(self):
        image = self._paint("item_kid_02")
        shadow = self._color_points(image, lambda p: self._close(p, self.SHADOW, 8))
        self.assertEqual(shadow, [])

    def test_people_poses_keep_contact_in_camera_space(self):
        import inspect
        from asset_gen.parts.scene_person import paint_scene_watcher
        from asset_gen.scenes import playground as playground_mod

        sources = [
            inspect.getsource(playground_mod.recipe_kid),
            inspect.getsource(playground_mod.recipe_kid_carousel),
            inspect.getsource(playground_mod.recipe_kid_slide),
            inspect.getsource(playground_mod.recipe_kid_swing),
            inspect.getsource(paint_scene_watcher),
        ]
        joined = "\n".join(sources)
        self.assertNotIn("oy", joined)
        self.assertIn("cam_point(", inspect.getsource(playground_mod.recipe_kid_carousel))
        self.assertIn("cam_point(", inspect.getsource(playground_mod.recipe_kid_slide))
        self.assertIn("cam_point(", inspect.getsource(playground_mod.recipe_kid_swing))

    def test_starting_placements_match_the_plan(self):
        self.assertEqual(SCENE_PLACEMENTS, self.PLAN_PLACEMENTS)

    def test_kid_ids_fit_every_playing_child(self):
        expected = {
            "card_scene_01": {"item_kid", "item_kid_slide", "item_kid_swing"},
            "card_scene_02": {"item_kid_02"},
        }
        for card_id, kid_ids in expected.items():
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            self.assertTrue(kid_ids.issubset(ids), card_id)
            hit = compose_scene_hitmap(card_id)
            present = set(hit.getdata())
            for kid_id in kid_ids:
                self.assertIn(ids[kid_id], present, kid_id)

    def test_card_two_keeps_one_kid_and_an_empty_spring_rider(self):
        ids = scene_hit_ids("card_scene_02")
        kids = [item_id for item_id in ids.values() if item_id.startswith("item_kid")]
        self.assertEqual(kids, ["item_kid_02"])
        self.assertNotIn("item_kid_slide", SCENE_PLACEMENTS["card_scene_02"])
        self.assertNotIn("item_kid_swing", SCENE_PLACEMENTS["card_scene_02"])

    def test_watcher_torso_reads_as_a_body_not_a_board(self):
        from asset_gen.scenes.playground import SHIRT_KEEPER, SHIRT_PARENT

        for item_id, shirt in (
            ("item_parent", SHIRT_PARENT),
            ("item_parent_02", SHIRT_PARENT),
            ("item_playground_keeper", SHIRT_KEEPER),
        ):
            image = self._paint(item_id)
            front = self._color_points(image, lambda p, shirt=shirt: self._close(p, shirt, 12))
            self.assertGreater(len(front), 80, item_id)
            left, top, right, bottom = self._bbox(front)
            width = right - left + 1
            height = bottom - top + 1
            # A standing chest is taller than a thin board and wide enough to read.
            self.assertGreater(height, width, (item_id, width, height))
            self.assertGreater(width, 34, (item_id, width, height))
            rows = {}
            for x, y in front:
                rows.setdefault(y, []).append(x)
            widths = sorted(max(xs) - min(xs) + 1 for xs in rows.values())
            median = widths[len(widths) // 2]
            self.assertGreater(median, 20, (item_id, median, width, height))

    def test_parent_has_separate_skin_arms(self):
        image = self._paint("item_parent")
        body = self._body_points(image)
        _, top, _, bottom = self._bbox(body)
        skin = self._color_points(image, lambda p: self._close(p, self.SKIN, 24))
        arms = [point for point in skin if point[1] >= top + int((bottom - top) * 0.42)]
        # Action-card arms are skin limbs, not two tiny hands on shirt sticks.
        self.assertGreater(len(arms), 80, len(arms))

    def test_card_one_slide_kid_sits_on_the_chute(self):
        from asset_gen.scenes.playground import SHIRT_KID

        kid = SCENE_PLACEMENTS["card_scene_01"]["item_kid_slide"]
        slide = SCENE_PLACEMENTS["card_scene_01"]["item_slide"]
        self.assertLess(abs(kid["cx"] - slide["cx"]), 0.12)
        self.assertGreaterEqual(kid["base"], slide["base"])
        image, body, pants = self._assert_compact_play_pose("item_kid_slide")
        self.assertGreater(len(pants), 80)
        size = 750
        composed = Image.new("RGB", (size, size), (246, 241, 231))
        paint_scene(ImageDraw.Draw(composed), size, "card_scene_01")
        kid_layer = self._layer("item_kid_slide", "card_scene_01", size)
        slide_layer = self._layer("item_slide", "card_scene_01", size)
        body, _ = self._opaque_body(kid_layer)
        self.assertTrue(body)
        slide_px = slide_layer.load()
        chute = set()
        for y in range(size):
            for x in range(size):
                pixel = slide_px[x, y]
                if pixel[3] > 0 and pixel[0] > 180 and pixel[1] < 110 and pixel[2] < 90:
                    chute.add((x, y))
        self.assertGreater(len(chute), 200, len(chute))
        near_chute = 0
        for x, y in body:
            if any((x + dx, y + dy) in chute for dx in range(-8, 9) for dy in range(-8, 9)):
                near_chute += 1
        self.assertGreater(near_chute / len(body), 0.45, (near_chute, len(body)))
        shirt = [(x, y) for x, y in body if self._close(kid_layer.getpixel((x, y)), SHIRT_KID, 16)]
        self.assertGreater(len(shirt), 40, len(shirt))
        shirt_cx = sum(x for x, _ in shirt) / len(shirt)
        shirt_cy = sum(y for _, y in shirt) / len(shirt)
        chute_left = min(x for x, _ in chute)
        chute_right = max(x for x, _ in chute)
        chute_top = min(y for _, y in chute)
        chute_bottom = max(y for _, y in chute)
        self.assertGreaterEqual(shirt_cx, chute_left - 10)
        self.assertLessEqual(shirt_cx, chute_right + 10)
        self.assertGreaterEqual(shirt_cy, chute_top - 16)
        self.assertLessEqual(shirt_cy, chute_bottom + 8)
        # Facing down the slide: the head sits toward the near, lower end of the chute.
        head_skin, eyes, _ = self._head_and_eyes(kid_layer)
        self.assertTrue(head_skin)
        head_cy = sum(y for _, y in head_skin) / len(head_skin)
        self.assertGreater(head_cy, chute_top - 4)
        composed_shirt = [
            (x, y)
            for y in range(size)
            for x in range(size)
            if all(abs(composed.getpixel((x, y))[i] - SHIRT_KID[i]) <= 8 for i in range(3))
            and chute_left - 20 <= x <= chute_right + 20
        ]
        self.assertGreater(len(composed_shirt), 30, len(composed_shirt))

    def test_card_one_swing_kid_sits_on_the_seat(self):
        from asset_gen.scenes.playground import SHIRT_KID

        kid = SCENE_PLACEMENTS["card_scene_01"]["item_kid_swing"]
        swing = SCENE_PLACEMENTS["card_scene_01"]["item_swing"]
        self.assertLess(abs(kid["cx"] - swing["cx"]), 0.08)
        self.assertGreaterEqual(kid["base"], swing["base"])
        image, body, pants = self._assert_compact_play_pose("item_kid_swing")
        size = 750
        composed = Image.new("RGB", (size, size), (246, 241, 231))
        paint_scene(ImageDraw.Draw(composed), size, "card_scene_01")
        kid_layer = self._layer("item_kid_swing", "card_scene_01", size)
        swing_layer = self._layer("item_swing", "card_scene_01", size)
        body, _ = self._opaque_body(kid_layer)
        self.assertTrue(body)
        swing_px = swing_layer.load()
        seat = set()
        chains = set()
        for y in range(size):
            for x in range(size):
                pixel = swing_px[x, y]
                if pixel[3] == 0:
                    continue
                if pixel[0] > 90 and pixel[1] < 140 and pixel[2] < 90 and pixel[0] > pixel[2] + 20:
                    seat.add((x, y))
                if pixel[0] < 50 and pixel[1] < 50 and pixel[2] < 50:
                    chains.add((x, y))
        self.assertGreater(len(seat), 80, len(seat))
        shirt = [(x, y) for x, y in body if self._close(kid_layer.getpixel((x, y)), SHIRT_KID, 16)]
        self.assertGreater(len(shirt), 40, len(shirt))
        shirt_cx = sum(x for x, _ in shirt) / len(shirt)
        shirt_cy = sum(y for _, y in shirt) / len(shirt)
        seat_left = min(x for x, _ in seat)
        seat_right = max(x for x, _ in seat)
        seat_top = min(y for _, y in seat)
        seat_bottom = max(y for _, y in seat)
        self.assertGreaterEqual(shirt_cx, seat_left - 12)
        self.assertLessEqual(shirt_cx, seat_right + 12)
        self.assertGreaterEqual(shirt_cy, seat_top - 36)
        self.assertLessEqual(shirt_cy, seat_bottom + 6)
        pants = [(x, y) for x, y in body if self._kid_pants(kid_layer.getpixel((x, y)))]
        self.assertGreater(len(pants), 80, len(pants))
        pants_left, pants_top, pants_right, pants_bottom = self._bbox(pants)
        pants_w = pants_right - pants_left + 1
        pants_h = pants_bottom - pants_top + 1
        # Bent-forward seated legs stay narrower than a wide side splay.
        self.assertLess(pants_w / pants_h, 1.55, (pants_w, pants_h))
        self.assertGreaterEqual(pants_top, seat_top - 8, (pants_top, seat_top))
        self.assertLessEqual(pants_top, seat_bottom + 4, (pants_top, seat_bottom))
        head_skin, _, kid_box = self._head_and_eyes(kid_layer)
        self.assertTrue(head_skin)
        head_cut = kid_box[1] + int((kid_box[3] - kid_box[1]) * 0.42)
        skin = [(x, y) for x, y in body if self._close(kid_layer.getpixel((x, y)), self.SKIN, 24)]
        hands = [point for point in skin if point[1] >= head_cut]
        self.assertGreater(len(hands), 12, len(hands))
        visible_chains = {
            (x, y)
            for x, y in chains
            if composed.getpixel((x, y)) == swing_layer.getpixel((x, y))[:3]
        }
        self.assertGreater(len(visible_chains), 40, len(visible_chains))
        mid_x = (seat_left + seat_right) / 2
        left_hand = [point for point in hands if point[0] < mid_x]
        right_hand = [point for point in hands if point[0] >= mid_x]
        self.assertTrue(left_hand and right_hand, (len(left_hand), len(right_hand)))
        for side_name, side_hands in (("left", left_hand), ("right", right_hand)):
            near_chain = 0
            for x, y in side_hands:
                if any(
                    (x + dx, y + dy) in visible_chains
                    for dx in range(-10, 11)
                    for dy in range(-10, 11)
                ):
                    near_chain += 1
            self.assertGreater(
                near_chain / len(side_hands),
                0.50,
                (side_name, near_chain, len(side_hands)),
            )
        visible_seat = [
            (x, y)
            for x, y in seat
            if composed.getpixel((x, y)) == swing_layer.getpixel((x, y))[:3]
        ]
        self.assertGreater(len(visible_seat) / len(seat), 0.40, (len(visible_seat), len(seat)))
        self.assertGreater(len(visible_chains) / len(chains), 0.28, (len(visible_chains), len(chains)))
        composed_shirt = [
            (x, y)
            for y in range(size)
            for x in range(size)
            if all(abs(composed.getpixel((x, y))[i] - SHIRT_KID[i]) <= 8 for i in range(3))
            and seat_left - 24 <= x <= seat_right + 24
        ]
        self.assertGreater(len(composed_shirt), 30, len(composed_shirt))


class SceneHitMapTests(unittest.TestCase):
    def test_hit_maps_are_750_and_cover_every_item(self):
        from asset_gen.scenes.hitmap import compose_scene_hitmap, scene_hit_ids

        for card_id in ("card_scene_01", "card_scene_02"):
            hit = compose_scene_hitmap(card_id)
            ids = scene_hit_ids(card_id)
            self.assertEqual(hit.size, (750, 750))
            self.assertEqual(hit.mode, "P")
            present = set(hit.getdata())
            self.assertIn(0, present)
            for index, item_id in ids.items():
                self.assertIn(index, present, item_id)

    def test_path_and_grass_corners(self):
        from asset_gen.scenes.hitmap import compose_scene_hitmap, scene_hit_ids

        samples = ((150, 390), (600, 390), (150, 640), (600, 640))
        for card_id, grass_id in (
            ("card_scene_01", "item_grass"),
            ("card_scene_02", "item_grass_02"),
        ):
            hit = compose_scene_hitmap(card_id)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            grass = ids[grass_id]
            for x, y in samples:
                self.assertEqual(hit.getpixel((x, y)), grass, (card_id, x, y))
            self.assertEqual(hit.getpixel((375, 520)), 0)

    def test_person_and_ride_pixels_keep_their_owners(self):
        from asset_gen.scenes.hitmap import compose_scene_hitmap, scene_hit_ids
        from asset_gen.scenes.layout import SCENE_PLACEMENTS, placement_box
        from asset_gen.scenes.playground import SCENE_DRAWERS

        cases = (
            ("card_scene_01", "item_kid", "item_slide"),
            ("card_scene_02", "item_kid_02", "item_roller_coaster"),
        )
        size = 750
        for card_id, person_id, ride_id in cases:
            hit = compose_scene_hitmap(card_id, size)
            ids = {item_id: index for index, item_id in scene_hit_ids(card_id).items()}
            person = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            SCENE_DRAWERS[person_id](
                ImageDraw.Draw(person),
                placement_box(SCENE_PLACEMENTS[card_id][person_id], size),
            )
            ride = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            SCENE_DRAWERS[ride_id](
                ImageDraw.Draw(ride),
                placement_box(SCENE_PLACEMENTS[card_id][ride_id], size),
            )
            person_px = person.getchannel("A").load()
            ride_px = ride.getchannel("A").load()
            found_person = False
            found_ride = False
            for y in range(size):
                for x in range(size):
                    if person_px[x, y] > 0 and hit.getpixel((x, y)) == ids[person_id]:
                        found_person = True
                    if (
                        ride_px[x, y] > 0
                        and person_px[x, y] == 0
                        and hit.getpixel((x, y)) == ids[ride_id]
                    ):
                        found_ride = True
            self.assertTrue(found_person, person_id)
            self.assertTrue(found_ride, ride_id)

    def test_generate_writes_hit_maps_beside_scene_mains(self):
        from asset_gen.paths import dist_root
        from asset_gen.render import draw_scene_hitmap
        from asset_gen.scenes.hitmap import save_hitmap

        card = {
            "cardId": "card_scene_01",
            "skins": [{
                "skinId": "skin_scene_01",
                "mainImage": "/packageStudy2/assets/images/playground_main.png",
            }],
            "defaultSkinId": "skin_scene_01",
        }
        dest = dist_root() / "miniprogram" / "packageStudy2" / "assets" / "images" / "playground_hit.png"
        save_hitmap(draw_scene_hitmap(card), dest)
        written = Image.open(dest)
        self.assertEqual(written.size, (750, 750))
        self.assertEqual(written.mode, "P")

