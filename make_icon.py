# -*- coding: utf-8 -*-
"""Генерує icon.ico на основі опису лого CopyNotify."""
try:
    from PIL import Image, ImageDraw
except ImportError:
    print("Потрібно встановити Pillow: pip install pillow")
    raise SystemExit(1)

import os

# кольори з твого лого
BLUE_DARK = "#0057FF"      # синій тінь
BLUE_LIGHT = "#00B4FF"     # світло-синій квадрат
ORANGE = "#FF9900"         # оранжева крапка
WHITE = "#FFFFFF"

def make_png(size, path):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    pad = int(size * 0.08)
    # синя тінь (задній квадрат з зміщенням)
    shadow_off = int(size * 0.04)
    d.rounded_rectangle(
        [pad + shadow_off, pad + shadow_off, size - pad + shadow_off, size - pad + shadow_off],
        radius=int(size * 0.14), fill=BLUE_DARK
    )
    # світло-синій передній квадрат
    d.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=int(size * 0.14), fill=BLUE_LIGHT
    )
    # біла галочка
    cx = size // 2
    cy = size // 2 + int(size * 0.02)
    d.line(
        [int(cx * 0.45), int(cy * 1.05), int(cx * 0.68), int(cy * 1.32)],
        fill=WHITE, width=int(size * 0.07), joint="curve"
    )
    d.line(
        [int(cx * 0.68), int(cy * 1.32), int(cx * 1.55), int(cy * 0.62)],
        fill=WHITE, width=int(size * 0.07), joint="curve"
    )
    # оранжева крапка (виправ notification)
    dot_r = int(size * 0.11)
    d.ellipse(
        [size - pad - dot_r, pad, size - pad + dot_r, pad + 2 * dot_r],
        fill=ORANGE
    )

    img.save(path, "PNG")

def make_ico():
    os.makedirs("assets", exist_ok=True)
    sizes = [16, 32, 48, 64, 128, 256]
    pngs = []
    for s in sizes:
        p = f"assets/icon_{s}.png"
        make_png(s, p)
        pngs.append(p)
    # зберігаємо як ICO (з декількома розмірами)
    images = [Image.open(p) for p in pngs]
    images[0].save("assets/icon.ico", format="ICO", sizes=[(i.width, i.height) for i in images])
    print("Іконку створено: assets/icon.ico")

if __name__ == "__main__":
    make_ico()
