import unittest
from asset_gen.geom.curves import smooth_open

class CurveTests(unittest.TestCase):
    def test_smooth_increases_point_count(self):
        pts = [(-1, 0), (0, -0.5), (1, 0)]
        out = smooth_open(pts, samples_per_seg=4)
        self.assertGreater(len(out), len(pts))

    def test_smooth_keeps_endpoints(self):
        pts = [(-1, 0), (0, -0.5), (1, 0)]
        out = smooth_open(pts, samples_per_seg=4)
        self.assertEqual(out[0], pts[0])
        self.assertEqual(out[-1], pts[-1])
