"""Mushtari Trader ICT / Smart Money Concepts Short engine.

Usage: python3 trader_engine.py episode.json OUT.mp4

episode.json:
{
 "title": "ORDER BLOCK", "subtitle": "ICT Smart Money Concepts", "part": "Lesson 1",
 "handle": "@mushtaritrader",
 "scenes": [ {"say": "<Urdu-script narration, English terms in Latin>", "sub": "<Roman Urdu subtitle>",
              "chart": "<preset>", "label": "<optional headline>"} ... ],
 "outro": {"say": "...", "sub": "...", "big1": "NEXT", "big2": "Fair Value Gap", "line": "Follow @mushtaritrader"}
}
scenes[0] is the title card. Chart presets:
 uptrend, downtrend, bos, choch, order_block, bearish_ob, fvg, liquidity, sellside, premium_discount,
 killzone, entry, mitigation, displacement, text  (text = big label card, no chart)
Every video ends with an "Educational purpose only, not financial advice" line (drawn automatically).
"""
import asyncio, json, math, os, random, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
GAP = 0.25
VOICE, RATE = "ur-PK-AsadNeural", "+12%"
EL_VOICE = "amjid"  # user: same voice on ALL pages (Amjid since 2026-12-12 evening; before: khair, ahmad)  # ElevenLabs Ahmad: confident, clear English terms (user chose real voice 2026-12-11)
def _font(cands, size):
    for c in cands:
        if os.path.exists(c): return ImageFont.truetype(c, size)
    return ImageFont.load_default()
BOLD = ["/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
REG = ["/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
def FB(s): return _font(BOLD, s)
def FR(s): return _font(REG, s)

BG1, BG2 = (5, 8, 15), (11, 16, 27)   # mushtaritrader.com theme
GREEN, RED = (16, 185, 129), (244, 63, 94)
GOLD, BLUE, WHITE, GREY = (251, 191, 36), (34, 211, 238), (240, 244, 250), (120, 135, 160)
CX0, CX1, CY0, CY1 = 70, 1010, 430, 1230   # chart area

HERE = os.path.dirname(os.path.abspath(__file__))
POSTER = os.path.join(HERE, "assets", "trader_poster.png")
ANTON = ["/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"] + BOLD
def FA(s): return _font(ANTON, s)

def gold_text(lay, y, text, font, cx=W / 2):
    d0 = ImageDraw.Draw(lay); tw = d0.textlength(text, font=font); x = cx - tw / 2
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).text((x, y), text, font=font, fill=255)
    bb = m.getbbox()
    if not bb: return
    y0, y1 = bb[1], bb[3]; t = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    stops = np.array([[255, 243, 176], [240, 190, 60], [176, 112, 22], [250, 214, 110]])
    idx = t * 3; lo = np.floor(idx).astype(int).clip(0, 2); fr = idx - lo
    col = stops[lo[:, 0]] * (1 - fr) + stops[lo[:, 0] + 1] * fr
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = col[:, None, :].astype(np.uint8); g[..., 3] = np.array(m)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x, y), text, font=font, fill=(25, 15, 5, 255), stroke_width=6, stroke_fill=(25, 15, 5, 255))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1))); lay.alpha_composite(Image.fromarray(g, "RGBA"))

_P = {}
def poster_bg():
    if "bg" not in _P:
        if os.path.exists(POSTER):
            p = Image.open(POSTER).convert("RGB"); s = H / p.height; p = p.resize((int(p.width * s), H), Image.LANCZOS)
            x0 = int(p.width * .58 - W / 2); x0 = max(0, min(p.width - W, x0)); p = p.crop((x0, 0, x0 + W, H))
            p = p.filter(ImageFilter.GaussianBlur(22)).convert("RGBA")
            p.alpha_composite(Image.new("RGBA", (W, H), (6, 8, 16, 185))); _P["bg"] = p
        else: _P["bg"] = None
    return _P["bg"]

def poster_card():
    if "card" not in _P and os.path.exists(POSTER):
        p = Image.open(POSTER).convert("RGBA"); s = (W - 40) / p.width; p = p.resize((W - 40, int(p.height * s)), Image.LANCZOS)
        fr = Image.new("RGBA", (p.width + 12, p.height + 12), GOLD + (255,)); fr.alpha_composite(p, (6, 6)); _P["card"] = fr
    return _P.get("card")

