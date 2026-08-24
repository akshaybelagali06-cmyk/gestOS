"""
Volume Controller Module
Provides low-latency, continuous Windows system volume control using Pycaw EndpointVolume API.
Also includes fallbacks for Linux and macOS.
"""
import platform
import subprocess
import time
from typing import Optional
import numpy as np
from src.config import VolumeConfig


class VolumeController:
    """
    Continuous master volume controller.
    Uses direct Pycaw EndpointVolume interface on Windows without broken Activate calls.
    """

    def __init__(self, config: Optional[VolumeConfig] = None):
        self.config = config or VolumeConfig()
        self.system = platform.system()
        self.endpoint_volume = None
        self.last_set_pct: float = -1.0
        self.last_update_time: float = 0.0

        if self.system == "Windows":
            try:
                from pycaw.pycaw import AudioUtilities
                speakers = AudioUtilities.GetSpeakers()
                if hasattr(speakers, "EndpointVolume"):
                    self.endpoint_volume = speakers.EndpointVolume
                    # Get current volume as starting point
                    curr_val = self.endpoint_volume.GetMasterVolumeLevelScalar()
                    self.last_set_pct = float(curr_val * 100.0)
            except Exception as e:
                print(f"[VolumeController] Error initializing Pycaw on Windows: {e}")

    def update_volume_from_dist(
        self,
        raw_dist_px: float,
        force: bool = False
    ) -> Optional[float]:
        """
        Map raw pinch pixel distance to 0..100% volume and update system audio.

        Args:
            raw_dist_px: Measured pixel distance between thumb tip and index tip.
            force: If True, bypasses update interval check.

        Returns:
            Current target volume percentage (0..100) or None if gesture invalid.
        """
        now = time.time()
        if not force and (now - self.last_update_time) < self.config.update_interval_sec:
            return self.last_set_pct if self.last_set_pct >= 0 else None

        # Interpolate raw distance to 0..100 percentage
        target_pct = float(np.clip(
            np.interp(
                raw_dist_px,
                [self.config.min_dist_px, self.config.max_dist_px],
                [0.0, 100.0]
            ),
            0.0, 100.0
        ))

        # Check minimum delta threshold to avoid continuous COM bus spam
        if not force and self.last_set_pct >= 0 and abs(target_pct - self.last_set_pct) < self.config.min_delta_pct:
            return self.last_set_pct

        self.set_volume_pct(target_pct)
        self.last_update_time = now
        return target_pct

    def set_volume_pct(self, percent: float):
        """Set master volume percentage (0..100)."""
        percent = float(np.clip(percent, 0.0, 100.0))
        self.last_set_pct = percent

        if self.system == "Windows" and self.endpoint_volume is not None:
            try:
                scalar = percent / 100.0
                self.endpoint_volume.SetMasterVolumeLevelScalar(scalar, None)
            except Exception as e:
                print(f"[VolumeController] Error setting Windows volume: {e}")
        elif self.system == "Darwin":
            subprocess.run(
                ["osascript", "-e", f"set volume output volume {int(percent)}"],
                check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        elif self.system == "Linux":
            subprocess.run(
                ["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{int(percent)}%"],
                check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
