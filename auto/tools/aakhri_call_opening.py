"""Aakhri Call drama opening (user 2027-01-01). Episode card from env AC_EP / AC_EPTITLE.
Video: python3 tools/aakhri_call_opening.py | ffmpeg -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i assets/music/aakhri_call_theme.mp3 ...
(18 s, theme music under it, 1080x1920, 30 fps) -> raw RGB frames on stdout."""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
D = 32.0
N = int(round(D * FPS))
FD = "/usr/share/fonts/truetype/noto/"
IMG = "/home/user/mushtari-videos/auto/film/aakhri-call/"
def F(name, size): return ImageFont.truetype(FD + name, size, layout_engine=ImageFont.Layout.RAQM)
BLACK = "NotoSans-CondensedBlack.ttf"; XB = "NotoSans-CondensedExtraBold.ttf"; SB = "NotoSans-SemiBold.ttf"
BODY = "NotoSans-SemiCondensedSemiBold.ttf"; NAS = "NotoNastaliqUrdu-Bold.ttf"; NASR = "NotoNastaliqUrdu-Regular.ttf"
WHITE = (246, 244, 238); GOLD = (226, 178, 84); RED = (222, 32, 38)

# ------------------------------------------------------------- sprites
class Sprite:
    def __init__(self, rgba, cx, y, t0, t1, fin=0.35, fout=0.3, rise=16, glow=None, sweep=None):
        a = np.asarray(rgba).astype(np.float32) / 255.0
        self.rgb, self.a = a[..., :3], a[..., 3:4]
        self.h, self.w = self.a.shape[:2]
        self.x = int(round(cx - self.w / 2)); self.y = int(y) - (50 if self.h > 100 else 0)
        self.t0, self.t1, self.fin, self.fout, self.rise, self.sweep = t0, t1, fin, fout, rise, sweep
        self.glow = None
        if glow:
            col, rad, strength = glow
            g = Image.fromarray((self.a[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(rad))
            ga = np.asarray(g).astype(np.float32)[..., None] / 255.0 * strength
            self.glow = (np.array(col, np.float32) / 255.0, ga)

def text_img(text, font, fill, track=0, stroke=0, rtl=False):
    d0 = ImageDraw.Draw(Image.new("L", (10, 10)))
    kw = dict(direction="rtl", language="ur") if rtl else {}
    if track:
        ws = [d0.textlength(c, font=font) for c in text]; tw = int(sum(ws) + track * (len(text) - 1))
    else:
        tw = int(d0.textlength(text, font=font, **kw))
    asc, desc = font.getmetrics(); pad = 90 + stroke
    im = Image.new("RGBA", (tw + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if track:
        x = pad
        for c, w in zip(text, ws):
            d.text((x, pad), c, font=font, fill=fill + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255)); x += w + track
    else:
        d.text((pad, pad), text, font=font, fill=fill + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255), **kw)
    bb = im.getbbox()
    return im.crop((bb[0] - 80, bb[1] - 80, bb[2] + 80, bb[3] + 80)) if bb else im

def padimg(im, p=70):
    o = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); o.alpha_composite(im, (p, p)); return o

def multi(parts, gap=0):
    """parts: list of (img) side by side, bottom-aligned on baseline-ish (same font size)."""
    w = sum(p.width for p in parts) + gap * (len(parts) - 1); h = max(p.height for p in parts)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); x = 0
    for p in parts: im.alpha_composite(p, (x, h - p.height)); x += p.width + gap
    return im

def wrap(text, font, maxw, rtl=False):
    d0 = ImageDraw.Draw(Image.new("L", (10, 10))); kw = dict(direction="rtl", language="ur") if rtl else {}
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d0.textlength(t, font=font, **kw) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def line_img(w, h, col, alpha=255):
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); ImageDraw.Draw(im).rectangle((20, 20, 20 + w, 20 + h), fill=col + (alpha,))
    return im

S = []  # sprites
# --- A: Mushtari Production presents (0 - 2.2)
A0, A1 = 0.0, 2.0
S.append(Sprite(text_img("MUSHTARI", F(BLACK, 168), WHITE, track=10), W / 2, 700, 0.15, A1, fin=0.5, glow=((255, 190, 110), 18, 0.35), sweep=(0.6, 1.6)))
S.append(Sprite(text_img("PRODUCTION", F(XB, 104), WHITE, track=14), W / 2, 890, 0.3, A1, fin=0.5, glow=((255, 190, 110), 14, 0.3), sweep=(0.8, 1.8)))
S.append(Sprite(line_img(420, 3, GOLD), W / 2, 1060, 0.6, A1, fin=0.5, rise=0))
S.append(Sprite(text_img("P R E S E N T S", F(SB, 38), GOLD, track=6), W / 2, 1100, 0.8, A1, fin=0.5))

