"""PATHAR CLASS engine (user 2026-12-28): short teaching reels for Mushtari Gems, one class every 2 days.
Series: Heera (Diamond) Class 01-10, then Yaqoot (Ruby), Feroza, Pukhraj (Yellow Sapphire), Zamurrad (Emerald).
Original look (Mushtari black / emerald green / gold), Urdu screen text, Laksh voice (VOICE LOCK), saved music.
Every picture is DRAWN here (diamond top view, side profile, scale, loupe, lab report) - no picture credits.

usage: cd auto && python3 gem_class.py gem_class/<file>.json ../gems/class/<file>.mp4
"""
import shutil, json, math, os, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import cinema_engine as ce

W, H, FPS = 1080, 1920, 30
AUTO = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(AUTO, "assets", "fonts")
LAT = {"black": f"{FD}/NotoSans-Black.ttf", "bold": f"{FD}/NotoSans-ExtraBold.ttf", "semi": f"{FD}/NotoSans-SemiBold.ttf"}
GOLD, GOLD2, GREEN, WHITE, MUTED = (232, 196, 102), (255, 226, 140), (46, 204, 140), (255, 255, 255), (170, 190, 180)
BG1, BG2 = (6, 40, 30), (2, 8, 7)

_fc = {}
def LF(size, w="bold"):
    k = ("L", size, w)
    if k not in _fc: _fc[k] = ImageFont.truetype(LAT[w], size)
    return _fc[k]
def UF(size):
    k = ("U", size)
    if k not in _fc: _fc[k] = ImageFont.truetype(ce.NAS, size, layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]

# ------------------------------------------------------------------ mixed Urdu + Latin text
_LATIN = re.compile(r"[@A-Za-z0-9][A-Za-z0-9.\-+/%=:&'_@]*")
def _tokens(text):
    """[(word, highlighted)] ; {braces} mark highlighted words."""
    out, hl = [], False
    for part in re.split(r"([{}])", text):
        if part == "{": hl = True; continue
        if part == "}": hl = False; continue
        for w in part.split():
            if out and w in ("،", "؟", "۔", "!", ":", "?", ",", "."): out[-1] = (out[-1][0] + w, out[-1][1])
            else: out.append((w, hl))
    return out

def _is_lat(w): return bool(_LATIN.fullmatch(w.strip("()،؟!.,:")))

def _groups(words):
    """consecutive words of one script and one colour -> one run (logical order)."""
    g = []
    for w, hl in words:
        lat = _is_lat(w)
        if g and g[-1][1] == lat and g[-1][2] == hl: g[-1][0].append(w)
        else: g.append([[w], lat, hl])
    return [(" ".join(ws), lat, hl) for ws, lat, hl in g]

def _run_size(d, s, lat, size):
    if lat:
        f = LF(int(size * 0.82)); b = d.textbbox((0, 0), s, font=f); return b[2] - b[0], f
    f = UF(size); b = d.textbbox((0, 0), s, font=f, direction="rtl", language="ur"); return b[2] - b[0], f

def line_width(d, words, size):
    gs = _groups(words); gap = size * 0.28
    return sum(_run_size(d, s, lat, size)[0] for s, lat, _ in gs) + gap * (len(gs) - 1)

def wrap(d, text, size, maxw):
    lines, cur = [], []
    for t in _tokens(text):
        if cur and line_width(d, cur + [t], size) > maxw: lines.append(cur); cur = [t]
        else: cur.append(t)
    if cur: lines.append(cur)
    return lines

def draw_line(img, words, cx, y, size, color=WHITE, hl=GOLD2, rtl=True, stroke=3, alpha=255):
    """draws one line centred on cx; y = top. Runs are laid right-to-left (Urdu paragraph)."""
    d = ImageDraw.Draw(img, "RGBA"); gs = _groups(words); gap = size * 0.28
    sizes = [_run_size(d, s, lat, size) for s, lat, _ in gs]
    total = sum(w for w, _ in sizes) + gap * (len(gs) - 1)
    x = cx + total / 2  # right edge
    mid = y + size * 0.95  # visual middle line for both scripts
    for (s, lat, h), (w, f) in zip(gs, sizes):
        x -= w; col = (hl if h else color) + (alpha,)
        if lat:
            b = d.textbbox((0, 0), s, font=f); yy = mid - (b[1] + b[3]) / 2 + size * 0.06
            d.text((x - b[0], yy), s, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0, alpha))
        else:
            b = d.textbbox((0, 0), s, font=f, direction="rtl", language="ur"); yy = mid - (b[1] + b[3]) / 2
            d.text((x - b[0], yy), s, font=f, fill=col, direction="rtl", language="ur", stroke_width=stroke, stroke_fill=(0, 0, 0, alpha))
        x -= gap

