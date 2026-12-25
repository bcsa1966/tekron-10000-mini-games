#!/usr/bin/env python3
"""Refill every social queue so no platform ever runs dry.

Deterministic, stdlib-only content generation from the local catalog. No API
keys, no model calls. Run it on a schedule (GitHub Action) or by hand:

    python scripts/refill_queues.py

It keeps at least TARGET unsent posts per platform, cycling through the
catalog so messaging rotates instead of repeating the same item forever.

If Pillow is installed it also renders a branded PNG per image-based post
(Instagram / Pinterest) into queue/images/. The GitHub Action installs Pillow,
so images exist in CI even when they don't locally.
"""
from __future__ import annotations

import json
import os
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
_QUEUE_ROOT = ROOT / ("site" if (ROOT / "site").exists() else "")
QUEUE_DIR = pathlib.Path(os.getenv("QUEUE_DIR", str(_QUEUE_ROOT / "queue")))
IMAGE_DIR = QUEUE_DIR / "images"
CATALOG = _QUEUE_ROOT / "gaming" / "catalog.json"
SITE = os.getenv("SITE_URL", "https://bcsa1966.github.io/tekron-10000-mini-games").rstrip("/")
TARGET = int(os.getenv("QUEUE_TARGET", "14"))

# Payhip products (verified links from the deploy manifest).
PRODUCTS = [
    ("p-runway", "Freelance Cash Runway & Break-Even Calculator",
     "See exactly how many months of cash you have and the revenue you need to break even.",
     "https://payhip.com/b/y6nwp", 15),
    ("p-retainer", "Retainer Pricing & Client Value Calculator",
     "Price retainers from real client value instead of guessing an hourly rate.",
     "https://payhip.com/b/YRjKd", 12),
    ("p-scope", "Scope Creep Change-Order Generator",
     "Turn out-of-scope requests into a clean, signed change order in minutes.",
     "https://payhip.com/b/vEuWY", 12),
    ("p-invoice", "Freelance Invoice & Late-Payment Follow-Up Kit",
     "Professional invoices plus proven reminder emails that get you paid.",
     "https://payhip.com/b/I7DT6", 12),
    ("p-taxcheck", "Freelancer Quarterly Tax Checklist & Tracker",
     "Never miss a quarterly tax date again. Free checklist.",
     "https://payhip.com/b/Qdqrw", 0),
    ("p-taxest", "Freelancer Tax & Quarterly Expense Estimator",
     "Estimate quarterly taxes and deductible expenses without a spreadsheet headache.",
     "https://payhip.com/b/EBp9Z", 19),
    ("p-rate", "Freelance Rate & Project Quote Calculator",
     "Work out the hourly rate and project quote that actually covers your costs.",
     "https://payhip.com/b/QNqpo", 15),
    ("p-sidehustle", "2026 Side-Hustle Profit & Tax-Ready Excel Tracker",
     "Track side-hustle income and expenses in one tax-ready workbook.",
     "https://payhip.com/b/KXtnh", 5),
    ("p-bundle", "20-in-1 Micro-Apps Bundle",
     "Twenty working micro-apps for freelancers, makers, and creators. One download.",
     "https://payhip.com/b/ukIpB", 29),
    ("p-agent", "Free Local AI Browser Agent Setup Guide",
     "Run a private AI browser agent on your own machine. Step-by-step guide.",
     "https://payhip.com/b/OFmp0", 5),
    ("p-3d", "3D Printing Fit & Tolerance Cheat Sheet",
     "The clearances and tolerances that print right the first time, FDM and resin.",
     "https://payhip.com/b/hiBAq", 5),
    # Own-product promotions (zero-cost organic distribution, always in rotation)
    {
        "key": "tekron-10000-games",
        "title": "Tekron 10,000 Mini-Games - Lifetime Bundle",
        "desc": "8 genres x 10 themes. One code unlocks all 10,000 browser games forever. No subscription, no ads.",
        "price": "$39.99",
        "link": "https://payhip.com/b/41k03",
        "kind": "product",
    },
    {
        "key": "tekron-nexus-promotion",
        "title": "Tekron Nexus - Global Deal Desk",
        "desc": "Buyer and seller matching worldwide. Free intake; written fee agreement before any introduction.",
        "price": None,
        "link": SITE + "/deal-desk/",
        "kind": "service",
    },
    {
        "key": "tekron-payhip-store",
        "title": "Reach Higher Than Before - Tekron Digital Store",
        "desc": "Instant-download calculators, templates and the 10,000 Mini-Games lifetime bundle.",
        "price": None,
        "link": "https://payhip.com/reachhigherthanbefore",
        "kind": "store",
    },
]


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48]


def topics() -> list[dict]:
    out: list[dict] = []
    if CATALOG.exists():
        for item in json.loads(CATALOG.read_text(encoding="utf-8")).get("items", []):
            out.append({
                "key": item.get("id", slug(item.get("title", ""))),
                "title": item.get("title", ""),
                "desc": item.get("desc", ""),
                "price": item.get("price"),
                "link": item.get("url", SITE),
                "kind": item.get("type", "item"),
            })
    for key, title, desc, link, price in PRODUCTS:
        out.append({"key": key, "title": title, "desc": desc,
                    "price": price, "link": link, "kind": "product"})
    return out


def load(platform: str) -> dict:
    path = QUEUE_DIR / f"{platform}-queue.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"next_id": 1, "cursor": 0, "posts": []}


