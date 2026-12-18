"""Mushtari Perfume box packaging: print-ready flat artwork (reverse tuck end box, with dieline) + 3D mockups.
Run: python3 branding/build_boxes.py  ->  branding/out/boxes/
Box size (outer): front W x side D x height H in mm (100 ml bottle). Printer adjusts to their own die if needed.
Facts only from the brand site: names, mood lines, Eau de Parfum 100 ml. No notes (user adds them himself), no prices."""
import os, subprocess, base64, json

R = "/home/user/mushtari-videos"; A = f"{R}/branding/assets"; OUT = f"{R}/branding/out/boxes"
os.makedirs(OUT, exist_ok=True)
W, D, H, GLUE, TUCK, BLEED = 60, 45, 135, 12, 14, 3

# key, name, mood line, story, accent colour (from the real bottle photo)
P = [
 ("tphit", "TP HIT", "TP hit hua? Ye lagao", "Jeet ka jashn. Jis din target lage, us din ki khushboo.", "#2f8f5b"),
 ("moodswing", "MOOD SWING", "Loss hua? Ye lagao", "Tension nahi. Ek spray, aur mood wapas set.", "#8a5cc7"),
 ("stoploss", "STOP LOSS HUNT", "Stop hunt hua? Ye lagao", "Market ne shikaar kiya? Ab aap ki baari.", "#b3263a"),
 ("cpi", "CPI", "CPI ka din? Ye lagao", "News ka din, market garam, aur aap ka style us se bhi zyada.", "#d08a2e"),
 ("ppi", "PPI", "PPI news? Ye lagao", "Badi news ke waqt bhi poora confidence.", "#c9a04a"),
 ("gold", "GOLD", "Gold trader? Ye lagao", "Gold traders ke liye, sone jaisi shaan.", "#f0c75e"),
 ("silver", "SILVER", "Silver lover? Ye lagao", "Saaf, sharp aur classy, silver lovers ke liye.", "#c9d0d6"),
 ("bitcoin", "BITCOIN", "Crypto lover? Ye lagao", "Crypto ke deewanon ke liye, black aur gold.", "#f2a33a"),
 ("ethereum", "ETHEREUM", "Crypto lover? Ye lagao", "Crypto ki doosri pehchaan, deep purple style.", "#7a6ff0"),
]

def b64(p): return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()
LOGO = b64(f"{A}/perfume-logo.jpg"); QR = "data:image/png;base64," + base64.b64encode(open(f"{A}/qr-perfume.png", "rb").read()).decode()
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700;800&family=Cormorant+Garamond:ital,wght@1,600'
         '&family=Poppins:wght@300;400;500&display=swap" rel="stylesheet">')
CSS = """*{margin:0;padding:0;box-sizing:border-box}html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:Poppins,sans-serif;color:#efe6d2}
.gold{background:linear-gradient(180deg,#fff2c4 0%,#f0c867 38%,#b8862b 72%,#f3d27e 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.pn{position:absolute;overflow:hidden;background:radial-gradient(120% 80% at 50% 38%,color-mix(in srgb,var(--ac) 22%,#0b0906) 0%,#0b0906 62%,#050403 100%)}
.pn.plain{background:#0b0906}
.frame{position:absolute;inset:3.2mm;border:.25mm solid #c9a04a;opacity:.8}
.c{position:absolute;left:0;right:0;text-align:center}
.word{font-family:Cinzel,serif;font-weight:700;letter-spacing:.5em;font-size:3.6mm;padding-left:.5em}
.nm{font-family:Cinzel,serif;font-weight:800;line-height:1.05;letter-spacing:.06em}
.ac{height:.5mm;background:var(--ac);margin:0 auto}
.mood{font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:600;color:var(--ac)}
.small{font-size:1.9mm;letter-spacing:.28em;color:#cdbf9c}
.tx{font-size:2.1mm;line-height:1.55;color:#d9ceb2}
.rot{position:absolute;left:50%;top:50%;white-space:nowrap;transform:translate(-50%,-50%) rotate(-90deg)}
"""

