"""
Hand Tracker Module
Uses MediaPipe 0.10.21 Hands solution for low-latency hand detection and landmark tracking.
"""
from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict, Any
import cv2
import mediapipe as mp
import numpy as np
from src.utils import hand_scale, euclidean_dist_2d, squared_dist_2d


TIP_IDS = [4, 8, 12, 16, 20]
PIP_IDS = [3, 6, 10, 14, 18]


@dataclass
class ProcessedHand:
    label: str  # "Left" or "Right"
    landmarks: Any  # MediaPipe landmark list
    pixel_coords: List[Tuple[int, int]]  # [(x, y), ...]
    fingers_up: List[bool]  # [thumb, index, middle, ring, pinky]
    scale: float  # wrist-to-middle-mcp distance
    thumb_index_norm: float  # thumb-index distance / scale
    thumb_middle_norm: float  # thumb-middle distance / scale


class HandTracker:
    """
    Optimized MediaPipe Hands wrapper for real-time tracking.
    """

    def __init__(
        self,
        static_image_mode: bool = False,
        max_num_hands: int = 2,
        min_detection_confidence: float = 0.7,
        min_tracking_confidence: float = 0.7,
        model_complexity: int = 0
    ):
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

        self.hands = self.mp_hands.Hands(
            static_image_mode=static_image_mode,
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
            model_complexity=model_complexity
        )

    def process(
        self,
        frame: np.ndarray,
        draw_debug: bool = True
    ) -> Tuple[Optional[List[ProcessedHand]], np.ndarray]:
        """
        Process BGR frame and extract hand tracking data.
        
        Args:
            frame: Input BGR frame.
            draw_debug: If True, draws landmark annotations directly on the frame.
        """
        h, w, _ = frame.shape

        # Flip horizontally for natural mirror view
        frame_flipped = cv2.flip(frame, 1)

        # Convert BGR -> RGB
        rgb_frame = cv2.cvtColor(frame_flipped, cv2.COLOR_BGR2RGB)

        # Optimize memory writeability for C++ MediaPipe engine
        rgb_frame.flags.writeable = False
        results = self.hands.process(rgb_frame)
        rgb_frame.flags.writeable = True

        processed_hands: List[ProcessedHand] = []

        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness in zip(
                results.multi_hand_landmarks, results.multi_handedness
            ):
                label = handedness.classification[0].label  # "Left" or "Right"
                lm = hand_landmarks.landmark

                # Extract pixel coordinates
                pixel_coords = [(int(p.x * w), int(p.y * h)) for p in lm]

                # Determine finger extended states
                fingers = []
                # Thumb: compare x relative to PIP landmark based on hand side
                if label == "Right":
                    fingers.append(lm[TIP_IDS[0]].x < lm[PIP_IDS[0]].x)
                else:
                    fingers.append(lm[TIP_IDS[0]].x > lm[PIP_IDS[0]].x)

                # Other fingers: compare y relative to PIP landmark
                for tip, pip in zip(TIP_IDS[1:], PIP_IDS[1:]):
                    fingers.append(lm[tip].y < lm[pip].y)

                # Compute scale invariant factor
                scale = hand_scale(lm, w, h)

                # Compute normalized pinch distances
                t_idx_px = euclidean_dist_2d(pixel_coords[4], pixel_coords[8])
                t_mid_px = euclidean_dist_2d(pixel_coords[4], pixel_coords[12])

                hand_data = ProcessedHand(
                    label=label,
                    landmarks=lm,
                    pixel_coords=pixel_coords,
                    fingers_up=fingers,
                    scale=scale,
                    thumb_index_norm=t_idx_px / scale,
                    thumb_middle_norm=t_mid_px / scale
                )
                processed_hands.append(hand_data)

                # Draw debug landmarks if requested
                if draw_debug:
                    self.mp_drawing.draw_landmarks(
                        frame_flipped,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing_styles.get_default_hand_landmarks_style(),
                        self.mp_drawing_styles.get_default_hand_connections_style()
                    )

        return (processed_hands if processed_hands else None), frame_flipped

    def close(self):
        """Release MediaPipe resources."""
        self.hands.close()