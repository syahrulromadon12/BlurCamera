"""Configuration constants for BlurCamera."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CameraConfig:
    """Camera configuration."""

    index: int = 0
    width: int = 640
    height: int = 480


@dataclass(frozen=True)
class DetectionConfig:
    """MediaPipe hand detection configuration."""

    max_num_hands: int = 2
    model_complexity: int = 1
    min_detection_confidence: float = 0.7
    min_tracking_confidence: float = 0.7


@dataclass(frozen=True)
class GestureConfig:
    """Gesture detection thresholds."""

    open_margin: float = 0.025
    closed_margin: float = 0.01
    love_thumb_index_threshold: float = 0.055
    love_index_mcp_threshold: float = 0.01
    love_thumb_wrist_threshold: float = 0.02
    gesture_history_size: int = 9


@dataclass(frozen=True)
class AppConfig:
    """Application configuration."""

    camera: CameraConfig = CameraConfig()
    detection: DetectionConfig = DetectionConfig()
    gesture: GestureConfig = GestureConfig()
