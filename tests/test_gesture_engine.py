"""
Unit tests for GestureEngine & Gesture State Machine.
"""
import unittest
from unittest.mock import MagicMock
from src.config import GestureConfig
from src.gesture_engine import GestureEngine
from src.gesture_state import GestureState, GestureType
from src.hand_tracker import ProcessedHand


class TestGestureEngine(unittest.TestCase):

    def setUp(self):
        self.config = GestureConfig(
            pinch_start_norm_thresh=0.28,
            pinch_release_norm_thresh=0.36,
            right_click_norm_thresh=0.28,
            debounce_frames=2,
            click_hold_time_sec=0.22
        )
        self.engine = GestureEngine(self.config)

    def test_initial_state(self):
        self.assertEqual(self.engine.left_pinch_state, GestureState.IDLE)
        self.assertFalse(self.engine.is_dragging)

    def test_right_click_trigger(self):
        hand = ProcessedHand(
            label="Right",
            landmarks=[],
            pixel_coords=[(100, 100)] * 21,
            fingers_up=[True, True, True, False, False],
            scale=100.0,
            thumb_index_norm=0.5,
            thumb_middle_norm=0.20  # Below 0.28 threshold
        )
        res = self.engine.process_hand(hand, 640, 480)
        self.assertTrue(res["is_right_click"])
        self.assertEqual(res["gesture_type"], GestureType.RIGHT_CLICK)

    def test_pinch_debounce_and_click(self):
        hand_pinch = ProcessedHand(
            label="Right",
            landmarks=[],
            pixel_coords=[(100, 100)] * 21,
            fingers_up=[True, True, False, False, False],
            scale=100.0,
            thumb_index_norm=0.20,  # Pinch active
            thumb_middle_norm=0.5
        )

        # Frame 1: Candidate frame 1
        res1 = self.engine.process_hand(hand_pinch, 640, 480)
        self.assertEqual(self.engine.left_pinch_candidate_frames, 1)
        self.assertFalse(res1["is_click"])

        # Frame 2: Candidate frame 2 -> Confirmed
        res2 = self.engine.process_hand(hand_pinch, 640, 480)
        self.assertEqual(self.engine.left_pinch_candidate_frames, 2)
        self.assertEqual(self.engine.left_pinch_state, GestureState.CONFIRMED)

        # Release pinch immediately -> Click
        hand_open = ProcessedHand(
            label="Right",
            landmarks=[],
            pixel_coords=[(100, 100)] * 21,
            fingers_up=[True, True, False, False, False],
            scale=100.0,
            thumb_index_norm=0.50,  # Pinch released
            thumb_middle_norm=0.5
        )
        res3 = self.engine.process_hand(hand_open, 640, 480)
        self.assertTrue(res3["is_click"])
        self.assertEqual(self.engine.left_pinch_state, GestureState.IDLE)


if __name__ == "__main__":
    unittest.main()