def front(k, n, mood, ac):
    fs = 9.2 if len(n) <= 6 else (7.4 if len(n) <= 8 else (6.2 if len(n) <= 10 else 5.6))
    return f'''<div class="frame"></div>
<div class="c" style="top:13mm"><div class="word gold">MUSHTARI</div><div class="small" style="margin-top:1.2mm">PERFUME</div></div>
<div class="c" style="top:47mm"><div class="nm gold" style="font-size:{fs}mm">{n.replace(" ", "<br>") if len(n) > 10 else n}</div>
 <div class="ac" style="width:16mm;margin-top:4mm"></div><div class="mood" style="font-size:3.6mm;margin-top:3mm">{mood}</div></div>
<div class="c" style="bottom:14mm"><div class="small">EAU DE PARFUM</div><div class="small" style="margin-top:1mm;color:#efe6d2">100 ml · 3.4 fl.oz</div></div>'''

def side_a(n, ac):
    return f'''<div class="frame"></div><div class="rot" style="text-align:center"><div class="word gold" style="font-size:4.4mm">MUSHTARI</div>
<div class="nm" style="font-size:3.4mm;color:{ac};margin-top:1.5mm;letter-spacing:.3em">{n}</div></div>'''

def side_b():
    return '''<div class="frame"></div><div class="rot" style="text-align:center"><div class="mood" style="font-size:4.6mm;color:#e8be5c">Har Trader Ka, Har Mood</div>
<div class="small" style="margin-top:1.5mm">LUXURY EAU DE PARFUM</div></div>'''

def back(n, story, ac):
    return f'''<div class="frame"></div>
<div class="c" style="top:9mm"><img src="{LOGO}" style="width:13mm;height:13mm;border-radius:50%;box-shadow:0 0 0 .4mm #c9a04a"></div>
<div class="c" style="top:25mm"><div class="nm gold" style="font-size:4.2mm">MUSHTARI {n}</div><div class="ac" style="width:10mm;margin-top:2mm"></div></div>
<div class="c" style="top:35mm;padding:0 7mm"><p class="tx" style="font-size:2.6mm;font-style:italic">{story}</p></div>
<div class="c" style="top:52mm;padding:0 7mm;text-align:left">
 <p class="tx"><b style="color:#e8be5c">Use:</b> Spray on pulse points (neck, wrists) from about 15 cm.</p>
 <p class="tx" style="margin-top:1.4mm"><b style="color:#e8be5c">Caution:</b> Flammable. Keep away from heat, fire and children. For external use only. Avoid contact with eyes.</p></div>
<div class="c" style="top:80mm"><img src="{QR}" style="width:16mm;background:#fff;padding:.8mm;border-radius:.8mm"><div class="small" style="margin-top:1mm;font-size:1.6mm">SCAN · WEBSITE</div></div>
<div class="c" style="top:102mm"><p class="tx" style="font-size:2.2mm;color:#efe6d2">mushtariperfume.com</p><p class="tx">Instagram @mushtariperfume</p><p class="tx">WhatsApp 0325-1556666</p></div>
<div class="c" style="bottom:7mm"><div class="small" style="font-size:1.7mm">EAU DE PARFUM · 100 ml</div></div>'''

def flap_top():
    return '<div class="c" style="top:50%;transform:translateY(-50%)"><div class="word gold" style="font-size:3mm">MUSHTARI</div></div>'

def flap_bottom():
    return '<div class="c" style="top:50%;transform:translateY(-50%)"><p class="tx" style="font-size:1.6mm;letter-spacing:.04em;white-space:nowrap">Batch No: ________ &nbsp; Mfg: ________ &nbsp; Exp: ________</p></div>'

