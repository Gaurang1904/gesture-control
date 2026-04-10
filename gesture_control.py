import time

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import HandLandmarker
from mediapipe.tasks.python.vision import HandLandmarkerOptions
from mediapipe.tasks.python.vision import RunningMode

from actions import MouseController
from config import INDEX_FINGERTIP_ID
from config import MODEL_PATH
from config import WINDOW_NAME
from gestures import CommandState
from gestures import process_command_hand
from gestures import reset_command_state
from tracking import draw_hand_landmarks
from tracking import get_hand_role
from tracking import get_physical_handedness
from tracking import get_pixel_coordinates
from tracking import map_to_screen
from tracking import smooth_point
from ui import draw_active_area
from ui import draw_status_panel
from ui import setup_preview_window


def build_hand_landmarker() -> HandLandmarker:
    options = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=RunningMode.VIDEO,
        num_hands=2,
        min_hand_detection_confidence=0.7,
        min_hand_presence_confidence=0.7,
        min_tracking_confidence=0.7,
    )
    return HandLandmarker.create_from_options(options)


def main() -> None:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Missing model file: {MODEL_PATH}. "
            "Download the MediaPipe hand landmarker model and place it there."
        )

    mouse = MouseController()
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Could not open the default webcam.")

    setup_preview_window()
    hands = build_hand_landmarker()
    previous_smoothed_points = {"Left": None, "Right": None}
    command_state = CommandState()

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to read a frame from the webcam.")
                break

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            timestamp_ms = int(cv2.getTickCount() / cv2.getTickFrequency() * 1000)
            result = hands.detect_for_video(mp_image, timestamp_ms)

            tracked_hands = set()
            action_text = "Action: ready"
            action_color = (255, 255, 255)
            cursor_text = "Cursor: waiting"
            scroll_hint = "Scroll: 2 fingers up"

            if result.hand_landmarks:
                for hand_landmarks, handedness_list in zip(
                    result.hand_landmarks,
                    result.handedness,
                ):
                    draw_hand_landmarks(frame, hand_landmarks)
                    handedness = get_physical_handedness(
                        handedness_list[0].category_name
                    )
                    tracked_hands.add(handedness)

                    fingertip = hand_landmarks[INDEX_FINGERTIP_ID]
                    fingertip_point = get_pixel_coordinates(fingertip, frame.shape)
                    current_point = smooth_point(
                        previous_smoothed_points[handedness],
                        fingertip_point,
                    )
                    previous_smoothed_points[handedness] = current_point

                    hand_role = get_hand_role(handedness)
                    overlay_color = (
                        (0, 200, 255) if handedness == "Left" else (255, 120, 0)
                    )
                    cv2.circle(frame, current_point, 8, overlay_color, -1)
                    cv2.putText(
                        frame,
                        hand_role,
                        (current_point[0] + 10, current_point[1] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.45,
                        overlay_color,
                        1,
                    )

                    if handedness == "Right":
                        screen_x, screen_y = map_to_screen(current_point, frame.shape)
                        mouse.move_to(screen_x, screen_y)
                        cursor_text = f"Cursor: {screen_x}, {screen_y}"
                        draw_active_area(frame)
                    else:
                        (
                            action_text,
                            action_color,
                            scroll_hint,
                            overlays,
                        ) = process_command_hand(
                            frame=frame,
                            hand_landmarks=hand_landmarks,
                            current_point=current_point,
                            current_time=time.time(),
                            state=command_state,
                            mouse=mouse,
                        )
                        cv2.circle(frame, overlays["thumb_point"], 8, (255, 0, 255), -1)
                        cv2.circle(frame, overlays["middle_point"], 8, (180, 0, 255), -1)
                        cv2.line(
                            frame,
                            current_point,
                            overlays["thumb_point"],
                            (255, 0, 255),
                            2,
                        )
                        cv2.line(
                            frame,
                            overlays["middle_point"],
                            overlays["thumb_point"],
                            (180, 0, 255),
                            2,
                        )
                        if overlays["scroll_mode"]:
                            cv2.circle(
                                frame,
                                overlays["wrist_point"],
                                8,
                                (0, 220, 255),
                                -1,
                            )
                        if overlays["scroll_direction"] is not None:
                            cv2.putText(
                                frame,
                                f"SCROLL {overlays['scroll_direction']}",
                                (22, 136),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.55,
                                (0, 220, 255),
                                2,
                            )

            for hand_name in previous_smoothed_points:
                if hand_name not in tracked_hands:
                    previous_smoothed_points[hand_name] = None

            if "Left" not in tracked_hands:
                reset_command_state(command_state, mouse)

            draw_status_panel(frame, action_text, action_color, cursor_text, scroll_hint)

            cv2.imshow(WINDOW_NAME, frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        hands.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
