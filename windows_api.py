# -*- coding: utf-8 -*-
import sys
import ctypes
from ctypes import wintypes
import winreg

user32 = ctypes.windll.user32
dwmapi = ctypes.windll.dwmapi
shell32 = ctypes.windll.shell32
kernel32 = ctypes.windll.kernel32

# --- Стлі фонові стилі ---
WS_EX_TRANSPARENT = 0x00000020
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOOLWINDOW = 0x00000080
GWL_EXSTYLE = -20

# --- DWM ---
DWMWA_WINDOW_CORNER_PREFERENCE = 33
DWMWA_SYSTEMBACKDROP_TYPE = 38
DWMWCP_ROUND = 2
DWMSBT_ACRYLIC = 2

# --- Acrylic fallback ---
ACCENT_ENABLE_ACRYLICBLURBEHIND = 4
WCA_ACRYLICALLOWED = 19


class ACCENTPOLICY(ctypes.Structure):
    _fields_ = [
        ("AccentState", ctypes.c_int),
        ("AccentFlags", ctypes.c_int),
        ("GradientColor", ctypes.c_int),
        ("AnimationId", ctypes.c_int),
    ]


class WINCOMPATTRDATA(ctypes.Structure):
    _fields_ = [
        ("Attribute", ctypes.c_int),
        ("Data", ctypes.POINTER(ACCENTPOLICY)),
        ("SizeOfData", ctypes.c_size_t),
    ]


def set_ex_style(hwnd, add_flags, remove_flags=0):
    current = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    current = (current | add_flags) & ~remove_flags
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, current)


def set_rounded_corners(hwnd, enabled=True):
    val = ctypes.c_int(DWMWCP_ROUND if enabled else 0)
    dwmapi.DwmSetWindowAttribute(
        hwnd, DWMWA_WINDOW_CORNER_PREFERENCE,
        ctypes.byref(val), ctypes.sizeof(val)
    )


def set_acrylic_backdrop(hwnd, color=0x881C1E23):
    """Спроба ввімкнути нативний Acrylic/Mica (Win11)."""
    val = ctypes.c_int(DWMSBT_ACRYLIC)
    result = dwmapi.DwmSetWindowAttribute(
        hwnd, DWMWA_SYSTEMBACKDROP_TYPE,
        ctypes.byref(val), ctypes.sizeof(val)
    )
    if result == 0:
        return True

    # Fallback: SetWindowCompositionAttribute
    accent = ACCENTPOLICY(ACCENT_ENABLE_ACRYLICBLURBEHIND, 0, color, 0)
    data = WINCOMPATTRDATA(WCA_ACRYLICALLOWED, ctypes.byref(accent), ctypes.sizeof(accent))

    set_wca = user32.SetWindowCompositionAttribute
    set_wca.argtypes = [wintypes.HWND, ctypes.POINTER(WINCOMPATTRDATA), ctypes.c_ulong]
    set_wca.restype = wintypes.BOOL
    return bool(set_wca(hwnd, ctypes.byref(data), ctypes.sizeof(data)))


def is_fullscreen_or_game():
    """SHQueryUserNotificationState — повертає True якщо екран зайнятий ігрою/проводником у повноекранному режимі."""
    try:
        state = ctypes.c_int()
        shell32.SHQueryUserNotificationState(ctypes.byref(state))
        # QUNS_NOTIFICATION_MODE = 1 (звичайний режим)
        return state.value != 1
    except Exception:
        return False


def play_click():
    try:
        kernel32.Beep(900, 40)
    except Exception:
        pass


# --- Реєстр автозапуску ---
APP_NAME = "CopyNotify"
REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"


def is_autostart_enabled():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_READ)
        try:
            winreg.QueryValueEx(key, APP_NAME)
            return True
        except FileNotFoundError:
            return False
        finally:
            key.Close()
    except Exception:
        return False


def set_autostart(enable: bool):
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE)
        try:
            if enable:
                exe = sys_executable()
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{exe}" --tray')
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
            return True
        finally:
            key.Close()
    except Exception as e:
        print("Автозапуск помилка:", e)
        return False


def sys_executable():
    import sys
    return sys.executable
