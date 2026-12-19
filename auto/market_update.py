"""Mushtari Trader daily MARKET UPDATE (user 2026-12-19): news-style picture cards + music, no voice.

Every evening at 7 PM PKT, before the New York session: Bitcoin, Gold, 24h crypto liquidations, the day's
headlines and US events, as a short Reel for the Mushtari Trader Instagram.

Usage: python3 market_update.py [OUT_DIR]      (default ../trader/market)
Writes <OUT_DIR>/<date>-market-update.mp4, <date>-cover.jpg, <date>.json (data + sources) and <date>-caption.txt.
Exits with code 2 (and no video) when the live prices cannot be read: never post an update with made-up numbers.

Data:
 - Prices + 24h charts: Binance public market data (data-api.binance.vision): BTCUSDT, ETHUSDT, PAXGUSDT
   (PAXG = gold-backed token, its 24h move is used for gold's % and chart).
 - Gold spot: api.gold-api.com (XAU).
 - Liquidations, headlines, US events: Gemini with Google Search. Asked twice; the liquidation card is shown
   only when both answers agree within 25 %, otherwise it is left out. Gold has no public liquidation data,
   so gold gets price, range and chart only.
"""
import datetime as dt, json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cinema_engine as ce  # http(), GEM

W, H = 1080, 1920
NOTO = "/usr/share/fonts/truetype/noto/"
def F(name, size):  # fonts ship with the repo (auto/assets/fonts, SIL OFL) so a fresh container looks the same
    for p in (os.path.join(HERE, "assets", "fonts", name), NOTO + name, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()
BLACK = lambda s: F("NotoSans-Black.ttf", s)
XB = lambda s: F("NotoSans-ExtraBold.ttf", s)
SB = lambda s: F("NotoSans-SemiBold.ttf", s)
MD = lambda s: F("NotoSans-Medium.ttf", s)
MONO = lambda s: F("NotoSansMono-ExtraBold.ttf", s)

GOLD, GOLD2, WHITE, GREY = (232, 185, 49), (245, 208, 97), (243, 244, 246), (150, 156, 168)
GREEN, RED, BG = (52, 211, 153), (248, 113, 113), (6, 6, 5)
HANDLE, SITE = "@mushtaritrader", "mushtaritrader.com"
PKT = dt.timezone(dt.timedelta(hours=5))
BIN = "https://data-api.binance.vision/api/v3"

# ---------------- data ----------------
def get(url):
    s, b, _ = ce.http("GET", url, timeout=30)
    if s != 200: raise RuntimeError(f"{url} -> {s}")
    return json.loads(b)

def market():
    m = {}
    for k, sym in (("btc", "BTCUSDT"), ("eth", "ETHUSDT"), ("paxg", "PAXGUSDT")):
        t = get(f"{BIN}/ticker/24hr?symbol={sym}")
        m[k] = {"price": float(t["lastPrice"]), "chg": float(t["priceChangePercent"]),
                "high": float(t["highPrice"]), "low": float(t["lowPrice"])}
        if k != "eth":
            kl = get(f"{BIN}/klines?symbol={sym}&interval=15m&limit=96")
            m[k]["series"] = [float(r[4]) for r in kl]
    g = get("https://api.gold-api.com/price/XAU")
    m["gold"] = {"price": float(g["price"]), "updated": g.get("updatedAt")}
    return m

GEM_Q = """Today is {date} ({wd}). Use Google Search for the latest figures (last few hours). Return ONLY JSON:
{{"liq":{{"total_usd_24h":number,"long_usd":number,"short_usd":number,"btc_usd":number,"source":"site name","as_of":"time"}},
 "news":[{{"headline":"max 9 words, English","roman":"one short line in simple everyday Roman Urdu, the way a Pakistani trader talks (e.g. Dollar mazboot hua, is liye gold neeche aaya)"}}],
 "events_today":[{{"time_utc":"HH:MM","event":"short English name of a US economic release or Fed speech scheduled TODAY"}}],
 "sources":["url"]}}
liq = total crypto liquidations of the last 24 hours (as reported by CoinGlass or a news site quoting it).
news = the 3 most important market headlines of the last 24 hours for Bitcoin, gold or the US dollar.
Use null for anything you cannot find. Never guess numbers."""

def gemini(date, wd):
    body = {"contents": [{"parts": [{"text": GEM_Q.format(date=date, wd=wd)}]}], "tools": [{"google_search": {}}]}
    gk = os.environ.get("GEMINI_API_KEY")
    s, r, _ = ce.http("POST", f"{ce.GEM}/gemini-3.5-flash:generateContent", body, {"x-goog-api-key": gk} if gk else None)
    if s != 200: return None
    try:
        t = json.loads(r)["candidates"][0]["content"]["parts"][-1]["text"]
        t = t[t.find("{"): t.rfind("}") + 1]
        return json.loads(t)
    except Exception:
        return None

def agree(a, b, tol=0.25):
    return a and b and a > 0 and b > 0 and abs(a - b) / max(a, b) <= tol

def news_data(date, wd):
    a, b = gemini(date, wd), gemini(date, wd)
    out = {"liq": None, "news": [], "events": [], "sources": []}
    for x in (a, b):
        if x: out["sources"] += [s for s in (x.get("sources") or []) if isinstance(s, str)]
    la, lb = (a or {}).get("liq") or {}, (b or {}).get("liq") or {}
    if agree(la.get("total_usd_24h"), lb.get("total_usd_24h")) and agree(la.get("long_usd"), lb.get("long_usd")) and agree(la.get("short_usd"), lb.get("short_usd")):
        out["liq"] = {k: la.get(k) for k in ("total_usd_24h", "long_usd", "short_usd", "btc_usd", "source", "as_of")}
        if not agree(la.get("btc_usd"), lb.get("btc_usd")): out["liq"]["btc_usd"] = None
    src = a if (a and a.get("news")) else b
    if src:
        out["news"] = [n for n in (src.get("news") or []) if n and n.get("headline")][:3]
        out["events"] = [e for e in (src.get("events_today") or []) if e and e.get("event") and e.get("time_utc")][:4]
    out["sources"] = list(dict.fromkeys(out["sources"]))[:8]
    return out

# ---------------- drawing ----------------
def money(v, dec=None):
    if v is None: return "--"
    if dec is None: dec = 0 if v >= 10000 else 2
    return "$" + f"{v:,.{dec}f}"
def big_money(v):
    return "$" + (f"{v/1e9:.2f}B" if v >= 1e9 else f"{v/1e6:.1f}M")
def pct(v): return ("+" if v >= 0 else "") + f"{v:.2f}%"

def base(tag):
    img = Image.new("RGB", (W, H), BG)
    a = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - W * .5) / 700) ** 2 + ((yy - 520) / 650) ** 2))
    a += glow[..., None] * np.array([60, 44, 8], np.float32)
    img = Image.fromarray(np.clip(a + np.array(BG), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, 60): d.line((x, 0, x, H), fill=(232, 185, 49, 10))
    for y in range(0, H, 60): d.line((0, y, W, y), fill=(232, 185, 49, 10))
    # top bar
    d.rectangle((0, 0, W, 150), fill=(0, 0, 0, 235)); d.line((0, 150, W, 150), fill=GOLD, width=4)
    d.ellipse((50, 42, 116, 108), outline=GOLD, width=5); d.ellipse((68, 60, 98, 90), fill=GOLD)
    d.text((140, 38), "MUSHTARI TRADER", font=BLACK(44), fill=GOLD2)
    d.text((142, 92), "MARKET UPDATE", font=SB(28), fill=GREY)
    tw = d.textlength(tag, font=XB(30)); d.rounded_rectangle((W - 60 - tw - 36, 50, W - 60, 102), 10, fill=(200, 30, 40))
    d.text((W - 60 - tw - 18, 55), tag, font=XB(30), fill=WHITE)
    # bottom
    d.rectangle((0, H - 120, W, H), fill=(0, 0, 0, 235)); d.line((0, H - 120, W, H - 120), fill=GOLD, width=3)
    d.text((50, H - 88), HANDLE, font=XB(34), fill=GOLD2)
    tw = d.textlength(SITE, font=SB(32)); d.text((W - 50 - tw, H - 86), SITE, font=SB(32), fill=WHITE)
    return img, d

def ctext(d, y, t, f, fill=WHITE):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)

