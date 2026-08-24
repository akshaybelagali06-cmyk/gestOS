"""
Media Controller Module
Handles playback media actions: Play/Pause, Next, Previous track via PyAutoGUI media keys.
"""
import time
import pyautogui


class MediaController:
    """
    Media key automation handler with action cooldown.
    """

    def __init__(self, cooldown_sec: float = 0.8):
        self.cooldown_sec = cooldown_sec
        self.last_action_time: float = 0.0

    def _can_execute(self) -> bool:
        return (time.time() - self.last_action_time) >= self.cooldown_sec

    def play_pause(self) -> bool:
        """Toggle system play/pause."""
        if not self._can_execute():
            return False
        try:
            pyautogui.press("playpause")
            self.last_action_time = time.time()
            print("[Media] Toggled Play/Pause")
            return True
        except Exception as e:
            print(f"[Media] Error toggling play/pause: {e}")
            return False

    def next_track(self) -> bool:
        """Skip to next media track."""
        if not self._can_execute():
            return False
        try:
            pyautogui.press("nexttrack")
            self.last_action_time = time.time()
            print("[Media] Next Track")
            return True
        except Exception as e:
            print(f"[Media] Error skipping track: {e}")
            return False

    def prev_track(self) -> bool:
        """Skip to previous media track."""
        if not self._can_execute():
            return False
        try:
            pyautogui.press("prevtrack")
            self.last_action_time = time.time()
            print("[Media] Previous Track")
            return True
        except Exception as e:
            print(f"[Media] Error skipping track: {e}")
            return False
