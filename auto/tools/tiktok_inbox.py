#!/usr/bin/env python3
"""Send a video to a TikTok account's inbox through Composio (the proxy adds the key).

Composio's managed TikTok app is unaudited, so TikTok refuses public direct posts.
The video lands in the account's TikTok inbox (notification); the owner opens the
TikTok app and taps Post. Run upload_gate.py first, as for every upload.

usage: python3 -I auto/tools/tiktok_inbox.py <video.mp4> <afroz|gems>
prints JSON {"account","file","publish_id","status"}
"""
import json, os, sys, time, urllib.request

ACCOUNTS = {  # Composio connected accounts (both under user_id mushtari-afroz)
    "afroz": "ca_iPUcr9qLVWyZ",  # AFROZ MERCHANT (@afrozmerchantt)
    "gems": "ca_SxIMf0MoGdgI",   # MUSHTARI GEMSTONE
}
USER = "mushtari-afroz"
API = "https://backend.composio.dev/api/v3/tools/execute/proxy"


def proxy(endpoint, body):
    req = urllib.request.Request(API, method="POST", headers={"Content-Type": "application/json"},
        data=json.dumps({"endpoint": endpoint, "method": "POST", "connected_account_id": ACCOUNTS[acc],
                         "user_id": USER, "body": body}).encode())
    return json.load(urllib.request.urlopen(req, timeout=60))["data"]


f, acc = sys.argv[1], sys.argv[2]
size = os.path.getsize(f)
if size > 64 * 1024 * 1024:
    raise SystemExit("file over 64 MB: needs chunked upload")
d = proxy("https://open.tiktokapis.com/v2/post/publish/inbox/video/init/",
          {"source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}})
if d.get("error", {}).get("code") != "ok":
    raise SystemExit("init failed: " + json.dumps(d.get("error")))
pid, url = d["data"]["publish_id"], d["data"]["upload_url"]
with open(f, "rb") as fh:
    put = urllib.request.Request(url, data=fh.read(), method="PUT", headers={
        "Content-Type": "video/mp4", "Content-Length": str(size), "Content-Range": f"bytes 0-{size-1}/{size}"})
urllib.request.urlopen(put, timeout=600).read()
status = "?"
for _ in range(20):
    time.sleep(6)
    s = proxy("https://open.tiktokapis.com/v2/post/publish/status/fetch/", {"publish_id": pid})
    status = s.get("data", {}).get("status", "?")
    if status in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE", "FAILED"):
        break
print(json.dumps({"account": acc, "file": f, "publish_id": pid, "status": status,
                  "fail_reason": s.get("data", {}).get("fail_reason")}))
