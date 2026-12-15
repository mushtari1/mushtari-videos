"""Builds site/mushtari-perfume/index.html. Edit PERFUMES / CONTACT below, then: python3 site/tools/build_perfume_site.py"""
import html, os
CONTACT = {
    "whatsapp": "923251556666",        # e.g. "923001234567" (country code, no +). Empty = buttons open Instagram DM.
    "instagram": "",         # perfume page handle without @, e.g. "mushtariperfume"
    "price_text": "Price: DM karein",
}
PERFUMES = [  # (file, name, mood line, short story, colour)
 ("tphit", "TP HIT", "TP hit hua? Ye lagao", "Jeet ka jashn. Jis din target lage, us din ki khushboo.", "#3fdc7a"),
 ("moodswing", "MOOD SWING", "Loss hua? Ye lagao", "Tension nahi. Ek spray, aur mood wapas set.", "#b48cff"),
 ("stoploss", "STOP LOSS HUNT", "Stop hunt hua? Ye lagao", "Market ne shikaar kiya? Ab aap ki baari.", "#ff5a5a"),
 ("cpi", "CPI", "CPI ka din? Ye lagao", "News ka din, market garam, aur aap ka style us se bhi zyada.", "#e8be5c"),
 ("ppi", "PPI", "PPI news? Ye lagao", "Badi news ke waqt bhi poora confidence.", "#e8be5c"),
 ("gold", "GOLD", "Gold trader? Ye lagao", "Gold traders ke liye, sone jaisi shaan.", "#f2c94c"),
 ("silver", "SILVER", "Silver lover? Ye lagao", "Saaf, sharp aur classy, silver lovers ke liye.", "#d9dee8"),
 ("bitcoin", "BITCOIN", "Crypto lover? Ye lagao", "Crypto ke deewanon ke liye, black aur gold.", "#f7a531"),
 ("ethereum", "ETHEREUM", "Crypto lover? Ye lagao", "Crypto ki doosri pehchaan, deep purple style.", "#9f95ff"),
]
GUIDE = [("TP lage", "TP HIT"), ("Loss hua", "MOOD SWING"), ("Stop hunt hua", "STOP LOSS HUNT"), ("Gold trade", "GOLD"),
         ("Silver trade", "SILVER"), ("CPI / PPI news", "CPI / PPI"), ("Crypto trade", "BITCOIN / ETHEREUM")]

def order_link(name):
    msg = f"Assalam o Alaikum! Mujhe Mushtari {name} perfume order karna hai."
    if CONTACT["whatsapp"]:
        from urllib.parse import quote
        return f"https://wa.me/{CONTACT['whatsapp']}?text={quote(msg)}"
    if CONTACT["instagram"]: return f"https://ig.me/m/{CONTACT['instagram']}"
    return "#contact"

e = html.escape
cards = "\n".join(f'''      <article class="card" style="--c:{c}">
        <div class="ph"><img src="img/{f}.webp" alt="Mushtari {e(n)} Eau de Parfum 100 ml" loading="lazy" width="900" height="900"></div>
        <div class="body">
          <p class="mood">{e(m)}</p>
          <h3>MUSHTARI {e(n)}</h3>
          <p class="story">{e(s)}</p>
          <p class="meta">Eau de Parfum · 100 ml · {e(CONTACT["price_text"])}</p>
          <a class="btn" href="{order_link(n)}" target="_blank" rel="noopener">Order karein</a>
        </div>
      </article>''' for f, n, m, s, c in PERFUMES)
guide = "\n".join(f'        <li><span>{e(a)}</span><b>{e(b)}</b></li>' for a, b in GUIDE)
ig = f'<a href="https://instagram.com/{CONTACT["instagram"]}" target="_blank" rel="noopener">Instagram @{e(CONTACT["instagram"])}</a>' if CONTACT["instagram"] else ""
wa = f'<a href="https://wa.me/{CONTACT["whatsapp"]}" target="_blank" rel="noopener">WhatsApp 0325 1556666</a>' if CONTACT["whatsapp"] else ""

