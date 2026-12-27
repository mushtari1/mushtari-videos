"""Suspense film teaser builder (Aakhri Call, user 2026-12-27): dark graded faceless pictures, character name cards,
phone-call / message / title overlays, Laksh voice (cinema_engine.voice, VOICE LOCK), free SFX, saved music.
Render-only: never posts.
  cd auto && python3 tools/film_teaser.py film/aakhri-call/teaser.json film/aakhri-call/teaser ../film/aakhri-call/AC-teaser.mp4
(arg 2 = folder with the pictures <img>.png)"""
import html, json, os, subprocess, sys
AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, AUTO)
import cinema_engine as ce
ep = json.load(open(sys.argv[1], encoding="utf-8")); pics = os.path.abspath(sys.argv[2]); out = os.path.abspath(sys.argv[3]); os.chdir(AUTO)
wd = os.path.join(AUTO, "cache", "film", ep["id"]); os.makedirs(wd, exist_ok=True)
os.environ.setdefault("SFX_NO_XI", "1")  # free sounds only
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def run(*a): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)
segs = ep["segs"]

# 1. voice: v<k>.mp3 per segment with text (k = segment index, so talaffuz_check can pair them)
for k, s in enumerate(segs):
    if s.get("text"):
        f = os.path.join(wd, f"v{k}.mp3"); ce.voice(s["text"], f, "narrator", speed=s.get("speed", 0.95), stability=0.4, style=0.45); s["_vd"] = dur(f)
for k, s in enumerate(segs):
    s["_d"] = s.get("dur") or (0.35 + s.get("_vd", 0) + s.get("tail", 0.45))
print("durations", [round(s["_d"], 1) for s in segs], "total", round(sum(s["_d"] for s in segs), 1), flush=True)

