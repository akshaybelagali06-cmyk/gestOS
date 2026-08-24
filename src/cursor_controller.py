"""
Cursor Controller Module
Provides low-latency, high-precision cursor coordinate mapping and One Euro Filter adaptive smoothing.
"""
import math
from typing import Tuple, Optional
import numpy as np
import pyautogui
from src.config import CursorConfig
from src.utils import OneEuroFilter2D


class CursorController:
    """
    Handles coordinate space translation and adaptive filtering for mouse movement.
    """

    def __init__(self, config: Optional[CursorConfig] = None):
        self.config = config or CursorConfig()
        self.screen_w, self.screen_h = pyautogui.size()

        # Adaptive filter
        self.filter = OneEuroFilter2D(
            min_cutoff=self.config.one_euro_min_cutoff,
            beta=self.config.one_euro_beta,
            d_cutoff=self.config.one_euro_d_cutoff,
            freq=60.0
        )

        self.current_x: float = self.screen_w / 2.0
        self.current_y: float = self.screen_h / 2.0
        self.initialized: bool = False

    def update_config(self, config: CursorConfig):
        self.config = config
        self.filter = OneEuroFilter2D(
            min_cutoff=self.config.one_euro_min_cutoff,
            beta=self.config.one_euro_beta,
            d_cutoff=self.config.one_euro_d_cutoff,
            freq=60.0
        )

    def map_and_smooth(
        self,
        raw_x: float,
        raw_y: float,
        cam_w: int,
        cam_h: int
    ) -> Tuple[int, int]:
        """
        Maps raw camera pixel coordinates to full screen dimensions and applies One Euro Filter.

        Args:
            raw_x: Hand index tip X coordinate in camera space.
            raw_y: Hand index tip Y coordinate in camera space.
            cam_w: Camera frame width.
            cam_h: Camera frame height.

        Returns:
            (screen_x, screen_y) integer pixel coordinates.
        """
        margin_x = self.config.margin_x
        margin_y = self.config.margin_y

        # Interpolate coordinates within control box to screen space
        target_x = np.interp(
            raw_x,
            [margin_x, max(cam_w - margin_x, margin_x + 1)],
            [0, self.screen_w]
        )
        target_y = np.interp(
            raw_y,
            [margin_y, max(cam_h - margin_y, margin_y + 1)],
            [0, self.screen_h]
        )

        # Apply One Euro Adaptive Filter
        if not self.initialized:
            filtered_x, filtered_y = target_x, target_y
            self.initialized = True
        else:
            filtered_x, filtered_y = self.filter.filter(target_x, target_y)

        # Apply deadzone to suppress minor tremor when static
        dx = filtered_x - self.current_x
        dy = filtered_y - self.current_y
        dist = math.hypot(dx, dy)

        if dist >= self.config.deadzone_px:
            self.current_x = filtered_x
            self.current_y = filtered_y

        # Clip within screen boundaries
        final_x = int(np.clip(self.current_x, 0, self.screen_w - 1))
        final_y = int(np.clip(self.current_y, 0, self.screen_h - 1))

        return final_x, final_y

    def reset(self):
        """Reset cursor filter history."""
        self.filter.reset()
        self.initialized = False
