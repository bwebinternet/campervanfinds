"""Shared drawing helpers for Pinterest pins and Instagram carousels (look of campervanfinds.com)."""
import json, os, re
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(HERE, "fonts")
SITE = "https://campervanfinds.com"

GREEN, GREEN2, LIGHT = (29, 74, 55), (47, 107, 80), (143, 195, 166)
INK, MUTED, MIST, WHITE = (10, 10, 10), (92, 98, 94), (242, 244, 242), (255, 255, 255)

HEAD = "Archivo-Condensed-ExtraBold.ttf"
SEMI = "Archivo-SemiBold.ttf"
SERIF = "SourceSerif4-Regular.ttf"
SERIF_I = "SourceSerif4-Italic.ttf"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def load_site():
    return json.load(open(os.path.join(ROOT, "data", "site.json")))


def pub(path):
    return os.path.join(ROOT, "public", path.lstrip("/"))


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = f"{cur} {w}".strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, name, width, max_lines, big, small, step=4):
    """Largest font size at which text fits in max_lines."""
    for size in range(big, small - 1, -step):
        f = font(name, size)
        lines = wrap(draw, text, f, width)
        if len(lines) <= max_lines and all(draw.textlength(l, font=f) <= width for l in lines):
            return f, lines
    f = font(name, small)
    lines = wrap(draw, text, f, width)[:max_lines]
    lines[-1] = lines[-1].rstrip(".,;:") + " …"
    return f, lines


def cover(img, w, h, x_focus=0.5):
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    l = round((img.width - w) * x_focus)
    t = (img.height - h) // 2
    return img.crop((l, t, l + w, t + h))


def product_on(canvas, photo, box, max_scale=2.2):
    """Product photo (white background) centered in box=(x0,y0,x1,y1) on a white card."""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(canvas)
    d.rectangle(box, fill=WHITE)
    img = Image.open(photo).convert("RGB")
    pad = 40
    bw, bh = x1 - x0 - 2 * pad, y1 - y0 - 2 * pad
    s = min(bw / img.width, bh / img.height, max_scale)
    img = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)
    canvas.paste(img, (x0 + (x1 - x0 - img.width) // 2, y0 + (y1 - y0 - img.height) // 2))


def logo(draw, x, y, size, color=INK, slash=GREEN2):
    f = font(HEAD, size)
    parts = [("CAMPERVAN", color), ("/", slash), ("FINDS", color)]
    for t, c in parts:
        draw.text((x, y), t, font=f, fill=c)
        x += draw.textlength(t, font=f)
    return x


def logo_width(draw, size):
    return draw.textlength("CAMPERVAN/FINDS", font=font(HEAD, size))


def first_sentence(text, limit=200):
    s = re.split(r"(?<=[.!?])\s+", (text or "").strip())[0]
    return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0] + " …"


def newer(target, sources):
    """True when target is missing or older than any existing source file."""
    if not os.path.exists(target):
        return True
    t = os.path.getmtime(target)
    return any(os.path.exists(s) and os.path.getmtime(s) > t for s in sources)
