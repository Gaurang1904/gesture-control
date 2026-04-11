from config import CLICK_COOLDOWN_SECONDS
from config import DOUBLE_CLICK_COOLDOWN_SECONDS
from config import DOUBLE_CLICK_DISTANCE_THRESHOLD
from config import DRAG_HOLD_SECONDS
from config import INDEX_FINGERTIP_ID
from config import INDEX_PIP_ID
from config import MEDIA_TOGGLE_COOLDOWN_SECONDS
from config import MIDDLE_PIP_ID
from config import MIDDLE_TIP_ID
from config import PAUSE_HOLD_SECONDS
from config import PAUSE_TOGGLE_COOLDOWN_SECONDS
from config import PINKY_PIP_ID
from config import PINKY_TIP_ID
from config import PINCH_DISTANCE_THRESHOLD
from config import RING_PIP_ID
from config import RING_TIP_ID
from config import SCROLL_AMOUNT
from config import SCROLL_STEP_THRESHOLD
from config import THUMB_TIP_ID
from config import VOLUME_REPEAT_COOLDOWN_SECONDS
from config import VOLUME_STEP_THRESHOLD
from config import WRIST_ID
from tracking import get_distance
from tracking import get_pixel_coordinates
from tracking import is_finger_up


class CommandState:
    def __init__(self) -> None:
        self.last_click_time = 0.0
        self.last_double_click_time = 0.0
        self.index_pinch_was_active = False
        self.middle_pinch_was_active = False
        self.index_pinch_start_time = None
        self.drag_active = False
        self.previous_scroll_y = None
        self.previous_volume_y = None
        self.last_volume_action_time = 0.0
        self.media_pose_was_active = False
        self.last_media_toggle_time = 0.0


class SystemState:
    def __init__(self) -> None:
        self.paused = False
        self.pause_hold_start_time = None
        self.last_pause_toggle_time = 0.0


def is_open_palm(hand_landmarks) -> bool:
    return (
        is_finger_up(hand_landmarks, INDEX_FINGERTIP_ID, INDEX_PIP_ID)
        and is_finger_up(hand_landmarks, MIDDLE_TIP_ID, MIDDLE_PIP_ID)
        and is_finger_up(hand_landmarks, RING_TIP_ID, RING_PIP_ID)
        and is_finger_up(hand_landmarks, PINKY_TIP_ID, PINKY_PIP_ID)
    )


def is_scroll_mode(hand_landmarks) -> bool:
    index_up = is_finger_up(hand_landmarks, INDEX_FINGERTIP_ID, INDEX_PIP_ID)
    middle_up = is_finger_up(hand_landmarks, MIDDLE_TIP_ID, MIDDLE_PIP_ID)
    ring_up = is_finger_up(hand_landmarks, RING_TIP_ID, RING_PIP_ID)
    pinky_up = is_finger_up(hand_landmarks, PINKY_TIP_ID, PINKY_PIP_ID)
    return index_up and middle_up and not ring_up and not pinky_up


def is_volume_mode(hand_landmarks) -> bool:
    index_up = is_finger_up(hand_landmarks, INDEX_FINGERTIP_ID, INDEX_PIP_ID)
    middle_up = is_finger_up(hand_landmarks, MIDDLE_TIP_ID, MIDDLE_PIP_ID)
    ring_up = is_finger_up(hand_landmarks, RING_TIP_ID, RING_PIP_ID)
    pinky_up = is_finger_up(hand_landmarks, PINKY_TIP_ID, PINKY_PIP_ID)
    return not index_up and not middle_up and ring_up and pinky_up


