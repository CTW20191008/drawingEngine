import unittest

from asset_gen.scenes.camera import cam_point, project_ground


class SceneCameraPartsTests(unittest.TestCase):
    def test_cam_point_matches_the_playground_mapping(self):
        self.assertEqual(cam_point(0.0, 0.50, 0.0), (0.0, 0.60))
        self.assertEqual(cam_point(0.0, 0.50, 0.10), (0.0, 0.60 - 0.102))

    def test_project_ground_keeps_near_objects_larger(self):
        far = project_ground(0.50, 0.40, 750)
        near = project_ground(0.50, 0.90, 750)
        self.assertGreater(near[1], far[1])

    def test_shared_scene_parts_paint_visible_pixels(self):
        from PIL import Image, ImageDraw
        from asset_gen.parts.scene_cloud import paint_scene_cloud
        from asset_gen.parts.scene_person import paint_scene_watcher
        from asset_gen.parts.scene_tree import paint_scene_tree

        for paint in (
            paint_scene_tree,
            paint_scene_cloud,
            lambda draw, box: paint_scene_watcher(draw, box, (64, 124, 168), (72, 48, 36)),
        ):
            image = Image.new("RGB", (200, 200), (246, 241, 231))
            paint(ImageDraw.Draw(image), (10, 10, 180, 180))
            self.assertNotEqual(image.getbbox(), None)
            self.assertNotEqual(set(image.getdata()), {(246, 241, 231)})
