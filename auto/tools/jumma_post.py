"""Generate Jumma Mubarak posts (1080x1350 JPEG) for each page.
Usage: python3 auto/tools/jumma_post.py <fonts_dir> <out_dir> ["<urdu dua line>"]
Fonts (from github.com/google/fonts, ofl/): NotoNastaliqUrdu%5Bwght%5D.ttf, Cinzel%5Bwght%5D.ttf
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = sys.argv[1]
OUT = sys.argv[2]
# optional: argv[3] = Urdu dua line (change it every week)
DUA = sys.argv[3] if len(sys.argv) > 3 else "اللہ آپ کی ہر دعا قبول فرمائے"
W, H = 1080, 1350
GOLD = (226, 189, 108)
GOLD_L = (247, 222, 160)

def font(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size, layout_engine=ImageFont.Layout.RAQM)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

def background():
    img = Image.new("RGB", (W, H))
    px = img.load()
    cx, cy = W / 2, H * 0.38
    maxd = math.hypot(W, H) * 0.65
    for y in range(H):
        for x in range(W):
            t = min(math.hypot(x - cx, y - cy) / maxd, 1)
            px[x, y] = (int(12 + 10 * (1 - t)), int(58 * (1 - t) + 18), int(46 * (1 - t) + 22))
    # faint 8-point star lattice
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    s = 90
    for gy in range(-1, H // s + 2):
        for gx in range(-1, W // s + 2):
            x, y = gx * s + (s / 2 if gy % 2 else 0), gy * s
            r = 22
            pts = []
            for k in range(16):
                a = math.pi / 8 * k
                rr = r if k % 2 == 0 else r * 0.55
                pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
            d.polygon(pts, outline=(226, 189, 108, 22))
    img.paste(layer, (0, 0), layer)
    return img

def glow_draw(base, draw_fn, blur=14, alpha=150):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(g), (255, 214, 130, alpha))
    g = g.filter(ImageFilter.GaussianBlur(blur))
    base.paste(g, (0, 0), g)
    sharp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(sharp), GOLD + (255,))
    base.paste(sharp, (0, 0), sharp)

def crescent(d, col):
    cx, cy, r = W / 2 - 10, 230, 105
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    md.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    md.ellipse((cx - r + 48, cy - r - 18, cx + r + 48, cy + r - 18), fill=0)
    d.bitmap((0, 0), m, fill=col)
    for (sx, sy, sr) in [(W / 2 + 95, 185, 20), (W / 2 + 150, 265, 11), (W / 2 - 170, 160, 9)]:
        pts = []
        for k in range(10):
            a = -math.pi / 2 + math.pi / 5 * k
            rr = sr if k % 2 == 0 else sr * 0.42
            pts.append((sx + rr * math.cos(a), sy + rr * math.sin(a)))
        d.polygon(pts, fill=col)

def mosque(d, col):
    base_y = H - 120
    d.rectangle((0, base_y, W, H), fill=col)
    # central dome
    cx = W / 2
    d.rectangle((cx - 170, base_y - 120, cx + 170, base_y), fill=col)
    d.ellipse((cx - 150, base_y - 290, cx + 150, base_y - 40), fill=col)
    d.polygon([(cx - 6, base_y - 290), (cx + 6, base_y - 290), (cx, base_y - 345)], fill=col)
    d.ellipse((cx - 12, base_y - 318, cx + 12, base_y - 294), fill=col)
    # side domes
    for sx in (cx - 280, cx + 280):
        d.rectangle((sx - 90, base_y - 70, sx + 90, base_y), fill=col)
        d.ellipse((sx - 80, base_y - 180, sx + 80, base_y - 30), fill=col)
        d.polygon([(sx - 4, base_y - 178), (sx + 4, base_y - 178), (sx, base_y - 215)], fill=col)
    # minarets
    for mx in (110, W - 110):
        d.rectangle((mx - 22, base_y - 400, mx + 22, base_y), fill=col)
        d.rectangle((mx - 34, base_y - 300, mx + 34, base_y - 285), fill=col)
        d.rectangle((mx - 32, base_y - 410, mx + 32, base_y - 398), fill=col)
        d.polygon([(mx - 24, base_y - 410), (mx + 24, base_y - 410), (mx, base_y - 490)], fill=col)

def centered(d, y, text, f, fill, direction=None):
    kw = {"direction": direction, "language": "ur"} if direction else {}
    bb = d.textbbox((0, 0), text, font=f, **kw)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), text, font=f, fill=fill, **kw)
    return bb[3] - bb[1]

def make(brand, path):
    img = background().convert("RGBA")
    glow_draw(img, crescent, blur=18, alpha=170)
    sil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mosque(ImageDraw.Draw(sil), (5, 26, 20, 255))
    img.paste(sil, (0, 0), sil)
    d = ImageDraw.Draw(img)
    ur = font("NotoNastaliqUrdu%5Bwght%5D.ttf", 150, 700)
    tg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    centered(ImageDraw.Draw(tg), 380, "جمعہ مبارک", ur, (255, 214, 130, 160), "rtl")
    tg = tg.filter(ImageFilter.GaussianBlur(12))
    img.paste(tg, (0, 0), tg)
    d = ImageDraw.Draw(img)
    centered(d, 380, "جمعہ مبارک", ur, GOLD_L, "rtl")
    cz = font("Cinzel%5Bwght%5D.ttf", 64, 700)
    centered(d, 700, "JUMMA MUBARAK", cz, GOLD)
    d.line((W / 2 - 220, 800, W / 2 - 30, 800), fill=GOLD, width=2)
    d.line((W / 2 + 30, 800, W / 2 + 220, 800), fill=GOLD, width=2)
    d.regular_polygon((W / 2, 800, 9), 4, rotation=45, fill=GOLD)
    dua = font("NotoNastaliqUrdu%5Bwght%5D.ttf", 46, 500)
    centered(d, 830, DUA, dua, (235, 228, 210), "rtl")
    br = font("Cinzel%5Bwght%5D.ttf", 34, 600)
    centered(d, H - 92, brand.upper(), br, GOLD)
    img.convert("RGB").save(path, "JPEG", quality=92)

os.makedirs(OUT, exist_ok=True)
for slug, brand in [("gems", "Mushtari Gems"), ("trader", "Mushtari Trader"),
                    ("neki", "Mushtari Neki"), ("wafa", "Mushtari Wafa"),
                    ("perfume", "Mushtari Perfume"), ("lights", "Mushtari Fancy Lights"),
                    ("chalo_neki", "Chalo Neki Ki Taraf"), ("trading_academy", "Mushtari Trading Academy"),
                    ("afrozmerchant", "Afroz Merchant")]:
    make(brand, os.path.join(OUT, f"jumma_{slug}.jpg"))
    print("made", slug)
