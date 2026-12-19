import json
import os
import re
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANASHA_DIR = os.path.join(ROOT, "anasha")
CAMPAIGN_PATH = os.path.join(ROOT, "ANASHA_CAMPAIGN.md")

# Verified from ANASHA_CAMPAIGN.md (checked 2026-12-15 via Shopify product JSON per doc).
VERIFIED_PRODUCTS = [
    {
        "handle": "anasha-breenas-high-top-sneakers-men",
        "title": "High-Top Sneakers - Men",
        "price_usd": 169.99,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/anasha-breenas-high-top-sneakers-men",
        "collection": "Anasha Breenas",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Real Shopify product photo referenced in repo queue/images.",
    },
    {
        "handle": "anasha-breenas-high-top-sneakers-women",
        "title": "High-Top Sneakers - Women",
        "price_usd": 169.99,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/anasha-breenas-high-top-sneakers-women",
        "collection": "Anasha Breenas",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Real Shopify product photo referenced in repo queue/images.",
    },
    {
        "handle": "anasha-breenas-leather-sneakers-men",
        "title": "Leather Sneakers - Men",
        "price_usd": 149.99,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/anasha-breenas-leather-sneakers-men",
        "collection": "Anasha Breenas",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Real Shopify product photo referenced in repo queue/images.",
    },
    {
        "handle": "anasha-breenas-leather-sneakers-women",
        "title": "Leather Sneakers - Women",
        "price_usd": 149.99,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/anasha-breenas-leather-sneakers-women",
        "collection": "Anasha Breenas",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Real Shopify product photo referenced in repo queue/images.",
    },
    {
        "handle": "anasha-breenas-low-top-sneakers-men",
        "title": "Low-Top Sneakers - Men",
        "price_usd": 149.99,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/anasha-breenas-low-top-sneakers-men",
        "collection": "Anasha Breenas",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Real Shopify product photo referenced in repo queue/images.",
    },
    {
        "handle": "anasha-breenas-low-top-sneakers-women",
        "title": "Low-Top Sneakers - Women",
        "price_usd": 149.99,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/anasha-breenas-low-top-sneakers-women",
        "collection": "Anasha Breenas",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Real Shopify product photo referenced in repo queue/images.",
    },
    {
        "handle": "13teens-custom-tongue-high-top",
        "title": "13Teens Custom Tongue High-Top",
        "price_usd": 89.00,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/13teens-custom-tongue-high-top",
        "collection": "13Teens",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Store had no product photo per ANASHA_CAMPAIGN.md; use honest branded poster if needed.",
    },
    {
        "handle": "13teens-high-top-canvas",
        "title": "13Teens High-Top Canvas",
        "price_usd": 79.00,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/13teens-high-top-canvas",
        "collection": "13Teens",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Store had no product photo per ANASHA_CAMPAIGN.md; use honest branded poster if needed.",
    },
    {
        "handle": "13teens-low-top-canvas",
        "title": "13Teens Low-Top Canvas",
        "price_usd": 69.00,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/13teens-low-top-canvas",
        "collection": "13Teens",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Store had no product photo per ANASHA_CAMPAIGN.md; use honest branded poster if needed.",
    },
    {
        "handle": "13teens-slide",
        "title": "13Teens Slide",
        "price_usd": 49.00,
        "currency": "USD",
        "url": "https://5dhudk-xg.myshopify.com/products/13teens-slide",
        "collection": "13Teens",
        "availability_note": "First sampled variant available per Shopify JSON check noted in ANASHA_CAMPAIGN.md (2026-12-15). Live availability can change; verify before fulfillment.",
        "image_note": "Store had no product photo per ANASHA_CAMPAIGN.md; use honest branded poster if needed.",
    },
]

