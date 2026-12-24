"""Writes the next guide from topics.json into data/site.json.

1. Claude plans the guide: title, intro and 6–8 product slots ("best overall", "best budget", ...) with a shopping query each.
2. SerpAPI Google Shopping (US) finds real products for every slot; a second call gets the real retailer link.
   Amazon links get the Associates tag.
3. Claude writes a short note per pick – only from the product data it was given, no invented specs or tests.
4. Product photos are downloaded to public/img/products/, the cover photo is queued for make_images.py (Higgsfield).

Environment: ANTHROPIC_API_KEY, SERPAPI_KEY, optional AMAZON_TAG
Usage:       python3 build_guide.py [--count 1]
"""
import argparse, datetime as dt, io, json, os, re, sys
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse
import requests
from PIL import Image
from common import ROOT, SITE_FILE, DATA, MODEL_WRITE, AMAZON_TAG, load, save, slugify, claude, parse_json

SERP = "https://serpapi.com/search.json"
TOPICS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "topics.json")
PRODUCT_DIR = ROOT / "public" / "img" / "products"
PROMPTS = DATA / "image_prompts.json"

PLAN = """You are the editor of Campervan Finds, a modern outdoor magazine about gear for life in a camper van (US readers).
Plan a buying guide on this topic: "{topic}" (section: {category}).

Reply with JSON only:
{{
 "title": "magazine headline, max 60 characters, specific and useful, no clickbait, no year",
 "dek": "one sentence under the headline, max 22 words",
 "slug": "short-url-slug",
 "intro": ["2 or 3 short paragraphs in your own words: the real problem on the road, what matters when choosing (size, weight, power draw, mounting, noise...). No product names, no invented statistics."],
 "slots": [{{"best_for": "e.g. Best overall / Best budget / Best for small vans / Best for winter", "query": "Google Shopping search query for one specific product type, as a US shopper would type it"}}],
 "image_prompt": "one sentence describing an editorial photo for the cover: a camper van scene that fits the topic, a real place in the American West, no people's faces, no brand names",
 "image_alt": "short alt text for that photo"
}}
Use 6 to 8 slots, each a clearly different use case. Keep queries generic (no brand names) unless the category is defined by one."""

WRITE = """You write short product notes for a camper van gear guide titled "{title}".
For each product below, write JSON only, a list in the same order:
[{{"name": "clean product name, max 8 words, brand first if known", "brand": "brand or null",
   "why": "2-3 sentences on why it fits this slot for life in a van. Use ONLY the facts given (title, price, rating, reviews, store, details). You may explain general reasons (e.g. why a lighter unit matters in a van). Never invent specs, measurements, test results or personal experience."}}]

Products:
{products}"""


def serp(params):
    r = requests.get(SERP, params={**params, "api_key": os.environ["SERPAPI_KEY"]}, timeout=40)
    r.raise_for_status()
    return r.json()


def with_tag(url):
    """Add the Amazon Associates tag to amazon.com links."""
    u = urlparse(url)
    if "amazon." not in u.netloc:
        return url
    q = dict(parse_qsl(u.query))
    q["tag"] = AMAZON_TAG
    return urlunparse(u._replace(query=urlencode(q)))


def find_product(query, used):
    data = serp({"engine": "google_shopping", "q": query, "gl": "us", "hl": "en", "location": "United States"})
    results = data.get("shopping_results") or []
    def score(r):
        return (r.get("rating") or 0) * min((r.get("reviews") or 0), 5000) ** 0.3
    good = [r for r in results if r.get("price") and (r.get("rating") or 0) >= 4.2 and (r.get("reviews") or 0) >= 40]
    for r in sorted(good or results[:5], key=score, reverse=True):
        key = slugify(r.get("title", ""))[:40]
        if key in used:
            continue
        link, store, price = None, r.get("source"), r.get("price")
        api = r.get("serpapi_immersive_product_api")
        if api:  # real retailer link instead of Google's comparison page
            try:
                d = requests.get(api, params={"api_key": os.environ["SERPAPI_KEY"]}, timeout=40).json()
                stores = (d.get("product_results") or {}).get("stores") or []
                stores = [s for s in stores if s.get("link")]
                pick = next((s for s in stores if "amazon" in (s.get("name") or "").lower()), stores[0] if stores else None)
                if pick:
                    link, store, price = pick["link"], pick.get("name") or store, pick.get("price") or price
            except Exception as e:  # noqa: BLE001
                print("  immersive failed:", e)
        link = link or r.get("product_link")
        if not link:
            continue
        used.add(key)
        return {"title": r.get("title"), "price": price, "merchant": store, "url": with_tag(link),
                "rating": r.get("rating"), "reviews": r.get("reviews"), "thumbnail": r.get("thumbnail"),
                "details": ", ".join(r.get("extensions") or [])[:300]}
    return None


