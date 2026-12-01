# Chronicles of Bharat: automatic run (RUNBOOK)

This repo is the full reel factory for Harsh's channel **Chronicles of Bharat**
(YouTube Shorts "Chronicles of Bharat" + Instagram @bharatchronicles1, both via Buffer).
A scheduled Claude session follows this file end to end. Do not ask questions; take the
most reasonable choice and note it in the final report. Never publish a reel that failed a check.

The style is FIXED. Do not change the look, colours, fonts, animation, voice, music or outro.
- Look: illustrated parchment "atlas" (render.py). 1080x1920, 30 fps, full quality (crf 19).
- Voice: Kokoro `am_fenrir` (American male), Indian words with Indian pronunciation via `pipeline/indvoice.py` LEX.
- Music: only the 4 tracks in assets/music (sitar, flute, sitarflute, traditional), calm, ducked under voice.
- Outro: last scene is always `("Follow Chronicles of Bharat for more.", {"t":"end"})`.
- First frame: cover banner (two Anton lines + WATCH TILL THE END), added by make_batch.py.

## 0. Setup (about 1 min)
```
bash setup.sh
```
config lives in `state/config.json` (github owner/repo, Buffer ids, timezone, daily slots, reels_per_run).

## 1. Pick topics
- Read `state/log.json` and `state/topics.md`.
- If `ready_unposted` in log.json is non-empty, use those first (their scripts + POSTS are in batches/batch01.py;
  render with make_batch.py, they need no new writing). Fill the rest of the run with new topics.
- Choose `reels_per_run` reels total. Mix pillars (ancient science, empires, freedom struggle, economy/tech, space, culture).
- Never reuse a topic already in log.json.

## 2. Research and fact-check (mandatory)
For each new topic, use WebSearch/WebFetch. Every number, date, name and "first/largest" claim must be confirmed
by at least one reliable source (Britannica, UNESCO, museum/university pages, ISRO/RBI/NPCI/IMF/UN, major newspapers),
two for anything surprising. Positive framing for India is wanted, but accuracy beats hype:
no pseudo-history, no invented quotes, contested points worded as "many historians believe…" or left out.
For "current" stats (UPI volumes, GDP rank…), use the latest official figure and name the month/year in the script.

## 3. Write the batch file
Create `batches/batchNN.py` (next number). Copy the structure of batches/batch01.py exactly:
- `REELS = [ {id, music, moff, title, pillar, scenes:[(text, spec), …]}, … ]`, then COVERS and POSTS as in batch01, plus
  `for _r in REELS: _r["cover"] = COVERS[_r["id"]]`.
- id: `NN_shortname`, unique across all batches (use the batch number as prefix, e.g. `b02_ashoka`).
- 6–8 scenes, 30–45 s total. One short spoken sentence per scene. Hook in the first sentence.
- Numbers/years that must be read a specific way: `{1025|ten twenty-five}` (left shown in captions, right spoken).
- title (on-screen header): max ~30 chars. cover lines: max ~18 chars each, uppercase.
- music: rotate the 4 tracks; moff (start offset s) vary: 5, 60, 115, 170 (traditional also 220).
- New Indian words (names, places, Sanskrit) → add IPA to `LEX` in pipeline/indvoice.py (look at existing entries;
  keep "India", "Hindu", "UPI" American). Lowercase key.

