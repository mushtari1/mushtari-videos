"""Mushtari Perfume packaging videos: the printed box (same artwork as build_boxes.py) turning in 3D,
then shown beside the REAL bottle photo. No AI, no voice, no credits: HTML frames via Playwright + ffmpeg.
Run: python3 branding/build_box_videos.py  ->  branding/out/box-videos/Mushtari-Perfume-Packaging.mp4 (one video, all 9)
1080x1920, 30 fps: intro 4.5 s + 8 s per perfume + outro 5 s. Music: auto/assets/music/perfume_lux.mp3. No prices ("Price: DM karein"), no notes."""
import os, sys, json, subprocess, shutil, base64
sys.path.insert(0, os.path.dirname(__file__))
import build_boxes as B

R = B.R; OUT = f"{R}/branding/out/box-videos"; TMP = "/tmp/claude-0/s/466858583335/scratchpad/boxvid"
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
FPS, SEC, ISEC, OSEC = 30, 8, 4.5, 5
MUSIC = f"{R}/auto/assets/music/perfume_lux.mp3"
W, D, H = B.W, B.D, B.H

def bottle(k): return "data:image/jpeg;base64," + base64.b64encode(open(f"{R}/branding/assets/perfume/{k}.jpg", "rb").read()).decode()

def page(k, n, mood, story, ac):
    face = lambda cls, w, h, tf, html, bg="": (f'<div class="pn {cls} f" data-n="{tf[1]}" style="left:50%;top:50%;width:{w}mm;height:{h}mm;'
                                               f'margin:-{h/2}mm 0 0 -{w/2}mm;transform:{tf[0]};{bg}">{html}<div class="sh"></div></div>')
    faces = "".join([
        face("", W, H, (f"translateZ({D/2}mm)", 0), B.front(k, n, mood, ac) + '<div class="shine" id="shine"></div>'),
        face("", D, H, (f"rotateY(90deg) translateZ({W/2}mm)", 90), B.side_b()),
        face("", W, H, (f"rotateY(180deg) translateZ({D/2}mm)", 180), B.back(n, story, ac)),
        face("", D, H, (f"rotateY(-90deg) translateZ({W/2}mm)", 270), B.side_a(n, ac)),
        face("plain", W, D, (f"rotateX(90deg) translateZ({H/2}mm)", -1), B.flap_top(), "background:linear-gradient(#1d170e,#0b0906);"),
        face("plain", W, D, (f"rotateX(-90deg) translateZ({H/2}mm)", -2), ""),
    ])
    dots = "".join(f'<i style="left:{(i*137)%1080}px;top:{(i*263)%1920}px;--d:{(i%7)*.13:.2f}"></i>' for i in range(46))
    fs = 120 if len(n) <= 6 else (96 if len(n) <= 10 else 74)
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">{B.FONTS}<style>{B.CSS}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;--ac:{ac};
 background:radial-gradient(55% 38% at 50% 46%,color-mix(in srgb,{ac} 55%,#2a2010) 0%,color-mix(in srgb,{ac} 14%,#0d0a06) 55%,#050403 100%)}}
#floor{{position:absolute;left:0;right:0;top:1430px;bottom:0;background:linear-gradient(180deg,rgba(0,0,0,0) 0%,rgba(0,0,0,.55) 30%,#030202 100%)}}
#beam{{position:absolute;left:190px;top:-100px;width:700px;height:1700px;background:linear-gradient(180deg,rgba(255,236,190,.16),rgba(255,236,190,0) 85%);clip-path:polygon(38% 0,62% 0,100% 100%,0 100%);filter:blur(18px)}}
.shine{{position:absolute;inset:0;background:linear-gradient(105deg,transparent 35%,rgba(255,244,214,.38) 48%,rgba(255,244,214,.08) 56%,transparent 66%);transform:translateX(-120%);pointer-events:none}}
#dots i{{position:absolute;width:4px;height:4px;border-radius:50%;background:#f3d27e;opacity:0;box-shadow:0 0 10px #f3d27e}}
#stage{{position:absolute;left:540px;top:950px;width:0;height:0;perspective:2600px}}
#box{{position:absolute;left:0;top:0;transform-style:preserve-3d}}
.f{{position:absolute;backface-visibility:hidden;-webkit-backface-visibility:hidden}}
.sh{{position:absolute;inset:0;background:#000;opacity:0;pointer-events:none}}
#gl{{position:absolute;left:540px;top:1470px;width:560px;height:70px;margin-left:-280px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.75),transparent)}}
#top{{position:absolute;top:110px;left:0;right:0;text-align:center}}
#nm{{position:absolute;top:1600px;left:0;right:0;text-align:center}}
#bt{{position:absolute;right:70px;top:540px;width:500px;height:500px;border-radius:26px;overflow:hidden;opacity:0;
 box-shadow:0 0 0 3px #c9a04a,0 40px 60px rgba(0,0,0,.7)}}
#bt img{{width:100%;height:100%;object-fit:cover}}
#info{{position:absolute;left:0;right:0;top:1270px;text-align:center;opacity:0}}
.pill{{display:inline-block;border:2px solid #c9a04a;border-radius:40px;padding:12px 34px;font-size:30px;color:#efe6d2;letter-spacing:.06em}}
</style></head><body>
<div id="beam"></div><div id="floor"></div><div id="dots">{dots}</div>
<div id="top"><div class="word gold" style="font-size:54px">MUSHTARI</div><div class="small" style="font-size:24px;margin-top:14px;letter-spacing:.5em">PERFUME · PACKAGING</div></div>
<div id="gl"></div>
<div id="stage"><div id="box">{faces}</div></div>
<div id="bt"><img src="{bottle(k)}"></div>
<div id="nm"><div class="nm gold" style="font-size:{fs}px">{n}</div><div class="mood" style="font-size:46px;margin-top:10px">{mood}</div></div>
<div id="info"><div class="nm gold" style="font-size:{fs}px">{n}</div>
 <div class="mood" style="font-size:44px;margin:12px 0 30px">{mood}</div>
 <div class="pill">Box + Bottle · Eau de Parfum · 100 ml</div></div>
<script>
const MM=96/25.4, ez=x=>x<0?0:x>1?1:x*x*(3-2*x), lerp=(a,b,x)=>a+(b-a)*x;
window.setT=function(t){{
  const a=ez((t-0.2)/4.9);                       // full turn 0.2s -> 5.1s
  const ry=-28+388*a;                             // ends at 0deg+ (front, slight angle)
  const b=ez((t-5.1)/0.9);                        // move left + shrink for the bottle reveal
  const sc=lerp(1.95,1.4,b), x=lerp(0,-250,b), y=lerp(0,-150,b)+Math.sin(t*1.6)*8;
  const rx=-12, fin=lerp(ry,-18,b);
  document.getElementById('box').style.transform=`translate(${{x}}px,${{y}}px) scale(${{sc}}) rotateX(${{rx}}deg) rotateY(${{fin}}deg)`;
  document.querySelectorAll('.f').forEach(f=>{{const nn=+f.dataset.n, sh=f.querySelector('.sh');
    if(nn<0){{sh.style.opacity=nn==-1?0.15:0.6;return;}}
    const c=Math.cos((nn+fin)*Math.PI/180); sh.style.opacity=(0.62*(1-Math.max(0,c))).toFixed(3);}});
  const g=document.getElementById('gl'); g.style.transform=`translate(${{x}}px,${{lerp(0,-180,b)}}px) scale(${{lerp(1,.7,b)}})`;
  const sh=document.getElementById('shine'); sh.style.transform=`translateX(${{lerp(-120,120,ez((t-6.0)/1.1))}}%)`;
  document.getElementById('top').style.opacity=1;
  const nm=document.getElementById('nm'); nm.style.opacity=Math.min(ez((t-0.5)/0.7),1-ez((t-4.9)/0.4));
  nm.style.transform=`translateY(${{lerp(30,0,ez((t-0.5)/0.7))}}px)`;
  const bt=document.getElementById('bt'); bt.style.opacity=ez((t-5.5)/0.8); bt.style.transform=`translateX(${{lerp(80,0,ez((t-5.5)/0.8))}}px)`;
  const inf=document.getElementById('info'); inf.style.opacity=ez((t-5.8)/0.8); inf.style.transform=`translateY(${{lerp(40,0,ez((t-5.8)/0.8))}}px)`;
  document.querySelectorAll('#dots i').forEach((d,i)=>{{const ph=(t*0.35+(+d.style.getPropertyValue('--d'))+i*0.071)%1;
    d.style.opacity=(Math.sin(ph*Math.PI)*0.55).toFixed(2); d.style.transform=`translateY(${{-ph*120}}px)`;}});
  document.body.style.filter=`brightness(${{Math.min(ez(t/0.35),1-ez((t-7.65)/0.35))}})`;
}};
</script></body></html>'''

def b64png(p): return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()

def shell(body, script):
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8">{B.FONTS}<style>{B.CSS}'
            'body{width:1080px;height:1920px;overflow:hidden;position:relative;'
            'background:radial-gradient(60% 40% at 50% 48%,#3a2c14 0%,#120d07 60%,#050403 100%)}'
            '.c2{position:absolute;left:0;right:0;text-align:center}'
            '.pill{display:inline-block;border:2px solid #c9a04a;border-radius:40px;padding:14px 40px;font-size:34px;color:#efe6d2;letter-spacing:.06em}'
            f'</style></head><body>{body}<script>const ez=x=>x<0?0:x>1?1:x*x*(3-2*x),lerp=(a,b,x)=>a+(b-a)*x;window.setT=function(t){{{script}}};</script></body></html>')

def intro():
    img = b64png(f"{R}/branding/out/boxes/all-boxes-mockup.png")
    body = (f'<div class="c2" id="t1" style="top:250px"><div class="word gold" style="font-size:78px">MUSHTARI</div>'
            '<div class="small" style="font-size:30px;margin-top:18px;letter-spacing:.6em">PERFUME</div></div>'
            f'<div id="im" style="position:absolute;left:-60px;top:640px;width:1200px;height:746px;background:url({img}) center/cover;'
            '-webkit-mask-image:radial-gradient(75% 70% at 50% 52%,#000 62%,transparent 100%)"></div>'
            '<div class="c2" id="t2" style="top:1470px"><div class="nm gold" style="font-size:66px">Packaging Collection</div>'
            '<div class="mood" style="font-size:46px;color:#e8be5c;margin-top:16px">9 Fragrances · Har Trader Ka, Har Mood</div></div>')
    js = ("document.getElementById('t1').style.opacity=ez(t/0.9);document.getElementById('t1').style.transform=`translateY(${lerp(-30,0,ez(t/0.9))}px)`;"
          "const im=document.getElementById('im');im.style.opacity=ez((t-0.3)/0.9);im.style.transform=`scale(${lerp(1.0,1.1,t/4.5)})`;"
          "document.getElementById('t2').style.opacity=ez((t-1.0)/0.8);document.getElementById('t2').style.transform=`translateY(${lerp(30,0,ez((t-1.0)/0.8))}px)`;"
          "document.body.style.filter=`brightness(${1-ez((t-4.15)/0.35)})`;")
    return shell(body, js)

def outro():
    logo = B.LOGO; qr = B.QR
    body = (f'<div class="c2" id="o1" style="top:230px"><img src="{logo}" style="width:230px;height:230px;border-radius:50%;box-shadow:0 0 0 5px #c9a04a,0 0 60px rgba(240,200,103,.35)"></div>'
            '<div class="c2" id="o2" style="top:540px"><div class="word gold" style="font-size:70px">MUSHTARI</div>'
            '<div class="small" style="font-size:28px;margin-top:16px;letter-spacing:.6em">PERFUME</div>'
            '<div class="mood" style="font-size:54px;color:#e8be5c;margin-top:40px">Har Trader Ka, Har Mood</div></div>'
            '<div class="c2" id="o3" style="top:900px"><div class="pill">Price: DM karein</div>'
            '<div style="font-size:40px;color:#efe6d2;margin-top:50px;letter-spacing:.04em">WhatsApp 0325-1556666</div>'
            '<div style="font-size:36px;color:#cdbf9c;margin-top:16px">mushtariperfume.com</div>'
            '<div style="font-size:36px;color:#cdbf9c;margin-top:10px">Instagram @mushtariperfume</div>'
            f'<img src="{qr}" style="width:230px;margin-top:50px;background:#fff;padding:10px;border-radius:14px"></div>')
    js = ("[['o1',0],['o2',0.4],['o3',0.9]].forEach(([id,d])=>{const e=document.getElementById(id);e.style.opacity=ez((t-d)/0.8);"
          "e.style.transform=`translateY(${lerp(30,0,ez((t-d)/0.8))}px)`;});document.body.style.filter=`brightness(${1-ez((t-4.5)/0.5)})`;")
    return shell(body, js)

JS = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
for(const j of jobs){const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 await p.goto('file://'+j.html,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
 for(let i=0;i<j.n;i++){await p.evaluate(t=>window.setT(t),i/j.fps);
  await p.screenshot({path:`${j.dir}/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});}
 await p.close();console.log('frames',j.key);}
await b.close();})();
"""

if __name__ == "__main__":
    # ONE video (user 2026-12-18): intro (all boxes) -> 9 perfumes (box turns, then real bottle) -> outro (contact)
    segs = [("intro", intro(), ISEC)] + [(k, page(k, n, mood, story, ac), SEC) for k, n, mood, story, ac in B.P] + [("outro", outro(), OSEC)]
    jobs = []
    for key, html, sec in segs:
        d = f"{TMP}/{key}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); open(f"{d}/p.html", "w").write(html)
        jobs.append(dict(key=key, html=f"{d}/p.html", dir=d, n=round(FPS * sec), fps=FPS))
    jf = f"{TMP}/jobs.json"; json.dump(jobs, open(jf, "w")); js = f"{TMP}/r.js"; open(js, "w").write(JS)
    subprocess.run(["node", js, jf], check=True, cwd="/tmp")
    lst = f"{TMP}/list.txt"
    open(lst, "w").write("".join(f"file '{j['dir']}/f{i:04d}.jpg'\nduration {1/FPS:.6f}\n" for j in jobs for i in range(j["n"])))
    tot = sum(j["n"] for j in jobs) / FPS; out = f"{OUT}/Mushtari-Perfume-Packaging.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-stream_loop", "-1", "-i", MUSIC,
                    "-filter_complex", f"[0:v]fps={FPS},format=yuv420p[v];[1:a]volume=0.85,afade=t=in:d=0.8,afade=t=out:st={tot-2.5}:d=2.5[a]",
                    "-map", "[v]", "-map", "[a]", "-t", f"{tot:.3f}", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print("OK", out, f"{tot:.1f}s")
