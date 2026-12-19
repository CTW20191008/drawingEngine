import json
import unittest
from unittest import mock

from PIL import Image, ImageChops, ImageDraw

from asset_gen.colors import PANELS
from asset_gen.kits.apply_learnenglish import _content_bbox, render_recipe_cell, render_species_cell
from asset_gen.kits.face_front import render_face_front
from asset_gen.paths import ENGINE_ROOT
from asset_gen.recipes.animals import (
    _draw_duck,
    _draw_horse,
    recipe_cow,
    recipe_duck,
    recipe_horse,
    recipe_pig,
)

PANEL = (236, 236, 240)
SPEC = ENGINE_ROOT / "specs" / "faces" / "crow_002.json"
PIG_SPEC = ENGINE_ROOT / "specs" / "faces" / "pig_sculpt.json"
PIG_PANEL = (248, 224, 224)
CELL = 315


def _render(paint, size, panel=PANEL):
    canvas = Image.new("RGB", (size, size), panel)
    paint(ImageDraw.Draw(canvas))
    return canvas


def _sheet_cell(recipe, panel):
    """The recipe drawn into a 2x sheet hotspot, downscaled to the 1x cell."""
    drawn = _render(lambda d: recipe(d, (0, 0, CELL * 2, CELL * 2)), CELL * 2, panel)
    return drawn.resize((CELL, CELL), Image.Resampling.LANCZOS)


class CowRecipeTests(unittest.TestCase):
    def test_cover_hero_box_is_the_kit_render_of_the_published_spec(self):
        spec = json.loads(SPEC.read_text(encoding="utf-8"))
        size = 1280
        hero = (size * 0.16, size * 0.14, size * 0.68, size * 0.72)
        kit = _render(lambda d: render_face_front(d, hero, spec), size)
        recipe = _render(lambda d: recipe_cow(d, hero), size)
        self.assertIsNone(ImageChops.difference(kit, recipe).getbbox())

    def test_sheet_cell_matches_the_kit_autofit_cell(self):
        spec = json.loads(SPEC.read_text(encoding="utf-8"))
        kit = render_species_cell(spec, CELL, CELL)
        recipe = _sheet_cell(recipe_cow, PANEL)
        for got, want in zip(_content_bbox(recipe, PANEL), _content_bbox(kit, PANEL)):
            self.assertAlmostEqual(got, want, delta=2)


class PigRecipeTests(unittest.TestCase):
    def test_sheet_cell_matches_the_kit_autofit_cell_of_the_published_spec(self):
        spec = json.loads(PIG_SPEC.read_text(encoding="utf-8"))
        kit = render_species_cell(spec, CELL, CELL)
        recipe = _sheet_cell(recipe_pig, PIG_PANEL)
        for got, want in zip(_content_bbox(recipe, PIG_PANEL), _content_bbox(kit, PIG_PANEL)):
            self.assertAlmostEqual(got, want, delta=2)


class SideRecipeCellTests(unittest.TestCase):
    """Horse and duck sit where render_recipe_cell pasted the same drawing."""

    def _assert_matches_recipe_cell(self, item_id, recipe, inner):
        panel = tuple(PANELS[item_id])
        # Feed the kit the inner drawing so it doesn't call back into the fitted recipe.
        with mock.patch.dict("asset_gen.draw_icons.animals.DRAWERS", {item_id: inner}):
            kit = render_recipe_cell(item_id, CELL, CELL)
        got = _sheet_cell(recipe, panel)
        for g, w in zip(_content_bbox(got, panel), _content_bbox(kit, panel)):
            self.assertAlmostEqual(g, w, delta=2)

    def test_horse_matches_the_kit_recipe_cell(self):
        self._assert_matches_recipe_cell("item_horse", recipe_horse, _draw_horse)

    def test_duck_matches_the_kit_recipe_cell(self):
        self._assert_matches_recipe_cell("item_duck", recipe_duck, _draw_duck)


if __name__ == "__main__":
    unittest.main()
