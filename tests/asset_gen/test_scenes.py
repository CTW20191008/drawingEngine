import unittest

from asset_gen.scenes import is_scene_card, scene_hotspots


def overlaps(a, b):
    return a["x"] < b["x"] + b["width"] and a["x"] + a["width"] > b["x"] and a["y"] < b["y"] + b["height"] and a["y"] + a["height"] > b["y"]


class SceneLayoutTests(unittest.TestCase):
    def test_scene_card_flag(self):
        self.assertTrue(is_scene_card({"category": "Scenes"}))
        self.assertTrue(is_scene_card({"ext": {"scene": True}}))
        self.assertFalse(is_scene_card({"category": "Animals"}))

    def test_card_one_hotspots_cover_eight_words(self):
        boxes = scene_hotspots("card_scene_01")
        self.assertEqual(
            set(boxes),
            {
                "item_slide",
                "item_climbing_frame",
                "item_swing",
                "item_seesaw",
                "item_sandpit",
                "item_spring_rider",
                "item_kid",
                "item_parent",
            },
        )

    def test_card_two_hotspots_cover_six_words(self):
        boxes = scene_hotspots("card_scene_02")
        self.assertEqual(
            set(boxes),
            {
                "item_carousel",
                "item_roller_coaster",
                "item_spring_rider_02",
                "item_playground_keeper",
                "item_kid_02",
                "item_parent_02",
            },
        )

    def test_hotspots_stay_inside_and_apart(self):
        for card_id in ("card_scene_01", "card_scene_02"):
            boxes = list(scene_hotspots(card_id).values())
            for box in boxes:
                self.assertEqual(box["shape"], "rect")
                self.assertGreaterEqual(box["x"], 0)
                self.assertGreaterEqual(box["y"], 0)
                self.assertLessEqual(box["x"] + box["width"], 100)
                self.assertLessEqual(box["y"] + box["height"], 100)
            for i, left in enumerate(boxes):
                for right in boxes[i + 1 :]:
                    self.assertFalse(overlaps(left, right), (card_id, left, right))


from PIL import Image, ImageDraw

from asset_gen.scenes import SCENE_DRAWERS, scene_hotspots
from asset_gen.scenes.playground import (
    GRASS,
    TREE_LEAF,
    TREE_LEAF_DARK,
    WOOD,
    _inner_frame,
    _tree_geometry,
    paint_playground_backdrop,
    paint_playground_trees,
)


class SceneDrawerTests(unittest.TestCase):
    def test_every_layout_item_has_a_drawer(self):
        for card_id in ("card_scene_01", "card_scene_02"):
            missing = [item_id for item_id in scene_hotspots(card_id) if item_id not in SCENE_DRAWERS]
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
            for cx, cy, scale in ((0.50, 0.86, 1.00), (0.58, 0.91, 0.78)):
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


from asset_gen.cards_loader import load_cards
from asset_gen.colors import COVER_SIZE, MAIN_SIZE, PAPER
from asset_gen.draw_common import box_px
from asset_gen.paths import cards_path
from asset_gen.render import draw_frame, draw_scene_cover, draw_scene_main, render_canvas


def _scene_card(card_id):
    return {
        "cardId": card_id,
        "category": "Scenes",
        "items": [{"id": item_id} for item_id in scene_hotspots(card_id)],
    }


def _backdrop_only(size):
    def paint(draw, canvas_size):
        paint_playground_backdrop(draw, canvas_size)
        draw_frame(draw, canvas_size)

    return render_canvas(size, paint)


def _crop_hotspot(image, box):
    x, y, w, h = box_px(box, image.size[0])
    left = max(0, int(x))
    top = max(0, int(y))
    right = min(image.size[0], int(x + w))
    bottom = min(image.size[1], int(y + h))
    return image.crop((left, top, right, bottom))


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
            boxes = scene_hotspots(card_id)
            for size, render in ((MAIN_SIZE, draw_scene_main), (COVER_SIZE, draw_scene_cover)):
                full = render(card)
                backdrop = _backdrop_only(size)
                for item_id, box in boxes.items():
                    self.assertNotEqual(
                        _crop_hotspot(full, box).tobytes(),
                        _crop_hotspot(backdrop, box).tobytes(),
                        (card_id, item_id, size),
                    )

    def test_scene_hotspots_match_learnenglish_cards(self):
        cards = {card["cardId"]: card for card in load_cards(cards_path())}
        for card_id in ("card_scene_01", "card_scene_02"):
            expected = {item["id"]: item["hotspot"] for item in cards[card_id]["items"]}
            self.assertEqual(scene_hotspots(card_id), expected)

