import cv2
import numpy as np
import pyautogui

from config import FRAME_MARGIN_RATIO
from config import PANEL_ACCENT_COLOR
from config import PANEL_BG_COLOR
from config import PANEL_TEXT_COLOR
from config import PANEL_WIDTH
from config import PREVIEW_HEIGHT
from config import PREVIEW_MARGIN
from config import PREVIEW_WIDTH
from config import WINDOW_NAME


def setup_preview_window() -> None:
    screen_width, _ = pyautogui.size()
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, PREVIEW_WIDTH, PREVIEW_HEIGHT)
    cv2.moveWindow(
        WINDOW_NAME,
        screen_width - PREVIEW_WIDTH - PREVIEW_MARGIN,
        PREVIEW_MARGIN,
    )
    cv2.setWindowProperty(WINDOW_NAME, cv2.WND_PROP_TOPMOST, 1)


def draw_status_panel(
    frame: np.ndarray,
    action_text: str,
    action_color: tuple[int, int, int],
    cursor_text: str,
    scroll_hint: str,
) -> None:
    overlay = frame.copy()
    panel_height = 118
    cv2.rectangle(
        overlay,
        (10, 10),
        (10 + PANEL_WIDTH, 10 + panel_height),
        PANEL_BG_COLOR,
        -1,
    )
    cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)

    cv2.putText(
        frame,
        "Hand Control",
        (22, 34),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        PANEL_ACCENT_COLOR,
        2,
    )
    cv2.putText(
        frame,
        cursor_text,
        (22, 58),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        PANEL_TEXT_COLOR,
        1,
    )
    cv2.putText(
        frame,
        action_text,
        (22, 82),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        action_color,
        2,
    )
    cv2.putText(
        frame,
        scroll_hint,
        (22, 106),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.4,
        PANEL_TEXT_COLOR,
        1,
    )


def draw_active_area(frame: np.ndarray) -> None:
    top_left = (
        int(frame.shape[1] * FRAME_MARGIN_RATIO),
        int(frame.shape[0] * FRAME_MARGIN_RATIO),
    )
    bottom_right = (
        int(frame.shape[1] * (1 - FRAME_MARGIN_RATIO)),
        int(frame.shape[0] * (1 - FRAME_MARGIN_RATIO)),
    )
    cv2.rectangle(frame, top_left, bottom_right, (255, 120, 0), 2)
    cv2.putText(
        frame,
        "Active Area",
        (top_left[0], top_left[1] - 8),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (255, 120, 0),
        1,
    )
