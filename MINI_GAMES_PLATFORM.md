# Tekron Mini-Games Platform — agent handoff

Everything another Tekron agent needs to sell, deploy, and promote the
pay-to-play mini-games. Read this before touching the games.

## Status (audited + deployed-prep 2026-12-14)

| Asset | Where | Count |
|---|---|---|
| 10,000-game library (**deployed set**, audit-passed) | `WEBSITE\games\` (this repo), source `Documents\tekron-agent\workspace\games_10000\` | 10,000 games — **0 audit failures** (see §Audit) |
| 1,000-game library (backup) | `tekron-backups\games_1000_deployed_2026-12-14\` + source `games_1000\` | 1,000 games, superseded |
| Manifest (source of truth) | `MANIFEST.csv` in each library | `index,type,title,theme,param,path` |
| Storefront bundle item | `gaming\catalog.json` + `TEKRON_GAMING\storefront\catalog.json` | id `tekron-10000-games`, **$9.99 PLACEHOLDER — owner review** |
| Access keys (250) | `games_1000\access_codes.csv` / `games_10000\access_codes.csv` | **NEVER publish or commit; absent from `WEBSITE\`** |

## Audit (run 2026-12-14 — all passed, 0 failures)

- **All 10,000 games** (`games_10000\`): each `index.html` exists, paywall gate
  present, title matches manifest, no unresolved `@@` placeholders, inline JS
  parses clean (Python `esprima`). 8 genres × 1,250; 10 themes × 1,000.
- **Runtime spot-check (80 samples = 8 genres × 10 themes)** in headless Edge:
  paywall renders, genre DOM builds, zero console errors.
- **All 250 access codes** pass the in-browser checksum validation (0 bad).
- Catalog page `games\index.html`: 10,000 links, 0 broken.
- Secret scan of `WEBSITE\`: no `access_codes.csv`, `.pem`, `.key`, or `.env` files.
- Re-run anytime: `python _audit_games.py` + `python _spotcheck.py` (repo root).

## Deployment workflow check

`WEBSITE\.github\workflows\deploy-pages.yml` uploads the **repo root**
(`path: "."`) on every push to `main` → publishes the whole site: hub,
`gaming\`, `anasha\`, `tools\`, `queue\`, and `games\` (the 10,000 games).
Requires: Settings → Pages → Source = **GitHub Actions**. No secrets needed.

## The games

- 8 genres × 125 games each: `reaction`, `memory`, `mathquiz`, `snake`,
  `whack`, `simon`, `tictac`, `breakout`.
- The 1,000 set uses themes 0–4 (Gold, Ice, Violet, Mint, Rose); the 10,000
  set uses all 10 themes (…Amber, Teal, Ember, Indigo, Lime) × 25 difficulty
  variants × 5 names. Each game is one self-contained `index.html` — no
  build step, no dependencies, works offline.
- Each game folder: `{index}-{slug-title}/index.html`, e.g.
  `0001-quick-tap-i-gold/index.html`. Root `index.html` in each library is the
  playable catalog page linking all games.

## Pay-to-play gate (how a sale becomes access)

- Format: `TK-XXXXXX-XXXX` (6-char body + 4-char checksum).
- Checksum (djb2 variant): `h=5381; h=(h*33+ord(ch))&0xFFFFFFFF`, base-36,
  last 4 chars. The same algorithm is in the browser gate JS and in
  `games_1000_build.py: code_for()` — keep them identical.
- Any valid code unlocks **all** games in the library on that device
  (`localStorage` key `tekron_unlock_v1`) — this is a bundle product.
- `access_codes.csv` columns: `code,status,order_ref`. After a sale: set
  `status=used`, paste the Payhip order number into `order_ref`.
- `make_codes(250)` (seed 20261212) in `games_1000_build.py` regenerates the
  identical 250 codes. Both libraries share the same code pool.

## Agent integration points

- **Deploy agent:** `games\` is now inside this repo; `deploy-pages.yml`
  publishes the repo root (`path: .`). Push → live at `…/games/`.
  The live set is the 1,000; swap in `games_10000` only after updating the
  bundle item title/price (one commit, one line in `catalog.json`).
- **Storefront agent:** bundle item `tekron-1000-games` in `catalog.json`
  (`type: digital`) — cart/checkout already work; set its `url` to the
  Payhip product URL once the product exists (today it points at the store
  root `https://payhip.com/reachhigherthanbefore`).
- **Social agent:** promote the bundle (`../games/index.html` play page or
  the Payhip product). Queue copy lives in `queue\*-queue.json`; refill via
  `scripts/refill_queues.py`.
- **Research agent:** `scripts/daily_research.py` runs daily 13:00 UTC —
  unchanged; it does not need game data.
- **Rebuild:** `python Documents\tekron-agent\workspace\games_1000_build.py`
  (1,000) or `games_10000_build.py` (10,000, imports the 1,000 builder).

## Rules for every agent

1. Never commit/publish `access_codes.csv` — the deploy copy excludes it.
2. Never edit a generated `index.html` by hand; edit the builder, rebuild.
3. Keep both `catalog.json` copies in sync (WEBSITE + TEKRON_GAMING).
4. No fabricated sales/revenue — log real orders in `analytics/revenue-log.csv`.

## Repository: `bcsa1966/tekron-10000-mini-games` — prepared 2026-12-14

`git init` + first commit done locally in `WEBSITE\` (branch `main`, local
identity `tekron-agent <agent@tekron.local>`). Codes/secrets excluded via
`.gitignore` + verified absent from the tree. Remote `origin` added pointing
at the URL above (2026-12-14), but **NOT pushed yet** — the GitHub repo does
not exist yet (404) and push requires owner browser sign-in (Git Credential
Manager timed out waiting; no `gh` CLI / stored credential on this PC).
Note: the name you originally gave —
`forbcsa1966/tekron-10000-mini-games.on` — returns 404; the account here is
`bcsa1966`, and the repo exists only after your step 1 below.

### Exact owner steps remaining (in order)

1. **Create the repo:** github.com → New repository → owner `bcsa1966`,
   name `tekron-10000-mini-games`, **Public**, do NOT add a README/.gitignore
   (keep the first push fast and conflict-free).
2. **Push (PowerShell, one line):**
   `cd C:\Users\sprub\WEBSITE; git remote add origin https://github.com/bcsa1966/tekron-10000-mini-games.git; git push -u origin main`
3. **Enable Pages:** repo Settings → Pages → Source = **GitHub Actions**
   (the automated `deploy-pages.yml` handles the rest; ~1–2 min/provisioned).
4. **Payhip product:** create the bundle product; paste its URL into both
   `catalog.json` files (`url` field of `tekron-10000-games`) and set the
   real price (delete the `price_status` / `product_url_status` placeholder
   fields), then commit + push.
5. **Optional social:** add the META/X/LinkedIn/etc. secrets from
   `SOCIAL_SETUP.md` under Settings → Secrets and variables → Actions so the
   Social agent can post; until then it cleanly skips (no failures).
6. **Verify live:** open the Pages URL → `gaming\` catalog shows the 10,000
   bundle, `games\` plays, paywall accepts a real issued code.

### Rollback (if ever needed)

The previous 1,000-game deploy is preserved at
`C:\Users\sprub\tekron-backups\games_1000_deployed_2026-12-14\`.
Swap `WEBSITE\games` back with it, revert the catalog item id to
`tekron-1000-games`, commit, push.
