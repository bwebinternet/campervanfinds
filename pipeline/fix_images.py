"""Falls back to the section photo for any guide whose cover photo was not created (e.g. no Higgsfield key)."""
from common import ROOT, SITE_FILE, load, save

site = load(SITE_FILE, None)
cats = {c["slug"]: c["image"] for c in site["categories"]}
for g in site["guides"]:
    if g["image"].startswith("/img/guides/") and not (ROOT / "public" / g["image"].lstrip("/")).exists():
        print("cover missing, using section photo:", g["slug"])
        g["image"] = cats.get(g["category"], "/img/hero-desert.jpg")
        g["cover_pending"] = True
    elif g.get("cover_pending") and (ROOT / "public" / "img" / "guides" / f"{g['slug']}.jpg").exists():
        g["image"] = f"/img/guides/{g['slug']}.jpg"
        g.pop("cover_pending")
save(SITE_FILE, site)
