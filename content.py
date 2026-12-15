# -*- coding: utf-8 -*-
import os
import re


def detect(text: str):
    """Повертає словник з типом контенту, заголовком, тілом та кольором смужки."""
    text = text.strip()
    if not text:
        return None

    # --- URL ---
    m = re.match(r'https?://([^/]+)(/.*)?', text)
    if m:
        domain = m.group(1)
        clean = text
        for prefix in ("https://", "http://", "www."):
            if clean.lower().startswith(prefix):
                clean = clean[len(prefix):]
        return {
            "type": "url",
            "header": f"Посилання • {domain}",
            "body": clean,
            "color": None,
        }

    # --- Kolir HEX ---
    m = re.match(r'^#([0-9a-fA-F]{3,8})$', text)
    if m:
        return {
            "type": "color",
            "header": "Колір • HEX",
            "body": text.upper(),
            "color": text,
        }

    # --- Kolir RGB ---
    m = re.match(r'^rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)$', text, re.I)
    if m:
        hex_color = "#{:02X}{:02X}{:02X}".format(
            int(m.group(1)), int(m.group(2)), int(m.group(3))
        )
        return {
            "type": "color",
            "header": "Колір • RGB",
            "body": text,
            "color": hex_color,
        }

    # --- Шлях до файлу ---
    if os.path.exists(text) or re.match(r'^[a-zA-Z]:\\', text):
        ext = os.path.splitext(text)[1] or "файл"
        return {
            "type": "file",
            "header": f"Файл • {ext}",
            "body": text,
            "color": None,
        }

    # --- Звичайний текст ---
    count = len(text)
    display = text[:45] + ("..." if len(text) > 45 else "")
    return {
        "type": "text",
        "header": f"Скопійовано • {count} симв.",
        "body": display,
        "color": None,
    }
