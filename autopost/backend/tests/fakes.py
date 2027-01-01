"""In-memory fake YouTube / Instagram servers for httpx.MockTransport. No real network calls."""
from __future__ import annotations

import json
import urllib.parse

import httpx


class FakeYouTube:
    def __init__(self, channel_id="UC_chan_1", title="Chronicles of Bharat"):
        self.channel_id = channel_id
        self.title = title
        self.videos: dict[str, dict] = {}
        self.sessions: dict[str, dict] = {}
        self.thumbnails: dict[str, int] = {}
        self.calls: list[str] = []
        self.fail_next: list[int] = []         # status codes to return for the next upload chunks
        self.processing_polls_needed = 1
        self.thumbnail_status = 200
        self.token_error = None

    def handler(self, request: httpx.Request) -> httpx.Response:
        url = request.url
        path = url.path
        self.calls.append(f"{request.method} {url.host}{path}")
        if url.host == "oauth2.googleapis.com" and path == "/token":
            if self.token_error:
                return httpx.Response(400, json={"error": self.token_error})
            form = dict(urllib.parse.parse_qsl(request.content.decode()))
            body = {"access_token": "at-" + form.get("grant_type", ""), "expires_in": 3600, "token_type": "Bearer"}
            if form.get("grant_type") == "authorization_code":
                body["refresh_token"] = "rt-1"
            return httpx.Response(200, json=body)
        if url.host == "oauth2.googleapis.com" and path == "/revoke":
            return httpx.Response(200)
        if path == "/youtube/v3/channels":
            return httpx.Response(200, json={"items": [{
                "id": self.channel_id, "snippet": {"title": self.title, "customUrl": "@chronicles",
                                                   "thumbnails": {"default": {"url": "https://img/x.jpg"}}},
                "contentDetails": {"relatedPlaylists": {"uploads": "UU_x"}}}]})
        if path == "/upload/youtube/v3/videos" and request.method == "POST":
            sid = f"s{len(self.sessions) + 1}"
            self.sessions[sid] = {"size": int(request.headers["X-Upload-Content-Length"]), "received": 0,
                                  "body": json.loads(request.content)}
            return httpx.Response(200, headers={"location": f"https://www.googleapis.com/upload/youtube/v3/videos?upload_id={sid}"})
        if path == "/upload/youtube/v3/videos" and request.method == "PUT":
            sid = url.params["upload_id"]
            s = self.sessions[sid]
            rng = request.headers.get("Content-Range", "")
            if rng.startswith("bytes */"):
                if s.get("video_id"):
                    return httpx.Response(200, json=self.videos[s["video_id"]]["resource"])
                return httpx.Response(308, headers={"range": f"bytes=0-{s['received'] - 1}"} if s["received"] else {})
            if self.fail_next:
                return httpx.Response(self.fail_next.pop(0), json={"error": {"message": "backend", "errors": [{"reason": "backendError"}]}})
            s["received"] += len(request.content)
            if s["received"] < s["size"]:
                return httpx.Response(308, headers={"range": f"bytes=0-{s['received'] - 1}"})
            vid = f"vid{len(self.videos) + 1}"
            s["video_id"] = vid
            resource = {"id": vid, "snippet": s["body"]["snippet"], "status": s["body"]["status"]}
            self.videos[vid] = {"resource": resource, "polls": 0, "session": s}
            return httpx.Response(200, json=resource)
        if path == "/youtube/v3/videos" and request.method == "GET":
            vid = url.params["id"]
            v = self.videos[vid]
            v["polls"] += 1
            done = v["polls"] >= self.processing_polls_needed
            st = dict(v["resource"]["status"])
            st["uploadStatus"] = "processed" if done else "uploaded"
            if v.get("public"):
                st["privacyStatus"] = "public"
            return httpx.Response(200, json={"items": [{"id": vid, "status": st,
                                                        "processingDetails": {"processingStatus": "succeeded" if done else "processing"}}]})
        if path == "/upload/youtube/v3/thumbnails/set":
            vid = url.params["videoId"]
            if self.thumbnail_status != 200:
                return httpx.Response(self.thumbnail_status, json={"error": {"message": "thumbnails not allowed", "errors": [{"reason": "forbidden"}]}})
            self.thumbnails[vid] = len(request.content)
            return httpx.Response(200, json={"items": [{}]})
        return httpx.Response(404, json={"error": {"message": f"unknown {path}"}})


