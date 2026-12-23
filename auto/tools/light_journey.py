"""Light-speed journey motion video (user 2026-12-23): a light beam leaves Earth and a live counter runs while the
camera pulls out from Earth -> Moon -> Sun -> planets -> Voyager 1 -> Oort cloud -> Proxima -> radio bubble ->
Milky Way -> Sagittarius A* -> far edge -> Andromeda -> observable universe, then Quran 17:1 + Sahih Bukhari 349.
All drawing is procedural (no image cost); the ending reuses saved library night-sky pictures.

usage: python3 tools/light_journey.py <script.json> <out.mp4> [--preview]
"""
import json, math, os, subprocess, sys, random, re
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AUTO)
import cinema_engine as ce

W, H, FPS = 1080, 1920, 30
LY = 63241.077            # AU per light-year
C = 1 / 499.004784        # AU per second
YEAR = 365.25 * 86400
ANG = math.radians(58)    # beam direction on screen (towards the galactic centre)
DIRV = np.array([math.cos(ANG), math.sin(ANG)])
SUN = np.array([0.0, 0.0])
EARTH = SUN - DIRV * 1.0
GC_LY = 26000
GC = SUN + DIRV * GC_LY * LY
GAL_R = 50000 * LY
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
GOLD = (255, 205, 60); BEAM = (120, 255, 200)
TMP = os.path.join(AUTO, "cache", "light_journey"); os.makedirs(TMP, exist_ok=True)

def f(sz, bold=True): return ImageFont.truetype(FONT if bold else FONTR, sz)

# ---------------------------------------------------------------- sprites
def glow_sprite(r, col, core=0.25, power=2.2):
    n = int(r * 2) + 2
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    d = np.sqrt(x * x + y * y) / r
    a = np.clip(1 - d, 0, 1) ** power
    a = np.maximum(a, (d < core) * 1.0)
    im = np.zeros((n, n, 4), np.uint8)
    im[..., :3] = col; im[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(im, "RGBA")

def planet_sprite(r, base, band=None, seed=0):
    r = max(2, int(r)); n = 2 * r + 2
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    d = np.sqrt(x * x + y * y) / r
    shade = np.clip(1.15 - ((x + r * .45) ** 2 + (y + r * .45) ** 2) ** .5 / (1.6 * r), .18, 1)
    rgb = np.array(base, float)[None, None, :] * shade[..., None]
    if band is not None:
        rng = np.random.default_rng(seed)
        wav = np.sin(y / r * band[0] + rng.random() * 6) * .5 + .5
        rgb = rgb * (1 - .25 * wav[..., None]) + np.array(band[1], float) * .25 * wav[..., None] * shade[..., None]
    a = np.clip((1 - d) * r, 0, 1)
    im = np.zeros((n, n, 4), np.uint8); im[..., :3] = np.clip(rgb, 0, 255); im[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(im, "RGBA")

_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def paste_c(img, spr, x, y, alpha=1.0):
    if alpha < 1:
        spr = spr.copy(); a = spr.getchannel("A").point(lambda v: int(v * alpha)); spr.putalpha(a)
    img.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2))) if -spr.width < x < W + spr.width and -spr.height < y < H + spr.height else None

