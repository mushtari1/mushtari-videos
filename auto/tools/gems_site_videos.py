#!/usr/bin/env python3
"""Write <site>/videos.json for the 'Hamari Videos' section of mushtarigemjewller.com.
Reads the Gems plan files (only episodes with a yt_video_id), newest first; titles from YouTube oEmbed.
Usage: python3 auto/tools/gems_site_videos.py /home/user/Mushtari-gemstone"""
import json, os, re, sys, urllib.request, urllib.parse
PLANS = [("auto/gems_plan.json", "pathar", "Aaj ka Pathar"), ("auto/gems_nazakat_plan.json", "nazakat", "Pathar ki Nazakat"),
         ("auto/gems_collection_plan.json", "collection", "Collection"), ("auto/gem_class_plan.json", "class", "Pathar Class")]
site = sys.argv[1]; out = os.path.join(site, "videos.json")
old = {}
if os.path.exists(out):
    for v in json.load(open(out, encoding="utf-8")).get("videos", []): old[v["id"]] = v.get("title")
def title(vid, fallback):
    if old.get(vid): return old[vid]
    try:
        u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote("https://www.youtube.com/watch?v=" + vid)
        t = json.load(urllib.request.urlopen(u, timeout=20))["title"]
    except Exception: t = fallback
    return re.sub(r"\s*#shorts\b", "", t, flags=re.I).strip()
vids = []
for path, kind, label in PLANS:
    d = json.load(open(path, encoding="utf-8"))
    items = next((v for v in d.values() if isinstance(v, list)), [])
    for e in items:
        vid = e.get("yt_video_id")
        if not vid: continue
        fb = e.get("stone") or e.get("name") or e.get("title") or e.get("slug", "")
        vids.append({"id": vid, "kind": kind, "label": label, "date": e.get("posted_date") or e.get("date") or "", "title": title(vid, fb)})
vids.sort(key=lambda v: v["date"], reverse=True)
json.dump({"channel": "https://www.youtube.com/@MUSHTARIGEMS", "videos": vids}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(vids), "videos ->", out)