def pill(d, x, y, text, up):
    f = XB(46); tw = d.textlength(text, font=f); col = GREEN if up else RED
    d.rounded_rectangle((x, y, x + tw + 50, y + 74), 37, fill=col + (40,), outline=col, width=3)
    d.text((x + 25, y + 6), text, font=f, fill=col)
    return tw + 50

def chart(d, series, box, col=GOLD, approx=False):
    x0, y0, x1, y1 = box
    lo, hi = min(series), max(series); pad = (hi - lo) * 0.12 or hi * 0.001
    lo2, hi2 = lo - pad, hi + pad
    X = lambda i: x0 + (x1 - x0) * i / (len(series) - 1)
    Y = lambda v: y1 - (y1 - y0) * (v - lo2) / (hi2 - lo2)
    for k in range(5):
        yy = y0 + (y1 - y0) * k / 4; d.line((x0, yy, x1, yy), fill=(255, 255, 255, 18), width=1)
    pts = [(X(i), Y(v)) for i, v in enumerate(series)]
    d.polygon(pts + [(x1, y1), (x0, y1)], fill=col + (38,))
    d.line(pts, fill=col, width=6, joint="curve")
    ih, il = series.index(hi), series.index(lo)
    f = MONO(30)
    for i, v, up in ((ih, hi, True), (il, lo, False)):
        px, py = X(i), Y(v); d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=WHITE)
        t = ("H " if up else "L ") + ("~" if approx else "") + money(v); tw = d.textlength(t, font=f)
        tx = min(max(px - tw / 2, x0), x1 - tw); ty = py - 52 if up else py + 18
        d.text((tx, ty), t, font=f, fill=WHITE)
    lx, ly = pts[-1]; d.ellipse((lx - 13, ly - 13, lx + 13, ly + 13), fill=col, outline=WHITE, width=3)
    d.text((x0, y1 + 14), "24 ghante pehle", font=MD(26), fill=GREY)
    t = "abhi"; d.text((x1 - d.textlength(t, font=MD(26)), y1 + 14), t, font=MD(26), fill=GREY)