def draw_text(img, text, cx, y, size, maxw=860, color=WHITE, hl=GOLD2, lh=1.75, **kw):
    d = ImageDraw.Draw(img); lines = wrap(d, text, size, maxw)
    for i, ln in enumerate(lines): draw_line(img, ln, cx, y + i * size * lh, size, color, hl, **kw)
    return len(lines) * size * lh

# ------------------------------------------------------------------ drawn pictures
def _mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
STEEL, MID, BRIGHT = (78, 92, 114), (192, 206, 226), (255, 255, 255)

def _shade(v):
    return _mix(STEEL, MID, v / 0.5) if v < 0.5 else _mix(MID, BRIGHT, (v - 0.5) / 0.5)

def _tint(rgb, t):  # t 0 = D colourless ... 1 = light yellow (about M); bright facets take more colour, no olive greys
    if t <= 0: return tuple(rgb)
    lum = (rgb[0] * 0.3 + rgb[1] * 0.59 + rgb[2] * 0.11) / 255
    return _mix(rgb, (255, 226, 120), min(1, 0.55 * t * (0.4 + 0.6 * lum)))

def diamond_top(size, phase=0.0, tint=0.0, seed=1, inclusions=0):
    """original vector round brilliant seen from the top (RGBA)."""
    S = size * 2; R = S * 0.46; c = S / 2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    P = lambda r, a: (c + r * math.cos(math.radians(a - 90)), c + r * math.sin(math.radians(a - 90)))
    T = [P(R * 0.53, 45 * k) for k in range(8)]
    St = [P(R * 0.80, 45 * k + 22.5) for k in range(8)]
    G = lambda a: P(R, a)
    facets = [("table", T)]
    for k in range(8):
        facets.append(("star", [T[k], T[(k + 1) % 8], St[k]]))
        facets.append(("kite", [T[k], St[k - 1], G(45 * k), St[k]]))
        facets.append(("ug", [St[k], G(45 * k), G(45 * k + 22.5)]))
        facets.append(("ug", [St[k], G(45 * k + 22.5), G(45 * k + 45)]))
    d.ellipse([c - R, c - R, c + R, c + R], fill=_tint((120, 135, 155), tint) + (255,))
    for i, (kind, pts) in enumerate(facets):
        ang = math.atan2(sum(p[1] for p in pts) / len(pts) - c, sum(p[0] for p in pts) / len(pts) - c)
        base = {"table": 0.80, "star": 0.62, "kite": 0.55, "ug": 0.5}[kind]
        v = base + 0.32 * math.cos(ang * 2 + phase * 2 * math.pi + rnd.random() * 2) + 0.18 * (rnd.random() - 0.5)
        v = min(1, max(0, v)); col = _shade(v)
        if kind != "table" and rnd.random() < 0.16:  # a little rainbow fire
            hue = rnd.random(); fire = [(255, 150, 170), (255, 225, 120), (140, 225, 255), (200, 170, 255), (150, 255, 200)][int(hue * 5)]
            col = _mix(_mix(col, BRIGHT, 0.4), fire, 0.30 + 0.2 * math.sin(phase * 6.28 + i))
        d.polygon(pts, fill=_tint(col, tint) + (255,))
    for kind, pts in facets:
        d.line(pts + [pts[0]], fill=(255, 255, 255, 110), width=max(2, S // 260))
    d.ellipse([c - R, c - R, c + R, c + R], outline=(235, 242, 250, 255), width=max(3, S // 140))
    for j in range(inclusions):  # tiny dark "nishaan" for the clarity loupe
        x, y = P(R * (0.15 + 0.5 * rnd.random()), rnd.random() * 360)
        r = S * (0.006 + 0.008 * rnd.random()); d.ellipse([x - r, y - r, x + r * 1.6, y + r], fill=(30, 30, 35, 230))
    im = im.resize((size, size), Image.LANCZOS)
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow); g = size * 0.47
    gd.ellipse([size / 2 - g, size / 2 - g, size / 2 + g, size / 2 + g], fill=(255, 255, 255, 70))
    out = Image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(size * 0.05)), im)
    return sparkle(out, phase, seed)

def sparkle(im, phase, seed=1, n=2):
    d = ImageDraw.Draw(im); s = im.size[0]; rnd = random.Random(seed * 7)
    for k in range(n):
        x, y = s * (0.3 + 0.4 * rnd.random()), s * (0.25 + 0.4 * rnd.random())
        a = max(0.0, math.sin((phase + k / n) * 2 * math.pi)); L = s * 0.11 * a
        if L < 2: continue
        for dx, dy in ((1, 0), (0, 1)):
            d.line([x - dx * L, y - dy * L, x + dx * L, y + dy * L], fill=(255, 255, 255, int(230 * a)), width=max(2, s // 180))
        d.ellipse([x - L * 0.12, y - L * 0.12, x + L * 0.12, y + L * 0.12], fill=(255, 255, 255, int(255 * a)))
    return im

def diamond_side(width, depth=1.0, rays=0.0):
    """side profile; depth 1 = well cut, >1 deep, <1 shallow. rays 0..1 draws light coming back up."""
    Wd = width * 2; Hh = int(Wd * 1.05); im = Image.new("RGBA", (Wd, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = Wd / 2; gy = Hh * 0.30; R = Wd * 0.46; top = gy - R * 0.32; tw = R * 0.56; apex = gy + R * 0.86 * depth
    crown = [(c - tw, top), (c + tw, top), (c + R, gy), (c - R, gy)]
    pav = [(c - R, gy), (c + R, gy), (c, apex)]
    d.polygon(crown, fill=(200, 214, 232, 255)); d.polygon(pav, fill=(120, 140, 168, 255))
    for k in range(1, 6):  # facet lines
        x = c - R + 2 * R * k / 6; d.line([(x, gy), (c, apex)], fill=(240, 246, 255, 150), width=3)
        xt = c - tw + 2 * tw * k / 6; d.line([(xt, top), (c - R + 2 * R * k / 6, gy)], fill=(255, 255, 255, 120), width=3)
    d.line(crown + [crown[0]], fill=(255, 255, 255, 255), width=5); d.line(pav + [pav[0]], fill=(255, 255, 255, 255), width=5)
    if rays > 0:  # light enters the table, bounces off both pavilion walls and comes back up
        x0 = c - tw * 0.55; y_in = top - R * 0.55
        hit1 = (c - R * 0.42, gy + R * 0.86 * depth * 0.58); hit2 = (c + R * 0.42, hit1[1]); out = (c + tw * 0.55, top - R * 0.55)
        pts = [(x0, y_in), (x0, top), hit1, hit2, (out[0], top), out]
        segs = list(zip(pts[:-1], pts[1:])); n = len(segs) * rays
        for i, (a, b) in enumerate(segs):
            f = min(1.0, max(0.0, n - i))
            if f <= 0: break
            e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            d.line([a, e], fill=(255, 226, 140, 255), width=7)
    return im.resize((width, int(Hh / 2)), Image.LANCZOS)

def rrect(d, box, r, fill=None, outline=None, width=3): d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def chip(img, cx, cy, text, size=46, fill=(10, 30, 24, 235), outline=GOLD, color=WHITE, a=1.0):
    d = ImageDraw.Draw(img, "RGBA"); f = LF(size, "bold"); b = d.textbbox((0, 0), text, font=f)
    w, h = b[2] - b[0] + size * 1.3, size * 1.7; A = int(255 * a)
    rrect(d, [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h / 2, fill=fill[:3] + (int(fill[3] * a),), outline=outline + (A,), width=4)
    d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), text, font=f, fill=color + (A,))

def paste_c(base, im, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0: im = im.resize((max(1, int(im.size[0] * scale)), max(1, int(im.size[1] * scale))), Image.LANCZOS)
    if alpha < 1.0:
        a = im.split()[3].point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    base.paste(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)), im)

def ease(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def pop(p): p = min(1, max(0, p)); return 1 + 0.12 * math.sin(p * math.pi) if p < 1 else 1.0

# ------------------------------------------------------------------ frame layers
def background():
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.42) / H) ** 2) * 1.9
    r = np.clip(r, 0, 1)[..., None]; a = np.array(BG1) * (1 - r) + np.array(BG2) * r
    im = Image.fromarray(a.astype(np.uint8)).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    for k in range(0, W, 90): d.line([(k, 0), (k, H)], fill=(255, 255, 255, 7))
    for k in range(0, H, 90): d.line([(0, k), (W, k)], fill=(255, 255, 255, 7))
    return im

def header(ep):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    icon = DIA.get(86, 0.2, 0, 3); im.alpha_composite(icon, (150, 112))
    d.text((252, 118), "MUSHTARI GEMS", font=LF(58, "black"), fill=GOLD + (255,))
    d.text((256, 186), ep.get("tag", "PATHAR CLASS"), font=LF(28, "semi"), fill=MUTED + (255,))
    d.line([(150, 236), (930, 236)], fill=GOLD + (120,), width=2)
    return im

def footer(ep):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = ep.get("footer", "WhatsApp 0325-1556666  •  mushtarigemjewller.com"); f = LF(32, "semi"); b = d.textbbox((0, 0), s, font=f)
    d.text(((W - b[2]) / 2, 1540), s, font=f, fill=MUTED + (255,))
    return im

D3 = os.path.join(os.path.dirname(AUTO), "gems", "class", "assets", "diamond3d")  # real 3D renders (tools/diamond3d.py, Blender)
D3N, D3FPS = 48, 16  # 48 frames = 45 degrees of turn = one seamless loop of the 8-fold cut; 3 s per loop

def _d3(name):
    for ext in (".webp", ".png"):
        f = os.path.join(D3, name + ext)
        if os.path.exists(f): return f
    return None

def icy(im):
    """white balance the render so a D colour stone reads icy white (fire colours stay)."""
    a = np.asarray(im).astype(np.float32); rgb = a[..., :3]
    g = np.array([0.93, 0.97, 1.12], np.float32)  # measured cast of the render was warm/olive
    a[..., :3] = np.clip(rgb * g, 0, 255); return Image.fromarray(a.astype(np.uint8), "RGBA")

def yellow(im, t):
    """colour grade a white 3D render toward a light-yellow (about M) stone; t 0..1. Bright facets keep some white sparkle."""
    a = np.asarray(im).astype(np.float32); rgb = a[..., :3] / 255
    lum = rgb.mean(-1, keepdims=True); k = np.array([1.0, 0.84, 0.40], np.float32)
    w = (t * (0.7 + 0.3 * (1 - lum ** 3)))  # highlights stay a little whiter, body takes the colour
    rgb = rgb * (1 - w + w * k) + w * 0.06 * np.array([1.0, 0.8, 0.2], np.float32) * (lum > 0.05)
    a[..., :3] = np.clip(rgb, 0, 1) * 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")

class Dia:  # cached diamonds: real 3D render frames when present, else the old vector drawing
    def __init__(self): self.c = {}; self.box = None
    def raw(self, variant, i):
        k = ("raw", variant, i)
        if k not in self.c:
            f = _d3(f"{variant}_{i:03d}"); self.c[k] = Image.open(f).convert("RGBA") if f else None
        return self.c[k]
    def get(self, size, t, tint=0.0, seed=1, inc=0):
        if _d3("top_000") is None:
            ph = round((t * 0.35) % 1 * 12) / 12; k = (size, ph, round(tint, 2), seed, inc)
            if k not in self.c: self.c[k] = diamond_top(size, ph, tint, seed, inc)
            return self.c[k]
        i = int(t * D3FPS + seed * 13) % D3N; tq = round(min(1.0, max(0.0, tint)), 1)
        k = (size, i, tq, bool(inc))
        if k in self.c: return self.c[k]
        im = icy(self.raw("top_inc" if inc else "top", i))
        if tq > 0: im = yellow(im, tq)
        if self.box is None: self.box = self.raw("top", 0).getchannel("A").getbbox()
        bw = self.box[2] - self.box[0]; S = int(round(size * 0.92 * im.size[0] / bw))  # stone fills 92% of size, like before
        im = im.resize((S, S), Image.LANCZOS)
        c = Image.new("RGBA", (size, size), (0, 0, 0, 0)); c.alpha_composite(im, ((size - S) // 2, (size - S) // 2 + int(size * 0.02)))
        glow = Image.new("RGBA", (size, size), (0, 0, 0, 0)); g = size * 0.46
        ImageDraw.Draw(glow).ellipse([size / 2 - g, size / 2 - g * 0.8, size / 2 + g, size / 2 + g * 0.8], fill=(255, 255, 255, 38))
        out = Image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(size * 0.06)), c)
        self.c[k] = sparkle(out, (i / D3N) % 1, seed, n=1)
        return self.c[k]

def zoom_inc(size, t):
    """10x loupe view: the middle of the 3D stone, magnified, with its tiny inclusions (dark crystals + a small feather)."""
    if _d3("top_000") is None: return DIA.get(size, t, 0, 5, inc=7)
    i = int(t * D3FPS + 65) % D3N; v = "top_inc" if _d3(f"top_inc_{i:03d}") else "top"
    im = icy(DIA.raw(v, i)); b = DIA.raw("top", 0).getchannel("A").getbbox(); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; r = (b[2] - b[0]) * 0.27
    z = im.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r))).resize((size, size), Image.LANCZOS)
    sp = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(sp); rnd = random.Random(5)
    drift = (i / D3N) * size * 0.06  # inclusions turn with the stone
    for k, (x, y, s_) in enumerate(((0.34, 0.40, 1.0), (0.62, 0.30, 0.7), (0.55, 0.66, 1.2), (0.30, 0.68, 0.6), (0.70, 0.55, 0.8))):
        X, Y, R = x * size + drift, y * size, size * 0.022 * s_
        pts = [(X + R * (0.7 + 0.6 * rnd.random()) * math.cos(a), Y + R * (0.5 + 0.5 * rnd.random()) * math.sin(a)) for a in [j * 0.9 for j in range(7)]]
        d.polygon(pts, fill=(18, 16, 20, 225)); d.ellipse([X - R * 0.25, Y - R * 0.45, X + R * 0.05, Y - R * 0.2], fill=(255, 255, 255, 150))
    fx, fy = 0.44 * size + drift, 0.52 * size  # small white feather
    for j in range(5): d.line([(fx, fy), (fx + size * (0.05 + 0.012 * j), fy - size * (0.03 - 0.014 * j))], fill=(235, 240, 248, 120), width=2)
    z.alpha_composite(sp.filter(ImageFilter.GaussianBlur(1.2))); return z

