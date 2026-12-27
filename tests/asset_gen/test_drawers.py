import subprocess
import sys
import unittest
from pathlib import Path

from asset_gen.cards_loader import load_cards
from asset_gen.draw_icons import DRAWERS
from asset_gen.paths import cards_path
from asset_gen.scenes import is_scene_card

ROOT = Path(__file__).resolve().parents[2]


class DrawerRegistryTests(unittest.TestCase):
    def test_every_ordinary_item_has_a_recipe(self):
        cards = load_cards(cards_path())
        missing = []
        for card in cards:
            if card.get("category") == "Special" or (card.get("ext") or {}).get("special"):
                continue
            if is_scene_card(card):
                continue
            for item in card["items"]:
                if item["id"] not in DRAWERS:
                    missing.append(item["id"])
        self.assertEqual(missing, [])

    def test_ordinary_drawers_are_recipe_aliases(self):
        wrappers = []
        for item_id, drawer in DRAWERS.items():
            name = getattr(drawer, "__name__", "")
            if name.startswith("recipe_") or name == "<lambda>":
                continue
            wrappers.append((item_id, name))
        self.assertEqual(wrappers, [])

    def test_special_card_is_skipped_on_purpose(self):
        result = subprocess.run(
            [
                sys.executable,
                "scripts/generate_assets.py",
                "--images-only",
                "--card",
                "card_special_01",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skip card_special_01: special card", result.stdout)
        self.assertNotIn("missing drawer or panel", result.stdout)
