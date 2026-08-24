"""
Calibration Module for gestOS
Allows dynamic measurement of user hand dimensions, active camera margins, and pinch distance bounds.
Saves customized settings to config.json.
"""
import time
from typing import Optional, List, Tuple
from src.config import Config


class CalibrationManager:
    """
    Interactive calibration routine.
    """

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.is_calibrating: bool = False
        self.current_step: int = 0
        self.samples: List[float] = []

    def start_calibration(self):
        self.is_calibrating = True
        self.current_step = 1
        self.samples.clear()
        print("[Calibration] Starting interactive calibration routine...")
        print("  Step 1: Hold thumb and index finger together (Pinch Min)")

    def add_sample(self, val: float):
        if self.is_calibrating:
            self.samples.append(val)

    def next_step(self):
        if not self.is_calibrating:
            return

        if self.current_step == 1:
            if self.samples:
                avg_pinch = sum(self.samples) / len(self.samples)
                # Set pinch start slightly above average closed pinch
                self.config.gesture.pinch_start_norm_thresh = round(avg_pinch * 1.3, 2)
                self.config.gesture.pinch_release_norm_thresh = round(avg_pinch * 1.7, 2)
                print(f"[Calibration] Step 1 Complete. Configured Pinch Start: {self.config.gesture.pinch_start_norm_thresh}")

            self.samples.clear()
            self.current_step = 2
            print("  Step 2: Spread thumb and index finger wide for Volume Max")

        elif self.current_step == 2:
            if self.samples:
                max_vol_dist = sum(self.samples) / len(self.samples)
                self.config.volume.max_dist_px = round(max_vol_dist, 1)
                print(f"[Calibration] Step 2 Complete. Configured Volume Max Dist: {self.config.volume.max_dist_px}")

            self.is_calibrating = False
            self.config.save_to_json()
            print("[Calibration] Calibration saved to config.json successfully!")

    def cancel_calibration(self):
        self.is_calibrating = False
        self.samples.clear()
        print("[Calibration] Calibration cancelled.")
