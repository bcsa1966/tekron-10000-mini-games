#!/usr/bin/env python3
"""Delegate deal analysis to an AI model when a key is available.

Runs in GitHub Actions. If OPENROUTER_API_KEY is present, it asks the model
to score/filter discovered opportunities and propose buyer/seller matches.
If absent, it still produces deterministic matches so the pipeline never stops.
No deal, sale, contact, or signature is fabricated.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
DD = ROOT / "deal-desk"
OPPS = DD / "opportunities.json"
MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")
URL = "https://openrouter.ai/api/v1/chat/completions"

BUYER_WORDS = ["wanted to buy", "looking to buy", "looking for supplier", "seeking supplier", "purchase request", "purchase order", "procurement notice", "request for quotation", "request for proposal", "rfq", "rfp", "tender", "bid invitation", "sourcing requirement", "require quote", "needs supplier"]
SELLER_WORDS = ["available for sale", "for sale", "available inventory", "stock available", "we supply", "offering", "seeking buyers", "supplier of", "manufacturer of", "distributor of", "wholesale supply", "bulk supply", "exporter of"]

SIDES = {
    "commercial/industrial equipment": ["equipment", "machine", "industrial", "robotics", "construction", "energy", "pump", "motor"],
    "wholesale/bulk inventory": ["wholesale", "bulk", "inventory", "stock", "pallet", "cases", "distributor"],
    "real estate/commercial property": ["real estate", "property", "commercial", "office", "warehouse", "land", "development"],
    "businesses/acquisitions": ["business for sale", "acquisition", "merger", "equity", "company sale", "franchise"],
    "manufacturers/suppliers": ["manufacturer", "supplier", "oem", "odm", "factory", "distributor"],
    "government/private contracts": ["contract", "rfp", "rfq", "tender", "bid", "procurement", "sam.gov", "ted"],
    "import/export": ["import", "export", "incoterm", "customs", "freight", "shipping", "cross-border"],
    "services/partnerships/licensing": ["service", "partnership", "licensing", "joint venture", "distribute", "agent", "reseller"],
}


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_opps() -> list[dict]:
    try:
        data = json.loads(OPPS.read_text(encoding="utf-8"))
    except Exception:
        return []
    if isinstance(data, dict):
        return data.get("opportunities", data.get("items", []))
    return data if isinstance(data, list) else []


def score_side(text: str) -> tuple[str, int]:
    t = text.lower()
    b = sum(1 for w in BUYER_WORDS if w in t)
    s = sum(1 for w in SELLER_WORDS if w in t)
    if b > s:
        return "buyer", b - s
    if s > b:
        return "seller", s - b
    return "unknown", 0


def category_of(text: str) -> str:
    t = text.lower()
    best, hits = "other", 0
    for cat, words in SIDES.items():
        n = sum(1 for w in words if w in t)
        if n > hits:
            best, hits = cat, n
    return best


def deterministic_matches(opps: list[dict]) -> list[dict]:
    buyers, sellers = [], []
    for o in opps:
        text = " ".join(str(o.get(k, "")) for k in ("title", "summary", "category", "source"))
        side, strength = score_side(text)
        rec = {"id": o.get("id"), "title": o.get("title"), "url": o.get("url"),
               "category": category_of(text), "side": side, "strength": strength}
        if side == "buyer":
            buyers.append(rec)
        elif side == "seller":
            sellers.append(rec)
    out = []
    for b in buyers[:30]:
        for s in sellers[:30]:
            if b["category"] == s["category"] and b["category"] != "other":
                out.append({"buyer": b, "seller": s, "score": 60 + b["strength"] + s["strength"],
                            "status": "candidate_match", "reason": "same category + opposing intent signals"})
    out.sort(key=lambda x: x["score"], reverse=True)
    return out[:25]


def ai_matches(opps: list[dict]) -> tuple[list[dict], str]:
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key or not opps:
        return [], "AI model not configured; deterministic matching used."
    compact = [{"id": o.get("id"), "title": o.get("title"), "summary": str(o.get("summary", ""))[:280],
                "url": o.get("url"), "category": o.get("category")} for o in opps[:80]]
    prompt = (
        "You are Tekron Nexus deal analyst. From these discovered public leads, identify only candidate "
        "buyer/seller matches. Do not invent contacts, facts, prices, agreements, or deals. Return strict JSON "
        "with key 'matches' as an array of objects: buyer_id, seller_id, reason, score(0-100), confidence(low/medium/high). "
        "If no credible match, return empty array.\n\n" + json.dumps(compact, ensure_ascii=False)
    )
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                       "temperature": 0.1, "max_tokens": 1800}).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json",
        "HTTP-Referer": "https://bcsa1966.github.io/tekron-10000-mini-games/",
        "X-Title": "Tekron Nexus Deal Desk", "User-Agent": "tekron-nexus/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        content = data["choices"][0]["message"]["content"]
        parsed = json.loads(re.sub(r"^```(?:json)?|```$", "", content.strip()))
        return parsed.get("matches", []), f"AI model {MODEL} completed."
    except Exception as exc:
        return [], f"AI model unavailable ({type(exc).__name__}); deterministic matching used."


def main() -> int:
    opps = load_opps()
    ai, note = ai_matches(opps)
    fallback = deterministic_matches(opps)
    payload = {"generated_utc": now(), "opportunity_count": len(opps), "note": note,
               "ai_matches": ai, "deterministic_candidates": fallback}
    (DD / "ai-matches.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Nexus AI Deal Analysis", "", f"Generated: {payload['generated_utc']}", "", note, "",
             f"Opportunities analyzed: {len(opps)}", f"Deterministic candidate matches: {len(fallback)}",
             f"AI matches: {len(ai)}", "", "No match is a verified deal. Both sides must be verified and fee terms agreed in writing before introduction.", ""]
    if fallback:
        lines += ["## Top deterministic candidates", ""]
        for m in fallback[:10]:
            b, s = m["buyer"], m["seller"]
            lines.append(f"- {b['category']}: buyer [{b['title']}]({b['url']}) ↔ seller [{s['title']}]({s['url']}) — score {m['score']}")
        lines.append("")
    (DD / "ai-matches.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"AI dispatch complete: {len(opps)} opportunities, {len(fallback)} candidates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
