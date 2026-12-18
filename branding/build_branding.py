"""Visiting cards + letterheads for Mushtari Perfume and Mushtari Gem & Jewellers.
Edit BRANDS below, then:  python3 branding/build_branding.py
Writes print-ready PDFs (vector text) and PNG previews into branding/out/."""
import os, subprocess, json, base64
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)

YOUTUBE = ["@MUSHTARI287", "Afroz Merchant", "Mushtari Neki", "Mushtari-e-Wafa"]
BRANDS = {
 "perfume": dict(
    name="MUSHTARI PERFUME", tag="Har trader ka, har mood", sub="Luxury Eau de Parfum",
    person="Muhammad Afroz", role="Founder",
    phone="0325-1556666", web="mushtariperfume.com", ig="@mushtariperfume", fb=None, email="mushtariperfume@gmail.com",
    qr="qr-perfume.png", theme="black"),
 "gems": dict(
    name="MUSHTARI GEM &amp; JEWELLERS", tag="اصلی پتھر، بھروسے کے ساتھ", sub="Natural Gemstones · Diamonds · Fine Jewelry",
    person="Muhammad Afroz", role="Owner &amp; Gemologist",
    phone="0325-1556666", web="mushtarigemjewller.com", ig="@mushtarigems", fb="@MushtriGemstone", email="mushtrigemstone@gmail.com",
    qr="qr-gems.png", theme="green"),
 "lights": dict(
    name="MUSHTARI FANCY LIGHTS", tag="Roshni jo dil jeet le", sub="Chandeliers · LED · Wall &amp; Decor Lights",
    person="Muhammad Afroz", role="Owner",
    phone="0325-1556666", web="mushtarifancylight.com", ig="@mushtarifancylights", fb=None, email="mushtarifancylight@gmail.com",
    qr="qr-lights-web.png", theme="black"),
}

def b64(path, size=None):
    im = Image.open(path).convert("RGB")
    if size: im.thumbnail((size, size))
    tmp = os.path.join(OUT, "_tmp.jpg"); im.save(tmp, quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(open(tmp, "rb").read()).decode()
LOGO = b64(os.path.join(HERE, "assets", "perfume-logo.jpg"), 700)
GROUP = b64(os.path.join(HERE, "assets", "perfume-group.jpg"), 2000)
LIGHTPH = b64(os.path.join(HERE, "assets", "lights-chandelier.png"), 1400)
LLOGO = b64(os.path.join(HERE, "assets", "lights-logo.png"), 600)
GEMPH = b64(os.path.join(HERE, "assets", "gems-photo.png"), 2000)
def qr(name): return "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "assets", name), "rb").read()).decode()

ICON = {  # simple 24x24 line icons
 "phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
 "web": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
 "ig": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1"/>',
 "yt": '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="M10 9l5 3-5 3z" fill="currentColor"/>',
 "fb": '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
}
def ic(k): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICON[k]}</svg>'

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;800&family=Cormorant+Garamond:wght@600;700&family=Poppins:wght@300;400;500;600&family=Noto+Nastaliq+Urdu:wght@500&display=swap" rel="stylesheet">'
GEM_CSS = """.gem{--c:#d22;border-radius:50%;position:relative;flex-shrink:0;
 background:radial-gradient(circle at 32% 28%,rgba(255,255,255,.85) 0 6%,transparent 22%),
 conic-gradient(from 22deg,var(--c) 0 12.5%,color-mix(in srgb,var(--c),black 45%) 0 25%,color-mix(in srgb,var(--c),white 25%) 0 37.5%,
 color-mix(in srgb,var(--c),black 25%) 0 50%,var(--c) 0 62.5%,color-mix(in srgb,var(--c),black 50%) 0 75%,
 color-mix(in srgb,var(--c),white 35%) 0 87.5%,color-mix(in srgb,var(--c),black 30%) 0 100%);
 box-shadow:0 4px 10px rgba(0,0,0,.55),inset 0 0 0 2px rgba(255,255,255,.12),inset 0 -6px 10px rgba(0,0,0,.35)}
.gem::after{content:"";position:absolute;inset:24%;border-radius:50%;
 background:radial-gradient(circle at 40% 35%,color-mix(in srgb,var(--c),white 40%),var(--c) 60%,color-mix(in srgb,var(--c),black 40%));
 box-shadow:0 0 0 1px rgba(255,255,255,.18)}"""
def gems(sz, gap):
    return "".join(f'<div class="gem" style="--c:{c};width:{sz}px;height:{sz}px;margin:0 {gap}px"></div>' for c in ["#d1121b", "#1f4fd8", "#c98be0", "#f0a50e"])

