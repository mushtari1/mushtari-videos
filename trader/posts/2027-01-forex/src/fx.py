"""Forex ki Asli Math renderer (Mushtari Trader, 1080x1920 30 fps).
python3 fx.py FX001 [--frames t1,t2,...]   (voice from fx_voice.py, Laksh 1.05; --frames = only save stills)
Look = the cycle/PSX explainer videos: dark trading theme, gold brand colour, header logo, big numbers,
footer handle. Per line one animated visual (all illustrative maths unless the plan cites a source)."""
import sys, os, json, re, math, wave, subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = '/home/user/mushtari-videos'
SCR = os.environ.get('FX_SCRATCH', '/tmp/claude-0/s/466858583335/scratchpad/fx')
eid = sys.argv[1]
STILLS = sys.argv[sys.argv.index('--frames') + 1] if '--frames' in sys.argv else None
plan = json.load(open(f'{REPO}/trader/forex_plan.json', encoding='utf-8'))
EP = {e['id']: e for e in plan['episodes']}[eid]
EPN = int(eid[2:])
FPS = 30; W, H = 1080, 1920
SERIES = f"FOREX KI ASLI MATH · EP {EPN}"

# ---------------- audio ----------------
D = f'{SCR}/{eid}'; os.makedirs(D, exist_ok=True)
aud = []
for i, l in enumerate(EP['lines']):
    f = f'{D}/s{i}.mp3'
    if not os.path.exists(f):
        sys.path.insert(0, f'{REPO}/auto'); import cinema_engine as CE
        CE.voice(l['say'], f, 'laksh', speed=1.05)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-ac', '1', '-ar', '44100', f'{D}/s{i}.wav'], check=True)
    with wave.open(f'{D}/s{i}.wav') as w: aud.append(np.frombuffer(w.readframes(w.getnframes()), np.int16))
SR = 44100; INTRO = 0.5; GAP = 0.32; OUT = 2.6
tl = []; t = INTRO; pcm = [np.zeros(int(SR * INTRO), np.int16)]
for a in aud:
    d_ = len(a) / SR; tl.append((t, t + d_)); pcm += [a, np.zeros(int(SR * GAP), np.int16)]; t += d_ + GAP
