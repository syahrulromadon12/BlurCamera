"""HUD overlay and landmark drawing."""

import cv2
import mediapipe as mp

from .models import GestureResult


def draw_hud(frame: cv2.Mat, gesture: GestureResult) -> None:
    """Draw heads-up display with gesture info and instructions."""
    cv2.rectangle(frame, (12, 12), (520, 88), (20, 20, 20), -1)
    cv2.putText(
        frame,
        f"Gesture: {gesture.name}",
        (28, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        gesture.color,
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        frame,
        "Q: quit | Point/Middle: blur | Peace/Love: strong | Fist: off | Palm: normal | 3-finger: strong",
        (28, 74),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (230, 230, 230),
        1,
        cv2.LINE_AA,
    )


def draw_landmarks(
    frame: cv2.Mat,
    multi_hand_landmarks: list,
) -> None:
    """Draw hand landmarks on frame."""
    mp_drawing = mp.solutions.drawing_utils
    mp_hands = mp.solutions.hands
    mp_styles = mp.solutions.drawing_styles

    for hand_landmarks in multi_hand_landmarks:
        mp_drawing.draw_landmarks(
            frame,
            hand_landmarks,
            mp_hands.HAND_CONNECTIONS,
            mp_styles.get_default_hand_landmarks_style(),
            mp_styles.get_default_hand_connections_style(),
        )