def save(platform: str, data: dict) -> None:
    (QUEUE_DIR / f"{platform}-queue.json").write_text(
        json.dumps(data, indent=2), encoding="utf-8")


def short_price(t: dict) -> str:
    p = t.get("price")
    if p is None:
        return ""
    try:
        p = float(p)
    except (TypeError, ValueError):
        return ""
    return "Free" if p == 0 else f"${p:g}"


def body_for(platform: str, t: dict) -> dict:
    title, desc, link = t["title"], t["desc"], t["link"]
    price = short_price(t)

    if platform == "facebook":
        text = f"{title}\n\n{desc}\n\n"
        if price:
            text += f"{price} - instant download.\n\n"
        text += f"{link}\n\n#Freelance #DigitalTools #Gaming"
        return {"message": text}

    if platform == "x":
        text = f"{title}: {desc}"
        if price:
            text += f" {price}."
        text += f" {link}"
        if len(text) > 280:
            text = text[:270].rsplit(" ", 1)[0] + "... " + link
        return {"text": text[:280]}

    if platform == "linkedin":
        text = (f"{title}\n\n{desc}\n\n"
                + (f"Price: {price}\n" if price else "")
                + f"More: {link}\n\n#freelance #smallbusiness #digitaltools")
        return {"text": text}

    if platform == "instagram":
        caption = (f"{title}\n\n{desc}\n\n"
                   + (f"{price} - link in bio.\n\n" if price else "")
                   + "#freelance #digitalproducts #smallbusiness #creator #tools")
        return {"caption": caption[:2200]}

    if platform == "pinterest":
        return {
            "title": title[:100],
            "description": f"{desc} {price}".strip()[:500],
            "link": link,
        }

    if platform == "youtube":
        return {
            "title": title[:100],
            "description": f"{desc}\n\n{link}",
            "tags": ["freelance", "digital tools", "small business", title[:60]],
            "category_id": "22",
            "privacy": "public",
        }

    if platform == "tiktok":
        return {"caption": f"{title} - {desc}"[:150]}

    raise SystemExit(f"unknown platform {platform}")


def render_image(name: str, title: str) -> bool:
    """Render a 1080x1350 branded PNG if Pillow is available."""
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore
    except Exception:
        return False
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    W, H = 1080, 1350
    img = Image.new("RGB", (W, H), (12, 14, 20))
    d = ImageDraw.Draw(img)
    accent = (245, 179, 1)
    d.rectangle([0, 0, 18, H], fill=accent)
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    big = small = None
    for fp in font_paths:
        if os.path.exists(fp):
            big = ImageFont.truetype(fp, 64)
            small = ImageFont.truetype(fp, 36)
            break
    if big is None:
        big = ImageFont.load_default()
        small = ImageFont.load_default()
    # wrap title
    words, lines, line = title.split(), [], ""
    for w in words:
        test = (line + " " + w).strip()
        if d.textlength(test, font=big) <= W - 140:
            line = test
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)
    y = 260
    for ln in lines[:6]:
        d.text((90, y), ln, font=big, fill=(255, 255, 255))
        y += 84
    d.text((90, H - 200), "TEKRON", font=small, fill=accent)
    d.text((90, H - 150), "tekron tools - instant download", font=small,
           fill=(170, 175, 185))
    path = IMAGE_DIR / f"{name}.png"
    img.save(path, "PNG")
    return True


def refill(platform: str, all_topics: list[dict]) -> int:
    data = load(platform)
    posts = data.setdefault("posts", [])
    topic_map = {t["key"]: t for t in all_topics}
    # Heal images that were queued on a machine without Pillow.
    for p in posts:
        img = p.get("image_file")
        if p.get("sent") or not img:
            continue
        if not (QUEUE_DIR / img).exists():
            t = topic_map.get(p.get("topic", ""))
            render_image(pathlib.Path(img).stem, (t or {}).get("title", "Tekron"))
    unsent = sum(1 for p in posts if not p.get("sent"))
    added = 0
    cursor = int(data.get("cursor", 0))
    next_id = int(data.get("next_id", 1))
    while unsent < TARGET:
        t = all_topics[cursor % len(all_topics)]
        cursor += 1
        item_id = f"{platform}-{next_id:04d}"
        next_id += 1
        item = {"id": item_id, "sent": False, "topic": t["key"]}
        item.update(body_for(platform, t))
        if platform in ("instagram", "pinterest"):
            name = item_id
            made = render_image(name, t["title"])
            item["image_file"] = f"images/{name}.png"
            item["image_url"] = f"{SITE}/queue/images/{name}.png"
            if not made:
                # CI installs Pillow; locally we still queue it so the post can
                # go out once the image is committed by the refill workflow.
                pass
        if platform == "youtube":
            item["video_file"] = ""  # filled by make_youtube_video.py
            item["image_file"] = f"images/{item_id}.png"
            render_image(item_id, t["title"])
        posts.append(item)
        unsent += 1
        added += 1
    data["cursor"] = cursor
    data["next_id"] = next_id
    save(platform, data)
    return added


def main() -> None:
    all_topics = topics()
    if not all_topics:
        raise SystemExit("no topics found")
    for platform in ("facebook", "x", "linkedin", "instagram", "pinterest",
                     "youtube", "tiktok"):
        n = refill(platform, all_topics)
        print(f"{platform}: +{n} queued")


if __name__ == "__main__":
    main()
