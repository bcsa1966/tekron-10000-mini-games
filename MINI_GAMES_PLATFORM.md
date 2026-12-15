# Tekron Mini-Games Platform — agent handoff

Everything another Tekron agent needs to sell, deploy, and promote the
pay-to-play mini-games. Read this before touching the games.

## Status (audited + deployed-prep 2026-12-14)

| Asset | Where | Count |
|---|---|---|
| 10,000-game library (**deployed set**, audit-passed) | `WEBSITE\games\` (this repo), source `Documents\tekron-agent\workspace\games_10000\` | 10,000 games — **0 audit failures** (see §Audit) |
| 1,000-game library (backup) | `tekron-backups\games_1000_deployed_2026-12-14\` + source `games_1000\` | 1,000 games, superseded |
| Manifest (source of truth) | `MANIFEST.csv` in each library | `index,type,title,theme,param,path` |
| Storefront bundle item | `gaming\catalog.json` + `TEKRON_GAMING\storefront\catalog.json` | id `tekron-10000-games`, LIVE $39.99, https://payhip.com/b/41k03 |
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

## Repository: `bcsa1966/tekron-10000-mini-games` - LIVE (GitHub Pages) 2026-12-15

`git init` + commits done locally in `WEBSITE\` (branch `main`, local
identity `tekron-agent <agent@tekron.local>`). Codes/secrets excluded via
`.gitignore` + verified absent from the tree. Remote `origin`:
https://github.com/bcsa1966/tekron-10000-mini-games.git
**PUSH SUCCEEDED 2026-12-14:** `aa46525e..8a641122 main -> main`, exit 0,
upstream tracking set, `main...origin/main` synced. History: `aa46525e`
Initial commit (remote README init) -> `c9a6f9a8` Tekron site + 10,000
games -> `8a641122` docs. Tracked files: 10,126; secrets tracked: 0
(`git ls-files` secret scan NONE). No force-push used.
Note: the name originally given, `forbcsa1966/tekron-10000-mini-games.on`,
returns 404; the account here is `bcsa1966`. The repo was made **Public**
by the owner on 2026-12-15, Pages enabled via API (build_type=workflow,
Source=GitHub Actions), and the deploy run
https://github.com/bcsa1966/tekron-10000-mini-games/actions/runs/49452563327
completed **success** (Checkout/Configure Pages/Upload/Deploy all green).
Fleet verified green 2026-12-15 (run ids): daily-research 49453256764,
refill 49453595812, social (secret-less SKIP) 49453653873, pages-c1c93c8
49453536662. Fleet fix `c1c93c8f`: workflows add root-level `queue/` only
(there is no `site/` dir in this repo; old line failed the commit step),
and refill SITE default now points at this repo's Pages URL.
Live verification 2026-12-15: hub `/` 200, `gaming/catalog.json` 200
(16 items, `tekron-10000-games` bundle, $9.99 + placeholder URL still
flagged), `games/index.html` 200 (1,154,128 B, '10,000 Mini-Games'),
sample game `00001-quick-tap-i-gold/` 200 with paywall gate present.

### Exact owner steps remaining (in order)

1. ~~MAKE THE REPO PUBLIC~~ DONE 2026-12-15 (Settings -> General ->
   Danger Zone -> Change visibility -> Public).
2. ~~Enable Pages + deploy~~ DONE 2026-12-15: Pages enabled via API
   (build_type=workflow), workflow run 49452563327 success.
   LIVE URL: https://bcsa1966.github.io/tekron-10000-mini-games/
3. **Verify live (owner):** open the Pages URL -> `gaming\` catalog
   shows the 10,000 bundle, `games\` plays a game, paywall accepts a
   real issued code (agent verified HTTP 200s + paywall markup late
   2026-12-15; interactive play-through is yours to confirm).
4. ~~Payhip product~~ DONE 2026-12-15: agent created the product in the owner's signed-in Payhip session (no API exists for product creation). **LIVE: https://payhip.com/b/41k03** - 'Tekron 10,000 Mini-Games - Lifetime Bundle', $39.99, Visible, ZIP attached (payhip-tekron-10000-mini-games.zip, 29.8 MB, access codes EXCLUDED), full description set. Both catalog.json files now carry the real URL + $39.99 (placeholder fields removed). Owner may change price anytime in Payhip; after each sale, email the next unused code from access_codes.csv and mark it used + order_ref (see tekron-backups\PAYHIP_LISTING_TEK.txt). **AUTOMATIC DELIVERY (2026-12-15):** 'Generate unique license keys' is ON with pre-generated keys 'From a list' - 2,500 TK codes uploaded (extended pool, same seed 20261212; upload file tekron-backups\payhip-license-keys-upload.txt). Each buyer now automatically receives one unused code with their Payhip order - no manual emailing. The browser gate only checks the djb2 checksum (TK-XXXXXX-XXXX), so every uploaded code unlocks all games. Local CSV rows for the pool are marked status=uploaded-payhip. **Replenishment:** when the pool runs low, generate more with make_codes(n, seed=20261212) (K>250 continues the same sequence) and upload another list via Edit product -> Advanced options -> Generate unique license keys -> settings -> From a list. The ZIP README now tells buyers their code arrives on the Payhip receipt.
5. **Optional social:** add the META/X/LinkedIn/etc. secrets from
   `SOCIAL_SETUP.md` under Settings -> Secrets and variables -> Actions
   so the Social agent can post; until then it cleanly skips.


### Rollback (if ever needed)

The previous 1,000-game deploy is preserved at
`C:\Users\sprub\tekron-backups\games_1000_deployed_2026-12-14\`.
Swap `WEBSITE\games` back with it, revert the catalog item id to
`tekron-1000-games`, commit, push.