class FakeInstagram:
    def __init__(self, user_id="1784000001", username="chronicles.of.bharat"):
        self.user_id = user_id
        self.username = username
        self.containers: dict[str, dict] = {}
        self.published: list[str] = []
        self.calls: list[str] = []
        self.polls_needed = 2
        self.quota_usage = 0

    def handler(self, request: httpx.Request) -> httpx.Response:
        url = request.url
        path = url.path
        self.calls.append(f"{request.method} {url.host}{path}")
        form = dict(urllib.parse.parse_qsl(request.content.decode())) if request.method == "POST" and url.host != "rupload.facebook.com" else {}
        if url.host == "api.instagram.com" and path == "/oauth/access_token":
            return httpx.Response(200, json={"access_token": "short", "user_id": int(self.user_id), "permissions": "x"})
        if path == "/access_token":
            return httpx.Response(200, json={"access_token": "long-1", "token_type": "bearer", "expires_in": 5184000})
        if path == "/refresh_access_token":
            return httpx.Response(200, json={"access_token": "long-2", "token_type": "bearer", "expires_in": 5184000})
        if path.endswith("/me"):
            return httpx.Response(200, json={"id": "app-scoped", "user_id": self.user_id, "username": self.username,
                                             "name": "Chronicles of Bharat", "account_type": "MEDIA_CREATOR",
                                             "profile_picture_url": "https://img/p.jpg"})
        if path.endswith("/content_publishing_limit"):
            return httpx.Response(200, json={"data": [{"quota_usage": self.quota_usage, "config": {"quota_total": 50, "quota_duration": 86400}}]})
        if path.endswith(f"/{self.user_id}/media") and request.method == "POST":
            cid = f"c{len(self.containers) + 1}"
            self.containers[cid] = {"form": form, "uploaded": False, "polls": 0, "published": False}
            return httpx.Response(200, json={"id": cid, "uri": f"https://rupload.facebook.com/ig-api-upload/v23.0/{cid}"})
        if url.host == "rupload.facebook.com":
            cid = path.rsplit("/", 1)[-1]
            assert request.headers["Authorization"].startswith("OAuth ")
            assert int(request.headers["file_size"]) == len(request.content)
            self.containers[cid]["uploaded"] = True
            return httpx.Response(200, json={"success": True, "message": "Upload successful."})
        if path.endswith(f"/{self.user_id}/media_publish"):
            cid = form["creation_id"]
            self.containers[cid]["published"] = True
            mid = f"m{len(self.published) + 1}"
            self.published.append(mid)
            return httpx.Response(200, json={"id": mid})
        last = path.rsplit("/", 1)[-1]
        if last in self.containers:
            c = self.containers[last]
            c["polls"] += 1
            code = "PUBLISHED" if c["published"] else ("FINISHED" if c["uploaded"] and c["polls"] >= self.polls_needed else "IN_PROGRESS")
            return httpx.Response(200, json={"status_code": code, "id": last})
        if last.startswith("m"):
            return httpx.Response(200, json={"id": last, "permalink": f"https://www.instagram.com/reel/{last}/"})
        return httpx.Response(404, json={"error": {"message": f"unknown {path}", "code": 100}})


def install(monkeypatch, fake):
    """Route all platform HTTP calls through the fake server."""
    def factory(timeout: float = 60.0):
        return httpx.Client(transport=httpx.MockTransport(fake.handler), timeout=timeout)
    import app.platforms.instagram as ig
    import app.platforms.youtube as yt
    monkeypatch.setattr(yt, "http_client", factory)
    monkeypatch.setattr(ig, "http_client", factory)
