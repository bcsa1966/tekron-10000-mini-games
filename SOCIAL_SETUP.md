# SOCIAL_SETUP.md - turn on each channel once, then it runs itself

Everything below is a **one-time** authorization. After that, the
`.github/workflows/social.yml` agents post from the queues on schedule, with
your laptop off. Queues are refilled daily by `refill-queues.yml`, so they never
run dry.

Add secrets at: **GitHub repo -> Settings -> Secrets and variables -> Actions ->
New repository secret**.

If a secret is missing, that platform simply prints `SKIP` and does nothing. It
will not break the other channels.

---

## Facebook Page (supported API route)

1. Create/confirm a Facebook **Page** (not a personal profile).
2. Go to <https://developers.facebook.com/tools/explorer/>.
3. Select your app, choose **Get Page Access Token**, and grant:
   - `pages_manage_posts`
   - `pages_read_engagement`
4. Exchange for a long-lived Page token (60 days) via
   `GET /oauth/access_token?grant_type=fb_exchange_token&client_id=...&client_secret=...&fb_exchange_token=...`.
5. Add secrets:
   - `META_PAGE_ID` = your Page ID
   - `META_PAGE_ACCESS_TOKEN` = the Page token

**Marketplace:** Meta has no public API for automated Marketplace listings, and
automating them violates their terms. The agent posts to your Page feed, which
is allowed. Marketplace listings stay manual.

---

## Instagram (Business/Creator account linked to the Page)

1. Convert the Instagram account to **Business or Creator**.
2. Link it to the Facebook Page above.
3. Get the Instagram Business Account ID:
   `GET /{page-id}?fields=instagram_business_account&access_token=...`
4. Add secret `IG_USER_ID` = that ID. It uses the same `META_PAGE_ACCESS_TOKEN`.

Instagram publishing requires a **public image URL**. The refill agent renders
branded PNGs into `queue/images/` and commits them, so the site serves them at
`https://<site>/queue/images/...png`.

---

## Pinterest

1. Create a board for the products.
2. Create a Pinterest app at <https://developers.pinterest.com/apps/> and
   generate an access token with `pins:write`, `boards:read`.
3. Add secrets:
   - `PINTEREST_ACCESS_TOKEN`
   - `PINTEREST_BOARD_ID` (the long numeric board id)

Pinterest uses the same generated `queue/images/*.png` URLs.

---

## X (Twitter)

1. Create an app at <https://developer.x.com/>.
2. Enable **OAuth 2.0** with `tweet.write` and `users.read`.
3. Authorize your account and keep the **user access token** (not the app-only
   bearer token).
4. Add secret `X_ACCESS_TOKEN`.

Posts are kept under 280 characters by the generator.

---

## LinkedIn

1. Create an app at <https://developer.linkedin.com/>.
2. Request the **Share on LinkedIn** product (`w_member_social`).
3. Authorize and copy the access token (60-day lifetime).
4. Add secrets:
   - `LINKEDIN_ACCESS_TOKEN`
   - `LINKEDIN_AUTHOR_URN` = `urn:li:person:<your-id>` (or `urn:li:organization:<id>` for a company page)

---

## YouTube (auto-generated Shorts)

This is the most involved one-time setup, because Google requires an OAuth
consent screen.

1. Create a Google Cloud project: <https://console.cloud.google.com/>.
2. Enable **YouTube Data API v3**.
3. Configure the OAuth consent screen (External, Testing is fine; add yourself
   as a test user).
4. Create an **OAuth client ID** of type **Desktop app**.
5. Get a refresh token with the scope
   `https://www.googleapis.com/auth/youtube.upload`:
   - Easiest: <https://developers.google.com/oauthplayground/> -> gear icon ->
     "Use your own OAuth credentials" -> enter client id/secret -> authorize
     that scope -> exchange for tokens -> copy the **refresh token**.
6. Add secrets:
   - `YT_CLIENT_ID`
   - `YT_CLIENT_SECRET`
   - `YT_REFRESH_TOKEN`

Each run takes the next YouTube queue item, renders a 1080x1920 image, turns it
into a 15-second MP4 with ffmpeg, and uploads it as a public Short. First
uploads may be held for review by YouTube; that is normal for a new channel.

---

## TikTok

TikTok's Content Posting API only works for apps that have passed their audit.
Until your app is approved, the agent prints `SKIP` and the only compliant route
is manual upload. The queue still prepares the captions for you.

---

## What is automated vs. what still needs you

Automated:
- Writing/rotating posts for every platform.
- Rendering images and YouTube Shorts.
- Posting on schedule from GitHub's servers.
- Refilling the queues daily.

Still needs you (once, or per policy):
- Approving the first GitHub device-code login.
- Creating accounts and granting each app permission.
- Marketplace listings and anything requiring your ID/tax/bank details.
- Reviewing early posts so you can correct tone/claims.

Reality check: traffic compounds over 60-90 days of consistent publishing. The
agents remove the labor, not the ramp-up.
