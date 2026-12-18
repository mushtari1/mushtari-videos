"""Visiting card: Muhammad Afroz, Director, Mushtari (Pvt.) Ltd. (group card over all Mushtari brands).
Run: python3 branding/build_director_card.py  ->  branding/out/director/director-card-{front,back}.{pdf,png,jpg}
3.5 x 2 in, PDF vector text + 600 dpi PNG/JPG. Edit CARD below for name, title, email, address."""
import os, subprocess, json, base64
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); A = f"{HERE}/assets"; OUT = f"{HERE}/out/director"
os.makedirs(OUT, exist_ok=True)
CARD = dict(person="Muhammad Afroz", title="Director of Company", person2="Muhammad Ashraf", title2="Director of Company", company="MUSHTARI", suffix="(PVT.) LTD.",
            phone="0325-1556666", email=None, address=None)
BRANDS = [("gems", "Mushtari Gemstone &amp; Jewellers", "mushtarigemjewller.com"), ("perfume", "Mushtari Perfume", "mushtariperfume.com"),
          ("lights", "Mushtari Fancy Light", "mushtarifancylight.com")]  # user 2026-12-18: only these 3 on the back

def b64(p, mime="image/png"): return f"data:{mime};base64," + base64.b64encode(open(p, "rb").read()).decode()
ICON = {"phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
        "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>'}
def ic(k): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICON[k]}</svg>'
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Cormorant+Garamond:wght@600;700'
         '&family=Poppins:wght@300;400;500;600&display=swap" rel="stylesheet">')
CSS = """*{margin:0;padding:0;box-sizing:border-box}html,body{width:3.5in;height:2in;-webkit-print-color-adjust:exact;print-color-adjust:exact}
@page{size:3.5in 2in;margin:0}
body{font-family:Poppins,sans-serif;color:#f3ead2}
.gold{background:linear-gradient(180deg,#fff2c4 0%,#f0c867 40%,#b8862b 75%,#f3d27e 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.c{width:3.5in;height:2in;position:relative;overflow:hidden;background:radial-gradient(120% 140% at 18% 20%,#2a2008 0%,#0b0906 52%,#050403 100%)}
.c::before{content:"";position:absolute;inset:.07in;border:1px solid #c9a04a;border-radius:6px;opacity:.8}
.mono{width:.62in;height:.62in;border-radius:50%;display:flex;align-items:center;justify-content:center;
 box-shadow:0 0 0 1.4px #c9a04a,inset 0 0 0 3.5px #0b0906,inset 0 0 0 4.4px rgba(201,160,74,.7);background:radial-gradient(circle at 35% 30%,#2e2410,#0b0906 70%)}
.mono span{font-family:Cinzel,serif;font-weight:800;font-size:27px;line-height:1;margin-top:2px}
svg{width:1em;height:1em;flex-shrink:0;color:#e8be5c}
"""

FOIL = "linear-gradient(135deg,#8a6420 0%,#e9c46a 22%,#fff1bf 38%,#d4a43f 55%,#9c7425 75%,#f2d283 100%)"
DECO = """.k{position:absolute;width:.2in;height:.2in;border-color:#c9a04a;border-style:solid;opacity:.9}
.k1{left:.09in;top:.09in;border-width:1px 0 0 1px}.k2{right:.09in;top:.09in;border-width:1px 1px 0 0}
.k3{left:.09in;bottom:.09in;border-width:0 0 1px 1px}.k4{right:.09in;bottom:.09in;border-width:0 1px 1px 0}
.c::before{display:none}"""
CORNERS = '<i class="k k1"></i><i class="k k2"></i><i class="k k3"></i><i class="k k4"></i>'

def sunburst(color, op):
    rays = "".join(f'<line x1="50" y1="50" x2="{50 + 80 * __import__("math").cos(a * 3.14159 / 180):.1f}" y2="{50 + 80 * __import__("math").sin(a * 3.14159 / 180):.1f}"/>' for a in range(0, 360, 10))
    return (f'<svg viewBox="0 0 100 100" style="position:absolute;inset:0;width:100%;height:100%;color:{color};opacity:{op}" preserveAspectRatio="xMidYMid slice">'
            f'<g stroke="currentColor" stroke-width=".35" fill="none">{rays}<circle cx="50" cy="50" r="30"/><circle cx="50" cy="50" r="33"/></g></svg>')

