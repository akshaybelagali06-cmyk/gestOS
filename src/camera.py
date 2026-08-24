"""
Camera Manager Module
Handles high-speed, low-latency webcam capture using a dedicated background thread.
Ensures zero-backlog latest-frame acquisition without unnecessary frame copies.
"""
import platform
import threading
import time
from typing import Optional, Tuple
import cv2


class CameraManager:
    """
    Threaded, non-blocking Camera Manager.
    Always provides the latest captured frame to eliminate queue buffer lag.
    """

    def __init__(
        self,
        camera_index: int = 0,
        width: int = 640,
        height: int = 480,
        fps: int = 60,
        use_dshow: bool = True
    ):
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.fps = fps
        self.use_dshow = use_dshow

        self.cap: Optional[cv2.VideoCapture] = None
        self.lock = threading.Lock()
        self.frame: Optional[cv2.Mat] = None
        self.ret: bool = False
        self.stopped: bool = True
        self.thread: Optional[threading.Thread] = None
        self.last_frame_time: float = 0.0

    def open(self) -> bool:
        """Initialize the camera hardware and start the capture thread."""
        if self.use_dshow and platform.system() == "Windows":
            self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        else:
            self.cap = cv2.VideoCapture(self.camera_index)

        if not self.cap or not self.cap.isOpened():
            print(f"[ERROR] Camera index {self.camera_index} failed to open.")
            return False

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        # Read initial frame to verify capture stream
        self.ret, self.frame = self.cap.read()
        if not self.ret or self.frame is None:
            print(f"[ERROR] Camera index {self.camera_index} opened but returned no frame.")
            self.cap.release()
            return False

        self.stopped = False
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()

        print(f"[Camera] Started camera thread (index={self.camera_index}, {self.width}x{self.height} @ {self.fps}FPS)")
        return True

    def _capture_loop(self):
        """Background thread continuously grabbing latest camera frames."""
        while not self.stopped:
            if self.cap is None or not self.cap.isOpened():
                break

            ret, frame = self.cap.read()
            if ret and frame is not None:
                with self.lock:
                    self.ret = ret
                    self.frame = frame
                    self.last_frame_time = time.time()
            else:
                time.sleep(0.001)

    def read_latest(self, copy: bool = False) -> Tuple[bool, Optional[cv2.Mat]]:
        """
        Retrieve the latest frame.
        
        Args:
            copy: If True, returns a shallow/deep copy. Defaults to False for zero-copy efficiency.
        """
        with self.lock:
            if not self.ret or self.frame is None:
                return False, None
            return True, (self.frame.copy() if copy else self.frame)

    def is_opened(self) -> bool:
        return not self.stopped and self.cap is not None and self.cap.isOpened()

    def release(self):
        """Cleanly stop capture thread and release hardware resources."""
        self.stopped = True
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.0)
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        print("[Camera] Released camera hardware and terminated thread.")