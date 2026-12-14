"""Procedural flat 2D layered-silhouette art for the Seerat series (fallback when Gemini images are refused).

Draws scenery only (sky, mountains, Kaaba, houses, palms, camels without riders, tents, graves, moon, stars):
never any person or holy figure.  Usage:  python3 silhouette_art.py <episode.json> <out_dir>
Each scene's "img" must be one of the keys in SCENES; writes <out_dir>/i<k>.png (1152x2048).
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1152, 2048

PAL = {  # sky top -> bottom, silhouette tint per layer far->near
    "predawn": [(18, 22, 58), (70, 52, 110), (214, 120, 110), (250, 190, 130)],
    "dawn":    [(60, 70, 130), (170, 110, 140), (250, 160, 110), (255, 215, 150)],
    "dusk":    [(40, 30, 80), (140, 60, 100), (235, 110, 80), (250, 175, 100)],
    "night":   [(6, 8, 26), (14, 20, 52), (34, 40, 90), (60, 60, 110)],
    "gold":    [(120, 70, 60), (210, 120, 70), (250, 180, 90), (255, 228, 160)],
    "mist":    [(70, 80, 110), (130, 130, 150), (200, 170, 160), (235, 205, 180)],
    "violet":  [(30, 20, 70), (90, 50, 120), (190, 100, 140), (240, 160, 150)],
}

def sky(pal):
    ys = np.linspace(0, 1, H)[:, None]
    stops = np.linspace(0, 1, len(pal))
    img = np.zeros((H, W, 3))
    for c in range(3):
        img[..., c] = np.interp(ys, stops, [p[c] for p in pal])
    return Image.fromarray(img.astype(np.uint8)).convert("RGBA")

def glow(im, cx, cy, r, col, a=200):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for i in range(30, 0, -1):
        rr = r * i / 10
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col + (int(a * (1 - i / 30) ** 2 / 3),))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(r / 3)))
    d = ImageDraw.Draw(im); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))

def stars(im, n, seed, ymax=0.55):
    rnd = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * ymax) ** 1.0
        r = rnd.choice([1, 1, 1.5, 2, 2.5]); a = rnd.randint(110, 255)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 248, 230, a))

def crescent(im, cx, cy, r, bg=None):
    m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m)
    md.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    md.ellipse((cx - r * .55, cy - r * 1.1, cx + r * 1.45, cy + r * .9), fill=0)
    g = Image.new("RGBA", im.size, (255, 240, 200, 0)); g.putalpha(m.filter(ImageFilter.GaussianBlur(r * .6)).point(lambda v: int(v * .7)))
    im.alpha_composite(g)
    c = Image.new("RGBA", im.size, (255, 244, 214, 0)); c.putalpha(m); im.alpha_composite(c)

def ridge(seed, base, amp, rough=1.0):
    rnd = random.Random(seed); xs = np.arange(0, W + 8, 8)
    y = np.full(xs.shape, float(base))
    for i in range(5):
        f = rnd.uniform(.5, 1.5) * (i + 1) * rough; ph = rnd.uniform(0, 6.28)
        y -= amp / (i + 1.3) * (np.sin(xs / W * math.pi * f + ph) * .5 + .5)
    return list(zip(xs.tolist(), y.tolist()))

def layer(im, pts, col, haze=None):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon(pts + [(W, H), (0, H)], fill=col + (255,))
    im.alpha_composite(lay)
    if haze:  # soft haze band above the next layer
        ys = np.arange(H)[:, None]; top = min(p[1] for p in pts)
        a = np.clip(1 - np.abs(ys - top - 120) / 260, 0, 1) * haze[3]
        arr = np.zeros((H, W, 4), np.uint8); arr[..., :3] = haze[:3]; arr[..., 3] = np.repeat(a, W, 1).astype(np.uint8)
        im.alpha_composite(Image.fromarray(arr, "RGBA"))

def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def mountains(im, pal, seed, n=3, base=1250, amp=380, near=(10, 8, 16)):
    far = mix(pal[2], near, .45)
    for i in range(n):
        t = i / max(1, n - 1)
        col = mix(far, near, t ** .8)
        layer(im, ridge(seed + i, base + i * 170, amp * (1 - .25 * i)), col,
              haze=mix(pal[3], pal[2], .5) + (70,) if i < n - 1 else None)
    return near

def ground(im, y, col, seed=1, amp=30):
    layer(im, ridge(seed, y, amp, .5), col)

def kaaba(d, cx, by, s, col, band=(150, 115, 60)):
    w, h = s, s * 1.08
    d.polygon([(cx - w / 2, by), (cx + w / 2, by), (cx + w / 2, by - h), (cx - w / 2, by - h)], fill=col)
    d.polygon([(cx + w / 2, by), (cx + w * .78, by - s * .06), (cx + w * .78, by - h - s * .08), (cx + w / 2, by - h)], fill=mix(col, (60, 50, 60), .35))
    bh = h * .7
    d.rectangle((cx - w / 2, by - bh - s * .05, cx + w / 2, by - bh), fill=band)
    d.polygon([(cx + w / 2, by - bh - s * .05), (cx + w * .78, by - bh - s * .11), (cx + w * .78, by - bh - s * .06), (cx + w / 2, by - bh)], fill=mix(band, (0, 0, 0), .3))

def house(d, x, by, w, h, col, lit=None, seed=0):
    rnd = random.Random(seed)
    d.rectangle((x, by - h, x + w, by), fill=col)
    d.rectangle((x - 4, by - h - 10, x + w + 4, by - h), fill=col)
    if rnd.random() < .5: d.rectangle((x + w * .2, by - h - 34, x + w * .45, by - h), fill=col)
    if lit:
        ww = max(14, w * .16); wx = x + w * rnd.uniform(.25, .6); wy = by - h * .62
        d.rectangle((wx, wy, wx + ww, wy + ww * 1.4), fill=lit)
    d.rectangle((x + w * .65, by - h * .38, x + w * .8, by), fill=mix(col, (0, 0, 0), .4))

def town(im, by, col, seed, n=14, xr=(0, W), hr=(90, 220), lit=None, nlit=0):
    rnd = random.Random(seed); d = ImageDraw.Draw(im)
    xs = sorted(rnd.uniform(*xr) for _ in range(n))
    lits = set(rnd.sample(range(n), min(nlit, n)))
    for i, x in enumerate(xs):
        house(d, x - 60, by + rnd.uniform(-10, 10), rnd.uniform(90, 170), rnd.uniform(*hr), col,
              lit if i in lits else None, seed + i)

def palm(d, x, by, h, col, seed=0, lean=0.12):
    rnd = random.Random(seed); pts = []
    for i in range(21):
        t = i / 20; pts.append((x + lean * h * t ** 1.6, by - h * t))
    for i in range(20):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]; wdt = 13 * (1 - .45 * i / 20) * h / 600
        d.polygon([(x1 - wdt, y1), (x1 + wdt, y1), (x2 + wdt * .95, y2), (x2 - wdt * .95, y2)], fill=col)
    tx, ty = pts[-1]
    for k in range(11):
        ang = -math.pi / 2 + (k - 5) * .55 + rnd.uniform(-.12, .12); L = h * rnd.uniform(.32, .45)
        seg = []
        for j in range(13):
            t = j / 12; a = ang + (1 if math.cos(ang) >= 0 else -1) * t * t * 1.1 * (1 if abs(ang + math.pi / 2) > .3 else .3)
            px = tx + math.cos(ang) * L * t; py = ty + math.sin(ang) * L * t + (t * t) * L * .55
            seg.append((px, py))
        for j in range(12):
            (ax, ay), (bx, by2) = seg[j], seg[j + 1]; ww = (h / 600) * 16 * math.sin(math.pi * (j + .5) / 12)
            nx, ny = -(by2 - ay), bx - ax; nl = math.hypot(nx, ny) or 1; nx, ny = nx / nl * ww, ny / nl * ww
            d.polygon([(ax + nx, ay + ny), (ax - nx, ay - ny), (bx - nx, by2 - ny), (bx + nx, by2 + ny)], fill=col)
    d.ellipse((tx - h * .03, ty - h * .01, tx + h * .03, ty + h * .05), fill=col)

def camel(d, x, by, s, col, flip=False, load=False):
    f = -1 if flip else 1
    P = lambda px, py: (x + f * px * s, by - py * s)
    d.ellipse([P(-.55, 1.55), P(.45, 1.05)] if not flip else [P(.45, 1.55), P(-.55, 1.05)], fill=col)  # body
    hump = [P(-.35, 1.45), P(-.2, 1.85), P(0, 1.95), P(.18, 1.8), P(.3, 1.45)]
    d.polygon(hump, fill=col)
    if load: d.polygon([P(-.42, 1.5), P(-.35, 2.05), P(.3, 2.05), P(.38, 1.5)], fill=col)
    d.polygon([P(.35, 1.45), P(.5, 1.4), P(.78, 1.95), P(.72, 2.08), P(.6, 2.02)], fill=col)  # neck
    d.polygon([P(.62, 2.08), P(.78, 2.16), P(.98, 2.04), P(.96, 1.97), P(.74, 1.95)], fill=col)  # head
    for lx, sw in ((-.42, .06), (-.28, -.05), (.22, .05), (.34, -.04)):
        d.polygon([P(lx - .04, 1.2), P(lx + .05, 1.2), P(lx + .02 + sw, 0), P(lx - .03 + sw, 0)], fill=col)
    d.line([P(-.55, 1.35), P(-.66, 1.0)], fill=col, width=max(2, int(s * .03)))

def tent(d, x, by, w, h, col):
    d.polygon([(x, by), (x + w * .08, by - h * .8), (x + w * .5, by - h), (x + w * .92, by - h * .8), (x + w, by)], fill=col)
    d.polygon([(x + w * .42, by), (x + w * .5, by - h * .55), (x + w * .58, by)], fill=mix(col, (230, 150, 90), .25))

def birds(d, seed, n, y0, y1, col, s=1.0):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(80, W - 80), rnd.uniform(y0, y1); w = rnd.uniform(10, 22) * s
        d.line([(x - w, y - w * .4), (x, y), (x + w, y - w * .4)], fill=col, width=3)

def grain(im, seed):
    rnd = np.random.default_rng(seed); n = rnd.normal(0, 6, (H, W, 1))
    a = np.asarray(im.convert("RGB")).astype(np.int16) + n.astype(np.int16)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

NEAR = (12, 9, 18)

def shift_up(im, dy=230):
    """Lift the subjects out of the subtitle zone: move the picture up, extend the dark ground below."""
    out = Image.new("RGBA", im.size, im.getpixel((W // 2, H - 2))); out.paste(im, (0, -dy)); return out

def s_makkah_predawn(seed):
    p = PAL["predawn"]; im = sky(p); stars(im, 220, seed, .35); crescent(im, 820, 420, 46, mix(p[0], p[1], .3))
    mountains(im, p, seed, 3, 1200, 430)
    d = ImageDraw.Draw(im); kaaba(d, W / 2, 1700, 200, (8, 6, 12))
    town(im, 1720, (16, 12, 22), seed, 9, (0, 420), (100, 200), (255, 200, 110), 2)
    town(im, 1720, (16, 12, 22), seed + 50, 8, (760, W + 60), (100, 210), (255, 200, 110), 2)
    ground(im, 1740, NEAR, seed)
    return im

def s_makkah_houses_dawn(seed):
    p = PAL["dawn"]; im = sky(p); glow(im, 360, 1180, 70, (255, 230, 180), 200)
    mountains(im, p, seed, 3, 1250, 360)
    town(im, 1650, (40, 26, 44), seed, 10, (-40, W + 40), (140, 260))
    town(im, 1800, NEAR, seed + 9, 9, (-40, W + 40), (180, 320), (255, 205, 120), 3)
    ground(im, 1820, NEAR, seed); return im

def s_caravan(seed, pal="gold", sun=(800, 1080), flip=False, n=6):
    p = PAL[pal]; im = sky(p); glow(im, sun[0], sun[1], 95, (255, 236, 190), 230)
    mountains(im, p, seed, 2, 1330, 260)
    layer(im, ridge(seed + 7, 1560, 90, .4), mix(p[2], NEAR, .65))
    d = ImageDraw.Draw(im)
    for i in range(n):
        camel(d, 140 + i * 150 if not flip else W - 140 - i * 150, 1590 + (i % 2) * 6, 78, mix(p[2], NEAR, .8), flip, load=True)
    layer(im, ridge(seed + 9, 1800, 120, .35), NEAR)
    d = ImageDraw.Draw(im); birds(d, seed, 4, 500, 900, mix(p[1], NEAR, .6))
    return im

def s_yathrib_palms(seed):
    p = PAL["dusk"]; im = sky(p); glow(im, 600, 1300, 110, (255, 210, 150), 220)
    mountains(im, p, seed, 2, 1350, 220)
    d = ImageDraw.Draw(im)
    for i, x in enumerate([60, 230, 420, 690, 880, 1060]):
        palm(d, x, 1700, random.Random(seed + i).uniform(420, 560), mix(p[2], NEAR, .7), seed + i, random.Random(i).uniform(-.15, .15))
    town(im, 1720, mix(p[2], NEAR, .75), seed, 6, (300, 900), (80, 140))
    ground(im, 1700, mix(p[2], NEAR, .8), seed)
    d = ImageDraw.Draw(im)
    for i, x in enumerate([-20, 1000]): palm(d, x, 2050, 900, NEAR, seed + 30 + i, .1 if i == 0 else -.12)
    ground(im, 1900, NEAR, seed + 3)
    return im

def s_lone_grave(seed):
    p = PAL["mist"]; im = sky(p); glow(im, 760, 1150, 80, (250, 225, 200), 150)
    mountains(im, p, seed, 3, 1330, 280, near=(24, 22, 32))
    ground(im, 1700, NEAR, seed, 25)
    d = ImageDraw.Draw(im)
    d.ellipse((360, 1630, 800, 1770), fill=(40, 36, 46))
    for x, h in ((390, 95), (770, 75)): d.polygon([(x - 16, 1705), (x + 16, 1705), (x + 11, 1705 - h), (x - 9, 1705 - h - 6)], fill=NEAR)
    palm(d, 900, 1730, 620, NEAR, seed, -.1)
    birds(d, seed, 3, 700, 1000, (60, 58, 70))
    return im

def s_night_dunes_moon(seed):
    p = PAL["night"]; im = sky(p); stars(im, 320, seed, .7); glow(im, 760, 560, 90, (248, 240, 220), 200)
    for i, base in enumerate((1350, 1520, 1700)):
        layer(im, ridge(seed + i, base, 160 - i * 30, .45), mix((60, 60, 110), (6, 6, 16), (i + 1) / 3))
    return im

def s_house_lamp_night(seed):
    p = PAL["night"]; im = sky(p); stars(im, 260, seed, .55); crescent(im, 300, 420, 50, p[1])
    mountains(im, [p[0], p[1], (50, 52, 100), (70, 70, 120)], seed, 2, 1200, 320, near=(10, 10, 24))
    d = ImageDraw.Draw(im)
    town(im, 1700, (14, 14, 28), seed, 10, (-60, W + 60), (120, 240), (255, 190, 100), 1)
    # the one house in front with a warm lamp in its window
    d = ImageDraw.Draw(im); x, by, w, h = 330, 1900, 480, 520
    lamp = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lamp)
    ld.ellipse((x + 150, by - 420, x + 330, by - 240), fill=(255, 190, 90, 150)); im.alpha_composite(lamp.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    d.rectangle((x, by - h, x + w, by), fill=(6, 6, 12)); d.rectangle((x - 10, by - h - 16, x + w + 10, by - h), fill=(6, 6, 12))
    d.rectangle((x + 200, by - 370, x + 280, by - 280), fill=(255, 196, 105))
    d.line([(x + 240, by - 370), (x + 240, by - 280)], fill=(6, 6, 12), width=5)
    d.rectangle((x + 60, by - 240, x + 150, by), fill=(3, 3, 6))
    palm(d, 980, 1920, 700, (6, 6, 12), seed, -.08)
    ground(im, 1890, (6, 6, 12), seed)
    return im

def s_sunrise_mountains(seed):
    p = PAL["dawn"]; im = sky(p); glow(im, W / 2, 1230, 120, (255, 240, 200), 255)
    rays = Image.new("RGBA", im.size, (0, 0, 0, 0)); rd = ImageDraw.Draw(rays)
    for k in range(14):
        a = -math.pi + k * math.pi / 13
        rd.polygon([(W / 2, 1230), (W / 2 + 2400 * math.cos(a - .04), 1230 + 2400 * math.sin(a - .04)),
                    (W / 2 + 2400 * math.cos(a + .04), 1230 + 2400 * math.sin(a + .04))], fill=(255, 235, 190, 34))
    im.alpha_composite(rays.filter(ImageFilter.GaussianBlur(14)))
    mountains(im, p, seed, 4, 1260, 340)
    d = ImageDraw.Draw(im); birds(d, seed, 6, 600, 1000, (70, 50, 70))
    return im

def s_kaaba(seed, pal="dawn", close=False):
    p = PAL[pal]; im = sky(p)
    if pal == "night": stars(im, 260, seed, .5)
    else: glow(im, 300 if close else 860, 1100, 80, (255, 236, 190), 220)
    mountains(im, p, seed, 3, 1180, 420)
    ground(im, 1800, mix(p[2], NEAR, .82), seed, 6)
    d = ImageDraw.Draw(im)
    if close: kaaba(d, W / 2 - 40, 1860, 420, (8, 6, 12));
    else: kaaba(d, W / 2, 1810, 260, (8, 6, 12))
    town(im, 1990, NEAR, seed + 3, 10, (-80, W + 80), (90, 170), (255, 200, 120), 2)
    ground(im, 1980, NEAR, seed + 2, 10)
    d = ImageDraw.Draw(im); birds(d, seed, 5, 500, 900, mix(p[1], NEAR, .6))
    return im

def s_crescent_stars(seed):
    p = PAL["violet"]; im = sky(p); stars(im, 300, seed, .8); crescent(im, W / 2, 700, 120, mix(p[0], p[1], .35))
    layer(im, ridge(seed, 1650, 260, .7), mix(p[2], NEAR, .6)); layer(im, ridge(seed + 1, 1820, 180, .6), NEAR)
    return im

def s_golden_sky_valley(seed):
    p = PAL["gold"]; im = sky(p); glow(im, W / 2, 1300, 140, (255, 245, 210), 255)
    mountains(im, p, seed, 4, 1360, 520)
    d = ImageDraw.Draw(im); kaaba(d, W / 2, 1760, 170, NEAR)
    birds(d, seed, 7, 500, 1000, (110, 70, 60))
    return im

def s_starry_sky_mountains(seed):
    p = PAL["night"]; im = sky(p); stars(im, 600, seed, .9)
    mw = Image.new("RGBA", im.size, (0, 0, 0, 0)); md = ImageDraw.Draw(mw)
    md.polygon([(0, 1300), (W, 200), (W, 600), (0, 1700)], fill=(150, 140, 200, 50)); im.alpha_composite(mw.filter(ImageFilter.GaussianBlur(90)))
    stars(im, 250, seed + 1, .7)
    for i, base in enumerate((1450, 1640, 1820)):
        layer(im, ridge(seed + i, base, 380 - i * 90), mix((50, 50, 95), (5, 5, 14), (i + 1) / 3))
    return im

def s_lone_palm_sunrise(seed):
    p = PAL["predawn"]; im = sky(p); glow(im, 420, 1380, 120, (255, 235, 190), 240)
    layer(im, ridge(seed, 1450, 220, .5), mix(p[2], NEAR, .55))
    layer(im, ridge(seed + 1, 1640, 130, .4), mix(p[2], NEAR, .8))
    d = ImageDraw.Draw(im); palm(d, 760, 1900, 1150, NEAR, seed, -.12)
    ground(im, 1860, NEAR, seed + 5, 40)
    return im

def s_desert_tents_dusk(seed):
    p = PAL["dusk"]; im = sky(p); glow(im, 820, 1320, 100, (255, 210, 150), 220)
    mountains(im, p, seed, 2, 1380, 200)
    layer(im, ridge(seed + 3, 1620, 80, .4), mix(p[2], NEAR, .7))
    d = ImageDraw.Draw(im); c = mix(p[2], NEAR, .85)
    for i, (x, w) in enumerate([(60, 260), (380, 220), (650, 300), (980, 200)]): tent(d, x, 1660, w, w * .55, c)
    camel(d, 300, 1700, 60, c, True); camel(d, 880, 1705, 55, c)
    for i in range(6): d.ellipse((520 + i * 34, 1688 - (i % 2) * 6, 548 + i * 34, 1706), fill=c)  # goats as small mounds
    layer(im, ridge(seed + 8, 1830, 110, .35), NEAR)
    return im

def s_caravan_to_makkah(seed):
    im = s_caravan(seed, "violet", (300, 1060), True, 5)
    d = ImageDraw.Draw(im); kaaba(d, 980, 1585, 46, (40, 28, 54))
    return im

SCENES = {
    "makkah_predawn": s_makkah_predawn, "makkah_houses_dawn": s_makkah_houses_dawn,
    "caravan_desert": lambda s: s_caravan(s), "yathrib_palms": s_yathrib_palms, "lone_grave": s_lone_grave,
    "night_dunes_moon": s_night_dunes_moon, "house_lamp_night": s_house_lamp_night, "sunrise_mountains": s_sunrise_mountains,
    "kaaba_morning": lambda s: s_kaaba(s, "dawn"), "crescent_stars": s_crescent_stars,
    "kaaba_valley_close": lambda s: s_kaaba(s, "mist", True), "golden_sky_valley": s_golden_sky_valley,
    "starry_sky_mountains": s_starry_sky_mountains, "lone_palm_sunrise": s_lone_palm_sunrise,
    "desert_tents_dusk": s_desert_tents_dusk, "caravan_to_makkah": s_caravan_to_makkah,
}

if __name__ == "__main__":
    ep = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for k, sc in enumerate(ep["scenes"]):
        im = SCENES[sc["img"]](100 + k * 7)
        im = shift_up(im)
        grain(im.filter(ImageFilter.GaussianBlur(.6)), k).save(os.path.join(out, f"i{k}.png"))
        print("drew", k, sc["img"])