def side3d(width, rays=0.0, variant="side"):
    """3D profile render with the light path drawn over it; falls back to the vector profile."""
    f = _d3(f"{variant}_000")
    if f is None: return diamond_side(width, {"side_deep": 1.25, "side_shallow": 0.75}.get(variant, 1.0), rays)
    im = Image.open(f).convert("RGBA"); a = np.array(im.getchannel("A")) > 40
    ys, xs = np.nonzero(a); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    widths = a.sum(1); gy = int(np.argmax(widths)); c = (x0 + x1) / 2; R = (x1 - x0) / 2
    tw = a[y0 + 3].sum() / 2  # half table width
    im = im.crop((int(x0 - R * 0.15), int(y0 - R * 0.7), int(x1 + R * 0.15), int(y1 + R * 0.12)))
    ox, oy = x0 - R * 0.15, y0 - R * 0.7; d = ImageDraw.Draw(im)
    if rays > 0:  # light enters the table, bounces off both pavilion walls and comes back up to the eye
        top = y0 - oy; G = gy - oy; ap = y1 - oy; cx = c - ox
        hit = lambda side: (cx + side * R * 0.42, G + (ap - G) * 0.42)
        pts = [(cx - tw * 0.5, top - R * 0.6), (cx - tw * 0.5, top), hit(-1), hit(1), (cx + tw * 0.5, top), (cx + tw * 0.5, top - R * 0.6)]
        segs = list(zip(pts[:-1], pts[1:])); n = len(segs) * rays; lw = max(4, int(R / 40))
        for i, (p, q) in enumerate(segs):
            fr = min(1.0, max(0.0, n - i))
            if fr <= 0: break
            e = (p[0] + (q[0] - p[0]) * fr, p[1] + (q[1] - p[1]) * fr)
            d.line([p, e], fill=(255, 214, 110, 90), width=lw * 3); d.line([p, e], fill=(255, 236, 160, 255), width=lw)
    return im.resize((width, int(im.size[1] * width / im.size[0])), Image.LANCZOS)

