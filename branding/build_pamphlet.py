"""One A4 page with 3 DL flyers (99 x 210 mm each) to cut: Gems, Perfume, Fancy Lights.
Run: python3 branding/build_pamphlet.py  -> branding/out/pamphlet/mushtari-3-pamphlet.{pdf,jpg}"""
import os, subprocess, qrcode

R = "/home/user/mushtari-videos"; A = f"{R}/branding/assets"; OUT = f"{R}/branding/out/pamphlet"
os.makedirs(OUT, exist_ok=True)
WAT = "0325-1556666"


def qr(data, path):
    if not os.path.exists(path):
        q = qrcode.QRCode(border=1, box_size=12); q.add_data(data); q.make(fit=True)
        q.make_image(fill_color="black", back_color="white").save(path)
    return path


WA_SVG = '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm4.5 12.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.7 11.7 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>'
WEB_SVG = '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm6.9 6h-2.9a15.7 15.7 0 0 0-1.4-3.6A8 8 0 0 1 18.9 8zM12 4c.8 1.2 1.5 2.5 1.9 4h-3.8c.4-1.5 1.1-2.8 1.9-4zM4.3 14a8 8 0 0 1 0-4h3.4a16.5 16.5 0 0 0 0 4H4.3zm.8 2h2.9c.3 1.3.8 2.5 1.4 3.6A8 8 0 0 1 5.1 16zM8 8H5.1a8 8 0 0 1 4.3-3.6C8.8 5.5 8.3 6.7 8 8zm4 12c-.8-1.2-1.5-2.5-1.9-4h3.8c-.4 1.5-1.1 2.8-1.9 4zm2.3-6H9.7a14.7 14.7 0 0 1 0-4h4.6a14.7 14.7 0 0 1 0 4zm.3 5.6c.6-1.1 1.1-2.3 1.4-3.6h2.9a8 8 0 0 1-4.3 3.6zm1.7-5.6a16.5 16.5 0 0 0 0-4h3.4a8 8 0 0 1 0 4h-3.4z"/></svg>'
IG_SVG = '<svg viewBox="0 0 24 24"><path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zM17.3 5.5a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4zM16.1 2.1C14.4 2 9.6 2 7.9 2.1 6.3 2.2 4.9 2.5 3.7 3.7S2.2 6.3 2.1 7.9C2 9.6 2 14.4 2.1 16.1c.1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.7.1 6.5.1 8.2 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.7.1-6.5 0-8.2-.1-1.6-.4-3-1.6-4.2S17.7 2.2 16.1 2.1zM19.8 18a3.3 3.3 0 0 1-1.9 1.9c-1.3.5-4.4.4-5.9.4s-4.6.1-5.9-.4A3.3 3.3 0 0 1 4.2 18c-.5-1.3-.4-4.4-.4-5.9s-.1-4.6.4-5.9A3.3 3.3 0 0 1 6.1 4.3c1.3-.5 4.4-.4 5.9-.4s4.6-.1 5.9.4a3.3 3.3 0 0 1 1.9 1.9c.5 1.3.4 4.4.4 5.9s.1 4.6-.4 5.9z"/></svg>'

BRANDS = [
    dict(k="gems", bg="#0c2a1b", acc="#e8c46a", ink="#eef5ef", mut="#bcd3c3",
         photo=f"{A}/gems-photo.png", pos="center 60%", logo=None,
         name="MUSHTARI<br>GEM &amp; JEWELLERS", urdu="اصلی پتھر، بھروسے کے ساتھ",
         tag="Natural Gemstones · Diamonds · Fine Jewelry",
         items="Yaqoot · Zamurrad · Neelam · Pukhraj · Feroza · Aqeeq · Heera · Moti",
         extra="Lab Certified · 100% Natural · Muhammad Afroz, Owner &amp; Gemologist",
         web="mushtarigemjewller.com", ig="@mushtarigems", qr=f"{A}/qr-gems.png"),
    dict(k="perfume", bg="#0b0906", acc="#e8be5c", ink="#f3ead6", mut="#bfb29a",
         photo=f"{A}/perfume-group.jpg", pos="center 55%", logo=f"{A}/perfume-logo.jpg",
         name="MUSHTARI<br>PERFUME", urdu=None,
         tag="Har Trader Ka, Har Mood",
         items="TP HIT · MOOD SWING · STOP LOSS HUNT · GOLD · SILVER · BITCOIN · ETHEREUM · CPI · PPI",
         extra="9 Luxury Eau de Parfum · 100 ml",
         web="mushtariperfume.com", ig="@mushtariperfume", qr=f"{A}/qr-perfume.png"),
    dict(k="lights", bg="#0b0a0d", acc="#e8be5c", ink="#f1ead9", mut="#bdb39e",
         photo=f"{A}/lights-cover.jpg", pos="center 30%", filt="brightness(1.15) contrast(1.12) saturate(1.1)", logo=f"{A}/lights-logo.png",
         name="MUSHTARI<br>FANCY LIGHTS", urdu=None,
         tag="Roshni jo dil jeet le",
         items="Crystal Chandeliers · LED Ring Lights · Wall Lights · Ceiling Lights",
         extra="Har light ki asli video website par",
         web="mushtarifancylight.com", ig=None,
         qr=qr("https://mushtarifancylight.com", f"{A}/qr-lights-web.png")),
]


