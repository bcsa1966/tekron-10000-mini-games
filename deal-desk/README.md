# Tekron Nexus Deal Desk (Brokerage)

This folder is the Tekron Nexus global buyer/seller brokerage desk. It is a **lead-discovery and tracking workspace**, not a claim of closed deals.

## What this is

- **Brokerage model:** match buyers and sellers / counterparties across categories (equipment, wholesale/bulk, commercial real estate, businesses for sale, manufacturers/distributors, contracts, import/export, services/partnerships/licensing).
- **Fee rule:** **written fee agreement before any introduction**.
- **Verification rule:** log **verified progress only**. Public listings are treated as *discovered, unverified leads* until identity, authority, and the underlying opportunity are confirmed.
- **No fabrication:** no fake contacts, emails, phone numbers, prices, or deal claims.

## How it runs with the PC off

The GitHub Actions workflow `.github/workflows/nexus-deal-desk.yml` runs on a schedule (every 6 hours) and on manual dispatch. It:

1. Checks out the repo in GitHub's cloud runner.
2. Runs `python scripts/nexus_deal_desk.py` (Python 3 stdlib only, no API keys).
3. Commits updated `deal-desk/` outputs back to `main` when there are changes.

This means the scan continues even when the local laptop is off.

## Files produced

- `opportunities.json` — normalized discovered leads (deduped, capped).
- `daily-report.md` — counts by category, top opportunities, and verification note.
- `outreach-drafts.md` — short, factual, non-spammy intro templates for top leads (no fabricated contact details).

## 24-48-72h operating rules

- **24h:** Review new leads, discard obvious mismatches, flag candidates for verification.
- **48h:** Respond to real inbound inquiries within 2 business days. Keep outreach factual and specific to the public lead.
- **72h:** Follow up once on qualified leads, then move on. No harassment, no spam.
- **Always:** written fee agreement before introduction; verify identity/authority/asset; record verified progress only.

## Notes

- Discovery uses public RSS/web search feeds (e.g., Google News/Bing News RSS). Feeds can be noisy or temporarily unavailable; the script exits cleanly and never fails the whole workflow for a single feed error.
- Outputs are for human review and qualification. They are **not** verified deals or offers.