DIA = Dia()

GRADES = "DEFGHIJKLMNOPQRSTUVWXYZ"

def visual(img, sc, t, d):
    """draws the scene picture in the box y 470..1180; t = seconds into scene, d = scene length."""
    L = sc["layout"]; cy = 820; p = ease(t / 0.6)
    if L == "hero":
        paste_c(img, DIA.get(560, t, sc.get("tint", 0), sc.get("seed", 1)), W / 2, cy, 0.9 + 0.1 * p, p)
    elif L == "chips":
        items = sc["items"]; paste_c(img, DIA.get(300, t, 0, 2), W / 2, cy, 0.9 + 0.1 * p, p)
        dd = ImageDraw.Draw(img, "RGBA"); f = LF(64, "black"); b = dd.textbbox((0, 0), sc.get("center", "4C"), font=f)
        rrect(dd, [W / 2 - 70, cy + 150, W / 2 + 70, cy + 230], 40, fill=(10, 30, 24, 240), outline=GOLD + (255,), width=4)
        dd.text((W / 2 - (b[0] + b[2]) / 2, cy + 190 - (b[1] + b[3]) / 2), sc.get("center", "4C"), font=f, fill=GOLD2 + (255,))
        pos = [(290, cy - 230), (790, cy - 230), (290, cy + 90), (790, cy + 90), (540, cy - 330), (540, cy + 330)]
        step = max(0.35, (d - 0.8) / max(1, len(items)))
        for i, s in enumerate(items):
            q = (t - 0.4 - i * step) / 0.35
            if q > 0: chip(img, *pos[i], s, 46, a=min(1, q))
    elif L == "colour":
        g0, g1 = sc.get("range", "D-M").split("-"); n = GRADES.index(g1) - GRADES.index(g0) + 1
        prog = ease((t - 0.3) / max(0.5, d - 1.0)); tint = prog * sc.get("max_tint", 1.0)
        paste_c(img, DIA.get(420, t, round(tint * 10) / 10, 4), W / 2, cy - 70, 1, p)
        dd = ImageDraw.Draw(img, "RGBA"); x0, x1, by = 150, 930, cy + 230
        for i in range(n):
            x = x0 + (x1 - x0) * i / (n - 1); c = _tint((245, 248, 255), i / (n - 1) * sc.get("max_tint", 1.0))
            dd.ellipse([x - 26, by - 26, x + 26, by + 26], fill=c + (255,), outline=(255, 255, 255, 120), width=2)
            f = LF(30, "bold"); s = GRADES[GRADES.index(g0) + i]; b = dd.textbbox((0, 0), s, font=f)
            dd.text((x - (b[0] + b[2]) / 2, by + 44), s, font=f, fill=WHITE + (255,))
        px = x0 + (x1 - x0) * prog; dd.polygon([(px - 18, by - 52), (px + 18, by - 52), (px, by - 30)], fill=GOLD2 + (255,))
        for lab, a_, b_ in sc.get("bands", []):
            xa = x0 + (x1 - x0) * (GRADES.index(a_) - GRADES.index(g0)) / (n - 1); xb = x0 + (x1 - x0) * (GRADES.index(b_) - GRADES.index(g0)) / (n - 1)
            dd.line([(xa - 20, by + 104), (xb + 20, by + 104)], fill=GREEN + (255,), width=4)
    elif L == "loupe":
        paste_c(img, DIA.get(300, t, 0, 5), 330, cy + 120, 1, p)
        z = zoom_inc(440, t); m = Image.new("L", z.size, 0); ImageDraw.Draw(m).ellipse([0, 0, z.size[0], z.size[1]], fill=255)
        lens = Image.new("RGBA", z.size, (8, 22, 18, 255)); lens.alpha_composite(z); lens.putalpha(m)
        lx, ly = 680, cy - 90; q = ease((t - 0.3) / 0.6); paste_c(img, lens, lx, ly, 0.6 + 0.4 * q, q)
        dd = ImageDraw.Draw(img, "RGBA"); r = 220 * (0.6 + 0.4 * q)
        dd.ellipse([lx - r - 8, ly - r - 8, lx + r + 8, ly + r + 8], outline=GOLD + (int(255 * q),), width=14)
        dd.line([(lx - r * 0.72, ly + r * 0.72), (lx - r * 1.25, ly + r * 1.25)], fill=GOLD + (int(255 * q),), width=30)
        chip(img, lx + 130, ly + 250, "10x", 40, a=q)
    elif L == "profile":
        var = {1.0: "side"}.get(sc.get("depth", 1.0), "side_deep" if sc.get("depth", 1.0) > 1 else "side_shallow"); paste_c(img, side3d(700, ease((t - 0.5) / 1.6), var), W / 2, cy, 1, p)
    elif L == "scale":  # optional "ct": the value the scale reads (default 1.00)
        dd = ImageDraw.Draw(img, "RGBA"); a = int(255 * p)
        rrect(dd, [250, cy + 40, 830, cy + 300], 40, fill=(22, 30, 34, a), outline=GOLD + (a,), width=5)
        rrect(dd, [330, cy - 10, 750, cy + 40], 18, fill=(60, 70, 78, a))
        rrect(dd, [330, cy + 110, 750, cy + 250], 18, fill=(12, 40, 26, a), outline=GREEN + (a,), width=3)
        val = sc.get("ct", 1.0) * min(1.0, ease((t - 0.4) / 1.2)); s = f"{val:.2f} ct"; f = LF(84, "black"); b = dd.textbbox((0, 0), s, font=f)
        dd.text((W / 2 - (b[0] + b[2]) / 2, cy + 180 - (b[1] + b[3]) / 2), s, font=f, fill=GREEN + (a,))
        drop = ease((t - 0.1) / 0.5); paste_c(img, DIA.get(260, t, 0, 6), W / 2, cy - 280 + 160 * drop, 1, p)
        if t > 1.6: chip(img, W / 2, cy + 400, sc.get("note", "1 ct = 0.2 g = 200 mg"), 44, a=min(1, (t - 1.6) / 0.4))
    elif L == "report":
        a = p; dd = ImageDraw.Draw(img, "RGBA"); x0, y0, x1, y1 = 220, cy - 330, 860, cy + 330; A = int(255 * a)
        rrect(dd, [x0, y0, x1, y1], 30, fill=(248, 246, 238, A), outline=GOLD + (A,), width=6)
        dd.rectangle([x0 + 6, y0 + 6, x1 - 6, y0 + 110], fill=(12, 48, 36, A))
        f = LF(48, "black"); s = "LAB REPORT"; b = dd.textbbox((0, 0), s, font=f)
        dd.text((W / 2 - (b[0] + b[2]) / 2, y0 + 58 - (b[1] + b[3]) / 2), s, font=f, fill=GOLD2 + (A,))
        for i, (k, v) in enumerate(sc.get("rows", [])):
            q = (t - 0.5 - i * 0.35) / 0.3
            if q <= 0: continue
            yy = y0 + 160 + i * 100; qa = int(A * min(1, q))
            dd.text((x0 + 50, yy), k, font=LF(40, "semi"), fill=(60, 70, 66, qa))
            fv = LF(44, "black"); bv = dd.textbbox((0, 0), v, font=fv); dd.text((x1 - 50 - bv[2], yy - 2), v, font=fv, fill=(10, 60, 40, qa))
            dd.line([(x0 + 50, yy + 70), (x1 - 50, yy + 70)], fill=(200, 196, 180, qa), width=2)
        s = sc.get("note", "");
        if s: fs = LF(28, "semi"); bs = dd.textbbox((0, 0), s, font=fs); dd.text((W / 2 - bs[2] / 2, y1 - 60), s, font=fs, fill=(120, 120, 110, A))
    elif L == "compare":
        sz = sc.get("sizes", [400, 330]); xs = [300, 780]
        for i, s in enumerate(sz):
            q = ease((t - 0.2 - i * 0.3) / 0.5); paste_c(img, DIA.get(s, t, sc.get("tints", [0, 0])[i], 7 + i), xs[i], cy - 40, 1, q)
            lab = sc.get("labels", ["1", "2"])[i]
            if q > 0: chip(img, xs[i], cy + 250, lab, 44, a=q)
        if sc.get("mark") and t > 0.9:
            dd = ImageDraw.Draw(img, "RGBA"); f = LF(120, "black"); b = dd.textbbox((0, 0), sc["mark"], font=f)
            dd.text((W / 2 - (b[0] + b[2]) / 2, cy - 60 - (b[1] + b[3]) / 2), sc["mark"], font=f, fill=GOLD2 + (int(255 * min(1, (t - 0.9) / 0.3)),))
    elif L == "outro":
        paste_c(img, DIA.get(340, t, 0, 9), W / 2, cy - 120, 1, p)
        for i, s in enumerate(sc.get("lines", [])):
            q = (t - 0.4 - i * 0.4) / 0.3
            if q > 0: chip(img, W / 2, cy + 170 + i * 120, s, 44, a=min(1, q))