def theme_css(t):
    if t == "black":
        return """--bg:radial-gradient(circle at 25% 30%,#2a2008 0%,#0b0906 55%,#050403 100%);--ink:#f3ead2;--muted:#bfae84;
        --gold:linear-gradient(180deg,#fff2c4 0%,#f0c867 40%,#b8862b 75%,#f3d27e 100%);--line:#c9a04a;--accent:#e8be5c;"""
    return """--bg:radial-gradient(circle at 25% 30%,#1e7a3c 0%,#0b3d1f 55%,#06240f 100%);--ink:#f4efe0;--muted:#cfe0cf;
        --gold:linear-gradient(180deg,#fff4c6 0%,#f6dc8a 35%,#d4a73a 70%,#a8781c 100%);--line:#d4a73a;--accent:#f6dc8a;"""

BASE_CSS = """*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%}
body{font-family:Poppins,sans-serif;color:var(--ink);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.goldtxt{background:var(--gold);-webkit-background-clip:text;background-clip:text;color:transparent}
svg{width:1em;height:1em;flex-shrink:0;color:var(--accent)}
""" + GEM_CSS

def contacts(b, yt=True):
    rows = [("phone", f'{b["phone"]} &nbsp;<span class="small">(Call / WhatsApp)</span>')] + ([("web", b["web"])] if b["web"] else []) + [("ig", b["ig"])]
    if b["fb"]: rows.append(("fb", b["fb"]))
    if yt: rows.append(("yt", " · ".join(YOUTUBE)))
    if b["email"]: rows.append(("mail", b["email"]))
    return rows

# ---------------- visiting card (3.5in x 2in) ----------------
def card_front(k, b):
    tag_cls = "urdu" if k == "gems" else "tag"
    if k == "perfume":
        return f"""<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>:root{{{theme_css(b['theme'])}}}{BASE_CSS}
@page{{size:3.5in 2in;margin:0}}
.c{{width:3.5in;height:2in;position:relative;overflow:hidden;background:#000 url({GROUP}) center 62%/cover}}
.c::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.92) 0%,rgba(0,0,0,.55) 24%,rgba(0,0,0,0) 40%,rgba(0,0,0,0) 72%,rgba(0,0,0,.9) 100%)}}
.c::before{{content:"";position:absolute;inset:.07in;border:1px solid var(--line);border-radius:6px;opacity:.85;z-index:3}}
.top{{position:absolute;z-index:2;left:.16in;right:.16in;top:.12in;display:flex;align-items:center;gap:.08in}}
.logo{{width:.46in;height:.46in;border-radius:50%;object-fit:cover;box-shadow:0 0 0 1.5px var(--line)}}
h1{{font-family:Cinzel,serif;font-weight:800;font-size:15px;letter-spacing:1.4px;line-height:1}}
.tag{{font-size:7px;color:#f3ead2;margin-top:2px;letter-spacing:.4px;text-shadow:0 0 4px #000,0 0 8px #000}}
.bot{{position:absolute;z-index:2;left:.18in;right:.18in;bottom:.13in;display:flex;justify-content:space-between;align-items:flex-end}}
.p{{font-family:'Cormorant Garamond',serif;font-weight:700;font-size:12px;line-height:1}}
.role{{font-size:6.4px;color:var(--accent);letter-spacing:1px;text-transform:uppercase;margin-top:2px}}
.sub{{font-size:6px;color:var(--muted);letter-spacing:.8px;text-transform:uppercase}}
</style></head><body><div class="c"><div class="top"><img class="logo" src="{LOGO}"><div><h1 class="goldtxt">{b['name']}</h1><div class="tag">{b['tag']}</div></div></div>
<div class="bot"><div><div class="p">{b['person']}</div><div class="role">{b['role']}</div></div><div class="sub">{b['sub']}</div></div></div></body></html>"""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>:root{{{theme_css(b['theme'])}}}{BASE_CSS}
@page{{size:3.5in 2in;margin:0}}
.c{{width:3.5in;height:2in;position:relative;overflow:hidden;background:{"#06240f" if k=="gems" else "#0b0906"} url({GEMPH if k=="gems" else LIGHTPH}) {"70% center/cover" if k=="gems" else "right 30%/62% auto no-repeat"};display:flex;align-items:center;padding:0 .22in}}
.c::after{{content:"";position:absolute;inset:0;background:{"linear-gradient(90deg,rgba(6,36,15,.97) 0%,rgba(6,36,15,.88) 38%,rgba(6,36,15,.15) 62%,rgba(6,36,15,0) 100%)" if k=="gems" else "linear-gradient(90deg,#0b0906 0%,#0b0906 40%,rgba(11,9,6,.85) 46%,rgba(11,9,6,.15) 64%,rgba(11,9,6,0) 100%)"}}}
.tag{{font-size:8px;color:var(--muted);margin-top:2px;letter-spacing:.4px}}
.em{{width:.5in;height:.5in;border-radius:50%;margin-bottom:5px;box-shadow:0 0 0 1px var(--line)}}
.c::before{{content:"";position:absolute;inset:.07in;border:1px solid var(--line);border-radius:6px;opacity:.85;z-index:3}}
.r{{position:relative;z-index:2;width:1.95in}}
h1{{font-family:Cinzel,serif;font-weight:800;font-size:13.5px;letter-spacing:1.2px;line-height:1.15}}
.urdu{{font-family:'Noto Nastaliq Urdu',serif;font-size:9px;color:var(--accent);margin-top:2px;direction:rtl;text-align:left}}
.sub{{font-size:6px;color:var(--muted);letter-spacing:.6px;text-transform:uppercase;margin-top:3px}}
.hr{{height:1px;background:var(--line);opacity:.7;margin:6px 0;width:1.6in}}
.p{{font-family:'Cormorant Garamond',serif;font-weight:700;font-size:12.5px}}
.role{{font-size:6.6px;color:var(--accent);letter-spacing:1px;text-transform:uppercase}}
</style></head><body><div class="c"><div class="r">{f'<img class="em" src="{LLOGO}">' if k=="lights" else ""}
<h1 class="goldtxt">{b['name']}</h1><div class="{tag_cls}">{b['tag']}</div><div class="sub">{b['sub']}</div>
<div class="hr"></div><div class="p">{b['person']}</div><div class="role">{b['role']}</div></div></div></body></html>"""

def card_back(k, b):
    rows = "".join(f'<div class="row">{ic(i)}<span>{t}</span></div>' for i, t in contacts(b))
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>:root{{{theme_css(b['theme'])}}}{BASE_CSS}
@page{{size:3.5in 2in;margin:0}}
.c{{width:3.5in;height:2in;background:var(--bg);position:relative;overflow:hidden;display:flex;align-items:center;padding:0 .2in;gap:.14in}}
.c::before{{content:"";position:absolute;inset:.07in;border:1px solid var(--line);border-radius:6px;opacity:.75}}
.l{{flex:1}}
h2{{font-family:Cinzel,serif;font-weight:800;font-size:10px;letter-spacing:1px;margin-bottom:6px}}
.row{{display:flex;align-items:center;gap:5px;font-size:7.4px;margin:3.2px 0;line-height:1.25}}
.row svg{{font-size:9px}}
.small{{font-size:6px;color:var(--muted)}}
.q{{text-align:center}}
.q img{{width:.82in;height:.82in;background:#fff;padding:3px;border-radius:4px;box-shadow:0 0 0 1px var(--line)}}
.q div{{font-size:6px;color:var(--muted);margin-top:3px;letter-spacing:.5px}}
</style></head><body><div class="c"><div class="l"><h2 class="goldtxt">{b['name']}</h2>{rows}</div>
<div class="q"><img src="{qr(b['qr'])}"><div>{"SCAN · VISIT WEBSITE" if b["web"] else "SCAN · WHATSAPP ORDER"}</div></div></div></body></html>"""