STORE_URL = "https://5dhudk-xg.myshopify.com/"


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def parse_campaign_products(md):
    # Best-effort extraction from the markdown table; fallback to VERIFIED_PRODUCTS.
    # We keep VERIFIED_PRODUCTS as source of truth to avoid accidental drift.
    if not md:
        return list(VERIFIED_PRODUCTS)
    found = []
    for line in md.splitlines():
        line = line.strip()
        if not line.startswith("|") or "myshopify" not in line.lower():
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 3:
            continue
        handle = parts[0].strip("` ")
        title = parts[1] if len(parts) > 1 else ""
        price_match = re.search(r"\$([0-9]+(?:\.[0-9]{2})?)", line)
        if not handle or handle.lower() == "handle" or not price_match:
            continue
        url = f"https://5dhudk-xg.myshopify.com/products/{handle}"
        found.append({
            "handle": handle,
            "title": title.replace("**", "").strip(),
            "price_usd": float(price_match.group(1)),
            "currency": "USD",
            "url": url,
        })
    if len(found) >= 10:
        by_handle = {p["handle"]: p for p in VERIFIED_PRODUCTS}
        merged = []
        for p in found:
            base = dict(by_handle.get(p["handle"], {}))
            base.update({k: v for k, v in p.items() if v})
            if "collection" not in base:
                base["collection"] = "13Teens" if p["handle"].startswith("13teens") else "Anasha Breenas"
            merged.append(base)
        return merged
    return list(VERIFIED_PRODUCTS)


def load_products():
    md = read_text(CAMPAIGN_PATH)
    products = parse_campaign_products(md)
    clean = []
    for p in products:
        if not p.get("url") or not p.get("title") or "price_usd" not in p:
            continue
        clean.append(p)
    return clean or list(VERIFIED_PRODUCTS)


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def money(v):
    return f"${v:,.2f}"


def build_catalog(products):
    return {
        "generated_at_utc": now_iso(),
        "source": {
            "store_url": STORE_URL,
            "campaign_doc": "ANASHA_CAMPAIGN.md",
            "verification_note": "Product names/prices/URLs taken from repo-verified campaign data (Shopify product JSON checked 2026-12-15 per ANASHA_CAMPAIGN.md). This file does not claim live inventory beyond that verification note; re-verify before publishing changes.",
        },
        "products": products,
    }


def platform_rows():
    # Honest statuses only. No claim of publication unless verified in repo/docs.
    return [
        {
            "platform": "Shopify (storefront)",
            "status": "live (verified in repo docs)",
            "next_action": "Owner: confirm product availability/photos/pricing in Shopify Admin before any new promo push; keep product pages as source of truth.",
            "notes": "Store URL and product handles verified in ANASHA_CAMPAIGN.md. Do not advertise prices/names not present in Shopify product JSON.",
        },
        {
            "platform": "Payhip",
            "status": "staged / needs owner setup",
            "next_action": "Owner: create/confirm Payhip listings for digital items only if applicable; paste live listing URLs into repo docs. Do not list physical sneakers as auto-delivered digital goods.",
            "notes": "No Payhip listing URL is verified in repo docs. No API automation configured.",
        },
        {
            "platform": "Ko-fi",
            "status": "staged / needs owner setup",
            "next_action": "Owner: create/confirm Ko-fi shop items or support page; paste verified public URL into repo docs.",
            "notes": "No Ko-fi URL verified in repo docs. No API automation configured.",
        },
        {
            "platform": "Printify",
            "status": "needs owner OAuth/approval/setup",
            "next_action": "Owner: confirm Printify is the fulfillment source for relevant products, verify product/variant mapping, and keep Shopify listings in sync.",
            "notes": "No Printify credentials or live publication state verified in repo. Treat as ops dependency, not a public sales channel.",
        },
        {
            "platform": "Facebook Page",
            "status": "staged / needs owner OAuth",
            "next_action": "Owner: add META_PAGE_ID and META_PAGE_ACCESS_TOKEN secrets (per SOCIAL_SETUP.md); then run social workflow manually to verify.",
            "notes": "Posting only possible with valid secrets. Missing secrets = SKIP. No public API for automated Marketplace listings.",
        },
        {
            "platform": "Instagram (Business/Creator)",
            "status": "staged / needs owner OAuth",
            "next_action": "Owner: link IG Business/Creator to Facebook Page and add IG_USER_ID + META_PAGE_ACCESS_TOKEN secrets.",
            "notes": "Requires public image URLs and approved permissions. Missing secrets = SKIP.",
        },
        {
            "platform": "YouTube",
            "status": "staged / needs owner OAuth",
            "next_action": "Owner: add YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN secrets; verify a test Short upload via workflow dispatch.",
            "notes": "Video/content must match verified product facts. Missing secrets = SKIP.",
        },
        {
            "platform": "TikTok",
            "status": "manual only / needs owner approval",
            "next_action": "Owner: upload prepared captions/videos manually until an audited TikTok Content Posting API app is approved.",
            "notes": "No public posting API without audited app; repo workflow should SKIP.",
        },
        {
            "platform": "Pinterest",
            "status": "staged / needs owner OAuth",
            "next_action": "Owner: add PINTEREST_ACCESS_TOKEN and PINTEREST_BOARD_ID secrets; confirm board and destination links.",
            "notes": "Use exact product URLs as destinations. Missing secrets = SKIP.",
        },
        {
            "platform": "LinkedIn",
            "status": "staged / needs owner OAuth",
            "next_action": "Owner: add LINKEDIN_ACCESS_TOKEN and LINKEDIN_AUTHOR_URN secrets; verify a test post.",
            "notes": "Use factual product copy only. Missing secrets = SKIP.",
        },
        {
            "platform": "Google Business Profile / Shopping",
            "status": "needs owner setup/approval",
            "next_action": "Owner: claim/verify Google Business Profile and set up Merchant Center/Shopping only with verified product data, shipping/returns, and policies.",
            "notes": "No Google Merchant/Business credentials or feed verified in repo. Do not claim listings are live.",
        },
    ]


