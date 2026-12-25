# Chronicles of Bharat: automatic run (RUNBOOK)

This repo is the full reel factory for Harsh's channel **Chronicles of Bharat**
(YouTube Shorts "Chronicles of Bharat" + Instagram @bharatchronicles1). Since 25 Dec 2026 Harsh posts everything himself; Buffer is no longer used at all.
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

Maps match the DATE OF THE EVENT (Harsh's decision, 3 Dec 2026; replaces earlier map rules):
Set `"era"` on the reel (or on a single map scene if scenes are from different periods). It applies to every map
scene that highlights IND, merges those countries into one shape with a label, and widens a plain INDIA box to fit.
- `"akhand"`    event before 1739 (ancient, medieval, Mughal era) -> India+Pakistan+Bangladesh+Afghanistan, "Akhand Bharat".
                 (Kabul was last held from India by the Mughals; Nadir Shah took it in 1738-39.)
- `"undivided"` event 1739-1886 or 1937-Aug 1947 -> India+Pakistan+Bangladesh, "Undivided India".
- `"british"`   event 1886-1937 -> India+Pakistan+Bangladesh+Myanmar, "British India" (Burma was a province until 1 Apr 1937).
- 1947-1971 (Partition, independence) -> no era; India in hl, Pakistan+Bangladesh together in hl2 (West + East Pakistan).
- after 1971 (1971 war end, ISRO, UPI, today) -> no era, today's borders.
Nepal, Bhutan and Sri Lanka are never merged (never part of these states). The outro logo always shows today's India.
Already-published videos stay as they are.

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

## 3b. 3D clips (Harsh's choice, 19 Dec 2026)
Harsh wants a few seconds of 3D animation in the reels, inside the normal parchment layout:
- **Living map** (ships, routes, flags on a 3D map): whenever a map is shown, best for trade, wars, empires.
- **Cinematic 3D** (camera flies around a temple, fort, city or object): for stories about a place or event.
Never the cartoon clay style here. Scene spec: `{"t":"clip","clip":"NAME"}` plays `clips/NAME/*.jpg` (1000x940) over the whole scene.
Examples: batches/batch08.py (b08_pepper) and b07_bigtemple in batch07.py. Shots are made by `pipeline/clips3d.py`:
```
pip install --break-system-packages bpy shapely     # bpy wheel must match the Python version
python3 pipeline/clips3d.py NAME frames_NAME 5,40   # test frames first, LOOK at them
python3 pipeline/clips3d.py NAME frames_NAME        # all frames, about 7 s each, run in background
mkdir -p clips/NAME && ffmpeg -framerate 12 -i frames_NAME/%04d.jpg -vf "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,scale=1000:940:flags=lanczos,unsharp=5:5:0.4" -q:v 2 clips/NAME/%04d.jpg
```
Set the clip length in DUR to the scene length (render.build gives vstart/vend). clips/ is gitignored.
MANDATORY (Harsh, 25 Dec 2026): EVERY new reel must contain 3D animation: at least 1 clip scene, ideally 2-3
(living map for trades, wars, journeys, empires; cinematic 3D for a place, building or object). No new reel without a clip.
Reuse an existing shot only if it truly fits the story; otherwise add a new shot to clips3d.py and LOOK at its test frames.
Renders take ~15-20 s per frame on 2 cores (a 7 s shot is ~25-30 min): start them in the background right after the
scripts are timed, and make fewer reels in a run rather than dropping the 3D. Already-made reels stay as they are.
If Blender truly cannot be installed, do NOT queue reels without 3D: stop and report it to Harsh.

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
KEEP=$(python3 pipeline/postq.py keep)          # reels still waiting in the posting queue
bash pipeline/push_media.sh "$KEEP"
# The script ABORTS if a kept video cannot be carried over or a URL is not live. Never ignore that error.
```
This rebuilds the public `media` branch and prints `https://raw.githubusercontent.com/<owner>/<repo>/media/<id>.mp4`.
`curl -sI` each URL -> must be 200.

## 6. Add the reels to the posting queue (never use Buffer)
Reels wait in `state/queue.json`; the separate "Chronicles of Bharat – daily posting kit" task gives Harsh one reel per platform each morning.
```
python3 pipeline/postq.py add id1,id2,...     # in the order they should go out
python3 pipeline/postq.py status
```
Every new reel needs a POSTS entry with yt_title, yt_desc and ig (TikTok is cancelled, no tt_title needed).

## 7. Save state
Update state/log.json: add each new reel to `posted` with {id, topic, batch, status:"queued", how:"auto"}.
Add new topics used; strike them from topics.md (or add new ideas). Commit and push to main:
`git add -A batches pipeline state && git commit -m "run YYYY-MM-DD" && git push`  (media/, out/, cache/, models/ are gitignored).

## 8. Report
Final message (and SendUserMessage if available): table of reels queued (title, topic), queue length per channel, anything skipped and why.
Keep it short.

## Daily posting kit (separate task, 8:55 Europe/Zurich) - Harsh posts manually (25 Dec 2026)
Harsh stopped using Buffer (free plan kept blocking uploads, and he is opening more YouTube channels). He posts by hand.
Every morning the kit task updates the artifact "Chronicles of Bharat posting kit"
(slug 47403b9d-58b6-4d5a-b74e-079cac456a12, https://claude.ai/artifact/9oJhoaNNpvS7Y1wCGkZo4V):
1. `db_list` collection `posted` on that artifact: each doc {ch, id, at} is a reel Harsh ticked. For each one not yet in
   `state/queue.json` posted[ch]: `python3 pipeline/postq.py mark <ch> <id> manual "<YYYY-MM-DD>"`.
2. `python3 pipeline/kit.py <scratch>/kit/index.html <today>`: today's reel per channel = first unposted in queue order
   (a reel he skipped stays as today's reel until he ticks it). Publish it to the same slug with publish_files (index.html).
3. Commit state/queue.json and push. Push notification: today's YouTube and Instagram titles + the kit link.
4. If a channel has fewer than 6 reels waiting, fire the "Chronicles of Bharat – reel run" task.
One reel per platform per day for now; Harsh may raise it later (more YouTube channels).
