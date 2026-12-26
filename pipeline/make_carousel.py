#!/usr/bin/env python3
"""
Instagram carousels (1080x1350, 4:5), one per guide:

  public/ig/<slug>/s1.jpg        cover: photo + headline
  public/ig/<slug>/s2.jpg …      one slide per pick (max 8)
  public/ig/<slug>/sN.jpg        closing slide: full guide via link in bio
  public/ig/<slug>/caption.txt   caption with disclosure and hashtags

Rebuilt when a source photo changed (--force rebuilds all). No image credits used.
"""
import argparse, glob, os
from PIL import Image, ImageDraw
from social import (GREEN, GREEN2, LIGHT, INK, MUTED, MIST, WHITE, HEAD, SEMI, SERIF, SERIF_I, font, fit, wrap,
                    cover, product_on, logo, logo_width, load_site, pub, newer, first_sentence)

W, H, PAD = 1080, 1350, 76
MAX_PICKS = 8  # Instagram allows 10 images per carousel: cover + 8 picks + closing slide

TAGS = {
    "power-solar": "#vanpower #solarpower #portablepowerstation #offgridliving #vanelectrical",
    "van-kitchen": "#vankitchen #campingfood #12vfridge #campcooking #vanlifekitchen",
    "sleep": "#vanbed #campingbed #vanlifesleep #wintervanlife #cozyvan",
    "outdoor-living": "#campsetup #campchair #vanawning #campingvibes #outdoorliving",
    "storage": "#vanstorage #vanorganization #smallspaceliving #vanbuildideas #vanhacks",
}
BASE_TAGS = "#vanlife #campervan #vanlifegear #vanbuild #campervanlife #vanconversion #sprintervan #roadtrip"


def footer(d, n, total, dark=False):
    y = H - 84
    logo(d, PAD, y, 36, color=WHITE if dark else INK, slash=LIGHT if dark else GREEN2)
    if n and total:
        f = font(SEMI, 26)
        t = f"{n} / {total}"
        d.text((W - PAD - d.textlength(t, font=f), y + 6), t, font=f, fill=LIGHT if dark else MUTED)


def slide_cover(g, cat, total):
    img = Image.new("RGB", (W, H), WHITE)
    ph = 820
    img.paste(cover(Image.open(pub(g["image"])).convert("RGB"), W, ph), (0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, ph, W, ph + 14], fill=GREEN)
    y = ph + 44
    d.text((PAD, y), f"{cat['name'].upper()} · GEAR GUIDE", font=font(SEMI, 28), fill=GREEN2)
    y += 48
    tf, lines = fit(d, g["title"].upper(), HEAD, W - 2 * PAD, 3, 92, 56)
    for l in lines:
        d.text((PAD, y), l, font=tf, fill=INK)
        y += round(tf.size * 0.98)
    d.text((PAD, y + 12), f"{len(g['picks'][:MAX_PICKS])} picks inside. Swipe through.", font=font(SERIF_I, 32), fill=MUTED)
    footer(d, 1, total)
    return img


def slide_pick(g, i, p, n, total):
    img = Image.new("RGB", (W, H), MIST)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 14], fill=GREEN)
    product_on(img, pub(p["image"]), (PAD, 70, W - PAD, 690))
    nf = font(HEAD, 80)
    tag = f"{i:02d}"
    d.rectangle([PAD, 70, PAD + d.textlength(tag, font=nf) + 40, 176], fill=GREEN)
    d.text((PAD + 20, 76), tag, font=nf, fill=WHITE)
    y = 730
    d.text((PAD, y), (p.get("best_for") or "Our pick").upper(), font=font(SEMI, 30), fill=GREEN2)
    y += 52
    tf, lines = fit(d, p["name"], HEAD, W - 2 * PAD, 2, 76, 48)
    for l in lines:
        d.text((PAD, y), l, font=tf, fill=INK)
        y += round(tf.size * 1.0)
    sf = font(SERIF, 32)
    for l in wrap(d, first_sentence(p.get("why")), sf, W - 2 * PAD)[:5]:
        if y + 44 > H - 120:
            break
        d.text((PAD, y + 14), l, font=sf, fill=INK)
        y += 44
    footer(d, n, total)
    return img


def slide_end(g, total):
    img = Image.new("RGB", (W, H), GREEN)
    d = ImageDraw.Draw(img)
    y = 300
    d.text((PAD, y), "THE FULL GUIDE", font=font(SEMI, 34), fill=LIGHT)
    y += 70
    for l in ["HOW TO CHOOSE,", "PRICES & LINKS", "ARE ONLINE."]:
        d.text((PAD, y), l, font=font(HEAD, 120), fill=WHITE)
        y += 118
    y += 40
    d.text((PAD, y), "Link in bio: campervanfinds.com", font=font(SERIF_I, 42), fill=WHITE)
    y += 120
    d.text((PAD, y), "Save this for your next build.", font=font(SERIF, 34), fill=LIGHT)
    footer(d, total, total, dark=True)
    return img


def caption(g, cat, picks):
    lines = [g["title"], "", g.get("dek", ""), ""]
    lines += [f"{i:02d} {p.get('best_for') or 'Pick'}: {p['name']}" for i, p in enumerate(picks, 1)]
    lines += ["", "How to choose, current prices and links: link in bio 👉 campervanfinds.com", "",
              "Save this for your next build and send it to your van buddy.", "",
              "As an Amazon Associate we earn from qualifying purchases.", "",
              f"{BASE_TAGS} {TAGS.get(g['category'], '')}".strip()]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    site = load_site()
    cats = {c["slug"]: c for c in site["categories"]}
    made = 0
    for g in site["guides"]:
        cat = cats.get(g["category"], {"name": "Van gear"})
        picks = [p for p in g["picks"] if p.get("image") and os.path.exists(pub(p["image"]))][:MAX_PICKS]
        if not os.path.exists(pub(g["image"])) or len(picks) < 2:
            continue
        d = pub(f"/ig/{g['slug']}")
        os.makedirs(d, exist_ok=True)
        sources = [pub(g["image"])] + [pub(p["image"]) for p in picks]
        first = os.path.join(d, "s1.jpg")
        if not (a.force or newer(first, sources)):
            continue
        for f in glob.glob(os.path.join(d, "s*.jpg")):
            os.remove(f)
        total = len(picks) + 2
        slides = [slide_cover(g, cat, total)] + [slide_pick(g, i, p, i + 1, total) for i, p in enumerate(picks, 1)] \
            + [slide_end(g, total)]
        for n, s in enumerate(slides, 1):
            s.save(os.path.join(d, f"s{n}.jpg"), "JPEG", quality=88)
        open(os.path.join(d, "caption.txt"), "w").write(caption(g, cat, picks))
        made += 1
    print(f"Karussells erzeugt: {made}")


if __name__ == "__main__":
    main()