# --- B: disclaimer (2.2 - 5.2)
B0, B1 = 2.0, 5.0
S.append(Sprite(text_img("DISCLAIMER", F(SB, 40), GOLD, track=14), W / 2, 600, B0 + 0.05, B1))
S.append(Sprite(line_img(300, 3, GOLD), W / 2, 690, B0 + 0.1, B1, rise=0))
rom = "Ye kahani farzi hai. Is ka kisi asal shakhs ya waqia se koi talluq nahi."
fb = F(BODY, 56); y = 740
for ln in wrap(rom, fb, 920):
    S.append(Sprite(text_img(ln, fb, WHITE), W / 2, y, B0 + 0.12, B1)); y += 80
urd = "یہ کہانی فرضی ہے۔ اس کا کسی اصل شخص یا واقعے سے کوئی تعلق نہیں۔"
fu = F(NASR, 46); y += 40
for ln in wrap(urd, fu, 860, rtl=True):
    S.append(Sprite(text_img(ln, fu, (225, 222, 214), rtl=True), W / 2, y, B0 + 0.3, B1)); y += 108
y += 30
S.append(Sprite(text_img("Visuals aur awaazein AI ki madad se", F(SB, 34), (170, 170, 166)), W / 2, y, B0 + 0.5, B1))
print("disclaimer ends at y", y, file=sys.stderr)

# --- C / D: credits (two elegant cards)
def credit_pair(rows, t0, t1, y0=560):
    y = y0
    for i, (label, name, small) in enumerate(rows):
        S.append(Sprite(text_img(label, F(SB, 40), GOLD, track=10), W / 2, y, t0 + 0.05 + 0.2 * i, t1)); y += 80
        sz = 96
        while sz > 50 and text_img(name, F(BLACK, sz), WHITE, track=6).width - 160 > 900: sz -= 4
        S.append(Sprite(text_img(name, F(BLACK, sz), WHITE, track=6), W / 2, y, t0 + 0.12 + 0.2 * i, t1, glow=((255, 200, 140), 14, 0.18))); y += 130
        if small:
            S.append(Sprite(text_img(small, F(SB, 36), (200, 200, 196), track=4), W / 2, y - 10, t0 + 0.2 + 0.2 * i, t1)); y += 60
        if i == 0:
            S.append(Sprite(line_img(240, 2, GOLD, 180), W / 2, y + 10, t0 + 0.2, t1, rise=0)); y += 80
credit_pair([("STORY, SCREENPLAY & DIALOGUES", "AFROZ MERCHANT", None), ("CREATED & DIRECTED BY", "AFROZ MERCHANT", None)], 5.0, 7.0, 620)
credit_pair([("MUSIC", "MUSHTARI PRODUCTION", "(Original Score)"), ("PRODUCED BY", "MUSHTARI PRODUCTION", None)], 7.0, 9.0, 590)

# --- E: title (9.0 - 12.6), lands on the theme's big hit at 9.0 s
E0, E1 = 9.0, 11.8
S.append(Sprite(text_img("AAKHRI", F(BLACK, 200), WHITE, track=8), W / 2, 600, E0, E1, fin=0.2, rise=30, glow=((255, 255, 255), 14, 0.12)))
S.append(Sprite(text_img("CALL", F(BLACK, 230), RED, track=12), W / 2, 810, E0 + 0.08, E1, fin=0.2, rise=30, glow=((255, 40, 40), 26, 0.9)))
S.append(Sprite(text_img("آخری کال", F(NAS, 92), WHITE, rtl=True), W / 2, 1060, E0 + 0.3, E1))

# --- F: info (12.6 - 15.2)
F_0, F_1 = 11.8, 14.0
S.append(Sprite(text_img("10", F(BLACK, 230), RED, track=6), W / 2, 560, F_0 + 0.05, F_1, fin=0.25, rise=24, glow=((255, 40, 40), 24, 0.8)))
S.append(Sprite(text_img("EPISODES", F(XB, 96), WHITE, track=18), W / 2, 800, F_0 + 0.15, F_1))
S.append(Sprite(line_img(360, 3, GOLD), W / 2, 960, F_0 + 0.3, F_1, rise=0))
S.append(Sprite(text_img("Har Mangal aur Juma", F(BODY, 64), WHITE), W / 2, 1000, F_0 + 0.4, F_1))
S.append(Sprite(text_img("RAAT 10 BAJE", F(XB, 72), GOLD, track=10), W / 2, 1100, F_0 + 0.55, F_1))

