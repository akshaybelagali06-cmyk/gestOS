"""
Mouse Controller Module
Dispatches low-latency system mouse movements, clicks, drag operations, and scrolling via PyAutoGUI.
"""
import pyautogui


class MouseController:
    """
    State-managed mouse controller.
    Ensures safe, atomic mouse operations without redundant OS calls.
    """

    def __init__(self):
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0.0

        self.is_down: bool = False
        self.last_pos = (0, 0)

    def move_to(self, x: int, y: int):
        """Move cursor to target screen position."""
        if (x, y) != self.last_pos:
            pyautogui.moveTo(x, y)
            self.last_pos = (x, y)

    def left_click(self):
        """Perform a single left click."""
        pyautogui.click(button="left")

    def right_click(self):
        """Perform a single right click."""
        pyautogui.click(button="right")

    def double_click(self):
        """Perform a double left click."""
        pyautogui.doubleClick(button="left")

    def press_down(self):
        """Press and hold left mouse button for dragging."""
        if not self.is_down:
            pyautogui.mouseDown(button="left")
            self.is_down = True

    def release_up(self):
        """Release left mouse button after dragging."""
        if self.is_down:
            pyautogui.mouseUp(button="left")
            self.is_down = False

    def scroll(self, clicks: int):
        """Scroll vertically by given click count."""
        if clicks != 0:
            pyautogui.scroll(int(clicks))