Visual variety (keep using it, don't make every reel look the same):
- Colour theme per reel from `pillar` (or set `"theme"`): saffron = ancient science, crimson = empires/wars/history,
  indigo = freedom struggle/independence/politics, emerald = economy/tech, cosmic = space/modern science,
  peacock or lotus = culture. Base layout (parchment, ink, header, outro) stays the same.
- Transitions rotate automatically (iris, wipe, slide, zoom, fade); force one with `"tr":"iris"` in a scene spec.
- Use at least 3 different scene types per reel, and at least one timeline or bars scene when a story has dates or numbers.

Maps, historically accurate (Harsh's decision, 2 Dec 2026):
- Topic BEFORE 1947 -> add `"era":"undivided"` to every map scene (shows India + Pakistan + Bangladesh as one undivided India,
  with the label "Undivided India, before 1947").
- Empire topics -> highlight the countries that empire actually covered and add `"tag":"Maurya Empire, c. 250 BCE"` (etc.).
  Afghanistan is only included where that empire really held it (e.g. Maurya, Kushan).
- Topic AFTER 1947 (ISRO, UPI, 1971, modern economy) -> today's borders (no era key).

Scene specs:
- `{"t":"map","box":[lon_min,lon_max,lat_min,lat_max],"pins":[[lon,lat,"Label"],[lon,lat,"Label",side]],"hl":["IND"],"hl2":["BGD"],"route":[[lon,lat],…],"route2":[…]}`
  hl = ISO3 codes highlighted saffron, hl2 = teal (use for a second country). side: 0 auto, 1 left, 2 right… (see batch01 14_upi).
  Useful boxes: India `[67,98,6,37]`, South Asia `[62,98,4,37]`.
- `{"t":"icon","icon":NAME,"head":"Heading","sub":"small line"}` — icons: scroll tablet nose earth eclipse satellite city drain
  reservoir seal university book sword crucible atom ship temple board ladder loom growth salt walk clock mic sunrise moon lander
  rover sun qr phone yoga globe. (New icons may be added in render.py as `def ic_name(cr, t)` in the same flat style.)
- `{"t":"big","text":"100+","sub":"line","small":False}` big number/text (count-up for plain numbers).
- `{"t":"bars","items":[["1700",24],["1950",4]],"head":"Title (%)"}`
- `{"t":"timeline","head":"Title","items":[["499","Aryabhatiya"],["1975","Satellite"]],"hi":1}` 3–5 dated steps, hi = highlighted item.
- `{"t":"end"}` outro.

POSTS per reel: `yt_title` (≤ 70 chars, ends with ` #shorts` + 1–2 tags), `yt_desc` (2 sentences + FOLLOW + 5–7 hashtags),
`ig` (hook line with emoji, 1 fact line, question or CTA, then EXACTLY 5 lowercase hashtags, Instagram allows max 5).

## 4. Render + visual check
```
python3 pipeline/render.py batches/batchNN.py <id> 1,6,12,18,24,30      # preview PNGs into out/
python3 pipeline/make_batch.py batches/batchNN.py all                     # final reels into media/
```
Look at the preview PNGs (Read tool) for every new reel: no overlapping labels, text inside the panel,
map highlights correct, captions readable. Fix and re-render if needed. Check each final with ffprobe
(1080x1920, h264, aac, duration 25–60 s). For ready_unposted reels from batch01 previews are optional.

## 5. Publish media
```
bash pipeline/push_media.sh "<comma-separated ids still scheduled in Buffer and not yet sent>"
# The script ABORTS if a kept video cannot be carried over or a URL is not live. Never ignore that error.
```
This rebuilds the public `media` branch and prints `https://raw.githubusercontent.com/<owner>/<repo>/media/<id>.mp4`.
`curl -sI` each URL → must be 200. (Ids to keep: Buffer list_posts with status scheduled → match by title.)

## 6. Schedule in Buffer (YouTube, Instagram and TikTok, every reel)
- get_account → currentTime. list_posts (scheduled) for both channel ids → occupied times.
- Max 2 posts per channel per day (YouTube has a daily upload limit). Read `notes` in state/log.json first.
- Slots: every day at `daily_slots` (Europe/Zurich, e.g. 12:30 and 16:30). Assign each reel to the next free slot
  that is at least 2 h in the future. Same slot for YouTube and Instagram. Max 10 scheduled per channel (Buffer free).
- YouTube: `create_post` channelId=youtube, schedulingType automatic, mode customScheduled, dueAt (with +01:00/+02:00 offset),
  text = yt_desc, assets=[{video:{url, metadata:{thumbnailOffset:0}}}],
  metadata.youtube = {type:"short", title: yt_title, categoryId:"27", privacy:"public", madeForKids:false, isAiGenerated:true, notifySubscribers:true}
- Instagram: same dueAt, text = ig, assets=[{video:{url, metadata:{thumbnailOffset:0}}}],
  metadata.instagram = {type:"reel", shouldShareToFeed:true, isAiGenerated:true}
- TikTok: channelId = buffer_tiktok_channel_id, same dueAt, text = ig caption, assets as above,
  metadata.tiktok = {title: short title (<= 90 chars, no hashtags), isAiGenerated: true}
- If create_post errors on one reel, retry once; if it still fails, skip that reel (keep it in ready_unposted) and report.

## 7. Save state
Update state/log.json: move each scheduled reel into `posted` with {id, topic, batch, status:"scheduled", how:"auto",
date (slot), yt_post_id, ig_post_id}; remove from ready_unposted. Mark earlier "scheduled" entries whose time has passed as "published".
Add new topics used; strike them from topics.md (or add new ideas). Commit and push to main:
`git add -A batches pipeline state && git commit -m "run YYYY-MM-DD" && git push`  (media/, out/, cache/, models/ are gitignored).

## 8. Report
Final message (and SendUserMessage if available): table of reels scheduled (time, title, topic), anything skipped and why.
Keep it short.
