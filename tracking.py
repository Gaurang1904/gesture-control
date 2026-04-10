import cv2
import numpy as np
import pyautogui
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmarksConnections

from config import FRAME_MARGIN_RATIO
from config import SMOOTHING_ALPHA


def get_physical_handedness(detected_handedness: str) -> str:
    return "Right" if detected_handedness == "Left" else "Left"


def get_hand_role(handedness: str) -> str:
    return "Command Hand" if handedness == "Left" else "Cursor Hand"


def draw_hand_landmarks(frame: np.ndarray, hand_landmarks) -> None:
    frame_height, frame_width = frame.shape[:2]

    for connection in HandLandmarksConnections.HAND_CONNECTIONS:
        start = hand_landmarks[connection.start]
        end = hand_landmarks[connection.end]
        start_point = (int(start.x * frame_width), int(start.y * frame_height))
        end_point = (int(end.x * frame_width), int(end.y * frame_height))
        cv2.line(frame, start_point, end_point, (0, 255, 0), 2)

    for landmark in hand_landmarks:
        point = (int(landmark.x * frame_width), int(landmark.y * frame_height))
        cv2.circle(frame, point, 4, (0, 200, 255), -1)


def get_pixel_coordinates(landmark, frame_shape: tuple[int, int, int]) -> tuple[int, int]:
    frame_height, frame_width = frame_shape[:2]
    return int(landmark.x * frame_width), int(landmark.y * frame_height)


def smooth_point(
    previous_smoothed_point: tuple[int, int] | None,
    current_point: tuple[int, int],
) -> tuple[int, int]:
    if previous_smoothed_point is None:
        return current_point

    smooth_x = int(
        previous_smoothed_point[0] * (1 - SMOOTHING_ALPHA)
        + current_point[0] * SMOOTHING_ALPHA
    )
    smooth_y = int(
        previous_smoothed_point[1] * (1 - SMOOTHING_ALPHA)
        + current_point[1] * SMOOTHING_ALPHA
    )
    return smooth_x, smooth_y


def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(value, high))


def map_to_screen(
    point: tuple[int, int],
    frame_shape: tuple[int, int, int],
) -> tuple[int, int]:
    frame_height, frame_width = frame_shape[:2]
    margin_x = int(frame_width * FRAME_MARGIN_RATIO)
    margin_y = int(frame_height * FRAME_MARGIN_RATIO)

    active_min_x = margin_x
    active_max_x = frame_width - margin_x
    active_min_y = margin_y
    active_max_y = frame_height - margin_y

    clamped_x = clamp(point[0], active_min_x, active_max_x)
    clamped_y = clamp(point[1], active_min_y, active_max_y)

    normalized_x = (clamped_x - active_min_x) / max(1, active_max_x - active_min_x)
    normalized_y = (clamped_y - active_min_y) / max(1, active_max_y - active_min_y)

    screen_width, screen_height = pyautogui.size()
    screen_x = int(normalized_x * (screen_width - 1))
    screen_y = int(normalized_y * (screen_height - 1))
    return screen_x, screen_y


def get_distance(point_a: tuple[int, int], point_b: tuple[int, int]) -> float:
    return float(np.hypot(point_a[0] - point_b[0], point_a[1] - point_b[1]))


def is_finger_up(hand_landmarks, tip_id: int, pip_id: int) -> bool:
    return hand_landmarks[tip_id].y < hand_landmarks[pip_id].y
