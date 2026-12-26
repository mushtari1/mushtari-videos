#!/usr/bin/env python3
"""Make a 1080x1920 reminder story for US high-impact news happening TOMORROW (Pakistan date).
Usage: python3 auto/tools/news_reminder.py [YYYY-MM-DD]   (date = the day of the news; default tomorrow PKT)
Reads the schedule from /home/user/mushtaritrader/index.html (USD_SCHED) and the logo dp-trader.jpg.
Prints the output path, or NONE when no news that day."""
import json, sys, base64, datetime, subprocess, os
SITE = "/home/user/mushtaritrader"
t = open(f"{SITE}/index.html").read(); k = "const USD_SCHED = window.USD_SCHED_LIST = "
i = t.index(k); arr = json.loads(t[i + len(k):t.index(";", i)])
PKT = datetime.timezone(datetime.timedelta(hours=5))
day = sys.argv[1] if len(sys.argv) > 1 else (datetime.datetime.now(PKT) + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
INFO = {"NFP": ("👷", "NFP: Amriki naukriyan", "Zyada naukriyan → Dollar ⬆ Gold ⬇", "Kam naukriyan → Dollar ⬇ Gold ⬆"),
        "CPI": ("🔥", "CPI: mehngai", "Forecast se zyada → Dollar ⬆ Gold ⬇", "Forecast se kam → Dollar ⬇ Gold ⬆"),
        "PPI": ("🏭", "PPI: factory mehngai", "Forecast se zyada → Dollar ⬆ Gold ⬇", "Forecast se kam → Dollar ⬇ Gold ⬆"),
        "PCE": ("📊", "PCE: Fed ka pasandeeda number", "Forecast se zyada → Dollar ⬆ Gold ⬇", "Forecast se kam → Dollar ⬇ Gold ⬆"),
        "RATE": ("🏦", "FOMC: Fed ka rate faisla", "Rate barha / sakht lehja → Gold ⬇", "Rate ghata / naram lehja → Gold ⬆")}
evs = []
for kk, iso, ref in arr:
    dt = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    us_day = (dt - datetime.timedelta(hours=5)).strftime("%Y-%m-%d")  # US calendar day of the release
    if us_day == day: evs.append((kk, dt.astimezone(PKT)))
if not evs: print("NONE"); sys.exit(0)
logo = base64.b64encode(open(f"{SITE}/dp-trader.jpg", "rb").read()).decode()
cards = ""
for kk, p in evs:
    ic, nm, up, dn = INFO[kk]
    late = p.hour >= 21 or p.hour < 3
    tm = ("raat " if late else "") + p.strftime("%I:%M").lstrip("0") + ("" if late else p.strftime(" %p"))
    when = (p - datetime.timedelta(hours=3)).strftime("%d %b")  # midnight counts as the same night
    cards += f'<div class="c"><div class="n">{ic} {nm}</div><div class="w">⏰ {when} · {tm} PKT</div><div class="u">⬆ {up}</div><div class="d">⬇ {dn}</div></div>'
d0 = datetime.date.fromisoformat(day)
html = f"""<html><head><style>body{{margin:0;width:1080px;height:1920px;background:radial-gradient(circle at 50% 10%,#2a1a0a,#05070d 70%);color:#fff;font-family:'DejaVu Sans',Arial,sans-serif;text-align:center}}
img{{width:190px;height:190px;border-radius:50%;border:6px solid #f5b70a;margin-top:150px}}.k{{font-size:70px;font-weight:900;color:#f5c542;margin-top:40px}}.s{{font-size:44px;color:#ffd76a;margin:14px 0 50px}}
.c{{margin:26px 70px;background:rgba(14,20,34,.93);border:3px solid #e11d2e;border-radius:28px;padding:34px}}.n{{font-size:54px;font-weight:900}}.w{{font-size:42px;color:#ffd76a;margin:14px 0}}
.u{{font-size:34px;color:#fb7185;margin-top:10px}}.d{{font-size:34px;color:#34d399;margin-top:8px}}.f{{position:absolute;bottom:150px;width:100%;font-size:38px;font-weight:800;color:#f5c542}}.x{{position:absolute;bottom:100px;width:100%;font-size:26px;color:#aab}}</style></head>
<body><img src="data:image/jpeg;base64,{logo}"><div class="k">🔔 KAL BADI NEWS</div><div class="s">{d0.strftime('%A, %d %B %Y')}</div>{cards}
<div class="f">mushtaritrader.com · @mushtaritrader</div><div class="x">News ke pehle 5-15 minute mein ulta jhatka aa sakta hai. Sirf taleem ke liye.</div></body></html>"""
S = "/tmp/claude-0/s/466858583335/scratchpad"; os.makedirs(S, exist_ok=True)
open(f"{S}/reminder.html", "w").write(html)
out = f"/home/user/mushtari-videos/stories/trader/{day}-news-reminder.jpg"; os.makedirs(os.path.dirname(out), exist_ok=True)
js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});await p.goto('file://{S}/reminder.html');await p.waitForTimeout(400);await p.screenshot({{path:'{S}/reminder.png'}});await b.close();}})()"
subprocess.run(["node", "-e", js], check=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{S}/reminder.png", "-q:v", "2", out], check=True)
print(out)