def grad():
    pb = poster_bg()
    if pb is not None:
        img = pb.copy(); d = ImageDraw.Draw(img, "RGBA")
        for x in range(0, W, 120): d.line((x, 0, x, H), fill=(255, 255, 255, 8))
        for y in range(0, H, 120): d.line((0, y, W, y), fill=(255, 255, 255, 8))
        return img
    return grad_plain()

def grad_plain():
    t = np.linspace(0, 1, H)[:, None, None]
    a = np.array(BG1)[None, None] * (1 - t) + np.array(BG2)[None, None] * t
    img = Image.fromarray(np.repeat(a, W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, 90): d.line((x, 0, x, H), fill=(255, 255, 255, 10))
    for y in range(0, H, 90): d.line((0, y, W, y), fill=(255, 255, 255, 10))
    return img
BASE = None

def ctext(d, y, text, font, fill=WHITE, shadow=True):
    tw = d.textlength(text, font=font); x = (W - tw) / 2
    if shadow: d.text((x + 3, y + 3), text, font=font, fill=(0, 0, 0))
    d.text((x, y), text, font=font, fill=fill)

def wrap(d, text, font, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out


# ---------- fuller look (user's request 2026-12-11: video felt empty) ----------
TRADER_BG = [
    "Dark modern trading room at night, several large monitors glowing with green and red candlestick charts, "
    "neon reflections on a glossy desk, city lights bokeh through the window, cinematic, moody.",
    "Close-up of a glowing curved monitor showing a candlestick chart with green and red candles, dark room, "
    "soft blue and gold rim light, shallow depth of field, bokeh, cinematic.",
    "Abstract dark financial background: blurred glowing stock market screens, floating light particles, "
    "deep navy and gold tones, cinematic bokeh.",
]
TICKER = "EURUSD ▲    XAUUSD ▼    BTCUSD ▲    NAS100 ▲    GBPUSD ▼    US30 ▲    USDJPY ▼    ETHUSD ▲    "

def trader_bgs():
    """One-time library of realistic backgrounds (Gemini key, no ElevenLabs credits)."""
    if "bgs" in _P: return _P["bgs"]
    d = os.path.join(HERE, "assets", "trader_bg"); os.makedirs(d, exist_ok=True); out = []
    for i, pr in enumerate(TRADER_BG):
        f = os.path.join(d, f"bg{i}.png")
        if not os.path.exists(f):
            try:
                import cinema_engine as C
                C.gemini_image(pr + " No text, no letters, no numbers, no logos, no people.", f)
            except Exception as e: print("bg image failed", e)
        if os.path.exists(f):
            im = Image.open(f).convert("RGB"); sc = max(W / im.width, H / im.height) * 1.12
            im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5)).convert("RGBA")
            im.alpha_composite(Image.new("RGBA", im.size, (5, 8, 16, 150))); out.append(im)
    _P["bgs"] = out; return out

_RP = random.Random(5); MOTES = [(_RP.random(), _RP.random(), _RP.uniform(1.5, 3.5), _RP.uniform(0, 6.28)) for _ in range(70)]

def animated_bg(t, dur, seed):
    bgs = trader_bgs()
    if not bgs: return grad()
    im = bgs[seed % len(bgs)]; p = t / max(.1, dur)
    z = 1 + .05 * p; cw, ch = im.width / 1.12 / z, im.height / 1.12 / z
    cx = im.width / 2 + (im.width - cw) / 2 * .6 * math.sin(.35 * t + seed); cy = im.height / 2
    img = im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, 120): d.line((x, 0, x, H), fill=(255, 255, 255, 7))
    for y in range(0, H, 120): d.line((0, y, W, y), fill=(255, 255, 255, 7))
    for x, y, r, ph in MOTES:
        yy = (y * H - 25 * t) % H; a = int(90 * (.5 + .5 * math.sin(2 * t + ph)))
        d.ellipse((x * W - r, yy - r, x * W + r, yy + r), fill=GOLD + (a,))
    return img