# 2. overlays (transparent PNG) via HTML
FONT = "'Noto Serif Display'"; BODY = "Poppins,'Noto Sans',sans-serif"
CSS = f"""*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1920px;background:transparent;font-family:{BODY};color:#fff;overflow:hidden}}
.cap{{position:absolute;left:80px;right:80px;bottom:150px;text-align:center;font-size:42px;font-weight:600;line-height:1.45;color:#f2f2f2;text-shadow:0 3px 14px #000,0 0 4px #000}}
.brand{{position:absolute;top:80px;left:0;right:0;text-align:center;font-family:{FONT};font-stretch:condensed;font-weight:900;font-size:40px;letter-spacing:.35em;color:#ffffffcc;text-shadow:0 2px 10px #000}}
.ttl{{font-family:{FONT};font-stretch:condensed;font-weight:900}}"""
def page(body): return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
MSG = ep.get("message", "K, sab tayyar hai.")
def overlay(s):
    cap = f"<div class='cap'>{html.escape(s['roman'])}</div>" if s.get("roman") else ""
    o = s.get("ov"); b = ""
    if o == "clock":
        b = "<div style='position:absolute;top:760px;left:0;right:0;text-align:center'><div style='font-family:\"DejaVu Sans Mono\",monospace;font-size:210px;font-weight:700;color:#ff2d2d;text-shadow:0 0 40px #ff000099'>2:13</div><div style='font-size:52px;letter-spacing:.5em;color:#d6d6d6'>AM</div></div>"
    elif o == "call":
        b = """<div style='position:absolute;top:300px;left:150px;right:150px;background:#0d1117e6;border:2px solid #ffffff33;border-radius:48px;padding:50px 30px;text-align:center;box-shadow:0 0 80px #3aa0ff55'>
<div style='width:150px;height:150px;border-radius:50%;background:#2b3442;margin:0 auto;display:flex;align-items:center;justify-content:center;font-size:76px;font-weight:700'>F</div>
<div style='font-size:62px;font-weight:700;margin-top:24px'>Fahad Bhai</div><div style='font-size:36px;color:#9fb3c8;margin-top:6px'>incoming call · 2:13 AM</div>
<div style='display:flex;justify-content:space-around;margin-top:46px'><div style='width:120px;height:120px;border-radius:50%;background:#e5383b'></div><div style='width:120px;height:120px;border-radius:50%;background:#2fbf71'></div></div></div>"""
    elif o == "msg":
        b = f"""<div style='position:absolute;top:360px;left:120px;right:120px;background:#0d1117e6;border:2px solid #ffffff33;border-radius:36px;padding:40px 44px;box-shadow:0 0 60px #000'>
<div style='font-size:30px;color:#9fb3c8;letter-spacing:.08em'>DRAFT · NOT SENT · 2:41 AM</div>
<div style='margin-top:22px;background:#1f6feb;border-radius:30px 30px 6px 30px;padding:26px 34px;font-size:56px;font-weight:700;display:inline-block'>{html.escape(MSG)}</div></div>"""
    elif o == "card":
        b = f"""<div class='brand'>AAKHRI CALL</div><div style='position:absolute;left:80px;right:80px;bottom:330px'>
<div style='width:110px;height:10px;background:#e01e1e;margin-bottom:26px'></div>
<div class='ttl' style='font-size:190px;line-height:.9;letter-spacing:.04em;text-shadow:0 6px 30px #000'>{html.escape(s['name'])}</div>
<div style='font-size:44px;font-weight:600;color:#d6d6d6;margin-top:22px;letter-spacing:.06em;text-shadow:0 2px 10px #000'>{html.escape(s['tag'])}</div></div>"""
    elif o == "title":
        b = """<div style='position:absolute;top:640px;left:0;right:0;text-align:center'>
<div class='ttl' style='font-size:210px;line-height:.92;letter-spacing:.03em;text-shadow:0 0 50px #ff000088,0 8px 30px #000'>AAKHRI<br><span style='color:#ff2d2d'>CALL</span></div>
<div style='font-family:"Noto Nastaliq Urdu";font-size:84px;line-height:2.1;color:#fff;text-shadow:0 4px 20px #000'>آخری کال</div>
<div style='width:420px;height:6px;background:#e01e1e;margin:10px auto 0'></div></div>"""
    elif o == "release":
        b = """<div class='brand'>AAKHRI CALL</div><div style='position:absolute;top:720px;left:0;right:0;text-align:center'>
<div style='font-size:46px;letter-spacing:.4em;color:#d6d6d6;font-weight:600'>EPISODE 1</div>
<div class='ttl' style='font-size:200px;line-height:1;margin-top:10px;text-shadow:0 8px 40px #000'>1 JANUARY</div>
<div style='font-size:44px;color:#ddd;margin-top:26px'>Raat 2:13 se shuru hogi kahani…</div></div>"""
    elif o == "end":
        b = """<div style='position:absolute;top:600px;left:60px;right:60px;text-align:center'>
<div class='ttl' style='font-size:150px;color:#ff2d2d;text-shadow:0 0 40px #ff000077'>2027</div>
<div style='font-size:60px;font-weight:700;line-height:1.3;margin-top:10px;text-shadow:0 4px 20px #000'>ki sab se<br><span class='ttl' style='font-size:118px;letter-spacing:.05em'>SUSPENSEFUL</span><br>kahani</div>
<div style='width:300px;height:6px;background:#e01e1e;margin:44px auto'></div>
<div style='font-size:54px;font-weight:600;color:#fff;text-shadow:0 4px 20px #000'>Mushtari ke saath<br>jude rahiye</div>
<div class='ttl' style='font-size:58px;letter-spacing:.3em;margin-top:60px;color:#ffffffcc'>AAKHRI CALL</div></div>"""
    return page(b + cap)
jobs = []
for k, s in enumerate(segs):
    p = os.path.join(wd, f"o{k}.html"); open(p, "w", encoding="utf-8").write(overlay(s)); jobs.append([p, os.path.join(wd, f"o{k}.png")])
jf = os.path.join(wd, "jobs.json"); json.dump(jobs, open(jf, "w"))
js = """const {chromium}=require('playwright');const jobs=require(process.argv[2]);(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [h,o] of jobs){await p.goto('file://'+h);await p.waitForTimeout(200);
await p.screenshot({path:o,omitBackground:true});}await b.close();})();"""
open(os.path.join(wd, "shot.js"), "w").write(js); subprocess.run(["node", os.path.join(wd, "shot.js"), jf], check=True)

