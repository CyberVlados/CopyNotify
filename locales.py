# -*- coding: utf-8 -*-
"""Локалізація інтерфейсу CopyNotify (uk / en)."""

LANGUAGES = {
    "uk": "Українська",
    "en": "English",
}

TRANSLATIONS = {
    "uk": {
        "app_name": "CopyNotify",
        "app_subtitle": "сповіщення про буфер обміну",
        "status_monitoring": "Моніторинг…",
        "status_saved": "Налаштування збережено",
        "status_last": "Останнє: {}",
        "position_label": "Де показувати сповіщення",
        "duration_label": "Тривалість сповіщення (секунд)",
        "width_label": "Ширина сповіщення",
        "font_size_label": "Розмір шрифту",
        "opacity_label": "Прозорість сповіщень",
        "theme_label": "Тема оформлення",
        "language_label": "Мова інтерфейсу",
        "autostart_label": "Автозапуск разом із Windows",
        "btn_history": "Історія копійованих",
        "btn_save": "Зберегти",
        "btn_test": "Перевірити зараз",
        "toast_test": "Тестове сповіщення CopyNotify працює!",
        "error_autostart": "Не вдалося змінити автозапуск. Запустіть програму від імені адміністратора.",
        "history_title": "CopyNotify — Історія",
        "history_label": "Скопійоване",
        "btn_copy_selected": "Скопіювати обране",
        "btn_clear": "Очистити",
        "btn_close": "Закрити",
        "pos_top_left": "Вгору ліворуч",
        "pos_top_center": "Вгору по центру",
        "pos_top_right": "Вгору праворуч",
        "pos_middle_left": "По центру ліворуч",
        "pos_middle_center": "По центру екрана",
        "pos_middle_right": "По центру праворуч",
        "pos_bottom_left": "Внизу ліворуч",
        "pos_bottom_center": "Внизу по центру",
        "pos_bottom_right": "Внизу праворуч",
        "size_small": "Малий",
        "size_medium": "Середній",
        "size_large": "Великий",
    },
    "en": {
        "app_name": "CopyNotify",
        "app_subtitle": "clipboard notifications",
        "status_monitoring": "Monitoring…",
        "status_saved": "Settings saved",
        "status_last": "Last: {}",
        "position_label": "Where to show notifications",
        "duration_label": "Notification duration (seconds)",
        "width_label": "Notification width",
        "font_size_label": "Font size",
        "opacity_label": "Notification opacity",
        "theme_label": "Appearance theme",
        "language_label": "Interface language",
        "autostart_label": "Run with Windows",
        "btn_history": "Clipboard history",
        "btn_save": "Save",
        "btn_test": "Test now",
        "toast_test": "CopyNotify test notification is working!",
        "error_autostart": "Failed to change autostart. Run the program as administrator.",
        "history_title": "CopyNotify — History",
        "history_label": "Copied items",
        "btn_copy_selected": "Copy selected",
        "btn_clear": "Clear",
        "btn_close": "Close",
        "pos_top_left": "Top left",
        "pos_top_center": "Top center",
        "pos_top_right": "Top right",
        "pos_middle_left": "Middle left",
        "pos_middle_center": "Center screen",
        "pos_middle_right": "Middle right",
        "pos_bottom_left": "Bottom left",
        "pos_bottom_center": "Bottom center",
        "pos_bottom_right": "Bottom right",
        "size_small": "Small",
        "size_medium": "Medium",
        "size_large": "Large",
    },
}


def t(key, lang="uk", *args):
    """Отримати переклад за ключем."""
    table = TRANSLATIONS.get(lang, TRANSLATIONS["uk"])
    text = table.get(key, key)
    if args:
        try:
            text = text.format(*args)
        except Exception:
            pass
    return text
