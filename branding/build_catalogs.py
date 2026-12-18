"""Builds PDF catalogs (no prices) into branding/out/catalogs/: lights, perfume, gems.
Run: python3 branding/build_catalogs.py"""
import os, sys, importlib.util, subprocess, qrcode
from html import escape as e

R = "/home/user/mushtari-videos"
A = f"{R}/branding/assets"
OUT = f"{R}/branding/out/catalogs"
os.makedirs(OUT, exist_ok=True)
WA, WAT = "923251556666", "0325-1556666"
YT = ["@MUSHTARI287", "Afroz Merchant", "Mushtari Neki", "Mushtari-e-Wafa"]

# lights product list comes from the website builder so codes always match
spec = importlib.util.spec_from_file_location("fl", f"{R}/site/tools/build_fancylight_site.py")
src = open(spec.origin).read().split("e = html.escape")[0]
FL = {}; exec(src, FL)
LPROD, LCATS = FL["PRODUCTS"], dict(FL["CATS"])

PERFUMES = [  # file, name, mood, story
    ("tphit", "TP HIT", "TP hit hua? Ye lagao", "Jeet ka jashn. Jis din target lage, us din ki khushboo."),
    ("moodswing", "MOOD SWING", "Loss hua? Ye lagao", "Tension nahi. Ek spray, aur mood wapas set."),
    ("stoploss", "STOP LOSS HUNT", "Stop hunt hua? Ye lagao", "Market ne shikaar kiya? Ab aap ki baari."),
    ("cpi", "CPI", "CPI ka din? Ye lagao", "News ka din, market garam, aur aap ka style us se bhi zyada."),
    ("ppi", "PPI", "PPI news? Ye lagao", "Badi news ke waqt bhi poora confidence."),
    ("gold", "GOLD", "Gold trader? Ye lagao", "Gold traders ke liye, sone jaisi shaan."),
    ("silver", "SILVER", "Silver lover? Ye lagao", "Saaf, sharp aur classy, silver lovers ke liye."),
    ("bitcoin", "BITCOIN", "Crypto lover? Ye lagao", "Crypto ke deewanon ke liye, black aur gold."),
    ("ethereum", "ETHEREUM", "Crypto lover? Ye lagao", "Crypto ki doosri pehchaan, deep purple style."),
]

