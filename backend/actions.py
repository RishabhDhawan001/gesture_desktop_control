import pyautogui
pyautogui.FAILSAFE = False

def action_next_tab():
    pyautogui.hotkey("ctrl", "tab")

def action_prev_tab():
    pyautogui.hotkey("ctrl", "shift", "tab")

def action_play_pause():
    try:
        pyautogui.press("playpause")
    except:
        pyautogui.press("space")

ACTIONS = {
    "TAB_NEXT": action_next_tab,
    "TAB_PREV": action_prev_tab,
    "MEDIA_PLAY_PAUSE": action_play_pause
}