# 3. one clip per segment: dark grade + grain + slow push, overlay fades in
parts = []
for k, s in enumerate(segs):
    d = s["_d"]; n = max(2, int(d * 30)); o = os.path.join(wd, f"s{k}.mp4"); ov = os.path.join(wd, f"o{k}.png")
    if s.get("img"):
        z = "1.0+0.07*on/%d" % n if k % 2 == 0 else "1.07-0.07*on/%d" % n
        src = ["-loop", "1", "-t", f"{d:.2f}", "-i", os.path.join(pics, s["img"] + ".png")]
        bg = (f"[0]scale=1188:2112,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
              "eq=brightness=-0.07:contrast=1.18:saturation=0.7,colorbalance=bs=0.12:bm=0.04:rh=0.03,vignette=PI/4,noise=alls=10:allf=t,setsar=1[bg]")
    else:
        src = ["-f", "lavfi", "-t", f"{d:.2f}", "-i", "color=c=black:s=1080x1920:r=30"]; bg = "[0]noise=alls=6:allf=t,setsar=1[bg]"
    fin = 0.25 if s.get("ov") in ("card", "msg", "call") else 0.0
    fc = bg + f";[1]format=rgba,fade=in:st={fin}:d=0.35:alpha=1[ov];[bg][ov]overlay=0:0,fade=in:d=0.12,fade=out:st={max(0, d - 0.12):.2f}:d=0.12,format=yuv420p"
    run(*src, "-loop", "1", "-t", f"{d:.2f}", "-i", ov, "-filter_complex", fc, "-t", f"{d:.2f}", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", o)
    parts.append(o)
CD = int(ep.get("countdown", 0)); cdp = []
for i in range(CD, 0, -1):
    h = os.path.join(wd, f"cd{i}.html"); png = os.path.join(wd, f"cd{i}.png")
    open(h, "w", encoding="utf-8").write(page(f"""<div style='position:absolute;inset:0;background:#000'></div>
<svg style='position:absolute;left:190px;top:610px' width='700' height='700'><circle cx='350' cy='350' r='330' fill='none' stroke='#ffffff22' stroke-width='6'/>
<circle cx='350' cy='350' r='330' fill='none' stroke='#e01e1e' stroke-width='10' stroke-dasharray='{2073*i/CD:.0f} 2073' transform='rotate(-90 350 350)'/>
<line x1='0' y1='350' x2='700' y2='350' stroke='#ffffff18' stroke-width='3'/><line x1='350' y1='0' x2='350' y2='700' stroke='#ffffff18' stroke-width='3'/></svg>
<div class='ttl' style='position:absolute;top:610px;left:0;right:0;height:700px;display:flex;align-items:center;justify-content:center;font-size:420px;color:#fff;text-shadow:0 0 60px #ff000099'>{i}</div>
<div class='brand' style='top:auto;bottom:330px'>AAKHRI CALL</div>"""))
    cdp.append([h, png])
if cdp:
    json.dump(cdp, open(jf, "w")); subprocess.run(["node", os.path.join(wd, "shot.js"), jf], check=True)
    for i, (h, png) in zip(range(CD, 0, -1), cdp):
        o = os.path.join(wd, f"c{i}.mp4")
        run("-loop", "1", "-t", "1", "-i", png, "-vf", "noise=alls=8:allf=t,fade=out:st=0.85:d=0.15,format=yuv420p,setsar=1", "-t", "1", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", o)
        parts.insert(CD - i, o)
lst = os.path.join(wd, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
vid = os.path.join(wd, "v.mp4"); run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid)

# 4. sound: voice + sfx at segment starts, suspense music under all (ducked a little under the voice)
st, t = [], float(CD)
for s in segs: st.append(t); t += s["_d"]
total = t; ins, fc, labels = [], [], []
def add(f, at, vol, label):
    i = len(ins) // 2; ins.extend(["-i", f]); ms = int(at * 1000)
    fc.append(f"[{i}:a]volume={vol},adelay={ms}|{ms},aformat=channel_layouts=stereo[{label}]"); labels.append(f"[{label}]")
for k, s in enumerate(segs):
    if s.get("text"): add(os.path.join(wd, f"v{k}.mp3"), st[k] + 0.3, 1.0, f"v{k}")
    for j, name in enumerate(s.get("sfx", [])):
        f = ce.sfx(name, s["_d"])
        if f: add(f, st[k], 0.55, f"x{k}_{j}")
        else: print("  no free sound for", name, flush=True)
for i in range(CD):
    f = ce.sfx("soft suspense hit", 1)
    if f: add(f, i, 0.45, f"cd{i}")
mus = os.path.join(AUTO, "assets", "music", ep["music"] + ".mp3"); i = len(ins) // 2; ins += ["-stream_loop", "-1", "-i", mus]
fc.append(f"[{i}:a]volume={ep['music_volume']},atrim=0:{total:.2f},afade=t=in:d=1.5,afade=t=out:st={total - 2.5:.2f}:d=2.5,aformat=channel_layouts=stereo[mu]"); labels.append("[mu]")
fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=0:{total:.2f},alimiter=limit=0.95[mx]")
aud = os.path.join(wd, "a.m4a"); run(*ins, "-filter_complex", ";".join(fc), "-map", "[mx]", "-c:a", "aac", "-b:a", "192k", aud)
os.makedirs(os.path.dirname(out), exist_ok=True)
run("-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", out)
print("OK", out, round(dur(out), 1), flush=True)