# --- W: welcome, no spoilers (user 2027-01-01), voiced by the narrator from 14.2 s (cache/AC01v2d/open/welcome2.wav)
W0, W1 = 14.0, 29.5
fw = F(BODY, 60)
def card(rows, t_end):
    y = 700 - 40 * len(rows)
    for ln, t0, col, big in rows:
        f = F(XB, 86) if big else fw
        S.append(Sprite(text_img(ln, f, col), W / 2, y, t0, t_end)); y += (120 if big else 84) + (36 if ln.endswith((".", "...")) else 0)
card([("Is kahani ka maqsad sirf", 14.2, WHITE, 0), ("entertainment hai.", 14.35, WHITE, 0),
      ("Bahut saara suspense hai...", 16.5, WHITE, 0), ("aap ko mazaa aayega.", 18.0, WHITE, 0)], 19.45)
card([("Aisi suspense bhari kahaniyon ke liye", 19.6, WHITE, 0), ("AFROZ MERCHANT", 21.3, GOLD, 1), ("ke saath jude rahiye.", 21.9, WHITE, 0),
      ("FOLLOW karein", 23.7, RED, 0), ("YouTube par SUBSCRIBE karein.", 24.9, RED, 0), ("Chaliye, pehla episode", 26.8, GOLD, 0), ("shuru karte hain.", 26.95, GOLD, 0)], W1)

# --- G: Episode 1 (15.2 - 18.0)
F0, F1 = 29.6, 32.0
S.append(Sprite(text_img("EPISODE " + os.environ.get("AC_EP", "1"), F(BLACK, 170), WHITE, track=10), W / 2, 900, F0 + 0.05, F1, fin=0.25, rise=24, glow=((255, 255, 255), 14, 0.12)))
S.append(Sprite(line_img(300, 3, GOLD), W / 2, 1130, F0 + 0.3, F1, rise=0))
S.append(Sprite(text_img(os.environ.get("AC_EPTITLE", "RAAT 2:13"), F(XB, 70), RED, track=14), W / 2, 1175, F0 + 0.45, F1, fin=0.25, glow=((255, 40, 40), 18, 0.6)))