GEMS = [  # key, local name, urdu, english, colour, known sources, mohs
    ("yaqoot", "Yaqoot", "یاقوت", "Ruby", "Gehra surkh (laal)", "Burma, Mozambique, Sri Lanka", "9"),
    ("zamurrad", "Zamurrad", "زمرد", "Emerald", "Hara (sabz)", "Swat (Pakistan), Colombia, Zambia", "7.5 – 8"),
    ("neelam", "Neelam", "نیلم", "Blue Sapphire", "Gehra neela", "Sri Lanka (Ceylon), Kashmir, Burma", "9"),
    ("pukhraj", "Pukhraj", "پکھراج", "Yellow Sapphire", "Sunehra peela", "Sri Lanka, Thailand", "9"),
    ("feroza", "Feroza", "فیروزہ", "Turquoise", "Aasmani / firozi", "Iran (Nishapur), Tibet", "5 – 6"),
    ("aqeeq", "Aqeeq", "عقیق", "Agate", "Surkh, naranji aur kai rang", "Yemen, Brazil, India", "6.5 – 7"),
    ("heera", "Heera", "ہیرا", "Diamond", "Be-rang, chamakdar", "South Africa, Botswana, Russia", "10"),
    ("moti", "Moti", "موتی", "Pearl", "Safed, chamakdar", "Samandari (Basra, South Sea)", "2.5 – 4.5"),
    ("marjan", "Marjan", "مرجان", "Red Coral", "Surkh / naranji surkh", "Samandari (Italy, Japan)", "3 – 4"),
    ("lahsunia", "Lahsunia", "لہسنیا", "Cat's Eye (Chrysoberyl)", "Shehdi hara, beech mein lakeer", "Sri Lanka, India", "8.5"),
    ("gomed", "Gomed", "گومید", "Hessonite Garnet", "Shehdi naranji / bhoora", "Sri Lanka, India", "7 – 7.5"),
    ("durrenajaf", "Durr-e-Najaf", "درِ نجف", "Rock Crystal (Quartz)", "Be-rang, shaffaf", "Iraq, Brazil", "7"),
    ("garnet", "Garnet", "گارنیٹ", "Garnet", "Gehra maroon surkh", "India, Sri Lanka, Africa", "6.5 – 7.5"),
    ("katela", "Katela", "کٹیلا", "Amethyst", "Jamni (purple)", "Brazil, Uruguay, Zambia", "7"),
    ("zabarjad", "Zabarjad", "زبرجد", "Peridot", "Zaitooni hara", "Kohistan (Pakistan), Burma", "6.5 – 7"),
    ("sunela", "Sunela", "سنہلا", "Citrine", "Sunehra naranji", "Brazil, Bolivia", "7"),
    ("aquamarine", "Aquamarine", "ایکوامرین", "Aquamarine", "Halka samandari neela", "Gilgit-Baltistan (Pakistan), Brazil", "7.5 – 8"),
    ("bluetopaz", "Blue Topaz", "بلیو ٹوپاز", "Blue Topaz", "Chamakdar neela", "Brazil, Pakistan", "8"),
    ("tourmaline", "Tourmaline", "ٹورملین", "Tourmaline", "Gulabi, hara aur kai rang", "Gilgit-Baltistan (Pakistan), Brazil", "7 – 7.5"),
    ("lajward", "Lajward", "لاجورد", "Lapis Lazuli", "Gehra neela, sunehri zarre", "Badakhshan (Afghanistan)", "5 – 6"),
]
BIRTH = [("January", "Garnet"), ("February", "Katela (Amethyst)"), ("March", "Aquamarine"), ("April", "Heera (Diamond)"),
         ("May", "Zamurrad (Emerald)"), ("June", "Moti (Pearl)"), ("July", "Yaqoot (Ruby)"), ("August", "Zabarjad (Peridot)"),
         ("September", "Neelam (Sapphire)"), ("October", "Tourmaline"), ("November", "Sunela (Citrine)"), ("December", "Blue Topaz")]


def qr(data, path):
    if not os.path.exists(path):
        q = qrcode.QRCode(border=1, box_size=12); q.add_data(data); q.make(fit=True)
        q.make_image(fill_color="black", back_color="white").save(path)
    return path


ICON = {
    "wa": '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm4.5 12.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.7 11.7 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>',
    "web": '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm6.9 6h-2.9a15.7 15.7 0 0 0-1.4-3.6A8 8 0 0 1 18.9 8zM12 4c.8 1.2 1.5 2.5 1.9 4h-3.8c.4-1.5 1.1-2.8 1.9-4zM4.3 14a8 8 0 0 1 0-4h3.4a16.5 16.5 0 0 0 0 4H4.3zm.8 2h2.9c.3 1.3.8 2.5 1.4 3.6A8 8 0 0 1 5.1 16zM8 8H5.1a8 8 0 0 1 4.3-3.6C8.8 5.5 8.3 6.7 8 8zm4 12c-.8-1.2-1.5-2.5-1.9-4h3.8c-.4 1.5-1.1 2.8-1.9 4zm2.3-6H9.7a14.7 14.7 0 0 1 0-4h4.6a14.7 14.7 0 0 1 0 4zm.3 5.6c.6-1.1 1.1-2.3 1.4-3.6h2.9a8 8 0 0 1-4.3 3.6zm1.7-5.6a16.5 16.5 0 0 0 0-4h3.4a8 8 0 0 1 0 4h-3.4z"/></svg>',
    "ig": '<svg viewBox="0 0 24 24"><path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zM17.3 5.5a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4zM21.9 7.9c-.1-1.6-.4-3-1.6-4.2S17.7 2.2 16.1 2.1C14.4 2 9.6 2 7.9 2.1 6.3 2.2 4.9 2.5 3.7 3.7S2.2 6.3 2.1 7.9C2 9.6 2 14.4 2.1 16.1c.1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.7.1 6.5.1 8.2 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.7.1-6.5 0-8.2zM19.8 18a3.3 3.3 0 0 1-1.9 1.9c-1.3.5-4.4.4-5.9.4s-4.6.1-5.9-.4A3.3 3.3 0 0 1 4.2 18c-.5-1.3-.4-4.4-.4-5.9s-.1-4.6.4-5.9A3.3 3.3 0 0 1 6.1 4.3c1.3-.5 4.4-.4 5.9-.4s4.6-.1 5.9.4a3.3 3.3 0 0 1 1.9 1.9c.5 1.3.4 4.4.4 5.9s.1 4.6-.4 5.9z"/></svg>',
    "yt": '<svg viewBox="0 0 24 24"><path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.7 15V9l5.8 3-5.8 3z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24"><path d="M20 4H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm0 4-8 5-8-5V6l8 5 8-5v2z"/></svg>',
}

