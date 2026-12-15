# -*- coding: utf-8 -*-
import json
import os

SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".copynotify_settings.json")

DEFAULT_SETTINGS = {
    "position": "bottom-right",
    "toast_duration": 1.5,
    "opacity": 0.88,
    "font_size": 13,
    "theme": "dark",
    "language": "uk",
    "sound": True,
    "sound_type": "click",
    "sound_volume": 70,
    "max_preview_chars": 50,
    "autostart": False,
}


def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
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
