"""A4 pamphlet with every Mushtari page: Instagram, YouTube, Facebook (+ website/Telegram).
Run: python3 branding/build_social_pamphlet.py -> branding/out/pamphlet/mushtari-social-ids.{pdf,jpg}"""
import os, subprocess, qrcode
from html import escape as e

R = "/home/user/mushtari-videos"; A = f"{R}/branding/assets"; OUT = f"{R}/branding/out/pamphlet"; Q = f"{A}/qr-social"
os.makedirs(OUT, exist_ok=True); os.makedirs(Q, exist_ok=True)


def qr(key, url):
    p = f"{Q}/{key}.png"
    if not os.path.exists(p):
        q = qrcode.QRCode(border=1, box_size=10); q.add_data(url); q.make(fit=True)
        q.make_image(fill_color="black", back_color="white").save(p)
    return p


IG = lambda h: ("ig", f"@{h}")
# (key, name, tagline, colour, logo or initials, rows, qr url, qr label)
PAGES = [
    ("trader", "MUSHTARI TRADER", "Trading seekhein, aasan Urdu mein", "#3fdc7a", f"{A}/trader-logo.jpg",
     [IG("mushtaritrader"), ("yt", "MUSHTARI · @MUSHTARI287"), ("fb", "Mushtari Trading Academy"), ("tg", "t.me/mushtaritraderr"), ("web", "mushtaritrader.com")],
     "https://www.instagram.com/mushtaritrader", "Instagram"),
    ("neki", "MUSHTARI NEKI", "Qasas ul Anbiya · Islami qisse", "#59c3a6", "نیکی",
     [IG("mushtarieneki"), ("yt", "MUSHTARI NEKI"), ("fb", "CHALO NEKI KE TARAF")],
     "https://www.youtube.com/channel/UCXHZ6Q3zA88bMjgmHXUodGg", "YouTube"),
    ("wafa", "MUSHTARI WAFA", "Roz shaam nayi Urdu shayari", "#e58fb0", "وفا",
     [IG("mushtariewafa"), ("yt", "MUSHTARI-E-WAFA"), ("fb", "Wafa-e-Mushtari")],
     "https://www.instagram.com/mushtariewafa", "Instagram"),
    ("afroz", "AFROZ MERCHANT", "Daily vlogs · Kamyabi ki kahani", "#f0a64a", "AM",
     [IG("afrozmerchant"), ("yt", "AFROZ MERCHANT")],
     "https://www.youtube.com/channel/UCoN5Q9sNzvSFIhxeg3EPbbQ", "YouTube"),
    ("perfume", "MUSHTARI PERFUME", "Har trader ka, har mood", "#e8be5c", f"{A}/perfume-logo.jpg",
     [IG("mushtariperfume"), ("web", "mushtariperfume.com")],
     "https://mushtariperfume.com", "Website"),
    ("gems", "MUSHTARI GEM & JEWELLERS", "Asli pathar, bharose ke saath", "#4fbf7f", "💎",
     [IG("mushtarigems"), ("fb", "@MushtriGemstone"), ("web", "mushtarigemjewller.com")],
     "https://mushtarigemjewller.com", "Website"),
    ("lights", "MUSHTARI FANCY LIGHTS", "Roshni jo dil jeet le", "#f3d27e", f"{A}/lights-logo.png",
     [("web", "mushtarifancylight.com")],
     "https://mushtarifancylight.com", "Website"),
]