def build_global_launch_md(products, platforms):
    lines = []
    lines.append("# Anasha Breenas Global Launch Plan (Verified / Staged)")
    lines.append("")
    lines.append(f"Generated (UTC): {now_iso()}")
    lines.append("")
    lines.append("## Verified source of truth")
    lines.append(f"- Shopify store: {STORE_URL}")
    lines.append("- Product/price verification source: `ANASHA_CAMPAIGN.md` (Shopify product JSON checked 2026-12-15 per that doc).")
    lines.append("- Rule: advertise only verified handles/prices/URLs. Do not claim sales, live inventory beyond verified JSON checks, or platform publication unless verified.")
    lines.append("")
    lines.append("## Verified products (use exact links)")
    lines.append("")
    lines.append("| Product | Price | Verified URL | Collection |")
    lines.append("|---|---:|---|---|")
    for p in products:
        lines.append(f"| {p['title']} | {money(p['price_usd'])} | {p['url']} | {p.get('collection','')} |")
    lines.append("")
    lines.append("## Platform-by-platform plan")
    lines.append("")
    lines.append("| Platform | Status | Exact next action | Notes |")
    lines.append("|---|---|---|---|")
    for row in platforms:
        notes = row["notes"].replace("|", "/")
        action = row["next_action"].replace("|", "/")
        lines.append(f"| {row['platform']} | {row['status']} | {action} | {notes} |")
    lines.append("")
    lines.append("## Global publishing rules")
    lines.append("- Use one product per post where possible; link directly to the exact product URL.")
    lines.append("- Keep copy factual: product name, verified price, made-to-order only when stated in verified source, and exact link.")
    lines.append("- No fake discounts, no fake reviews, no fake scarcity, no unverified shipping/return claims.")
    lines.append("- Missing platform credentials/approval means SKIP, not failure.")
    lines.append("- Before paid ads or major pushes, re-verify live price/availability from Shopify product JSON.")
    return "\n".join(lines) + "\n"


