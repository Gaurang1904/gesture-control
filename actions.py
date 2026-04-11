import pyautogui
from pyautogui import FailSafeException


class MouseController:
    def __init__(self) -> None:
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0

    def move_to(self, x: int, y: int) -> None:
        pyautogui.moveTo(x, y)

    def click(self) -> None:
        pyautogui.click()

    def double_click(self) -> None:
        pyautogui.doubleClick()

    def mouse_down(self) -> None:
        pyautogui.mouseDown()

    def mouse_up(self) -> None:
        pyautogui.mouseUp()

    def scroll(self, amount: int) -> None:
        pyautogui.scroll(amount)

    def volume_up(self) -> None:
        pyautogui.press('volumeup')

    def volume_down(self) -> None:
        pyautogui.press('volumedown')

    def play_pause(self) -> None:
        pyautogui.press('playpause')
