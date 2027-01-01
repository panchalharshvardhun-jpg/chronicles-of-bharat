# Moving from your Mac to a cloud server (24/7)

On your Mac, posts only go out while the Mac is awake and the app is running. After sleep,
auto-slotted posts that were missed move to the next free slot (they are not all fired at once).
On a server the worker runs all the time.

## What you need

- A small Linux VPS (2 vCPU, 2–4 GB RAM; e.g. Hetzner, DigitalOcean or Infomaniak) with enough
  disk for your videos.
- A domain or subdomain (e.g. `autopost.yourdomain.ch`) whose DNS **A record** points at the server.
- Docker: `curl -fsSL https://get.docker.com | sh`.

## Steps

1. **Copy the project** to the server (git clone, or `rsync -a autopost/ server:/opt/autopost/`).
2. **Create `.env`** on the server (start from `.env.example`):
   ```
   APP_BASE_URL=https://autopost.yourdomain.ch
   PUBLIC_BASE_URL=https://autopost.yourdomain.ch
   APP_SECRET_KEY=<the SAME value as on your Mac>
   ADMIN_PASSWORD=<a strong password>      # required on a server
   GOOGLE_CLIENT_ID=... GOOGLE_CLIENT_SECRET=...
   INSTAGRAM_APP_ID=... INSTAGRAM_APP_SECRET=...
   ANTHROPIC_API_KEY=...
   ```
3. **Edit `Caddyfile`**: replace `autopost.example.com` with your domain. Caddy gets the HTTPS
   certificate automatically.
4. **Add the new redirect URIs**:
   - Google Cloud → Credentials → your OAuth client: `https://autopost.yourdomain.ch/api/oauth/google/callback`
   - Meta app → Instagram business login: `https://autopost.yourdomain.ch/api/oauth/instagram/callback`
5. **Bring your data** (optional; otherwise just reconnect the accounts on the server). With the
   app stopped on the Mac:
   ```bash
   rsync -a data/ server:/opt/autopost/data/     # database, videos, thumbnails, secret.key
   ```
6. **Start**:
   ```bash
   cd /opt/autopost
   docker compose up -d --build
   docker compose logs -f app
   ```
   Open `https://autopost.yourdomain.ch` and log in with `ADMIN_USER` / `ADMIN_PASSWORD`.
7. **Stop the Mac copy** (or set `WORKER_ENABLED=false` there) so two workers never publish the
   same queue.

## PostgreSQL (optional, recommended for many accounts)

SQLite is fine for a single server. To switch to PostgreSQL:

```bash
echo "POSTGRES_PASSWORD=<strong password>" >> .env
docker compose --profile postgres up -d db
docker compose run --rm app python ../scripts/migrate_sqlite_to_postgres.py \
    sqlite:////data/autopost.db "postgresql+psycopg://autopost:<password>@db:5432/autopost"
echo "DATABASE_URL=postgresql+psycopg://autopost:<password>@db:5432/autopost" >> .env
docker compose --profile postgres up -d
```

## Reliability on the server

- `restart: unless-stopped` brings the app back after crashes and reboots. On start, interrupted
  uploads are resumed (YouTube upload sessions are stored) and due jobs continue. No scheduled
  post is lost, because the schedule lives in the database, not in memory.
- `/api/health` is used by the Docker health check; point an uptime monitor at it too.
- **Backups**: back up the `data/` folder (or `pg_dump` plus `data/library` and `data/images`)
  daily. Keep `APP_SECRET_KEY` in your password manager.
- **Storage**: videos live in `data/library`. Archive or delete published videos from the library
  to free space. For object storage (S3/R2), mount a bucket at `data/library` with rclone or
  s3fs; the app only needs a file path.
- **Updates**: `git pull && docker compose up -d --build`.

## Security checklist

- [ ] `ADMIN_PASSWORD` set, and the dashboard reachable only over https
- [ ] `.env` readable only by you (`chmod 600 .env`) and never committed
- [ ] the same `APP_SECRET_KEY` as before (otherwise reconnect all accounts)
- [ ] the Google OAuth app is in production status (no 7-day token expiry)
- [ ] the Mac worker is stopped
