#!/usr/bin/env python3
"""Post the next queued item to a Facebook Page via the Graph API.

Runs in GitHub Actions with the laptop off. Requires two repo secrets:
  META_PAGE_ID
  META_PAGE_ACCESS_TOKEN   (Page access token with pages_manage_posts)

Notes:
  - This posts to a Facebook *Page* feed (allowed via API).
  - Facebook Marketplace has no public automated-listing API; automating it is
    against Meta's terms. Marketplace listings must be created manually.
  - If secrets are missing, it exits cleanly without posting.
"""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "queue" / "facebook-queue.json"
API = "https://graph.facebook.com/v21.0"


def main() -> None:
    page_id = os.getenv("META_PAGE_ID", "").strip()
    token = os.getenv("META_PAGE_ACCESS_TOKEN", "").strip()

    if not page_id or not token:
        print("SKIP: META_PAGE_ID / META_PAGE_ACCESS_TOKEN secrets not set.")
        return

    data = json.loads(QUEUE.read_text(encoding="utf-8"))
    posts = data.get("posts", [])
    nxt = next((p for p in posts if not p.get("sent")), None)
    if not nxt:
        print("SKIP: queue is empty (all posts sent).")
        return

    payload = urllib.parse.urlencode(
        {"message": nxt["message"], "access_token": token}
    ).encode()
    req = urllib.request.Request(f"{API}/{page_id}/feed", data=payload, method="POST")

    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            resp = json.loads(r.read().decode())
    except Exception as exc:  # noqa: BLE001
        print(f"POST FAILED: {exc}")
        raise SystemExit(1)

    nxt["sent"] = True
    nxt["sent_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    nxt["facebook_post_id"] = resp.get("id", "")
    data["posts"] = posts
    QUEUE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"POSTED id={resp.get('id')} :: {nxt['id']}")


if __name__ == "__main__":
    main()
