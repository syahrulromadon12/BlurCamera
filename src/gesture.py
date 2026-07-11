"""Gesture detection functions."""

from collections import Counter, deque
from math import hypot

from .config import GestureConfig
from .models import (
    FIST_OFF,
    LOVE_STRONG_BLUR,
    NORMAL,
    OPEN_PALM_BLUR,
    PEACE_STRONG_BLUR,
    POINTING_BLUR,
    THREE_FINGER_STRONG_BLUR,
    GestureResult,
    MIDDLE_BLUR,
)

OVERLAP_THRESHOLD = 0.15


def filter_overlapping_hands(multi_hand_landmarks: list) -> list:
    """Filter out overlapping hand detections, keeping one per cluster."""
    if not multi_hand_landmarks or len(multi_hand_landmarks) <= 1:
        return multi_hand_landmarks

    kept: list = []
    for hand in multi_hand_landmarks:
        wrist = hand.landmark[0]
        is_duplicate = False
        for existing in kept:
            existing_wrist = existing.landmark[0]
            dist = hypot(wrist.x - existing_wrist.x, wrist.y - existing_wrist.y)
            if dist < OVERLAP_THRESHOLD:
                is_duplicate = True
                break
        if not is_duplicate:
            kept.append(hand)
    return kept


def is_finger_open(landmarks: list, tip_id: int, pip_id: int, config: GestureConfig) -> bool:
    """Check if a non-thumb finger is open (tip above PIP joint)."""
    return landmarks[tip_id].y < landmarks[pip_id].y - config.open_margin


def is_finger_closed(landmarks: list, tip_id: int, pip_id: int, config: GestureConfig) -> bool:
    """Check if a non-thumb finger is closed (tip below PIP joint)."""
    return landmarks[tip_id].y > landmarks[pip_id].y + config.closed_margin


def landmark_distance(landmarks: list, first_id: int, second_id: int) -> float:
    """Calculate Euclidean distance between two landmarks."""
    first = landmarks[first_id]
    second = landmarks[second_id]
    return hypot(first.x - second.x, first.y - second.y)


def is_love_gesture(
    landmarks: list,
    middle_closed: bool,
    ring_closed: bool,
    pinky_closed: bool,
    config: GestureConfig,
) -> bool:
    """Check for finger heart gesture (thumb + index close, others closed)."""
    thumb_index_close = landmark_distance(landmarks, 4, 8) < config.love_thumb_index_threshold
    index_tip_above_mcp = landmarks[8].y < landmarks[5].y - config.love_index_mcp_threshold
    thumb_tip_above_wrist = landmarks[4].y < landmarks[0].y - config.love_thumb_wrist_threshold

    return (
        thumb_index_close
        and index_tip_above_mcp
        and thumb_tip_above_wrist
        and middle_closed
        and ring_closed
        and pinky_closed
    )


def is_open_palm(landmarks: list, config: GestureConfig) -> bool:
    """Check for open palm (all fingers extended)."""
    for tip_id, pip_id in [(8, 6), (12, 10), (16, 14), (20, 18)]:
        if not is_finger_open(landmarks, tip_id, pip_id, config):
            return False
    return True


def is_three_finger(landmarks: list, config: GestureConfig) -> bool:
    """Check for three finger gesture (index, middle, ring open, pinky closed)."""
    index_open = is_finger_open(landmarks, 8, 6, config)
    middle_open = is_finger_open(landmarks, 12, 10, config)
    ring_open = is_finger_open(landmarks, 16, 14, config)
    pinky_closed = is_finger_closed(landmarks, 20, 18, config)
    thumb_index_close = landmark_distance(landmarks, 4, 8) < config.love_thumb_index_threshold

    return index_open and middle_open and ring_open and pinky_closed and not thumb_index_close


def detect_gesture(hand_landmarks: list, config: GestureConfig) -> GestureResult:
    """Detect gesture from hand landmarks."""
    landmarks = hand_landmarks.landmark

    index_open = is_finger_open(landmarks, 8, 6, config)
    middle_open = is_finger_open(landmarks, 12, 10, config)
    index_closed = is_finger_closed(landmarks, 8, 6, config)
    middle_closed = is_finger_closed(landmarks, 12, 10, config)
    ring_closed = is_finger_closed(landmarks, 16, 14, config)
    pinky_closed = is_finger_closed(landmarks, 20, 18, config)
    thumb_index_close = landmark_distance(landmarks, 4, 8) < config.love_thumb_index_threshold

    # Check gestures in priority order
    if index_closed and middle_closed and ring_closed and pinky_closed:
        return FIST_OFF

    if is_love_gesture(landmarks, middle_closed, ring_closed, pinky_closed, config):
        return LOVE_STRONG_BLUR

    if is_open_palm(landmarks, config):
        return OPEN_PALM_BLUR

    if is_three_finger(landmarks, config):
        return THREE_FINGER_STRONG_BLUR

    if index_open and middle_closed and ring_closed and pinky_closed and not thumb_index_close:
        return POINTING_BLUR

    if middle_open and index_closed and ring_closed and pinky_closed:
        return MIDDLE_BLUR

    if index_open and middle_open and ring_closed and pinky_closed and not thumb_index_close:
        return PEACE_STRONG_BLUR

    return NORMAL


def combine_hand_gestures(
    hand_landmarks_list: list, config: GestureConfig
) -> GestureResult:
    """Combine gestures from multiple hands, selecting strongest blur."""
    if not hand_landmarks_list:
        return NORMAL

    gestures = [detect_gesture(hand, config) for hand in hand_landmarks_list]
    return max(gestures, key=lambda gesture: gesture.blur_kernel)


def smooth_gesture(
    history: deque[GestureResult], current: GestureResult
) -> GestureResult:
    """Smooth gesture using sliding window majority vote."""
    history.append(current)
    winner_name, _ = Counter(item.name for item in history).most_common(1)[0]
    for item in reversed(history):
        if item.name == winner_name:
            return item
    return current
