import urllib.parse

import pytest
from fastapi.testclient import TestClient

from app.config import config
from app.main import app
from app.models import Account
from app.services import accounts as acc_svc
from tests.fakes import FakeInstagram, FakeYouTube, install


@pytest.fixture()
def client(db):
    with TestClient(app) as c:
        yield c


def test_dashboard_and_settings(client):
    d = client.get("/api/dashboard").json()
    assert d["dry_run"] is True and d["approval_required"] is True and d["youtube_channels"] == 0
    s = client.get("/api/settings").json()["settings"]
    assert s["global_schedule"] == {"times": ["12:00", "18:00"], "days": [0, 1, 2, 3, 4, 5, 6]}
    r = client.put("/api/settings/global_schedule", json={"times": ["18:00", "9:05"], "days": [0, 1, 2, 3, 4]})
    assert r.json()["value"] == {"times": ["09:05", "18:00"], "days": [0, 1, 2, 3, 4]}
    assert client.put("/api/settings/global_schedule", json={"times": ["25:00"]}).status_code == 422


def test_upload_assign_edit_approve_flow(client, db, vertical_video):
    db.add(Account(platform="youtube", external_id="UC1", name="Chan 1", auth_status="connected"))
    db.add(Account(platform="instagram", external_id="1784", name="IG 1", handle="ig1", auth_status="connected"))
    db.commit()
    with open(vertical_video, "rb") as f:
        r = client.post("/api/videos/upload", files={"file": ("vasco.mp4", f, "video/mp4")}, data={"topic": "Vasco da Gama reaches Calicut"})
    assert r.status_code == 200, r.text
    vid = r.json()["id"]
    with open(vertical_video, "rb") as f:
        assert client.post("/api/videos/upload", files={"file": ("again.mp4", f, "video/mp4")}).status_code == 409
    client.post(f"/api/videos/{vid}/generate-metadata")
    r = client.post(f"/api/videos/{vid}/assign", json={"account_ids": [1, 2]})
    pubs = r.json()["publications"]
    assert {p["platform"] for p in pubs} == {"youtube", "instagram"}
    assert all(p["status"] == "awaiting_approval" for p in pubs)
    assert client.post(f"/api/videos/{vid}/assign", json={"account_ids": [1]}).status_code == 409
    yt_pub = next(p for p in pubs if p["platform"] == "youtube")
    r = client.patch(f"/api/publications/{yt_pub['id']}", json={"title": "My own title", "scheduled_at": "2031-05-04T12:00"})
    body = r.json()
    assert body["title"] == "My own title" and body["metadata_source"] == "manual"
    assert body["scheduled_local"].startswith("2031-05-04T12:00") and body["scheduled_at"].startswith("2031-05-04T10:00")
    assert client.get(f"/api/publications/{yt_pub['id']}/thumbnail").status_code == 200
    r = client.post("/api/publications/approve", json={"ids": [p["id"] for p in pubs]})
    assert len(r.json()["approved"]) == 2
    cal = client.get("/api/calendar", params={"start": "2031-05-01T00:00", "end": "2031-06-01T00:00"}).json()
    assert len(cal) == 1
    assert client.post("/api/worker/run").status_code == 200


def test_pause_resume_and_custom_schedule(client, db):
    db.add(Account(platform="youtube", external_id="UC1", name="Chan 1", auth_status="connected"))
    db.commit()
    r = client.patch("/api/accounts/1", json={"use_global_schedule": False, "schedule": {"times": ["07:15"], "days": [6]}})
    assert r.json()["schedule"] == {"times": ["07:15"], "days": [6]}
    slots = client.get("/api/accounts/1/slots", params={"count": 3}).json()
    assert len(slots) == 3 and all("T07:15" in s for s in slots)
    assert client.post("/api/accounts/1/pause").json()["paused"] is True
    assert client.post("/api/accounts/1/resume").json()["paused"] is False


def test_google_oauth_connect_flow(client, db, monkeypatch):
    fake = FakeYouTube(channel_id="UC_brand_2", title="Second Channel")
    install(monkeypatch, fake)
    r = client.get("/api/oauth/google/start", follow_redirects=False)
    loc = r.headers["location"]
    assert loc.startswith("https://accounts.google.com/") and "youtube.upload" in urllib.parse.unquote(loc)
    state = urllib.parse.parse_qs(urllib.parse.urlparse(loc).query)["state"][0]
    r = client.get("/api/oauth/google/callback", params={"state": state, "code": "abc"}, follow_redirects=False)
    assert "oauth=ok" in r.headers["location"]
    acc = client.get("/api/accounts", params={"platform": "youtube"}).json()
    assert acc[0]["external_id"] == "UC_brand_2" and "token" not in str(acc[0]).lower().replace("token_expires_at", "")
    # replayed state is refused
    assert client.get("/api/oauth/google/callback", params={"state": state, "code": "abc"}).status_code == 400
    stored = db.get(Account, 1)
    assert "rt-1" not in stored.token_enc and acc_svc.load_token(stored)["refresh_token"] == "rt-1"   # encrypted at rest


def test_instagram_oauth_connect_flow(client, monkeypatch):
    fake = FakeInstagram()
    install(monkeypatch, fake)
    loc = client.get("/api/oauth/instagram/start", follow_redirects=False).headers["location"]
    assert "instagram_business_content_publish" in urllib.parse.unquote(loc)
    state = urllib.parse.parse_qs(urllib.parse.urlparse(loc).query)["state"][0]
    r = client.get("/api/oauth/instagram/callback", params={"state": state, "code": "xyz#_"}, follow_redirects=False)
    assert "oauth=ok" in r.headers["location"], r.headers["location"]
    acc = client.get("/api/accounts", params={"platform": "instagram"}).json()
    assert acc[0]["external_id"] == fake.user_id and acc[0]["handle"] == "chronicles.of.bharat"


def test_admin_password(client, monkeypatch):
    monkeypatch.setattr(config, "admin_password", "s3cret")
    assert client.get("/api/dashboard").status_code == 401
    assert client.get("/api/dashboard", auth=("admin", "s3cret")).status_code == 200
    assert client.get("/api/dashboard", auth=("admin", "wrong")).status_code == 401
