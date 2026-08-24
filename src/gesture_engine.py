"""
Gesture Engine Module
Implements a temporal gesture state machine with hysteresis, debouncing, and temporal confirmation.
Prevents false-positive triggers and accidental repeated actions.
"""
import time
from typing import Optional, Tuple, Dict, Any
from src.config import GestureConfig
from src.gesture_state import GestureState, GestureType
from src.hand_tracker import ProcessedHand
from src.utils import euclidean_dist_2d, squared_dist_2d


class GestureEngine:
    """
    Robust State Machine driven Gesture Engine.
    Processes hand landmark data across frames and emits clean gesture intents.
    """

    def __init__(self, config: Optional[GestureConfig] = None):
        self.config = config or GestureConfig()

        # Left pinch (Thumb + Index) state machine
        self.left_pinch_state = GestureState.IDLE
        self.left_pinch_start_time: float = 0.0
        self.left_pinch_candidate_frames: int = 0
        self.is_dragging: bool = False

        # Right click (Thumb + Middle) cooldown
        self.last_right_click_time: float = 0.0

        # Scroll state tracking
        self.scroll_prev_y: Optional[float] = None
        self.is_scrolling: bool = False

        # Open palm / Media control timer
        self.open_palm_start_time: float = 0.0
        self.last_media_trigger_time: float = 0.0

    def process_hand(
        self,
        hand: ProcessedHand,
        cam_w: int,
        cam_h: int
    ) -> Dict[str, Any]:
        """
        Process a single hand state and evaluate active gestures.

        Returns a dictionary containing gesture intent metadata:
            {
                "gesture_type": GestureType,
                "gesture_state": GestureState,
                "cursor_target": Tuple[float, float] or None,
                "scroll_delta": float,
                "volume_pct": float or None,
                "is_drag": bool,
                "is_click": bool,
                "is_right_click": bool,
            }
        """
        now = time.time()
        result: Dict[str, Any] = {
            "gesture_type": GestureType.NONE,
            "gesture_state": GestureState.IDLE,
            "cursor_target": None,
            "scroll_delta": 0.0,
            "volume_pct": None,
            "is_drag": False,
            "is_click": False,
            "is_right_click": False,
            "action_release_drag": False,
        }

        # Handle RIGHT HAND (Cursor & Mouse actions)
        if hand.label == "Right":
            thumb_up, index_up, middle_up, ring_up, pinky_up = hand.fingers_up
            coords = hand.pixel_coords

            # ---------------- 1. RIGHT CLICK (Thumb + Middle pinch) ----------------
            if (
                hand.thumb_middle_norm < self.config.right_click_norm_thresh
                and (now - self.last_right_click_time) > self.config.right_click_cooldown_sec
            ):
                self.last_right_click_time = now
                result["gesture_type"] = GestureType.RIGHT_CLICK
                result["gesture_state"] = GestureState.ACTIVE
                result["is_right_click"] = True
                self.scroll_prev_y = None
                return result

            # ---------------- 2. SCROLL (Index + Middle up, Ring + Pinky down) ----------------
            if index_up and middle_up and not ring_up and not pinky_up:
                mid_y = (coords[8][1] + coords[12][1]) / 2.0
                if self.scroll_prev_y is not None:
                    delta_y = self.scroll_prev_y - mid_y
                    if abs(delta_y) > self.config.scroll_deadzone_px:
                        result["gesture_type"] = GestureType.SCROLL
                        result["gesture_state"] = GestureState.ACTIVE
                        result["scroll_delta"] = delta_y * self.config.scroll_sensitivity
                self.scroll_prev_y = mid_y
                return result
            else:
                self.scroll_prev_y = None

            # ---------------- 3. CURSOR MOVEMENT & PINCH/CLICK/DRAG ----------------
            if index_up:
                # Target coordinate is index finger tip (landmark 8)
                ix, iy = coords[8][0], coords[8][1]
                result["cursor_target"] = (float(ix), float(iy))
                result["gesture_type"] = GestureType.CURSOR_MOVE
                result["gesture_state"] = GestureState.ACTIVE

            # Evaluate Thumb-Index Pinch State Machine with Hysteresis
            is_pinching = (
                hand.thumb_index_norm < self.config.pinch_start_norm_thresh
                if self.left_pinch_state == GestureState.IDLE
                else hand.thumb_index_norm < self.config.pinch_release_norm_thresh
            )

            if is_pinching:
                if self.left_pinch_state == GestureState.IDLE:
                    self.left_pinch_candidate_frames += 1
                    if self.left_pinch_candidate_frames >= self.config.debounce_frames:
                        self.left_pinch_state = GestureState.CONFIRMED
                        self.left_pinch_start_time = now
                elif self.left_pinch_state == GestureState.CONFIRMED:
                    held_time = now - self.left_pinch_start_time
                    if held_time >= self.config.click_hold_time_sec and not self.is_dragging:
                        self.left_pinch_state = GestureState.ACTIVE
                        self.is_dragging = True
                        result["is_drag"] = True
                        result["gesture_type"] = GestureType.DRAG
                        result["gesture_state"] = GestureState.ACTIVE
            else:
                # Pinch released
                if self.left_pinch_state in (GestureState.CONFIRMED, GestureState.ACTIVE):
                    held_time = now - self.left_pinch_start_time
                    if self.is_dragging:
                        result["action_release_drag"] = True
                        self.is_dragging = False
                    elif held_time <= self.config.click_hold_time_sec:
                        result["is_click"] = True
                        result["gesture_type"] = GestureType.LEFT_CLICK
                        result["gesture_state"] = GestureState.ACTIVE

                self.left_pinch_state = GestureState.IDLE
                self.left_pinch_candidate_frames = 0

        # Handle LEFT HAND (Volume & Media Controls)
        elif hand.label == "Left":
            coords = hand.pixel_coords
            all_fingers_up = all(hand.fingers_up)

            if all_fingers_up:
                # Open Palm gesture -> Play/Pause media toggle with hold confirmation
                if self.open_palm_start_time == 0.0:
                    self.open_palm_start_time = now
                elif (now - self.open_palm_start_time) > 0.4 and (now - self.last_media_trigger_time) > 1.0:
                    self.last_media_trigger_time = now
                    result["gesture_type"] = GestureType.PLAY_PAUSE
                    result["gesture_state"] = GestureState.ACTIVE
            else:
                self.open_palm_start_time = 0.0

                # Continuous Volume Control via Thumb-Index distance
                raw_dist = euclidean_dist_2d(coords[4], coords[8])
                result["gesture_type"] = GestureType.VOLUME_CONTROL
                result["gesture_state"] = GestureState.ACTIVE
                result["volume_pct"] = raw_dist

        return result

    def reset(self):
        """Reset internal state machine."""
        self.left_pinch_state = GestureState.IDLE
        self.left_pinch_start_time = 0.0
        self.left_pinch_candidate_frames = 0
        self.is_dragging = False
        self.scroll_prev_y = None
        self.open_palm_start_time = 0.0