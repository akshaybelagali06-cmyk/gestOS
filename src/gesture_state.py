"""
Gesture State Definitions
Defines state machine states and gesture types for gestOS.
"""
from enum import Enum, auto


class GestureState(Enum):
    IDLE = auto()
    CANDIDATE = auto()
    CONFIRMED = auto()
    ACTIVE = auto()
    RELEASED = auto()


class GestureType(Enum):
    NONE = auto()
    CURSOR_MOVE = auto()
    LEFT_CLICK = auto()
    RIGHT_CLICK = auto()
    DOUBLE_CLICK = auto()
    DRAG = auto()
    SCROLL = auto()
    VOLUME_CONTROL = auto()
    PLAY_PAUSE = auto()
    NEXT_TRACK = auto()
    PREV_TRACK = auto()
    EMERGENCY_STOP = auto()