# ---------------- letterhead (A4) ----------------
def letterhead(k, b):
    emblem = {"perfume": f'<img class="logo" src="{LOGO}">', "lights": f'<img class="logo" src="{LLOGO}">'}.get(k, '')
    wm = '<img class="wm" src="' + {"perfume": GROUP, "gems": GEMPH, "lights": LIGHTPH}[k] + '">'
    hdbg = ("var(--bg)" if k != "gems" else
            f"linear-gradient(90deg,rgba(6,36,15,1) 0%,rgba(6,36,15,.97) 52%,rgba(6,36,15,.25) 66%,rgba(6,36,15,0) 80%),url({GEMPH}) right 42%/auto 150% no-repeat,#06240f")
    foot = "".join(f'<span>{ic(i)}{t}</span>' for i, t in contacts(b))
    tag_cls = "urdu" if k == "gems" else "tag"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>:root{{{theme_css(b['theme'])}}}{BASE_CSS}
@page{{size:A4;margin:0}}
.pg{{width:210mm;height:297mm;position:relative;background:#fffdf8;color:#2b2416;overflow:hidden}}
.hd{{background:{hdbg};color:var(--ink);height:{"46mm" if k=="gems" else "40mm"};display:flex;align-items:center;padding:0 16mm;gap:7mm;border-bottom:2.2mm solid transparent;
     border-image:linear-gradient(90deg,#a8781c,#f6dc8a,#a8781c) 1}}
.logo{{width:26mm;height:26mm;border-radius:50%;object-fit:cover;box-shadow:0 0 0 1.2mm var(--line)}}
.gemrow{{display:flex}}
h1{{font-family:Cinzel,serif;font-weight:800;font-size:{'27px' if k=='perfume' else '21px'};letter-spacing:2px;white-space:nowrap}}
.tag{{color:var(--muted);font-size:11px;letter-spacing:.5px;margin-top:1mm}}
.urdu{{font-family:'Noto Nastaliq Urdu',serif;color:var(--accent);font-size:13px;direction:rtl;text-align:left;margin-top:1mm}}
.sub{{color:var(--muted);font-size:8.5px;letter-spacing:1.4px;text-transform:uppercase;margin-top:1.5mm}}
.hr2{{white-space:nowrap;margin-left:auto;text-align:right;font-size:9px;color:var(--muted);line-height:1.6}}
.own{{margin-top:2mm;font-size:9.5px;color:var(--muted)}} .own b{{font-family:'Cormorant Garamond',serif;font-size:14px;color:var(--ink)}}
.hr2 b{{font-family:'Cormorant Garamond',serif;font-size:15px;color:var(--ink)}}
.meta{{display:flex;justify-content:space-between;padding:12mm 18mm 0;font-size:10.5px;color:#6b5a35}}
.meta span{{border-bottom:.3mm solid #cbb27a;min-width:50mm;display:inline-block}}
.wm{{position:absolute;left:0;top:52%;transform:translateY(-50%);width:210mm;height:auto;opacity:{ {"perfume": ".17", "gems": ".14", "lights": ".10"}[k] };-webkit-mask-image:linear-gradient(180deg,transparent 0%,#000 20%,#000 80%,transparent 100%);mask-image:linear-gradient(180deg,transparent 0%,#000 20%,#000 80%,transparent 100%)}}
.wmg{{display:flex;align-items:center;justify-content:center;width:auto;height:auto;border-radius:0;opacity:.07}}
.ft{{position:absolute;left:0;right:0;bottom:0;background:var(--bg);color:var(--ink);padding:5mm 14mm 5mm;border-top:1.4mm solid transparent;
     border-image:linear-gradient(90deg,#a8781c,#f6dc8a,#a8781c) 1}}
.ft .row{{display:flex;flex-wrap:wrap;justify-content:center;gap:2mm 7mm;font-size:9.6px}}
.ft span{{display:inline-flex;align-items:center;gap:1.6mm}}
.ft svg{{font-size:11px}}
.ft .cap{{text-align:center;font-family:Cinzel,serif;font-size:8px;letter-spacing:3px;color:var(--accent);margin-bottom:2.4mm}}
</style></head><body><div class="pg">
<div class="hd">{emblem}<div><h1 class="goldtxt">{b['name']}</h1><div class="{tag_cls}">{b['tag']}</div><div class="sub">{b['sub']}</div>{'' if k!='gems' else '<div class="own"><b>'+b['person']+'</b> &nbsp;·&nbsp; '+b['role']+'</div>'}</div>
{'<div class="hr2"><b>'+b['person']+'</b><br>'+b['role']+'</div>' if k!='gems' else ''}</div>
<div class="meta"><div>Ref: <span></span></div><div>Date: <span></span></div></div>
{wm}
<div class="ft"><div class="cap">{b['name']}</div><div class="row">{foot}</div></div>
</div></body></html>"""

jobs = []
for k, b in BRANDS.items():
    for kind, fn, w, h in [("card-front", card_front, "3.5in", "2in"), ("card-back", card_back, "3.5in", "2in"), ("letterhead", letterhead, "210mm", "297mm")]:
        p = os.path.join(OUT, f"{k}-{kind}.html"); open(p, "w", encoding="utf-8").write(fn(k, b)); jobs.append((p, w, h))
json.dump(jobs, open(os.path.join(OUT, "_jobs.json"), "w"))
js = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
for(const [p,w,h] of jobs){
  const isA4=w==='210mm'; const vw=isA4?794:336, vh=isA4?1123:192;
  const pg=await b.newPage({viewport:{width:vw,height:vh},deviceScaleFactor:isA4?2:6.25});
  await pg.goto('file://'+p,{waitUntil:'networkidle'}); await pg.evaluate(()=>document.fonts.ready); await pg.waitForTimeout(400);
  await pg.pdf({path:p.replace('.html','.pdf'),width:w,height:h,printBackground:true,pageRanges:'1'});
  await pg.screenshot({path:p.replace('.html','.png')}); await pg.close();}
await b.close();})();
"""
open(os.path.join(OUT, "_render.js"), "w").write(js)
subprocess.run(["node", os.path.join(OUT, "_render.js"), os.path.join(OUT, "_jobs.json")], check=True, cwd=OUT)
for f in ("_jobs.json", "_render.js", "_tmp.jpg"): os.remove(os.path.join(OUT, f))
print("done:", sorted(os.listdir(OUT)))