def frame(bg, hdr, ftr, ep, sc, t, d, gt):
    img = bg.copy(); dd = ImageDraw.Draw(img, "RGBA"); rnd = random.Random(int(gt * 4))
    for k in range(18):  # slow gold dust
        x = (k * 173 + gt * 12 * (1 + k % 3)) % W; y = (k * 311 - gt * 20 * (1 + k % 2)) % H; a = int(60 + 60 * math.sin(gt * 2 + k))
        dd.ellipse([x - 3, y - 3, x + 3, y + 3], fill=GOLD2 + (max(0, a),))
    img.paste(hdr, (0, 0), hdr); img.paste(ftr, (0, 0), ftr)
    pa = ease(t / 0.45)
    if sc.get("num"):
        chip(img, W / 2, 300, sc["num"], 40, fill=(12, 48, 36, 255), outline=GREEN, color=GREEN, a=pa)
    draw_text(img, sc["title"], W / 2, 330 if sc.get("num") else 290, 62, 900, GOLD2, GREEN, lh=1.6, alpha=int(255 * pa))
    visual(img, sc, t, d)
    if sc.get("cap"):
        pc = ease((t - 0.25) / 0.45)
        if pc > 0: draw_text(img, sc["cap"], W / 2, 1290, 52, 820, WHITE, GOLD2, lh=1.65, alpha=int(255 * pc))
    return img

