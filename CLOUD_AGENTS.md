# CLOUD_AGENTS.md - the 24/7 fleet (runs with your laptop OFF)

These are **real, deployable cloud jobs**. They run on GitHub's servers. You
push once; after that they run on a schedule with your PC off. No local
machine needed.

## The fleet

| Agent | File | Schedule | What it does | Needs |
|-------|------|----------|--------------|-------|
| **Deploy Agent** | `.github/workflows/deploy-pages.yml` | On every push | Publishes the whole site (hub + Gaming + Anasha + tools) to GitHub Pages | Nothing |
| **Research Agent** | `.github/workflows/daily-research.yml` | Daily 13:00 UTC | Pulls gaming news, checks the Payhip store, writes `logs/` + `analytics/heartbeat.json`, commits | Nothing |
| **Refill Agent** | `.github/workflows/refill-queues.yml` | Daily 11:00 UTC | Regenerates every social queue from the catalog and renders branded images. Queues never run dry. | Nothing (installs Pillow) |
| **Social Agent** | `.github/workflows/social.yml` | See schedule below | Posts the next queued item to Facebook, Instagram, Pinterest, X, LinkedIn, YouTube | Per-platform secrets (optional) |
| **Nexus Deal Desk Agent** | `.github/workflows/nexus-deal-desk.yml` | Every 6 hours | Discovers worldwide buyer/seller opportunities, writes reports and outreach drafts | None (public sources) |
| **Engineering Agent** | `.github/workflows/tekron-engineering.yml` | Twice weekly | Refreshes NDA-first engineering packets and CAD deliverables checklists | None |
| **Anasha Global Agent** | `.github/workflows/anasha-global.yml` | Daily | Refreshes verified catalog and cross-platform launch/status files | None |
| **Command Center** | `.github/workflows/ops-status.yml` | Every 6 hours | Builds one verifiable daily status dashboard | None |

### Social schedule (UTC)

| Platform | When | Secret(s) |
|----------|------|-----------|
| LinkedIn | 12:30, Mon-Fri | `LINKEDIN_ACCESS_TOKEN`, `LINKEDIN_AUTHOR_URN` |
| X | 13:30, 17:30, 21:30 | `X_ACCESS_TOKEN` |
| Facebook Page | 14:00, 18:00, 22:00 | `META_PAGE_ID`, `META_PAGE_ACCESS_TOKEN` |
| Instagram | 15:30 | `IG_USER_ID` + `META_PAGE_ACCESS_TOKEN` |
| Pinterest | 16:30 | `PINTEREST_ACCESS_TOKEN`, `PINTEREST_BOARD_ID` |
| YouTube | 17:00 | `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` |
| TikTok | manual only | needs an audited app (see `SOCIAL_SETUP.md`) |

Every job exits cleanly with `SKIP` when its secrets are missing, so nothing
fails while you're still setting accounts up. Add a platform's secrets and it
starts posting on the next scheduled run - no code change.

## One-time setup (free)

See **`SOCIAL_SETUP.md`** for the exact per-platform steps and token scopes.

The only steps a machine cannot do for you:
1. Approve the first GitHub login (device code).
2. Create/confirm the social accounts and grant each app permission once.
3. Anything that requires your ID, tax, bank, or a marketplace listing.

## What each agent can and cannot do

- **Can:** publish your site, pull public data, render images/video, write
  logs, and post to accounts you explicitly authorize.
- **Cannot:** create accounts for you, accept payments, enter your tax/bank/ID,
  or bypass platform approvals. Those are the only steps that still need you.

## Adding more agents

Copy a workflow file and point it at a new script in `scripts/`. Good next
agents: price monitor, uptime checker, affiliate-link auditor, newsletter
digest. The queue pattern (`queue/<platform>-queue.json` + refill script) makes
new channels cheap to add.
