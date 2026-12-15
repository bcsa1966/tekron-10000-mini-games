#!/usr/bin/env python3
"""Unified social poster for Tekron.

One script, many platforms. Runs in GitHub Actions (laptop can be off).
Each platform reads its own queue file and sends the next unsent item.

Design rules:
  * If the required secrets are missing, exit 0 with SKIP (never fail the run).
  * Never touch personal profiles; only Pages / business accounts you own.
  * No scraping, no account creation, no ToS bypasses.

Usage:
    python scripts/social_post.py facebook
    python scripts/social_post.py instagram
    python scripts/social_post.py pinterest
    python scripts/social_post.py x
    python scripts/social_post.py linkedin
    python scripts/social_post.py youtube
    python scripts/social_post.py tiktok
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
_QUEUE_ROOT = ROOT / ("site" if (ROOT / "site").exists() else "")
QUEUE_DIR = pathlib.Path(os.getenv("QUEUE_DIR", str(_QUEUE_ROOT / "queue")))
GRAPH = "https://graph.facebook.com/v21.0"


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def queue_path(platform: str) -> pathlib.Path:
    return QUEUE_DIR / f"{platform}-queue.json"


def load_queue(platform: str) -> dict:
    path = queue_path(platform)
    if not path.exists():
        return {"posts": []}
    return json.loads(path.read_text(encoding="utf-8"))


def save_queue(platform: str, data: dict) -> None:
    queue_path(platform).write_text(json.dumps(data, indent=2), encoding="utf-8")


def mark_sent(platform: str, item: dict, remote_id: str) -> None:
    data = load_queue(platform)
    for p in data.get("posts", []):
        if p.get("id") == item.get("id"):
            p["sent"] = True
            p["sent_at_utc"] = utcnow()
            p["remote_id"] = remote_id
    save_queue(platform, data)


def request_json(url: str, payload: dict | None = None, headers: dict | None = None) -> dict:
    data = None
    hdrs = {"User-Agent": "tekron-social/1.0", "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    if payload is not None:
        data = json.dumps(payload).encode()
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=hdrs,
                                 method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode("utf-8", "replace")
    return json.loads(body) if body else {}


def post_form(url: str, fields: dict) -> dict:
    data = urllib.parse.urlencode(fields).encode()
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"User-Agent": "tekron-social/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


# --------------------------------------------------------------------------- #
# Platform senders
# --------------------------------------------------------------------------- #
def send_facebook(item: dict) -> str:
    page_id = os.getenv("META_PAGE_ID", "").strip()
    token = os.getenv("META_PAGE_ACCESS_TOKEN", "").strip()
    if not page_id or not token:
        raise Skip("META_PAGE_ID / META_PAGE_ACCESS_TOKEN not set")
    resp = post_form(f"{GRAPH}/{page_id}/feed",
                     {"message": item["message"], "access_token": token})
    return resp.get("id", "")


def send_instagram(item: dict) -> str:
    ig_id = os.getenv("IG_USER_ID", "").strip()
    token = os.getenv("META_PAGE_ACCESS_TOKEN", "").strip()
    if not ig_id or not token:
        raise Skip("IG_USER_ID / META_PAGE_ACCESS_TOKEN not set")
    image = item.get("image_url", "").strip()
    ensure_public_image(image)
    created = post_form(f"{GRAPH}/{ig_id}/media",
                        {"image_url": image, "caption": item.get("caption", item.get("message", "")),
                         "access_token": token})
    creation_id = created.get("id")
    if not creation_id:
        raise RuntimeError(f"instagram media create returned {created}")
    published = post_form(f"{GRAPH}/{ig_id}/media_publish",
                          {"creation_id": creation_id, "access_token": token})
    return published.get("id", creation_id)


def send_pinterest(item: dict) -> str:
    token = os.getenv("PINTEREST_ACCESS_TOKEN", "").strip()
    if not token:
        raise Skip("PINTEREST_ACCESS_TOKEN not set")
    image = item.get("image_url", "").strip()
    board = item.get("board_id", "").strip() or os.getenv("PINTEREST_BOARD_ID", "").strip()
    ensure_public_image(image)
    if not board:
        raise Skip("needs image_url and board_id")
    body = {
        "board_id": board,
        "title": item.get("title", "")[:100],
        "description": item.get("description", item.get("message", ""))[:800],
        "link": item.get("link", ""),
        "media_source": {"source_type": "image_url", "url": image},
    }
    resp = request_json("https://api.pinterest.com/v5/pins", body,
                        {"Authorization": f"Bearer {token}"})
    return resp.get("id", "")


def send_x(item: dict) -> str:
    token = os.getenv("X_ACCESS_TOKEN", "").strip()
    if not token:
        raise Skip("X_ACCESS_TOKEN not set")
    resp = request_json("https://api.twitter.com/2/tweets",
                        {"text": item.get("text", item.get("message", ""))},
                        {"Authorization": f"Bearer {token}"})
    return resp.get("data", {}).get("id", "")


def send_linkedin(item: dict) -> str:
    token = os.getenv("LINKEDIN_ACCESS_TOKEN", "").strip()
    author = os.getenv("LINKEDIN_AUTHOR_URN", "").strip()
    if not token or not author:
        raise Skip("LINKEDIN_ACCESS_TOKEN / LINKEDIN_AUTHOR_URN not set")
    body = {
        "author": author,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": item.get("text", item.get("message", ""))},
                "shareMediaCategory": "NONE",
            }
        },
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
    }
    resp = request_json("https://api.linkedin.com/v2/ugcPosts", body, {
        "Authorization": f"Bearer {token}",
        "X-Restli-Protocol-Version": "2.0.0",
    })
    return resp.get("id", "")


def _google_access_token() -> str:
    cid = os.getenv("YT_CLIENT_ID", "").strip()
    secret = os.getenv("YT_CLIENT_SECRET", "").strip()
    refresh = os.getenv("YT_REFRESH_TOKEN", "").strip()
    if not (cid and secret and refresh):
        raise Skip("YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN not set")
    payload = urllib.parse.urlencode({
        "client_id": cid, "client_secret": secret,
        "refresh_token": refresh, "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=payload,
                                 headers={"User-Agent": "tekron-social/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())["access_token"]


def send_youtube(item: dict) -> str:
    token = _google_access_token()
    video = item.get("video_file", "").strip()
    if not video or not (QUEUE_DIR / video).exists():
        raise Skip(f"video file not found: {video!r}")
    meta = {
        "snippet": {
            "title": item.get("title", "Tekron")[:100],
            "description": item.get("description", ""),
            "tags": item.get("tags", []),
            "categoryId": item.get("category_id", "22"),
        },
        "status": {"privacyStatus": item.get("privacy", "public"),
                   "selfDeclaredMadeForKids": False},
    }
    init = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos"
        "?uploadType=resumable&part=snippet,status",
        data=json.dumps(meta).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "X-Upload-Content-Type": "video/mp4", "User-Agent": "tekron-social/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(init, timeout=60) as r:
        upload_url = r.headers["Location"]
    blob = (QUEUE_DIR / video).read_bytes()
    put = urllib.request.Request(upload_url, data=blob, method="PUT",
                                 headers={"Content-Type": "video/mp4"})
    with urllib.request.urlopen(put, timeout=300) as r:
        return json.loads(r.read().decode()).get("id", "")


def send_tiktok(item: dict) -> str:
    # TikTok's Content Posting API requires an app that has passed their audit.
    # Until then the only compliant route is manual upload.
    raise Skip("TikTok Content Posting API needs an audited app; post manually until then")


SENDERS = {
    "facebook": send_facebook,
    "instagram": send_instagram,
    "pinterest": send_pinterest,
    "x": send_x,
    "linkedin": send_linkedin,
    "youtube": send_youtube,
    "tiktok": send_tiktok,
}


class Skip(Exception):
    pass


def ensure_public_image(url: str) -> None:
    if not url:
        raise Skip("queue item has no public image_url")
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": "tekron-social/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            if r.status != 200:
                raise Skip(f"image not live yet ({r.status})")
    except Exception as exc:  # noqa: BLE001
        raise Skip(f"image not live yet: {exc}")


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in SENDERS:
        print("usage: social_post.py <" + "|".join(SENDERS) + ">")
        return 2
    platform = sys.argv[1]
    data = load_queue(platform)
    posts = data.get("posts", [])
    item = next((p for p in posts if not p.get("sent")), None)
    if not item:
        print(f"SKIP: {platform} queue is empty")
        return 0
    try:
        remote_id = SENDERS[platform](item)
    except Skip as exc:
        print(f"SKIP: {exc}")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"POST FAILED [{platform}] {item.get('id')}: {exc}")
        return 1
    mark_sent(platform, item, remote_id)
    print(f"POSTED [{platform}] {item.get('id')} -> {remote_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
