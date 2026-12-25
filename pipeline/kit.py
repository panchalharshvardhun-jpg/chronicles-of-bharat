#!/usr/bin/env python3
"""Build Harsh's daily posting kit page (manual posting, no Buffer since 25 Dec 2026).

Usage (repo root):  python3 pipeline/kit.py <out.html> [YYYY-MM-DD]

The page shows TODAY's reel for YouTube and for Instagram (the first reel in the queue that is
not yet posted on that channel), then everything else waiting. Harsh ticks "Posted"; ticks are
saved in the artifact's db collection "posted" (doc id "<channel>__<reel id>", data {ch, id, at}).
The daily task reads that collection with db_list and records each tick with
`python3 pipeline/postq.py mark <channel> <id> manual "<date>"` before rebuilding the page.
Covers come from the public `media` branch.
"""
import base64, datetime, io, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import postq
from PIL import Image

ROOT = postq.ROOT
NAMES = {"youtube": "YouTube Shorts", "instagram": "Instagram Reels"}


def titles():
    import glob, importlib.util
    out = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "batches", "batch*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for r in m.REELS:
            out[r["id"]] = r["title"]
    return out


def thumb(rid):
    try:
        b = subprocess.check_output(["git", "-C", ROOT, "show", f"origin/media:{rid}.jpg"], stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        p = os.path.join(ROOT, "media", rid + ".jpg")
        if not os.path.exists(p):
            return ""
        b = open(p, "rb").read()
    im = Image.open(io.BytesIO(b)).convert("RGB"); im.thumbnail((180, 320))
    o = io.BytesIO(); im.save(o, "JPEG", quality=74)
    return "data:image/jpeg;base64," + base64.b64encode(o.getvalue()).decode()


def main():
    out = sys.argv[1]
    day = sys.argv[2] if len(sys.argv) > 2 else datetime.date.today().isoformat()
    subprocess.run(["git", "-C", ROOT, "fetch", "-q", "origin", "+refs/heads/media:refs/remotes/origin/media"], check=False)
    q = postq.load(); w = postq.waiting(q); posts = postq.posts_by_id(); T = titles()
    ids = list(dict.fromkeys(w["youtube"] + w["instagram"]))
    D = {i: dict(name=T.get(i, i), img=thumb(i), url=postq.media_url(i), yt_title=posts[i]["yt_title"],
                 yt_desc=posts[i]["yt_desc"], ig=posts[i]["ig"]) for i in ids}
    data = dict(day=day, today={ch: (w[ch][0] if w[ch] else None) for ch in w}, wait=w, d=D)
    js = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    d = datetime.date.fromisoformat(day)
    html = open(os.path.join(HERE, "kit_template.html"), encoding="utf-8").read()
    html = html.replace("__DATA__", js).replace("__DAY__", d.strftime("%A %-d %B"))
    open(out, "w", encoding="utf-8").write(html)
    print(json.dumps({"out": out, "today": data["today"], "waiting": {k: len(v) for k, v in w.items()}}))


if __name__ == "__main__":
    main()
