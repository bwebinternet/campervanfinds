"""Writes the next guide from topics.json into data/site.json.

1. Claude plans the guide: title, intro and 6–8 product slots ("best overall", "best budget", ...) with a shopping query each.
2. SerpAPI finds real products for every slot: Amazon.com first (Associates tag), otherwise trusted US retailers
   via Google Shopping. eBay, TikTok Shop and similar marketplaces are never used.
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

WRITE = """You are the editor of Campervan Finds, a modern outdoor magazine. Write the product notes for the guide "{title}".
For each product below, return JSON only, a list in the same order:
[{{"fits": true or false – false if the product is not really the kind of product this guide is about (e.g. a jump starter in a power station guide) or does not suit the slot,
   "name": "clean product name, max 8 words, brand first if known",
   "brand": "brand or null",
   "why": "2-3 sentences in a confident magazine voice: who this pick is for and why it earns its space in a van."}}]

Rules for "why":
- Use ONLY facts from the data given (title, price, rating, number of reviews, details). You may add general reasoning about van life (space, weight, power draw, noise, cold, damp).
- Never invent specs, measurements, test results or personal experience.
- Never talk about "the listing", "the seller", the store, data sources, missing information, or tell the reader to check or confirm anything.
- Mention the rating at most once, naturally (e.g. "owners rate it 4.7 out of 5").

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


# Marketplaces and shops we never link to (unreliable sellers, no affiliate program for us)
BLOCK = ("ebay", "tiktok", "temu", "aliexpress", "wish", "facebook", "alibaba", "dhgate", "shein", "mercari", "poshmark", "etsy")
# Well-known US retailers used when Amazon has no good match (CJ/Impact programs can be added later)
TRUSTED = ("walmart", "target", "best buy", "rei", "home depot", "lowe's", "lowes", "camping world", "backcountry",
           "dick's", "cabela", "bass pro", "costco", "b&h", "jackery", "bluetti", "ecoflow", "anker", "goal zero",
           "dometic", "bougerv", "renogy", "maxxair", "yeti", "coleman", "camp chef", "jetboil", "snow peak", "helinox")


def ok(r, min_rating=4.2, min_reviews=40):
    return (r.get("rating") or 0) >= min_rating and (r.get("reviews") or 0) >= min_reviews


def score(r):
    return (r.get("rating") or 0) * min((r.get("reviews") or 0), 20000) ** 0.3


def from_amazon(query, used):
    """First choice: Amazon.com, so every pick earns through the Associates tag."""
    data = serp({"engine": "amazon", "k": query, "amazon_domain": "amazon.com"})
    results = [r for r in data.get("organic_results") or [] if r.get("asin") and not r.get("sponsored")]
    for r in sorted([r for r in results if ok(r)], key=score, reverse=True):
        key = slugify(r.get("title", ""))[:40]
        if key in used:
            continue
        used.add(key)
        price = r.get("price")
        if isinstance(price, dict):
            price = price.get("raw") or price.get("value")
        return {"title": r.get("title"), "price": price or r.get("extracted_price") and f"${r['extracted_price']}",
                "merchant": "Amazon", "url": with_tag(f"https://www.amazon.com/dp/{r['asin']}"),
                "rating": r.get("rating"), "reviews": r.get("reviews"), "thumbnail": r.get("thumbnail"),
                "details": ", ".join(str(x) for x in (r.get("extensions") or [])[:6])}
    return None


def from_shopping(query, used):
    """Fallback: Google Shopping, trusted retailers only, real store link via the immersive product call."""
    data = serp({"engine": "google_shopping", "q": query, "gl": "us", "hl": "en", "location": "United States"})
    results = [r for r in data.get("shopping_results") or [] if r.get("price")
               and not any(b in (r.get("source") or "").lower() for b in BLOCK)]
    for r in sorted([r for r in results if ok(r)], key=score, reverse=True):
        key = slugify(r.get("title", ""))[:40]
        if key in used:
            continue
        api = r.get("serpapi_immersive_product_api")
        if not api:
            continue
        try:
            d = requests.get(api, params={"api_key": os.environ["SERPAPI_KEY"]}, timeout=40).json()
        except Exception as e:  # noqa: BLE001
            print("  immersive failed:", e)
            continue
        stores = [x for x in (d.get("product_results") or {}).get("stores") or [] if x.get("link")]
        stores = [x for x in stores if not any(b in (x.get("name") or "").lower() for b in BLOCK)]
        pick = next((x for x in stores if "amazon" in (x.get("name") or "").lower()), None) or \
            next((x for x in stores if any(t in (x.get("name") or "").lower() for t in TRUSTED)), None)
        if not pick:
            continue
        used.add(key)
        return {"title": r.get("title"), "price": pick.get("price") or r.get("price"), "merchant": pick.get("name"),
                "url": with_tag(pick["link"]), "rating": r.get("rating"), "reviews": r.get("reviews"),
                "thumbnail": r.get("thumbnail"), "details": ", ".join(r.get("extensions") or [])[:300]}
    return None


def find_product(query, used):
    try:
        p = from_amazon(query, used)
        if p:
            return p
    except Exception as e:  # noqa: BLE001
        print("  amazon search failed:", e)
    return from_shopping(query, used)