def ticker(lay, t):
    d = ImageDraw.Draw(lay, "RGBA"); y0 = H - 245; f = FB(30)
    d.rectangle((0, y0, W, y0 + 54), fill=(0, 0, 0, 150)); d.line((0, y0, W, y0), fill=GOLD + (120,), width=2)
    tw = d.textlength(TICKER, font=f); x = -((t * 140) % tw)
    while x < W:
        cx = x
        for part in TICKER.split("    "):
            if not part: continue
            col = GREEN if "▲" in part else RED
            d.text((cx, y0 + 10), part, font=f, fill=col + (230,)); cx += d.textlength(part + "    ", font=f)
        x += tw

def progress(lay, idx, n, p):
    d = ImageDraw.Draw(lay, "RGBA"); frac = (idx + p) / max(1, n)
    d.rounded_rectangle((60, 280, W - 60, 290), 5, fill=(255, 255, 255, 40))
    d.rounded_rectangle((60, 280, 60 + (W - 120) * frac, 290), 5, fill=GOLD + (230,))

def live_line(d, data, upto, t):
    c = data[max(0, upto - 1)][3]; y = Y(c); x = X(max(0, upto - 1))
    dashed(d, CX0, y, CX1, (255, 255, 255), 2, 10)
    a = int(255 * (.5 + .5 * math.sin(t * 6)))
    d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=GOLD + (a,))
    d.rounded_rectangle((CX1 - 120, y - 22, CX1 + 10, y + 22), 10, fill=(220, 30, 45, 230))
    d.text((CX1 - 104, y - 17), "LIVE", font=FB(28), fill=WHITE)

# ---------- price paths ----------
def path(keys, n=40, seed=1, vol=0.012):
    """keys: list of (index, price) keyframes in 0..1 price space. returns OHLC list."""
    rr = random.Random(seed); xs = [k[0] for k in keys]; ys = [k[1] for k in keys]
    closes = np.interp(np.arange(n + 1), xs, ys)
    out = []
    for i in range(n):
        o, c = closes[i], closes[i + 1]
        c += rr.uniform(-vol, vol) * .6
        hi = max(o, c) + abs(rr.gauss(0, vol)); lo = min(o, c) - abs(rr.gauss(0, vol))
        out.append([o, hi, lo, c])
        closes[i + 1] = c
    return out

PRESETS = {
 "uptrend":   dict(keys=[(0, .2), (6, .38), (10, .3), (16, .52), (20, .43), (27, .68), (31, .58), (38, .82), (40, .8)]),
 "downtrend": dict(keys=[(0, .82), (6, .62), (10, .7), (16, .48), (20, .57), (27, .33), (31, .42), (38, .18), (40, .2)]),
 "bos":       dict(keys=[(0, .25), (8, .5), (13, .38), (22, .62), (25, .58), (28, .5), (35, .75), (40, .78)]),
 "choch":     dict(keys=[(0, .25), (7, .48), (11, .38), (18, .66), (23, .5), (27, .58), (33, .3), (40, .22)]),
 "order_block": dict(keys=[(0, .45), (6, .38), (9, .32), (10, .3), (11, .4), (15, .65), (18, .7), (24, .44), (26, .36), (28, .42), (34, .72), (40, .8)]),
 "bearish_ob": dict(keys=[(0, .55), (6, .62), (9, .68), (10, .7), (11, .6), (15, .35), (18, .3), (24, .56), (26, .64), (28, .58), (34, .28), (40, .2)]),
 "fvg":       dict(keys=[(0, .3), (8, .35), (10, .34), (11, .42), (12, .55), (13, .6), (18, .66), (24, .5), (26, .46), (29, .55), (36, .75), (40, .8)]),
 "liquidity": dict(keys=[(0, .4), (5, .62), (9, .5), (14, .62), (18, .52), (23, .62), (27, .55), (29, .7), (31, .6), (36, .35), (40, .28)]),
 "sellside":  dict(keys=[(0, .6), (5, .38), (9, .5), (14, .38), (18, .48), (23, .38), (27, .45), (29, .28), (31, .4), (36, .65), (40, .72)]),
 "premium_discount": dict(keys=[(0, .2), (10, .85), (16, .6), (22, .45), (26, .3), (30, .4), (36, .7), (40, .75)]),
 "entry":     dict(keys=[(0, .55), (6, .4), (10, .48), (14, .32), (16, .28), (17, .36), (21, .55), (25, .44), (27, .41), (30, .5), (36, .72), (40, .8)]),
 "mitigation": dict(keys=[(0, .5), (8, .3), (10, .28), (14, .6), (20, .7), (27, .36), (30, .33), (34, .55), (40, .66)]),
 "displacement": dict(keys=[(0, .4), (10, .42), (14, .38), (15, .45), (16, .6), (17, .72), (18, .78), (24, .74), (32, .82), (40, .86)]),
 "killzone":  dict(keys=[(0, .5), (6, .52), (10, .48), (14, .45), (17, .62), (20, .58), (24, .55), (28, .5), (31, .72), (36, .68), (40, .7)]),
}