def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def card_cover(now, m):
    img, d = base("LIVE")
    ctext(d, 330, "MARKET", BLACK(170), GOLD2); ctext(d, 520, "UPDATE", BLACK(170), WHITE)
    ctext(d, 760, now.strftime("%A, %d %B %Y").upper(), XB(44), GOLD)
    ctext(d, 830, "7:00 PM PKT  •  NEW YORK SESSION SE PEHLE", SB(34), GREY)
    rows = [("BITCOIN", m["btc"]["price"], m["btc"]["chg"], 0), ("GOLD", m["gold"]["price"], m["paxg"]["chg"], 2), ("ETHEREUM", m["eth"]["price"], m["eth"]["chg"], 2)]
    y = 1000
    for name, p, c, dec in rows:
        d.rounded_rectangle((90, y, W - 90, y + 150), 22, fill=(0, 0, 0, 200), outline=GOLD + (120,), width=2)
        d.text((130, y + 45), name, font=XB(46), fill=GOLD2)
        t = money(p, dec); d.text((560 - d.textlength(t, font=MONO(50)) / 2 + 60, y + 42), t, font=MONO(50), fill=WHITE)
        t = pct(c); d.text((W - 130 - d.textlength(t, font=XB(42)), y + 48), t, font=XB(42), fill=GREEN if c >= 0 else RED)
        y += 180
    return img

