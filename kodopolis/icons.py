"""Ikona Kodopolis rysowana w Pillow: panorama miasta na ciemnym kafelku, jak ikony innych aplikacji."""

from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter

BUILDINGS = [(0.16, 0.38), (0.27, 0.58), (0.38, 0.30), (0.49, 0.74), (0.60, 0.46), (0.71, 0.62), (0.82, 0.34)]


def app_icon(size: int = 1024) -> Image.Image:
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    tile = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    m, r = int(s * 0.098), int(s * 0.18)
    for i in range(int(s * 0.81)):  # pionowy gradient tła (#1c1c1f → #060607)
        t = i / (s * 0.81)
        c = tuple(int(a + (b - a) * t) for a, b in zip((28, 28, 31), (6, 6, 7)))
        d.line([(m, m + i), (s - m, m + i)], fill=c + (255,))
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle((m, m, s - m, s - m), r, fill=255)
    img.paste(tile, (0, 0), mask)

    glow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((s * 0.2, s * 0.25, s * 0.8, s * 0.85), fill=(255, 42, 61, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(s * 0.08))
    img.alpha_composite(Image.composite(glow, Image.new("RGBA", (s, s)), mask))

    d = ImageDraw.Draw(img)
    ground = s * 0.74
    w = s * 0.085
    for i, (x, h) in enumerate(BUILDINGS):
        left, top = s * x - w / 2, ground - s * 0.5 * h
        hot = i in (3, 5)
        d.rectangle((left, top, left + w, ground), fill=(255, 42, 61) if hot else (90, 90, 100))
        for wy in range(int(top + s * 0.03), int(ground - s * 0.02), int(s * 0.045)):
            for wx in (left + w * 0.2, left + w * 0.58):
                d.rectangle((wx, wy, wx + w * 0.22, wy + s * 0.018), fill=(255, 214, 170) if hot else (200, 200, 210))
    d.rectangle((s * 0.1, ground, s * 0.9, ground + s * 0.012), fill=(255, 42, 61))
    d.rounded_rectangle((m + 2, m + 2, s - m - 2, s - m - 2), r, outline=(255, 42, 61, 128), width=max(2, s // 170))
    return img


def tray_icon() -> Image.Image:
    return app_icon(256).resize((64, 64), Image.LANCZOS)
