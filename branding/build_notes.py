"""Mushtari Perfume: suggested fragrance notes sheet (A4 PDF).
Run: python3 branding/build_notes.py -> branding/out/perfume-notes.pdf
These are SUGGESTIONS (user asked 2026-12-18); the user confirms them against the real oils from his supplier."""
import os, subprocess

R = "/home/user/mushtari-videos"; A = f"{R}/branding/assets"; OUT = f"{R}/branding/out"
NOTES = [  # key, name, mood, inspired-by style, top, heart, base, accent
 ("tphit", "TP HIT", "Jeet ka jashn", "Bleu de Chanel", "Grapefruit, Lemon, Mint", "Ginger, Jasmine, Nutmeg", "Incense, Cedar, Sandalwood", "#2f8f5b"),
 ("moodswing", "MOOD SWING", "Loss ke baad sukoon", "LV Imagination", "Citron, Bergamot, Orange", "Black Tea, Ginger, Neroli", "Ambroxan, Guaiac Wood", "#8a5cc7"),
 ("stoploss", "STOP LOSS HUNT", "Ab aap ki baari, bold", "Dior Sauvage", "Bergamot, Pepper", "Lavender, Sichuan Pepper, Geranium", "Ambroxan, Cedar, Vetiver", "#b3263a"),
 ("cpi", "CPI", "News ka din, garam style", "Armani Code", "Lemon, Bergamot", "Star Anise, Olive Blossom", "Tonka Bean, Guaiac Wood, Leather", "#d08a2e"),
 ("ppi", "PPI", "Poora confidence", "Creed Aventus", "Pineapple, Blackcurrant, Apple", "Birch, Jasmine, Patchouli", "Musk, Oakmoss, Ambergris", "#c9a04a"),
 ("gold", "GOLD", "Sone jaisi shaan", "Baccarat Rouge 540", "Saffron, Jasmine", "Amberwood", "Ambergris, Cedar, Fir Resin", "#f0c75e"),
 ("silver", "SILVER", "Saaf aur sharp", "Acqua di Gio", "Bergamot, Lime, Sea Notes", "Jasmine, Rosemary", "White Musk, Cedar, Patchouli", "#c9d0d6"),
 ("bitcoin", "BITCOIN", "Black aur gold", "Tom Ford Ombre Leather", "Cardamom", "Leather, Jasmine", "Amber, Moss, Patchouli", "#f2a33a"),
 ("ethereum", "ETHEREUM", "Deep purple", "JPG Ultra Male", "Pear, Lavender, Mint", "Cinnamon, Clary Sage", "Vanilla, Amber, Cedar", "#7a6ff0"),
]
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;800&family=Cormorant+Garamond:ital,wght@1,600'
         '&family=Poppins:wght@300;400;500;600&display=swap" rel="stylesheet">')
CSS = """@page{size:A4;margin:0}*{margin:0;padding:0;box-sizing:border-box}html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:Poppins,sans-serif;color:#efe6d2;background:#0b0906}
.pg{width:210mm;height:297mm;padding:11mm 11mm 0;position:relative;background:radial-gradient(90% 50% at 50% 0%,#2a2010 0%,#0b0906 60%)}
.gold{background:linear-gradient(180deg,#fff2c4,#f0c867 40%,#b8862b 75%,#f3d27e);-webkit-background-clip:text;background-clip:text;color:transparent}
h1{font-family:Cinzel,serif;font-weight:800;font-size:23pt;letter-spacing:.08em;text-align:center}
.sub{text-align:center;font-family:'Cormorant Garamond',serif;font-style:italic;color:#e8be5c;font-size:13pt;margin-top:1mm}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm;margin-top:6mm}
.c{background:#15110b;border:.3mm solid rgba(232,190,92,.3);border-top:1.2mm solid var(--ac);border-radius:3mm;overflow:hidden}
.c img{width:100%;height:22mm;object-fit:cover;display:block}
.b{padding:2.6mm 3.2mm 3mm}
.n{font-family:Cinzel,serif;font-weight:800;font-size:10.5pt;color:#fff}
.m{font-size:7.2pt;color:var(--ac);font-weight:500;margin-top:.3mm}
.i{font-size:6.8pt;color:#a89a80;margin:1.2mm 0 1.6mm}
.i b{color:#efe6d2;font-weight:500}
.r{display:flex;gap:2mm;font-size:7.4pt;line-height:1.35;margin-top:1.1mm}
.r span{flex:none;width:10.5mm;font-weight:600;color:#e8be5c;font-size:6.6pt;letter-spacing:.06em}
.tw{margin-top:1.8mm;background:color-mix(in srgb,var(--ac) 22%,#15110b);border:.3mm solid var(--ac);border-radius:1.5mm;padding:1.2mm 1.8mm;font-size:7.4pt;line-height:1.35;color:#fff}
.tw span{display:block;font-size:5.8pt;font-weight:600;letter-spacing:.12em;color:#e8be5c}
.gd{margin-top:8mm;font-size:10.5pt;line-height:1.65}.gd h3{font-family:Cinzel,serif;color:#e8be5c;font-size:12.5pt;margin:6mm 0 1.5mm}.gd b{color:#fff}
.ft{position:absolute;left:11mm;right:11mm;bottom:8mm;font-size:7.2pt;color:#a89a80;line-height:1.5;border-top:.3mm solid rgba(232,190,92,.25);padding-top:2.5mm}
"""

