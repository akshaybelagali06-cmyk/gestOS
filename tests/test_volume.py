"""
Unit tests for VolumeController mapping logic.
"""
import unittest
from src.config import VolumeConfig
from src.volume_controller import VolumeController


class TestVolumeController(unittest.TestCase):

    def setUp(self):
        self.config = VolumeConfig(min_dist_px=25.0, max_dist_px=200.0, min_delta_pct=1.5)
        self.vol_ctrl = VolumeController(self.config)

    def test_volume_distance_mapping(self):
        # Distance below min -> 0%
        pct_min = self.vol_ctrl.update_volume_from_dist(10.0, force=True)
        self.assertAlmostEqual(pct_min, 0.0)

        # Distance above max -> 100%
        pct_max = self.vol_ctrl.update_volume_from_dist(250.0, force=True)
        self.assertAlmostEqual(pct_max, 100.0)


if __name__ == "__main__":
    unittest.main()
