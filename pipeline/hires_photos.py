#!/usr/bin/env python3
"""
Replaces small product photos (narrower than 600 px) with the full-size Amazon photo.
Looks the product up by its ASIN (SerpAPI engine amazon_product, one call per small photo).
Non-Amazon picks and photos that are already large are left alone.
"""
import json, os, re
from pathlib import Path
import requests
from PIL import Image
from build_guide import full_size, save_photo
from common import ROOT, SITE_FILE, load

MIN_W = 600


def asin(url):
    m = re.search(r"/dp/([A-Z0-9]{10})", url or "")
    return m.group(1) if m else None


def image_urls(obj):
    """Every Amazon product-image URL anywhere in the SerpAPI answer, in order."""
    found = re.findall(r"https://m\.media-amazon\.com/images/I/[^\"'\s]+?\.(?:jpg|png)", json.dumps(obj))
    return list(dict.fromkeys(full_size(u) for u in found))


def main():
    key = os.environ.get("SERPAPI_KEY")
    if not key:
        print("Kein SERPAPI_KEY – übersprungen.")
        return
    site = load(SITE_FILE)
    done = 0
    for g in site["guides"]:
        for p in g["picks"]:
            path = os.path.join(ROOT, "public", (p.get("image") or "").lstrip("/"))
            a = asin(p.get("url"))
            if not a or not os.path.exists(path) or max(Image.open(path).size) >= MIN_W:
                continue
            try:
                d = requests.get("https://serpapi.com/search.json", timeout=60, params={
                    "engine": "amazon_product", "asin": a, "amazon_domain": "amazon.com", "api_key": key}).json()
            except Exception as e:  # noqa: BLE001
                print("  lookup failed:", a, e)
                continue
            for u in image_urls(d)[:3]:
                tmp = path + ".new.jpg"
                if save_photo(u, Path(tmp)) and max(Image.open(tmp).size) >= MIN_W:
                    os.replace(tmp, path)
                    done += 1
                    print("  groß:", g["slug"], p["name"][:50])
                    break
                if os.path.exists(tmp):
                    os.remove(tmp)
    print(f"Produktfotos ersetzt: {done}")


if __name__ == "__main__":
    main()
