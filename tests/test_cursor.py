"""
Unit tests for CursorController & One Euro Filter.
"""
import unittest
from src.config import CursorConfig
from src.cursor_controller import CursorController
from src.utils import OneEuroFilter, OneEuroFilter2D


class TestCursorController(unittest.TestCase):

    def setUp(self):
        self.config = CursorConfig(margin_x=100, margin_y=80, deadzone_px=2.0)
        self.cursor_ctrl = CursorController(self.config)

    def test_coordinate_mapping(self):
        # Center of camera frame (320, 240) in 640x480 frame
        sx, sy = self.cursor_ctrl.map_and_smooth(320, 240, 640, 480)
        self.assertGreaterEqual(sx, 0)
        self.assertLessEqual(sx, self.cursor_ctrl.screen_w)
        self.assertGreaterEqual(sy, 0)
        self.assertLessEqual(sy, self.cursor_ctrl.screen_h)

    def test_one_euro_filter_stability(self):
        filt = OneEuroFilter(min_cutoff=1.0, beta=0.05)
        # Static signal test: repeated identical values should remain static
        val1 = filt.filter(100.0, timestamp=1.0)
        val2 = filt.filter(100.0, timestamp=1.016)
        val3 = filt.filter(100.0, timestamp=1.032)
        self.assertAlmostEqual(val1, 100.0)
        self.assertAlmostEqual(val3, 100.0)


if __name__ == "__main__":
    unittest.main()
