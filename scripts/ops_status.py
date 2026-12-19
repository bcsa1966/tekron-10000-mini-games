#!/usr/bin/env python3
"""Build the daily operations status from verifiable repo artifacts.

No network, no secrets. Reads files written by the other cloud agents and
produces a single dashboard the owner can check once a day.
"""
from __future__ import annotations

import json
import pathlib
import re
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read(path: pathlib.Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def count(pattern: str, default: int = 0) -> int:
    try:
        return len(re.findall(pattern, read(ROOT / "deal-desk" / "opportunities.json")))
    except Exception:
        return default


def status() -> dict:
    heartbeat = {}
    try:
        heartbeat = json.loads(read(ROOT / "analytics" / "heartbeat.json") or "{}")
    except Exception:
        pass
    pipeline = {}
    try:
        pipeline = json.loads(read(ROOT / "deal-desk" / "pipeline.json") or "{}")
    except Exception:
        pass
    return {
        "generated_utc": NOW,
        "site": "https://bcsa1966.github.io/tekron-10000-mini-games/",
        "payhip": "https://payhip.com/reachhigherthanbefore",
        "cloud_status": {
            "deploy_pages": (ROOT / ".github/workflows/deploy-pages.yml").exists(),
            "daily_research": (ROOT / ".github/workflows/daily-research.yml").exists(),
            "refill_queues": (ROOT / ".github/workflows/refill-queues.yml").exists(),
            "social_distribution": (ROOT / ".github/workflows/social.yml").exists(),
            "nexus_deal_desk": (ROOT / ".github/workflows/nexus-deal-desk.yml").exists(),
            "anasha_global": (ROOT / ".github/workflows/anasha-global.yml").exists(),
            "tekron_engineering": (ROOT / ".github/workflows/tekron-engineering.yml").exists(),
        },
        "research": {
            "last_run_utc": heartbeat.get("last_run_utc", "unknown"),
            "headline_count": heartbeat.get("headline_count", 0),
            "payhip_status": heartbeat.get("payhip", {}).get("status", "unknown"),
        },
        "deal_desk": {
            "opportunities": count(r'"id"\s*:'),
            "pipeline_deals": len(pipeline.get("deals", [])),
            "daily_report_exists": (ROOT / "deal-desk/daily-report.md").exists(),
        },
        "artifacts": [
            "deal-desk/daily-report.md",
            "deal-desk/opportunities.json",
            "deal-desk/outreach-drafts.md",
            "deal-desk/products/engineering-packets.md",
            "deal-desk/products/cad-deliverables-checklist.md",
            "anasha/GLOBAL_STATUS.md",
            "anasha/global-launch.md",
            "anasha/product-catalog-verified.json",
            "logs/daily-latest.md",
        ],
    }


def write_report(data: dict) -> None:
    lines = [
        "# Tekron Operations Status (verifiable)",
        "",
        f"Generated: {data['generated_utc']}",
        "",
        "## Cloud agents",
        "",
        "| Agent | File present |",
        "|---|---|",
    ]
    for name, ok in data["cloud_status"].items():
        lines.append(f"| {name} | {'yes' if ok else 'no'} |")
    lines += [
        "",
        "## Latest research",
        "",
        f"- Last run: {data['research']['last_run_utc']}",
        f"- Headlines recorded: {data['research']['headline_count']}",
        f"- Payhip automated check: {data['research']['payhip_status']} (403 from bot protection does not mean the store is down; public store is linked below)",
        "",
        "## Deal desk",
        "",
        f"- Discovered opportunities: {data['deal_desk']['opportunities']}",
        f"- Pipeline records: {data['deal_desk']['pipeline_deals']}",
        f"- Daily report: {'present' if data['deal_desk']['daily_report_exists'] else 'not generated yet'}",
        "- Rule: discovered lead != verified buyer != matched deal != closed transaction. Only verified records count.",
        "",
        "## Artifacts",
        "",
    ]
    for art in data["artifacts"]:
        mark = "present" if (ROOT / art).exists() else "pending"
        lines.append(f"- `{art}` — {mark}")
    lines += [
        "",
        "## Live links",
        "",
        f"- Hub: {data['site']}",
        f"- Payhip: {data['payhip']}",
        "- Deal Desk: https://bcsa1966.github.io/tekron-10000-mini-games/deal-desk/",
        "- Pipeline: https://bcsa1966.github.io/tekron-10000-mini-games/deal-desk/pipeline.html",
        "- Command Center: https://bcsa1966.github.io/tekron-10000-mini-games/ops/",
        "",
        "## Revenue rule",
        "",
        "No sale, commission, NDA signature, CAD package, or closed deal is reported unless a verifiable artifact exists in this repository or an authenticated account dashboard confirms it.",
        "",
    ]
    out = ROOT / "reports" / "OPS_STATUS.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def write_html(data: dict) -> None:
    checks = "".join(
        f"<li><b>{k}</b>: {'<span class=ok>READY</span>' if v else '<span class=warn>PENDING</span>'}</li>"
        for k, v in data["cloud_status"].items()
    )
    artifacts = "".join(
        f"<li><code>{a}</code> — {'<span class=ok>present</span>' if (ROOT/a).exists() else '<span class=warn>pending</span>'}</li>"
        for a in data["artifacts"]
    )
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tekron Command Center</title><style>
:root{{--bg:#07080c;--panel:#121620;--line:#232a3a;--text:#e8ecf5;--muted:#8b96ad;--gold:#f5b301;--cyan:#38bdf8;--ok:#22c55e;--warn:#f59e0b}}
*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(900px 500px at 15% -10%,rgba(245,179,1,.08),transparent 60%),var(--bg);color:var(--text);font-family:"Segoe UI",Inter,system-ui,sans-serif}}
.wrap{{width:min(1100px,92vw);margin:0 auto;padding:44px 0}}h1{{margin:0 0 8px}}.muted{{color:var(--muted)}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin:24px 0}}
.card{{background:linear-gradient(180deg,var(--panel),#0d1017);border:1px solid var(--line);border-radius:14px;padding:20px}}.tag{{font-size:11px;color:var(--gold);letter-spacing:2px;font-weight:800}}
.ok{{color:var(--ok)}}.warn{{color:var(--warn)}}ul{{padding-left:20px;line-height:1.8}}a{{color:var(--cyan)}}.btn{{display:inline-block;background:var(--gold);color:#111;font-weight:800;padding:11px 16px;border-radius:9px;text-decoration:none;margin:6px 8px 0 0}}
footer{{border-top:1px solid var(--line);margin-top:32px;padding-top:18px;color:var(--muted);font-size:13px}}
</style></head><body><main class="wrap">
<p class="tag">TEKRON COMMAND CENTER</p><h1>One daily check.<span class="muted"> Cloud agents work with the PC off.</span></h1>
<p class="muted">Generated {data['generated_utc']}. This page reports only verifiable artifacts.</p>
<p><a class="btn" href="../deal-desk/">Deal Desk</a><a class="btn" href="../deal-desk/pipeline.html">Pipeline</a><a class="btn" href="../anasha/">Anasha</a><a class="btn" href="https://payhip.com/reachhigherthanbefore">Payhip Store</a></p>
<div class="grid">
<div class="card"><h3>24/7 Cloud Fleet</h3><ul>{checks}</ul></div>
<div class="card"><h3>Latest Numbers</h3><ul>
<li>Discovered opportunities: <b>{data['deal_desk']['opportunities']}</b></li>
<li>Pipeline records: <b>{data['deal_desk']['pipeline_deals']}</b></li>
<li>Research headlines: <b>{data['research']['headline_count']}</b></li>
<li>Last research run: <b>{data['research']['last_run_utc']}</b></li>
</ul></div>
<div class="card"><h3>Revenue Rule</h3><p class="muted">No sale, commission, NDA signature, CAD package, or closed deal is counted unless verified by an artifact or authenticated dashboard.</p></div>
<div class="card"><h3>Artifacts</h3><ul>{artifacts}</ul></div>
</div>
<footer>Tekron Robotics LLC / Tekron Nexus. <a href="../">Back to hub</a>.</footer>
</main></body></html>"""
    out = ROOT / "ops" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def main() -> None:
    data = status()
    write_report(data)
    write_html(data)
    print(f"OPS_STATUS generated: {NOW}")


if __name__ == "__main__":
    main()
