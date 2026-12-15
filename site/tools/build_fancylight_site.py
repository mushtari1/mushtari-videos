"""Builds site/mushtari-fancy-light/index.html. Edit CONTACT / PRODUCTS below, then: python3 site/tools/build_fancylight_site.py"""
import html, os
from urllib.parse import quote

CONTACT = {
    "whatsapp": "923251556666",
    "whatsapp_text": "0325 1556666",
    "instagram": "",          # Fancy Lights Instagram handle without @ (fill when the page is created)
    "domain": "mushtarifancylight.com",
}
CATS = [("chandelier", "Chandeliers"), ("ring", "Ring & Modern"), ("ceiling", "Ceiling Lights"), ("wall", "Wall Lights")]
# (file number, name, category, has video)
PRODUCTS = [
    (19, "Crystal Blossom Cascade Chandelier", "chandelier", True),
    (0, "Crystal Ball Cascade Chandelier", "chandelier", True),
    (21, "Crystal Ring Cascade Chandelier", "ring", True),
    (14, "Crystal Candle Branch Chandelier", "chandelier", True),
    (26, "Crystal Flower Sputnik Chandelier", "chandelier", False),
    (17, "Crystal Halo Ring Chandelier", "ring", True),
    (8, "Gold Ring Crystal Leaf Chandelier", "chandelier", True),
    (20, "Triple Halo LED Ring Light", "ring", True),
    (18, "Bubble Tube Gold Chandelier", "chandelier", True),
    (27, "Gold Crystal Blossom Sputnik", "chandelier", False),
    (15, "Feather Ring Chandelier", "ring", True),
    (22, "Crystal Cup Arm Chandelier", "chandelier", False),
    (24, "Crystal Ring Flower Pendant", "ring", True),
    (4, "Golden Branch Crystal Pendant", "chandelier", True),
    (25, "Grand Crystal Candle Chandelier", "chandelier", True),
    (23, "Gold & Black Tube Pendant Lights", "ring", True),
    (1, "Acrylic Ring Pendant", "ring", True),
    (10, "Spiral Ring Pendant", "ring", True),
    (2, "Square Swirl Ceiling Light", "ceiling", True),
    (5, "Petal Ribbon Ceiling Light", "ceiling", True),
    (13, "Royal Gold Crystal Wall Light", "wall", True),
    (7, "Crystal Tulip Double Wall Light", "wall", True),
    (9, "Triple Globe Gold Wall Light", "wall", True),
    (11, "Crystal Cylinder Gold Wall Light", "wall", True),
    (12, "Crystal Leaf Wall Light", "wall", True),
    (6, "Twin Glass Box Wall Light", "wall", True),
]

e = html.escape
CATNAME = dict(CATS)


def order_link(code, name):
    msg = f"Assalam o Alaikum! Mujhe Mushtari Fancy Lights ki ye light chahiye: {name} (Code {code}). Price bata dein."
    return f"https://wa.me/{CONTACT['whatsapp']}?text={quote(msg)}"


cards = []
for i, (n, name, cat, vid) in enumerate(PRODUCTS):
    code = f"MFL-{i + 1:02d}"
    media = (f'<video data-src="img/v{n:02d}.mp4" poster="img/p{n:02d}.webp" muted loop playsinline preload="none"></video>'
             if vid else f'<img src="img/p{n:02d}.webp" alt="{e(name)}" loading="lazy">')
    cards.append(f'''      <article class="card" data-cat="{cat}" data-name="{e(name)}" data-code="{code}" data-vid="{'img/v%02d.mp4' % n if vid else ''}" data-img="img/p{n:02d}.webp">
        <div class="ph">{media}{'<span class="live">▶ Asli video</span>' if vid else ''}</div>
        <div class="body">
          <p class="cat">{e(CATNAME[cat])} · {code}</p>
          <h3>{e(name)}</h3>
          <a class="btn sm" href="{order_link(code, name)}" target="_blank" rel="noopener">WhatsApp par order</a>
        </div>
      </article>''')
