#!/usr/bin/env python3
"""
Plans the Instagram carousels: one guide per day, oldest first, nothing twice.

  pipeline/data/ig_schedule.json   {"2026-12-27": "best-12v-fridge-camper-van", ...}
  public/ig/day/<date>.json        what Make posts that day (image URLs + caption)

Make fetches /ig/day/<today>.json once a day. No file for today means nothing is posted.
New guides arrive Mon/Wed/Fri, so on some days there is nothing to post – that is fine.
"""
import datetime, json, os
from zoneinfo import ZoneInfo
from social import ROOT, SITE, load_site, pub

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "data", "ig_schedule.json")
DONE = os.path.join(HERE, "data", "ig_done.json")  # days already posted by hand – no file for them
DAYDIR = pub("/ig/day")
AHEAD = 14


def slides(slug):
    d = pub(f"/ig/{slug}")
    if not os.path.exists(os.path.join(d, "caption.txt")):
        return []
    fs = [f for f in os.listdir(d) if f.startswith("s") and f.endswith(".jpg")]
    return sorted(fs, key=lambda f: int(f[1:-4]))


def main():
    today = datetime.datetime.now(ZoneInfo("America/New_York")).date()
    plan = json.load(open(PLAN)) if os.path.exists(PLAN) else {}
    guides = sorted(load_site()["guides"], key=lambda g: (g["date"], g["slug"]))
    by_slug = {g["slug"]: g for g in guides}
    used = set(plan.values())
    queue = [g["slug"] for g in guides if g["slug"] not in used and len(slides(g["slug"])) >= 3]
    for i in range(AHEAD):
        day = (today + datetime.timedelta(days=i)).isoformat()
        if day not in plan and queue:
            plan[day] = queue.pop(0)
    os.makedirs(os.path.dirname(PLAN), exist_ok=True)
    json.dump(dict(sorted(plan.items())), open(PLAN, "w"), indent=1)

    done = set(json.load(open(DONE))) if os.path.exists(DONE) else set()
    os.makedirs(DAYDIR, exist_ok=True)
    for f in os.listdir(DAYDIR):
        os.remove(os.path.join(DAYDIR, f))
    for day, slug in plan.items():
        if day < today.isoformat() or day in done or slug not in by_slug:
            continue
        fs = slides(slug)
        if len(fs) < 3:
            continue
        cap = open(pub(f"/ig/{slug}/caption.txt")).read()
        out = {"date": day, "slug": slug, "title": by_slug[slug]["title"], "caption": cap,
               "files": [{"media_type": "IMAGE", "image_url": f"{SITE}/ig/{slug}/{f}"} for f in fs[:10]],
               "link": f"{SITE}/guides/{slug}/"}
        json.dump(out, open(os.path.join(DAYDIR, f"{day}.json"), "w"), ensure_ascii=False, indent=1)
    print("Geplant:", ", ".join(f"{d} {s}" for d, s in sorted(plan.items()) if d >= today.isoformat())[:400])


if __name__ == "__main__":
    main()
