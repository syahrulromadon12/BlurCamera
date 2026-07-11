from collections import Counter, deque
from dataclasses import dataclass
from math import hypot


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


@dataclass(frozen=True)
class GestureResult:
    name: str
    blur_kernel: int
    color: tuple[int, int, int]


NORMAL = GestureResult("normal", 0, (40, 220, 80))
POINTING_BLUR = GestureResult("pointing: blur", 35, (40, 180, 255))
FUCK_BLUR = GestureResult("fuck: blur", 35, (80, 120, 255))
PEACE_STRONG_BLUR = GestureResult("peace: strong blur", 55, (255, 180, 40))
LOVE_STRONG_BLUR = GestureResult("love: strong blur", 55, (255, 80, 180))
FIST_OFF = GestureResult("fist: blur off", 0, (120, 120, 255))

OPEN_MARGIN = 0.025
CLOSED_MARGIN = 0.01


def is_finger_open(landmarks, tip_id: int, pip_id: int) -> bool:
    """For non-thumb fingers, the tip is usually above the PIP joint when open."""
    return landmarks[tip_id].y < landmarks[pip_id].y - OPEN_MARGIN


def is_finger_closed(landmarks, tip_id: int, pip_id: int) -> bool:
    return landmarks[tip_id].y > landmarks[pip_id].y + CLOSED_MARGIN


def landmark_distance(landmarks, first_id: int, second_id: int) -> float:
    first = landmarks[first_id]
    second = landmarks[second_id]
    return hypot(first.x - second.x, first.y - second.y)


def is_love_gesture(
    landmarks,
    middle_closed: bool,
    ring_closed: bool,
    pinky_closed: bool,
) -> bool:
    thumb_index_close = landmark_distance(landmarks, 4, 8) < 0.055
    index_tip_above_mcp = landmarks[8].y < landmarks[5].y - 0.01
    thumb_tip_above_wrist = landmarks[4].y < landmarks[0].y - 0.02

    return (
        thumb_index_close
        and index_tip_above_mcp
        and thumb_tip_above_wrist
        and middle_closed
        and ring_closed
        and pinky_closed
    )


def detect_gesture(hand_landmarks) -> GestureResult:
    landmarks = hand_landmarks.landmark

    index_open = is_finger_open(landmarks, 8, 6)
    middle_open = is_finger_open(landmarks, 12, 10)
    ring_open = is_finger_open(landmarks, 16, 14)
    pinky_open = is_finger_open(landmarks, 20, 18)
    index_closed = is_finger_closed(landmarks, 8, 6)
    middle_closed = is_finger_closed(landmarks, 12, 10)
    ring_closed = is_finger_closed(landmarks, 16, 14)
    pinky_closed = is_finger_closed(landmarks, 20, 18)
    thumb_index_close = landmark_distance(landmarks, 4, 8) < 0.055

    if index_closed and middle_closed and ring_closed and pinky_closed:
        return FIST_OFF

    if is_love_gesture(landmarks, middle_closed, ring_closed, pinky_closed):
        return LOVE_STRONG_BLUR

    if index_open and middle_closed and ring_closed and pinky_closed and not thumb_index_close:
        return POINTING_BLUR

    if middle_open and index_closed and ring_closed and pinky_closed:
        return FUCK_BLUR

    if index_open and middle_open and ring_closed and pinky_closed and not thumb_index_close:
        return PEACE_STRONG_BLUR

    return NORMAL


def combine_hand_gestures(hand_landmarks_list) -> GestureResult:
    if not hand_landmarks_list:
        return NORMAL

    gestures = [detect_gesture(hand_landmarks) for hand_landmarks in hand_landmarks_list]
    return max(gestures, key=lambda gesture: gesture.blur_kernel)


def smooth_gesture(history: deque[GestureResult], current: GestureResult) -> GestureResult:
    history.append(current)
    winner_name, _ = Counter(item.name for item in history).most_common(1)[0]
    for item in reversed(history):
        if item.name == winner_name:
            return item
    return current


def apply_blur(frame, kernel_size: int):
    if kernel_size <= 0:
        return frame

    # GaussianBlur needs an odd kernel size.
    if kernel_size % 2 == 0:
        kernel_size += 1

    return cv2.GaussianBlur(frame, (kernel_size, kernel_size), 0)


def draw_hud(frame, gesture: GestureResult) -> None:
    cv2.rectangle(frame, (12, 12), (420, 88), (20, 20, 20), -1)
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
        "Q: quit | Point/Middle: blur | Peace/Love: strong blur | Fist: off",
        (28, 74),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (230, 230, 230),
        1,
        cv2.LINE_AA,
    )


def main() -> None:
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    mp_styles = mp.solutions.drawing_styles

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise SystemExit("Cannot open camera. Check camera permission or try another camera index.")

    gesture_history: deque[GestureResult] = deque(maxlen=9)

    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        model_complexity=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    ) as hands:
        while True:
            ok, frame = camera.read()
            if not ok:
                break

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb_frame.flags.writeable = False
            results = hands.process(rgb_frame)
            rgb_frame.flags.writeable = True

            current_gesture = NORMAL
            if results.multi_hand_landmarks:
                current_gesture = combine_hand_gestures(results.multi_hand_landmarks)

            gesture = smooth_gesture(gesture_history, current_gesture)
            output = apply_blur(frame, gesture.blur_kernel)

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(
                        output,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS,
                        mp_styles.get_default_hand_landmarks_style(),
                        mp_styles.get_default_hand_connections_style(),
                    )

            draw_hud(output, gesture)
            cv2.imshow("Blur Camera - Hand Gesture", output)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
