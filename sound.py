# -*- coding: utf-8 -*-
import math
import struct
import wave
import io

from PyQt6.QtCore import QUrl
from PyQt6.QtMultimedia import QSoundEffect
from PyQt6.QtWidgets import QApplication


def _generate_wav(freq_hz, duration_ms, volume=0.5, sample_rate=44100, wave_type="sine"):
    """Генерує WAV аудіо в пам'яті (байти)."""
    n_samples = int(sample_rate * duration_ms / 1000)
    buf = io.BytesIO()

    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)

        for i in range(n_samples):
            t = i / sample_rate
            if wave_type == "sine":
                val = math.sin(2 * math.pi * freq_hz * t)
            elif wave_type == "square":
                val = 1.0 if math.sin(2 * math.pi * freq_hz * t) >= 0 else -1.0
            elif wave_type == "sawtooth":
                val = 2 * (t * freq_hz - math.floor(t * freq_hz + 0.5))
            else:
                val = math.sin(2 * math.pi * freq_hz * t)

            # envolope (fade in/out щоб не було клацання)
            attack = min(0.05, duration_ms / 1000 / 4)
            decay = min(0.05, duration_ms / 1000 / 4)
            if t < attack:
                env = t / attack
            elif t > duration_ms / 1000 - decay:
                env = (duration_ms / 1000 - t) / decay
            else:
                env = 1.0

            sample = int(val * env * volume * 32767)
            buf.write(struct.pack('<h', sample))

    buf.seek(0)
    return buf.read()


# Попередньо згенеровані звуки
_SOUNDS_CACHE = {}


def _get_sound_data(sound_type: str):
    """Повертає байти WAV для типу звуку."""
    if sound_type in _SOUNDS_CACHE:
        return _SOUNDS_CACHE[sound_type]

    if sound_type == "click":
        # коротке мікроклацання
        data = _generate_wav(800, 60, volume=0.6, wave_type="square")
    elif sound_type == "pop":
        # м'яке плискання
        data = _generate_wav(600, 80, volume=0.5, wave_type="sine")
    elif sound_type == "ding":
        # дзин (дві ноти)
        data = _generate_wav(1000, 100, volume=0.5, wave_type="sine")
    elif sound_type == "wood":
        # деревина (нича fréquence)
        data = _generate_wav(300, 120, volume=0.5, wave_type="square")
    elif sound_type == "none":
        data = b""
    else:
        data = _generate_wav(800, 60, volume=0.6, wave_type="square")

    _SOUNDS_CACHE[sound_type] = data
    return data


class SoundManager:
    """Керує відтворенням звуків при копіюванні."""

    def __init__(self):
        self.sound_effect = QSoundEffect()
        self.sound_effect.setLoopCount(1)
        self.enabled = True
        self.sound_type = "click"
        self.volume = 0.7

    def set_enabled(self, enabled: bool):
        self.enabled = enabled

    def set_type(self, sound_type: str):
        self.sound_type = sound_type

    def set_volume(self, volume: int):
        """volume: 0-100"""
        self.volume = volume / 100.0
        self.sound_effect.setVolume(self.volume)

    def play(self):
        if not self.enabled:
            return

        data = _get_sound_data(self.sound_type)
        if not data:
            return

        self.sound_effect.setSource(QUrl.fromLocalFile(""))  # скидання
        # Створюємо тимчасовий файл або використовуємо setSource з даними
        # QSoundEffect не підтримує відтворення з байтів безпосередньо,
        # тому записуємо в тимчасовий файл
        import tempfile
        import os
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        tmp.write(data)
        tmp.close()
        self.sound_effect.setSource(QUrl.fromLocalFile(tmp.name))
        self.sound_effect.setVolume(self.volume)
        self.sound_effect.play()

        # видаляємо тимчасовий файл пізніше
        import threading
        def cleanup():
            import time
            time.sleep(1)
            try:
                os.unlink(tmp.name)
            except Exception:
                pass
        threading.Thread(target=cleanup, daemon=True).start()