def full_size(url):
    """Amazon thumbnails carry a size token (._AC_UL320_.jpg); without it the CDN serves the full photo."""
    return re.sub(r"\._[A-Z0-9_,]+_(\.[a-z]+)$", r"\1", url or "")


def save_photo(url, path):
    for u in dict.fromkeys([full_size(url), url]):
        if u and _save(u, path):
            return True
    return False


def _save(url, path):
    try:
        img = Image.open(io.BytesIO(requests.get(url, timeout=30).content)).convert("RGBA")
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, img).convert("RGB")
        img.thumbnail((1200, 1200))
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
    keep = [(s, p, notes[i] if i < len(notes) else {}) for i, (s, p) in enumerate(found)]
    fitting = [k for k in keep if k[2].get("fits", True)]
    if len(fitting) >= 4:
        for s, p, n in keep:
            if not n.get("fits", True):
                print("  dropped (does not fit):", p["title"][:60])
        keep = fitting
    picks = []
    for i, (s, p, n) in enumerate(keep):
        img = None
        if p.get("thumbnail") and save_photo(p["thumbnail"], PRODUCT_DIR / f"{slug}-{i + 1}.jpg"):
            img = f"/img/products/{slug}-{i + 1}.jpg"
        picks.append({"name": n.get("name") or p["title"][:70], "brand": n.get("brand"), "why": n.get("why") or "",
                      "best_for": s["best_for"], "query": s["query"], "price": p["price"], "merchant": p["merchant"], "url": p["url"],
                      "image": img, "rating": p.get("rating"), "reviews": p.get("reviews")})
    cover = f"/img/guides/{slug}.jpg"
    queue = load(PROMPTS, [])
    queue.append({"path": f"public{cover}", "prompt": plan["image_prompt"], "aspect": "3:2"})
    save(PROMPTS, queue)
    site["guides"].append({"slug": slug, "title": plan["title"], "dek": plan["dek"], "category": topic["category"],
                           "date": dt.date.today().isoformat(), "image": cover, "image_alt": plan.get("image_alt", ""),
                           "intro": plan["intro"], "picks": picks})
    return slug


def refresh(site):
    """Re-find products for picks that do not link to Amazon (same product by name first), then rewrite their notes."""
    used = {slugify(p["name"])[:40] for g in site["guides"] for p in g["picks"] if p.get("merchant") == "Amazon"}
    for g in site["guides"]:
        todo = [i for i, p in enumerate(g["picks"]) if p.get("merchant") != "Amazon"]
        if not todo:
            continue
        print("Refresh:", g["slug"], f"({len(todo)} picks)")
        changed = []
        for i in todo:
            old = g["picks"][i]
            new = None
            for q in (old["name"], old.get("query")):
                if q:
                    try:
                        new = from_amazon(q, used)
                    except Exception as e:  # noqa: BLE001
                        print("  amazon search failed:", e)
                    if new:
                        break
            if not new and old.get("query"):
                new = from_shopping(old["query"], used)
            if not new:
                print("  kept:", old["name"])
                continue
            print(f"  {old['best_for']}: {new['title'][:60]} – {new['price']} @ {new['merchant']}")
            changed.append((i, new))
        if not changed:
            continue
        listing = "\n".join(f"{n + 1}. slot: {g['picks'][i]['best_for']} | title: {p['title']} | price: {p['price']} | rating: {p['rating']} "
                            f"({p['reviews']} reviews) | store: {p['merchant']} | details: {p['details']}" for n, (i, p) in enumerate(changed))
        notes = parse_json(claude(WRITE.format(title=g["title"], products=listing), MODEL_WRITE, 2500)) or []
        drop = []
        for n, (i, p) in enumerate(changed):
            note = notes[n] if n < len(notes) else {}
            if note.get("fits") is False:
                drop.append(i)
                continue
            img = g["picks"][i].get("image")
            if p.get("thumbnail") and save_photo(p["thumbnail"], PRODUCT_DIR / f"{g['slug']}-{i + 1}.jpg"):
                img = f"/img/products/{g['slug']}-{i + 1}.jpg"
            g["picks"][i].update({"name": note.get("name") or p["title"][:70], "brand": note.get("brand"),
                                  "why": note.get("why") or g["picks"][i]["why"], "price": p["price"], "merchant": p["merchant"],
                                  "url": p["url"], "image": img, "rating": p.get("rating"), "reviews": p.get("reviews")})
        if drop and len(g["picks"]) - len(drop) >= 4:
            for i in sorted(drop, reverse=True):
                print("  dropped (does not fit):", g["picks"][i]["name"])
                del g["picks"][i]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=1, help="how many new guides to write")
    ap.add_argument("--refresh", action="store_true", help="swap non-Amazon picks in existing guides for Amazon products")
    a = ap.parse_args()
    if not os.environ.get("SERPAPI_KEY"):
        sys.exit("SERPAPI_KEY missing")
    site = load(SITE_FILE, None)
    if site["site"].get("sample"):  # first real run: drop the placeholder guides
        site["guides"] = []
        site["site"]["sample"] = False
    if a.refresh:
        refresh(site)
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
