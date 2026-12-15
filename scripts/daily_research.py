#!/usr/bin/env python3
"""Tekron Gaming daily research.

Runs with the Python standard library only. Designed for GitHub Actions so it
runs even when the local computer is off.

What it does:
  1. Pulls public gaming RSS feeds.
  2. Filters for our tracked titles/keywords.
  3. Checks the live Payhip store is reachable and counts listed products.
  4. Writes a dated markdown log + a JSON heartbeat.
No login, no purchases, no scraping of protected pages.
"""
from __future__ import annotations

import json
import re
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "logs"
ANALYTICS = ROOT / "analytics"
LOGS.mkdir(parents=True, exist_ok=True)
ANALYTICS.mkdir(parents=True, exist_ok=True)

FEEDS = [
    ("GameSpot", "https://www.gamespot.com/feeds/mashup/"),
    ("IGN", "https://feeds.ign.com/ign/games-all"),
    ("PC Gamer", "https://www.pcgamer.com/rss/"),
]

KEYWORDS = [
    "gta", "grand theft auto", "nba 2k", "resident evil", "call of duty",
    "modern warfare", "royal match", "monopoly go", "steam", "playstation",
    "xbox", "nintendo switch",
]

UA = "TekronGamingResearch/1.0 (+https://tekron.local)"
BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)


def fetch(url: str, timeout: int = 20, ua: str = UA) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def parse_feed(name: str, url: str) -> list[dict]:
    out: list[dict] = []
    try:
        raw = fetch(url)
        root = ET.fromstring(raw)
        for item in root.iter("item"):
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub = (item.findtext("pubDate") or "").strip()
            blob = title.lower()
            if any(k in blob for k in KEYWORDS):
                out.append({"source": name, "title": title, "link": link, "date": pub})
    except (urllib.error.URLError, ET.ParseError, TimeoutError) as exc:
        out.append({"source": name, "title": f"[feed error] {exc}", "link": "", "date": ""})
    return out[:25]


def check_payhip() -> dict:
    url = "https://payhip.com/reachhigherthanbefore"
    headers_note = "bot-protection may block automated checks; 403 does not mean the store is down"
    try:
        html = fetch(url, ua=BROWSER_UA).decode("utf-8", "ignore")
        products = len(set(re.findall(r"https://payhip\.com/b/[A-Za-z0-9]+", html)))
        return {"status": "reachable", "reachable": True,
                "listed_products": products, "url": url}
    except urllib.error.HTTPError as exc:
        return {"status": "blocked", "reachable": None, "http_code": exc.code,
                "url": url, "note": headers_note}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "reachable": False, "error": str(exc), "url": url}


def main() -> None:
    now = datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    news: list[dict] = []
    for name, url in FEEDS:
        news.extend(parse_feed(name, url))

    payhip = check_payhip()

    lines = [
        f"# Tekron Gaming — Daily Research {day}",
        "",
        f"Generated: {stamp}",
        "",
        "## Live store check",
        f"- Payhip status: **{payhip.get('status')}**",
        f"- Listed product links detected: **{payhip.get('listed_products', 'n/a')}**",
        f"- URL: {payhip.get('url')}",
        f"- Note: {payhip.get('note', '')}",
        "",
        "## Tracked-title headlines",
    ]
    if news:
        for n in news:
            lines.append(f"- [{n['source']}] {n['title']}  \n  {n['link']}")
    else:
        lines.append("- No matching headlines today.")

    lines += [
        "",
        "## Action reminder",
        "- Confirm any price before promoting it.",
        "- Do not list new AAA games without an authorized invoice.",
        "- Update `reports/DAILY_REVENUE_REPORT.md` with verified sales only.",
        "",
    ]

    (LOGS / f"daily-{day}.md").write_text("\n".join(lines), encoding="utf-8")

    heartbeat = {
        "last_run_utc": stamp,
        "payhip": payhip,
        "headline_count": len(news),
        "headlines": news[:10],
    }
    (ANALYTICS / "heartbeat.json").write_text(
        json.dumps(heartbeat, indent=2), encoding="utf-8"
    )
    print(f"Wrote logs/daily-{day}.md and analytics/heartbeat.json")


if __name__ == "__main__":
    main()