def X(i, n=40): return CX0 + (i + .5) * (CX1 - CX0) / n
def Y(p): return CY1 - p * (CY1 - CY0)

def draw_candles(d, data, upto):
    n = len(data); cw = (CX1 - CX0) / n * .62
    for i in range(min(upto, n)):
        o, hi, lo, c = data[i]; col = GREEN if c >= o else RED; x = X(i, n)
        d.line((x, Y(hi), x, Y(lo)), fill=col, width=3)
        y0, y1 = sorted((Y(o), Y(c)))
        d.rectangle((x - cw / 2, y0, x + cw / 2, max(y1, y0 + 3)), fill=col)

def dashed(d, x0, y, x1, col, w=3, dash=16):
    x = x0
    while x < x1: d.line((x, y, min(x + dash, x1), y), fill=col, width=w); x += dash * 2

def tag(d, x, y, text, col, size=34, anchor="c"):
    f = FB(size); tw = d.textlength(text, font=f); pad = 12
    x0 = x - tw / 2 - pad if anchor == "c" else x
    d.rounded_rectangle((x0, y - size * .75, x0 + tw + 2 * pad, y + size * .75), 12, fill=col + (230,))
    d.text((x0 + pad, y - size * .68), text, font=f, fill=(10, 14, 25))

def annotate(d, preset, data, a):
    """a: 0..1 annotation reveal"""
    if a <= 0: return
    al = int(255 * min(1, a * 2))
    hi = lambda i: data[i][1]; lo = lambda i: data[i][2]
    if preset in ("uptrend", "downtrend"):
        pts = [6, 10, 16, 20, 27, 31, 38]
        labs = ["HH", "HL", "HH", "HL", "HH", "HL", "HH"] if preset == "uptrend" else ["LL", "LH", "LL", "LH", "LL", "LH", "LL"]
        for k, (i, l) in enumerate(zip(pts, labs)):
            if k / len(pts) > a: break
            top = (l in ("HH", "LH")); y = Y(hi(i)) - 40 if top else Y(lo(i)) + 40
            tag(d, X(i), y, l, GREEN if preset == "uptrend" else RED, 30)
    elif preset == "bos":
        y = Y(hi(22)); dashed(d, X(22), y, X(34), GOLD); tag(d, X(30), y - 40, "BOS", GOLD)
    elif preset == "choch":
        y = Y(lo(23)); dashed(d, X(23), y, X(35), BLUE); tag(d, X(30), y + 42, "CHoCH", BLUE)
    elif preset in ("order_block", "bearish_ob", "mitigation"):
        i = {"order_block": 10, "bearish_ob": 10, "mitigation": 10}[preset]
        col = GREEN if preset != "bearish_ob" else RED
        d.rectangle((X(i) - 14, Y(data[i][1]), X(39), Y(data[i][2])), fill=col + (70,), outline=col + (220,), width=3)
        tag(d, X(i) + 120, Y(data[i][1]) - 34 if preset != "bearish_ob" else Y(data[i][2]) + 34,
            {"order_block": "Bullish OB", "bearish_ob": "Bearish OB", "mitigation": "Mitigation"}[preset], col, 32)
    elif preset == "fvg":
        top, bot = data[12][2], data[10][1]
        d.rectangle((X(11) - 14, Y(top), X(39), Y(bot)), fill=GOLD + (70,), outline=GOLD + (220,), width=3)
        tag(d, X(22), Y(top) - 34, "FVG", GOLD)
    elif preset == "liquidity":
        y = Y(.64); dashed(d, X(4), y, X(28), GOLD); tag(d, X(12), y - 40, "$$$  Buy-side Liquidity", GOLD, 30)
        if a > .6: tag(d, X(29), Y(hi(29)) - 40, "SWEEP", RED, 30)
    elif preset == "sellside":
        y = Y(.36); dashed(d, X(4), y, X(28), GOLD); tag(d, X(12), y + 42, "$$$  Sell-side Liquidity", GOLD, 30)
        if a > .6: tag(d, X(29), Y(lo(29)) + 42, "SWEEP", GREEN, 30)
    elif preset == "premium_discount":
        yh, yl = Y(hi(10)), Y(data[0][2]); ym = (yh + yl) / 2
        d.rectangle((X(10), yh, X(39), ym), fill=RED + (45,)); d.rectangle((X(10), ym, X(39), yl), fill=GREEN + (45,))
        dashed(d, X(10), ym, X(39), WHITE); tag(d, X(33), ym - 34, "50% EQ", WHITE, 28)
        tag(d, X(18), yh + 40, "PREMIUM (Sell)", RED, 30); tag(d, X(18), yl - 40, "DISCOUNT (Buy)", GREEN, 30)
    elif preset == "killzone":
        for (s, e, name, col) in ((12, 19, "LONDON", BLUE), (27, 34, "NEW YORK", GOLD)):
            d.rectangle((X(s) - 12, CY0, X(e) + 12, CY1), fill=col + (40,), outline=col + (160,), width=2)
            tag(d, (X(s) + X(e)) / 2, CY0 + 40, name, col, 28)
    elif preset == "entry":
        tag(d, X(16), Y(lo(16)) + 42, "SWEEP", GOLD, 28)
        if a > .3: y = Y(hi(10)); dashed(d, X(10), y, X(22), BLUE); tag(d, X(19), y - 36, "CHoCH", BLUE, 28)
        if a > .55:
            d.rectangle((X(16) - 14, Y(data[16][1]), X(39), Y(data[16][2])), fill=GREEN + (60,), outline=GREEN + (200,), width=3)
        if a > .75:
            ent = Y(data[16][1]); sl = Y(data[16][2]) + 25; tp = Y(.8)
            for yy, l, col in ((ent, "ENTRY", WHITE), (sl, "SL", RED), (tp, "TP", GREEN)):
                d.line((X(27), yy, X(39), yy), fill=col, width=3); tag(d, X(37), yy - 30 if l != "SL" else yy + 30, l, col, 26)
    elif preset == "displacement":
        d.rectangle((X(14) - 16, Y(hi(18)), X(18) + 16, Y(lo(14))), outline=GOLD + (230,), width=4)
        tag(d, X(16), Y(hi(18)) - 40, "DISPLACEMENT", GOLD, 30)

