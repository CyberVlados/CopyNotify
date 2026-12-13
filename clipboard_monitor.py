import threading
import time
import pyperclip


class ClipboardMonitor:
    """Слідкує за буфером обміну в окремому потоці та викликає callback при зміні."""

    def __init__(self, callback, poll_interval=0.5, ignore_images=False):
        self.callback = callback
        self.poll_interval = poll_interval
        self.ignore_images = ignore_images
        self._running = False
        self._thread = None
        self._last_value = ""
        self._last_image = None

    def start(self):
        if self._running:
            return
        self._running = True
        try:
            self._last_value = pyperclip.paste() or ""
        except Exception:
            self._last_value = ""
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

    def _loop(self):
        while self._running:
            try:
                value = pyperclip.paste()
            except Exception:
                time.sleep(self.poll_interval)
                continue

            changed = False
            if value != self._last_value:
                self._last_value = value
                changed = True
            elif self.ignore_images is False:
                # простий відстеження змін (текст). Зображення через pyperclip не беруться,
                # тому це достатньо для текстового буфера.
                pass

            if changed and value and value.strip():
                try:
                    self.callback(value)
                except Exception as e:
                    print("Помилка callback clipboard:", e)

            time.sleep(self.poll_interval)