# ------------------------------------------------------------- backgrounds
rng = np.random.default_rng(7)
def smoke_field(w, h, seed):
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32)
    for s, amp in ((9, 1.0), (18, 0.5), (36, 0.25)):
        n = Image.fromarray((r.random((int(h / w * s) + 2, s + 2)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += amp * np.asarray(n, np.float32) / 255.0
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    return np.clip((acc - 0.45) * 2.2, 0, 1) ** 1.6
SM = smoke_field(700, 1400, 3)  # half-res, panned
SMOKE_COL = np.array([38, 62, 92], np.float32) / 255.0

class Ember:
    def __init__(self):
        self.x = rng.uniform(0, W); self.y = rng.uniform(0, H); self.vx = rng.uniform(-12, 12); self.vy = rng.uniform(-70, -20)
        self.r = rng.uniform(1.2, 3.6); self.ph = rng.uniform(0, 6.28); self.fr = rng.uniform(1.5, 5)
EMB = [Ember() for _ in range(85)]
def embers(t):
    im = Image.new("L", (W // 2, H // 2), 0); d = ImageDraw.Draw(im)
    for e in EMB:
        x = (e.x + e.vx * t + 30 * math.sin(t * 0.7 + e.ph)) % W / 2; y = (e.y + e.vy * t) % H / 2
        b = 0.55 + 0.45 * math.sin(t * e.fr + e.ph); r = e.r / 2 + 0.6
        d.ellipse((x - r, y - r, x + r, y + r), fill=int(255 * b))
    core = np.asarray(im, np.float32) / 255.0
    glow = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255.0
    m = np.clip(core * 0.9 + glow * 2.2, 0, 1)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    return m[..., None] * (np.array([255, 150, 55], np.float32) / 255.0)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.0 - 0.75 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2), 0.15, 1.0)[..., None]
KEY = "/home/user/mushtari-videos/auto/clips/AC01v2/"
def load(p):
    return Image.open(KEY + p).convert("RGB").resize((W, H), Image.LANCZOS)
MONT = [load(p) for p in ("S34.jpg", "S26.jpg", "S23.jpg", "S33.jpg")]
CLOCK = Image.open(KEY + "S20lock.jpg").convert("RGB").resize((W, H), Image.LANCZOS)  # the drawn 2:13 lock screen (the old clock read 3:10)
def zoomed(im, z, dx=0, dy=0):
    w, h = W / z, H / z; x0 = (W - w) / 2 + dx; y0 = (H - h) / 2 + dy
    return np.asarray(im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)), np.float32) / 255.0
def grade(a, k):
    lum = a.mean(axis=2, keepdims=True); a = lum + (a - lum) * 0.65  # desaturate a bit
    return a * k * np.array([0.92, 0.98, 1.08], np.float32)  # cool tint

TEXT_DARK = np.clip(1 - 0.55 * np.exp(-(((yy - 960) / 520) ** 2)), 0, 1)[..., None]  # darker band behind text on photos

def background(t):
    sm_y = int((t * 22) % 500); sm_x = int(80 + 40 * math.sin(t * 0.3))
    sm = SM[sm_y:sm_y + 960, sm_x:sm_x + 540]
    sm = np.asarray(Image.fromarray((sm * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)[..., None] / 255.0
    base = np.full((H, W, 3), 0.012, np.float32) + sm * SMOKE_COL * 0.55
    if E0 <= t < E1:
        k = min(3, int((t - E0) / 0.9)); lt = t - E0 - k * 0.9
        ph = grade(zoomed(MONT[k], 1.0 + 0.07 * lt / 0.9 + 0.02 * k), 0.50) * TEXT_DARK
        flash = max(0.0, 1 - lt / 0.1) * (0.35 if k else 0.6)
        fade_in = min(1, (t - E0) / 0.08)
        base = base * (1 - fade_in) + ph * fade_in + flash
    elif t >= F0:
        lt = t - F0
        ph = grade(zoomed(CLOCK, 1.04 + 0.05 * lt / 3.5, 0, 0), 0.38) * TEXT_DARK
        base = base * 0.3 + ph * min(1, lt / 0.4)
    emb_k = 1.0 if t < E0 else 0.45
    return base + embers(t) * emb_k

def env(s, t):
    if t < s.t0 or t >= s.t1: return 0.0, 0.0
    a = min(1.0, (t - s.t0) / s.fin) if s.fin else 1.0
    a = a * a * (3 - 2 * a)
    o = min(1.0, (s.t1 - t) / s.fout) if s.fout else 1.0
    rise = s.rise * (1 - a)
    return a * o, rise

def comp(frame, s, t):
    al, rise = env(s, t)
    if al <= 0: return
    x, y = s.x, int(round(s.y + rise)); h, w = s.h, s.w
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return
    sl = (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x)); dst = frame[y0:y1, x0:x1]
    if s.glow is not None:
        col, ga = s.glow; dst += ga[sl] * col * al
    rgb = s.rgb[sl].copy(); a = s.a[sl] * al
    if s.sweep and s.sweep[0] <= t <= s.sweep[1]:
        p = (t - s.sweep[0]) / (s.sweep[1] - s.sweep[0]); c = -200 + p * (w + 400)
        gy, gx = np.mgrid[sl[0], sl[1]].astype(np.float32)
        band = np.exp(-(((gx + 0.45 * gy) - c) / 55.0) ** 2)[..., None]
        rgb = rgb + band * (np.array([1.0, 0.93, 0.75], np.float32) - rgb) * 0.95 + band * 0.25
        dst += band * a * np.array([1.0, 0.8, 0.5], np.float32) * 0.25
    dst[:] = dst * (1 - a) + rgb * a

out = sys.stdout.buffer
only = [int(x) for x in sys.argv[1:]]  # optional: render only these frames as PNG (preview)
for n in (only or range(N)):
    t = n / FPS
    fr = background(t) * VIG
    for s in S: comp(fr, s, t)
    if t < 0.25: fr *= t / 0.25
    if t > D - 0.3: fr *= max(0.0, (D - t) / 0.3)
    img = (np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8)
    if only: Image.fromarray(img).save(os.environ.get("TMPDIR", "/tmp") + f"/pv_{n:03d}.png")
    else: out.write(img.tobytes())
