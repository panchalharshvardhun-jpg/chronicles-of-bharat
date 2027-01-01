# Getting the credentials

All keys go into the `.env` file next to `run.sh` (copy `.env.example`). Restart the app after
changing it. Keys are only read on the server and never shown in the dashboard.

Set `APP_SECRET_KEY` first. It encrypts the stored OAuth tokens. Generate one with:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

Keep the same value forever (also on a cloud server), otherwise all accounts must be reconnected.

---

## 1. YouTube (Google OAuth 2.0 + YouTube Data API v3)

1. Open <https://console.cloud.google.com/>, create a project (e.g. "AutoPost").
2. **APIs & Services → Library →** enable **YouTube Data API v3**.
3. **APIs & Services → OAuth consent screen** (Google Auth Platform → Branding / Audience / Data access):
   - User type **External**, app name, your email.
   - Scopes: `.../auth/youtube.upload` and `.../auth/youtube.readonly`.
   - Audience: while the app is in **Testing**, add your Google account as a **test user**.
     Note: in Testing, Google expires refresh tokens after **7 days**, so channels will need
     reconnecting weekly. For continuous operation, set the publishing status to **In production**.
     For your own use you can keep it unverified: you will see "Google hasn't verified this app";
     click *Advanced → Go to AutoPost*.
4. **APIs & Services → Credentials → Create credentials → OAuth client ID**:
   - Application type **Web application**.
   - Authorized redirect URI: `http://localhost:8000/api/oauth/google/callback`
     (and later `https://YOUR-DOMAIN/api/oauth/google/callback` for the server).
5. Put the values into `.env`: `GOOGLE_CLIENT_ID=...` and `GOOGLE_CLIENT_SECRET=...`.

**Connecting several channels under one Google login:** press *Connect channel* once per channel.
Google's account picker lists your personal channel and every Brand Account channel; pick the one
to connect. Each channel gets its own token and can be disconnected on its own.

### Two YouTube limits you must know

- **Audit for public uploads.** YouTube locks videos uploaded through the API by an *unaudited*
  Google Cloud project (created after July 2020) to **private**. Until your project passes the
  *YouTube API Services audit* (apply with the "YouTube API Services – Audit and Quota Extension"
  form), scheduled videos will stay private. The app detects this and reports it in the logs.
  Apply early; it can take a few weeks.
- **Quota.** A project gets 10,000 units per day by default, shared by all channels. One upload
  costs about 1,600 units (check the quota page of your project; set `YOUTUBE_UPLOAD_COST` if it
  differs), so the default quota allows about **6 uploads per day in total**. 10 channels × 2
  Shorts per day = 20 uploads needs about 32,000 units: request a quota extension with the same
  form. The dashboard shows today's usage, and uploads that would exceed the quota wait for the
  next quota day (midnight Pacific time) instead of failing.

Custom thumbnails require a verified channel (phone verification in YouTube Studio). If YouTube
refuses a thumbnail, the video is still published and the log says why. For Shorts, YouTube may
show a frame in the Shorts feed even when a custom thumbnail is set.

---

## 2. Instagram (Instagram API with Instagram Login)

Works with **Business** and **Creator** accounts (switch a personal account in the Instagram app:
*Settings → Account type and tools → Switch to professional account*). No Facebook Page is needed.

1. Open <https://developers.facebook.com/apps>, **Create app**, type **Business**.
2. Add the product **Instagram → API setup with Instagram login**.
3. Under **Set up Instagram business login** add the redirect URL
   `https://YOUR-DOMAIN/api/oauth/instagram/callback`.
   Meta requires **https** redirect URLs. Locally, use a tunnel:
   ```bash
   brew install cloudflared
   cloudflared tunnel --url http://localhost:8000      # prints https://something.trycloudflare.com
   ```
   then set `APP_BASE_URL=https://something.trycloudflare.com` in `.env`, restart, and register
   `https://something.trycloudflare.com/api/oauth/instagram/callback` in the Meta app.
   (Quick tunnels get a new address each time; a named Cloudflare tunnel or the cloud server
   avoids re-registering it.)
4. Copy the **Instagram app ID** and **Instagram app secret** shown on that page (they are
   *not* the Facebook app ID) into `.env`: `INSTAGRAM_APP_ID=...` and `INSTAGRAM_APP_SECRET=...`.
5. Permissions used: `instagram_business_basic` and `instagram_business_content_publish`.
6. While the Meta app is in **Development** mode, only accounts with a role on the app can connect:
   *App roles → Roles → Add people → Instagram tester*, then accept the invitation in each
   Instagram account (Instagram app → *Settings → Website permissions → Apps and websites →
   Tester invites*). That is enough for your own accounts. App Review / Advanced Access is only
   needed for accounts of other people.

**Connecting several accounts:** press *Connect account*, log in with the first account, then
press it again and log in with the next one (the login screen is forced each time). Every account
gets its own long-lived token (60 days), which the app refreshes automatically.

**Custom Reel covers** need the image at a public https URL that Instagram can download. Set
`PUBLIC_BASE_URL` to the server's https address (or the tunnel address). Without it, Instagram
uses a frame of the video ("frame" mode lets you pick which second).

The live publishing limit per account (posts per 24 h) is read from Instagram before each post.

---

## 3. Anthropic API (AI titles, descriptions, captions, thumbnail text)

1. <https://console.anthropic.com/> → **API keys → Create key**.
2. `.env`: `ANTHROPIC_API_KEY=sk-ant-...`. The model can be changed in *Automation Settings*
   (default `claude-sonnet-5-6`).

Without a key, the app still works and builds simple metadata from the file name and the
description you type in the library.

## 4. Image generation (optional)

The built-in thumbnail generator needs no key: it uses the sharpest frame of the video plus a
headline. For newly generated background images:

1. <https://platform.openai.com/api-keys> → create a key.
2. `.env`: `OPENAI_API_KEY=sk-...`, then choose **OpenAI Images** as the provider in
   *Automation Settings → Thumbnails and covers*.

If image generation fails, the app falls back to the video frame automatically.