# ------------------------------------------------------------------ TALAFFUZ ENGINE (user 2026-12-28)
TDICT = json.load(open(os.path.join(AUTO, "talaffuz_dict.json"), encoding="utf-8"))
WPY = os.environ.get("TALAFFUZ_PY", "/tmp/claude-0/s/466858583335/scratchpad/ov-venv/bin/python")

def lint_bol(sc):
    """every voiced line needs a Devanagari 'bol' (Urdu sounds); dictionary words of the Urdu line must be in it."""
    bol = sc.get("bol", "")
    if not bol: raise SystemExit(f"TALAFFUZ: scene without 'bol' (Devanagari): {sc['say'][:40]}")
    bare = bol
    for w in TDICT.get("latin_ok", []): bare = re.sub(rf"\b{re.escape(w)}\b", "", bare)   # e.g. "Gems" stays English (user 2026-12-30)
    if re.search(r"[\u0600-\u06FFA-Za-z]", bare): raise SystemExit(f"TALAFFUZ: 'bol' must be only Devanagari: {bol[:50]}")
    miss = [d for u, d in TDICT["bol"].items() if re.search(rf"(?<![\w\u0600-\u06FF]){re.escape(u)}(?![\w\u0600-\u06FF])", sc["say"]) and d.split(",")[0] not in bol]
    if miss: raise SystemExit(f"TALAFFUZ: 'bol' is missing {miss} for: {sc['say'][:50]}")

