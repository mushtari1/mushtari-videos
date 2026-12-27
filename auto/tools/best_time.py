"""Best posting time engine.
Input: a Windsor instagram get_data dump (fields account_id, timestamp, media_views, media_caption),
saved as JSON ({"data":[...]}) for the last 45 days. Output: auto/best_times.json.
Method: posts at least 2 days old; each post's views divided by its account's median (so a strong
story does not make its hour look good by itself); per 3-hour Pakistan-time slot take the median of
those ratios; a slot needs at least 3 posts to count. Run: python3 -I auto/tools/best_time.py <dump.json>
"""
import json, sys, statistics as st
from datetime import datetime, timedelta, timezone
IDS = {"29017211401315266": "afroz", "29735600442740207": "gems", "30347628514925249": "cartoons",
       "29103383239360864": "trader", "29359730130386311": "neki", "29368148412851932": "wafa",
       "29895327936745953": "perfume", "30480273441575614": "lights"}
SLOTS = [(0, 3), (3, 6), (6, 9), (9, 12), (12, 15), (15, 18), (18, 21), (21, 24)]
def main(path, out="auto/best_times.json"):
    rows = json.load(open(path))["data"]
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    per = {}
    for r in rows:
        if not r.get("timestamp") or r.get("account_id") not in IDS: continue
        t = datetime.fromisoformat(r["timestamp"].replace("Z", "").split("+")[0])
        if (now - t).days < 2: continue
        per.setdefault(IDS[r["account_id"]], []).append((t + timedelta(hours=5), r.get("media_views") or 0))
    res = {"updated": now.strftime("%Y-%m-%d %H:%M UTC"), "method": __doc__.strip().splitlines()[2:5], "accounts": {}}
    for acc, posts in per.items():
        med = st.median([v for _, v in posts]) or 1
        slots = {}
        for pk, v in posts:
            s = next(f"{a:02d}-{b:02d}" for a, b in SLOTS if a <= pk.hour < b)
            slots.setdefault(s, []).append(v / med)
        table = {s: {"posts": len(l), "score": round(st.median(l), 2)} for s, l in sorted(slots.items())}
        ok = [(v["score"], s) for s, v in table.items() if v["posts"] >= 3]
        ok.sort(reverse=True)
        res["accounts"][acc] = {"posts": len(posts), "median_views": med, "slots_pkt": table,
                                "best_pkt": [s for _, s in ok[:2]], "worst_pkt": [s for _, s in ok[-1:]]}
    json.dump(res, open(out, "w"), indent=1)
    for a, v in res["accounts"].items():
        print(f"{a:9s} posts={v['posts']:3d} best={v['best_pkt']} worst={v['worst_pkt']}  " +
              " ".join(f"{s}:{x['score']}({x['posts']})" for s, x in v["slots_pkt"].items()))
if __name__ == "__main__":
    main(sys.argv[1])