# ---------- flat print sheet (reverse tuck end): [glue][side A][front][side B][back]
def sheet(k, n, mood, story, ac):
    M = 10  # margin around the dieline
    xs = {"glue": M, "sa": M + GLUE, "fr": M + GLUE + D, "sb": M + GLUE + D + W, "bk": M + GLUE + 2 * D + W}
    y0 = M + TUCK + D; SW = M * 2 + GLUE + 2 * D + 2 * W; SH = M * 2 + 2 * (TUCK + D) + H
    pn = []
    def panel(x, y, w, h, html, cls="pn"):
        pn.append(f'<div class="{cls}" style="left:{x - BLEED}mm;top:{y - BLEED}mm;width:{w + 2 * BLEED}mm;height:{h + 2 * BLEED}mm"><div style="position:absolute;inset:{BLEED}mm">{html}</div></div>')
    panel(xs["sa"], y0, D, H, side_a(n, ac)); panel(xs["fr"], y0, W, H, front(k, n, mood, ac))
    panel(xs["sb"], y0, D, H, side_b()); panel(xs["bk"], y0, W, H, back(n, story, ac))
    panel(xs["fr"], y0 - D - TUCK, W, D + TUCK, flap_top(), "pn plain")            # top tuck flap on the front panel
    panel(xs["bk"], y0 + H, W, D + TUCK, flap_bottom(), "pn plain")                # bottom tuck flap on the back panel
    for key in ("sa", "sb"):                                                       # dust flaps
        panel(xs[key], y0 - D * .8, D, D * .8, "", "pn plain"); panel(xs[key], y0 + H, D, D * .8, "", "pn plain")
    panel(xs["glue"], y0 + 6, GLUE, H - 12, "", "pn plain")
    # dieline: red = cut, blue dashed = fold
    cut = "#ff1f6b"; fold = "#00a8ff"
    L = []
    def ln(x1, y1, x2, y2, c, dash=False): L.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width=".25" {"stroke-dasharray=\"1.5 1\"" if dash else ""}/>')
    def rect(x, y, w, h): ln(x, y, x + w, y, cut); ln(x + w, y, x + w, y + h, cut); ln(x, y + h, x + w, y + h, cut); ln(x, y, x, y + h, cut)
    for key in ("sa", "fr", "sb"): ln(xs[key], y0, xs[key], y0 + H, fold, True)
    ln(xs["bk"], y0, xs["bk"], y0 + H, fold, True)
    ln(xs["bk"] + W, y0, xs["bk"] + W, y0 + H, cut)
    ln(xs["fr"], y0, xs["fr"] + W, y0, fold, True); ln(xs["bk"], y0 + H, xs["bk"] + W, y0 + H, fold, True)
    ln(xs["fr"], y0 - D, xs["fr"] + W, y0 - D, fold, True); ln(xs["bk"], y0 + H + D, xs["bk"] + W, y0 + H + D, fold, True)
    rect(xs["fr"], y0 - D - TUCK, W, D + TUCK); rect(xs["bk"], y0 + H, W, D + TUCK)
    for key in ("sa", "sb"): rect(xs[key], y0 - D * .8, D, D * .8); rect(xs[key], y0 + H, D, D * .8)
    for key in ("sa", "sb", "bk"): ln(xs[key], y0, xs[key] + (D if key != "bk" else W), y0, cut if key != "fr" else fold)
    ln(xs["sa"], y0 + H, xs["sb"] + D, y0 + H, cut); ln(xs["fr"], y0 + H, xs["fr"] + W, y0 + H, cut)
    ln(xs["glue"], y0 + 6, xs["glue"], y0 + H - 6, cut); ln(xs["glue"], y0 + 6, xs["sa"], y0, cut); ln(xs["glue"], y0 + H - 6, xs["sa"], y0 + H, cut)
    svg = f'<svg style="position:absolute;left:0;top:0;width:{SW}mm;height:{SH}mm" viewBox="0 0 {SW} {SH}">{"".join(L)}</svg>'
    note = (f'<div style="position:absolute;left:{M}mm;bottom:2mm;font-size:2.2mm;color:#333">MUSHTARI {n} · box {W}x{D}x{H} mm (W x D x H) · '
            f'3 mm bleed · <span style="color:{cut}">red = cut</span> · <span style="color:{fold}">blue dashed = fold</span> · lines are not printed</div>')
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>{CSS}@page{{size:{SW}mm {SH}mm;margin:0}}'
            f'body{{width:{SW}mm;height:{SH}mm;position:relative;background:#fff;--ac:{ac}}}</style></head><body>{"".join(pn)}{svg}{note}</body></html>')
    return html, SW, SH