def subtitle(lay, text):
    d = ImageDraw.Draw(lay); f = FB(46); ls = wrap(d, text, f, W - 170); lh = 64
    boxh = lh * len(ls) + 46; y0 = 1330
    d.rounded_rectangle((50, y0, W - 50, y0 + boxh), 30, fill=(0, 0, 0, 170), outline=GOLD + (190,), width=3)
    for i, l in enumerate(ls): ctext(d, y0 + 20 + i * lh, l, f)

def chrome(lay, ep):
    d = ImageDraw.Draw(lay)
    gold_text(lay, 95, "MUSHTARI TRADER", FA(92))
    ctext(d, 222, ep.get("subtitle", "ICT Smart Money Concepts"), FR(32), fill=(220, 225, 235), shadow=True)
    ctext(d, H - 170, ep.get("handle", "@mushtaritrader"), FB(34), fill=(255, 255, 255, 190), shadow=False)
    ctext(d, H - 115, "Educational purpose only • Not financial advice", FR(26), fill=(170, 180, 200), shadow=False)

def frame(ep, kind, sc, t, dur):
    p = t / dur; img = animated_bg(t, dur, sc.get('_seed', 3)) if kind == 'scene' else BASE.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    if kind == "title" and ep.get("hook"):  # since 2026-12-17: hook first (moving chart + big question from frame 0), lesson name after
        data = sc["_data"]; upto = max(1, int(len(data) * min(1, .15 + p / .6)))
        d.rounded_rectangle((CX0 - 30, CY0 - 40, CX1 + 30, CY1 + 40), 24, fill=(5, 8, 15, 150), outline=GOLD + (120,), width=2)
        draw_candles(d, data, upto); live_line(d, data, upto, t)
        pulse = 1 + .025 * math.sin(t * 4); fh = FA(int(86 * pulse))
        for i, l in enumerate(wrap(d, ep["hook"], fh, W - 100)[:3]): gold_text(lay, 1300 + i * 104, l, fh)
        if p > .45: tag(d, W / 2, 330, (ep.get("part", "") + ": " + ep["title"]).strip(": "), GOLD, 40)
    elif kind == "title":
        card = poster_card()
        if card is not None:
            z = 1 + .04 * p; c2 = card.resize((int(card.width * z), int(card.height * z)), Image.BILINEAR)
            img.alpha_composite(c2, (int((W - c2.width) / 2), int(330 - (c2.height - card.height) / 2)))
        s = min(1, t / .6)
        ctext(d, 1000, ep.get("part", ""), FB(54), fill=GOLD)
        sz = 130 if len(ep["title"]) <= 12 else 104
        while sz > 70 and max(d.textlength(w, font=FA(sz)) for w in ep["title"].split()) > W - 100: sz -= 4  # a long single word must not run off the edges
        f = FA(sz)
        for i, l in enumerate(wrap(d, ep["title"], f, W - 100)): gold_text(lay, 1080 + i * 150, l, f)
        if s < 1:
            arr = np.array(lay); arr[..., 3] = (arr[..., 3] * s).astype(np.uint8); lay = Image.fromarray(arr)
    elif kind == "outro":
        card = poster_card()
        if card is not None: img.alpha_composite(card, (int((W - card.width) / 2), 330))
        ctext(d, 1000, sc.get("big1", "NEXT LESSON"), FB(56), fill=WHITE)
        f = FA(120)
        for i, l in enumerate(wrap(d, sc.get("big2", ""), f, W - 100)): gold_text(lay, 1080 + i * 140, l, f)
        if p > .3: ctext(d, 1420, sc.get("line", "Follow karein @mushtaritrader"), FB(46))
    else:
        if sc.get("chart") == "list":
            items = sc.get("items", []); f = FB(48); fh = FA(64)
            if sc.get("label"): gold_text(lay, 300, sc["label"], fh)
            d.rounded_rectangle((60, 410, W - 60, 1270), 24, fill=(5, 8, 15, 170), outline=GOLD + (120,), width=2)
            step = min(160, 800 / max(1, len(items)))
            for k, it in enumerate(items):
                if k / max(1, len(items)) > p / .7: break
                y = 440 + k * step
                num, txt = (it.split(" ", 1) + [""])[:2] if it[:2].strip().isdigit() else ("•", it)
                d.rounded_rectangle((95, y + 6, 180, y + 76), 16, fill=GOLD + (235,))
                tw = d.textlength(num, font=FB(36)); d.text((137 - tw / 2, y + 14), num, font=FB(36), fill=(15, 12, 5))
                d.text((205, y + 10), txt, font=f, fill=WHITE)
        elif sc.get("chart", "text") != "text":
            data = sc["_data"]; reveal = min(1, p / .55)
            d.rounded_rectangle((CX0 - 30, CY0 - 40, CX1 + 30, CY1 + 40), 24, fill=(5, 8, 15, 150), outline=GOLD + (120,), width=2)
            upto = max(1, int(len(data) * reveal))
            draw_candles(d, data, upto)
            if reveal < 1 or p < .5: live_line(d, data, upto, t)
            annotate(d, sc["chart"], data, (p - .5) / .4)
            if sc.get("label"): tag(d, W / 2, 330, sc["label"], GOLD, 44)
        else:
            ghost = sc.get("_ghost")
            if ghost:  # faint moving chart behind big-text scenes so they never look empty
                g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_candles(ImageDraw.Draw(g, "RGBA"), ghost, max(1, int(len(ghost) * min(1, p / .8))))
                arr = np.array(g); arr[..., 3] = (arr[..., 3] * .35).astype(np.uint8); lay.alpha_composite(Image.fromarray(arr))
            pulse = 1 + .03 * math.sin(t * 3)
            f = FA(int(110 * pulse))
            for i, l in enumerate(wrap(d, sc.get("label", ""), f, W - 120)): gold_text(lay, 620 + i * 140, l, f)
        subtitle(lay, sc["sub"])
        progress(lay, sc.get("_idx", 1), sc.get("_n", 10), p)
    ticker(lay, t + 7 * sc.get("_idx", 0))
    chrome(lay, ep); img.alpha_composite(lay)
    return img