TOT = t + OUT; pcm.append(np.zeros(int(SR * OUT), np.int16))
with wave.open(f'{D}/voice.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(pcm).tobytes())

# ---------------- look ----------------
PB = "/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf"; PX = "/usr/share/fonts/truetype/poppins/Poppins-ExtraBold.ttf"
@lru_cache(maxsize=512)
def F(p, s): return ImageFont.truetype(p, max(8, int(s)))
GOLD = (232, 190, 92); WHITE = (245, 245, 245); GREY = (160, 166, 180); DIM = (90, 96, 110)
RED = (239, 83, 80); GREEN = (38, 194, 129); BLUE = (90, 160, 255)
PANEL = (16, 20, 30); EDGE = (44, 50, 66); BG = (8, 10, 16)
VX0, VX1, VY0, VY1 = 50, 1030, 545, 1615; CX = 540

def cl(u): return max(0.0, min(1.0, u))
def eo(u): u = cl(u); return 1 - (1 - u) ** 3
def ss(u): u = cl(u); return u * u * (3 - 2 * u)
def back(u):
    u = cl(u); c = 1.70158; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def A(c, a): return (c[0], c[1], c[2], int(255 * cl(a)))
def TA(c, a, bg=(11, 13, 19)):  # Pillow ignores the alpha of text: fade text by mixing its colour into the dark background
    a = cl(a); return tuple(int(c[k] * a + bg[k] * (1 - a)) for k in range(3))
def ap(lt, t0, d=0.35): return eo((lt - t0) / d)
def num(v, dec=0):
    s = f"{abs(v):,.{dec}f}"; return ('-' if v < 0 else '') + s

def fit(s, size, maxw, path=PX):
    while size > 14 and F(path, size).getlength(s) > maxw: size -= 2
    return F(path, size)
def txt(d, x, y, s, size, col, a=1.0, path=PX, maxw=960, anchor='mm'):
    f = fit(s, size, maxw, path)
    if a > 0.01: d.text((x, y), s, font=f, fill=TA(col, a), anchor=anchor)
    return f
def pop(d, x, y, s, size, col, a, path=PX, maxw=960):
    """text that grows in (a: 0..1, overshoot)"""
    if a <= 0: return
    k = 0.6 + 0.4 * back(a); txt(d, x, y, s, size * k, col, min(1, a * 1.6), path, maxw)
def panel(d, box, fill=PANEL, edge=EDGE, r=30, a=1.0, w=3):
    d.rounded_rectangle(box, r, fill=A(fill, 0.92 * a), outline=A(edge, a), width=w)
def pill(d, x, y, s, col, a=1.0, size=34, fg=BG, anchor='mm'):
    f = F(PX, size); tw = f.getlength(s); h = size * 1.55
    if anchor == 'lm': x = x + tw / 2 + h * 0.45
    d.rounded_rectangle((x - tw / 2 - h * 0.45, y - h / 2, x + tw / 2 + h * 0.45, y + h / 2), h / 2, fill=A(col, a))
    if a > 0.6: d.text((x, y + 1), s, font=f, fill=fg, anchor='mm')
def arrow(d, x0, y0, x1, y1, col, a=1.0, w=12, head=34):
    ang = math.atan2(y1 - y0, x1 - x0); bx, by = x1 - head * math.cos(ang), y1 - head * math.sin(ang)
    d.line((x0, y0, bx, by), fill=A(col, a), width=w)
    px, py = -math.sin(ang) * head * 0.62, math.cos(ang) * head * 0.62
    d.polygon([(x1, y1), (bx + px, by + py), (bx - px, by - py)], fill=A(col, a))
def cross(d, x, y, r, col, a=1.0, w=12):
    d.line((x - r, y - r, x + r, y + r), fill=A(col, a), width=w); d.line((x - r, y + r, x + r, y - r), fill=A(col, a), width=w)
def tick(d, x, y, r, col, a=1.0, w=12):
    d.line((x - r, y, x - r * 0.3, y + r * 0.7, x + r, y - r * 0.7), fill=A(col, a), width=w, joint='curve')
def dashed(d, x0, y, x1, col, a=1.0, w=4, dash=18):
    x = x0
    while x < x1: d.line((x, y, min(x + dash, x1), y), fill=A(col, a), width=w); x += dash * 1.8
def misaal(d, a=1.0, x=VX0 + 20, y=VY0 + 35, s="MISAAL"):
    pill(d, x, y, s, GREY, a, 26, anchor='lm')
def source(d, s, a=1.0, y=VY1 - 22):
    txt(d, CX, y, s, 26, GREY, a, PB, 960)

class Line:
    def __init__(s, i):
        s.i = i; s.text = EP['lines'][i]['text']; s.a, s.b = tl[i]; s.dur = s.b - s.a
    def tw(s, sub, k=0.0):
        j = s.text.find(sub)
        if j < 0: raise ValueError(f'{eid} line {s.i}: "{sub}" not in "{s.text}"')
        return (j + k * len(sub)) / len(s.text) * s.dur
LINES = [Line(i) for i in range(len(EP['lines']))]

# ---------------- base frame ----------------
base = Image.new('RGB', (W, H), BG); g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((-250, -350, W + 250, 520), fill=80)
base.paste(Image.new('RGB', (W, H), (120, 80, 10)), (0, 0), g.filter(ImageFilter.GaussianBlur(120))); bd = ImageDraw.Draw(base)
for yy in range(VY0 + 40, VY1, 95): bd.line((0, yy, W, yy), fill=(16, 19, 27), width=1)
for xx in range(45, W, 110): bd.line((xx, VY0, xx, VY1), fill=(14, 17, 24), width=1)
LOGO = Image.open("/home/user/mushtaritrader/dp-trader.jpg").convert("RGB")
def logo(img, x, y, s):
    lg = LOGO.resize((s, s)); m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
    ImageDraw.Draw(img).ellipse((x - 4, y - 4, x + s + 4, y + s + 4), fill=GOLD); img.paste(lg, (x, y), m)
logo(base, 48, 48, 92)
bd.text((166, 54), "MUSHTARI TRADER", font=F(PX, 30), fill=GOLD); bd.text((166, 94), SERIES, font=F(PB, 26), fill=GREY)
TITLES = {'FX001': ("50% LOSS", "KA HISAAB"), 'FX002': ("1:100", "LEVERAGE"), 'FX003': ("PIP AUR", "LOT"),
          'FX004': ("1% KA", "USOOL"), 'FX005': ("NFP", "FRIDAY")}
t1, t2 = TITLES[eid]; ts = 88
while F(PX, ts).getlength(t1 + " " + t2) > 990: ts -= 4
bd.text((44, 160), t1, font=F(PX, ts), fill=WHITE); bd.text((44 + bd.textlength(t1 + " ", font=F(PX, ts)), 160), t2, font=F(PX, ts), fill=GOLD)
CY = 282
s_ = "@mushtaritrader · mushtaritrader.com"; bd.text((W // 2, 1668), s_, font=F(PB, 30), fill=GOLD, anchor='mm')
s_ = "Sirf taleem ke liye, financial advice nahi"; bd.text((W // 2, 1708), s_, font=F(PB, 22), fill=GREY, anchor='mm')

# ---------------- kinetic captions ----------------
REDW = {'loss', 'nuqsaan', 'saaf', 'ghalat', 'khilaaf', 'ulti', 'khatarnak', 'slippage', 'jaayega', 'jazbaat', 'stop'}
GRNW = {'profit', 'faida', 'bachao', 'bacha', 'kamana', 'wapas'}
GLDW = {'sabaq', 'batao', 'misaal', 'leverage', 'pip', 'lot', 'esma', 'nfp', 'cpi', 'formula', 'risk', 'spread', 'usool', 'standard',
        'mini', 'micro', 'mushtari', 'trader', 'gold', 'eurusd', 'lakh', 'comment', 'haan', 'na', 'out', 'round'}
def wcol(w):
    k = re.sub(r'[^a-z]', '', w.lower())
    if re.search(r'[\d$%¢]', w): return GOLD
    if k in REDW: return RED
    if k in GRNW: return GREEN
    if k in GLDW: return GOLD
    return WHITE
CAPH = 212
def layout(txt_):
    size = 52
    while True:
        f = F(PB, size); words = txt_.split(); rows = []; cur = []
        for w_ in words:
            if f.getlength(' '.join(cur + [w_])) <= 990: cur.append(w_)
            else: rows.append(cur); cur = [w_]
        rows.append(cur)
        if len(rows) * size * 1.28 <= CAPH or size < 32: break
        size -= 4
    lh = size * 1.28; y = CY + (CAPH - lh * len(rows)) / 2; out = []
    n = sum(len(w_) + 1 for w_ in words); c = 0
    for r in rows:
        x = (W - f.getlength(' '.join(r))) / 2
        for w_ in r:
            out.append((x, y, w_, wcol(w_), c / n)); c += len(w_) + 1; x += f.getlength(w_ + ' ')
        y += lh
    return f, out
CAPS = [layout(L.text) for L in LINES]
def caption(d, i, lt):
    f, words = CAPS[i]; dur = LINES[i].dur
    for (x, y, w_, col, frac) in words:
        t0 = frac * dur * 0.92 - 0.12
        a = 1.0 if i == 0 else cl((lt - t0) / 0.18)  # the hook line is on screen from frame 0
        if a <= 0: continue
        dy = (1 - eo(a)) * 14
        d.text((x, y + dy), w_, font=f, fill=TA(col, a, (20, 16, 12)))

# ---------------- shared scenes ----------------
def sc_quiz(q1, q2, box, hint="Comment mein jawab likho", buttons=None):
    def f(S, lt, L):
        d = S.d; a = ap(lt, 0.0)
        panel(d, (VX0 + 20, VY0 + 60, VX1 - 20, VY1 - 60), a=a, edge=GOLD)
        pill(d, CX, VY0 + 150, "SAWAAL", GOLD, a, 44)
        txt(d, CX, VY0 + 265, q1, 72, WHITE, ap(lt, 0.15), maxw=880)
        txt(d, CX, VY0 + 365, q2, 72, GOLD, ap(lt, 0.35), maxw=880)
        if buttons:
            for k, (b, col) in enumerate(buttons):
                x = CX + (k * 2 - 1) * 210; aa = ap(lt, 0.6 + k * 0.2); pulse = 1 + 0.04 * math.sin(lt * 6 + k * 3)
                ww, hh = 170 * pulse, 95 * pulse
                d.rounded_rectangle((x - ww, 1090 - hh, x + ww, 1090 + hh), 40, fill=A(col, 0.18 * aa), outline=A(col, aa), width=6)
                txt(d, x, 1090, b, 92, col, aa)
        else:
            aa = ap(lt, 0.6); pulse = 1 + 0.05 * math.sin(lt * 6)
            ww, hh = 300 * pulse, 110 * pulse
            d.rounded_rectangle((CX - ww, 1090 - hh, CX + ww, 1090 + hh), 40, fill=A(GOLD, 0.12 * aa), outline=A(GOLD, aa), width=6)
            txt(d, CX, 1090, box, 120, GOLD, aa, maxw=540)
        aa = ap(lt, 1.0); txt(d, CX, 1290, hint, 50, WHITE, aa, PB, 880)
        bob = 14 * math.sin(lt * 5); arrow(d, CX, 1350 + bob, CX, 1460 + bob, GOLD, aa, 14, 46)
    return f
def sc_end(S, lt, L):
    d = S.d; a = ap(lt, 0.0, 0.4)
    panel(d, (VX0 + 20, VY0 + 60, VX1 - 20, VY1 - 60), a=a, edge=GOLD)
    if a > 0.3: logo(S.img, CX - 120, VY0 + 160, 240)
    txt(d, CX, VY0 + 500, "FOLLOW", 64, WHITE, ap(lt, 0.15))
    pop(d, CX, VY0 + 600, "@mushtaritrader", 96, GOLD, ap(lt, 0.25, 0.5), maxw=880)
    txt(d, CX, VY0 + 700, "Forex ki Asli Math · roz ek naya sabaq", 38, GREY, ap(lt, 0.45), PB, 880)
    a2 = ap(lt, L.tw("Ye sirf"), 0.4)
    d.rounded_rectangle((VX0 + 70, VY0 + 790, VX1 - 70, VY0 + 960), 24, fill=A(RED, 0.12 * a2), outline=A(RED, 0.8 * a2), width=3)
    txt(d, CX, VY0 + 840, "Ye sirf taleem hai,", 52, WHITE, a2, PB, 860)
    txt(d, CX, VY0 + 910, "financial advice nahi", 52, WHITE, a2, PB, 860)
def sc_hook(rows, under=None):
    """rows: (text, colour, size, y). Full on frame 0 (thumbnail), gentle pulse after."""
    def f(S, lt, L):
        d = S.d; pill(d, CX, VY0 + 70, SERIES, GOLD, 1, 30)
        for k, (s, col, size, y) in enumerate(rows):
            p = 1 + 0.035 * math.sin(S.t * 4 + k)
            txt(d, CX, y, s, size * p, col, 1, maxw=960)
        if under: under(S, lt, L)
    return f
def sc_sabaq(rows, extra=None):
    def f(S, lt, L):
        d = S.d; pill(d, CX, VY0 + 80, "SABAQ", GOLD, ap(lt, 0), 44)
        for k, (s, col, size, y, at) in enumerate(rows):
            t0 = L.tw(at) - 0.2 if isinstance(at, str) else at
            a = ap(lt, t0, 0.4); dx = (1 - eo(a)) * 60
            txt(d, CX + dx, y, s, size, col, a, maxw=920)
        if extra: extra(S, lt, L)
    return f
def bar_h(d, x0, y0, x1, y1, frac, col, a=1.0, ghost=True):
    if ghost: d.rounded_rectangle((x0, y0, x1, y1), 18, outline=A(DIM, a), width=3)
    if frac > 0.005: d.rounded_rectangle((x0, y0, x0 + (x1 - x0) * frac, y1), 18, fill=A(col, a))

def candles(d, x0, y0, x1, y1, data, a=1.0, upto=None, lo=None, hi=None):
    """data: list of (o,h,l,c); draws within box"""
    n = len(data); upto = n if upto is None else upto
    lo = min(x[2] for x in data) if lo is None else lo; hi = max(x[1] for x in data) if hi is None else hi
    Y = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0); cw = (x1 - x0) / n
    for k in range(int(math.ceil(upto))):
        o, h_, l_, c = data[k]; aa = a * cl(upto - k) if k == int(upto) else a
        col = GREEN if c >= o else RED; xc = x0 + cw * (k + 0.5)
        d.line((xc, Y(h_), xc, Y(l_)), fill=A(col, aa), width=4)
        top, bot = Y(max(o, c)), Y(min(o, c)); d.rectangle((xc - cw * 0.32, top, xc + cw * 0.32, max(bot, top + 3)), fill=A(col, aa))
    return Y, cw

# ---------------- episode scenes ----------------
SC = {}
if eid == 'FX001':
    def u0(S, lt, L):
        arrow(S.d, CX, 1000, CX, 1100, GOLD, 1, 14, 44)
    SC[0] = sc_hook([("-50%", RED, 250, 800), ("LOSS", GREY, 50, 935), ("+100%", GREEN, 250, 1225), ("WAPAS AANE KE LIYE", GREY, 50, 1385)], u0)
    def s1(S, lt, L):
        d = S.d; misaal(d, ap(lt, 0)); t0 = L.tw("50% loss") - 0.1; u = ss((lt - t0) / 0.9)
        txt(d, CX, 700, "ACCOUNT", 46, GREY, ap(lt, 0), PB)
        v = 1000 - 500 * u; txt(d, CX, 820, "$" + num(v), 170, GOLD if u < 1 else WHITE, ap(lt, 0))
        x0, x1 = 120, 960; bar_h(d, x0, 960, x1, 1140, 1 - 0.5 * u, GOLD, ap(lt, 0.1))
        if u > 0: d.rounded_rectangle((x0 + (x1 - x0) * (1 - 0.5 * u), 960, x1, 1140), 18, fill=A(RED, 0.35 * (1 - u) + 0.12), outline=A(RED, 0.9), width=4)
        pop(d, 800, 1250, "-50%", 110, RED, ap(lt, t0 + 0.3, 0.4))
        a = ap(lt, L.tw("bache") - 0.1); txt(d, CX, 1430, "Bache: $500", 80, WHITE, a)
    SC[1] = s1
    def s2(S, lt, L):
        d = S.d; misaal(d, ap(lt, 0)); t0 = max(0.25, L.tw("100%") - 0.6); u = ss((lt - t0) / 1.1)
        x0, x1 = 120, 960; d.rounded_rectangle((x0, 960, x1, 1140), 18, outline=A(DIM, 1), width=3)
        d.rounded_rectangle((x0, 960, x0 + (x1 - x0) * 0.5, 1140), 18, fill=A(GOLD, 1))
        if u > 0: d.rounded_rectangle((x0 + (x1 - x0) * 0.5 - 18, 960, x0 + (x1 - x0) * (0.5 + 0.5 * u), 1140), 18, fill=A(GREEN, 1))
        d.rounded_rectangle((x0 + (x1 - x0) * 0.5 - 2, 960, x0 + (x1 - x0) * 0.5 + 2, 1140), 0, fill=A(BG, 1))
        txt(d, CX, 700, "WAPAS $1,000 KE LIYE", 46, GREY, 1, PB)
        txt(d, CX, 820, "$" + num(500 + 500 * u), 170, GREEN if u >= 1 else GOLD)
        txt(d, 330, 1200, "$500", 50, GOLD, 1); txt(d, 750, 1200, "+$500", 50, GREEN, u)
        pop(d, CX, 1370, f"+{int(round(100 * u))}% PROFIT", 110, GREEN, ap(lt, t0, 0.3))
    SC[2] = s2
    ROWS = [(10, 11.1, "11%"), (20, 25, "25%"), (30, 42.9, "≈43%"), (50, 100, "100%"), (90, 900, "900%")]
    def table(S, lt, L, rev):
        d = S.d; panel(d, (VX0 + 10, VY0 + 40, VX1 - 10, VY1 - 70))
        txt(d, 250, VY0 + 110, "LOSS", 40, RED, 1, PB); txt(d, 640, VY0 + 110, "WAPSI KE LIYE PROFIT", 40, GREEN, 1, PB, 560)
        for k, (lo_, need, lab) in enumerate(ROWS):
            y = VY0 + 230 + k * 175; t0 = rev[k]
            if t0 is None:
                txt(d, 170, y, f"-{lo_}%", 74, DIM, 1, anchor='lm'); txt(d, 440, y, "?", 74, DIM, 1); continue
            a = ap(lt, t0, 0.4); grow = ss((lt - t0) / 0.8)
            hl = (lo_ == 90) and a > 0
            if hl: d.rounded_rectangle((VX0 + 30, y - 75, VX1 - 30, y + 75), 22, fill=A(RED, 0.10 * a), outline=A(RED, 0.8 * a), width=4)
            txt(d, 170, y, f"-{lo_}%", 74, RED, max(a, 0.0), anchor='lm')
            arrow(d, 360, y, 420, y, GREY, a, 8, 22)
            wmax = 380; w_ = wmax * math.log10(1 + need) / math.log10(901) * grow
            if w_ > 4: d.rounded_rectangle((440, y - 30, 440 + w_, y + 30), 14, fill=A(GREEN, 0.85 * a))
            val = need * grow; lab_ = lab if grow >= 1 else (("≈" if lo_ == 30 else "") + f"{int(round(val))}%")
            txt(d, min(440 + w_ + 18, 975 - F(PX, 62).getlength(lab)), y, lab_, 62, WHITE, a, anchor='lm')
        txt(d, CX, VY1 - 30, "Hisaab: loss ÷ (100 − loss) × 100", 28, GREY, 1, PB)
    def s3(S, lt, L):
        table(S, lt, L, [L.tw("10%") - 0.1, L.tw("20% ke") - 0.1, L.tw("30%") - 0.1, 0.0, None])
    def s4(S, lt, L):
        table(S, lt, L, [-9, -9, -9, -9, L.tw("900%") - 0.5])
    SC[3] = s3; SC[4] = s4
    def s5(S, lt, L):
        d = S.d; txt(d, CX, VY0 + 70, "ESMA · Europe ka regulator · 2018", 40, GREY, ap(lt, 0), PB)
        t0 = L.tw("74") - 0.3; u = ss((lt - t0) / 1.2)
        s = f"{int(round(74 * u))}%" if u < 1 else "74–89%"
        txt(d, CX, VY0 + 200, s, 170, RED, ap(lt, t0 - 0.2))
        txt(d, CX, VY0 + 320, "retail CFD accounts loss mein", 48, WHITE, ap(lt, t0 + 0.5), PB)
        n_on = 89 * ss((lt - t0) / 1.6); x0, y0, c = 250, VY0 + 390, 58
        for k in range(100):
            r_, q = divmod(k, 10); x, y = x0 + q * c, y0 + r_ * c
            if k < n_on: col, aa = (RED, 1.0) if k < 74 else (RED, 0.45)
            else: col, aa = DIM, 0.35
            d.rounded_rectangle((x + 6, y + 6, x + c - 6, y + c - 6), 8, fill=A(col, aa))
        source(d, "Source: ESMA press release, 27 March 2018", ap(lt, 0.5), VY1 - 20)
    SC[5] = s5
    def x6(S, lt, L):
        d = S.d; a = ap(lt, L.tw("1 se 2%") - 0.3, 0.4)
        txt(d, CX, 1120, "EK TRADE PAR RISK", 40, GREY, a, PB)
        x0, x1, y = 120, 960, 1290; d.rounded_rectangle((x0, y - 26, x1, y + 26), 26, fill=A(EDGE, a))
        X = lambda p: x0 + (x1 - x0) * p / 10
        d.rounded_rectangle((X(1), y - 26, X(2), y + 26), 10, fill=A(GREEN, a))
        d.rounded_rectangle((X(5), y - 26, x1, y + 26), 26, fill=A(RED, 0.5 * a))
        for p in (0, 1, 2, 5, 10): txt(d, X(p), y + 70, f"{p}%", 36, GREY, a, PB)
        pop(d, X(1.5), y - 90, "1–2%", 76, GREEN, a)
    SC[6] = sc_sabaq([("1. Pehle ACCOUNT bachao", GREEN, 74, 830, "Sabaq"), ("2. Phir profit", WHITE, 74, 960, "phir profit")], x6)
    SC[7] = sc_quiz("20% LOSS ke baad", "kitna PROFIT chahiye?", "?? %", "Comment mein sirf number likho")
elif eid == 'FX002':
    def u0(S, lt, L):
        arrow(S.d, CX, 1095, CX, 1180, RED, 1, 14, 44)
    SC[0] = sc_hook([("1:100", GOLD, 260, 770), ("LEVERAGE", GREY, 50, 925), ("1% ULTI CHAAL", WHITE, 84, 1025), ("ACCOUNT = $0", RED, 130, 1295)], u0)
    def s1(S, lt, L):
        d = S.d; misaal(d, ap(lt, 0)); t0 = L.tw("1,000 dollar se") + 0.1; u = ss((lt - t0) / 1.4)
        side = 110 + (560 - 110) * u; cx_, cy_ = 600, 1080
        d.rectangle((cx_ - side / 2, cy_ - side / 2, cx_ + side / 2, cy_ + side / 2), fill=A(BLUE, 0.16), outline=A(BLUE, 0.9), width=5)
        d.rectangle((160, cy_ + 280 - 110, 270, cy_ + 280), fill=A(GOLD, 1))
        txt(d, 215, cy_ + 330, "$1,000", 44, GOLD, 1); txt(d, 215, cy_ + 380, "aap ke paise", 30, GREY, 1, PB)
        v = 1000 + 99000 * u; txt(d, cx_, cy_, "$" + num(v), 50 + 50 * u, WHITE, 1, maxw=side - 20 if side > 200 else 300)
        txt(d, CX, 680, "SAUDA (POSITION)", 46, GREY, ap(lt, 0), PB)
        pop(d, 880, 745, "×100", 100, GOLD, ap(lt, t0, 0.4))
        txt(d, cx_, cy_ + 90, "= 1 lakh dollar", 44, GOLD, ap(lt, t0 + 1.3), PB)
    SC[1] = s1
    def s2(S, lt, L):
        d = S.d; misaal(d, ap(lt, 0)); t0 = L.tw("1%") - 0.2; u = ss((lt - t0) / 1.6)
        panel(d, (VX0 + 10, VY0 + 80, VX1 - 10, VY0 + 470)); x0, x1, ytop, ybot = 110, 970, VY0 + 160, VY0 + 420
        pts = []
        for k in range(60):
            x = x0 + (x1 - x0) * k / 59; p = k / 59
            base_ = ytop + 30 + 6 * math.sin(k * 0.9)
            drop = 0 if p < 0.45 else (ybot - ytop - 60) * ss((p - 0.45) / 0.55)
            pts.append((x, base_ + drop))
        n = 27 + int(33 * u); d.line(pts[:max(2, n)], fill=A(RED if u > 0 else GOLD, 1), width=7, joint='curve')
        dashed(d, x0, ytop + 30, x1, GREY, 0.6, 3)
        txt(d, 900, ybot - 10, "-1%", 60, RED, ap(lt, t0 + 1.2))
        txt(d, CX, VY0 + 560, "1% × $100,000 = $1,000", 64, WHITE, ap(lt, L.tw("1 lakh") - 0.3), maxw=900)
        txt(d, CX, VY0 + 680, "ACCOUNT", 40, GREY, 1, PB)
        bar_h(d, 120, VY0 + 720, 960, VY0 + 860, 1 - u, GOLD)
        txt(d, CX, VY0 + 790, "$" + num(1000 * (1 - u)), 70, WHITE if u < 0.8 else RED)
        pop(d, CX, VY0 + 980, "POORA ACCOUNT", 90, RED, ap(lt, L.tw("Yani") - 0.1, 0.4))
    SC[2] = s2
    def s3(S, lt, L):
        d = S.d; misaal(d, ap(lt, 0)); u = ss((lt - 0.3) / (L.tw("band") + 0.2)); lvl = 0.25
        v = max(lvl, 1 - (1 - lvl) * u); x0, x1, y0, y1 = 380, 700, VY0 + 120, VY0 + 860
        d.rounded_rectangle((x0, y0, x1, y1), 20, outline=A(DIM, 1), width=4)
        col = GOLD if v > 0.5 else (RED if v <= lvl + 0.001 else (240, 150, 60))
        d.rounded_rectangle((x0 + 8, y1 - (y1 - y0 - 16) * v - 8, x1 - 8, y1 - 8), 14, fill=A(col, 1))
        ys = y1 - (y1 - y0) * lvl; dashed(d, 200, ys, 880, RED, 1, 5)
        txt(d, 880, ys - 36, "STOP OUT", 40, RED, 1, anchor='rm')
        txt(d, CX, y0 - 40, "ACCOUNT / MARGIN", 38, GREY, 1, PB)
        hit = v <= lvl + 0.001; a = ap(lt, (L.tw("band") + 0.5) if hit else 999, 0.3)
        if a > 0:
            d.rounded_rectangle((210, VY0 + 900, 870, VY0 + 1030), 24, outline=A(RED, a), width=7, fill=A(RED, 0.15 * a))
            pop(d, CX, VY0 + 965, "TRADE BAND", 84, RED, a)
    SC[3] = s3
    import random
    rnd = random.Random(11); gd = []; p = 100.0
    for k in range(14):
        o = p; mv = rnd.uniform(0.2, 0.6) * (1 if (p < 100 if rnd.random() < 0.7 else rnd.random() < 0.5) else -1)
        c = o + mv
        if k == 9: c = o - 1.1
        h_ = max(o, c) + rnd.uniform(0.05, 0.25); l_ = min(o, c) - rnd.uniform(0.05, 0.25); gd.append((o, h_, l_, c)); p = c
    def s4(S, lt, L):
        d = S.d; misaal(d, ap(lt, 0), s="MISAAL · asli chart nahi")
        txt(d, CX, VY0 + 130, "GOLD · roz ki candles", 48, GOLD, ap(lt, 0), PB)
        Y, cw = candles(d, 110, VY0 + 220, 970, VY0 + 860, gd, 1, upto=1 + 13 * ss(lt / (L.dur * 0.55)))
        a = ap(lt, L.dur * 0.55)
        if a > 0:
            o, h_, l_, c = gd[9]; xc = 110 + cw * 9.5
            d.rounded_rectangle((xc - cw * 0.7, Y(h_) - 14, xc + cw * 0.7, Y(l_) + 14), 12, outline=A(WHITE, a), width=4)
            d.line((xc, Y(l_) + 14, xc, VY0 + 900), fill=A(WHITE, a), width=3)
            pill(d, xc, VY0 + 900, "1%+ · ek din", WHITE, a, 34)
        txt(d, CX, VY0 + 1010, "1% ki chaal = aam baat", 60, WHITE, ap(lt, L.dur * 0.7), maxw=900)
    SC[4] = s4
    def s5(S, lt, L):
        d = S.d; txt(d, CX, VY0 + 90, "EUROPE (ESMA) · 2018 SE", 48, GREY, ap(lt, 0), PB)
        txt(d, CX, VY0 + 160, "aam (retail) traders ki had", 40, GREY, ap(lt, 0), PB)
        rows = [("Major pairs", "1:30", L.tw("major")), ("Gold", "1:20", L.tw("gold"))]
        for k, (n_, v, t0) in enumerate(rows):
            y = VY0 + 330 + k * 230; a = ap(lt, t0 - 0.2, 0.4)
            panel(d, (VX0 + 40, y - 90, VX1 - 40, y + 90), a=a, edge=GOLD)
            txt(d, VX0 + 90, y, n_, 62, WHITE, a, PB, anchor='lm'); pop(d, 800, y, v, 120, GOLD, a)
        a = ap(lt, L.tw("major") + 0.8)
        txt(d, CX, VY0 + 830, "1:100", 120, DIM, a); d.line((350, VY0 + 830, 730, VY0 + 830), fill=A(RED, a), width=12)
        source(d, "Source: ESMA product intervention, 2018 (CFDs)", ap(lt, 0.4))
    SC[5] = s5
    def x6(S, lt, L):
        d = S.d; a = ap(lt, L.tw("faida") - 0.2)
        pill(d, CX, 820, "LEVERAGE", GOLD, a, 52)
        arrow(d, 300, 1080, 300, 920, GREEN, a, 18, 50); txt(d, 300, 1140, "Faida ×", 60, GREEN, a)
        arrow(d, 780, 920, 780, 1080, RED, ap(lt, L.tw("nuqsaan") - 0.2), 18, 50); txt(d, 780, 1140, "Nuqsaan ×", 60, RED, ap(lt, L.tw("nuqsaan") - 0.2))
    SC[6] = sc_sabaq([("Asal sawal:", GREY, 50, 1300, "Asal"), ("Sauda kitna bara khola?", GOLD, 70, 1390, "sauda kitna")], x6)
    SC[7] = sc_quiz("1:50 par $1,000 se", "kitne ka sauda?", "$ ?")
elif eid == 'FX003':
    def u0(S, lt, L):
        d = S.d
        for k, (lot, val, col) in enumerate([("0.01 LOT", "-10¢", GOLD), ("1 LOT", "-$10", RED)]):
            x = 300 + k * 480; panel(d, (x - 210, 900, x + 210, 1240), edge=col)
            txt(d, x, 980, lot, 54, GREY); txt(d, x, 1120, val, 130, col)
        txt(d, CX, 1360, "Farq sirf LOT ka", 70, WHITE)
    SC[0] = sc_hook([("1 PIP", GOLD, 200, 760)], u0)
    def s1(S, lt, L):
        d = S.d; txt(d, CX, VY0 + 110, "EURUSD (misaal)", 46, GREY, ap(lt, 0), PB)
        t0 = L.tw("1.1001") - 0.6; done = lt >= t0
        s = "1.1001" if done else "1.1000"; f = F(PX, 190); x = CX - f.getlength(s) / 2; y = VY0 + 400
        for k, ch in enumerate(s):
            w_ = f.getlength(ch)
            if k == 5:
                a = ap(lt, L.tw("chauthe") - 0.2)
                d.rounded_rectangle((x - 6, y - 120, x + w_ + 6, y + 120), 18, fill=A(GOLD, 0.25 * a), outline=A(GOLD, a), width=6)
                if done: d.text((x + w_ / 2, y - 170), "+1", font=F(PX, 70), fill=TA(GREEN, ap(lt, t0)), anchor='mm')
            d.text((x + w_ / 2, y), ch, font=f, fill=GOLD if (k == 5 and done) else WHITE, anchor='mm'); x += w_
        a = ap(lt, L.tw("chauthe") + 0.2)
        txt(d, CX, VY0 + 600, "4th decimal ki 1 harkat", 56, WHITE, a, PB)
        pop(d, CX, VY0 + 740, "= 1 PIP", 120, GOLD, ap(lt, L.tw("chauthe") + 0.9, 0.4))
        txt(d, CX, VY0 + 900, "1 pip = 0.0001", 70, GREY, ap(lt, L.tw("chauthe") + 1.4))
    SC[1] = s1
    def s2(S, lt, L):
        d = S.d; a = ap(lt, 0); pill(d, CX, VY0 + 120, "1 STANDARD LOT", GOLD, a, 52)
        t0 = L.tw("1 lakh") - 0.4; u = ss((lt - t0) / 1.0)
        txt(d, CX, VY0 + 330, num(100000 * u) + " units", 110, WHITE, ap(lt, t0 - 0.2), maxw=940)
        txt(d, CX, VY0 + 440, "(1 lakh)", 50, GREY, ap(lt, t0 + 0.6), PB)
        a = ap(lt, L.tw("EURUSD") - 0.2); panel(d, (VX0 + 60, VY0 + 560, VX1 - 60, VY0 + 860), a=a, edge=GOLD)
        txt(d, CX, VY0 + 630, "EURUSD par", 46, GREY, a, PB); pop(d, CX, VY0 + 750, "1 pip = $10", 120, GOLD, ap(lt, L.tw("10 dollar") - 0.3, 0.4))
    SC[2] = s2
    LOTS = [("1.00", "Standard", "$10"), ("0.10", "Mini", "$1"), ("0.01", "Micro", "10¢")]
    def lot_table(S, lt, L, rev):
        d = S.d; panel(d, (VX0 + 10, VY0 + 50, VX1 - 10, VY0 + 860))
        for j, h in enumerate(["LOT", "NAAM", "1 PIP"]): txt(d, [200, 520, 840][j], VY0 + 120, h, 38, GREY, 1, PB)
        for k, (lot, n_, v) in enumerate(LOTS):
            y = VY0 + 280 + k * 210; a = ap(lt, rev[k], 0.4)
            if k: d.line((VX0 + 40, y - 105, VX1 - 40, y - 105), fill=A(EDGE, 1), width=2)
            txt(d, 200, y, lot, 80, WHITE, a); txt(d, 520, y, n_, 60, GREY, a, PB); pop(d, 840, y, v, 96, GOLD, a)
    def s3(S, lt, L): lot_table(S, lt, L, [0, L.tw("0.1 lot") - 0.2, L.tw("0.01 lot") - 0.2])
    SC[3] = s3
    def mini_chart(d, a, u, x0=110, x1=970, y0=VY0 + 90, y1=VY0 + 380, lab=True):
        pts = []
        for k in range(50):
            p = k / 49; x = x0 + (x1 - x0) * p; yv = y0 + 20 + 8 * math.sin(k * 1.1) + (0 if p < 0.3 else (y1 - y0 - 50) * ss((p - 0.3) / 0.7))
            pts.append((x, yv))
        n = 16 + int(34 * u); d.line(pts[:max(2, n)], fill=A(RED, a), width=7, joint='curve')
        if lab and u > 0.9: txt(d, 970, y1 + 45, "-30 pip", 56, RED, a, anchor='rm')
    def s4(S, lt, L):
        d = S.d; mini_chart(d, ap(lt, 0), ss(lt / 1.2))
        rows = [("Micro 0.01", 3, L.tw("micro")), ("Mini 0.10", 30, L.tw("mini")), ("Standard 1.00", 300, L.tw("standard"))]
        for k, (n_, v, t0) in enumerate(rows):
            y = VY0 + 560 + k * 150; a = ap(lt, t0 - 0.2, 0.4); u = ss((lt - t0 + 0.2) / 0.7)
            txt(d, 110, y, n_, 54, WHITE, a, PB, anchor='lm'); txt(d, 970, y, "-$" + num(v * u), 90, RED, a, anchor='rm')
        txt(d, CX, VY1 - 60, "30 pip × pip ki qeemat", 40, GREY, ap(lt, 1.0), PB)
    SC[4] = s4
    def s5(S, lt, L):
        d = S.d; mini_chart(d, 1, 1, lab=False); txt(d, CX, VY0 + 440, "Chart EK", 60, WHITE, ap(lt, 0))
        for k, (n_, v) in enumerate([("Micro", 3), ("Mini", 30), ("Standard", 300)]):
            y = VY0 + 580 + k * 130; a = ap(lt, 0.3 + k * 0.25); w_ = 470 * (v / 300) ** 0.5 * ss((lt - 0.3 - k * 0.25) / 0.6)
            txt(d, 300, y, n_, 46, GREY, a, PB, anchor='rm')
            if w_ > 3: d.rounded_rectangle((330, y - 40, 330 + w_, y + 40), 14, fill=A(RED, 0.85 * a))
            txt(d, 340 + max(w_, 0), y, f"-${v}", 52, WHITE, a, anchor='lm')
        pop(d, CX, VY1 - 90, "Nuqsaan aap ka LOT tay karta hai", 60, GOLD, ap(lt, L.tw("lot size") - 0.3, 0.4))
    SC[5] = s5
    def s6(S, lt, L):
        d = S.d
        cards = [("EURUSD · GBPUSD", "1 lot ≈ $10 / pip", GREEN, 0.0), ("GOLD · JPY pairs", "pip ki qeemat ALAG", RED, 0.5)]
        for k, (h, v, col, t0) in enumerate(cards):
            y = VY0 + 200 + k * 300; a = ap(lt, t0, 0.4); panel(d, (VX0 + 30, y - 120, VX1 - 30, y + 120), a=a, edge=col)
            txt(d, CX, y - 50, h, 50, GREY, a, PB); txt(d, CX, y + 40, v, 80, col, a, maxw=880)
        a = ap(lt, L.tw("Trade se") - 0.2, 0.4)
        d.rounded_rectangle((VX0 + 30, VY0 + 760, VX1 - 30, VY0 + 920), 30, fill=A(GOLD, a))
        txt(d, CX, VY0 + 840, "Trade se PEHLE hisaab", 72, BG, a, maxw=880)
    SC[6] = s6
    SC[7] = sc_quiz("0.05 lot par 20 pip", "kitne dollar?", "$ ?")
elif eid == 'FX004':
    def u0(S, lt, L):
        d = S.d; txt(d, 280, 900, "$1,000", 130, WHITE); arrow(d, 520, 900, 650, 900, GOLD, 1, 14, 44); txt(d, 840, 900, "$10", 170, GOLD)
        txt(d, 280, 1010, "ACCOUNT", 40, GREY, 1, PB); txt(d, 840, 1030, "EK TRADE KA RISK", 40, GREY, 1, PB)
        pill(d, CX, 1250, "1% KA USOOL", GOLD, 1, 70)
    SC[0] = sc_hook([], u0)
    def s1(S, lt, L):
        d = S.d
        for k, (n_, s, t0) in enumerate([("1", "Ghalat hue to kitna jaayega?", 0.0), ("2", "Phir LOT nikalo", L.tw("Phir lot") - 0.2)]):
            y = VY0 + 200 + k * 330; a = ap(lt, t0, 0.4); panel(d, (VX0 + 30, y - 110, VX1 - 30, y + 110), a=a, edge=GOLD)
            d.ellipse((VX0 + 70, y - 55, VX0 + 180, y + 55), fill=A(GOLD, a)); txt(d, VX0 + 125, y, n_, 70, BG, a)
            txt(d, VX0 + 220, y, s, 54, WHITE, a, PB, maxw=700, anchor='lm')
            if k == 0: arrow(d, CX, y + 125, CX, y + 210, GOLD, ap(lt, t0 + 0.6), 12, 36)
        a = ap(lt, L.tw("Ulta") - 0.2, 0.3)
        pop(d, CX, VY0 + 860, "ULTA NAHI", 110, RED, a); cross(d, CX, VY0 + 860, 0, RED, 0)
    SC[1] = s1
    def s2(S, lt, L):
        d = S.d; pill(d, CX, VY0 + 90, "FORMULA", GOLD, ap(lt, 0), 44)
        parts = [("RISK ($)", WHITE, VY0 + 250, L.tw("risk dollar") - 0.2), ("÷", GOLD, VY0 + 350, L.tw("taqseem") - 0.2),
                 ("STOP LOSS (pips)", RED, VY0 + 450, L.tw("stop loss") - 0.2), ("= $ fi pip", GREEN, VY0 + 570, L.tw("stop loss") + 0.3),
                 ("$ fi pip ÷ 1 pip ki qeemat", WHITE, VY0 + 740, L.tw("phir 1") - 0.2), ("= LOT", GOLD, VY0 + 870, min(L.tw("se lot") - 0.1, L.tw("phir 1") + 0.7))]
        for s, col, y, t0 in parts: pop(d, CX, y, s, 88 if len(s) < 14 else 64, col, ap(lt, t0, 0.35), maxw=920)
    SC[2] = s2
    def calc(S, lt, L, rows, result, sub, ttag="MISAAL · EURUSD"):
        d = S.d; misaal(d, ap(lt, 0), s=ttag); panel(d, (VX0 + 10, VY0 + 80, VX1 - 10, VY1 - 40))
        for k, (s, col, t0) in enumerate(rows):
            y = VY0 + 200 + k * 125; a = ap(lt, t0, 0.35); dx = (1 - eo(a)) * 40
            txt(d, CX + dx, y, s, 66, col, a, maxw=880)
        s, col, t0 = result; pop(d, CX, VY0 + 200 + len(rows) * 125 + 90, s, 150, col, ap(lt, t0, 0.4), maxw=880)
        if sub: txt(d, CX, VY1 - 110, sub[0], 40, GREY, ap(lt, sub[1]), PB, 900)
    def s3(S, lt, L):
        calc(S, lt, L, [("$10 ÷ 20 pip", WHITE, L.tw("10 dollar") - 0.2), ("= $0.50 fi pip", GREEN, L.tw("50 cent") - 0.2),
                        ("0.01 lot = $0.10 fi pip", GREY, L.tw("EURUSD") - 0.3), ("$0.50 ÷ $0.10 = 5 × 0.01", WHITE, L.tw("EURUSD") + 0.1)],
             ("0.05 LOT", GOLD, min(L.tw("0.05") - 0.2, L.tw("EURUSD") + 0.8)), ("Entry aur stop loss chart se: koi signal nahi, sirf hisaab", 0.5))
    SC[3] = s3
    def s4(S, lt, L):
        d = S.d
        calc(S, lt, L, [("$10 ÷ 40 pip", WHITE, 0.0), ("= $0.25 fi pip", GREEN, 0.4), ("= 0.025 lot", WHITE, L.tw("0.025") - 0.3)],
             ("0.02 LOT", GOLD, L.tw("neeche round") - 0.2), None)
        a = ap(lt, L.tw("neeche round") - 0.2); pill(d, CX, VY1 - 120, "HAMESHA NEECHE ROUND", RED, a, 42)
        arrow(d, 985, VY0 + 420, 985, VY0 + 560, RED, a, 12, 36)
    SC[4] = s4
    def s5(S, lt, L):
        d = S.d; misaal(d, ap(lt, 0), s="MISAAL · har dafa baqi ka 1%")
        t0 = 0.2; span = max(1.5, L.tw("phir bhi") - 0.2); k_on = cl((lt - t0) / span) * 10
        for k in range(10):
            x = 125 + k * 88; a = cl(k_on - k)
            if a <= 0: continue
            hgt = 90 + 25 * math.sin(k * 1.7); y0 = VY0 + 170 + k * 26
            d.line((x, y0 - 20, x, y0 + hgt + 20), fill=A(RED, a), width=4); d.rectangle((x - 26, y0, x + 26, y0 + hgt), fill=A(RED, a))
        txt(d, CX, VY0 + 560, f"{int(k_on)} / 10 trade ghalat", 56, WHITE, ap(lt, t0), PB)
        v = 1000 * 0.99 ** k_on; txt(d, CX, VY0 + 680, "$" + num(v), 140, GOLD)
        bar_h(d, 120, VY0 + 780, 960, VY0 + 860, v / 1000, GREEN)
        pop(d, CX, VY0 + 990, "≈ 90% BACHA", 120, GREEN, ap(lt, L.tw("90%") - 0.3, 0.4))
    SC[5] = s5
    def x6(S, lt, L):
        d = S.d; a = ap(lt, L.tw("Jazbaat") - 0.2)
        txt(d, CX, 1330, "JAZBAAT", 90, GREY, a); cross(d, CX, 1330, 110 * eo(a), RED, a, 16)
    def row6(S, lt, L):
        d = S.d
        for k, (l_, r_, at) in enumerate([("STOP LOSS", "CHART", "stop loss"), ("LOT SIZE", "HISAAB", "lot size")]):
            y = 830 + k * 190; a = ap(lt, L.tw(at) - 0.2, 0.4)
            panel(d, (VX0 + 30, y - 75, VX1 - 30, y + 75), a=a, edge=GOLD)
            txt(d, 290, y, l_, 62, WHITE, a); arrow(d, 640, y, 520, y, GOLD, a, 10, 30); txt(d, 800, y, r_, 62, GOLD, a)
        x6(S, lt, L)
    SC[6] = sc_sabaq([], row6)
    SC[7] = sc_quiz("$2,000 · 1% risk", "25 pip stop loss", "LOT = ?")
elif eid == 'FX005':
    def clock(d, x, y, r, hh, mm, a=1.0):
        d.ellipse((x - r, y - r, x + r, y + r), fill=A(PANEL, a), outline=A(GOLD, a), width=8)
        for k in range(12):
            an = k / 12 * 2 * math.pi; d.line((x + math.sin(an) * r * 0.82, y - math.cos(an) * r * 0.82, x + math.sin(an) * r * 0.93, y - math.cos(an) * r * 0.93), fill=A(GREY, a), width=6)
        am = mm / 60 * 2 * math.pi; ah = (hh % 12 + mm / 60) / 12 * 2 * math.pi
        d.line((x, y, x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5), fill=A(WHITE, a), width=14)
        d.line((x, y, x + math.sin(am) * r * 0.78, y - math.cos(am) * r * 0.78), fill=A(GOLD, a), width=9)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=A(GOLD, a))
    def u0(S, lt, L):
        d = S.d; clock(d, CX, 880, 230, 6, 30)
        txt(d, CX, 1250, "6:30 PM", 170, GOLD); txt(d, CX, 1370, "PAKISTAN TIME · NFP", 52, WHITE, 1, PB)
        txt(d, CX, 1450, "aksar mahine ka pehla Friday", 40, GREY, 1, PB)
    SC[0] = sc_hook([], u0)
    def s1(S, lt, L):
        d = S.d; pop(d, CX, VY0 + 300, "NFP", 280, GOLD, ap(lt, 0, 0.45))
        txt(d, CX, VY0 + 500, "Non-Farm Payrolls", 70, WHITE, ap(lt, 0.4))
        a = ap(lt, L.tw("America") - 0.2); panel(d, (VX0 + 40, VY0 + 610, VX1 - 40, VY0 + 860), a=a, edge=GOLD)
        txt(d, CX, VY0 + 690, "America ki naukriyon ki", 54, WHITE, a, PB); txt(d, CX, VY0 + 775, "SARKARI REPORT (BLS)", 60, GOLD, a)
    SC[1] = s1
    def cal(S, lt, L, marks, a=1.0):
        d = S.d; x0, y0, cw, ch = 95, VY0 + 170, 127, 100
        panel(d, (x0 - 30, VY0 + 50, x0 + cw * 7 + 30, y0 + ch * 6 + 10), a=a)
        txt(d, CX, VY0 + 105, "JANUARY 2027", 50, GOLD, a)
        for j, n_ in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]): txt(d, x0 + cw * (j + 0.5), y0 + 20, n_, 30, GREY, a, PB)
        for day in range(1, 32):
            k = day + 3; r_, c = divmod(k, 7); x, y = x0 + cw * (c + 0.5), y0 + 80 + r_ * ch
            m = marks.get(day)
            if m:
                code, col, t0 = m; aa = ap(lt, t0, 0.4) * a
                d.rounded_rectangle((x - cw / 2 + 6, y - ch / 2 + 4, x + cw / 2 - 6, y + ch / 2 - 4), 16, fill=A(col, 0.9 * aa))
                txt(d, x, y - 14, str(day), 40, BG if aa > 0.5 else WHITE, a); txt(d, x, y + 26, code, 24, BG, aa)
            else: txt(d, x, y, str(day), 38, WHITE if c < 5 else GREY, a, PB)
    def s2(S, lt, L):
        d = S.d; cal(S, lt, L, {8: ("NFP", GOLD, L.tw("8 tareekh") - 0.3)})
        a = ap(lt, L.tw("8 tareekh") + 0.3); txt(d, CX, VY0 + 860, "Friday 8 Jan · 6:30 PM (PKT)", 54, GOLD, a, maxw=920)
        a = ap(lt, L.tw("March") - 0.2); panel(d, (VX0 + 40, VY0 + 905, VX1 - 40, VY0 + 1060), a=a, edge=GREY)
        txt(d, CX, VY0 + 950, "March se November (US daylight time)", 38, GREY, a, PB)
        txt(d, CX, VY0 + 1012, "yahi report 5:30 PM", 52, WHITE, a, maxw=880)
    SC[2] = s2
    import random
    rnd = random.Random(3); cd = []; p = 100.0
    for k in range(16):
        o = p
        if k == 11: c = o + 3.6; h_ = c + 0.5; l_ = o - 1.4
        elif k == 12: c = o - 1.2; h_ = o + 0.8; l_ = c - 0.7
        else:
            c = o + rnd.uniform(-0.35, 0.35); h_ = max(o, c) + rnd.uniform(0.05, 0.2); l_ = min(o, c) - rnd.uniform(0.05, 0.2)
        cd.append((o, h_, l_, c)); p = c
    def s3(S, lt, L):
        d = S.d; misaal(d, ap(lt, 0), s="MISAAL · asli chart nahi")
        txt(d, CX, VY0 + 130, "Gold · dollar pairs · 1 minute", 44, GREY, ap(lt, 0), PB)
        t0 = L.tw("Report aate") + 0.4; up = 11 + 2 * ss((lt - t0 - 0.6) / 0.8) if lt > t0 else 1 + 10 * ss(lt / t0)
        Y, cw = candles(d, 110, VY0 + 240, 970, VY0 + 900, cd, 1, upto=up)
        xn = 110 + cw * 11; a = ap(lt, t0 - 0.3)
        for yy in range(int(VY0 + 220), int(VY0 + 920), 30): d.line((xn, yy, xn, yy + 15), fill=A(GOLD, a), width=4)
        pill(d, xn, VY0 + 960, "6:30 PM · NEWS", GOLD, a, 34)
        pop(d, CX, VY0 + 1040, "chand second mein zor ki chaal", 54, WHITE, ap(lt, t0 + 0.8, 0.4))
    SC[3] = s3
    def s4(S, lt, L):
        d = S.d; misaal(d, ap(lt, 0)); x0, x1, ym = 110, 970, VY0 + 400; tn = 0.45
        u = ss((lt - 0.2) / max(1.0, L.tw("Spread") + 1.2)); sp = []
        for side in (-1, 1):
            pts = []
            for k in range(60):
                p = k / 59
                if p > u: break
                w_ = 10 + (110 * ss((p - tn) / 0.15) * (1 - 0.6 * ss((p - 0.75) / 0.25)) if p > tn else 0)
                pts.append((x0 + (x1 - x0) * p, ym + side * w_ + 10 * math.sin(k * 0.7)))
            if len(pts) > 1: d.line(pts, fill=A(BLUE if side < 0 else GOLD, 1), width=6)
        txt(d, x0, ym - 160, "Ask", 38, BLUE, 1, PB, anchor='lm'); txt(d, x0, ym + 170, "Bid", 38, GOLD, 1, PB, anchor='lm')
        a = ap(lt, L.tw("khul"), 0.4); pop(d, 720, ym - 200, "SPREAD KHULA", 54, WHITE, a)
        a = ap(lt, L.tw("stop loss") - 0.2); ys = VY0 + 760
        dashed(d, 160, ys, 920, GREEN, a, 5); txt(d, 160, ys - 40, "Socha: stop loss yahan", 40, GREEN, a, PB, anchor='lm')
        a2 = ap(lt, L.tw("door lagta") - 0.1); yf = VY0 + 900
        d.line((160, yf, 920, yf), fill=A(RED, a2), width=5); txt(d, 160, yf + 40, "Laga: yahan", 40, RED, a2, PB, anchor='lm')
        arrow(d, 760, ys + 10, 760, yf - 8, WHITE, a2, 8, 26)
        pop(d, CX, VY0 + 1030, "SLIPPAGE", 96, RED, ap(lt, L.tw("slippage") - 0.2, 0.4))
    SC[4] = s4
    def s5(S, lt, L):
        d = S.d; cal(S, lt, L, {8: ("NFP", GOLD, -9), 13: ("CPI", RED, L.tw("13") - 0.3)})
        a = ap(lt, 0.1); txt(d, CX, VY0 + 860, "CPI = mehngai (inflation) ki report", 50, WHITE, a, PB, 920)
        a = ap(lt, L.tw("13") + 0.2); txt(d, CX, VY0 + 960, "Wednesday 13 Jan · 6:30 PM", 58, RED, a, maxw=920)
        source(d, "Dates: BLS schedule (our calendar, Jan 2027)", ap(lt, 0.4), VY1 - 30)
    SC[5] = s5
    def x6(S, lt, L):
        d = S.d; a = ap(lt, L.tw("bari news") - 0.4); y = 1040
        d.rounded_rectangle((110, y - 70, 420, y + 70), 20, fill=A(GREY, 0.18 * a), outline=A(GREY, a), width=3)
        d.rounded_rectangle((660, y - 70, 970, y + 70), 20, fill=A(GREY, 0.18 * a), outline=A(GREY, a), width=3)
        txt(d, 265, y, "RUKO", 60, WHITE, a); txt(d, 815, y, "RUKO", 60, WHITE, a)
        d.rounded_rectangle((440, y - 95, 640, y + 95), 24, fill=A(RED, a)); txt(d, 540, y, "NEWS", 52, WHITE, a)
        txt(d, 265, y + 120, "kuch minute pehle", 34, GREY, a, PB); txt(d, 815, y + 120, "kuch minute baad", 34, GREY, a, PB)
    SC[6] = sc_sabaq([("Bohat se tajurbakaar traders", WHITE, 56, 800, 0.1)], x6)
    SC[7] = sc_quiz("News ke waqt", "trade karte ho?", "", "Comment mein HAAN ya NA likho", buttons=[("HAAN", GREEN), ("NA", RED)])
SC[8] = sc_end
assert all(i in SC for i in range(len(LINES))), 'missing scene'

# ---------------- render ----------------
class Ctx: pass
BASE = np.array(base)
def scene_frame(i, lt, tt):
    img = Image.fromarray(BASE.copy()); S = Ctx(); S.img = img; S.d = ImageDraw.Draw(img, 'RGBA'); S.t = tt
    SC[i](S, lt, LINES[i]); return img
def frame(tt):
    ci = 0
    for i, (a_, b_) in enumerate(tl):
        if tt >= a_ - 0.12: ci = i
    lt = tt - tl[ci][0]
    img = scene_frame(ci, lt, tt)
    XF = 0.22
    if ci > 0 and -0.12 <= lt < XF - 0.12:  # short cross-fade from the previous scene (visual area only)
        prev = scene_frame(ci - 1, tl[ci][0] - 0.12 - tl[ci - 1][0], tt)
        k = eo((lt + 0.12) / XF); arr = np.array(img); pa = np.array(prev)
        arr[VY0 - 10:VY1 + 10] = (pa[VY0 - 10:VY1 + 10] * (1 - k) + arr[VY0 - 10:VY1 + 10] * k).astype(np.uint8); img = Image.fromarray(arr)
    d = ImageDraw.Draw(img, 'RGBA'); caption(d, ci, lt)
    return img

if STILLS is not None:
    STILLS = [0.0] + [a + 0.85 * (b - a) for a, b in tl] if STILLS == 'auto' else [float(x) for x in STILLS.split(',')]
    os.makedirs(f'{D}/stills', exist_ok=True)
    for tt in STILLS: frame(tt).save(f'{D}/stills/{tt:05.1f}.png')
    print('stills', [round(x, 2) for x in STILLS], 'TOT', round(TOT, 2), 'lines', [(round(a, 1), round(b, 1)) for a, b in tl])
    sys.exit()

p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-threads', '2', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', f'{D}/v.mp4'], stdin=subprocess.PIPE)
for n in range(int(TOT * FPS)): p.stdin.write(frame(n / FPS).tobytes())
p.stdin.close(); p.wait()
mus = f'{REPO}/auto/assets/music/trader_beat.mp3'
out = f'{REPO}/trader/videos/forex-{eid}-{EP["slug"]}.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{D}/v.mp4', '-i', f'{D}/voice.wav', '-stream_loop', '-1', '-i', mus, '-filter_complex',
                f'[2:a]volume=0.10,afade=t=out:st={TOT - 2}:d=2[m];[1:a]volume=1.0[v];[v][m]amix=inputs=2:duration=first:dropout_transition=0,volume=2[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', out], check=True)
print('OK', out, round(TOT, 1))
