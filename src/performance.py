"""
Performance Monitoring Module for gestOS
Provides lightweight real-time measurement of FPS, frame latency, CPU, memory, and breakdown of pipeline steps.
"""
import time
from typing import Dict, Optional
import cv2
import psutil


class PerformanceMonitor:
    """
    Lightweight performance profiler.
    Measures frame timing across camera capture, hand tracking, gesture state engine, and OS action dispatch.
    """

    def __init__(self, sample_interval: float = 0.5):
        self.sample_interval = sample_interval
        self.prev_time = time.time()
        self.frame_count = 0
        self.fps = 0.0

        # Latency breakdown (ms)
        self.capture_time_ms = 0.0
        self.detect_time_ms = 0.0
        self.gesture_time_ms = 0.0
        self.action_time_ms = 0.0
        self.total_latency_ms = 0.0

        # System metrics
        self._last_sys_check = 0.0
        self.cpu_usage_pct = 0.0
        self.memory_usage_mb = 0.0
        self._process = psutil.Process()

    def update_sys_metrics(self):
        now = time.time()
        if now - self._last_sys_check >= 1.0:
            self._last_sys_check = now
            try:
                self.cpu_usage_pct = self._process.cpu_percent()
                self.memory_usage_mb = self._process.memory_info().rss / (1024 * 1024)
            except Exception:
                pass

    def tick_frame(self):
        """Call once per frame iteration to update FPS calculation."""
        self.frame_count += 1
        now = time.time()
        elapsed = now - self.prev_time
        if elapsed >= self.sample_interval:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.prev_time = now
            self.update_sys_metrics()

    def set_timings(
        self,
        capture_ms: float,
        detect_ms: float,
        gesture_ms: float,
        action_ms: float
    ):
        """Record fine-grained millisecond breakdown for current frame."""
        self.capture_time_ms = capture_ms
        self.detect_time_ms = detect_ms
        self.gesture_time_ms = gesture_ms
        self.action_time_ms = action_ms
        self.total_latency_ms = capture_ms + detect_ms + gesture_ms + action_ms

    def render_hud(
        self,
        frame,
        gesture_name: Optional[str] = None,
        state_name: Optional[str] = None
    ):
        """Overlay clean, modern debug HUD on the OpenCV window."""
        h, w, _ = frame.shape
        # Semi-transparent background overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (320, 185), (20, 20, 20), cv2.FILLED)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        # Draw metrics
        color_fps = (0, 255, 0) if self.fps >= 28 else (0, 165, 255)
        cv2.putText(frame, f"FPS: {int(self.fps)}", (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_fps, 2)

        cv2.putText(frame, f"Latency: {self.total_latency_ms:.1f}ms", (20, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        cv2.putText(frame, f"  Detect: {self.detect_time_ms:.1f}ms | Gesture: {self.gesture_time_ms:.1f}ms",
                    (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

        cv2.putText(frame, f"  Action: {self.action_time_ms:.1f}ms | Cap: {self.capture_time_ms:.1f}ms",
                    (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

        cv2.putText(frame, f"CPU: {self.cpu_usage_pct:.1f}% | RAM: {self.memory_usage_mb:.1f}MB",
                    (20, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 255, 180), 1)

        g_str = gesture_name if gesture_name else "NONE"
        s_str = state_name if state_name else "IDLE"
        cv2.putText(frame, f"Gesture: {g_str} [{s_str}]", (20, 155),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 220, 255), 2)