def flyer(b):
    logo = f'<img class="lg" src="{b["logo"]}">' if b["logo"] else ""
    urdu = f'<p class="ur">{b["urdu"]}</p>' if b["urdu"] else ""
    ig = f'<div class="row">{IG_SVG}<span>{b["ig"]}</span></div>' if b["ig"] else ""
    return f'''<section class="fly" style="--bg:{b["bg"]};--acc:{b["acc"]};--ink:{b["ink"]};--mut:{b["mut"]}">
  <div class="ph" style="background-image:url('{b["photo"]}');background-position:{b["pos"]};filter:{b.get("filt","none")}"></div>
  <div class="fade"></div>
  <div class="txt">
    <div class="head">{logo}<h2>{b["name"]}</h2></div>
    {urdu}<p class="tag">{b["tag"]}</p>
    <p class="items">{b["items"]}</p>
    <p class="extra">{b["extra"]}</p>
    <div class="bot">
      <div class="rows"><div class="row big">{WA_SVG}<span>WhatsApp / Call <b>{WAT}</b></span></div>
        <div class="row">{WEB_SVG}<span>{b["web"]}</span></div>{ig}</div>
      <div class="qr"><img src="{b["qr"]}"><span>SCAN</span></div>
    </div>
  </div>
</section>'''


CSS = """
@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}
html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{width:210mm;height:297mm;font-family:Poppins,sans-serif;background:#fff;position:relative}
.fly{position:absolute;left:0;width:210mm;height:99mm;overflow:hidden;background:var(--bg);color:var(--ink)}
.ph{position:absolute;left:0;top:0;bottom:0;width:92mm;background-size:cover}
.fade{position:absolute;left:52mm;top:0;bottom:0;width:42mm;background:linear-gradient(90deg,transparent,var(--bg))}
.txt{position:absolute;left:88mm;right:7mm;top:6.5mm;bottom:6mm;display:flex;flex-direction:column}
.head{display:flex;align-items:center;gap:3.5mm}
.lg{width:17mm;height:17mm;border-radius:50%;object-fit:cover;border:.4mm solid var(--acc)}
h2{font-family:Cinzel,serif;font-weight:700;font-size:20pt;line-height:1.08;color:var(--acc);letter-spacing:.03em}
.ur{font-family:'Noto Nastaliq Urdu',serif;font-size:12.5pt;line-height:1.9;margin-top:1mm}
.tag{font-family:Cinzel,serif;font-size:12pt;letter-spacing:.06em;margin-top:1.5mm}
.items{font-size:9pt;color:var(--mut);margin-top:2.5mm;line-height:1.45}
.extra{font-size:8.8pt;color:var(--acc);margin-top:1.2mm}
.bot{margin-top:auto;display:flex;align-items:flex-end;justify-content:space-between;gap:3mm}
.row{display:flex;align-items:center;gap:2mm;font-size:8.6pt;margin-top:1.3mm}
.row.big{font-size:10pt}.row b{color:var(--acc)}
.row svg{width:4.2mm;height:4.2mm;fill:var(--acc);flex:none}
.qr{text-align:center}.qr img{width:21mm;height:21mm;background:#fff;padding:1mm;border-radius:1.2mm;display:block}
.qr span{font-size:6pt;letter-spacing:.2em;color:var(--mut)}
.cut{position:absolute;left:0;right:0;height:0;border-top:.35mm dashed #888;z-index:5}
.cut i{position:absolute;left:3mm;top:-3.2mm;font-style:normal;font-size:9pt;color:#555;background:#fff;padding:0 1mm}
"""


def page():
    body = ""
    for i, b in enumerate(BRANDS):
        body += flyer(b).replace('<section class="fly"', f'<section class="fly" ', 1).replace('class="fly" ', f'class="fly" data-i="{i}" ', 1)
    tops = "".join(f'.fly[data-i="{i}"]{{top:{i * 99}mm}}' for i in range(3))
    cuts = "".join(f'<div class="cut" style="top:{y}mm"><i>✂</i></div>' for y in (99, 198))
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700'
            '&family=Poppins:wght@400;600&family=Noto+Nastaliq+Urdu:wght@500&display=swap" rel="stylesheet">'
            f'<style>{CSS}{tops}</style></head><body>{body}{cuts}</body></html>')


JS = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
const c=await b.newContext({viewport:{width:794,height:1123},deviceScaleFactor:3.125});const p=await c.newPage();
const n=process.argv[2];await p.goto('file://'+n+'.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
const jpg=await p.screenshot({type:'jpeg',quality:92});fs.writeFileSync(n+'.jpg',jpg);
// PDF = the flattened JPEG, so every viewer and print shop sees the same colours
await p.setContent('<html><head><style>@page{size:A4;margin:0}body{margin:0}</style></head><body><img src="data:image/jpeg;base64,'+jpg.toString('base64')+'" style="width:210mm;height:297mm;display:block"></body></html>');
await p.waitForTimeout(300);await p.pdf({path:n+'.pdf',width:'210mm',height:'297mm',printBackground:true});
await b.close();})();
"""
if __name__ == "__main__":
    base = f"{OUT}/mushtari-3-pamphlet"
    open(base + ".html", "w").write(page()); js = f"{OUT}/_r.js"; open(js, "w").write(JS)
    subprocess.run(["node", js, base], check=True, cwd="/tmp"); os.remove(js); os.remove(base + ".html")
    print(base + ".pdf")