ICON = {
    "ig": ('#e1306c', '<path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zM17.3 5.5a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4zM16.1 2.1C14.4 2 9.6 2 7.9 2.1 6.3 2.2 4.9 2.5 3.7 3.7S2.2 6.3 2.1 7.9C2 9.6 2 14.4 2.1 16.1c.1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.7.1 6.5.1 8.2 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.7.1-6.5 0-8.2-.1-1.6-.4-3-1.6-4.2S17.7 2.2 16.1 2.1zM19.8 18a3.3 3.3 0 0 1-1.9 1.9c-1.3.5-4.4.4-5.9.4s-4.6.1-5.9-.4A3.3 3.3 0 0 1 4.2 18c-.5-1.3-.4-4.4-.4-5.9s-.1-4.6.4-5.9A3.3 3.3 0 0 1 6.1 4.3c1.3-.5 4.4-.4 5.9-.4s4.6-.1 5.9.4a3.3 3.3 0 0 1 1.9 1.9c.5 1.3.4 4.4.4 5.9s.1 4.6-.4 5.9z"/>'),
    "yt": ('#ff0000', '<path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.7 15V9l5.8 3-5.8 3z"/>'),
    "fb": ('#1877f2', '<path d="M24 12a12 12 0 1 0-13.9 11.9v-8.4h-3V12h3V9.4c0-3 1.8-4.7 4.5-4.7 1.3 0 2.7.2 2.7.2v3h-1.5c-1.5 0-2 .9-2 1.9V12h3.4l-.5 3.5h-2.9v8.4A12 12 0 0 0 24 12z"/>'),
    "tg": ('#29a9eb', '<path d="M12 0a12 12 0 1 0 0 24 12 12 0 0 0 0-24zm5.9 8.2-2 9.4c-.1.7-.5.8-1.1.5l-3-2.2-1.4 1.4c-.2.2-.3.3-.6.3l.2-3.1 5.6-5c.2-.2 0-.3-.4-.1l-6.9 4.3-3-.9c-.6-.2-.7-.6.1-1l11.6-4.5c.6-.2 1 .1.9.9z"/>'),
    "web": ('#c9a24a', '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm6.9 6h-2.9a15.7 15.7 0 0 0-1.4-3.6A8 8 0 0 1 18.9 8zM12 4c.8 1.2 1.5 2.5 1.9 4h-3.8c.4-1.5 1.1-2.8 1.9-4zM4.3 14a8 8 0 0 1 0-4h3.4a16.5 16.5 0 0 0 0 4H4.3zm.8 2h2.9c.3 1.3.8 2.5 1.4 3.6A8 8 0 0 1 5.1 16zM8 8H5.1a8 8 0 0 1 4.3-3.6C8.8 5.5 8.3 6.7 8 8zm4 12c-.8-1.2-1.5-2.5-1.9-4h3.8c-.4 1.5-1.1 2.8-1.9 4zm2.3-6H9.7a14.7 14.7 0 0 1 0-4h4.6a14.7 14.7 0 0 1 0 4zm.3 5.6c.6-1.1 1.1-2.3 1.4-3.6h2.9a8 8 0 0 1-4.3 3.6zm1.7-5.6a16.5 16.5 0 0 0 0-4h3.4a8 8 0 0 1 0 4h-3.4z"/>'),
    "wa": ('#25d366', '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm4.5 12.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.7 11.7 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/>'),
}


def ico(k):
    c, p = ICON[k]
    return f'<svg viewBox="0 0 24 24" style="fill:{c}">{p}</svg>'


def card(p):
    key, name, tag, col, logo, rows, url, lab = p
    if logo.startswith("/"):
        av = f'<img class="av" src="{logo}">'
    else:
        ur = any("؀" <= ch <= "ۿ" for ch in logo)
        av = f'<div class="av mono{" ur" if ur else ""}" style="background:{col}22;border-color:{col};color:{col}">{logo}</div>'
    rr = "".join(f'<div class="r">{ico(k)}<span>{e(t)}</span></div>' for k, t in rows)
    return f'''<div class="card" style="--c:{col}">
  <div class="top">{av}<div><h3>{e(name)}</h3><p class="tg">{e(tag)}</p></div></div>
  <div class="mid"><div class="rows">{rr}</div>
  <div class="qr"><img src="{qr(key, url)}"><span>{lab}</span></div></div></div>'''


