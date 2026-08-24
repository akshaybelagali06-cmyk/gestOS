"""
OS Controller Facade Module
Coordinates Cursor, Mouse, Volume, and Media controllers into a single unified execution pipeline.
"""
from typing import Dict, Any, Optional
from src.config import Config
from src.cursor_controller import CursorController
from src.mouse_controller import MouseController
from src.volume_controller import VolumeController
from src.media_controller import MediaController
from src.gesture_state import GestureType


class OSController:
    """
    Unified OS Action Dispatcher.
    Interprets gesture engine outputs and executes operating system operations.
    """

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.cursor_ctrl = CursorController(self.config.cursor)
        self.mouse_ctrl = MouseController()
        self.volume_ctrl = VolumeController(self.config.volume)
        self.media_ctrl = MediaController()

    def update_config(self, config: Config):
        self.config = config
        self.cursor_ctrl.update_config(config.cursor)
        self.volume_ctrl.config = config.volume

    def dispatch_gesture_action(
        self,
        gesture_data: Dict[str, Any],
        cam_w: int,
        cam_h: int
    ) -> Optional[str]:
        """
        Execute actions based on gesture intent payload.

        Returns string action name for HUD status display.
        """
        action_name = None

        # 1. Cursor Movement
        cursor_target = gesture_data.get("cursor_target")
        if cursor_target is not None:
            raw_x, raw_y = cursor_target
            sx, sy = self.cursor_ctrl.map_and_smooth(raw_x, raw_y, cam_w, cam_h)
            self.mouse_ctrl.move_to(sx, sy)
            action_name = "CURSOR_MOVE"

        # 2. Left Click
        if gesture_data.get("is_click"):
            self.mouse_ctrl.left_click()
            action_name = "LEFT_CLICK"

        # 3. Right Click
        if gesture_data.get("is_right_click"):
            self.mouse_ctrl.right_click()
            action_name = "RIGHT_CLICK"

        # 4. Drag Start & Drag Release
        if gesture_data.get("is_drag"):
            self.mouse_ctrl.press_down()
            action_name = "DRAGGING"
        elif gesture_data.get("action_release_drag"):
            self.mouse_ctrl.release_up()
            action_name = "RELEASE_DRAG"

        # 5. Scrolling
        scroll_delta = gesture_data.get("scroll_delta", 0.0)
        if scroll_delta != 0.0:
            self.mouse_ctrl.scroll(scroll_delta)
            action_name = f"SCROLL ({int(scroll_delta)})"

        # 6. Volume Control
        volume_pct = gesture_data.get("volume_pct")
        if volume_pct is not None:
            active_vol = self.volume_ctrl.update_volume_from_dist(volume_pct)
            if active_vol is not None:
                action_name = f"VOLUME ({int(active_vol)}%)"

        # 7. Media Control (Play/Pause)
        gesture_type = gesture_data.get("gesture_type")
        if gesture_type == GestureType.PLAY_PAUSE:
            if self.media_ctrl.play_pause():
                action_name = "PLAY_PAUSE"

        return action_name

    def release_all(self):
        """Emergency cleanup: release any held mouse drag states."""
        self.mouse_ctrl.release_up()
        self.cursor_ctrl.reset()