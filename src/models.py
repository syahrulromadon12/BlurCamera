"""Data models and constants for gesture detection."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GestureResult:
    """Result of gesture detection with effect parameters."""

    name: str
    blur_kernel: int
    color: tuple[int, int, int]


# Predefined gesture results
NORMAL = GestureResult("normal", 0, (40, 220, 80))
POINTING_BLUR = GestureResult("pointing: blur", 35, (40, 180, 255))
MIDDLE_BLUR = GestureResult("middle: blur", 35, (80, 120, 255))
PEACE_STRONG_BLUR = GestureResult("peace: strong blur", 55, (255, 180, 40))
LOVE_STRONG_BLUR = GestureResult("love: strong blur", 55, (255, 80, 180))
FIST_OFF = GestureResult("fist: blur off", 0, (120, 120, 255))
OPEN_PALM_BLUR = GestureResult("open palm: normal", 0, (40, 220, 80))
THREE_FINGER_STRONG_BLUR = GestureResult("three finger: strong blur", 75, (200, 100, 255))
