from io import BytesIO

import qrcode
from PIL import Image, ImageDraw
from qrcode.constants import ERROR_CORRECT_H


def _hex_to_rgb(value: str, fallback: tuple[int, int, int]) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    if len(value) != 6:
        return fallback
    try:
        return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))
    except ValueError:
        return fallback


def _make_base_qr(short_url: str, foreground: str, background: str) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=12,
        border=4,
    )
    qr.add_data(short_url)
    qr.make(fit=True)
    return qr.make_image(fill_color=foreground, back_color=background).convert("RGB")


def _add_cat_frame(image: Image.Image, style: dict) -> Image.Image:
    background = _hex_to_rgb(str(style.get("background", "#fff7ed")), (255, 247, 237))
    accent = _hex_to_rgb(str(style.get("accent", "#f97316")), (249, 115, 22))
    dark = _hex_to_rgb(str(style.get("foreground", "#1f2937")), (31, 41, 55))

    padding = max(36, image.width // 10)
    canvas = Image.new("RGB", (image.width + padding * 2, image.height + padding * 2), background)
    draw = ImageDraw.Draw(canvas)

    left = padding
    top = padding
    right = left + image.width
    bottom = top + image.height

    ear_size = padding + 10
    draw.polygon([(left + 30, top + 6), (left + ear_size, top - padding + 10), (left + ear_size + 30, top + 6)], fill=accent)
    draw.polygon(
        [(right - 30, top + 6), (right - ear_size, top - padding + 10), (right - ear_size - 30, top + 6)],
        fill=accent,
    )
    draw.rounded_rectangle((left - 16, top - 16, right + 16, bottom + 16), radius=28, outline=accent, width=10)
    canvas.paste(image, (left, top))

    paw_x = right - 54
    paw_y = bottom + 34
    draw.ellipse((paw_x, paw_y, paw_x + 22, paw_y + 22), fill=accent)
    for dx, dy in [(0, -18), (18, -22), (36, -18)]:
        draw.ellipse((paw_x + dx, paw_y + dy, paw_x + dx + 13, paw_y + dy + 13), fill=accent)
    draw.line((left + 28, bottom + 30, left + 110, bottom + 16), fill=dark, width=4)
    draw.line((left + 28, bottom + 50, left + 110, bottom + 40), fill=dark, width=4)
    draw.line((right - 28, bottom + 30, right - 110, bottom + 16), fill=dark, width=4)
    draw.line((right - 28, bottom + 50, right - 110, bottom + 40), fill=dark, width=4)
    return canvas


def generate_qr_png(short_url: str, style: dict | None = None) -> bytes:
    style = style or {}
    foreground = str(style.get("foreground", "#1f2937"))
    background = str(style.get("background", "#ffffff"))
    image = _make_base_qr(short_url, foreground, background)
    if style.get("theme") == "cat":
        image = _add_cat_frame(image, style)
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()