def card_asset(name, sub, price, dec, chg, hi, lo, series, note, approx=False):
    img, d = base("24H")
    d.text((70, 220), name, font=BLACK(110), fill=GOLD2)
    d.text((74, 360), sub, font=SB(34), fill=GREY)
    d.text((70, 420), money(price, dec), font=MONO(120), fill=WHITE)
    pill(d, 74, 580, pct(chg) + "  (24h)", chg >= 0)
    d.rounded_rectangle((50, 720, W - 50, 1420), 26, fill=(0, 0, 0, 190), outline=GOLD + (90,), width=2)
    chart(d, series, (100, 800, W - 100, 1330), approx=approx)
    d.text((90, 1470), "24H HIGH", font=SB(30), fill=GREY); d.text((90, 1510), ("~" if approx else "") + money(hi, dec), font=MONO(54), fill=GREEN)
    d.text((W / 2 + 40, 1470), "24H LOW", font=SB(30), fill=GREY); d.text((W / 2 + 40, 1510), ("~" if approx else "") + money(lo, dec), font=MONO(54), fill=RED)
    for i, ln in enumerate(wrap(d, note, MD(32), W - 180)[:3]):
        d.text((90, 1620 + i * 46), ln, font=MD(32), fill=WHITE)
    return img

def card_liq(liq):
    img, d = base("LIQUIDATION")
    ctext(d, 220, "CRYPTO", BLACK(96), WHITE); ctext(d, 330, "LIQUIDATIONS", BLACK(96), GOLD2)
    ctext(d, 460, "pichle 24 ghante", SB(36), GREY)
    ctext(d, 540, big_money(liq["total_usd_24h"]), MONO(150), WHITE)
    L, S = liq["long_usd"], liq["short_usd"]; tot = (L + S) or 1
    y = 800
    for lab, v, col, why in (("LONGS", L, GREEN, "buy walon ki positions band hui"), ("SHORTS", S, RED, "sell walon ki positions band hui")):
        d.text((90, y), lab, font=XB(48), fill=col)
        t = big_money(v); d.text((W - 90 - d.textlength(t, font=MONO(52)), y - 2), t, font=MONO(52), fill=WHITE)
        d.rounded_rectangle((90, y + 80, W - 90, y + 130), 25, fill=(40, 40, 40))
        d.rounded_rectangle((90, y + 80, 90 + max(50, (W - 180) * v / tot), y + 130), 25, fill=col)
        d.text((90, y + 145), f"{v / tot * 100:.0f}%  •  {why}", font=MD(30), fill=GREY)
        y += 280
    if liq.get("btc_usd"):
        ctext(d, 1390, "Sirf Bitcoin: " + big_money(liq["btc_usd"]), XB(50), GOLD2)
    msg = ("Shorts zyada liquidate hue: price upar gayi aur sell walon ko nuksan hua." if S > L else
           "Longs zyada liquidate hue: price neeche gayi aur buy walon ko nuksan hua.")
    for i, ln in enumerate(wrap(d, msg, SB(36), W - 180)[:2]): ctext(d, 1500 + i * 52, ln, SB(36), WHITE)
    ctext(d, 1700, "Source: " + (liq.get("source") or "CoinGlass") + " (news report, approx)", MD(26), GREY)
    return img

