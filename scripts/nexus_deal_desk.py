#!/usr/bin/env python3
"""
Tekron Nexus Deal Desk - public lead discovery (stdlib only).

Scans public RSS sources for buyer/seller brokerage opportunities across
multiple categories. Outputs are DISCOVERED LEADS, not verified deals.
No API keys. No third-party packages. Safe to run in GitHub Actions.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "deal-desk"
OPPORTUNITIES_PATH = OUT_DIR / "opportunities.json"
REPORT_PATH = OUT_DIR / "daily-report.md"
OUTREACH_PATH = OUT_DIR / "outreach-drafts.md"

MAX_ITEMS = 120
PER_QUERY_LIMIT = 12
TIMEOUT = 20
USER_AGENT = "TekronNexusDealDesk/1.0 (+https://github.com/tekron-nexus) Python-urllib"

# Category -> search queries (public RSS discovery only)
CATEGORY_QUERIES = {
    "commercial_industrial_equipment": [
        "commercial industrial equipment for sale wholesale",
        "used industrial machinery liquidation sale",
    ],
    "wholesale_bulk_inventory": [
        "wholesale bulk inventory liquidation lot for sale",
        "closeout overstock pallet inventory wholesale",
    ],
    "real_estate_commercial_property": [
        "commercial property for sale business real estate",
        "industrial warehouse property for sale",
    ],
    "business_for_sale_acquisition": [
        "business for sale acquisition opportunity",
        "company for sale owner retiring acquisition",
    ],
    "manufacturers_distributors_suppliers": [
        "manufacturer seeking distributors suppliers partnership",
        "factory direct supplier wholesale distributor",
    ],
    "government_private_contracts": [
        "government contract opportunity small business",
        "private sector contract bidding opportunity",
    ],
    "import_export": [
        "import export trade opportunity wholesale",
        "export supplier seeking buyers international trade",
    ],
    "services_partnerships_licensing": [
        "strategic partnership licensing opportunity business",
        "B2B services partnership distribution licensing",
    ],
}


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def clean_text(value: str | None, limit: int = 280) -> str:
    if not value:
        return ""
    # strip tags and collapse whitespace
    text = re.sub(r"<[^>]+>", " ", value)
    text = re.sub(r"\s+", " ", text).strip()
    # decode common entities minimally
    replacements = {
        "&amp;": "&",
        "&lt;": "<",
        "&gt;": ">",
        "&quot;": '"',
        "&#39;": "'",
        "&nbsp;": " ",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    if len(text) > limit:
        text = text[: limit - 3].rstrip() + "..."
    return text


def normalize_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    # Drop common tracking params to improve dedupe
    try:
        parts = urllib.parse.urlsplit(url)
        qs = urllib.parse.parse_qsl(parts.query, keep_blank_values=False)
        filtered = [(k, v) for k, v in qs if not k.lower().startswith("utm_") and k.lower() not in {"oc", "ved", "usg"}]
        new_query = urllib.parse.urlencode(filtered)
        cleaned = urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, new_query, ""))
        return cleaned
    except Exception:
        return url


def parse_date(value: str | None) -> str:
    if not value:
        return ""
    value = value.strip()
    # RFC 2822 (RSS pubDate)
    try:
        dt = parsedate_to_datetime(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    except Exception:
        pass
    # ISO-ish
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    except Exception:
        return value[:40]


def make_id(url: str, title: str) -> str:
    base = (normalize_url(url) or title.lower().strip()).encode("utf-8", errors="ignore")
    return hashlib.sha1(base).hexdigest()[:16]


def fetch_url(url: str) -> bytes | None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/xml, text/xml, */*"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.read()
    except Exception as exc:
        print(f"[warn] fetch failed: {url} -> {exc}", file=sys.stderr)
        return None


def parse_feed(xml_bytes: bytes, source_name: str) -> list[dict]:
    items: list[dict] = []
    try:
        root = ET.fromstring(xml_bytes)
    except Exception as exc:
        print(f"[warn] xml parse failed ({source_name}): {exc}", file=sys.stderr)
        return items

    # RSS 2.0
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub = (item.findtext("pubDate") or item.findtext("{http://purl.org/dc/elements/1.1/}date") or "").strip()
        desc = (item.findtext("description") or item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or "").strip()
        source_el = item.find("{http://rssnamespace.org/feedburner/ext/1.0}origLink")
        if source_el is not None and (source_el.text or "").strip():
            link = source_el.text.strip()
        if title or link:
            items.append({"title": title, "url": link, "published": pub, "summary": desc})
    if items:
        return items

    # Atom
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    for entry in root.findall(".//atom:entry", ns):
        title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
        link = ""
        for link_el in entry.findall("atom:link", ns):
            rel = link_el.get("rel", "alternate")
            href = link_el.get("href", "")
            if rel == "alternate" and href:
                link = href
                break
            if not link and href:
                link = href
        pub = (entry.findtext("atom:updated", default="", namespaces=ns) or entry.findtext("atom:published", default="", namespaces=ns) or "").strip()
        desc = (entry.findtext("atom:summary", default="", namespaces=ns) or entry.findtext("atom:content", default="", namespaces=ns) or "").strip()
        if title or link:
            items.append({"title": title, "url": link, "published": pub, "summary": desc})
    return items


def build_sources(query: str) -> list[tuple[str, str]]:
    q = urllib.parse.quote_plus(query)
    return [
        ("google_news", f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"),
        ("bing_news", f"https://www.bing.com/news/search?q={q}&format=RSS"),
    ]


def discover() -> tuple[list[dict], list[str]]:
    discovered: list[dict] = []
    warnings: list[str] = []
    seen: set[str] = set()
    seen_titles: set[str] = set()
    ts = now_utc()

    for category, queries in CATEGORY_QUERIES.items():
        for query in queries:
            for source_name, url in build_sources(query):
                xml_bytes = fetch_url(url)
                if xml_bytes is None:
                    warnings.append(f"fetch_failed:{source_name}:{category}")
                    continue
                entries = parse_feed(xml_bytes, source_name)
                if not entries:
                    # not fatal; some queries/sources return empty or blocked markup
                    continue
                count = 0
                for entry in entries:
                    title = clean_text(entry.get("title"), 180)
                    link = normalize_url(entry.get("url", ""))
                    if not title and not link:
                        continue
                    title_key = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
                    dedupe_key = link.lower() or f"title:{title_key}"
                    if not dedupe_key or dedupe_key in seen:
                        continue
                    if title_key and title_key in seen_titles:
                        continue
                    seen.add(dedupe_key)
                    if title_key:
                        seen_titles.add(title_key)
                    discovered.append(
                        {
                            "id": make_id(link, title),
                            "title": title or "(untitled lead)",
                            "category": category,
                            "source": source_name,
                            "query": query,
                            "url": link,
                            "published": parse_date(entry.get("published")),
                            "summary": clean_text(entry.get("summary"), 280),
                            "discovery_utc": ts,
                            "status": "discovered",
                            "verification": "unverified",
                        }
                    )
                    count += 1
                    if count >= PER_QUERY_LIMIT:
                        break

    # newest first where possible, stable fallback
    def sort_key(item: dict) -> str:
        return item.get("published") or item.get("discovery_utc") or ""

    discovered.sort(key=sort_key, reverse=True)
    return discovered[:MAX_ITEMS], warnings


def load_existing() -> list[dict]:
    if not OPPORTUNITIES_PATH.exists():
        return []
    try:
        data = json.loads(OPPORTUNITIES_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("opportunities"), list):
            return [x for x in data["opportunities"] if isinstance(x, dict)]
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict)]
    except Exception as exc:
        print(f"[warn] could not read existing opportunities: {exc}", file=sys.stderr)
    return []


def merge_opportunities(new_items: list[dict], existing: list[dict]) -> list[dict]:
    # Preserve existing items (may have manual status updates later) and prepend new ones.
    merged: list[dict] = []
    seen: set[str] = set()
    for item in new_items + existing:
        url = normalize_url(item.get("url", ""))
        title = clean_text(item.get("title"), 180)
        title_key = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
        key = url.lower() or f"title:{title_key}"
        if not key or key in seen:
            continue
        seen.add(key)
        # normalize required fields
        merged.append(
            {
                "id": item.get("id") or make_id(url, title),
                "title": title or "(untitled lead)",
                "category": item.get("category") or "uncategorized",
                "source": item.get("source") or "unknown",
                "url": url,
                "published": item.get("published") or "",
                "summary": clean_text(item.get("summary"), 280),
                "discovery_utc": item.get("discovery_utc") or now_utc(),
                "status": item.get("status") or "discovered",
                "verification": item.get("verification") or "unverified",
            }
        )
    def sort_key(item: dict) -> str:
        return item.get("published") or item.get("discovery_utc") or ""
    merged.sort(key=sort_key, reverse=True)
    return merged[:MAX_ITEMS]


def category_label(key: str) -> str:
    return key.replace("_", " ").title()


def write_opportunities(items: list[dict], warnings: list[str]) -> None:
    payload = {
        "generated_utc": now_utc(),
        "disclaimer": "Discovered public leads only. Not verified deals. No outreach sent automatically.",
        "count": len(items),
        "warnings": warnings[:30],
        "opportunities": items,
    }
    OPPORTUNITIES_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_report(items: list[dict], warnings: list[str]) -> None:
    ts = now_utc()
    counts: dict[str, int] = {}
    for item in items:
        cat = item.get("category", "uncategorized")
        counts[cat] = counts.get(cat, 0) + 1

    lines: list[str] = []
    lines.append("# Tekron Nexus Deal Desk - Daily Report")
    lines.append("")
    lines.append(f"Generated (UTC): {ts}")
    lines.append("")
    lines.append("## Status")
    lines.append("")
    lines.append("- These are **discovered public leads only**. They are **not verified deals**.")
    lines.append("- No claims of availability, pricing, counterparties, or closing are made.")
    lines.append("- Before any introduction: confirm identity, authority, asset/service reality, and written fee agreement.")
    lines.append("")
    lines.append("## Counts by Category")
    lines.append("")
    if counts:
        for cat in sorted(counts):
            lines.append(f"- {category_label(cat)}: {counts[cat]}")
    else:
        lines.append("- No opportunities captured in this run.")
    lines.append("")
    lines.append("## Top 10 Opportunities (Unverified)")
    lines.append("")
    top = items[:10]
    if not top:
        lines.append("No leads available. Check feed access on next scheduled run.")
    else:
        for i, item in enumerate(top, start=1):
            title = item.get("title") or "(untitled lead)"
            url = item.get("url") or ""
            cat = category_label(item.get("category", "uncategorized"))
            pub = item.get("published") or "unknown"
            src = item.get("source") or "unknown"
            lines.append(f"{i}. **{title}**")
            lines.append(f"   - Category: {cat}")
            lines.append(f"   - Source: {src} | Published: {pub}")
            if url:
                lines.append(f"   - URL: {url}")
            summary = item.get("summary") or ""
            if summary:
                lines.append(f"   - Summary: {summary}")
    lines.append("")
    lines.append("## Operating Notes")
    lines.append("")
    lines.append("- 24h: Review new leads, discard obvious mismatches, flag any that merit verification.")
    lines.append("- 48h: Respond to real inbound inquiries within 2 business days; send only factual, non-spammy outreach.")
    lines.append("- 72h: Follow up once on qualified leads, then move on. Log verified progress only.")
    if warnings:
        lines.append("")
        lines.append("## Fetch Warnings (non-fatal)")
        lines.append("")
        for w in warnings[:20]:
            lines.append(f"- {w}")
    lines.append("")
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def write_outreach(items: list[dict]) -> None:
    ts = now_utc()
    lines: list[str] = []
    lines.append("# Tekron Nexus Deal Desk - Outreach Drafts")
    lines.append("")
    lines.append(f"Generated (UTC): {ts}")
    lines.append("")
    lines.append("## Rules (mandatory)")
    lines.append("")
    lines.append("- Use only for leads that pass a basic relevance check.")
    lines.append("- Be factual and brief. No spam. No fabricated names, contacts, prices, or claims.")
    lines.append("- Confirm identity/authority and get a written fee agreement before any introduction.")
    lines.append("- Log only verified progress.")
    lines.append("")
    lines.append("## Generic Intro Template")
    lines.append("")
    lines.append("Subject: Quick question about [specific opportunity]")
    lines.append("")
    lines.append("Hi [Name/Team],")
    lines.append("")
    lines.append("I'm reaching out from Tekron Nexus. We saw your public listing/update regarding [specific opportunity] and wanted to confirm whether it is still active.")
    lines.append("")
    lines.append("If it is, we may be able to make a relevant introduction on a brokered basis. Before any introduction, we work with a written fee agreement and confirm basic details on both sides.")
    lines.append("")
    lines.append("If appropriate, please reply with the best contact and a good time for a brief call/email exchange.")
    lines.append("")
    lines.append("Regards,")
    lines.append("Tekron Nexus")
    lines.append("")
    lines.append("## Lead-Specific Drafts (Top 10, unverified)")
    lines.append("")

    top = items[:10]
    if not top:
        lines.append("No drafts generated (no leads captured).")
    else:
        for i, item in enumerate(top, start=1):
            title = item.get("title") or "(untitled lead)"
            url = item.get("url") or "[public link]"
            cat = category_label(item.get("category", "uncategorized"))
            lines.append(f"### {i}. {title}")
            lines.append(f"- Category: {cat}")
            lines.append(f"- Source link: {url}")
            lines.append("")
            lines.append("Draft:")
            lines.append("")
            lines.append(f"Hi [Name/Team],")
            lines.append("")
            lines.append(f"I'm reaching out from Tekron Nexus. We came across the public listing/update \"{title}\" ({url}) and wanted to confirm whether it is still active and open to a qualified introduction.")
            lines.append("")
            lines.append("If so, we can share the basics of a potential fit after confirming details. We work on a written fee agreement before any introduction and keep outreach factual and limited.")
            lines.append("")
            lines.append("If helpful, please reply with the right point of contact and preferred next step.")
            lines.append("")
            lines.append("Regards,")
            lines.append("Tekron Nexus")
            lines.append("")

    OUTREACH_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        new_items, warnings = discover()
    except Exception as exc:
        # Never fail the workflow because of a discovery error.
        print(f"[warn] discovery error (non-fatal): {exc}", file=sys.stderr)
        new_items, warnings = [], [f"discovery_error:{exc}"]

    existing = load_existing()
    merged = merge_opportunities(new_items, existing)

    try:
        write_opportunities(merged, warnings)
        write_report(merged, warnings)
        write_outreach(merged)
    except Exception as exc:
        # Writing outputs is essential; still exit 0 to avoid breaking automation,
        # but surface the error clearly.
        print(f"[error] failed to write outputs: {exc}", file=sys.stderr)
        return 0

    print(f"Deal desk run complete. new={len(new_items)} merged={len(merged)} warnings={len(warnings)}")
    print(f"Wrote: {OPPORTUNITIES_PATH}")
    print(f"Wrote: {REPORT_PATH}")
    print(f"Wrote: {OUTREACH_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
