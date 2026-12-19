# ANASHA GLOBAL STATUS

Generated (UTC): 2026-12-19T21:30:48+00:00

## Verified live (from repo docs)
- Shopify store: https://5dhudk-xg.myshopify.com/ (verified in `ANASHA_CAMPAIGN.md`).
- Verified product records generated: 10 (6 Anasha + 4 13Teens) with exact URLs/prices from `ANASHA_CAMPAIGN.md`.
- Existing social/research/refill workflows are present in repo (`.github/workflows/social.yml`, `daily-research.yml`, `refill-queues.yml`).

## Staged / prepared by this automation
- `anasha/global-launch.md` — platform plan with exact next actions and honest statuses.
- `anasha/product-catalog-verified.json` — verified product catalog (names/prices/URLs/source note).
- `anasha/queue-boost.json` — factual cross-platform post copy for every verified product.
- `.github/workflows/anasha-global.yml` — daily + manual workflow to regenerate these files and commit only when changed.

## Needs owner credentials / approval / manual action
- Shopify (storefront): Owner: confirm product availability/photos/pricing in Shopify Admin before any new promo push; keep product pages as source of truth.
- Payhip: Owner: create/confirm Payhip listings for digital items only if applicable; paste live listing URLs into repo docs. Do not list physical sneakers as auto-delivered digital goods.
- Ko-fi: Owner: create/confirm Ko-fi shop items or support page; paste verified public URL into repo docs.
- Printify: Owner: confirm Printify is the fulfillment source for relevant products, verify product/variant mapping, and keep Shopify listings in sync.
- Facebook Page: Owner: add META_PAGE_ID and META_PAGE_ACCESS_TOKEN secrets (per SOCIAL_SETUP.md); then run social workflow manually to verify.
- Instagram (Business/Creator): Owner: link IG Business/Creator to Facebook Page and add IG_USER_ID + META_PAGE_ACCESS_TOKEN secrets.
- YouTube: Owner: add YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN secrets; verify a test Short upload via workflow dispatch.
- TikTok: Owner: upload prepared captions/videos manually until an audited TikTok Content Posting API app is approved.
- Pinterest: Owner: add PINTEREST_ACCESS_TOKEN and PINTEREST_BOARD_ID secrets; confirm board and destination links.
- LinkedIn: Owner: add LINKEDIN_ACCESS_TOKEN and LINKEDIN_AUTHOR_URN secrets; verify a test post.
- Google Business Profile / Shopping: Owner: claim/verify Google Business Profile and set up Merchant Center/Shopping only with verified product data, shipping/returns, and policies.

## Safety / truth rules
- No sales claims. No unverified inventory claims. No platform publication claims unless verified.
- Posting requires repo secrets per `SOCIAL_SETUP.md`; missing secrets must result in SKIP in posting workflows.
- TikTok: no public posting API without audited app; manual upload only.
