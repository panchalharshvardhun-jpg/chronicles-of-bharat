# AutoPost: multi-channel YouTube + Instagram publishing

One app that takes your finished videos and publishes them on any number of YouTube channels and
Instagram (Business/Creator) accounts, each with its own schedule, metadata and thumbnail.

```
videos in  ->  library (hash, probe, preview, Shorts/Reels check)
           ->  assign to accounts (same video to many destinations, never twice to the same one)
           ->  AI metadata per platform (Anthropic) + thumbnail / Reel cover
           ->  approval (optional)  ->  upload + schedule  ->  published, logged, retried if needed
```

## Features

- **Accounts**: connect any number of YouTube channels (Google OAuth, one token per channel, all
  under one Google login) and Instagram accounts (Instagram Login, one token per account). Connect,
  reconnect, test, pause/resume, disconnect, or remove each one independently from the dashboard.
  Nothing is hard-coded.
- **Schedules**: 2 posts/day at 12:00 and 18:00 Europe/Zurich by default. Each account can use the
  global schedule or its own times and days. Plan weeks ahead. Slots respect daylight saving time
  and are never double-booked.
- **Library**: drag-and-drop upload or a watch folder (`data/inbox`). SHA-256 duplicate detection,
  ffprobe duration/size/codecs, preview frame, Shorts (vertical, ≤3 min) and Reels (3 s–15 min)
  suitability notes.
- **AI metadata** (optional, Anthropic API): one call per video that also looks at video frames
  gives a YouTube title, description, tags, hashtags and category, an Instagram caption and
  hashtags, a CTA, a thumbnail headline and an image prompt. Each destination keeps its own
  editable copy. Without an API key, simple metadata is built from the file name and your
  description.
- **Thumbnails/covers**: generated (the sharpest video frame or an OpenAI-generated background,
  plus a bold headline inside safe areas), a chosen frame, or your own upload. YouTube gets 1280×720
  (≤2 MB) for long videos and 1080×1920 for Shorts. Instagram gets 1080×1920 with text inside the
  4:5 grid crop. The thumbnail is only sent after YouTube has finished processing the video.
- **Publishing engines**:
  - YouTube: resumable uploads (they resume after errors or restarts instead of uploading twice),
    a channel check before every upload, native scheduling via `publishAt`, then a processing
    check and the thumbnail.
  - Instagram: a resumable Reel container upload, a processing check, then publication exactly at
    the slot, with a publishing-limit check.
- **Safety**: dry-run and manual approval are **on by default**. Tokens are encrypted at rest and
  never returned by the API. Duplicate protection runs at assignment time and again at publish
  time. The app tracks quota (YouTube project units, Instagram posts per 24 h), retries temporary
  errors with backoff, marks an account "expired" instead of failing its posts when a token is
  revoked, and keeps detailed activity logs.
- **Dashboard**: Overview, YouTube, Instagram, Video Library, Publishing Calendar, Automation
  Settings and Activity Logs.
- **Persistent**: all state is in the database (SQLite; PostgreSQL in the cloud), so a restart
  resumes where it stopped.

## Quick start (Mac)

```bash
brew install python ffmpeg node      # once
cd autopost
./run.sh                             # creates .env, installs everything, starts on http://localhost:8000
```

Then:

1. Fill in `.env` (see [docs/CREDENTIALS.md](docs/CREDENTIALS.md)) and restart `./run.sh`.
2. **YouTube → Connect channel** (repeat for each channel) and **Instagram → Connect account**
   (repeat for each account).
3. Drop videos into the **Video Library**, then assign them to accounts.
4. Check everything in dry-run mode (see [docs/TESTING.md](docs/TESTING.md)), then turn dry-run
   off in **Automation Settings**.

While the app runs on your Mac it only publishes while the Mac is awake. Move it to a server for
24/7 publishing: [docs/DEPLOY.md](docs/DEPLOY.md).

## Layout

```
backend/app/
  main.py            FastAPI app, serves the dashboard, starts the worker
  worker.py          background loop (inbox, tokens, drafts, due publications)
  models.py          Account, Video, Publication, ActivityLog, QuotaUsage, Setting
  platforms/         youtube.py, instagram.py: API clients (OAuth, upload, status)
  services/          library, scheduling, metadata (AI), thumbnails, publisher (state machine),
                     accounts (tokens), quota, settings_store, activity (logs)
  routers/           REST API (/api/...)
backend/tests/       37 tests incl. end-to-end publishing against fake YouTube/Instagram servers
frontend/            React (Vite) dashboard
scripts/             migrate_sqlite_to_postgres.py
docs/                CREDENTIALS.md, TESTING.md, DEPLOY.md
```

Run the tests: `cd backend && pip install -r requirements-dev.txt && python -m pytest`.

API docs (Swagger): `http://localhost:8000/docs`.