def card_news(news, events, weekend):
    img, d = base("NEWS")
    d.text((70, 210), "AAJ KI", font=BLACK(80), fill=WHITE); d.text((70, 300), "KHABREIN", font=BLACK(110), fill=GOLD2)
    y = 480
    for n in news[:3]:
        d.rectangle((70, y + 6, 80, y + 150), fill=GOLD)
        hl = wrap(d, n["headline"], XB(44), W - 200)[:2]
        for i, ln in enumerate(hl): d.text((105, y + i * 56), ln, font=XB(44), fill=WHITE)
        yy = y + len(hl) * 56 + 6
        for i, ln in enumerate(wrap(d, n.get("roman") or "", MD(32), W - 200)[:2]): d.text((105, yy + i * 44), ln, font=MD(32), fill=GREY)
        y = yy + 2 * 44 + 50
    y = max(y, 1250)
    d.rounded_rectangle((60, y, W - 60, H - 160), 24, fill=(0, 0, 0, 200), outline=GOLD + (110,), width=2)
    d.text((100, y + 30), "AAJ NEW YORK SESSION MEIN", font=XB(40), fill=GOLD2)
    if events:
        yy = y + 100
        for e in events[:4]:
            try:
                hh, mm = map(int, e["time_utc"].split(":")); t = (dt.datetime(2000, 1, 1, hh, mm) + dt.timedelta(hours=5)).strftime("%I:%M %p")
            except Exception: t = e["time_utc"]
            d.text((100, yy), t + " PKT", font=MONO(34), fill=WHITE); d.text((420, yy), wrap(d, e["event"], SB(34), W - 520)[0], font=SB(34), fill=WHITE); yy += 60
    else:
        txt = "Weekend: stock aur gold market band. Crypto 24/7 chal raha hai." if weekend else "Aaj koi bara US data release nahi."
        for i, ln in enumerate(wrap(d, txt, SB(36), W - 220)[:3]): d.text((100, y + 100 + i * 52), ln, font=SB(36), fill=WHITE)
    return img

def card_outro():
    img, d = base("FOLLOW")
    ctext(d, 420, "LIVE CHARTS", BLACK(110), WHITE); ctext(d, 550, "+ ALPHA ENGINE", BLACK(90), GOLD2)
    ctext(d, 720, SITE, XB(64), GOLD)
    ctext(d, 900, "Roz shaam 7 baje market update", SB(42), WHITE)
    ctext(d, 970, "Follow karein " + HANDLE, XB(52), GOLD2)
    for i, ln in enumerate(["Ye sirf maloomat ke liye hai,", "financial advice nahi.", "Trade apni zimmedari par karein."]):
        ctext(d, 1300 + i * 54, ln, MD(36), GREY)
    return img

# ---------------- video ----------------
def build(cards, out, music):
    tmp = tempfile.mkdtemp()
    durs, ins = [], []
    for i, (img, dur) in enumerate(cards):
        p = os.path.join(tmp, f"c{i}.png"); img.convert("RGB").save(p); durs.append(dur)
        ins += ["-loop", "1", "-t", str(dur + 0.5), "-i", p]
    fc, X = [], 0.5
    for i, dur in enumerate(durs):
        n = int((dur + 0.5) * 30)
        fc.append(f"[{i}:v]scale=1188:-1,zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30,setsar=1[v{i}]")
    last, off = "v0", durs[0]
    for i in range(1, len(durs)):
        fc.append(f"[{last}][v{i}]xfade=transition={'slideleft' if i % 2 else 'fade'}:duration={X}:offset={off - 0.0:.2f}[x{i}]")
        last = f"x{i}"; off += durs[i]
    total = sum(durs) + 0.5 - 0.0
    ai = len(cards)
    fc.append(f"[{ai}:a]volume=0.8,afade=t=in:d=0.6,afade=t=out:st={total - 1.8:.2f}:d=1.8[a]")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", *ins, "-stream_loop", "-1", "-i", music, "-filter_complex", ";".join(fc),
           "-map", f"[{last}]", "-map", "[a]", "-t", f"{total:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
           "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return total