page = f'''<!DOCTYPE html>
<html lang="ur-Latn">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mushtari Perfume | Har Trader Ka, Har Mood</title>
<meta name="description" content="Mushtari Perfume: luxury Eau de Parfum collection for traders. TP HIT, MOOD SWING, STOP LOSS HUNT, GOLD, SILVER, BITCOIN, ETHEREUM, CPI aur PPI.">
<meta property="og:title" content="Mushtari Perfume | Har Trader Ka, Har Mood">
<meta property="og:description" content="TP lage to TP HIT, loss ho to MOOD SWING. Traders ke liye luxury perfume collection.">
<meta property="og:image" content="https://mushtariperfume.com/img/og.jpg">
<meta property="og:url" content="https://mushtariperfume.com/">
<link rel="canonical" href="https://mushtariperfume.com/">
<meta name="theme-color" content="#0b0906">
<link rel="icon" href="img/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Poppins:wght@300;400;600&display=swap" rel="stylesheet">
<style>
:root{{--gold:#e8be5c;--gold2:#b8862f;--bg:#0b0906;--panel:#15110b;--text:#efe6d2;--muted:#a89a80}}
*{{box-sizing:border-box;margin:0;padding:0}}
html{{scroll-behavior:smooth}}
body{{background:var(--bg);color:var(--text);font-family:Poppins,system-ui,sans-serif;line-height:1.6}}
a{{color:inherit}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 20px}}
header{{position:sticky;top:0;z-index:10;background:rgba(11,9,6,.85);backdrop-filter:blur(10px);border-bottom:1px solid rgba(232,190,92,.15)}}
header .wrap{{display:flex;align-items:center;justify-content:space-between;height:64px}}
.brand{{display:flex;align-items:center;gap:10px;text-decoration:none;font-family:Cinzel,serif;font-weight:700;letter-spacing:.12em;color:var(--gold)}}
.brand img{{width:38px;height:38px;border-radius:50%}}
nav a{{text-decoration:none;color:var(--muted);margin-left:22px;font-size:.92rem}} nav a:hover{{color:var(--gold)}}
.hero{{position:relative;min-height:88vh;display:grid;place-items:center;text-align:center;overflow:hidden;
  background:radial-gradient(ellipse at 50% 30%,rgba(232,190,92,.18),transparent 60%),var(--bg)}}
.hero img.logo{{width:min(340px,70vw);border-radius:50%;box-shadow:0 0 80px rgba(232,190,92,.25)}}
.hero h1{{font-family:Cinzel,serif;font-size:clamp(2rem,6vw,3.8rem);letter-spacing:.08em;margin-top:26px;
  background:linear-gradient(90deg,#f6dc96,var(--gold),var(--gold2),#f6dc96);-webkit-background-clip:text;background-clip:text;color:transparent}}
.hero p{{color:var(--muted);font-size:1.1rem;margin:10px auto 28px;max-width:560px}}
.btn{{display:inline-block;padding:12px 28px;border-radius:40px;background:linear-gradient(135deg,#f3d27e,var(--gold2));
  color:#1a1206;font-weight:600;text-decoration:none;letter-spacing:.03em;transition:transform .2s,box-shadow .2s}}
.btn:hover{{transform:translateY(-2px);box-shadow:0 8px 26px rgba(232,190,92,.35)}}
.btn.ghost{{background:transparent;color:var(--gold);border:1px solid var(--gold);margin-left:10px}}
section{{padding:80px 0}}
h2{{font-family:Cinzel,serif;font-size:clamp(1.6rem,4vw,2.4rem);text-align:center;color:var(--gold);letter-spacing:.06em}}
.sub{{text-align:center;color:var(--muted);margin:8px 0 40px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:26px}}
.card{{background:var(--panel);border:1px solid rgba(255,255,255,.06);border-radius:18px;overflow:hidden;transition:transform .25s,border-color .25s}}
.card:hover{{transform:translateY(-6px);border-color:var(--c)}}
.card .ph{{aspect-ratio:1;overflow:hidden}} .card img{{width:100%;height:100%;object-fit:cover;transition:transform .6s}}
.card:hover img{{transform:scale(1.06)}}
.card .body{{padding:20px 22px 24px}}
.mood{{color:var(--c);font-weight:600;font-size:.9rem;text-transform:uppercase;letter-spacing:.06em}}
.card h3{{font-family:Cinzel,serif;font-size:1.35rem;margin:4px 0 6px}}
.story{{color:var(--muted);font-size:.95rem}} .meta{{font-size:.8rem;color:#7d725e;margin:12px 0 16px}}
.guide ul{{list-style:none;max-width:640px;margin:0 auto}}
.guide li{{display:flex;justify-content:space-between;padding:16px 22px;border-bottom:1px solid rgba(232,190,92,.15);font-size:1.05rem}}
.guide li b{{font-family:Cinzel,serif;color:var(--gold)}}
.promo{{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center}}
.promo video{{width:100%;max-width:360px;border-radius:18px;justify-self:center;box-shadow:0 20px 60px rgba(0,0,0,.6)}}
.promo p{{color:var(--muted);margin:14px 0 24px}} .promo h2{{text-align:left}}
.group img{{width:100%;border-radius:18px}}
.trader{{background:linear-gradient(135deg,#0f1a12,#0b0906);border-top:1px solid rgba(63,220,122,.2);border-bottom:1px solid rgba(63,220,122,.2)}}
.trader h2{{color:#3fdc7a}} .trader .btn{{background:linear-gradient(135deg,#6ff2a0,#1f9e55)}} .trader .btn.ghost{{background:transparent}}
.trader .box{{text-align:center;max-width:680px;margin:0 auto}} .trader p{{color:var(--muted);margin:12px 0 26px}}
footer{{padding:50px 0;text-align:center;color:#7d725e;font-size:.9rem}}
footer .links a{{margin:0 10px;color:var(--gold)}}
@media (max-width:760px){{nav{{display:none}}.promo{{grid-template-columns:1fr}}.promo h2{{text-align:center}}.promo .txt{{text-align:center}}
  .btn.ghost{{margin:12px 0 0}}}}
</style>
</head>
<body>
<header><div class="wrap">
  <a class="brand" href="#"><img src="img/icon.png" alt="">MUSHTARI</a>
  <nav><a href="#collection">Collection</a><a href="#guide">Mood Guide</a><a href="#trader">Trading Seekhein</a><a href="#contact">Contact</a></nav>
</div></header>

<section class="hero"><div class="wrap">
  <img class="logo" src="img/logo.webp" alt="Mushtari Perfume logo">
  <h1>MUSHTARI PERFUME</h1>
  <p>Har trader ka, har mood. TP lage to jashn ki khushboo, loss ho to mood swing.</p>
  <a class="btn" href="#collection">Collection dekhein</a><a class="btn ghost" href="#guide">Aaj ka mood?</a>
</div></section>

<section id="collection"><div class="wrap">
  <h2>The Collection</h2>
  <p class="sub">9 luxury Eau de Parfum, har ek trader ke ek mood ke liye</p>
  <div class="grid">
{cards}
  </div>
</div></section>

<section id="guide" class="guide"><div class="wrap">
  <h2>Mood Guide</h2>
  <p class="sub">Aaj market mein kya hua? Us hisaab se khushboo chunein</p>
  <ul>
{guide}
  </ul>
</div></section>

<section><div class="wrap promo">
  <video src="img/promo.mp4" poster="img/promo-poster.jpg" controls playsinline preload="none"></video>
  <div class="txt">
    <h2>Har Trader Ka, Har Mood</h2>
    <p>Mushtari Perfume lagate hi mood swing! Jis din TP lage, TP HIT lagao. Jis din gold trade karo, Mushtari Gold lagao.</p>
    <a class="btn" href="#collection">Apni khushboo chunein</a>
  </div>
</div></section>

<section class="group"><div class="wrap"><img src="img/group.webp" alt="Mushtari Perfume complete collection" loading="lazy"></div></section>

<section id="trader" class="trader"><div class="wrap box">
  <h2>Trading Seekhni Hai?</h2>
  <p>Mushtari Trader join karein. Aasan Urdu mein ICT / Smart Money course, roz naya part, aur educational purpose ke liye bana hua trading terminal.</p>
  <a class="btn" href="https://mushtaritrader.com" target="_blank" rel="noopener">mushtaritrader.com</a>
  <a class="btn ghost" style="color:#3fdc7a;border-color:#3fdc7a" href="https://instagram.com/mushtaritrader" target="_blank" rel="noopener">Instagram @mushtaritrader</a>
  <p style="font-size:.8rem;margin-top:22px">Educational purpose only. Not financial advice.</p>
</div></section>

<footer id="contact"><div class="wrap">
  <p style="font-family:Cinzel,serif;color:var(--gold);font-size:1.2rem;letter-spacing:.1em">MUSHTARI PERFUME</p>
  <p>Order aur price ke liye rabta karein</p>
  <p class="links" style="margin:14px 0">{wa}{ig}<a href="https://mushtaritrader.com">Mushtari Trader</a></p>
  <p>© <span id="y"></span> Mushtari Perfume. All rights reserved.</p>
</div></footer>
<script>document.getElementById("y").textContent=new Date().getFullYear()</script>
</body>
</html>
'''
out = os.path.join(os.path.dirname(__file__), "..", "mushtari-perfume", "index.html")
open(out, "w", encoding="utf-8").write(page); print("wrote", os.path.abspath(out))