BASE_CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:Poppins,sans-serif;color:var(--ink);background:var(--bg)}
.page{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:var(--bg)}
.page:last-child{page-break-after:auto}
.cover .bgimg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cover .shade{position:absolute;inset:0}
.cover .in{position:absolute;left:0;right:0;text-align:center}
.serif{font-family:Cinzel,serif}
.ph{padding:14mm 13mm 0}
.ph header{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:.5mm solid var(--acc);padding-bottom:3mm;margin-bottom:6mm}
.ph header b{font-family:Cinzel,serif;font-size:15pt;letter-spacing:.08em;color:var(--acc)}
.ph header span{font-size:9pt;color:var(--mut)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:6mm}
.card{background:var(--panel);border-radius:4mm;overflow:hidden;border:.3mm solid var(--line)}
.card img{width:100%;display:block;object-fit:cover}
.card .b{padding:3.2mm 4mm 3.6mm}
.foot{position:absolute;bottom:8mm;left:13mm;right:13mm;display:flex;justify-content:space-between;font-size:8.5pt;color:var(--mut);border-top:.3mm solid var(--line);padding-top:2.5mm}
.contact .row{display:flex;align-items:center;gap:4mm;margin:3.2mm 0;font-size:12pt}
.contact svg{width:7mm;height:7mm;fill:var(--acc);flex:none}
"""
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Poppins:wght@300;400;600'
         '&family=Noto+Nastaliq+Urdu:wght@500&display=swap" rel="stylesheet">')


def doc(css, pages):
    return f'<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>{BASE_CSS}{css}</style></head><body>{"".join(pages)}</body></html>'


def foot(brand, n, total):
    return f'<div class="foot"><span>{brand} · WhatsApp {WAT}</span><span>Page {n} / {total}</span></div>'


def contact_rows(web, ig, extra=()):
    rows = [("wa", f"WhatsApp / Call: <b>{WAT}</b>")]
    if web: rows.append(("web", web))
    if ig: rows.append(("ig", f"Instagram: {ig}"))
    rows += list(extra)
    rows.append(("yt", "YouTube: " + " · ".join(YT)))
    return "".join(f'<div class="row">{ICON[i]}<span>{t}</span></div>' for i, t in rows)


def chunks(x, n): return [x[i:i + n] for i in range(0, len(x), n)]


# ---------------- LIGHTS ----------------
def lights():
    css = """:root{--bg:#0b0a0d;--panel:#16141b;--ink:#f1ead9;--mut:#9d947f;--acc:#e8be5c;--line:rgba(232,190,92,.22)}
.grid{grid-template-columns:1fr 1fr 1fr;gap:4.5mm}
.card img{height:55mm}
.card h3{font-family:Cinzel,serif;font-size:9.6pt;line-height:1.3;margin:1mm 0 0;color:#fff;min-height:2.6em}
.code{display:flex;justify-content:space-between;font-size:7pt;color:var(--acc);letter-spacing:.06em;text-transform:uppercase}
"""
    pages = []
    cover = f'''<section class="page cover">
  <img class="bgimg" src="{A}/lights-cover.jpg">
  <div class="shade" style="background:linear-gradient(rgba(11,10,13,.35),rgba(11,10,13,.1) 40%,rgba(11,10,13,.95) 78%)"></div>
  <div class="in" style="top:22mm"><img src="{A}/lights-logo.png" style="width:62mm;border-radius:50%;box-shadow:0 0 30mm rgba(232,190,92,.4)"></div>
  <div class="in" style="bottom:30mm">
    <p class="serif" style="font-size:12pt;letter-spacing:.4em;color:#fff">PRODUCT CATALOG</p>
    <h1 class="serif" style="font-size:40pt;line-height:1.1;color:#e8be5c;letter-spacing:.05em;margin:4mm 0">MUSHTARI<br>FANCY LIGHTS</h1>
    <p class="serif" style="font-size:15pt;color:#fff;letter-spacing:.12em">Roshni jo dil jeet le</p>
    <p style="font-size:10.5pt;color:#c9bfa8;margin-top:6mm">Chandeliers · Ring &amp; Modern · Ceiling Lights · Wall Lights</p>
    <p style="font-size:12pt;color:#fff;margin-top:5mm">WhatsApp {WAT} · mushtarifancylight.com</p>
  </div></section>'''
    pages.append(cover)
    items = [(f"MFL-{i + 1:02d}", n, name, cat) for i, (n, name, cat, v) in enumerate(LPROD)]
    imgs = {22: "p22", 26: "p26"}
    pp = chunks(items, 9); total = len(pp) + 2
    for k, grp in enumerate(pp):
        cards = "".join(f'''<div class="card"><img src="{A}/lights/p{n:02d}.jpg"><div class="b">
          <div class="code"><span>{e(LCATS[cat])}</span><span>{code}</span></div><h3>{e(name)}</h3></div></div>''' for code, n, name, cat in grp)
        pages.append(f'<section class="page ph"><header><b>MUSHTARI FANCY LIGHTS</b><span>Collection · page {k + 1}</span></header>'
                     f'<div class="grid">{cards}</div>{foot("Mushtari Fancy Lights", k + 2, total)}</section>')
    q = qr("https://mushtarifancylight.com", f"{A}/qr-lights-web.png")
    pages.append(f'''<section class="page ph contact" style="text-align:center">
  <div style="padding-top:20mm"><img src="{A}/lights-logo.png" style="width:52mm;border-radius:50%"></div>
  <h2 class="serif" style="font-size:26pt;color:#e8be5c;margin-top:6mm">Order Kaise Karein</h2>
  <p style="color:#c9bfa8;font-size:12pt;margin:3mm 0 8mm">Pasand ki light ka <b style="color:#fff">code</b> (maslan MFL-05) WhatsApp par bhejein.<br>Price, size aur delivery ki tafseel hum batayenge.</p>
  <div style="display:inline-block;text-align:left;background:#16141b;border:.4mm solid rgba(232,190,92,.4);border-radius:5mm;padding:6mm 9mm">
    {contact_rows("mushtarifancylight.com", "@mushtarifancylights", [("mail", "mushtarifancylight@gmail.com")])}</div>
  <div style="margin-top:10mm"><img src="{q}" style="width:40mm;border:2mm solid #fff;border-radius:2mm"><p style="font-size:10pt;color:#e8be5c;margin-top:2mm;letter-spacing:.1em">SCAN · ASLI VIDEOS DEKHEIN</p></div>
  {foot("Mushtari Fancy Lights", total, total)}</section>''')
    return doc(css, pages)


# ---------------- PERFUME ----------------
def perfume():
    P = f"{R}/site/mushtari-perfume/img"
    css = """:root{--bg:#0b0906;--panel:#15110b;--ink:#efe6d2;--mut:#a89a80;--acc:#e8be5c;--line:rgba(232,190,92,.22)}
.grid{grid-template-columns:1fr 1fr 1fr;gap:4.5mm}
.card img{height:47mm}
.mood{color:var(--acc);font-size:8.5pt;font-weight:600;text-transform:uppercase;letter-spacing:.05em}
.card h3{font-family:Cinzel,serif;font-size:10.5pt;margin:.8mm 0 1mm;color:#fff}
.card p.s{font-size:7.8pt;min-height:3em;color:var(--mut);line-height:1.4}
.card p.m{font-size:7.8pt;color:#7d725e;margin-top:1.6mm}
"""
    pages = [f'''<section class="page cover">
  <img class="bgimg" src="{A}/perfume-group.jpg">
  <div class="shade" style="background:linear-gradient(rgba(11,9,6,.88),rgba(11,9,6,.25) 34%,rgba(11,9,6,.3) 55%,rgba(11,9,6,.96) 80%)"></div>
  <div class="in" style="top:16mm"><img src="{A}/perfume-logo.jpg" style="width:44mm;border-radius:50%"></div>
  <div class="in" style="bottom:28mm">
    <p class="serif" style="font-size:12pt;letter-spacing:.4em;color:#fff">PRODUCT CATALOG</p>
    <h1 class="serif" style="font-size:42pt;color:#e8be5c;letter-spacing:.05em;margin:3mm 0">MUSHTARI PERFUME</h1>
    <p class="serif" style="font-size:15pt;color:#fff;letter-spacing:.1em">Har Trader Ka, Har Mood</p>
    <p style="font-size:10.5pt;color:#c9bfa8;margin-top:5mm">9 luxury Eau de Parfum · 100 ml</p>
    <p style="font-size:12pt;color:#fff;margin-top:5mm">WhatsApp {WAT} · mushtariperfume.com</p>
  </div></section>''']
    pp = chunks(PERFUMES, 9); total = len(pp) + 3
    for k, grp in enumerate(pp):
        cards = "".join(f'''<div class="card"><img src="{A}/perfume/{f}.jpg"><div class="b"><p class="mood">{e(m)}</p>
          <h3>MUSHTARI {e(n)}</h3><p class="s">{e(s)}</p><p class="m">Eau de Parfum · 100 ml</p></div></div>''' for f, n, m, s in grp)
        pages.append(f'<section class="page ph"><header><b>MUSHTARI PERFUME</b><span>The Collection</span></header>'
                     f'<div class="grid">{cards}</div>{foot("Mushtari Perfume", k + 2, total)}</section>')
    guide = [("TP lage", "TP HIT"), ("Loss hua", "MOOD SWING"), ("Stop hunt hua", "STOP LOSS HUNT"), ("Gold trade", "GOLD"),
             ("Silver trade", "SILVER"), ("CPI / PPI news", "CPI / PPI"), ("Crypto trade", "BITCOIN / ETHEREUM")]
    rows = "".join(f'<div style="display:flex;justify-content:space-between;padding:4.2mm 6mm;border-bottom:.3mm solid rgba(232,190,92,.2);font-size:13pt"><span>{a}</span><b class="serif" style="color:#e8be5c">{b}</b></div>' for a, b in guide)
    pages.append(f'''<section class="page ph"><header><b>MUSHTARI PERFUME</b><span>Mood Guide</span></header>
  <h2 class="serif" style="text-align:center;color:#e8be5c;font-size:24pt;margin:6mm 0 2mm">Aaj ka mood?</h2>
  <p style="text-align:center;color:#a89a80;margin-bottom:8mm">Aaj market mein kya hua? Us hisaab se khushboo chunein</p>
  <div style="max-width:150mm;margin:0 auto">{rows}</div>
  <img src="{A}/perfume-group.jpg" style="width:100%;height:80mm;object-fit:cover;border-radius:4mm;margin-top:12mm">
  {foot("Mushtari Perfume", total - 1, total)}</section>''')
    pages.append(f'''<section class="page ph contact" style="text-align:center">
  <div style="padding-top:22mm"><img src="{A}/perfume-logo.jpg" style="width:48mm;border-radius:50%"></div>
  <h2 class="serif" style="font-size:26pt;color:#e8be5c;margin-top:6mm">Order Karein</h2>
  <p style="color:#c9bfa8;font-size:12pt;margin:3mm 0 8mm">Perfume ka naam WhatsApp par bhejein. Price aur delivery ki tafseel hum batayenge.</p>
  <div style="display:inline-block;text-align:left;background:#15110b;border:.4mm solid rgba(232,190,92,.4);border-radius:5mm;padding:6mm 9mm">
    {contact_rows("mushtariperfume.com", "@mushtariperfume", [("mail", "mushtariperfume@gmail.com")])}</div>
  <div style="margin-top:10mm"><img src="{A}/qr-perfume.png" style="width:40mm;border:2mm solid #fff;border-radius:2mm"><p style="font-size:10pt;color:#e8be5c;margin-top:2mm;letter-spacing:.1em">SCAN · WEBSITE</p></div>
  {foot("Mushtari Perfume", total, total)}</section>''')
    return doc(css, pages)


# ---------------- GEMS ----------------
def gems():
    css = """:root{--bg:#fbf8f1;--panel:#fff;--ink:#14261c;--mut:#6c7468;--acc:#0f5b37;--gold:#b8862f;--line:rgba(15,91,55,.18)}
.ph header b{color:var(--acc)}
.grid{grid-template-columns:repeat(4,1fr);gap:4mm}
.card img{height:40mm}
.card .b{padding:2.6mm 3.4mm 3mm}
.nm{display:flex;justify-content:space-between;align-items:baseline}
.nm h3{font-family:Cinzel,serif;font-size:9.6pt;color:var(--acc)}
.ur{font-family:'Noto Nastaliq Urdu',serif;font-size:9.5pt;color:var(--gold);line-height:1.6}
.en{font-size:7.8pt;font-weight:600;color:var(--ink);margin-top:-1mm}
.kv{font-size:7pt;color:var(--mut);line-height:1.45;margin-top:1mm}
.kv b{color:var(--ink);font-weight:600}
"""
    pages = [f'''<section class="page cover" style="background:#0c2a1b">
  <img class="bgimg" src="{A}/gems-photo.png" style="opacity:.85">
  <div class="shade" style="background:linear-gradient(rgba(8,30,19,.9),rgba(8,30,19,.2) 36%,rgba(8,30,19,.35) 55%,rgba(8,30,19,.97) 80%)"></div>
  <div class="in" style="top:18mm"><p class="serif" style="font-size:12pt;letter-spacing:.4em;color:#e8d29a">GEMSTONE CATALOG</p></div>
  <div class="in" style="bottom:28mm">
    <h1 class="serif" style="font-size:36pt;color:#e8c46a;letter-spacing:.04em;line-height:1.15">MUSHTARI<br>GEM &amp; JEWELLERS</h1>
    <p style="font-family:'Noto Nastaliq Urdu',serif;font-size:18pt;color:#fff;margin-top:3mm">اصلی پتھر، بھروسے کے ساتھ</p>
    <p style="font-size:10.5pt;color:#cfe0d4;margin-top:3mm">Natural Gemstones · Diamonds · Fine Jewelry</p>
    <p style="font-size:10pt;color:#cfe0d4;margin-top:1mm">Muhammad Afroz · Owner &amp; Gemologist</p>
    <p style="font-size:12pt;color:#fff;margin-top:5mm">WhatsApp {WAT} · mushtarigemjewller.com</p>
  </div></section>''']
    pp = chunks(GEMS, 12); total = len(pp) + 3
    for k, grp in enumerate(pp):
        cards = "".join(f'''<div class="card"><img src="{A}/gems/{key}.jpg"><div class="b">
          <div class="nm"><h3>{e(nm)}</h3><span class="ur">{ur}</span></div><p class="en">{e(en)}</p>
          <p class="kv"><b>Rang:</b> {e(col)}<br><b>Mashhoor:</b> {e(src)}<br><b>Sakhti (Mohs):</b> {mohs}</p></div></div>''' for key, nm, ur, en, col, src, mohs in grp)
        pages.append(f'<section class="page ph"><header><b>MUSHTARI GEM &amp; JEWELLERS</b><span>Gemstones · page {k + 1}</span></header>'
                     f'<div class="grid">{cards}</div>'
                     f'<p style="font-size:7.5pt;color:#8a8f86;margin-top:4mm;text-align:center">Tasveerein sirf pehchaan ke liye hain. Har asli pathar ki photo, video, wazan (carat) aur certificate WhatsApp par bheje jaate hain.</p>'
                     f'{foot("Mushtari Gem &amp; Jewellers", k + 2, total)}</section>')
    bi = {"Garnet": "garnet", "Katela (Amethyst)": "katela", "Aquamarine": "aquamarine", "Heera (Diamond)": "heera", "Zamurrad (Emerald)": "zamurrad",
          "Moti (Pearl)": "moti", "Yaqoot (Ruby)": "yaqoot", "Zabarjad (Peridot)": "zabarjad", "Neelam (Sapphire)": "neelam", "Tourmaline": "tourmaline",
          "Sunela (Citrine)": "sunela", "Blue Topaz": "bluetopaz"}
    cells = "".join(f'''<div style="background:#fff;border:.3mm solid var(--line);border-radius:4mm;padding:3mm;text-align:center">
      <img src="{A}/gems/{bi[s]}.jpg" style="width:30mm;height:30mm;object-fit:cover;border-radius:50%">
      <p class="serif" style="color:var(--acc);font-size:11pt;margin-top:2mm">{m}</p><p style="font-size:9pt">{e(s)}</p></div>''' for m, s in BIRTH)
    pages.append(f'''<section class="page ph"><header><b>MUSHTARI GEM &amp; JEWELLERS</b><span>Birthstones</span></header>
  <h2 class="serif" style="text-align:center;color:var(--acc);font-size:22pt;margin:2mm 0 1mm">Birthstones</h2>
  <p style="text-align:center;color:var(--mut);margin-bottom:6mm">Apne mahine ka pathar dekhiye</p>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:4mm">{cells}</div>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:4mm;margin-top:9mm;text-align:center;font-size:9pt">
    <div><b class="serif" style="color:var(--acc);font-size:11pt">Lab Certified</b><br>Har pathar ke saath certificate</div>
    <div><b class="serif" style="color:var(--acc);font-size:11pt">100% Natural</b><br>Asli, qudrati pathar</div>
    <div><b class="serif" style="color:var(--acc);font-size:11pt">Fine Jewelry</b><br>Anguthi, pendant, custom design</div>
    <div><b class="serif" style="color:var(--acc);font-size:11pt">Delivery</b><br>Pure Pakistan mein</div></div>
  {foot("Mushtari Gem &amp; Jewellers", total - 1, total)}</section>''')
    pages.append(f'''<section class="page ph contact" style="text-align:center">
  <h2 class="serif" style="font-size:26pt;color:var(--acc);margin-top:28mm">Mashwara &amp; Order</h2>
  <p style="color:var(--mut);font-size:12pt;margin:3mm 0 8mm">Pathar ka naam WhatsApp par bhejein. Photo, video, wazan aur certificate hum bhejenge.</p>
  <div style="display:inline-block;text-align:left;background:#fff;border:.4mm solid var(--line);border-radius:5mm;padding:6mm 9mm">
    {contact_rows("mushtarigemjewller.com", "@mushtarigems", [("ig", "Facebook: @MushtriGemstone"), ("mail", "mushtrigemstone@gmail.com")])}</div>
  <div style="margin-top:10mm"><img src="{A}/qr-gems.png" style="width:40mm;border:2mm solid #fff;border-radius:2mm;box-shadow:0 0 0 .3mm #ccc"><p style="font-size:10pt;color:var(--acc);margin-top:2mm;letter-spacing:.1em">SCAN · WEBSITE</p></div>
  <p class="serif" style="margin-top:12mm;color:var(--gold);font-size:12pt">Muhammad Afroz · Owner &amp; Gemologist</p>
  {foot("Mushtari Gem &amp; Jewellers", total, total)}</section>''')
    return doc(css, pages)


JS = r"""
// Cover pages are flattened to one plain sRGB JPEG so every phone PDF viewer shows the same colours.
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
const c=await b.newContext({viewport:{width:794,height:1123},deviceScaleFactor:2.5});const p=await c.newPage();
for(const n of process.argv.slice(2)){await p.goto('file://'+n+'.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
 await p.waitForTimeout(800);
 const cov=await p.$('.page.cover');const jpg=await cov.screenshot({type:'jpeg',quality:90});
 require('fs').writeFileSync(n+'-cover.jpg',jpg);
 await p.evaluate(d=>{const s=document.querySelector('.page.cover');s.removeAttribute('style');
   s.innerHTML='<img src="data:image/jpeg;base64,'+d+'" style="width:210mm;height:297mm;display:block">';},jpg.toString('base64'));
 await p.waitForTimeout(300);
 await p.pdf({path:n+'.pdf',width:'210mm',height:'297mm',printBackground:true});}
await b.close();})();
"""
if __name__ == "__main__":
    names = []
    for k, fn in [("lights", lights), ("perfume", perfume), ("gems", gems)]:
        base = f"{OUT}/{k}-catalog"; open(base + ".html", "w").write(fn()); names.append(base)
    js = f"{OUT}/_render.js"; open(js, "w").write(JS)
    subprocess.run(["node", js, *names], check=True, cwd="/tmp")
    os.remove(js); [os.remove(n + ".html") for n in names]
    print("\n".join(n + ".pdf" for n in names))
