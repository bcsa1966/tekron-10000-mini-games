# Anasha Breenas Global Launch Plan (Verified / Staged)

Generated (UTC): 2026-12-19T21:30:48+00:00

## Verified source of truth
- Shopify store: https://5dhudk-xg.myshopify.com/
- Product/price verification source: `ANASHA_CAMPAIGN.md` (Shopify product JSON checked 2026-12-15 per that doc).
- Rule: advertise only verified handles/prices/URLs. Do not claim sales, live inventory beyond verified JSON checks, or platform publication unless verified.

## Verified products (use exact links)

| Product | Price | Verified URL | Collection |
|---|---:|---|---|
| High-Top Sneakers - Men | $169.99 | https://5dhudk-xg.myshopify.com/products/anasha-breenas-high-top-sneakers-men | Anasha Breenas |
| High-Top Sneakers - Women | $169.99 | https://5dhudk-xg.myshopify.com/products/anasha-breenas-high-top-sneakers-women | Anasha Breenas |
| Leather Sneakers - Men | $149.99 | https://5dhudk-xg.myshopify.com/products/anasha-breenas-leather-sneakers-men | Anasha Breenas |
| Leather Sneakers - Women | $149.99 | https://5dhudk-xg.myshopify.com/products/anasha-breenas-leather-sneakers-women | Anasha Breenas |
| Low-Top Sneakers - Men | $149.99 | https://5dhudk-xg.myshopify.com/products/anasha-breenas-low-top-sneakers-men | Anasha Breenas |
| Low-Top Sneakers - Women | $149.99 | https://5dhudk-xg.myshopify.com/products/anasha-breenas-low-top-sneakers-women | Anasha Breenas |
| 13Teens Custom Tongue High-Top | $89.00 | https://5dhudk-xg.myshopify.com/products/13teens-custom-tongue-high-top | 13Teens |
| 13Teens High-Top Canvas | $79.00 | https://5dhudk-xg.myshopify.com/products/13teens-high-top-canvas | 13Teens |
| 13Teens Low-Top Canvas | $69.00 | https://5dhudk-xg.myshopify.com/products/13teens-low-top-canvas | 13Teens |
| 13Teens Slide | $49.00 | https://5dhudk-xg.myshopify.com/products/13teens-slide | 13Teens |

## Platform-by-platform plan

| Platform | Status | Exact next action | Notes |
|---|---|---|---|
| Shopify (storefront) | live (verified in repo docs) | Owner: confirm product availability/photos/pricing in Shopify Admin before any new promo push; keep product pages as source of truth. | Store URL and product handles verified in ANASHA_CAMPAIGN.md. Do not advertise prices/names not present in Shopify product JSON. |
| Payhip | staged / needs owner setup | Owner: create/confirm Payhip listings for digital items only if applicable; paste live listing URLs into repo docs. Do not list physical sneakers as auto-delivered digital goods. | No Payhip listing URL is verified in repo docs. No API automation configured. |
| Ko-fi | staged / needs owner setup | Owner: create/confirm Ko-fi shop items or support page; paste verified public URL into repo docs. | No Ko-fi URL verified in repo docs. No API automation configured. |
| Printify | needs owner OAuth/approval/setup | Owner: confirm Printify is the fulfillment source for relevant products, verify product/variant mapping, and keep Shopify listings in sync. | No Printify credentials or live publication state verified in repo. Treat as ops dependency, not a public sales channel. |
| Facebook Page | staged / needs owner OAuth | Owner: add META_PAGE_ID and META_PAGE_ACCESS_TOKEN secrets (per SOCIAL_SETUP.md); then run social workflow manually to verify. | Posting only possible with valid secrets. Missing secrets = SKIP. No public API for automated Marketplace listings. |
| Instagram (Business/Creator) | staged / needs owner OAuth | Owner: link IG Business/Creator to Facebook Page and add IG_USER_ID + META_PAGE_ACCESS_TOKEN secrets. | Requires public image URLs and approved permissions. Missing secrets = SKIP. |
| YouTube | staged / needs owner OAuth | Owner: add YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN secrets; verify a test Short upload via workflow dispatch. | Video/content must match verified product facts. Missing secrets = SKIP. |
| TikTok | manual only / needs owner approval | Owner: upload prepared captions/videos manually until an audited TikTok Content Posting API app is approved. | No public posting API without audited app; repo workflow should SKIP. |
| Pinterest | staged / needs owner OAuth | Owner: add PINTEREST_ACCESS_TOKEN and PINTEREST_BOARD_ID secrets; confirm board and destination links. | Use exact product URLs as destinations. Missing secrets = SKIP. |
| LinkedIn | staged / needs owner OAuth | Owner: add LINKEDIN_ACCESS_TOKEN and LINKEDIN_AUTHOR_URN secrets; verify a test post. | Use factual product copy only. Missing secrets = SKIP. |
| Google Business Profile / Shopping | needs owner setup/approval | Owner: claim/verify Google Business Profile and set up Merchant Center/Shopping only with verified product data, shipping/returns, and policies. | No Google Merchant/Business credentials or feed verified in repo. Do not claim listings are live. |

## Global publishing rules
- Use one product per post where possible; link directly to the exact product URL.
- Keep copy factual: product name, verified price, made-to-order only when stated in verified source, and exact link.
- No fake discounts, no fake reviews, no fake scarcity, no unverified shipping/return claims.
- Missing platform credentials/approval means SKIP, not failure.
- Before paid ads or major pushes, re-verify live price/availability from Shopify product JSON.
