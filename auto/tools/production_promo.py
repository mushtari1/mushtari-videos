"""Mushtari Production promo: the pamphlet's 3 steps (Script -> Animation -> Final video) shown with one of our own stories.
User 2026-12-27: "ye jo 1 2 3 likha hai pamphlet ke andar, ye hamari koi recent kahani mein se uthao aur sample ke taur par lagao,
aur ek video ke andar banao". Voice = Laksh through cinema_engine.voice (VOICE LOCK). Render-only: never posts.
  cd auto && python3 tools/production_promo.py production/P001-kaise-banti-hai.json ../production/P001-kaise-banti-hai.mp4"""
import html, json, os, subprocess, sys, shutil
AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, AUTO)
import cinema_engine as ce
ep = json.load(open(sys.argv[1], encoding="utf-8")); out = os.path.abspath(sys.argv[2]); os.chdir(AUTO)
wd = os.path.join(AUTO, "cache", "production", ep["id"]); os.makedirs(wd, exist_ok=True)
sm = ep["sample"]; story = json.load(open(sm["script"], encoding="utf-8"))
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def run(*a): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)

# 1. voice (one file per scene, v<k>.mp3, so talaffuz_check can read them)
vd = []
for k, s in enumerate(ep["scenes"]):
    f = os.path.join(wd, f"v{k}.mp3"); ce.voice(s["text"], f, "narrator"); vd.append(dur(f))
print("voice", [round(x, 1) for x in vd], flush=True)

# 2. cards as HTML -> PNG (Playwright), same look as the pamphlet
CSS = """*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;font-family:Poppins,sans-serif;color:#f3ead8;overflow:hidden;
background:radial-gradient(120% 55% at 50% 0%,#1d2f52 0%,#0b1424 62%)}.fr{position:absolute;inset:34px;border:2px solid #c9a24a66;border-radius:40px}
.hd{position:absolute;top:120px;left:0;right:0;text-align:center}.num{display:inline-flex;width:150px;height:150px;border-radius:50%;background:#e3bd62;color:#0b1424;
font-size:96px;font-weight:800;align-items:center;justify-content:center}.ht{font-size:74px;font-weight:800;color:#fff;margin-top:18px;letter-spacing:.02em}
.hs{font-size:34px;color:#e3bd62;font-weight:600;margin-top:4px}.brand{position:absolute;bottom:70px;left:0;right:0;text-align:center;font-size:26px;letter-spacing:.3em;color:#c9a24a;font-weight:600}
.ur{font-family:'Noto Nastaliq Urdu';direction:rtl}"""
def page(body, transparent=False):
    bg = "body{background:transparent!important}" if transparent else ""
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}{bg}</style></head><body>{body}</body></html>"
def header(n, t, sub): return f"<div class='fr'></div><div class='hd'><div class='num'>{n}</div><div class='ht'>{t}</div><div class='hs'>{sub}</div></div>"
BR = "<div class='brand'>MUSHTARI PRODUCTION</div>"
cards = {}
cards["intro"] = page(f"""<div class='fr'></div><div style='position:absolute;top:470px;left:0;right:0;text-align:center'>
<div style='font-size:30px;letter-spacing:.42em;color:#c9a24a;font-weight:600'>VIDEO · CARTOON · DRAMA · ADS</div>
<div style='font-size:118px;font-weight:800;line-height:1.02;color:#fff;margin-top:30px'>MUSHTARI<br><span style='color:#e3bd62'>PRODUCTION</span></div>
<div class='ur' style='font-size:64px;color:#e3bd62;line-height:2.1;margin-top:10px'>مشتری پروڈکشن</div>
<div style='font-size:44px;font-weight:600'>Aap ki kahani, <b style='color:#e3bd62'>hamari video</b></div>
<div style='display:flex;justify-content:center;gap:26px;margin-top:80px'>""" + "".join(
    f"<div style='border:2px solid #c9a24a99;border-radius:26px;padding:22px 30px;font-size:34px;font-weight:700'><span style='color:#e3bd62'>{n}</span> {t}</div>"
    for n, t in ((1, "Script"), (2, "Animation"), (3, "Final Video"))) + "</div></div>")
