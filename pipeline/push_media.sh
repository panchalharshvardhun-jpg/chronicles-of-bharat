#!/usr/bin/env bash
# Publish finished reels to the public `media` branch so Buffer can download them.
# The branch is rebuilt from scratch each time (no growing history):
#   it contains every file in media/ (this run) + the files for KEEP ids (still scheduled, not yet published).
# Usage (from repo root):  bash pipeline/push_media.sh "id_a,id_b"   # ids to keep from the previous media branch ("" for none)
set -e
cd "$(dirname "$0")/.."
KEEP="$1"
OWNER=$(python3 -c "import json;print(json.load(open('state/config.json'))['github_owner'])")
REPO=$(python3 -c "import json;print(json.load(open('state/config.json'))['github_repo'])")
TMP=$(mktemp -d)
if git ls-remote --exit-code --heads origin media >/dev/null 2>&1; then
  git fetch -q origin +refs/heads/media:refs/remotes/origin/media
  for id in ${KEEP//,/ }; do
    for ext in mp4 jpg; do git show "refs/remotes/origin/media:$id.$ext" > "$TMP/$id.$ext" 2>/dev/null || rm -f "$TMP/$id.$ext"; done
    [ -s "$TMP/$id.mp4" ] || { echo "ERROR: could not keep $id.mp4 from the media branch - aborting so no scheduled video is lost"; exit 1; }
  done
fi
cp media/*.mp4 media/*.jpg "$TMP"/ 2>/dev/null || true
echo "# Chronicles of Bharat media (auto-generated, rebuilt every run)" > "$TMP/README.md"
WT=$(mktemp -d); rm -rf "$WT"
git worktree add -q --detach "$WT"
( cd "$WT" && git checkout -q --orphan media-new && git rm -rfq . >/dev/null 2>&1 || true
  cp "$TMP"/* . && git add -A && git -c user.name="Chronicles Bot" -c user.email="bot@users.noreply.github.com" commit -qm "media $(date -u +%F)" \
  && git push -qf origin media-new:media )
git worktree remove --force "$WT"; git branch -D media-new >/dev/null 2>&1 || true
echo "Pushed. Checking every public URL..."
sleep 5; FAIL=0
for f in "$TMP"/*.mp4; do c=$(curl -s -o /dev/null -w "%{http_code}" "https://raw.githubusercontent.com/$OWNER/$REPO/media/$(basename "$f")?nocache=$RANDOM"); [ "$c" = 200 ] || { sleep 90; c=$(curl -s -o /dev/null -w "%{http_code}" "https://raw.githubusercontent.com/$OWNER/$REPO/media/$(basename "$f")?nocache=$RANDOM"); }; [ "$c" = 200 ] || { echo "NOT LIVE ($c): $(basename "$f")"; FAIL=1; }; done
[ $FAIL = 0 ] || { echo "ERROR: some media URLs are not live"; exit 1; }
echo "All live. Public URLs:"
for f in "$TMP"/*.mp4; do echo "https://raw.githubusercontent.com/$OWNER/$REPO/media/$(basename "$f")"; done