def make_voices(ep, name, cache, tries=3):
    """voice every line from its Devanagari bol, LISTEN to it, remake wrong lines (max 3 takes), keep the best take."""
    vname = ep.get("voice", ce.LOCKED_VOICE); n = len(ep["scenes"])
    for sc in ep["scenes"]: lint_bol(sc)
    files = [os.path.join(cache, f"v{i}.mp3") for i in range(n)]
    done = {}; takes = {i: [] for i in range(n)}; memo_f = os.path.join(cache, "talaffuz.json")
    memo = json.load(open(memo_f, encoding="utf-8")) if os.path.exists(memo_f) else {}
    for rnd in range(tries):
        todo = [i for i in range(n) if i not in done]
        if not todo: break
        jobs = []
        for i in todo:
            ce.voice(ep["scenes"][i]["bol"], files[i], vname)
            sig = f"{os.path.getsize(files[i])}|{ep['scenes'][i]['bol']}"
            if memo.get(files[i], {}).get("sig") == sig: continue
            key = [k for k in TDICT["key"] if k in ep["scenes"][i]["bol"]]
            jobs.append({"mp3": files[i], "bol": ep["scenes"][i]["bol"], "key": key, "sig": sig})
        if jobs:
            jf, rf = os.path.join(cache, "tjobs.json"), os.path.join(cache, "tres.json")
            json.dump(jobs, open(jf, "w", encoding="utf-8"), ensure_ascii=False)
            r = subprocess.run([WPY, "-I", os.path.join(AUTO, "tools", "talaffuz.py"), jf, rf])
            if r.returncode != 0: raise SystemExit("TALAFFUZ: listening engine failed")
            for j, res in zip(jobs, json.load(open(rf, encoding="utf-8"))):
                res["sig"] = j["sig"]; memo[j["mp3"]] = res
            json.dump(memo, open(memo_f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for i in todo:
            res = memo[files[i]]
            if res["ok"]: done[i] = res; continue
            keep = files[i][:-4] + f".t{rnd}.mp3"; shutil.copy(files[i], keep); takes[i].append((res["score"], keep, res))
            ce.log(f"  talaffuz: line {i + 1} take {rnd + 1} wrong {[b['word'] for b in res['bad']]} -> naya take")
            if rnd < tries - 1:
                for x in (files[i], files[i] + ".key"):
                    if os.path.exists(x): os.remove(x)
                memo.pop(files[i], None)
    bad = []
    for i in range(n):
        if i in done: continue
        sc_, keep, res = max(takes[i], key=lambda t: t[0])
        shutil.copy(keep, files[i]); memo[files[i]] = dict(res, sig=f"{os.path.getsize(files[i])}|{ep['scenes'][i]['bol']}"); bad.append((i + 1, res))
    json.dump(memo, open(memo_f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rep = {"lines": [{"n": i + 1, "bol": ep["scenes"][i]["bol"], "score": memo[files[i]]["score"], "ok": memo[files[i]]["ok"],
                      "bad": memo[files[i]]["bad"]} for i in range(n)]}
    os.makedirs(os.path.join(AUTO, "talaffuz"), exist_ok=True)
    json.dump(rep, open(os.path.join(AUTO, "talaffuz", f"{name}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if bad and os.environ.get("TALAFFUZ_ALLOW") != "1":
        raise SystemExit("TALAFFUZ: BLOCKED " + "; ".join(f"line {k}: {[b['word'] for b in r['bad']]}" for k, r in bad))
    ce.log("TALAFFUZ: OK, har line sun kar check ho gayi")
    return files

# ------------------------------------------------------------------ main
def main(epf, outf):
    ep = json.load(open(epf, encoding="utf-8")); ce.ensure_fonts()
    name = os.path.splitext(os.path.basename(epf))[0]; cache = os.path.join(AUTO, "cache", f"class-{name}"); os.makedirs(cache, exist_ok=True)
    files = make_voices(ep, name, cache)
    files = ce.fit_voices(files, ep.get("length", [30, 75])[1] - 0.4 * len(files) - 0.6)
    durs = [ce.dur(f) + 0.45 for f in files]; durs[-1] += 0.6; total = sum(durs)
    lo, hi = ep.get("length", [30, 75]); ce.log(f"voice {total:.1f}s", "LENGTH OK" if lo <= total <= hi else f"LENGTH OUT {lo}-{hi}")
    # voice track
    lst = os.path.join(cache, "list.txt"); parts = []
    for i, (f, dsc) in enumerate(zip(files, durs)):
        p = os.path.join(cache, f"pad{i}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-af", f"apad=whole_dur={dsc:.3f}", "-ar", "44100", "-ac", "2", p], check=True); parts.append(p)
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    vo = os.path.join(cache, "voice.wav"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vo], check=True)
    mus = ce.music(ep.get("music", "calm"), total)
    # frames
    bg, hdr, ftr = background(), header(ep), footer(ep); silent = os.path.join(cache, "video.mp4")
    pr = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    gt = 0.0
    for sc, dsc in zip(ep["scenes"], durs):
        for k in range(int(round(dsc * FPS))):
            t = k / FPS; im = frame(bg, hdr, ftr, ep, sc, t, dsc, gt + t)
            out = dsc - t
            if out < 0.2:  # quick fade to the next card
                im = Image.blend(im, bg, (0.2 - out) / 0.2 * 0.6)
            pr.stdin.write(im.convert("RGB").tobytes())
        gt += dsc
    pr.stdin.close(); pr.wait()
    os.makedirs(os.path.dirname(os.path.abspath(outf)), exist_ok=True)
    mv = ep.get("music_volume", 0.13)
    if mus:
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", vo, "-stream_loop", "-1", "-i", mus, "-filter_complex",
               f"[2:a]volume={mv},afade=t=out:st={max(0, total - 1.5):.2f}:d=1.5[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]",
               "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", outf]
    else:
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", vo, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", outf]
    subprocess.run(cmd, check=True)
    ce.log(f"OK {outf} {ce.dur(outf):.1f}s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