lines = [story["scenes"][i]["roman"] for i in sm["script_lines"]]
for r in range(1, len(lines) + 1):
    rows = "".join(f"<div style='margin-bottom:34px;opacity:{1 if j < r else 0}'><div style='font-size:28px;color:#9b7a2e;font-weight:700;letter-spacing:.12em'>SCENE {sm['script_lines'][j] + 1}</div>"
                   f"<div style='font-size:46px;line-height:1.35;color:#1d1a14;font-weight:600'>{html.escape(t)}</div></div>" for j, t in enumerate(lines))
    cards[f"script{r}"] = page(header(1, "SCRIPT", "Pehle kahani likhi jati hai") + f"""<div style='position:absolute;top:560px;left:90px;right:90px;bottom:500px;
background:#f6efdf;border-radius:26px;padding:46px 50px;box-shadow:0 20px 60px #0008'><div style='font-size:40px;font-weight:800;color:#0b1424;margin-bottom:28px'>
"Ghalti ke Paise" &middot; Script</div>{rows}</div>""" + BR)
for j, i in enumerate(sm["pics"]):
    src = "file://" + os.path.join(AUTO, sm["cache"], f"i{i}.png")
    cards[f"anim{j}"] = page(header(2, "ANIMATION", "Har scene ki alag tasveer") + f"""<div style='position:absolute;top:560px;left:150px;right:150px;height:900px;
border-radius:30px;overflow:hidden;border:3px solid #e3bd62;box-shadow:0 20px 60px #0009'><img src='{src}' style='width:100%;height:100%;object-fit:cover'></div>
<div style='position:absolute;top:590px;left:180px;background:#0b1424dd;color:#e3bd62;border-radius:40px;padding:10px 26px;font-size:30px;font-weight:700'>SCENE {i + 1}</div>""")
cards["final"] = page(header(3, "FINAL VIDEO", "Awaaz, music aur subtitles ke saath") + """<div style='position:absolute;top:548px;left:262px;width:556px;height:988px;
border-radius:36px;border:6px solid #e3bd62;box-shadow:0 20px 70px #000a'></div>""" + BR)
ch = [("Mushtari Cartoons", "@mushtaricartoon"), ("Mushtari Neki", "@mushtarieneki"), ("Afroz Merchant", "@afrozmerchant"), ("Mushtari Gems", "@mushtarigems"),
      ("Mushtari Wafa", "@mushtariewafa"), ("Mushtari Trader", "@ushtaritrader"), ("Mushtari Perfume", "@mushtariperfume"), ("Mushtari Fancy Lights", "@mushtarifancylights")]
cards["outro"] = page(f"""<div class='fr'></div><div style='position:absolute;top:250px;left:80px;right:80px;text-align:center'>
<div style='font-size:96px;font-weight:800;color:#fff;line-height:1.05'>Apni video<br><span style='color:#e3bd62'>banwayein</span></div>
<div style='margin-top:60px;background:linear-gradient(90deg,#c9a24a,#f0d48a,#c9a24a);color:#0b1424;border-radius:30px;padding:36px 20px'>
<div style='font-size:34px;font-weight:700'>Email karein</div><div style='font-size:52px;font-weight:800;margin-top:6px'>{ep['email']}</div></div>
<div style='font-size:34px;color:#e3bd62;font-weight:700;letter-spacing:.08em;margin-top:70px'>HAMARE CHANNELS</div>
<div style='display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:24px'>""" + "".join(
    f"<div style='border:2px solid #c9a24a88;border-radius:20px;padding:16px 8px'><div style='font-size:30px;font-weight:700'>{n}</div><div style='font-size:28px;color:#e3bd62'>{h}</div></div>" for n, h in ch)
    + "</div><div style='font-size:30px;color:#c9bfa9;margin-top:22px'>Instagram · YouTube · Facebook</div></div>")
for k, s in enumerate(ep["scenes"]):  # Roman Urdu caption strips (transparent)
    cards[f"cap{k}"] = page(f"""<div style='position:absolute;left:70px;right:70px;bottom:150px;text-align:center'>
<span style='display:inline;background:#000c;box-decoration-break:clone;-webkit-box-decoration-break:clone;padding:8px 22px;border-radius:14px;font-size:44px;
font-weight:700;line-height:1.75;color:#fff'>{html.escape(s['roman'])}</span></div>""", True)
hd = os.path.join(wd, "html"); os.makedirs(hd, exist_ok=True); jobs = []
for n, h in cards.items():
    p = os.path.join(hd, n + ".html"); open(p, "w", encoding="utf-8").write(h); jobs.append([p, os.path.join(wd, n + ".png"), n.startswith("cap")])
jf = os.path.join(wd, "jobs.json"); json.dump(jobs, open(jf, "w"))
js = """const {chromium}=require('playwright');const jobs=require(process.argv[2]);(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [h,o,t] of jobs){await p.goto('file://'+h);await p.waitForTimeout(250);
await p.screenshot({path:o,omitBackground:t});}await b.close();})();"""
open(os.path.join(wd, "shot.js"), "w").write(js); subprocess.run(["node", os.path.join(wd, "shot.js"), jf], check=True)
print("cards ok", flush=True)