# ---------------------------------------------------------------- backgrounds
def starfield():
    rng = np.random.default_rng(7)
    im = Image.new("RGBA", (W, H), (3, 4, 12, 255)); d = ImageDraw.Draw(im)
    for _ in range(1600):
        x, y = rng.random() * W, rng.random() * H; b = int(rng.random() ** 3 * 200 + 30)
        s = rng.random() < .04
        d.ellipse([x - (1.3 if s else .6), y - (1.3 if s else .6), x + (1.3 if s else .6), y + (1.3 if s else .6)], fill=(b, b, min(255, b + 25), 255))
    neb = np.zeros((H // 8, W // 8, 3), float)
    for _ in range(6):
        cx, cy, rr = rng.random() * W / 8, rng.random() * H / 8, 20 + rng.random() * 50
        yy, xx = np.mgrid[0:H // 8, 0:W // 8]; g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * rr * rr))
        neb += g[..., None] * np.array(rng.choice([(40, 20, 70), (10, 40, 70), (60, 30, 20)]))[None, None] * .5
    nb = Image.fromarray(np.clip(neb, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")
    return Image.alpha_composite(im, Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), nb, .9)) if False else Image.fromarray(np.clip(np.asarray(im)[..., :3].astype(float) + np.asarray(nb)[..., :3] * .8, 0, 255).astype(np.uint8)).convert("RGBA")

def galaxy_texture(n=3000, span=120000 * LY, seed=3, tint=(1, 1, 1)):
    """Spiral galaxy splats on an n x n canvas covering `span` AU, centred on the galaxy."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((n, n, 3), np.float32)
    def splat(px, py, col, w):
        ix, iy = px.astype(int), py.astype(int); ok = (ix >= 0) & (ix < n) & (iy >= 0) & (iy < n)
        np.add.at(acc, (iy[ok], ix[ok]), col[None, :] * w[ok, None])
    R = 50000 / 120000 * n
    # bulge
    k = 260000; rr = np.abs(rng.normal(0, .09, k)) * R; th = rng.random(k) * 2 * np.pi
    splat(n / 2 + rr * np.cos(th), n / 2 + rr * np.sin(th) * .8, np.array([255, 210, 140], np.float32), np.ones(k) * .35)
    # arms (log spirals)
    for arm in range(4):
        k = 420000 if arm < 2 else 260000
        t = rng.random(k) ** .8 * 4.4 + .4
        r = R * .12 * np.exp(.43 * t)
        th = t + arm * np.pi / 2 + rng.normal(0, .10 if arm < 2 else .13, k)
        r = r * (1 + rng.normal(0, .035, k))
        ok = r < R * 1.05
        cols = np.where(rng.random(k)[:, None] < .55, np.array([[150, 190, 255]]), np.array([[255, 235, 210]])).astype(np.float32)
        x, y = n / 2 + r * np.cos(th), n / 2 + r * np.sin(th)
        ix, iy = x[ok].astype(int), y[ok].astype(int); g = (ix >= 0) & (ix < n) & (iy >= 0) & (iy < n)
        np.add.at(acc, (iy[g], ix[g]), cols[ok][g] * (.33 if arm < 2 else .22))
    # disc haze
    k = 300000; rr = rng.random(k) ** .5 * R; th = rng.random(k) * 2 * np.pi
    splat(n / 2 + rr * np.cos(th), n / 2 + rr * np.sin(th), np.array([110, 120, 170], np.float32), np.ones(k) * .12)
    lum = acc / 255.0
    sharp = 1 - np.exp(-lum * 1.6)
    soft = np.asarray(Image.fromarray(np.clip(sharp * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255
    yy, xx = np.mgrid[0:n, 0:n] - n / 2; rr = np.sqrt(xx * xx + yy * yy) / R
    core = np.exp(-(rr / .16) ** 2)[..., None] * np.array([1.0, .82, .55])[None, None]
    halo = np.exp(-(rr / .55) ** 2)[..., None] * np.array([.10, .09, .14])[None, None]
    out = sharp * .75 + soft * .55 + core * .9 + halo
    out = out * np.array(tint)[None, None]
    return Image.fromarray(np.clip(out * 235, 0, 255).astype(np.uint8))

def galaxy_cached(name, **kw):
    p = os.path.join(TMP, f"{name}.png")
    if not os.path.exists(p): galaxy_texture(**kw).save(p)
    return Image.open(p).convert("RGB")

# ---------------------------------------------------------------- camera
class Cam:
    def __init__(s, cx, cy, hw): s.cx, s.cy, s.hw = cx, cy, hw
    def sx(s, x, y): return W / 2 + (x - s.cx) / s.hw * W / 2, H / 2 - (y - s.cy) / s.hw * W / 2
    def px(s, d): return d / s.hw * W / 2

def lerp(a, b, p): return a + (b - a) * p
def loglerp(a, b, p): return math.exp(lerp(math.log(a), math.log(b), p))
def ease(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)

# ---------------------------------------------------------------- formatting
def fmt_time(t):
    if t < 60: return f"{t:.1f} second"
    if t < 3600: m, s_ = divmod(int(t), 60); return f"{m} min {s_:02d} sec"
    if t < 86400 * 2: h, m = divmod(int(t // 60), 60); return f"{h} ghante {m:02d} min"
    if t < YEAR: return f"{t / 86400:.0f} din"
    y = t / YEAR
    if y < 10: return f"{y:.2f} saal"
    if y < 100000: return f"{int(round(y)):,} saal"
    if y < 1e7: return f"{y / 1e5:.1f} lakh saal"
    return f"{y / 1e9:.1f} arab saal"

def fmt_dist(au):
    km = au * 149597870.7
    if au < LY * .5: return f"{km:,.0f} km"
    ly = au / LY
    if ly < 10: return f"{ly:.2f} noori saal"
    if ly < 100000: return f"{ly:,.0f} noori saal"
    if ly < 1e7: return f"{ly / 1e5:.1f} lakh noori saal"
    return f"{ly / 1e9:.1f} arab noori saal"

# ---------------------------------------------------------------- world drawing
PLANETS = [  # name, a (AU), colour, band, angle offset (None = on the beam)
    ("Mercury", .39, (170, 160, 150), None, 2.6), ("Venus", .72, (230, 200, 140), None, 3.6),
    ("Mars", 1.52, (220, 110, 70), None, None), ("Jupiter", 5.2, (220, 180, 140), (9, (140, 90, 60)), None),
    ("Saturn", 9.54, (225, 205, 150), (7, (170, 140, 90)), None), ("Uranus", 19.2, (150, 220, 230), None, None),
    ("Neptune", 30.07, (80, 120, 240), (5, (40, 60, 160)), None)]
PHYS = {"Mercury": 1.63e-5, "Venus": 4.05e-5, "Mars": 2.27e-5, "Jupiter": 4.78e-4, "Saturn": 4.03e-4, "Uranus": 1.71e-4, "Neptune": 1.65e-4}

def ppos(name, a, off):
    if off is None: return SUN + DIRV * a
    ang = ANG + off; return SUN + a * np.array([math.cos(ang), math.sin(ang)])

def label(img, x, y, txt, sub=None, side=1):
    d = ImageDraw.Draw(img); fo = f(34); w = d.textlength(txt, font=fo) + 28
    bx, by = x + side * 34 - (w if side < 0 else 0), y - 60
    d.line([x, y, bx + (w if side < 0 else 0), by + 46], fill=(255, 205, 60, 200), width=2)
    d.rounded_rectangle([bx, by, bx + w, by + 48], 8, fill=(255, 205, 60, 235))
    d.text((bx + 14, by + 6), txt, font=fo, fill=(10, 10, 10))
    if sub:
        fs = f(26, False); d.text((bx + 4, by + 54), sub, font=fs, fill=(255, 255, 255, 230), stroke_width=3, stroke_fill=(0, 0, 0))

def draw_world(img, cam, t, seg, fr):
    wl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(wl)
    hw = cam.hw
    # galaxy (fades in from ~6,000 ly view)
    ga = np.clip((math.log10(hw / LY) - math.log10(1200)) / .6, 0, 1) if hw > 1000 * LY else 0
    if ga > 0:
        tex = cached("gal", lambda: galaxy_cached("milkyway"))
        span = 120000 * LY; n = tex.width
        scale = n / span  # texture px per AU
        x0, y0 = cam.sx(GC[0], GC[1])
        k = cam.px(1) / scale  # screen px per texture px
        sz = int(n * k)
        if sz < 1500:  # whole galaxy on screen: draw it whole (min size so it stays visible far away)
            disp = int(max(sz, min(150, sz * 3)))
            if disp > 4:
                g2 = tex.resize((disp, disp), Image.LANCZOS).convert("RGBA")
                ar = np.asarray(g2).copy(); ar[..., 3] = np.clip(ar[..., :3].max(-1).astype(int) * 4, 0, 255).astype(np.uint8)
                g2 = Image.fromarray(ar); g2.putalpha(g2.getchannel("A").point(lambda v: int(v * ga)))
                img.alpha_composite(g2, (int(x0 - disp / 2), int(y0 - disp / 2))) if -disp < x0 < W + disp and -disp < y0 < H + disp else None
        elif sz < 200000:
            # crop the visible part of the texture, then scale
            left = max(0, int((0 - (x0 - sz / 2)) / k)); top = max(0, int((0 - (y0 - sz / 2)) / k))
            right = min(n, int((W - (x0 - sz / 2)) / k) + 2); bot = min(n, int((H - (y0 - sz / 2)) / k) + 2)
            if right > left and bot > top:
                part = tex.crop((left, top, right, bot)).resize((max(1, int((right - left) * k)), max(1, int((bot - top) * k))), Image.BILINEAR)
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                lay.paste(part.convert("RGBA"), (int(x0 - sz / 2 + left * k), int(y0 - sz / 2 + top * k)))
                arr = np.asarray(img).astype(np.float32); la = np.asarray(lay).astype(np.float32)
                arr[..., :3] = np.clip(arr[..., :3] + la[..., :3] * ga, 0, 255)
                img.paste(Image.fromarray(arr.astype(np.uint8), "RGBA"))
    # Andromeda
    if hw > 3e5 * LY:
        tex = cached("and", lambda: galaxy_cached("andromeda", seed=11, tint=(1.05, .95, .85)).resize((1500, 1500)).rotate(35).resize((1500, 600)))
        apos = SUN + np.array([-1, -.35]) / np.linalg.norm([-1, -.35]) * 2.5e6 * LY
        x, y = cam.sx(*apos); sz = max(cam.px(220000 * LY), min(260, cam.px(220000 * LY) * 3))
        if sz > 6:
            im2 = tex.resize((int(sz), int(sz * .4))).convert("RGBA")
            ar = np.asarray(im2).copy(); ar[..., 3] = np.clip(ar[..., :3].max(-1).astype(int) * 5, 0, 255).astype(np.uint8); ar[..., :3] = np.clip(ar[..., :3].astype(int) * 2, 0, 255).astype(np.uint8); im2 = Image.fromarray(ar)
            img.alpha_composite(im2, (int(x - im2.width / 2), int(y - im2.height / 2))) if -im2.width < x < W + im2.width else None
        if seg.get("link_and") and fr > 0:
            mx, my = cam.sx(*GC)
            for q in np.linspace(0, 1, 40)[::2]:
                q2 = q + 1 / 39
                d.line([mx + (x - mx) * q, my + (y - my) * q, mx + (x - mx) * q2, my + (y - my) * q2], fill=(255, 205, 60, 220), width=3)
    # local stars (0.3 - 3000 ly views)
    if .3 * LY < hw < 9000 * LY:
        pts = cached("lstars", lambda: (np.random.default_rng(5).normal(0, 1, (5000, 2)) * np.array([[250, 250]]) * LY * np.random.default_rng(8).choice([1, 1, 6, 20], (5000, 1)), np.random.default_rng(6).random(5000)))
        al = min(1, math.log10(hw / (.3 * LY)) / .6) * min(1, (math.log10(9000 * LY / hw)) / .5)
        for (x, y), b in zip(*pts):
            sx, sy = cam.sx(x, y)
            if 0 <= sx < W and 0 <= sy < H:
                r = 1 + b * 1.6; c = int(120 + 135 * b * al)
                d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(c, c, min(255, c + 30), int(255 * al)))
    # radio bubble
    rb = 100 * LY; rp = cam.px(rb)
    if seg.get("bubble") and 4 < rp < 4000:
        sx, sy = cam.sx(*SUN)
        for k_, a_ in ((0, 90), (3, 50), (8, 25)):
            d.ellipse([sx - rp - k_, sy - rp - k_, sx + rp + k_, sy + rp + k_], outline=(80, 160, 255, a_), width=3)
        d.ellipse([sx - rp, sy - rp, sx + rp, sy + rp], fill=(40, 100, 255, 30))
    # Oort cloud shell + Kuiper belt
    oo = cam.px(100000)
    if 20 < oo < 30000 and hw < 3 * LY * 10:
        pts = cached("oort", lambda: (lambda r, th: np.c_[r * np.cos(th), r * np.sin(th)])(
            np.random.default_rng(9).uniform(2000, 100000, 9000) ** 1 * (np.random.default_rng(10).random(9000) ** .25), np.random.default_rng(11).random(9000) * 2 * np.pi))
        al = min(1, (oo - 20) / 120) * min(1, max(0, (30000 - oo) / 20000))
        for x, y in pts:
            sx, sy = cam.sx(x, y)
            if 0 <= sx < W and 0 <= sy < H: d.ellipse([sx - 1.2, sy - 1.2, sx + 1.2, sy + 1.2], fill=(180, 220, 255, int(235 * al)))
    kb = cam.px(40)
    if 30 < kb < 9000:
        pts = cached("kuiper", lambda: (lambda r, th: np.c_[r * np.cos(th), r * np.sin(th)])(
            np.random.default_rng(12).uniform(30, 50, 2500), np.random.default_rng(13).random(2500) * 2 * np.pi))
        al = min(1, (kb - 30) / 100) * min(1, max(0, (9000 - kb) / 6000))
        for x, y in pts:
            sx, sy = cam.sx(x, y)
            if 0 <= sx < W and 0 <= sy < H: d.point((sx, sy), fill=(200, 200, 220, int(150 * al)))
    # translucent layer (stars, bubble, belts, orbits) goes under the bodies
    img.alpha_composite(wl); wl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(wl)
    # planet orbits + planets
    sx0, sy0 = cam.sx(*SUN)
    for name, a, col, band, off in PLANETS + [("Earth", 1.0, (70, 140, 255), None, math.pi)]:
        rp = cam.px(a)
        if 6 < rp < 12000:
            al = min(1, (rp - 6) / 40) * min(1, max(0, (12000 - rp) / 6000))
            d.ellipse([sx0 - rp, sy0 - rp, sx0 + rp, sy0 + rp], outline=(120, 140, 190, int(110 * al)), width=2)
    img.alpha_composite(wl); d = ImageDraw.Draw(img)
    for name, a, col, band, off in PLANETS:
        x, y = cam.sx(*ppos(name, a, off)); pr = max(4.5, cam.px(PHYS[name]) * 18)
        if pr < 400 and -50 < x < W + 50 and -50 < y < H + 50 and cam.px(a) > 8:
            paste_c(img, cached(("pl", name, int(pr)), lambda: planet_sprite(pr, col, band, len(name))), x, y)
            if name == "Saturn" and pr > 6:
                d.ellipse([x - pr * 2.1, y - pr * .55, x + pr * 2.1, y + pr * .55], outline=(230, 210, 160, 200), width=max(1, int(pr / 5)))
    # Sun
    x, y = cam.sx(*SUN); r = max(9, cam.px(.00465) * 6)
    if r < 3000:
        paste_c(img, cached(("sunglow", int(min(r * 6, 900))), lambda: glow_sprite(min(r * 6, 900), (255, 170, 60), .05, 2.4)), x, y)
        paste_c(img, cached(("sun", int(r)), lambda: planet_sprite(r, (255, 215, 120))), x, y)
    # Earth + Moon
    ex, ey = cam.sx(*EARTH); er = max(5, cam.px(4.26e-5) * 6)
    if er < 2000:
        paste_c(img, cached(("eglow", int(er)), lambda: glow_sprite(er * 1.6, (80, 150, 255), .0, 2)), ex, ey, .6)
        paste_c(img, cached(("earth", int(er)), lambda: planet_sprite(er, (60, 130, 230), (6, (40, 170, 90)), 1)), ex, ey)
        mpos = EARTH + DIRV * .00257; mx, my = cam.sx(*mpos); mr = max(3, cam.px(1.16e-5) * 6)
        if cam.px(.00257) > 10:
            mo = cam.px(.00257)
            d.ellipse([ex - mo, ey - mo, ex + mo, ey + mo], outline=(160, 160, 180, 90), width=2)
            paste_c(img, cached(("moon", int(mr)), lambda: planet_sprite(mr, (200, 200, 205))), mx, my)
    # Voyager 1
    vp = SUN + DIRV * 173 + np.array([-DIRV[1], DIRV[0]]) * 6
    if 20 < cam.px(173) < 20000:
        x, y = cam.sx(*vp); s_ = 9
        d.line([x - 16, y + 6, x + 16, y - 6], fill=(220, 220, 230, 255), width=2)
        d.ellipse([x - s_, y - s_, x + s_, y + s_], fill=(235, 235, 240, 255), outline=(120, 120, 130, 255))
    # Proxima Centauri
    pp = SUN + np.array([math.cos(ANG - .30), math.sin(ANG - .30)]) * 4.24 * LY
    if 30 < cam.px(4.24 * LY) < 40000:
        x, y = cam.sx(*pp)
        paste_c(img, cached("prox", lambda: glow_sprite(40, (255, 80, 50), .18, 2)), x, y)

def draw_beam(img, cam, start, front, t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, y0 = cam.sx(*start); x1, y1 = cam.sx(*front)
    # clip very long lines
    d.line([x0, y0, x1, y1], fill=BEAM + (200,), width=10)
    g = lay.filter(ImageFilter.GaussianBlur(9))
    img.alpha_composite(g); img.alpha_composite(g)
    d2 = ImageDraw.Draw(img); d2.line([x0, y0, x1, y1], fill=(225, 255, 240, 255), width=3)
    pulse = 1 + .25 * math.sin(t * 9)
    paste_c(img, cached(("front", int(pulse * 10)), lambda: glow_sprite(46 * pulse, (180, 255, 220), .12, 1.8)), x1, y1)

# ---------------------------------------------------------------- black hole close-up
def bh_frame(base, p, t):
    img = base.copy(); cx, cy = W / 2, H * .44; R = 120 + 40 * ease(p)
    disk = cached("disk", lambda: _disk_tex())
    rot = disk.rotate(-t * 40 % 360, resample=Image.BILINEAR)
    sq = rot.resize((int(R * 7.5), int(R * 1.6)))
    img.alpha_composite(sq, (int(cx - sq.width / 2), int(cy - sq.height / 2)))
    arc = rot.resize((int(R * 3.0), int(R * 3.0)))
    m = Image.new("L", arc.size, 0); ImageDraw.Draw(m).rectangle([0, 0, arc.width, arc.height // 2], fill=255)
    a2 = arc.copy(); a2.putalpha(Image.fromarray(np.minimum(np.asarray(arc.getchannel("A")), np.asarray(m))))
    img.alpha_composite(a2, (int(cx - arc.width / 2), int(cy - arc.height / 2)))
    d = ImageDraw.Draw(img); d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(0, 0, 0, 255))
    d.ellipse([cx - R - 3, cy - R - 3, cx + R + 3, cy + R + 3], outline=(255, 230, 180, 230), width=4)
    front = img.crop((0, int(cy), W, H)); lower = sq.crop((0, sq.height // 2, sq.width, sq.height))
    img.alpha_composite(lower, (int(cx - sq.width / 2), int(cy)))
    return img

def _disk_tex(n=1000):
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2; r = np.sqrt(x * x + y * y) / (n / 2); th = np.arctan2(y, x)
    rng = np.random.default_rng(2); streak = np.zeros_like(r)
    for k in range(18): streak += np.sin(th * (k + 3) + rng.random() * 6 + r * 40 * rng.random()) * rng.random() / 18
    ring = np.exp(-((r - .62) / .2) ** 2) * (r > .33) * (r < 1)
    inten = np.clip(ring * (1 + .6 * streak) * (1 + .5 * np.cos(th)), 0, 1.6)
    col = np.stack([255 * np.clip(inten, 0, 1), 175 * np.clip(inten, 0, 1) ** 1.2, 70 * np.clip(inten, 0, 1) ** 2], -1)
    im = np.zeros((n, n, 4), np.uint8); im[..., :3] = np.clip(col, 0, 255); im[..., 3] = np.clip(inten * 255, 0, 255)
    return Image.fromarray(im, "RGBA").filter(ImageFilter.GaussianBlur(2))

# ---------------------------------------------------------------- HUD + subtitles
def hud(img, t, dist, seg, p):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([60, 120, W - 60, 380], 26, fill=(0, 0, 0, 150), outline=(255, 205, 60, 140), width=2)
    d.text((W / 2, 162), "ROSHNI KA SAFAR", font=f(34), fill=GOLD, anchor="mm")
    tl = seg.get("hud_time") or fmt_time(t); dl = seg.get("hud_dist") or fmt_dist(dist)
    sz = 76
    while sz > 40 and d.textlength(tl, font=f(sz)) > W - 180: sz -= 4
    d.text((W / 2, 238), tl, font=f(sz), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((W / 2, 310), dl, font=f(40, False), fill=(190, 255, 225), anchor="mm")
    d.text((W / 2, 356), "Raftaar: 3,00,000 km har second", font=f(26, False), fill=(200, 200, 200), anchor="mm")
    d.text((W / 2, H - 70), "@afrozmerchant", font=f(30), fill=(255, 255, 255, 150), anchor="mm")

def subs(img, sc, tt, dur_):
    txt = sc.get("roman", "").replace("ﷺ", "(SAW)")
    if not txt: return
    ch = ce.sub_chunks(txt); words = [len(c.split()) for c in ch]; talk = max(.5, dur_ - .35); acc = 0
    for c, wn in zip(ch, words):
        acc += wn / sum(words) * talk
        if tt <= acc: break
    hl = {h.lower() for h in sc.get("hl", [])}
    d = ImageDraw.Draw(img); size = 60
    while size > 36:
        fo = f(size)
        if d.textlength(c, font=fo) <= 980: break
        size -= 2
    x = (W - d.textlength(c, font=fo)) / 2; y = int(H * .76)
    for wd_ in c.split(" "):
        key = re.sub(r"[^a-z0-9]", "", wd_.lower())
        col = (255, 214, 64) if key and any(key in re.sub(r"[^a-z0-9 ]", "", h).split() for h in hl) else (255, 255, 255)
        d.text((x, y), wd_, font=fo, fill=col, stroke_width=5, stroke_fill=(0, 0, 0))
        x += d.textlength(wd_ + " ", font=fo)

def title(img, tt):
    if tt > 4.2: return
    a = min(1, tt / .5) * min(1, (4.2 - tt) / .6)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ce.ctext(lay, int(H * .30), "روشنی کا سفر", ce.F(120), fill=GOLD)
    ce.ctext(lay, int(H * .38), "کیا آپ جانتے ہیں؟ آخر تک دیکھیں", ce.F(52, False))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(lay)

# ---------------------------------------------------------------- segment rendering
def cam_for(seg, p, r):
    c = seg["cam"]
    if c == "follow_earth":
        fr_ = seg["_front"]; L_ = float(np.linalg.norm(fr_ - EARTH))
        cen = EARTH + (fr_ - EARTH) * .5; return Cam(cen[0], cen[1], max(.004, L_ * .72))
    if c == "auto":
        hw = max(r * .62, 1e-4); cen = SUN + DIRV * r * .42
        return Cam(cen[0], cen[1], hw)
    (c0, h0), (c1, h1) = c
    q = ease(p)
    cen0, cen1 = np.array(eval_pt(c0)), np.array(eval_pt(c1))
    hw = loglerp(h0 * (LY if seg.get("ly") else 1), h1 * (LY if seg.get("ly") else 1), q)
    w = q if not seg.get("cam_log") else (math.log(hw) - math.log(h0 * (LY if seg.get("ly") else 1))) / (math.log(h1 / h0) or 1)
    cen = cen0 + (cen1 - cen0) * w
    return Cam(cen[0], cen[1], hw)

def eval_pt(s):
    if isinstance(s, (list, tuple)): return s
    if s == "earth": return EARTH
    if s == "sun": return SUN
    if s == "gc": return GC
    m = re.match(r"dir:([\d.e+]+)(ly)?", s)
    if m: return SUN + DIRV * float(m.group(1)) * (LY if m.group(2) else 1)
    raise ValueError(s)

def render_segment(args):
    i, seg, dur_, outp, preview = args
    n = max(1, int(round(dur_ * FPS)))
    sf = cached("sf", starfield)
    if seg.get("bg_img"):
        bgi = Image.open(os.path.join(AUTO, "assets", "img", seg["bg_img"])).convert("RGB")
        bgi = bgi.resize((W, int(bgi.height * W / bgi.width))) if bgi.width / bgi.height < W / H else bgi.resize((int(bgi.width * H / bgi.height), H))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", outp]
    pr = None if preview else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frames = [0, n // 2, n - 1] if preview else range(n)
    for k in frames:
        p = k / max(1, n - 1); tt = k / FPS
        t0, t1 = seg["t"]
        t = t0 if t0 == t1 else (loglerp(max(t0, 1e-3), t1, ease(p)) if seg.get("tlog", True) and t0 > 0 else lerp(t0, t1, ease(p)))
        if seg.get("countdown"):
            cd = seg["countdown"]; t = t0 if tt < cd else (lerp(t0, t1, ease((tt - cd) / max(.1, dur_ - cd))))
        if seg.get("bh"):
            img = bh_frame(sf, p, tt)
        elif seg.get("bg_img"):
            z = 1.0 + .08 * p
            b = bgi.resize((int(bgi.width * z), int(bgi.height * z)))
            img = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H)).convert("RGBA")
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 70)); img.alpha_composite(ov)
        else:
            img = sf.copy()
            # light position: from Earth to Sun for t<500 s, then outward from the Sun
            if t <= 499.004784: start, front = EARTH, EARTH + DIRV * (t * C)
            else: start, front = EARTH, SUN + DIRV * ((t - 499.004784) * C)
            r = max(1e-4, np.linalg.norm(front - SUN)) if t > 499 else 0
            seg["_front"] = front; cam = cam_for(seg, p, r)
            if seg.get("web"):
                web = cached("web", lambda: Image.open(seg["web"]).convert("RGB"))
                z = loglerp(6, 1, ease(p)); wb = web.resize((int(W * z * 1.2), int(W * z * 1.2 * web.height / web.width)))
                cx_, cy_ = wb.width // 2, wb.height // 2
                crop = wb.crop((cx_ - W // 2, cy_ - H // 2, cx_ + W // 2, cy_ + H // 2)).convert("RGBA")
                crop.putalpha(int(255 * min(1, p * 2.5))); img.alpha_composite(crop)
            if not seg.get("no_world"): draw_world(img, cam, t, seg, k)
            if not seg.get("no_beam"): draw_beam(img, cam, start, front, tt)
            for lb in seg.get("labels", []):
                if (r >= lb["r"] if lb.get("r") is not None else p >= lb.get("at", 0)):
                    x, y = cam.sx(*eval_pt(lb["pt"]))
                    if -100 < x < W + 100 and 0 < y < H: label(img, x, y, lb["txt"], lb.get("sub"), lb.get("side", 1))
            if seg.get("ring_edge"):
                d = ImageDraw.Draw(img, "RGBA"); rr_ = W * .44 * ease(min(1, p * 1.5))
                d.ellipse([W / 2 - rr_, H / 2 - rr_, W / 2 + rr_, H / 2 + rr_], outline=(255, 205, 60, 200), width=4)
        if seg.get("bh") or seg.get("bg_img"):
            pass
        dist = seg.get("dist_fixed") or (t * C if t <= 499.004784 else 1 + (t - 499.004784) * C)
        if not seg.get("no_hud"): hud(img, t, dist, seg, p)
        if seg.get("big"):
            d = ImageDraw.Draw(img, "RGBA")
            for j, (txt, sz, col) in enumerate(seg["big"]):
                d.text((W / 2, H * .52 + j * (sz + 24)), txt, font=f(sz), fill=tuple(col), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
        if seg.get("countdown") and tt < seg["countdown"]:
            num = 3 - int(tt / (seg["countdown"] / 3))
            ImageDraw.Draw(img).text((W / 2, H * .55), str(max(1, num)), font=f(260), fill=GOLD, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        if i == 0: title(img, tt)
        subs(img, seg, tt, dur_)
        if preview: img.convert("RGB").save(outp.replace(".mp4", f"_{k}.jpg"), quality=85)
        else: pr.stdin.write(img.convert("RGB").tobytes())
    if pr: pr.stdin.close(); pr.wait()
    return outp

def main(scf, outf, preview=False, only=None):
    sc = json.load(open(scf)); segs = sc["segments"]
    vdir = os.path.join(TMP, sc["id"]); os.makedirs(vdir, exist_ok=True)
    durs = []
    for i, s in enumerate(segs):
        a = os.path.join(vdir, f"v{i}.mp3"); ce.voice(ce.spoken(s), a, ce.LOCKED_VOICE, speed=sc.get("voice_speed", 1.0))
        durs.append(ce.dur(a) + s.get("pad", .45))
    print("total", round(sum(durs), 1), [round(x, 1) for x in durs], flush=True)
    for s in segs:  # resolve web image path
        if s.get("web"): s["web"] = os.path.join(AUTO, s["web"])
    jobs = [(i, s, durs[i], os.path.join(vdir, f"s{i}.mp4"), preview) for i, s in enumerate(segs) if only is None or i in only]
    with Pool(4) as pool: outs = pool.map(render_segment, jobs)
    if preview: return
    # audio: voice lines placed at segment starts
    lst = os.path.join(vdir, "list.txt"); open(lst, "w").write("".join(f"file '{o}'\n" for o in outs))
    silent = os.path.join(vdir, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    starts = np.cumsum([0] + durs[:-1]); total = sum(durs)
    inputs, filt = [], []
    for i, st in enumerate(starts):
        inputs += ["-i", os.path.join(vdir, f"v{i}.mp3")]; filt.append(f"[{i + 1}:a]adelay={int(st * 1000)}|{int(st * 1000)}[a{i}]")
    mus = ce.music(sc.get("music", "epic"), total)
    inputs += ["-stream_loop", "-1", "-i", mus]; mi = len(starts) + 1
    filt.append(f"[{mi}:a]volume={sc.get('music_volume', .16)},afade=t=out:st={total - 3:.2f}:d=3,atrim=0:{total:.2f}[m]")
    filt.append("".join(f"[a{i}]" for i in range(len(starts))) + f"[m]amix=inputs={len(starts) + 1}:normalize=0[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent] + inputs + ["-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[out]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", outf], check=True)
    print("OK", outf, round(total, 1), "s", flush=True)

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    only = None
    for x in sys.argv:
        if x.startswith("--only="): only = [int(v) for v in x[7:].split(",")]
    main(a[0], a[1], "--preview" in sys.argv, only)
