import unittest

from asset_gen.tools.primitives_sheet import NAMES, PANEL, layout_boxes, render_sheet


class PrimitivesSheetTests(unittest.TestCase):
    def test_sheet_labels_match_layout(self):
        self.assertGreaterEqual(len(NAMES), 10)
        self.assertEqual(len(NAMES), len(set(NAMES)), "duplicate sheet labels")
        self.assertEqual([name for name, _box in layout_boxes()], list(NAMES))
        # Core + limb-support primitives must be present for stable body/vehicle art
        for required in (
            "blob",
            "capsule",
            "capsule_between",
            "bent_limb",
            "highlight",
            "finger_fan",
            "ground_shadow",
        ):
            self.assertIn(required, NAMES)

    def test_each_icon_cell_is_not_blank(self):
        image = render_sheet()
        for name, box in layout_boxes():
            crop = image.crop(box)
            colors = crop.getcolors(maxcolors=crop.size[0] * crop.size[1])
            self.assertIsNotNone(colors, name)
            self.assertTrue(any(color != PANEL for _count, color in colors), name)