def save_photo(url, path):
    try:
        img = Image.open(io.BytesIO(requests.get(url, timeout=30).content)).convert("RGBA")
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, img).convert("RGB")
        img.thumbnail((800, 800))
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, "JPEG", quality=85)
        return True
    except Exception as e:  # noqa: BLE001
        print("  photo failed:", e)
        return False


def build_one(site, topic):
    plan = parse_json(claude(PLAN.format(topic=topic["topic"], category=topic["category"]), MODEL_WRITE, 1800))
    slug = slugify(plan["slug"] or plan["title"])[:70]
    if any(g["slug"] == slug for g in site["guides"]):
        slug = f"{slug}-{dt.date.today():%Y%m%d}"
    used = {slugify(p["name"])[:40] for g in site["guides"] for p in g["picks"]}
    found = []
    for s in plan["slots"][:8]:
        p = find_product(s["query"], used)
        if p:
            found.append((s, p))
            print(f"  {s['best_for']}: {p['title']} – {p['price']} @ {p['merchant']}")
    if len(found) < 4:
        raise RuntimeError(f"only {len(found)} products found")
    listing = "\n".join(f"{i + 1}. slot: {s['best_for']} | title: {p['title']} | price: {p['price']} | rating: {p['rating']} "
                        f"({p['reviews']} reviews) | store: {p['merchant']} | details: {p['details']}" for i, (s, p) in enumerate(found))
    notes = parse_json(claude(WRITE.format(title=plan["title"], products=listing), MODEL_WRITE, 2500)) or []
    picks = []
    for i, (s, p) in enumerate(found):
        n = notes[i] if i < len(notes) else {}
        img = None
        if p.get("thumbnail") and save_photo(p["thumbnail"], PRODUCT_DIR / f"{slug}-{i + 1}.jpg"):
            img = f"/img/products/{slug}-{i + 1}.jpg"
        picks.append({"name": n.get("name") or p["title"][:70], "brand": n.get("brand"), "why": n.get("why") or "",
                      "best_for": s["best_for"], "price": p["price"], "merchant": p["merchant"], "url": p["url"],
                      "image": img, "rating": p.get("rating"), "reviews": p.get("reviews")})
    cover = f"/img/guides/{slug}.jpg"
    queue = load(PROMPTS, [])
    queue.append({"path": f"public{cover}", "prompt": plan["image_prompt"], "aspect": "3:2"})
    save(PROMPTS, queue)
    site["guides"].append({"slug": slug, "title": plan["title"], "dek": plan["dek"], "category": topic["category"],
                           "date": dt.date.today().isoformat(), "image": cover, "image_alt": plan.get("image_alt", ""),
                           "intro": plan["intro"], "picks": picks})
    return slug


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=1, help="how many new guides to write")
    a = ap.parse_args()
    if not os.environ.get("SERPAPI_KEY"):
        sys.exit("SERPAPI_KEY missing")
    site = load(SITE_FILE, None)
    if site["site"].get("sample"):  # first real run: drop the placeholder guides
        site["guides"] = []
        site["site"]["sample"] = False
    topics = load(TOPICS, {})["topics"]
    done = set(site["site"].get("topics_done", []))
    todo = [t for t in topics if t["topic"] not in done]
    for t in todo[:a.count]:
        print("Guide:", t["topic"])
        try:
            slug = build_one(site, t)
            done.add(t["topic"])
            print("  ✓", slug)
        except Exception as e:  # noqa: BLE001
            print("  ✗", e)
    site["site"]["topics_done"] = sorted(done)
    site["site"]["updated"] = dt.date.today().isoformat()
    save(SITE_FILE, site)


if __name__ == "__main__":
    main()