async def tts_all(texts, wd, speed=1.15):
    """Real ElevenLabs voice (user's request 2026-12-11); cinema_engine.voice falls back to edge-tts on failure."""
    import cinema_engine as C
    out = []
    for i, t in enumerate(texts):
        f = os.path.join(wd, f"l{i}.mp3"); C.voice(C.spoken({"text": t}), f, EL_VOICE, speed=speed, stability=0.5, style=0.25)
        out.append((f, float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))))
    return out

def render_scene(args):
    global BASE
    ep, kind, sc, d, out, seed = args
    BASE = grad()
    preset = (ep.get("hook_chart", "displacement") if ep.get("hook") else "uptrend") if kind == "title" else sc.get("chart", "text")
    if preset not in PRESETS and kind == "title": preset = "uptrend"
    if preset in PRESETS: sc["_data"] = path(PRESETS[preset]["keys"], seed=seed)
    else: sc["_ghost"] = path(PRESETS["uptrend"]["keys"] if seed % 2 else PRESETS["downtrend"]["keys"], seed=seed)
    sc["_seed"] = seed
    dur = d + GAP; n = int(round(dur * FPS)); tmp = out[:-4] + ".tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n):
        t = k / FPS; img = frame(ep, kind, sc, t, dur)
        fade = min(1, (dur - t) / .2) if kind == "title" else min(1, t / .2, (dur - t) / .2)
        if fade < 1: img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0, fade))
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, out)
    return out

