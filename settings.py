import json
import os
import sys
import winreg
from pathlib import Path

SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".copynotify_settings.json")

DEFAULT_SETTINGS = {
    "position": "bottom-right",      # bottom-right, bottom-left, top-right, top-left
    "toast_duration": 4,             # секунди
    "max_history": 50,
    "show_toast": True,
    "show_history_window": True,
    "theme": "dark",                 # dark / light
    "opacity": 0.95,
    "font_size": 10,
    "autostart": True,
    "ignore_images": False,
    "max_preview_chars": 200,
}


def get_settings_path():
    return SETTINGS_FILE


def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            # сливаємо з дефолтними, щоб нові ключі не впали
            merged = dict(DEFAULT_SETTINGS)
            merged.update(data)
            return merged
        except Exception:
            return dict(DEFAULT_SETTINGS)
    return dict(DEFAULT_SETTINGS)


def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print("Не вдалося зберегти налаштування:", e)
        return False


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
    """Увімкнути/вимкнути автозапуск через реєстр Windows (поточний користувач)."""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE)
        try:
            if enable:
                exe_path = sys.executable
                # якщо запускаємо через .py, вказуємо шлях до самого скрипта
                if exe_path.lower().endswith("pythonw.exe") or exe_path.lower().endswith("python.exe"):
                    script = os.path.abspath(__file__)
                    # знаходимо корінь проєкту (де лежить main.py)
                    project_root = os.path.dirname(os.path.abspath(__file__))
                    main_py = os.path.join(project_root, "main.py")
                    if os.path.exists(main_py):
                        value = f'"{exe_path}" "{main_py}"'
                    else:
                        value = f'"{exe_path}"'
                else:
                    value = f'"{exe_path}"'
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, value)
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
            return True
        finally:
            key.Close()
    except PermissionError:
        print("Немає прав на зміну реєстру")
        return False
    except Exception as e:
        print("Помилка автозапуску:", e)
        return False


def get_screen_size():
    try:
        import ctypes
        user32 = ctypes.windll.user32
        return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    except Exception:
        return 1920, 1080