def make_post_copy(product):
    title = product["title"]
    price = money(product["price_usd"])
    url = product["url"]
    collection = product.get("collection", "Anasha Breenas")
    base = f"{title} ({collection}) — {price}. View the product here: {url}"
    short = f"{title} — {price}. {url}"
    fb = f"{title} from {collection}. Verified price: {price}. Product page: {url}"
    ig = f"{title} | {collection} | {price} | {url}"
    x = f"{title} — {price}. {url}"
    linkedin = f"{title} ({collection}) is listed at {price}. Verified product page: {url}"
    pinterest = f"{title} | {price} | {collection}. {url}"
    youtube = f"{title} — {price}. See the verified product page: {url}"
    tiktok = f"{title} — {price}. Link: {url}"
    return {
        "handle": product["handle"],
        "title": title,
        "price_usd": product["price_usd"],
        "url": url,
        "copy": {
            "generic": base,
            "short": short,
            "facebook": fb,
            "instagram": ig,
            "x": x,
            "linkedin": linkedin,
            "pinterest": pinterest,
            "youtube": youtube,
            "tiktok": tiktok,
        },
    }


def build_queue_boost(products):
    return {
        "generated_at_utc": now_iso(),
        "source": "ANASHA_CAMPAIGN.md verified product data",
        "rules": [
            "Factual copy only.",
            "Use exact product URLs.",
            "No invented discounts, sales, inventory counts, or publication claims.",
            "Platform posting requires secrets/approval per SOCIAL_SETUP.md; missing secrets = SKIP.",
        ],
        "items": [make_post_copy(p) for p in products],
    }


def build_status_md(products, platforms):
    lines = []
    lines.append("# ANASHA GLOBAL STATUS")
    lines.append("")
    lines.append(f"Generated (UTC): {now_iso()}")
    lines.append("")
    lines.append("## Verified live (from repo docs)")
    lines.append(f"- Shopify store: {STORE_URL} (verified in `ANASHA_CAMPAIGN.md`).")
    lines.append(f"- Verified product records generated: {len(products)} (6 Anasha + 4 13Teens) with exact URLs/prices from `ANASHA_CAMPAIGN.md`.")
    lines.append("- Existing social/research/refill workflows are present in repo (`.github/workflows/social.yml`, `daily-research.yml`, `refill-queues.yml`).")
    for p in platforms:
        if p["status"].lower().startswith("live") and not p["platform"].startswith("Shopify"):
            lines.append(f"- {p['platform']}: {p['status']}")
    lines.append("")
    lines.append("## Staged / prepared by this automation")
    lines.append("- `anasha/global-launch.md` — platform plan with exact next actions and honest statuses.")
    lines.append("- `anasha/product-catalog-verified.json` — verified product catalog (names/prices/URLs/source note).")
    lines.append("- `anasha/queue-boost.json` — factual cross-platform post copy for every verified product.")
    lines.append("- `.github/workflows/anasha-global.yml` — daily + manual workflow to regenerate these files and commit only when changed.")
    lines.append("")
    lines.append("## Needs owner credentials / approval / manual action")
    for p in platforms:
        lines.append(f"- {p['platform']}: {p['next_action']}")
    lines.append("")
    lines.append("## Safety / truth rules")
    lines.append("- No sales claims. No unverified inventory claims. No platform publication claims unless verified.")
    lines.append("- Posting requires repo secrets per `SOCIAL_SETUP.md`; missing secrets must result in SKIP in posting workflows.")
    lines.append("- TikTok: no public posting API without audited app; manual upload only.")
    return "\n".join(lines) + "\n"


def main():
    try:
        ensure_dir(ANASHA_DIR)
        products = load_products()
        platforms = platform_rows()

        catalog = build_catalog(products)
        queue_boost = build_queue_boost(products)
        global_launch = build_global_launch_md(products, platforms)
        status_md = build_status_md(products, platforms)

        write_json(os.path.join(ANASHA_DIR, "product-catalog-verified.json"), catalog)
        write_json(os.path.join(ANASHA_DIR, "queue-boost.json"), queue_boost)
        write_text(os.path.join(ANASHA_DIR, "global-launch.md"), global_launch)
        write_text(os.path.join(ANASHA_DIR, "GLOBAL_STATUS.md"), status_md)

        print("Generated anasha/product-catalog-verified.json")
        print("Generated anasha/global-launch.md")
        print("Generated anasha/queue-boost.json")
        print("Generated anasha/GLOBAL_STATUS.md")
        return 0
    except Exception as e:
        try:
            sys.stderr.write(f"anasha_global.py error: {e}\n")
        except Exception:
            pass
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