def main():
    out_dir = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "trader", "market"))
    os.makedirs(out_dir, exist_ok=True)
    now = dt.datetime.now(PKT); date = now.strftime("%Y-%m-%d"); weekend = now.weekday() >= 5
    try:
        m = market()
    except Exception as e:
        print("PRICES FAILED:", e); sys.exit(2)
    nd = news_data(date, now.strftime("%A"))
    b, g, px = m["btc"], m["gold"], m["paxg"]
    btc_note = ("Bitcoin 24 ghante mein " + pct(b["chg"]) + (" upar gaya." if b["chg"] >= 0 else " neeche aaya.") +
                f" Range {money(b['low'])} se {money(b['high'])}.")
    gold_note = ("Gold (PAXG) 24 ghante mein " + pct(px["chg"]) + "." +
                 (" Weekend par gold market band hai; spot rate Friday close ke qareeb hai." if weekend else " Spot rate api.gold-api.com se."))
    cards = [(card_cover(now, m), 3.2),
             (card_asset("BITCOIN", "BTC / USDT  •  Binance live", b["price"], 0, b["chg"], b["high"], b["low"], b["series"], btc_note), 4.2)]
    if nd["liq"]: cards.append((card_liq(nd["liq"]), 4.4))
    # the chart comes from PAXG, which trades a little below spot: scale it to the spot price so the picture agrees with the headline
    k = g["price"] / px["series"][-1]
    cards.append((card_asset("GOLD", "XAU / USD spot  •  24h shape: PAXG", g["price"], 2, px["chg"], px["high"] * k, px["low"] * k,
                             [v * k for v in px["series"]], gold_note, approx=True), 4.2))
    cards.append((card_news(nd["news"], nd["events"], weekend), 5.0))
    cards.append((card_outro(), 3.2))
    mp4 = os.path.join(out_dir, f"{date}-market-update.mp4")
    total = build(cards, mp4, os.path.join(HERE, "assets", "music", "trader_beat.mp3"))
    cards[0][0].convert("RGB").save(os.path.join(out_dir, f"{date}-cover.jpg"), quality=88)
    snap = {"date": date, "time_pkt": now.strftime("%H:%M"), "market": {k: {kk: vv for kk, vv in v.items() if kk != "series"} for k, v in m.items()},
            "liq": nd["liq"], "news": nd["news"], "events": nd["events"], "sources": nd["sources"], "duration": round(total, 1)}
    json.dump(snap, open(os.path.join(out_dir, f"{date}.json"), "w"), indent=1, ensure_ascii=False)
    cap = [f"📊 Market Update | {now.strftime('%d %b %Y')} | New York session se pehle", "",
           f"🟠 Bitcoin: {money(b['price'])} ({pct(b['chg'])} 24h)",
           f"🟡 Gold: {money(g['price'], 2)} ({pct(px['chg'])} 24h)"]
    if nd["liq"]:
        cap.append(f"💥 24h liquidations: {big_money(nd['liq']['total_usd_24h'])} (Longs {big_money(nd['liq']['long_usd'])} • Shorts {big_money(nd['liq']['short_usd'])})")
    if nd["news"]:
        cap += ["", "📰 Aaj ki khabrein:"] + [f"• {n['headline']}" for n in nd["news"]]
    cap += ["", "📈 Live charts + Alpha Engine: mushtaritrader.com", "🔔 Roz shaam 7 baje market update ke liye follow karein " + HANDLE, "",
            "⚠️ Sirf maloomat ke liye, financial advice nahi.", "",
            "#MushtariTrader #MarketUpdate #Bitcoin #Gold #XAUUSD #BTC #CryptoNews #Liquidation #Trading #Forex #Pakistan"]
    open(os.path.join(out_dir, f"{date}-caption.txt"), "w").write("\n".join(cap))
    print(f"OK {mp4} {total:.1f}s cards={len(cards)} liq={'yes' if nd['liq'] else 'no'} news={len(nd['news'])} events={len(nd['events'])}")

if __name__ == "__main__":
    main()
