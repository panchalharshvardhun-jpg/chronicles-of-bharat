#!/usr/bin/env python3
"""Just-in-time posting queue for Chronicles of Bharat.

Reels are NOT scheduled days ahead in Buffer any more. Finished reels wait in
state/queue.json; shortly before each daily slot the publisher session asks this
script what to post on each channel and creates only those posts in Buffer.

Usage (repo root):
  python3 pipeline/postq.py add id1,id2,...          # reel run: append finished reels (in posting order)
  python3 pipeline/postq.py next                     # publisher: JSON with the next reel per channel
  python3 pipeline/postq.py mark <channel> <id> <buffer_post_id> <slot>   # publisher: record a created post
  python3 pipeline/postq.py unmark <channel> <id>    # put a reel back (e.g. Buffer post failed and was deleted)
  python3 pipeline/postq.py status                   # how many reels are waiting per channel
  python3 pipeline/postq.py keep                     # comma list of ids whose media must stay on the media branch
"""
import json, os, re, sys, glob, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QF = os.path.join(ROOT, "state", "queue.json")
CFG = json.load(open(os.path.join(ROOT, "state", "config.json")))
CHANNELS = ["youtube", "instagram", "tiktok"]


def load():
    return json.load(open(QF))


def save(q):
    with open(QF, "w") as f:
        json.dump(q, f, indent=2, ensure_ascii=False)
        f.write("\n")


def posts_by_id():
    out = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "batches", "batch*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
        mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, os.path.join(ROOT, "pipeline"))
        spec.loader.exec_module(mod)
        for k, v in getattr(mod, "POSTS", {}).items():
            out[k] = dict(v, batch=os.path.basename(path))
    return out


def tiktok_title(p):
    if p.get("tt_title"):
        return p["tt_title"][:90]
    first = p["ig"].split("\n")[0]
    first = re.sub(r"[^\w\s,.:;'!?₹%-]", "", first).strip()
    return first[:90]


def media_url(rid):
    return f"https://raw.githubusercontent.com/{CFG['github_owner']}/{CFG['github_repo']}/media/{rid}.mp4"


def cmd_next(q):
    posts = posts_by_id()
    res = {}
    for ch in CHANNELS:
        done = set(q["posted"][ch])
        nxt = next((r for r in q["queue"] if r not in done), None)
        if nxt is None:
            res[ch] = None
            continue
        p = posts[nxt]
        item = {"id": nxt, "video_url": media_url(nxt),
                "channel_id": CFG[f"buffer_{ch}_channel_id"]}
        if ch == "youtube":
            item.update(text=p["yt_desc"], title=p["yt_title"])
        elif ch == "instagram":
            item.update(text=p["ig"])
        else:
            item.update(text=p["ig"], title=tiktok_title(p))
        res[ch] = item
    print(json.dumps(res, indent=2, ensure_ascii=False))


def waiting(q):
    return {ch: [r for r in q["queue"] if r not in set(q["posted"][ch])] for ch in CHANNELS}


def main():
    q = load()
    a = sys.argv[1:] or ["status"]
    if a[0] == "add":
        posts = posts_by_id()
        for rid in [x for x in a[1].split(",") if x]:
            if rid not in posts:
                sys.exit(f"ERROR: {rid} has no POSTS entry in batches/")
            if rid not in q["queue"]:
                q["queue"].append(rid)
        save(q)
        print("queued:", waiting(q))
    elif a[0] == "next":
        cmd_next(q)
    elif a[0] == "mark":
        ch, rid, pid, slot = a[1], a[2], a[3], a[4]
        if rid not in q["posted"][ch]:
            q["posted"][ch].append(rid)
        q["history"].append({"channel": ch, "id": rid, "buffer_post_id": pid, "slot": slot})
        save(q)
        print("marked", ch, rid)
    elif a[0] == "unmark":
        ch, rid = a[1], a[2]
        q["posted"][ch] = [r for r in q["posted"][ch] if r != rid]
        save(q)
        print("unmarked", ch, rid)
    elif a[0] == "status":
        w = waiting(q)
        print(json.dumps({ch: {"waiting": len(v), "ids": v} for ch, v in w.items()}, indent=2))
    elif a[0] == "keep":
        w = waiting(q)
        print(",".join(sorted({r for v in w.values() for r in v})))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
