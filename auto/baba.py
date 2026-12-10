"""Flat cartoon narrator 'Baba' (an ordinary storyteller, not a prophet)."""
import math
from PIL import Image, ImageDraw, ImageFilter

SKIN = (224, 172, 128)
SKIN_D = (196, 140, 98)
BEARD = (245, 245, 240)
BEARD_D = (215, 215, 210)
KURTA = (240, 236, 222)
KURTA_D = (205, 198, 180)
VEST = (52, 92, 72)
CAP = (250, 250, 248)
OUT = (60, 40, 30)

def draw_baba(mouth=0.0, blink=False, s=1.0):
    """Bust, canvas 600x700 at s=1. mouth 0..1."""
    S = 4  # supersample
    w, h = int(600 * s * S), int(700 * s * S)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = s * S
    def P(x, y): return (x * k, y * k)
    def E(x0, y0, x1, y1, **kw): d.ellipse((x0 * k, y0 * k, x1 * k, y1 * k), **kw)
    def poly(pts, **kw): d.polygon([P(*p) for p in pts], **kw)
    lw = int(5 * k)
    # body / kurta
    poly([(70, 700), (110, 520), (200, 470), (400, 470), (490, 520), (530, 700)], fill=KURTA, outline=OUT, width=lw)
    # vest (waistcoat)
    poly([(110, 700), (140, 530), (230, 480), (270, 700)], fill=VEST, outline=OUT, width=lw)
    poly([(490, 700), (460, 530), (370, 480), (330, 700)], fill=VEST, outline=OUT, width=lw)
    for yb in (560, 610, 660):
        E(286, yb, 304, yb + 18, fill=(200, 170, 90), outline=OUT, width=int(2 * k))
    # neck
    d.rectangle((260 * k, 400 * k, 340 * k, 480 * k), fill=SKIN_D)
    # ears
    E(150, 250, 200, 330, fill=SKIN, outline=OUT, width=lw)
    E(400, 250, 450, 330, fill=SKIN, outline=OUT, width=lw)
    # head
    E(170, 140, 430, 420, fill=SKIN, outline=OUT, width=lw)
    # beard (big, white)
    poly([(178, 300), (190, 400), (230, 470), (300, 520), (370, 470), (410, 400), (422, 300), (395, 330), (360, 345), (300, 350), (240, 345), (205, 330)],
         fill=BEARD, outline=OUT, width=lw)
    for x in (230, 270, 330, 370):
        d.line([P(x, 380), P(x + 8, 450)], fill=BEARD_D, width=int(3 * k))
    # moustache
    E(235, 315, 305, 350, fill=BEARD, outline=OUT, width=int(4 * k))
    E(295, 315, 365, 350, fill=BEARD, outline=OUT, width=int(4 * k))
    # mouth (talking)
    mh = 6 + 30 * mouth
    E(278, 352, 322, 352 + mh, fill=(120, 40, 40), outline=OUT, width=int(3 * k))
    # nose
    E(282, 265, 318, 315, fill=SKIN_D, outline=OUT, width=int(3 * k))
    # eyes
    if blink:
        d.line([P(225, 245), P(260, 245)], fill=OUT, width=int(5 * k))
        d.line([P(340, 245), P(375, 245)], fill=OUT, width=int(5 * k))
    else:
        for cx in (243, 357):
            E(cx - 18, 230, cx + 18, 262, fill=(255, 255, 255), outline=OUT, width=int(3 * k))
            E(cx - 8, 238, cx + 8, 256, fill=(40, 30, 25))
            E(cx - 2, 240, cx + 4, 246, fill=(255, 255, 255))
    # eyebrows (white)
    d.line([P(220, 215), P(265, 208)], fill=BEARD, width=int(12 * k))
    d.line([P(335, 208), P(380, 215)], fill=BEARD, width=int(12 * k))
    # cap (topi)
    d.chord((180 * k, 95 * k, 420 * k, 255 * k), 180, 360, fill=CAP, outline=OUT, width=lw)
    d.rectangle((182 * k, 172 * k, 418 * k, 192 * k), fill=CAP, outline=OUT, width=int(3 * k))
    for x in range(200, 410, 26):
        d.line([P(x, 120 + abs(300 - x) * 0.25), P(x, 170)], fill=(225, 225, 220), width=int(3 * k))
    # cheeks
    E(200, 285, 235, 310, fill=(235, 150, 130, 120))
    E(365, 285, 400, 310, fill=(235, 150, 130, 120))
    return img.resize((int(600 * s), int(700 * s)), Image.LANCZOS)

_cache = {}
def baba(mouth, blink, s):
    key = (round(mouth * 4) / 4, blink, s)
    if key not in _cache:
        _cache[key] = draw_baba(key[0], blink, s)
    return _cache[key]

def is_blink(t):
    ph = t % 3.7
    return ph < 0.12


# ---------------- Silhouette narrator (default) ----------------
NARRATOR = "silhouette"   # "silhouette" or "cartoon"

def draw_silhouette(nod=0.0, s=1.0):
    """Dignified backlit silhouette of an elderly storyteller (side profile, turban, beard). No face details."""
    S = 3
    w, h = int(600 * s * S), int(700 * s * S)
    k = s * S
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    def P(pts): return [(x * k, y * k) for x, y in pts]
    def E(x0, y0, x1, y1): d.ellipse((x0 * k, y0 * k, x1 * k, y1 * k), fill=255)
    d.polygon(P([(40, 700), (70, 575), (150, 495), (250, 462), (365, 466), (455, 505), (525, 585), (560, 700)]), fill=255)   # shoulders/robe
    d.rectangle((262 * k, 380 * k, 340 * k, 480 * k), fill=255)                                                              # neck
    E(225, 182, 378, 382)                                                                                                     # head
    d.polygon(P([(368, 250), (414, 300), (372, 320)]), fill=255)                                                              # nose
    d.polygon(P([(296, 318), (392, 310), (412, 380), (396, 472), (348, 545), (290, 525), (252, 420)]), fill=255)              # long beard
    E(192, 140, 400, 252); E(214, 108, 382, 206); E(236, 92, 360, 160)                                                       # wrapped turban
    d.polygon(P([(224, 236), (204, 330), (232, 410), (256, 330)]), fill=255)                                                  # cloth hanging behind
    m = m.resize((int(600 * s), int(700 * s)), Image.LANCZOS)
    if nod: m = m.rotate(nod, resample=Image.BICUBIC, center=(m.width * .55, m.height * .6))
    W2, H2 = m.size
    out = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W2, H2), (255, 205, 120, 0)); glow.putalpha(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14 * s)))
    out.alpha_composite(glow)
    rim = Image.new("RGBA", (W2, H2), (255, 225, 160, 0)); rim.putalpha(m.filter(ImageFilter.MaxFilter(5)))
    out.alpha_composite(rim)
    body = Image.new("RGBA", (W2, H2), (14, 12, 22, 255)); body.putalpha(m)
    out.alpha_composite(body)
    return out

_cartoon_baba = baba
_scache = {}
def baba(mouth, blink, s):
    if NARRATOR != "silhouette":
        return _cartoon_baba(mouth, blink, s)
    key = (round(mouth * 4) / 4, s)
    if key not in _scache:
        _scache[key] = draw_silhouette(nod=-1.2 * key[0], s=s)
    return _scache[key]
