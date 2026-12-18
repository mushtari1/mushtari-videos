"""Company profiles (2-page A4, print-ready PDF) for Mushtari Perfume, Mushtari Fancy Lights and Mushtari Gem & Jewellers.
Run: python3 branding/build_profiles.py   -> branding/out/profiles/<brand>-company-profile.pdf
Facts only from the brand sites/catalogs: no prices, no invented years, addresses or awards."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_catalogs as C

A, WAT = C.A, C.WAT
OUT = f"{C.R}/branding/out/profiles"; os.makedirs(OUT, exist_ok=True)
OWNER = "Muhammad Afroz"

BRANDS = {
 "perfume": dict(
  name="MUSHTARI PERFUME", tag="Har Trader Ka, Har Mood", hero=f"{A}/perfume-group.jpg", logo=f"{A}/perfume-logo.jpg", role="Founder",
  web="mushtariperfume.com", ig="@mushtariperfume", fb=None, mail="mushtariperfume@gmail.com", qr=f"{A}/qr-perfume.png",
  css=":root{--bg:#0b0906;--panel:#15110b;--ink:#efe6d2;--mut:#a89a80;--acc:#e8be5c;--line:rgba(232,190,92,.25)}",
  about=("Mushtari Perfume is a luxury fragrance brand made for traders. Every scent in our collection is named after a "
         "moment in the market, from the joy of a TP HIT to the calm you need after a MOOD SWING. Nine Eau de Parfum "
         "fragrances, one for every mood, every trade and every day."),
  offer=[("9 Signature Scents", "TP Hit, Mood Swing, Stop Loss Hunt, CPI, PPI, Gold, Silver, Bitcoin, Ethereum"),
         ("Eau de Parfum", "Every bottle is 100 ml Eau de Parfum"),
         ("Mood Guide", "Choose your scent by what happened in the market today"),
         ("Gifting", "A unique gift for the trader in your life")],
  why=[("A scent for every mood", "Built around the real emotions of trading"),
       ("Easy ordering", "Send the perfume name on WhatsApp and we guide you"),
       ("Personal advice", "Not sure which one? We help you choose"),
       ("One brand, one family", "Part of the Mushtari family of brands")],
  gallery=[f"{A}/perfume/{f}.jpg" for f in ("tphit", "moodswing", "stoploss", "gold", "bitcoin", "silver")],
  gallery_cap=["TP HIT", "MOOD SWING", "STOP LOSS HUNT", "GOLD", "BITCOIN", "SILVER"],
  steps=["Pick your perfume from the catalog or mushtariperfume.com", "Send its name on WhatsApp 0325-1556666", "We share the price and delivery details"]),
 "lights": dict(
  name="MUSHTARI FANCY LIGHTS", tag="Roshni jo dil jeet le", hero=f"{A}/lights-cover.jpg", logo=f"{A}/lights-logo.png", role="Owner",
  web="mushtarifancylight.com", ig="@mushtarifancylights", fb=None, mail="mushtarifancylight@gmail.com", qr=f"{A}/qr-lights-web.png",
  css=":root{--bg:#0b0a0d;--panel:#16141b;--ink:#f1ead9;--mut:#9d947f;--acc:#e8be5c;--line:rgba(232,190,92,.25)}",
  about=("Mushtari Fancy Lights brings decorative lighting that changes the feel of a room. From grand chandeliers to "
         "modern ring lights, ceiling and wall lights, we help homes and offices shine. Every design in our catalog is "
         "shown with real videos from our own shop, so you see exactly what you get."),
  offer=[("Chandeliers", "Classic and crystal chandeliers for halls and drawing rooms"),
         ("Ring &amp; Modern", "Modern ring and designer lights"),
         ("Ceiling Lights", "Ceiling fittings for every room"),
         ("Wall Lights", "Wall and decor lights for a warm touch")],
  why=[("Real shop videos", "No fake pictures: see the real light before you order"),
       ("Product codes", "Every light has a code (e.g. MFL-05) for easy ordering"),
       ("Guidance", "We help you pick the right size and style for your room"),
       ("Easy ordering", "Order on WhatsApp 0325-1556666")],
  gallery=[f"{A}/lights/p{n:02d}.jpg" for n in (1, 5, 9, 14, 20, 26)],
  gallery_cap=None,
  steps=["Choose a light and note its code from the catalog or website", "Send the code on WhatsApp 0325-1556666", "We share the price, size and delivery details"]),
 "gems": dict(
  name="MUSHTARI GEM &amp; JEWELLERS", tag="اصلی پتھر، بھروسے کے ساتھ", hero=f"{A}/gems-photo.png", logo=None, role="Owner &amp; Gemologist",
  web="mushtarigemjewller.com", ig="@mushtarigems", fb="@MushtriGemstone", mail="mushtrigemstone@gmail.com", qr=f"{A}/qr-gems.png",
  css=":root{--bg:#0c2a1b;--panel:#123826;--ink:#f4efe0;--mut:#b9cdbf;--acc:#e8c46a;--line:rgba(232,196,106,.28)}",
  about=("Mushtari Gem &amp; Jewellers deals in natural gemstones, diamonds and fine jewelry. From Yaqoot, Zamurrad and "
         "Neelam to Feroza, Aqeeq and Durr-e-Najaf, we help every customer find the right stone with honest guidance. "
         "Our motto is simple: asli pathar, bharose ke saath."),
  offer=[("Natural Gemstones", "20+ gemstones: Yaqoot, Zamurrad, Neelam, Pukhraj, Feroza, Aqeeq and more"),
         ("Diamonds", "Heera and fine diamond pieces"),
         ("Fine Jewelry", "Rings, pendants and custom designs"),
         ("Birthstones", "Find the stone of your birth month")],
  why=[("100% Natural", "Asli, qudrati pathar"),
       ("Lab Certified", "A certificate with every stone"),
       ("Full details", "Photo, video and weight (carat) of the real stone on WhatsApp"),
       ("Delivery", "All over Pakistan")],
  gallery=[f"{A}/gems/{k}.jpg" for k in ("yaqoot", "zamurrad", "neelam", "pukhraj", "feroza", "aqeeq")],
  gallery_cap=["YAQOOT · Ruby", "ZAMURRAD · Emerald", "NEELAM · Sapphire", "PUKHRAJ · Yellow Sapphire", "FEROZA · Turquoise", "AQEEQ · Agate"],
  steps=["Pick your stone from the catalog or mushtarigemjewller.com", "Send its name on WhatsApp 0325-1556666", "We send photo, video, weight and certificate"]),
}

CSS = """
.hero{position:relative;height:106mm;overflow:hidden}
.hero img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hero .sh{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,.05) 35%,rgba(0,0,0,.25) 60%,var(--bg) 100%)}
.hero .t{position:absolute;left:0;right:0;bottom:8mm;text-align:center}
.hero .lg{position:absolute;top:10mm;left:0;right:0;text-align:center}
.hero .lg img{width:30mm;height:30mm;border-radius:50%;object-fit:cover;box-shadow:0 0 0 1mm var(--acc)}
.kick{font-family:Cinzel,serif;letter-spacing:.45em;font-size:10pt;color:#fff}
h1{font-family:Cinzel,serif;color:var(--acc);font-size:32pt;letter-spacing:.04em;line-height:1.1;margin:2mm 0}
.tg{font-family:Cinzel,serif;color:#fff;font-size:13pt;letter-spacing:.1em}
.tg.ur{font-family:'Noto Nastaliq Urdu',serif;letter-spacing:0;font-size:16pt}
.body{padding:5mm 14mm 0}
h2{font-family:Cinzel,serif;color:var(--acc);font-size:14pt;letter-spacing:.08em;margin:0 0 3mm;display:flex;align-items:center;gap:3mm}
h2::after{content:"";flex:1;height:.3mm;background:var(--line)}
p.ab{font-size:10.5pt;line-height:1.6;color:var(--ink);margin-bottom:5mm}
.g4{display:grid;grid-template-columns:1fr 1fr;gap:3mm;margin-bottom:5mm}
.it{background:var(--panel);border:.3mm solid var(--line);border-left:1.2mm solid var(--acc);border-radius:2.5mm;padding:3mm 4mm}
.it b{font-family:Cinzel,serif;font-size:10pt;color:var(--acc);display:block;margin-bottom:1mm}
.it span{font-size:8.6pt;color:var(--mut);line-height:1.45}
.gal{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm;margin-bottom:7mm}
.gal div{background:var(--panel);border:.3mm solid var(--line);border-radius:3mm;overflow:hidden}
.gal img{width:100%;height:52mm;object-fit:cover;display:block}
.gal p{font-family:Cinzel,serif;font-size:8.5pt;color:var(--acc);text-align:center;padding:2mm 1mm}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm;margin-bottom:7mm}
.st{text-align:center;background:var(--panel);border:.3mm solid var(--line);border-radius:3mm;padding:4mm 3mm}
.st i{font-style:normal;display:inline-flex;width:9mm;height:9mm;border-radius:50%;background:var(--acc);color:#111;font-weight:600;align-items:center;justify-content:center;margin-bottom:2mm}
.st p{font-size:9pt;line-height:1.45}
.ct{display:flex;gap:8mm;align-items:center;background:var(--panel);border:.4mm solid var(--line);border-radius:4mm;padding:5mm 7mm}
.ct .contact{flex:1}
.ct .contact .row{font-size:10.5pt;margin:2.2mm 0}
.ct .contact svg{width:5.5mm;height:5.5mm}
.ct .q{text-align:center}
.ct .q img{width:34mm;border:1.5mm solid #fff;border-radius:2mm;display:block}
.ct .q p{font-size:8pt;color:var(--acc);margin-top:1.5mm;letter-spacing:.1em}
.own{text-align:center;margin-top:6mm;font-family:Cinzel,serif;color:var(--acc);font-size:11pt}
"""


def profile(k, b):
    tg_cls = "tg ur" if k == "gems" else "tg"
    logo = f'<div class="lg"><img src="{b["logo"]}"></div>' if b["logo"] else ""
    item = lambda t, d: f'<div class="it"><b>{t}</b><span>{d}</span></div>'
    caps = b["gallery_cap"] or [None] * 6
    gal = "".join(f'<div><img src="{g}">' + (f'<p>{c}</p>' if c else '') + '</div>' for g, c in zip(b["gallery"], caps))
    extra = ([("ig", f"Facebook: {b['fb']}")] if b["fb"] else []) + [("mail", b["mail"])]
    p1 = f'''<section class="page">
 <div class="hero"><img class="bg" src="{b['hero']}"><div class="sh"></div>{logo}
  <div class="t"><p class="kick">COMPANY PROFILE</p><h1>{b['name']}</h1><p class="{tg_cls}">{b['tag']}</p></div></div>
 <div class="body"><h2>About Us</h2><p class="ab">{b['about']}</p>
  <h2>What We Offer</h2><div class="g4">{"".join(item(*x) for x in b['offer'])}</div>
  <h2>Why Choose Us</h2><div class="g4">{"".join(item(*x) for x in b['why'])}</div></div>
 {C.foot(b['name'].title().replace('&Amp;', '&amp;'), 1, 2)}</section>'''
    p2 = f'''<section class="page"><div class="body" style="padding-top:14mm">
  <h2>Our Collection</h2><div class="gal">{gal}</div>
  <h2>How To Order</h2><div class="steps">{"".join(f'<div class="st"><i>{i + 1}</i><p>{s}</p></div>' for i, s in enumerate(b['steps']))}</div>
  <h2>Contact Us</h2><div class="ct"><div class="contact">{C.contact_rows(b['web'], b['ig'], extra)}</div>
   <div class="q"><img src="{b['qr']}"><p>SCAN · WEBSITE</p></div></div>
  <p class="own">{OWNER} · {b['role']}</p></div>
 {C.foot(b['name'].title().replace('&Amp;', '&amp;'), 2, 2)}</section>'''
    return C.doc(b["css"] + CSS, [p1, p2])


JS = r"""
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:2});
for(const n of process.argv.slice(2)){await p.goto('file://'+n+'.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
 await p.waitForTimeout(800);await p.pdf({path:n+'.pdf',width:'210mm',height:'297mm',printBackground:true});
 const s=await p.$$('section.page');for(let i=0;i<s.length;i++) await s[i].screenshot({path:n+'-p'+(i+1)+'.png'});}
await b.close();})();
"""
if __name__ == "__main__":
    names = []
    for k, b in BRANDS.items():
        base = f"{OUT}/{k}-company-profile"; open(base + ".html", "w").write(profile(k, b)); names.append(base)
    js = f"{OUT}/_render.js"; open(js, "w").write(JS)
    subprocess.run(["node", js, *names], check=True, cwd="/tmp")
    os.remove(js); [os.remove(n + ".html") for n in names]
    print("\n".join(n + ".pdf" for n in names))