def update_pause_state(hand_landmarks_by_hand, current_time, system_state) -> tuple[str | None, tuple[int, int, int] | None]:
    left_hand = hand_landmarks_by_hand.get('Left')
    right_hand = hand_landmarks_by_hand.get('Right')
    both_open = (
        left_hand is not None
        and right_hand is not None
        and is_open_palm(left_hand)
        and is_open_palm(right_hand)
    )

    if both_open:
        if system_state.pause_hold_start_time is None:
            system_state.pause_hold_start_time = current_time
        elif (
            current_time - system_state.pause_hold_start_time >= PAUSE_HOLD_SECONDS
            and current_time - system_state.last_pause_toggle_time
            >= PAUSE_TOGGLE_COOLDOWN_SECONDS
        ):
            system_state.paused = not system_state.paused
            system_state.last_pause_toggle_time = current_time
            system_state.pause_hold_start_time = None
            status = 'System: PAUSED' if system_state.paused else 'System: ACTIVE'
            color = (0, 220, 255) if system_state.paused else (0, 255, 0)
            return status, color
    else:
        system_state.pause_hold_start_time = None

    return None, None


def process_command_hand(frame, hand_landmarks, current_point, current_time, state, mouse):
    thumb_point = get_pixel_coordinates(hand_landmarks[THUMB_TIP_ID], frame.shape)
    middle_point = get_pixel_coordinates(hand_landmarks[MIDDLE_TIP_ID], frame.shape)
    wrist_point = get_pixel_coordinates(hand_landmarks[WRIST_ID], frame.shape)

    index_pinch_distance = get_distance(current_point, thumb_point)
    middle_pinch_distance = get_distance(middle_point, thumb_point)
    index_pinch_active = index_pinch_distance < PINCH_DISTANCE_THRESHOLD
    middle_pinch_active = middle_pinch_distance < DOUBLE_CLICK_DISTANCE_THRESHOLD
    scroll_mode = is_scroll_mode(hand_landmarks)
    volume_mode = is_volume_mode(hand_landmarks)
    media_mode = is_open_palm(hand_landmarks)

    overlays = {
        'thumb_point': thumb_point,
        'middle_point': middle_point,
        'wrist_point': wrist_point,
        'scroll_mode': scroll_mode,
        'volume_mode': volume_mode,
        'scroll_direction': None,
        'volume_direction': None,
    }
    action_text = 'Action: ready'
    action_color = (255, 255, 255)
    hint_text = 'Scroll: 2 fingers up'

    if media_mode:
        if (
            not state.media_pose_was_active
            and current_time - state.last_media_toggle_time >= MEDIA_TOGGLE_COOLDOWN_SECONDS
        ):
            mouse.play_pause()
            state.last_media_toggle_time = current_time
            action_text = 'Action: play/pause'
            action_color = (0, 255, 0)
        else:
            action_text = 'Action: media mode'
            action_color = (255, 180, 0)
        hint_text = 'Media: left open hand'
        state.previous_scroll_y = None
        state.previous_volume_y = None
        state.index_pinch_start_time = None
        if state.drag_active:
            mouse.mouse_up()
            state.drag_active = False
    elif volume_mode:
        if state.previous_volume_y is None:
            state.previous_volume_y = wrist_point[1]
        elif current_time - state.last_volume_action_time >= VOLUME_REPEAT_COOLDOWN_SECONDS:
            volume_delta = state.previous_volume_y - wrist_point[1]
            steps = int(abs(volume_delta) / VOLUME_STEP_THRESHOLD)
            if steps > 0:
                if volume_delta > 0:
                    for _ in range(steps):
                        mouse.volume_up()
                    overlays['volume_direction'] = 'UP'
                else:
                    for _ in range(steps):
                        mouse.volume_down()
                    overlays['volume_direction'] = 'DOWN'
                state.last_volume_action_time = current_time
                remainder = abs(volume_delta) % VOLUME_STEP_THRESHOLD
                if volume_delta > 0:
                    state.previous_volume_y = wrist_point[1] - remainder
                else:
                    state.previous_volume_y = wrist_point[1] + remainder
            else:
                state.previous_volume_y = wrist_point[1]
        action_text = 'Action: VOLUME MODE'
        action_color = (255, 120, 0)
        hint_text = 'Volume: move hand up/down'
        state.previous_scroll_y = None
        state.index_pinch_start_time = None
        if state.drag_active:
            mouse.mouse_up()
            state.drag_active = False
    elif scroll_mode:
        if state.previous_scroll_y is not None:
            scroll_delta = state.previous_scroll_y - wrist_point[1]
            if abs(scroll_delta) >= SCROLL_STEP_THRESHOLD:
                direction = 1 if scroll_delta > 0 else -1
                mouse.scroll(direction * SCROLL_AMOUNT)
                overlays['scroll_direction'] = 'UP' if direction > 0 else 'DOWN'
        state.previous_scroll_y = wrist_point[1]
        action_text = 'Action: SCROLL MODE'
        action_color = (0, 220, 255)
        hint_text = 'Scroll: move hand up/down'
        state.previous_volume_y = None
        state.index_pinch_start_time = None
        if state.drag_active:
            mouse.mouse_up()
            state.drag_active = False
    elif middle_pinch_active and not state.middle_pinch_was_active:
        if current_time - state.last_double_click_time >= DOUBLE_CLICK_COOLDOWN_SECONDS:
            mouse.double_click()
            state.last_double_click_time = current_time
            action_text = 'Action: double click'
            action_color = (0, 255, 0)
        else:
            action_text = 'Action: double cooldown'
            action_color = (0, 255, 255)
        state.previous_scroll_y = None
        state.previous_volume_y = None
    elif index_pinch_active and not state.index_pinch_was_active:
        state.index_pinch_start_time = current_time
        action_text = 'Action: pinch start'
        action_color = (255, 0, 255)
        state.previous_scroll_y = None
        state.previous_volume_y = None
    elif index_pinch_active and state.index_pinch_start_time is not None:
        pinch_duration = current_time - state.index_pinch_start_time
        if pinch_duration >= DRAG_HOLD_SECONDS and not state.drag_active:
            mouse.mouse_down()
            state.drag_active = True
            action_text = 'Action: drag start'
            action_color = (0, 255, 0)
        elif state.drag_active:
            action_text = 'Action: dragging'
            action_color = (255, 0, 255)
        else:
            action_text = 'Action: hold for drag'
            action_color = (255, 0, 255)
        state.previous_scroll_y = None
        state.previous_volume_y = None
    elif not index_pinch_active and state.index_pinch_was_active:
        if state.drag_active:
            mouse.mouse_up()
            state.drag_active = False
            action_text = 'Action: drag end'
            action_color = (0, 255, 0)
        elif (
            state.index_pinch_start_time is not None
            and current_time - state.last_click_time >= CLICK_COOLDOWN_SECONDS
        ):
            mouse.click()
            state.last_click_time = current_time
            action_text = 'Action: click'
            action_color = (0, 255, 0)
        else:
            action_text = 'Action: click cooldown'
            action_color = (0, 255, 255)
        state.index_pinch_start_time = None
        state.previous_scroll_y = None
        state.previous_volume_y = None
    elif state.drag_active:
        action_text = 'Action: dragging'
        action_color = (255, 0, 255)
        state.previous_scroll_y = None
        state.previous_volume_y = None
    else:
        state.previous_scroll_y = None
        state.previous_volume_y = None

    state.index_pinch_was_active = index_pinch_active
    state.middle_pinch_was_active = middle_pinch_active
    state.media_pose_was_active = media_mode

    return action_text, action_color, hint_text, overlays


def reset_command_state(state, mouse) -> None:
    state.index_pinch_was_active = False
    state.middle_pinch_was_active = False
    state.index_pinch_start_time = None
    state.previous_scroll_y = None
    state.previous_volume_y = None
    state.media_pose_was_active = False
    if state.drag_active:
        mouse.mouse_up()
        state.drag_active = False
