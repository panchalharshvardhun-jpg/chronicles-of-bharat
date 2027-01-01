# Testing before publishing for real

## Automated tests (no accounts needed)

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest
```

The 37 tests generate small test videos with ffmpeg and run the whole pipeline against in-memory
fake YouTube and Instagram servers. They cover:

- import, watch folder, duplicate detection, Shorts/Reels detection
- slot calculation: 2 per day in Zurich time, daylight saving, independent per-account schedules,
  pause/resume re-slotting
- AI metadata via the Anthropic tool call (mocked), platform limits, separate metadata per platform
- thumbnail sizes, frame and manual modes, image-API fallback
- YouTube: scheduled upload with `publishAt`, thumbnail only after processing, wrong-channel
  protection, resume after a 503 or a restart without a second upload, quota postponement,
  refused thumbnail, revoked token
- Instagram: container, resumable upload, waits for processing and the slot, publishing limit,
  cover URL, personal-account rejection
- default dry-run and approval, OAuth flows with state checks, encrypted tokens, the admin password,
  and a worker that keeps running when one account is broken

## Staged live test with your accounts

Neither YouTube nor Instagram offers a publishing sandbox, so test in stages:

1. **Dry-run (default).** Connect your accounts, add videos, assign them, approve them.
   The logs show `DRY RUN: would upload ...` with the exact title, description or caption and
   thumbnail. Nothing reaches the platforms. Use *Test* on each account card to check its token
   live.
2. **One private YouTube upload.** In *Automation Settings* turn dry-run **off**, keep approval
   **on**. Open one publication on a test channel, set visibility to **Private**, approve it, and
   press *Publish now*. Check YouTube Studio: title, description, tags, thumbnail.
3. **One Instagram Reel** on a test account (there is no private mode for Reels), again with
   *Publish now*.
4. When both look right, set your real visibility defaults and, if you like, turn approval off
   (globally or per account). From then on the worker publishes on schedule.

Leave approval on if you want to review every post first: the *Needs approval* panel on the
Overview has an *Approve all* button.