TW = {'tphit': ('Saffron + Green Cardamom (desi spicy freshness)', 'Ambroxan + Cedar'), 'moodswing': ('Taif Rose + Cardamom Tea (karak chai calm)', 'White Musk + Benzoin'), 'stoploss': ('Smoky Oud + extra Black Pepper', 'Ambroxan + Oud'), 'cpi': ('Coffee + Cocoa (garam energy)', 'Tonka + Vanilla'), 'ppi': ('Green Mango + Smoked Birch (desi Aventus)', 'Musk + Oakmoss'), 'gold': ('Oud + Arabic Rose (golden oud)', 'Ambergris accord + Oud'), 'silver': ('Khus (Vetiver) + Sea Salt (thanda khus)', 'White Musk + Iso E Super'), 'bitcoin': ('Tobacco + Honey + Dates', 'Labdanum + Amber'), 'ethereum': ('Violet + Plum (purple twist)', 'Vanilla + Tonka')}

def card(k, n, mood, insp, top, heart, base, ac):
    t, fx = TW[k]
    rows = "".join(f'<div class="r"><span>{t}</span><div>{v}</div></div>' for t, v in (("TOP", top), ("HEART", heart), ("BASE", base)))
    rows += f'<div class="tw"><span>MUSHTARI TWIST</span>{t}</div><div class="r"><span>LASTING</span><div>{fx} + Mushtari DNA</div></div>'
    return (f'<div class="c" style="--ac:{ac}"><img src="file://{A}/perfume/{k}.jpg"><div class="b"><div class="n">{n}</div>'
            f'<div class="m">{mood}</div><div class="i">Inspired by: <b>{insp}</b></div>{rows}</div></div>')


GUIDE = """<section class="pg" style="page-break-before:always"><h1 class="gold" style="font-size:19pt">SAMPLE + LONG LASTING GUIDE</h1>
<div class="sub">Pehle sample, phir final</div>
<div class="gd">
<h3>1. Mushtari DNA (har perfume mein)</h3><p>Har bottle ke base mein thoda sa <b>Saffron + Amber + White Musk</b> (oil blend ka ~2-3%). Is se saari line ki ek pehchaan banegi: customer pehchaan lega ke ye Mushtari hai.</p>
<h3>2. Mushtari Twist (khushboo alag karne wala note)</h3><p>Har card par likha hua twist note oil blend mein <b>~5-10%</b> se shuru karein. Kam ho to khushboo copy jaisi rahegi, zyada ho to twist hi chha jayega. 5%, 8% aur 10% ke 3 sample banayein aur jo sab se achha lage wo final karein.</p>
<h3>3. Long lasting kaise</h3><p><b>Oil zyada:</b> Eau de Parfum mein 20-25% oil (Extrait ke liye 25-30%), baqi perfumer's alcohol.<br>
<b>Fixative:</b> har card ka LASTING wala note (Ambroxan, Musk, Oud, Vanilla, Tonka, Benzoin, Labdanum) base ko mazboot karta hai.<br>
<b>Maceration:</b> mix ke baad 3-4 hafte andhere aur thandi jagah rakhein, roz halka hilaayein. Phir 24-48 ghante fridge mein rakh kar filter karein.</p>
<h3>4. Sample test</h3><p>Paper strip aur haath par lagayein. 15 min, 2 ghante, 6 ghante aur 10 ghante baad sunghein aur likhte jayein. Jo 8 ghante se zyada chale aur twist mehsoos ho, wahi final.</p>
<h3>5. Zaroori</h3><p>Supplier se poochein ke har material safe limit (IFRA) ke andar hai. Box, bottle aur ads par doosre brands ke naam ya logo na lagayein; apne notes aur "Mushtari Twist" ko hi pehchaan banayein.</p>
<p style="margin-top:10mm;text-align:center"><b style="color:#e8be5c">mushtariperfume.com · Instagram @mushtariperfume · WhatsApp 0325-1556666</b></p>
</div></section>"""

html = (f'<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body><div class="pg">'
        f'<h1 class="gold">MUSHTARI PERFUME</h1><div class="sub">Fragrance Notes · Sample Formula Guide</div>'
        f'<div class="grid">{"".join(card(*x) for x in NOTES)}</div>'
        f'</div>' + GUIDE + '</body></html>')
f = f"{OUT}/perfume-notes.html"; open(f, "w").write(html)
js = f"{OUT}/_n.js"
open(js, "w").write("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:2});
await p.goto('file://"""+f+"""',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.pdf({path:'"""+OUT+"""/perfume-notes.pdf',width:'210mm',height:'297mm',printBackground:true});await p.screenshot({path:'"""+OUT+"""/perfume-notes.png',fullPage:true});await b.close();})();""")
subprocess.run(["node", js], check=True, cwd="/tmp"); os.remove(js); os.remove(f)
print(f"{OUT}/perfume-notes.pdf")
