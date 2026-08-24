"""
Mathematical & Filtering Utilities for gestOS
Includes fast geometry helpers and One Euro Filter for adaptive low-latency smoothing.
"""
import math
import time
from typing import Tuple, Optional


def squared_dist_2d(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    """Fast squared Euclidean distance between two 2D points (no sqrt)."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return dx * dx + dy * dy


def euclidean_dist_2d(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    """Euclidean distance between two 2D points."""
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def hand_scale(landmarks, w: float, h: float) -> float:
    """
    Wrist (idx 0) to middle finger MCP (idx 9) distance in pixel space.
    Used to normalize pinch distances for distance-from-camera invariance.
    """
    x0, y0 = landmarks[0].x * w, landmarks[0].y * h
    x9, y9 = landmarks[9].x * w, landmarks[9].y * h
    span = math.hypot(x9 - x0, y9 - y0)
    return max(span, 1e-5)


class LowPassFilter:
    """First-order low-pass filter."""

    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha
        self.y: Optional[float] = None

    def filter(self, x: float, alpha: Optional[float] = None) -> float:
        if alpha is not None:
            self.alpha = alpha
        if self.y is None:
            self.y = x
        else:
            self.y = self.alpha * x + (1.0 - self.alpha) * self.y
        return self.y

    def reset(self):
        self.y = None


class OneEuroFilter:
    """
    1€ Filter: Adaptive low-pass filter for real-time signal smoothing.
    Eliminates jitter during slow motion while maintaining zero lag during fast motion.
    Paper: Casiez et al., "1€ Filter: A Simple Speed-Based Low-Pass Filter for Noisy Input in Interactive Systems" (CHI 2012)
    """

    def __init__(
        self,
        min_cutoff: float = 1.0,
        beta: float = 0.05,
        d_cutoff: float = 1.0,
        freq: float = 60.0
    ):
        self.min_cutoff = float(min_cutoff)
        self.beta = float(beta)
        self.d_cutoff = float(d_cutoff)
        self.freq = float(freq)

        self.x_filter = LowPassFilter()
        self.dx_filter = LowPassFilter()
        self.last_time: Optional[float] = None

    def _alpha(self, cutoff: float, dt: float) -> float:
        tau = 1.0 / (2.0 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def filter(self, x: float, timestamp: Optional[float] = None) -> float:
        if timestamp is None:
            timestamp = time.time()

        if self.last_time is None:
            dt = 1.0 / self.freq
        else:
            dt = max(timestamp - self.last_time, 1e-5)

        self.last_time = timestamp

        # Estimate rate of change (derivative)
        prev_x = self.x_filter.y
        dx = 0.0 if prev_x is None else (x - prev_x) / dt

        # Filter the derivative
        edx = self.dx_filter.filter(dx, self._alpha(self.d_cutoff, dt))

        # Dynamic cutoff frequency based on speed
        cutoff = self.min_cutoff + self.beta * abs(edx)

        # Filter the signal
        return self.x_filter.filter(x, self._alpha(cutoff, dt))

    def reset(self):
        self.x_filter.reset()
        self.dx_filter.reset()
        self.last_time = None


class OneEuroFilter2D:
    """2D wrapper for One Euro Filter (x, y coordinates)."""

    def __init__(
        self,
        min_cutoff: float = 1.0,
        beta: float = 0.05,
        d_cutoff: float = 1.0,
        freq: float = 60.0
    ):
        self.filter_x = OneEuroFilter(min_cutoff, beta, d_cutoff, freq)
        self.filter_y = OneEuroFilter(min_cutoff, beta, d_cutoff, freq)

    def filter(self, x: float, y: float, timestamp: Optional[float] = None) -> Tuple[float, float]:
        fx = self.filter_x.filter(x, timestamp)
        fy = self.filter_y.filter(y, timestamp)
        return fx, fy

    def reset(self):
        self.filter_x.reset()
        self.filter_y.reset()
