"""BlurCamera - Hand gesture based camera blur."""

import argparse
import sys
from collections import deque

try:
    import cv2
    import mediapipe as mp
except ModuleNotFoundError as exc:
    missing = exc.name or "dependency"
    raise SystemExit(
        f"Missing dependency: {missing}\n\n"
        "Install dependencies first:\n"
        "  python3 -m venv .venv\n"
        "  source .venv/bin/activate\n"
        "  pip install -r requirements.txt\n\n"
        "If mediapipe is not available for your Python version, use Python 3.11 or 3.12."
    ) from exc

from src.blur import apply_blur
from src.camera import Camera
from src.config import AppConfig, CameraConfig, DetectionConfig, GestureConfig
from src.gesture import combine_hand_gestures, filter_overlapping_hands, smooth_gesture
from src.hud import draw_hud, draw_landmarks
from src.models import NORMAL


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="BlurCamera - Apply blur based on hand gestures",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Gestures:
  Pointing      - Blur (medium)
  Middle finger - Blur (medium)
  Peace         - Strong blur
  Love          - Strong blur
  Open palm     - Normal (no blur)
  Three finger  - Strong blur
  Fist          - No blur
        """,
    )
    parser.add_argument(
        "-c", "--camera",
        type=int,
        default=0,
        help="Camera index (default: 0)",
    )
    parser.add_argument(
        "-d", "--detection-confidence",
        type=float,
        default=0.6,
        help="Minimum detection confidence (default: 0.6)",
    )
    parser.add_argument(
        "-t", "--tracking-confidence",
        type=float,
        default=0.6,
        help="Minimum tracking confidence (default: 0.6)",
    )
    parser.add_argument(
        "--max-hands",
        type=int,
        default=2,
        help="Maximum number of hands to detect (default: 2)",
    )
    parser.add_argument(
        "--history-size",
        type=int,
        default=9,
        help="Gesture smoothing history size (default: 9)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.2.0",
    )
    return parser.parse_args()


def main() -> None:
    """Main application entry point."""
    args = parse_args()

    config = AppConfig(
        camera=CameraConfig(index=args.camera),
        detection=DetectionConfig(
            max_num_hands=args.max_hands,
            min_detection_confidence=args.detection_confidence,
            min_tracking_confidence=args.tracking_confidence,
        ),
        gesture=GestureConfig(gesture_history_size=args.history_size),
    )

    mp_hands = mp.solutions.hands

    gesture_history: deque = deque(maxlen=config.gesture.gesture_history_size)

    with Camera(config.camera) as camera, mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=config.detection.max_num_hands,
        model_complexity=config.detection.model_complexity,
        min_detection_confidence=config.detection.min_detection_confidence,
        min_tracking_confidence=config.detection.min_tracking_confidence,
    ) as hands:
        while True:
            ok, frame = camera.read()
            if not ok or frame is None:
                print("Warning: Failed to read frame, retrying...", file=sys.stderr)
                continue

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb_frame.flags.writeable = False
            results = hands.process(rgb_frame)
            rgb_frame.flags.writeable = True

            current_gesture = NORMAL
            if results.multi_hand_landmarks:
                results.multi_hand_landmarks = filter_overlapping_hands(
                    results.multi_hand_landmarks
                )
                current_gesture = combine_hand_gestures(
                    results.multi_hand_landmarks, config.gesture
                )

            gesture = smooth_gesture(gesture_history, current_gesture)
            output = apply_blur(frame, gesture.blur_kernel)

            if results.multi_hand_landmarks:
                draw_landmarks(output, results.multi_hand_landmarks)

            draw_hud(output, gesture)
            cv2.imshow("Blur Camera - Hand Gesture", output)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