cards = "\n".join(cards)
chips = '<button class="chip on" data-f="all">Sab</button>' + "".join(
    f'<button class="chip" data-f="{k}">{e(v)}</button>' for k, v in CATS)
ig = (f'<a href="https://instagram.com/{CONTACT["instagram"]}" target="_blank" rel="noopener">Instagram @{e(CONTACT["instagram"])}</a>'
      if CONTACT["instagram"] else "")
wa_plain = f"https://wa.me/{CONTACT['whatsapp']}?text=" + quote("Assalam o Alaikum! Mujhe Mushtari Fancy Lights se light leni hai.")
D = CONTACT["domain"]

page = f'''<!DOCTYPE html>
<html lang="ur-Latn">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mushtari Fancy Lights | Roshni jo dil jeet le</title>
<meta name="description" content="Mushtari Fancy Lights: crystal chandeliers, LED ring lights, ceiling aur wall lights. Asli showroom videos dekhein aur WhatsApp par order karein.">
<meta property="og:title" content="Mushtari Fancy Lights | Roshni jo dil jeet le">
<meta property="og:description" content="Crystal chandeliers, LED ring lights, ceiling aur wall lights. WhatsApp par order karein.">
<meta property="og:image" content="https://{D}/img/og.jpg">
<meta property="og:url" content="https://{D}/">
<link rel="canonical" href="https://{D}/">
<meta name="theme-color" content="#08070a">
<link rel="icon" href="img/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Poppins:wght@300;400;600&display=swap" rel="stylesheet">
<style>
:root{{--gold:#e8be5c;--gold2:#b8862f;--bg:#08070a;--panel:#131118;--text:#f1ead9;--muted:#a69d8a}}
*{{box-sizing:border-box;margin:0;padding:0}}
html{{scroll-behavior:smooth}}
body{{background:var(--bg);color:var(--text);font-family:Poppins,system-ui,sans-serif;line-height:1.6}}
a{{color:inherit}} button{{font:inherit}}
.wrap{{max-width:1200px;margin:0 auto;padding:0 20px}}
header{{position:sticky;top:0;z-index:20;background:rgba(8,7,10,.82);backdrop-filter:blur(10px);border-bottom:1px solid rgba(232,190,92,.15)}}
header .wrap{{display:flex;align-items:center;justify-content:space-between;height:64px}}
.brand{{display:flex;align-items:center;gap:10px;text-decoration:none;font-family:Cinzel,serif;font-weight:700;letter-spacing:.1em;color:var(--gold)}}
.brand img{{width:38px;height:38px;border-radius:50%}}
nav a{{text-decoration:none;color:var(--muted);margin-left:22px;font-size:.92rem}} nav a:hover{{color:var(--gold)}}
.hero{{position:relative;min-height:90vh;display:grid;place-items:center;text-align:center;overflow:hidden}}
.hero video{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.55}}
.hero::after{{content:"";position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(8,7,10,.25),rgba(8,7,10,.92) 75%),linear-gradient(transparent 60%,var(--bg))}}
.hero .wrap{{position:relative;z-index:1}}
.hero img.logo{{width:min(200px,46vw);border-radius:50%;box-shadow:0 0 90px rgba(232,190,92,.35)}}
.hero h1{{font-family:Cinzel,serif;font-size:clamp(2rem,6.4vw,4rem);letter-spacing:.07em;margin-top:22px;line-height:1.15;
  background:linear-gradient(90deg,#f8e2a4,var(--gold),var(--gold2),#f8e2a4);-webkit-background-clip:text;background-clip:text;color:transparent}}
.hero .tag{{font-family:Cinzel,serif;color:#fff;font-size:clamp(1.05rem,2.6vw,1.45rem);letter-spacing:.12em;margin-top:6px}}
.hero p.lead{{color:#d6ccb6;font-size:1.05rem;margin:12px auto 30px;max-width:560px}}
.btn{{display:inline-block;padding:12px 28px;border-radius:40px;background:linear-gradient(135deg,#f3d27e,var(--gold2));border:0;cursor:pointer;
  color:#1a1206;font-weight:600;text-decoration:none;letter-spacing:.03em;transition:transform .2s,box-shadow .2s}}
.btn:hover{{transform:translateY(-2px);box-shadow:0 8px 26px rgba(232,190,92,.35)}}
.btn.ghost{{background:transparent;color:var(--gold);border:1px solid var(--gold);margin-left:10px}}
.btn.sm{{padding:9px 18px;font-size:.88rem;width:100%;text-align:center}}
.strip{{border-top:1px solid rgba(232,190,92,.15);border-bottom:1px solid rgba(232,190,92,.15);background:#0d0b10}}
.strip .wrap{{display:grid;grid-template-columns:repeat(4,1fr);text-align:center}}
.strip div div{{padding:22px 8px}} .strip b{{display:block;font-family:Cinzel,serif;color:var(--gold);font-size:1.05rem}} .strip span{{color:var(--muted);font-size:.85rem}}
section{{padding:76px 0}}
h2{{font-family:Cinzel,serif;font-size:clamp(1.6rem,4vw,2.4rem);text-align:center;color:var(--gold);letter-spacing:.06em}}
.sub{{text-align:center;color:var(--muted);margin:8px 0 26px}}
.chips{{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-bottom:34px}}
.chip{{background:transparent;color:var(--muted);border:1px solid rgba(232,190,92,.3);border-radius:30px;padding:8px 18px;cursor:pointer;font-size:.9rem}}
.chip.on,.chip:hover{{background:var(--gold);color:#1a1206;border-color:var(--gold)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:22px}}
.card{{background:var(--panel);border:1px solid rgba(255,255,255,.06);border-radius:18px;overflow:hidden;transition:transform .25s,border-color .25s}}
.card:hover{{transform:translateY(-5px);border-color:rgba(232,190,92,.55)}}
.card.hide{{display:none}}
.card .ph{{position:relative;aspect-ratio:3/4;overflow:hidden;background:#000;cursor:zoom-in}}
.card .ph video,.card .ph img{{width:100%;height:100%;object-fit:cover;display:block}}
.live{{position:absolute;left:10px;top:10px;background:rgba(0,0,0,.6);color:var(--gold);font-size:.72rem;padding:3px 9px;border-radius:20px;letter-spacing:.04em}}
.card .body{{padding:16px 18px 18px}}
.cat{{color:var(--gold);font-size:.75rem;text-transform:uppercase;letter-spacing:.08em}}
.card h3{{font-family:Cinzel,serif;font-size:1.08rem;margin:4px 0 14px;line-height:1.35;min-height:2.7em}}
.steps{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}}
.step{{background:var(--panel);border-radius:18px;padding:28px;text-align:center;border:1px solid rgba(232,190,92,.12)}}
.step i{{font-style:normal;display:inline-grid;place-items:center;width:46px;height:46px;border-radius:50%;background:var(--gold);color:#1a1206;font-weight:700;font-family:Cinzel,serif;font-size:1.2rem}}
.step h3{{font-family:Cinzel,serif;margin:12px 0 6px;color:var(--gold)}} .step p{{color:var(--muted);font-size:.93rem}}
.fam{{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}}
.fam a{{display:block;text-decoration:none;background:var(--panel);border-radius:18px;padding:26px;border:1px solid rgba(255,255,255,.07);transition:border-color .2s,transform .2s}}
.fam a:hover{{transform:translateY(-4px);border-color:var(--gold)}}
.fam b{{font-family:Cinzel,serif;color:var(--gold);font-size:1.1rem;display:block}} .fam span{{color:var(--muted);font-size:.9rem}} .fam em{{display:block;margin-top:10px;font-style:normal;font-size:.85rem;color:#fff}}
.cta{{text-align:center;background:radial-gradient(ellipse at 50% 0,rgba(232,190,92,.16),transparent 70%)}}
.cta p{{color:var(--muted);margin:10px 0 26px}}
footer{{padding:46px 0;text-align:center;color:#7a7263;font-size:.9rem;border-top:1px solid rgba(232,190,92,.12)}}
footer .links a{{margin:0 10px;color:var(--gold)}}
.wa-float{{position:fixed;right:18px;bottom:18px;z-index:30;width:58px;height:58px;border-radius:50%;background:#25d366;display:grid;place-items:center;box-shadow:0 8px 24px rgba(0,0,0,.5)}}
.wa-float svg{{width:32px;height:32px;fill:#fff}}
.lb{{position:fixed;inset:0;z-index:40;background:rgba(0,0,0,.9);display:none;align-items:center;justify-content:center;padding:20px}}
.lb.open{{display:flex}}
.lb .box{{max-width:440px;width:100%;text-align:center}}
.lb video,.lb img{{max-width:100%;max-height:72vh;border-radius:16px;display:block;margin:0 auto}}
.lb h3{{font-family:Cinzel,serif;color:var(--gold);margin:14px 0 4px}} .lb p{{color:var(--muted);font-size:.85rem;margin-bottom:14px}}
.lb .x{{position:absolute;top:14px;right:18px;background:none;border:0;color:#fff;font-size:2rem;cursor:pointer}}
@media (max-width:760px){{nav{{display:none}}.strip .wrap{{grid-template-columns:repeat(2,1fr)}}.steps,.fam{{grid-template-columns:1fr}}
  .grid{{grid-template-columns:repeat(2,1fr);gap:12px}}.card .body{{padding:12px}}.card h3{{font-size:.9rem;min-height:3.9em}}.btn.sm{{font-size:.78rem;padding:8px 6px}}
  .btn.ghost{{margin:12px 0 0}}}}
</style>
</head>
<body>
<header><div class="wrap">
  <a class="brand" href="#"><img src="img/icon.png" alt="">MUSHTARI LIGHTS</a>
  <nav><a href="#collection">Collection</a><a href="#order">Order kaise</a><a href="#family">Mushtari Family</a><a href="#contact">Contact</a></nav>
</div></header>

<section class="hero">
  <video src="img/v21.mp4" poster="img/p21.webp" autoplay muted loop playsinline></video>
  <div class="wrap">
    <img class="logo" src="img/logo.webp" alt="Mushtari Fancy Lights logo">
    <h1>MUSHTARI FANCY LIGHTS</h1>
    <p class="tag">Roshni jo dil jeet le</p>
    <p class="lead">Crystal chandeliers, LED ring lights, ceiling aur wall lights. Har light ki asli video dekhein, phir WhatsApp par order karein.</p>
    <a class="btn" href="#collection">Collection dekhein</a><a class="btn ghost" href="{wa_plain}" target="_blank" rel="noopener">WhatsApp karein</a>
  </div>
</section>

<div class="strip"><div class="wrap">
  <div><b>Chandeliers</b><span>Crystal aur gold</span></div>
  <div><b>Ring & Modern</b><span>LED rings, pendants</span></div>
  <div><b>Ceiling Lights</b><span>Modern designs</span></div>
  <div><b>Wall Lights</b><span>Crystal aur gold</span></div>
</div></div>

<section id="collection"><div class="wrap">
  <h2>Hamari Collection</h2>
  <p class="sub">Ye sab hamare showroom ki asli videos hain. Light par click karke bari video dekhein.</p>
  <div class="chips">{chips}</div>
  <div class="grid">
{cards}
  </div>
</div></section>

<section id="order"><div class="wrap">
  <h2>Order Kaise Karein</h2>
  <p class="sub">Price aur delivery ki maloomat WhatsApp par</p>
  <div class="steps">
    <div class="step"><i>1</i><h3>Pasand karein</h3><p>Collection mein apni pasand ki light chunein.</p></div>
    <div class="step"><i>2</i><h3>WhatsApp karein</h3><p>"WhatsApp par order" dabayein. Light ka naam aur code khud chala jayega.</p></div>
    <div class="step"><i>3</i><h3>Price lein</h3><p>Hum aap ko price, size aur delivery ki tafseel batayenge.</p></div>
  </div>
</div></section>

<section id="family"><div class="wrap">
  <h2>Mushtari Family</h2>
  <p class="sub">Hamare doosre brands bhi dekhein</p>
  <div class="fam">
    <a href="https://mushtaritrader.com" target="_blank" rel="noopener"><b>Mushtari Trader</b><span>Trading seekhein, aasan Urdu mein. ICT / Smart Money course.</span><em>mushtaritrader.com →</em></a>
    <a href="https://mushtariperfume.com" target="_blank" rel="noopener"><b>Mushtari Perfume</b><span>Har trader ka, har mood. Luxury Eau de Parfum collection.</span><em>mushtariperfume.com →</em></a>
    <a href="https://mushtarigemjewller.com" target="_blank" rel="noopener"><b>Mushtari Gem & Jewellers</b><span>Asli pathar, bharose ke saath.</span><em>mushtarigemjewller.com →</em></a>
  </div>
</div></section>

<section class="cta"><div class="wrap">
  <h2>Ghar ko roshan karein</h2>
  <p>Kisi bhi light ki price, size ya design ke liye abhi rabta karein.</p>
  <a class="btn" href="{wa_plain}" target="_blank" rel="noopener">WhatsApp {CONTACT["whatsapp_text"]}</a>
</div></section>

<footer id="contact"><div class="wrap">
  <p style="font-family:Cinzel,serif;color:var(--gold);font-size:1.2rem;letter-spacing:.1em">MUSHTARI FANCY LIGHTS</p>
  <p>Roshni jo dil jeet le</p>
  <p class="links" style="margin:14px 0"><a href="{wa_plain}" target="_blank" rel="noopener">WhatsApp {CONTACT["whatsapp_text"]}</a>{ig}<a href="https://mushtaritrader.com">Mushtari Trader</a></p>
  <p>© <span id="y"></span> Mushtari Fancy Lights. All rights reserved.</p>
</div></footer>

<a class="wa-float" href="{wa_plain}" target="_blank" rel="noopener" aria-label="WhatsApp"><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.7 11.7 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg></a>

<div class="lb" id="lb"><button class="x" aria-label="Band karein">×</button><div class="box"><div id="lbm"></div><h3 id="lbt"></h3><p id="lbc"></p><a class="btn" id="lbo" target="_blank" rel="noopener">WhatsApp par order</a></div></div>

<script>
document.getElementById("y").textContent=new Date().getFullYear();
const vids=[...document.querySelectorAll(".card video")];
const io=new IntersectionObserver(es=>es.forEach(x=>{{const v=x.target;
  if(x.isIntersecting){{if(!v.src)v.src=v.dataset.src;v.play().catch(()=>{{}})}}else v.pause()}}),{{rootMargin:"150px"}});
vids.forEach(v=>io.observe(v));
document.querySelectorAll(".chip").forEach(c=>c.onclick=()=>{{
  document.querySelectorAll(".chip").forEach(x=>x.classList.toggle("on",x===c));
  document.querySelectorAll(".card").forEach(k=>k.classList.toggle("hide",c.dataset.f!=="all"&&k.dataset.cat!==c.dataset.f));}});
const lb=document.getElementById("lb"),lbm=document.getElementById("lbm");
document.querySelectorAll(".card .ph").forEach(p=>p.onclick=()=>{{const k=p.closest(".card");
  lbm.innerHTML=k.dataset.vid?`<video src="${{k.dataset.vid}}" autoplay muted loop playsinline></video>`:`<img src="${{k.dataset.img}}" alt="">`;
  document.getElementById("lbt").textContent=k.dataset.name;document.getElementById("lbc").textContent="Code "+k.dataset.code;
  document.getElementById("lbo").href=k.querySelector(".btn").href;lb.classList.add("open");}});
lb.onclick=ev=>{{if(ev.target===lb||ev.target.classList.contains("x")){{lb.classList.remove("open");lbm.innerHTML=""}}}};
</script>
</body>
</html>
'''
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mushtari-fancy-light")
open(os.path.join(base, "index.html"), "w", encoding="utf-8").write(page)
open(os.path.join(base, "CNAME"), "w").write(D + "\n")
open(os.path.join(base, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: https://{D}/sitemap.xml\n")
open(os.path.join(base, "sitemap.xml"), "w").write(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://{D}/</loc></url></urlset>\n')
print("wrote", os.path.abspath(base))
