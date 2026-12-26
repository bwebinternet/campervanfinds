#!/usr/bin/env python3
"""
Pinterest images (1000x1500, 2:3) for every guide, built from the site's own photos:

  public/pins/<slug>/p0.jpg   guide cover pin (photo + headline)
  public/pins/<slug>/pN.jpg   one pin per pick (product photo + "best for")
  public/pins/<slug>/v0.jpg   photo-only pin for the "Van Life Inspiration" board

A pin is rebuilt when one of its source photos changed (--force rebuilds all). No image credits used.
"""
import argparse, os
from PIL import Image, ImageDraw
from social import (GREEN, GREEN2, LIGHT, INK, MUTED, MIST, WHITE, HEAD, SEMI, SERIF, font, fit, wrap, cover,
                    product_on, logo, logo_width, load_site, pub, newer)

W, H, PAD = 1000, 1500, 64


def footer(d, dark=False):
    y = H - 92
    d.line([(PAD, y - 26), (W - PAD, y - 26)], fill=(255, 255, 255, 60) if dark else (220, 224, 221), width=2)
    logo(d, PAD, y, 46, color=WHITE if dark else INK, slash=LIGHT if dark else GREEN2)
    f = font(SEMI, 26)
    t = "VAN GEAR GUIDES"
    d.text((W - PAD - d.textlength(t, font=f), y + 12), t, font=f, fill=LIGHT if dark else MUTED)


def guide_pin(g, cat, out):
    img = Image.new("RGB", (W, H), WHITE)
    ph = 860
    img.paste(cover(Image.open(pub(g["image"])).convert("RGB"), W, ph), (0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, ph, W, ph + 14], fill=GREEN)
    y = ph + 48
    d.text((PAD, y), f"{cat['name'].upper()} · GEAR GUIDE", font=font(SEMI, 30), fill=GREEN2)
    y += 52
    tf, lines = fit(d, g["title"].upper(), HEAD, W - 2 * PAD, 3, 104, 60)
    for l in lines:
        d.text((PAD, y), l, font=tf, fill=INK)
        y += round(tf.size * 0.98)
    sf = font(SERIF, 32)
    n = len(g["picks"])
    for l in wrap(d, f"{n} picks for small-space living, sorted by what you need.", sf, W - 2 * PAD)[:2]:
        d.text((PAD, y + 14), l, font=sf, fill=MUTED)
        y += 42
    footer(d)
    img.save(out, "JPEG", quality=88)


def pick_pin(g, cat, i, p, out):
    img = Image.new("RGB", (W, H), MIST)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 14], fill=GREEN)
    product_on(img, pub(p["image"]), (PAD, 90, W - PAD, 830))
    # number tag
    nf = font(HEAD, 84)
    tag = f"{i:02d}"
    d.rectangle([PAD, 90, PAD + d.textlength(tag, font=nf) + 40, 200], fill=GREEN)
    d.text((PAD + 20, 98), tag, font=nf, fill=WHITE)
    y = 880
    d.text((PAD, y), (p.get("best_for") or "Our pick").upper(), font=font(SEMI, 32), fill=GREEN2)
    y += 56
    tf, lines = fit(d, p["name"], HEAD, W - 2 * PAD, 3, 88, 54)
    for l in lines:
        d.text((PAD, y), l, font=tf, fill=INK)
        y += round(tf.size * 1.0)
    sf = font(SERIF, 30)
    for l in wrap(d, f"From our guide: {g['title']}", sf, W - 2 * PAD)[:2]:
        d.text((PAD, y + 16), l, font=sf, fill=MUTED)
        y += 40
    footer(d)
    img.save(out, "JPEG", quality=88)


def photo_pin(g, out):
    img = cover(Image.open(pub(g["image"])).convert("RGB"), W, H, x_focus=0.62)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, H - 150, W, H], fill=(10, 10, 10, 120))
    lw = logo_width(d, 46)
    logo(d, (W - lw) // 2, H - 104, 46, color=WHITE, slash=LIGHT)
    img.convert("RGB").save(out, "JPEG", quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    site = load_site()
    cats = {c["slug"]: c for c in site["categories"]}
    made = 0
    for g in site["guides"]:
        cat = cats.get(g["category"], {"name": "Van gear"})
        d = pub(f"/pins/{g['slug']}")
        os.makedirs(d, exist_ok=True)
        cov = pub(g["image"])
        if not os.path.exists(cov):
            continue
        for name, src, fn in [("p0.jpg", [cov], lambda o: guide_pin(g, cat, o)), ("v0.jpg", [cov], lambda o: photo_pin(g, o))]:
            out = os.path.join(d, name)
            if a.force or newer(out, src):
                fn(out)
                made += 1
        for i, p in enumerate(g["picks"], 1):
            if not p.get("image") or not os.path.exists(pub(p["image"])):
                continue
            out = os.path.join(d, f"p{i}.jpg")
            if a.force or newer(out, [pub(p["image"])]):
                pick_pin(g, cat, i, p, out)
                made += 1
    print(f"Pins erzeugt: {made}")


if __name__ == "__main__":
    main()
