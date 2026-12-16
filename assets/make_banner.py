#!/usr/bin/env python3
"""
Genera assets/banner.png: foto de perfil + texto sobre el fondo
desvanecido de la Facultad de Ingeniería, con colores Qt / Arch.

Uso:
    pip install pillow
    python make_banner.py fi.jpg pp.jpg
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 360
BG = (30, 30, 30)
QT = (65, 205, 82)
ARCH = (23, 147, 209)
WHITE = (240, 240, 240)

FONT_PATHS = [
    "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf",
    "/usr/share/fonts/TTF/JetBrainsMono-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/noto/NotoSans-Bold.ttf",
]


def font(size):
    for p in FONT_PATHS:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def cover(img, w, h):
    r = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * r), int(img.height * r)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def main(fi_path, pp_path, out="assets/banner.png"):
    # Fondo: foto de la FI, difuminada y desvanecida hacia la izquierda
    fi = cover(Image.open(fi_path).convert("RGB"), W, H)
    fi = fi.filter(ImageFilter.GaussianBlur(2))
    base = Image.new("RGB", (W, H), BG)
    mask = Image.new("L", (W, H))
    md = ImageDraw.Draw(mask)
    for x in range(W):
        t = max(0.0, (x - W * 0.25) / (W * 0.75))  # 0 a la izquierda, ~1 a la derecha
        md.line([(x, 0), (x, H)], fill=int(150 * t))
    base.paste(fi, (0, 0), mask)

    # Desvanecido vertical inferior
    fade = Image.new("L", (W, H))
    fd = ImageDraw.Draw(fade)
    for y in range(H):
        fd.line([(0, y), (W, y)], fill=int(255 * max(0, (y - H * 0.7) / (H * 0.3))))
    base.paste(Image.new("RGB", (W, H), BG), (0, 0), fade)

    d = ImageDraw.Draw(base)

    # Barra de título estilo ventana Qt
    d.rectangle([0, 0, W, 34], fill=(45, 45, 45))
    d.rectangle([0, 34, W, 36], fill=QT)
    d.text((16, 8), "josyrus — README.md", font=font(16), fill=(200, 200, 200))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), QT]):
        cx = W - 30 - i * 26
        d.ellipse([cx - 7, 10, cx + 7, 24], fill=c)

    # Foto de perfil circular con aro Qt
    size = 200
    pp = cover(Image.open(pp_path).convert("RGB"), size, size)
    circ = Image.new("L", (size, size))
    ImageDraw.Draw(circ).ellipse([0, 0, size, size], fill=255)
    px, py = 80, (H - size) // 2 + 18
    d.ellipse([px - 6, py - 6, px + size + 6, py + size + 6], fill=QT)
    base.paste(pp, (px, py), circ)

    # Texto
    tx = px + size + 50
    d.text((tx, py + 30), "Hola, soy", font=font(34), fill=(190, 190, 190))
    d.text((tx, py + 70), "Andrés Caleb", font=font(64), fill=WHITE)
    d.rectangle([tx, py + 152, tx + 90, py + 157], fill=QT)
    d.rectangle([tx + 96, py + 152, tx + 150, py + 157], fill=ARCH)
    d.text((tx, py + 170), "Ingeniería en Computación · UNAM", font=font(22), fill=QT)

    Path(out).parent.mkdir(parents=True, exist_ok=True)
    base.save(out)
    print(f"Banner guardado en {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Uso: python make_banner.py <foto_FI> <foto_perfil>")
    main(sys.argv[1], sys.argv[2])
