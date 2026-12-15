#!/usr/bin/env python3
"""Turn the next queued YouTube image into a vertical MP4 with ffmpeg.

Runs in GitHub Actions (ffmpeg is preinstalled on ubuntu-latest). Locally it
skips if ffmpeg is missing. The resulting file is uploaded by social_post.py.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
_QUEUE_ROOT = ROOT / ("site" if (ROOT / "site").exists() else "")
QUEUE_DIR = pathlib.Path(os.getenv("QUEUE_DIR", str(_QUEUE_ROOT / "queue")))
QUEUE = QUEUE_DIR / "youtube-queue.json"
OUT_DIR = QUEUE_DIR / "videos"


def main() -> int:
    if not QUEUE.exists():
        print("SKIP: no youtube queue")
        return 0
    data = json.loads(QUEUE.read_text(encoding="utf-8"))
    item = next((p for p in data.get("posts", []) if not p.get("sent")), None)
    if not item:
        print("SKIP: youtube queue empty")
        return 0

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("SKIP: ffmpeg not installed")
        return 0

    image = QUEUE_DIR / item.get("image_file", "")
    if not item.get("image_file") or not image.exists():
        print(f"SKIP: image missing for {item.get('id')}")
        return 0

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{item['id']}.mp4"
    vf = (
        "scale=1080:1920:force_original_aspect_ratio=decrease,"
        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x0c0e14,"
        "format=yuv420p"
    )
    cmd = [
        ffmpeg, "-y", "-loop", "1", "-i", str(image), "-t", "15",
        "-vf", vf, "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "23", "-movflags", "+faststart", str(out),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    item["video_file"] = str(out.relative_to(QUEUE_DIR)).replace("\\", "/")
    QUEUE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"VIDEO {item['video_file']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
