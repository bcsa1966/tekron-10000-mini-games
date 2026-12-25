#!/usr/bin/env python3
"""Point every game's 'Buy access' link at the $39.99 lifetime bundle product."""
from pathlib import Path
import sys

OLD = "https://payhip.com/reachhigherthanbefore"
NEW = "https://payhip.com/b/41k03"
root = Path(__file__).resolve().parent.parent / "games"
changed = 0
checked = 0
for html in sorted(root.glob("*/index.html")):
    checked += 1
    text = html.read_text(encoding="utf-8")
    if OLD in text:
        html.write_text(text.replace(OLD, NEW), encoding="utf-8")
        changed += 1
print(f"checked={checked} changed={changed}")
if checked < 10000:
    sys.exit(f"expected 10000 games, found {checked}")
