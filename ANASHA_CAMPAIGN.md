# ANASHA BREENAS — Marketing & Sales Agent Campaign

Live store: https://5dhudk-xg.myshopify.com/ ("anasha  breenas")
Rule: advertise ONLY live handles/prices verified from Shopify product JSON.
Spec documents (`ANASHA_BREENAS_*.md` with $180/$240/$310 etc.) are aspirational
and do NOT match the live store — never advertise spec prices or names.

## Verified live sneakers (checked 2026-12-15 via `/products/{handle}` + `.js`)

| Handle | Live title | Price | First variant available | Photo |
|---|---|---|---|---|
| anasha-breenas-high-top-sneakers-men | High-Top Sneakers — Men | $169.99 | yes | `queue/images/anasha-anasha-breenas-high-top-sneakers-men.png` (real Shopify photo) |
| anasha-breenas-high-top-sneakers-women | High-Top Sneakers — Women | $169.99 | yes | `queue/images/anasha-anasha-breenas-high-top-sneakers-women.png` (real Shopify photo) |
| anasha-breenas-leather-sneakers-men | Leather Sneakers — Men | $149.99 | yes | `queue/images/anasha-anasha-breenas-leather-sneakers-men.png` (real Shopify photo) |
| anasha-breenas-leather-sneakers-women | Leather Sneakers — Women | $149.99 | yes | `queue/images/anasha-anasha-breenas-leather-sneakers-women.png` (real Shopify photo) |
| anasha-breenas-low-top-sneakers-men | Low-Top Sneakers — Men | $149.99 | yes | `queue/images/anasha-anasha-breenas-low-top-sneakers-men.png` (real Shopify photo) |
| anasha-breenas-low-top-sneakers-women | Low-Top Sneakers — Women | $149.99 | yes | `queue/images/anasha-anasha-breenas-low-top-sneakers-women.png` (real Shopify photo) |
| 13teens-custom-tongue-high-top | 13Teens Custom Tongue High-Top | $89.00 | yes | branded poster (store has NO photo for this product) |
| 13teens-high-top-canvas | 13Teens High-Top Canvas | $79.00 | yes | branded poster (store has NO photo for this product) |
| 13teens-low-top-canvas | 13Teens Low-Top Canvas | $69.00 | yes | branded poster (store has NO photo for this product) |
| 13teens-slide | 13Teens Slide | $49.00 | yes | branded poster (store has NO photo for this product) |

All six Anasha sneakers: single price across all variants (price == price_max),
every sampled variant `available=true`, made-to-order per product descriptions.
13Teens products: `images=[]`, `featured_image=null` in Shopify — the store
itself has no photos; posters are honest branded cards, not fake product shots.

## AI agent fleet (repo workflows — already live, PC-off capable)

| Agent | Workflow | Role for Anasha |
|---|---|---|
| Marketing research agent | `daily-research.yml` (cron 13:00 UTC) | Finds trending sneaker/street-style topics + search terms; outputs feed the queues |
| Content refill agent | `refill-queues.yml` (cron 11:00 UTC) | Renders queue poster images (Pillow) so campaigns never run dry |
| Social publishing agent | `social.yml` (per-platform schedules + manual dispatch) | Posts front-of-queue entries per platform; clean SKIP (exit 0) when a platform secret is missing |
| Sales agent | Shopify store + queue funnels | Each post links DIRECTLY to the exact product page (separate poster per product, click → buy). Tekron digital side: Payhip auto-delivers license codes (2,500 pre-generated pool) |

Durable 24/7 posting needs owner OAuth secrets in GitHub → Settings → Secrets →
Actions (see `SOCIAL_SETUP.md`). Owner pastes tokens himself; never in chat.
TikTok has no public posting API without an audited app — manual upload only.

## Separate posters (owner request)

Every sneaker gets its OWN 1080x1920 poster (`queue/images/anasha-{handle}.png`):
obsidian black + gold frame, product photo dominant (where the store has one),
product name, verified price pill, "SHOP NOW" + exact product URL.
Posters are committed so GitHub Pages serves them publicly
(`https://bcsa1966.github.io/tekron-10000-mini-games/queue/images/...`) —
that public URL is what makes each Pin/post clickable to the product.

## Commercials

15s vertical MP4s (1080x1920, slow zoom on the poster) in `queue/videos/`:
- `anasha-anasha-breenas-high-top-sneakers-men-commercial-en.mp4`
- `anasha-anasha-breenas-leather-sneakers-men-commercial-en.mp4`
- `anasha-es-high-top-men.mp4` — Spanish text-overlay version (captions, no fake voiceover)

Multilingual = localized text-overlay end-cards rendered the same way
(EN/ES/FR/PT/DE...): swap the caption band text, re-render poster + MP4.
No claims beyond what the live product pages say.

## Queues seeded (front of each platform queue, after Tekron sent entries)

- Pinterest: 6 Anasha sneaker Pins (one per Anasha product, destination = exact product URL)
- YouTube: 2 Anasha Shorts queued with commercial MP4s
- Facebook / LinkedIn / Instagram / X / TikTok: 2 hero Anasha entries each

## Email list — honest plan (no bought lists, no spam)

"Millions of emails" can't be bought or scraped compliantly. The compliant path:
1. Shopify newsletter signup on the store (owner enables in Shopify Admin → Content → Blog/newsletter or Forms app).
2. Social posts drive traffic → product pages → signup.
3. The WEBSITE storefront hub gets a signup box once the owner picks a free ESP
   (Shopify Forms / Mailchimp free tier) and pastes the form action — owner-only step.
List size then grows with real traffic. Never purchased lists, never scraped addresses.

## Professionalization checklist applied here

- Separate poster per product (clickable item, its own link)
- Verified price on every poster/post (live JSON, 2026-12-15)
- Consistent obsidian + gold branding, clean large type
- Exact product URLs (HEAD-checked), no spec-doc prices
- Made-to-order stated (matches live descriptions)