CSS = """
@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}
html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{width:210mm;height:297mm;font-family:Poppins,sans-serif;color:#f1ead9;
 background:radial-gradient(ellipse at 50% 0,#2a2010,#0b0a0d 55%)}
header{text-align:center;padding:10mm 0 6mm}
header p.s{font-size:9pt;letter-spacing:.45em;color:#c9b88f}
header h1{font-family:Cinzel,serif;font-size:30pt;color:#e8be5c;letter-spacing:.05em;line-height:1.1;margin-top:1.5mm}
header p.t{font-size:10.5pt;color:#d8cfbb;margin-top:1.5mm}
.legend{display:flex;justify-content:center;gap:6mm;margin-top:3mm;font-size:8.5pt;color:#bdb39e}
.legend span{display:flex;align-items:center;gap:1.5mm}.legend svg{width:4mm;height:4mm}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:5.5mm;padding:0 10mm}
.card{background:rgba(255,255,255,.045);border:.35mm solid rgba(255,255,255,.1);border-left:1.6mm solid var(--c);border-radius:3.5mm;padding:4.3mm 4.6mm}
.top{display:flex;align-items:center;gap:3mm}
.av{width:14mm;height:14mm;border-radius:50%;object-fit:cover;object-position:center 20%;border:.45mm solid var(--c);flex:none}
.mono{display:grid;place-items:center;font-family:Cinzel,serif;font-weight:700;font-size:11pt;border-style:solid}
.mono.ur{font-family:'Noto Nastaliq Urdu',serif;font-size:10pt;line-height:1}
h3{font-family:Cinzel,serif;font-size:12.8pt;color:var(--c);letter-spacing:.03em;line-height:1.15}
.tg{font-size:8.4pt;color:#bdb39e}
.mid{display:flex;justify-content:space-between;align-items:flex-end;gap:2mm;margin-top:2.4mm}
.r{display:flex;align-items:center;gap:2.2mm;font-size:9.8pt;margin-top:1.8mm;white-space:nowrap}
.r svg{width:5mm;height:5mm;flex:none}
.qr{text-align:center;flex:none}.qr img{width:20mm;height:20mm;background:#fff;padding:.8mm;border-radius:1mm;display:block}
.qr span{font-size:5.8pt;letter-spacing:.12em;color:#bdb39e;text-transform:uppercase}
.wa{display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;border-left-color:#25d366;background:linear-gradient(135deg,rgba(37,211,102,.16),rgba(255,255,255,.04))}
.wa svg{width:11mm;height:11mm}.wa b{font-size:17pt;color:#fff;letter-spacing:.02em;display:block;margin-top:1.5mm}
.wa p{font-size:8.5pt;color:#cfe8d6}.wa .o{font-family:Cinzel,serif;color:#e8be5c;font-size:10pt;margin-top:2mm}
footer{position:absolute;bottom:6mm;left:0;right:0;text-align:center;font-size:8.2pt;color:#a89f8a}
"""


def page():
    cards = "".join(card(p) for p in PAGES)
    cards += f'''<div class="card wa">{ico("wa")}<p>WhatsApp / Call</p><b>0325-1556666</b>
      <p class="o">Muhammad Afroz</p><p>Sab brands ke liye ek hi number</p></div>'''
    leg = "".join(f'<span>{ico(k)}{t}</span>' for k, t in [("ig", "Instagram"), ("yt", "YouTube"), ("fb", "Facebook"), ("web", "Website")])
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700'
            '&family=Poppins:wght@400;600&family=Noto+Nastaliq+Urdu:wght@500&display=swap" rel="stylesheet">'
            f'<style>{CSS}</style></head><body><header><p class="s">FOLLOW · SUBSCRIBE · LIKE</p><h1>MUSHTARI FAMILY</h1>'
            f'<p class="t">Hamare saare pages ek jagah. Scan karein aur join karein!</p><div class="legend">{leg}</div></header>'
            f'<div class="grid">{cards}</div><footer>YouTube par channel ka naam search karein · Instagram par @ handle search karein</footer></body></html>')


JS = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
const c=await b.newContext({viewport:{width:794,height:1123},deviceScaleFactor:3.125});const p=await c.newPage();
const n=process.argv[2];await p.goto('file://'+n+'.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
const jpg=await p.screenshot({type:'jpeg',quality:92});fs.writeFileSync(n+'.jpg',jpg);
await p.setContent('<html><head><style>@page{size:A4;margin:0}body{margin:0}</style></head><body><img src="data:image/jpeg;base64,'+jpg.toString('base64')+'" style="width:210mm;height:297mm;display:block"></body></html>');
await p.waitForTimeout(300);await p.pdf({path:n+'.pdf',width:'210mm',height:'297mm',printBackground:true});
await b.close();})();
"""
if __name__ == "__main__":
    base = f"{OUT}/mushtari-social-ids"
    open(base + ".html", "w").write(page()); js = f"{OUT}/_r.js"; open(js, "w").write(JS)
    subprocess.run(["node", js, base], check=True, cwd="/tmp"); os.remove(js); os.remove(base + ".html")
    print(base + ".pdf")