# 3. one silent clip per part, then join
PAD = 0.7; segs = []; V = lambda k: vd[k] + PAD
def still(png, d, o, cap=None, z=True):
    vf = "scale=1080:1920,fps=30" + (",zoompan=z='1+0.03*on/%d':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30" % int(d * 30) if z else "")
    if cap: run("-loop", "1", "-t", f"{d:.2f}", "-i", png, "-loop", "1", "-t", f"{d:.2f}", "-i", cap, "-filter_complex", f"[0]{vf}[a];[1]scale=1080:1920[c];[a][c]overlay=0:0,format=yuv420p", "-r", "30", "-c:v", "libx264", "-crf", "19", o)
    else: run("-loop", "1", "-t", f"{d:.2f}", "-i", png, "-vf", vf + ",format=yuv420p", "-r", "30", "-c:v", "libx264", "-crf", "19", o)
C = lambda n: os.path.join(wd, n + ".png")
o = os.path.join(wd, "s0.mp4"); still(C("intro"), V(0), o, C("cap0")); segs.append(o)
# script: lines appear one by one
n = len(lines); each = V(1) / n; parts = []
for r in range(1, n + 1):
    o = os.path.join(wd, f"s1_{r}.mp4"); still(C(f"script{r}"), each, o, C("cap1"), z=False); parts.append(o)
o = os.path.join(wd, "s1.mp4"); lst = os.path.join(wd, "l1.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", o); segs.append(o)
# animation: pictures one after another
m = len(sm["pics"]); each = V(2) / m; parts = []
for j in range(m):
    o = os.path.join(wd, f"s2_{j}.mp4"); still(C(f"anim{j}"), each, o, C("cap2")); parts.append(o)
o = os.path.join(wd, "s2.mp4"); lst = os.path.join(wd, "l2.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", o); segs.append(o)
# final: the real F008 video inside the frame; caption only while the voice speaks
fd = V(3) + sm["clip_len"]; o = os.path.join(wd, "s3.mp4")
run("-loop", "1", "-t", f"{fd:.2f}", "-i", C("final"), "-ss", str(sm["clip_start"]), "-t", f"{fd:.2f}", "-i", sm["final"], "-loop", "1", "-t", f"{fd:.2f}", "-i", C("cap3"),
    "-filter_complex", f"[1:v]scale=544:-2,setsar=1[v];[0][v]overlay=268:554[a];[2]scale=1080:1920[c];[a][c]overlay=0:0:enable='lt(t,{V(3):.2f})',fps=30,format=yuv420p",
    "-t", f"{fd:.2f}", "-an", "-r", "30", "-c:v", "libx264", "-crf", "19", o); segs.append(o)
o = os.path.join(wd, "s4.mp4"); still(C("outro"), V(4) + 2.0, o, C("cap4")); segs.append(o)
lst = os.path.join(wd, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in segs))
vid = os.path.join(wd, "v.mp4"); run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid)

# 4. sound: voice lines at their part starts, the F008 clip's own sound after line 4, soft music under all
starts = [0.0]; durs = [V(0), V(1), V(2), fd, V(4) + 2.0]
for d in durs[:-1]: starts.append(starts[-1] + d)
total = sum(durs); ins = []; fc = []
for k in range(5):
    ins += ["-i", os.path.join(wd, f"v{k}.mp3")]; fc.append(f"[{k}:a]adelay={int((starts[k] + 0.25) * 1000)}|{int((starts[k] + 0.25) * 1000)},aformat=channel_layouts=stereo[a{k}]")
ins += ["-ss", str(sm["clip_start"] + V(3)), "-t", str(sm["clip_len"]), "-i", sm["final"]]
cs = int((starts[3] + V(3)) * 1000); fc.append(f"[5:a]afade=t=in:d=0.4,afade=t=out:st={sm['clip_len'] - 0.6}:d=0.6,adelay={cs}|{cs},aformat=channel_layouts=stereo[clip]")
mus = os.path.join(AUTO, "assets", "music", ep["music"] + ".mp3"); ins += ["-stream_loop", "-1", "-i", mus]
fc.append(f"[6:a]volume=0.12,atrim=0:{total:.2f},volume='if(between(t,{starts[3] + V(3):.2f},{starts[3] + fd:.2f}),0.25,1)':eval=frame,afade=t=out:st={total - 2:.2f}:d=2,aformat=channel_layouts=stereo[mu]")
fc.append("[a0][a1][a2][a3][a4][clip][mu]amix=inputs=7:normalize=0:duration=longest[mx]")
aud = os.path.join(wd, "a.m4a"); run(*ins, "-filter_complex", ";".join(fc), "-map", "[mx]", "-t", f"{total:.2f}", "-c:a", "aac", "-b:a", "160k", aud)
os.makedirs(os.path.dirname(out), exist_ok=True)
run("-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", out)
print("OK", out, round(dur(out), 1), flush=True)