def front():
    c = CARD
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>{CSS}{DECO}
.c{{background:radial-gradient(110% 130% at 10% 15%,#241b09 0%,#0b0906 50%,#040302 100%)}}
.pan{{position:absolute;right:0;top:0;bottom:0;width:1.12in;background:{FOIL};overflow:hidden;box-shadow:-2px 0 0 #0b0906,-3px 0 0 #c9a04a}}
.pan .mono{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:.78in;height:.78in;background:radial-gradient(circle at 35% 30%,#2e2410,#0b0906 70%);
 box-shadow:0 0 0 1.6px #0b0906,0 0 0 3px rgba(11,9,6,.35),inset 0 0 0 3.5px #0b0906,inset 0 0 0 4.6px #d4a43f}}
.pan .mono span{{font-size:34px}}
.pan .dm{{position:absolute;left:50%;width:5px;height:5px;background:#0b0906;transform:translateX(-50%) rotate(45deg)}}
.l{{position:absolute;left:.26in;top:.2in;right:1.3in}}
h1{{font-family:Cinzel,serif;font-weight:800;font-size:22px;letter-spacing:3.4px;line-height:1}}
.sf{{font-family:Cinzel,serif;font-weight:700;font-size:7.6px;letter-spacing:4px;color:#e8be5c;margin-top:5px}}
.hr{{width:.9in;height:1px;background:linear-gradient(90deg,#c9a04a,rgba(201,160,74,0));margin:.11in 0 .09in}}
.nr{{display:flex;align-items:center;gap:.1in;height:.2in}}
.jup{{position:relative;width:.42in;height:.42in;flex:0 0 auto;display:flex;align-items:center;justify-content:center}}
.jup .sp{{width:.28in;height:.28in;border-radius:50%;position:relative;overflow:hidden;
 background:repeating-linear-gradient(-14deg,#5e3c0c 0,#c08a2a 2.2px,#f3d27e 3.8px,#a87418 5.6px,#e2b04c 7.4px,#6f4a10 8.6px);
 box-shadow:inset -5px -4px 8px rgba(0,0,0,.85),inset 2px 2px 4px rgba(255,240,200,.35),0 0 10px rgba(240,200,103,.55)}}
.jup .sp::after{{content:"";position:absolute;width:6px;height:3.6px;border-radius:50%;background:#7a4a10;left:52%;top:60%;opacity:.9;box-shadow:0 0 0 .6px rgba(243,210,126,.45)}}
.jup .ob{{position:absolute;width:.42in;height:.15in;border-radius:50%;border:.8px solid #e8be5c;transform:rotate(-18deg);opacity:.85}}
.jup .ob::after{{content:"";position:absolute;right:-2px;top:50%;width:3.4px;height:3.4px;margin-top:-1.7px;border-radius:50%;background:#fff1bf;box-shadow:0 0 4px #f0c867}}
.jup .ob.bk{{z-index:0;clip-path:inset(0 0 50% 0)}} .jup .sp{{z-index:1}} .jup .ob.fr{{z-index:2;clip-path:inset(50% 0 0 0)}} .jup .ob.bk::after{{display:none}}.p{{font-family:'Cormorant Garamond',serif;font-weight:700;font-size:16.5px;line-height:1;color:#f6eed8}}
.p2{{margin-top:.08in}}
.r{{display:flex;align-items:center;gap:6px;margin-top:1px;font-size:7px;letter-spacing:2.6px;white-space:nowrap;text-transform:uppercase;color:#e8be5c;font-weight:500}}
.r::before{{content:"";width:.16in;height:1px;background:#c9a04a}}
.sec{{position:absolute;left:.26in;bottom:.2in;font-size:5.4px;letter-spacing:1.6px;color:#a89670;text-transform:uppercase}}
</style></head><body><div class="c">{CORNERS}
<div class="pan">{sunburst("#5a3f10", .45)}<div class="dm" style="top:.22in"></div><div class="mono"><span class="gold">M</span></div><div class="dm" style="bottom:.22in"></div></div>
<div class="l"><h1 class="gold">{c["company"]}</h1><div class="sf">{c["suffix"]}</div><div class="hr"></div>
<div class="nr"><div class="p">{c["person"]}</div><div class="jup" title="Mushtari (Jupiter)"><div class="ob bk"></div><div class="sp"></div><div class="ob fr"></div></div></div><div class="r">{c["title"]}</div>
<div class="p p2">{c["person2"]}</div><div class="r">{c["title2"]}</div></div>
<div class="sec">Gemstones · Jewellery · Perfume · Lights</div></div></body></html>'''

def back():
    c = CARD
    rows = [("phone", f'{c["phone"]} &nbsp;<span style="font-size:6px;color:#bfae84">(Call / WhatsApp)</span>')]
    if c["email"]: rows.append(("mail", c["email"]))
    if c["address"]: rows.append(("pin", c["address"]))
    contact = "".join(f'<div class="row">{ic(i)}<span>{t}</span></div>' for i, t in rows)
    brands = "".join(f'<div class="b"><img src="{b64(f"{A}/site-icons/{k}.png")}"><div><div class="bn">{n}</div><div class="bw">{w}</div></div></div>'
                     for k, n, w in BRANDS)
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>{CSS}
.in{{position:absolute;inset:.2in .22in;display:flex;flex-direction:column;justify-content:center}}
.hd{{display:flex;align-items:baseline;gap:6px}}
.hd b{{font-family:Cinzel,serif;font-weight:800;font-size:11px;letter-spacing:2px}}
.hd i{{font-style:normal;font-family:Cinzel,serif;font-size:6.4px;letter-spacing:1.6px;color:#e8be5c}}
.cap{{font-size:5.6px;letter-spacing:1.8px;color:#bfae84;text-transform:uppercase;margin:7px 0 4px}}
.grid{{display:flex;flex-direction:column;gap:4.5px}}
.b{{display:flex;align-items:center;gap:7px}}
.b img{{width:.25in;height:.25in;border-radius:5px;box-shadow:0 0 0 .8px #c9a04a}}
.bn{{font-size:7.4px;font-weight:500;line-height:1.15}} .bw{{font-size:6px;color:#bfae84;line-height:1.2}}
.line{{height:1px;background:linear-gradient(90deg,#c9a04a,rgba(201,160,74,.1));margin:9px 0 7px}}
.row{{display:flex;align-items:center;gap:5px;font-size:7.6px;margin:2.5px 0}} .row svg{{font-size:9px}}
.wm{{position:absolute;right:.3in;top:50%;transform:translateY(-50%);width:1.05in;height:1.05in;opacity:.22}}
.wm .mono{{width:100%;height:100%}} .wm .mono span{{font-size:46px}}
{DECO}
.band{{position:absolute;left:0;right:0;top:0;height:.045in;background:{FOIL}}}
.row{{font-size:8.6px}} .row svg{{font-size:10px}}
</style></head><body><div class="c"><div class="band"></div>{CORNERS}<div class="wm"><div class="mono"><span class="gold">M</span></div></div><div class="in">
<div class="hd"><b class="gold">{c["company"]}</b><i>{c["suffix"]}</i></div>
<div class="cap">Our Companies</div><div class="grid">{brands}</div>
<div class="line"></div>{contact}</div></div></body></html>'''

JS = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
for(const p of jobs){const pg=await b.newPage({viewport:{width:336,height:192},deviceScaleFactor:6.25});
 await pg.goto('file://'+p,{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(400);
 await pg.pdf({path:p.replace('.html','.pdf'),width:'3.5in',height:'2in',printBackground:true,pageRanges:'1'});
 await pg.screenshot({path:p.replace('.html','.png')});await pg.close();}
await b.close();})();
"""
if __name__ == "__main__":
    jobs = []
    for side, fn in (("front", front), ("back", back)):
        p = f"{OUT}/director-card-{side}.html"; open(p, "w").write(fn()); jobs.append(p)
    jf = f"{OUT}/_j.json"; json.dump(jobs, open(jf, "w")); js = f"{OUT}/_r.js"; open(js, "w").write(JS)
    subprocess.run(["node", js, jf], check=True, cwd="/tmp")
    for p in jobs:
        im = Image.open(p.replace(".html", ".png")).convert("RGB"); im.save(p.replace(".html", ".jpg"), quality=95, dpi=(600, 600)); os.remove(p)
    # PDFs are made from the 600 dpi PNGs: identical colours in every viewer and printer (user 2026-12-18: "pink nahi")
    pages = [Image.open(p.replace(".html", ".png")).convert("RGB") for p in jobs]
    for p, im in zip(jobs, pages): im.save(p.replace(".html", ".pdf"), resolution=600)
    pages[0].save(f"{OUT}/Mushtari-Director-Card.pdf", save_all=True, append_images=pages[1:], resolution=600)
    os.remove(jf); os.remove(js); print(sorted(os.listdir(OUT)))