# ---------- 3D mockup
def mock_box(n, mood, ac, sc=1.0, ry=-30):
    px = 96 / 25.4 * sc
    face = lambda w, h, html, tf, cls="pn": (f'<div class="{cls}" style="left:0;top:0;width:{w}mm;height:{h}mm;transform-origin:0 0;'
                                            f'transform:{tf};backface-visibility:hidden">{html}</div>')
    return f'''<div style="position:relative;width:{(W + D) * px * .95}px;height:{(H + D * .6) * px}px;perspective:{1800 * sc}px">
<div style="position:absolute;left:{D * .25 * px}px;top:{D * .45 * px}px;width:{W}mm;height:{H}mm;transform-style:preserve-3d;transform-origin:0 0;
 transform:scale({sc}) rotateX(-16deg) rotateY({ry}deg)">
 {face(W, H, front("", n, mood, ac), "translateZ(0)")}
 {face(D, H, side_a(n, ac), f"translateX({W}mm) rotateY(90deg)")}
 <div class="pn plain" style="left:0;top:-{D}mm;width:{W}mm;height:{D}mm;transform-origin:0 100%;transform:rotateX(90deg);backface-visibility:hidden;background:linear-gradient(#1a150d,#0b0906)">{flap_top()}</div>
</div></div>'''

def mock_page(items, w, h, title=None, rows=None):
    rows = rows or [items]
    row = lambda its, bottom: (f'<div class="row" style="bottom:{bottom}px">' +
                               "".join(f'<div style="--ac:{ac}">{mock_box(n, mood, ac, sc)}</div>' for n, mood, ac, sc in its) + '</div>')
    body = "".join(row(r, 60 + (len(rows) - 1 - i) * 470) for i, r in enumerate(rows))
    t = (f'<div style="position:absolute;top:34px;left:0;right:0;text-align:center"><div class="word gold" style="font-size:30px">MUSHTARI PERFUME</div>'
         f'<div class="mood" style="color:#e8be5c;font-size:26px;margin-top:8px">Har Trader Ka, Har Mood</div></div>') if title else ""
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>{CSS}body{{width:{w}px;height:{h}px;position:relative;overflow:hidden;'
            f'background:radial-gradient(70% 60% at 50% 45%,#2a2215 0%,#0b0906 70%)}}'
            f'.row{{position:absolute;left:0;right:0;display:flex;justify-content:center;align-items:flex-end;gap:18px}}'
            f'.row>div{{filter:drop-shadow(0 30px 25px rgba(0,0,0,.7))}}</style></head>'
            f'<body>{t}{body}</body></html>')

JS = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
for(const j of jobs){const p=await b.newPage({viewport:{width:j.vw,height:j.vh},deviceScaleFactor:j.dsf});
 await p.goto('file://'+j.html,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
 if(j.pdf) await p.pdf({path:j.pdf,width:j.w,height:j.h,printBackground:true});
 await p.screenshot({path:j.png});await p.close();}
await b.close();})();
"""
if __name__ == "__main__":
    jobs = []
    for k, n, mood, story, ac in P:
        html, sw, sh = sheet(k, n, mood, story, ac); f = f"{OUT}/{k}-box-print.html"; open(f, "w").write(html)
        vw = round(sw * 96 / 25.4); vh = round(sh * 96 / 25.4)
        jobs.append(dict(html=f, pdf=f[:-5] + ".pdf", png=f[:-5] + ".png", w=f"{sw}mm", h=f"{sh}mm", vw=vw, vh=vh, dsf=2))
        f2 = f"{OUT}/{k}-box-mockup.html"; open(f2, "w").write(mock_page([(n, mood, ac, 1.7)], 900, 1100))
        jobs.append(dict(html=f2, pdf=None, png=f2[:-5] + ".png", vw=900, vh=1100, dsf=2))
    f3 = f"{OUT}/all-boxes-mockup.html"; its = [(n, mood, ac, .78) for k, n, mood, story, ac in P]; open(f3, "w").write(mock_page(its, 1800, 1120, True, [its[:5], its[5:]]))
    jobs.append(dict(html=f3, pdf=None, png=f3[:-5] + ".png", vw=1800, vh=1120, dsf=2))
    jf = f"{OUT}/_jobs.json"; json.dump(jobs, open(jf, "w")); js = f"{OUT}/_r.js"; open(js, "w").write(JS)
    subprocess.run(["node", js, jf], check=True, cwd="/tmp")
    for f in [jf, js] + [j["html"] for j in jobs]: os.remove(f)
    print("\n".join(sorted(os.listdir(OUT))))