def still(ep, kind, sc, t, dur, seed=3):
    global BASE
    BASE = grad(); preset = (ep.get("hook_chart", "displacement") if ep.get("hook") else "uptrend") if kind == "title" else sc.get("chart", "text")
    if preset not in PRESETS and kind == "title": preset = "uptrend"
    if preset in PRESETS: sc["_data"] = path(PRESETS[preset]["keys"], seed=seed)
    return frame(ep, kind, sc, t, dur).convert("RGB")

def trader_audio():
    """Background beat + whoosh, made once with ElevenLabs and reused from auto/assets/."""
    import cinema_engine as C
    md = os.path.join(HERE, "assets", "music"); sd = os.path.join(HERE, "assets", "sfx"); os.makedirs(md, exist_ok=True); os.makedirs(sd, exist_ok=True)
    mf, wf = os.path.join(md, "trader_beat.mp3"), os.path.join(sd, "trader_whoosh.mp3")
    if not os.path.exists(mf):
        st, b = C.xi("POST", "/v1/music?output_format=mp3_44100_128", {"prompt": "Modern minimal motivational finance background beat: "
                     "soft deep bass, light electronic plucks, gentle hi-hats, focused and confident, steady 100 bpm, loopable, instrumental, "
                     "no vocals, sits quietly under a voice-over.", "music_length_ms": 60000, "force_instrumental": True})
        if st == 200: open(mf, "wb").write(b)
        else: print("beat failed", st, b[:200])
    if not os.path.exists(wf):
        st, b = C.xi("POST", "/v1/sound-generation", {"text": "short soft cinematic swoosh transition, clean, subtle", "duration_seconds": 1.0, "prompt_influence": 0.6})
        if st == 200: open(wf, "wb").write(b)
        else: print("whoosh failed", st, b[:200])
    return (mf if os.path.exists(mf) else None), (wf if os.path.exists(wf) else None)

