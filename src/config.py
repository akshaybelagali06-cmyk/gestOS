"""
Central Configuration for gestOS
Provides structured configuration parameters with clean defaults.
"""
from dataclasses import dataclass
import os
import json


@dataclass
class CameraConfig:
    index: int = 0
    width: int = 640
    height: int = 480
    fps: int = 60
    use_dshow: bool = True
    buffer_size: int = 1


@dataclass
class MediaPipeConfig:
    model_complexity: int = 0
    min_detection_confidence: float = 0.7
    min_tracking_confidence: float = 0.7
    max_num_hands: int = 2


@dataclass
class CursorConfig:
    margin_x: int = 100
    margin_y: int = 80
    deadzone_px: float = 2.0
    # One Euro Filter parameters
    one_euro_min_cutoff: float = 1.0
    one_euro_beta: float = 0.05
    one_euro_d_cutoff: float = 1.0


@dataclass
class GestureConfig:
    pinch_start_norm_thresh: float = 0.28
    pinch_release_norm_thresh: float = 0.36
    right_click_norm_thresh: float = 0.28
    right_click_cooldown_sec: float = 0.4
    click_hold_time_sec: float = 0.22
    debounce_frames: int = 2
    scroll_sensitivity: float = 5.0
    scroll_deadzone_px: float = 4.0


@dataclass
class VolumeConfig:
    min_dist_px: float = 25.0
    max_dist_px: float = 200.0
    min_delta_pct: float = 1.5
    update_interval_sec: float = 0.03


@dataclass
class SystemConfig:
    performance_mode: bool = False
    debug: bool = True
    enable_emergency_stop: bool = True
    emergency_key: int = 27  # ESC key ASCII code


class Config:
    def __init__(self):
        self.camera = CameraConfig()
        self.mediapipe = MediaPipeConfig()
        self.cursor = CursorConfig()
        self.gesture = GestureConfig()
        self.volume = VolumeConfig()
        self.system = SystemConfig()

    def set_performance_mode(self, enabled: bool):
        self.system.performance_mode = enabled
        if enabled:
            self.camera.width = 640
            self.camera.height = 480
            self.mediapipe.model_complexity = 0
            self.system.debug = False
        else:
            self.system.debug = True

    def save_to_json(self, filepath: str = "config.json"):
        data = {
            "camera": self.camera.__dict__,
            "mediapipe": self.mediapipe.__dict__,
            "cursor": self.cursor.__dict__,
            "gesture": self.gesture.__dict__,
            "volume": self.volume.__dict__,
            "system": self.system.__dict__,
        }
        with open(filepath, "w") as f:
            json.dump(data, f, indent=4)

    def load_from_json(self, filepath: str = "config.json"):
        if not os.path.exists(filepath):
            return
        try:
            with open(filepath, "r") as f:
                data = json.load(f)
            if "camera" in data:
                self.camera = CameraConfig(**data["camera"])
            if "mediapipe" in data:
                self.mediapipe = MediaPipeConfig(**data["mediapipe"])
            if "cursor" in data:
                self.cursor = CursorConfig(**data["cursor"])
            if "gesture" in data:
                self.gesture = GestureConfig(**data["gesture"])
            if "volume" in data:
                self.volume = VolumeConfig(**data["volume"])
            if "system" in data:
                self.system = SystemConfig(**data["system"])
        except Exception as e:
            print(f"[Config] Error loading configuration from {filepath}: {e}")