def main(epf, outf):
    from multiprocessing import Pool
    ep = json.load(open(epf, encoding="utf-8")); wd = tempfile.mkdtemp()
    items = [("title", ep["scenes"][0])] + [("scene", s) for s in ep["scenes"][1:]] + [("outro", ep["outro"])]
    aud = asyncio.run(tts_all([s["say"] for _, s in items], wd, ep.get("voice_speed", 1.15)))
    import cinema_engine as C  # keep the video <= 88 s whatever the voice's pace (user's rule)
    aud = [(g, C.dur(g)) for g in C.fit_voices([f for f, _ in aud], 86.5, GAP)]
    for i, (k, s) in enumerate(items): s["_idx"], s["_n"] = i, len(items) - 1
    trader_bgs()
    jobs = [(ep, k, s, d, os.path.join(wd, f"s{i}.mp4"), i + 3) for i, ((k, s), (f, d)) in enumerate(zip(items, aud))]
    with Pool(min(8, os.cpu_count() or 2)) as pool: outs = pool.map(render_scene, jobs)
    mux(wd, outs, aud, outf)
    print(f"OK {outf} {sum(d + GAP for _, d in aud):.1f}s")
    keep = ep.get("yt_keep")  # YouTube short cut (user's request 2026-12-17): only these scene indices (0 = hook/title) + the outro
    if keep:
        sel = [i for i in range(len(items)) if i in keep or items[i][0] == "outro"]
        yf = outf[:-4] + "-yt.mp4"; mux(wd, [outs[i] for i in sel], [aud[i] for i in sel], yf, "yt")
        print(f"OK {yf} {sum(aud[i][1] + GAP for i in sel):.1f}s (YouTube cut)")

def mux(wd, outs, aud, outf, tag="full"):
    open(os.path.join(wd, f"list-{tag}.txt"), "w").write("".join(f"file '{o}'\n" for o in outs))
    ins, fl = [], []
    for i, (f, d) in enumerate(aud):
        dd = round((d + GAP) * FPS) / FPS; ins += ["-i", f]
        fl.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{dd:.4f},asetpts=PTS-STARTPTS[a{i}]")
    starts, t0 = [], 0.0
    for _, d in aud: starts.append(t0); t0 += round((d + GAP) * FPS) / FPS
    total = t0; m = len(aud)
    fc = ";".join(fl) + ";" + "".join(f"[a{i}]" for i in range(len(aud))) + f"concat=n={len(aud)}:v=0:a=1,asplit=2[vo][key]"
    mix = ["[vo]"]
    mf, wf = trader_audio()
    if mf:  # soft beat under the voice, ducked
        ins += ["-stream_loop", "-1", "-i", mf]
        fc += (f";[{m}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume=0.28,afade=t=in:d=1,"
               f"afade=t=out:st={max(0, total - 2):.3f}:d=2[mu];[mu][key]sidechaincompress=threshold=0.05:ratio=5:attack=20:release=400[duck]")
        mix.append("[duck]"); m += 1
    else: fc += ";[key]anullsink"
    if wf:  # whoosh on every scene change
        ins += ["-i", wf]; k = len(starts) - 1
        fc += f";[{m}:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.35,asplit={k}" + "".join(f"[w{j}]" for j in range(k))
        for j in range(k):
            ms = max(0, int(starts[j + 1] * 1000) - 250); fc += f";[w{j}]adelay={ms}|{ms}[wd{j}]"; mix.append(f"[wd{j}]")
    fc += ";" + "".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[a]", "-c:a", "aac", "-b:a", "160k", os.path.join(wd, f"voice-{tag}.m4a")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(wd, f"list-{tag}.txt"), "-c", "copy", os.path.join(wd, f"v-{tag}.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(wd, f"v-{tag}.mp4"), "-i", os.path.join(wd, f"voice-{tag}.m4a"), "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-shortest", "-movflags", "+faststart", outf], check=True)

if __name__ == "__main__":
    if sys.argv[1] == "--stills":
        ep = json.load(open(sys.argv[2], encoding="utf-8")); ims = []
        items = [("title", ep["scenes"][0])] + [("scene", s) for s in ep["scenes"][1:]] + [("outro", ep["outro"])]
        for k, s in items: ims.append(still(ep, k, s, 4.6, 5.0))
        cols = 7; rows = math.ceil(len(ims) / cols); sh = Image.new("RGB", (cols * 216, rows * 384))
        for i, im in enumerate(ims): sh.paste(im.resize((216, 384)), ((i % cols) * 216, (i // cols) * 384))
        sh.save(sys.argv[3], quality=85)
    else:
        main(sys.argv[1], sys.argv[2])
