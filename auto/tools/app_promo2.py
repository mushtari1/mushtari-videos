"""App promo v2 (owner 2026-12-30: "9 game wali wapsi new promo banoe ache graphic ke sath").
Same voice and order as app_promo.py, far stronger motion graphics, everything drawn in code (PIL + numpy + ffmpeg):
  * games (layout "game"): FULL-BLEED gameplay, slow push-in + drift, speed-ramp punch on the cut, film grade, vignette, grain
  * apps  (layout "phone"): the phone floats in 3D (perspective tilt easing flat), gold rim light, glow, shadow, floor
    reflection, on an animated gradient + light streaks + perspective floor grid
  * every section: kinetic "#N" slam with overshoot + glow + sparks, camera shake on the music hit, light sweep + flash
    between sections, gold-gradient app name with a glint, typed tag line, FREE badge pop, progress dots
  * intro: the 9 icons fly in and lock into a 3x3 grid, "N APPS" counter ticks up, "Bilkul FREE"
  * outro: all icons, big pulsing "mushtaritrader.com", "Abhi download karein"
Voice: the EXISTING approved files only (voice_dir/v<k>.mp3, checked against v<k>.mp3.key). This tool never makes voice.
Music: tools/action_music.py (original, a hit on every section start), ducked under the voice like app_promo.py --audio-only.
Frames are piped straight into ffmpeg: no frame dump on disk.

Script JSON (lines in order, intro first, outro last):
  "voice_dir": "auto/cache/APP9"                (default auto/cache/<id>)
  line: "clip": "clips/app_promo/fight.mp4"   (a path from the repo root, or a bare name -> clips/app_promo/<name>.mp4)
        "icon": "fight"                        (clips/app_promo/icon-<name>.png, or a path)
        "layout": "game" | "phone"             (default: phone)
Usage: cd auto && python3 tools/app_promo2.py ../promo/APP9B-mushtari-apps.json ../promo/APP9B-mushtari-apps.mp4 [--draft] [--only 0,5,10]
  --draft  fast x264 preset (look only)      --only  render just these sections, no sound (quick look)"""
import json, math, os, random, subprocess, sys, tempfile
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REPO = os.path.dirname(AUTO)
CL = os.path.join(REPO, "clips", "app_promo"); FD = os.path.join(AUTO, "assets", "fonts")
W, H, FPS = 1080, 1920, 30
GOLD, GOLD_HI, AMBER, WHITE, GREEN, INK = (236, 192, 96), (255, 236, 180), (170, 108, 28), (248, 246, 240), (37, 211, 102), (18, 13, 4)
TOP, BOT = 220, H - 300          # safe area: essential text only between these
SCRATCH = os.environ.get("PROMO2_TMP", "/tmp/claude-0/s/466858583335/scratchpad/promo2/work")

@lru_cache(None)
def F(name, size): return ImageFont.truetype(os.path.join(FD, name), int(size))
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3                      # ease out cubic
def eback(x, s=1.9): x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)   # ease out with overshoot
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

# ---------------------------------------------------------------- sprites
def text_mask(text, font, pad):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); l, t, r, b = d.textbbox((0, 0), text, font=font)
    m = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0); ImageDraw.Draw(m).text((pad - l, pad - t), text, font=font, fill=255)
    return m

def vgrad(w, h, stops):
    """vertical gradient RGB image; stops [(pos 0..1, (r,g,b)), ...]"""
    y = np.linspace(0, 1, h)[:, None]; ps = [p for p, _ in stops]
    col = np.stack([np.interp(y[:, 0], ps, [c[i] for _, c in stops]) for i in range(3)], 1)
    return Image.fromarray(np.repeat(col[:, None, :], w, 1).astype(np.uint8))

GOLD_STOPS = [(0, (255, 246, 205)), (0.42, (246, 204, 104)), (0.55, (222, 168, 62)), (1, (150, 92, 20))]

def fancy_text(text, font, fill="gold", glow=(255, 184, 60), glow_r=16, glow_a=0.6, shadow=0.75, stroke=0, edge=3, edge_col=(46, 26, 4)):
    pad = glow_r * 2 + 12; m = text_mask(text, font, pad); w, h = m.size
    if stroke: m = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * shadow)); s2 = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        s2.paste((0, 0, 0, 255), (0, 7), sh); out = Image.alpha_composite(out, s2)
    if glow:
        g = m.filter(ImageFilter.GaussianBlur(glow_r)).point(lambda v: int(min(255, v * 1.6) * glow_a))
        gl = Image.new("RGBA", (w, h), glow + (0,)); gl.putalpha(g); out = Image.alpha_composite(out, gl)
    if edge:
        em = m.filter(ImageFilter.MaxFilter(edge * 2 + 1)); el = Image.new("RGBA", (w, h), edge_col + (0,)); el.putalpha(em); out = Image.alpha_composite(out, el)
    body = (vgrad(w, h, [(0, c) for c in [fill]] * 2) if isinstance(fill, tuple) else
            vgrad(w, h, [(clamp((p * (h - 2 * pad) + pad) / h), c) for p, c in GOLD_STOPS])).convert("RGBA")
    body.putalpha(m); out = Image.alpha_composite(out, body)
    out.info["pad"] = pad
    return out

def pill(text, font, fill, fg, padx=34, pady=14, outline=None, r=None):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); l, t, rr, b = d.textbbox((0, 0), text, font=font)
    w, h = rr - l + 2 * padx, b - t + 2 * pady; g = 22
    im = Image.new("RGBA", (w + 2 * g, h + 2 * g), (0, 0, 0, 0)); m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([g, g, g + w, g + h], r or h // 2, fill=255)
    gl = Image.new("RGBA", im.size, fill + (0,)); gl.putalpha(m.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.7)))
    im = Image.alpha_composite(im, gl); d = ImageDraw.Draw(im)
    d.rounded_rectangle([g, g, g + w, g + h], r or h // 2, fill=fill + (255,), outline=outline, width=4 if outline else 0)
    d.text((g + padx - l, g + pady - t), text, font=font, fill=fg)
    return im

def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], r, fill=255)
    im = im.convert("RGBA"); im.putalpha(m); return im

def icon_path(k): return k if k.endswith(".png") else os.path.join(CL, f"icon-{k}.png")

@lru_cache(None)
def icon_sprite(k, size):
    """app icon, rounded, gold rim, soft glow; returned RGBA has margin g on every side"""
    g = 26; ic = rounded(Image.open(icon_path(k)).convert("RGB").resize((size, size), Image.LANCZOS), int(size * 0.22))
    im = Image.new("RGBA", (size + 2 * g, size + 2 * g), (0, 0, 0, 0)); m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([g - 5, g - 5, g + size + 5, g + size + 5], int(size * 0.25), fill=255)
    gl = Image.new("RGBA", im.size, (255, 180, 60, 0)); gl.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.65)))
    im = Image.alpha_composite(im, gl); d = ImageDraw.Draw(im)
    d.rounded_rectangle([g - 5, g - 5, g + size + 5, g + size + 5], int(size * 0.25), fill=(20, 15, 6, 255), outline=GOLD + (255,), width=4)
    im.alpha_composite(ic, (g, g)); return im

def put(img, spr, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    """paste an RGBA sprite centred at (cx, cy) onto an RGB frame"""
    if alpha <= 0.01 or scale <= 0.01: return
    if abs(scale - 1) > 0.005: spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.2: spr = spr.rotate(rot, Image.BILINEAR, expand=True)
    if alpha < 0.99: a = spr.getchannel("A").point(lambda v: int(v * alpha)); spr = spr.copy(); spr.putalpha(a)
    img.paste(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)), spr)

# ---------------------------------------------------------------- shared layers
class FX:
    def __init__(self):
        rng = np.random.default_rng(7)
        self.black = Image.new("RGB", (W, H), (0, 0, 0)); self.warm = Image.new("RGB", (W, H), (255, 236, 190))
        self.goldc = Image.new("RGB", (W, H), (255, 206, 110)); self.white = Image.new("RGB", (W, H), (255, 250, 240))
        # diagonal light band, cropped at an offset each frame (light sweep between sections)
        x = np.arange(3 * W)[None, :]; y = np.arange(H)[:, None]; c = 1.5 * W + (y - H / 2) * 0.42
        self.band = Image.fromarray((255 * np.exp(-((x - c) / 120.0) ** 2) + 120 * np.exp(-((x - c) / 420.0) ** 2)).clip(0, 255).astype(np.uint8))
        # light streaks for the app background (scrolls upwards)
        st = Image.new("L", (W, 2 * H), 0); d = ImageDraw.Draw(st)
        for _ in range(46):
            x0 = rng.uniform(-600, W); y0 = rng.uniform(0, 2 * H); L = rng.uniform(300, 1100); a = int(rng.uniform(25, 95))
            d.line([(x0, y0), (x0 + L * 0.55, y0 - L)], fill=a, width=int(rng.choice([2, 2, 3, 5])))
        self.streak = st.filter(ImageFilter.GaussianBlur(2.2))
        # film grain (mono), a few frames reused
        self.grain = [Image.fromarray(np.clip(128 + rng.normal(0, 7, (H, W)), 0, 255).astype(np.uint8)).convert("RGB") for _ in range(4)]
        # game grade: S-curve, warm highlights, teal-ish shadows
        v = np.linspace(0, 1, 256); s = 0.55 * (0.5 - 0.5 * np.cos(np.pi * v)) + 0.45 * v
        r = np.clip(s * 1.05 + 0.01, 0, 1); g = np.clip(s * 1.0 + 0.012 * (1 - s), 0, 1); b = np.clip(s * 0.93 + 0.05 * (1 - s) ** 2, 0, 1)
        self.lut = [int(255 * q) for q in np.concatenate([r, g, b])]
        # game darkening: vignette + strong top gradient behind the titles + soft bottom
        yy, xx = np.mgrid[0:H, 0:W]; rr = np.hypot((xx - W / 2) / (W * 0.62), (yy - H * 0.55) / (H * 0.6))
        vig = np.clip((rr - 0.55) / 0.75, 0, 1) ** 1.6 * 0.85
        top = np.clip(1 - (yy - 180) / 640.0, 0, 1) ** 1.2 * 0.8 + np.clip(1 - yy / 330.0, 0, 1) * 0.3; bot = np.clip((yy - 1600) / 320.0, 0, 1) * 0.45
        self.gamemask = Image.fromarray((255 * np.clip(np.maximum(np.maximum(vig, top), bot), 0, 0.92)).astype(np.uint8))
        self.dust = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 40), rng.uniform(1.5, 4), rng.uniform(40, 130), rng.uniform(0, 6.28)) for _ in range(55)]

    def sweep(self, img, p, strength=0.85):
        """p: -1 (band left of the screen) .. 1 (band right of it)"""
        off = int(1.5 * W - (W / 2 + p * (W / 2 + 700)))
        m = self.band.crop((off, 0, off + W, H)).point(lambda v: int(v * strength))
        return Image.composite(self.warm, img, m)

    def dust_on(self, mask_draw, t):
        for x, y, sp, r, a, ph in self.dust:
            yy = (y - sp * t) % H; xx = x + 14 * math.sin(t * 0.7 + ph)
            mask_draw.ellipse([xx - r, yy - r, xx + r, yy + r], fill=int(a * (0.6 + 0.4 * math.sin(t * 2 + ph))))

class Sparks:
    def __init__(self, seed): self.rng = random.Random(seed); self.p = []
    def burst(self, t0, x, y, n=36, speed=900, spread=math.pi * 2, up=0.0):
        for _ in range(n):
            a = self.rng.uniform(0, spread) + up - spread / 2; v = self.rng.uniform(0.25, 1) * speed
            self.p.append((t0, x, y, math.cos(a) * v, math.sin(a) * v, self.rng.uniform(0.45, 1.1), self.rng.uniform(2, 5)))
    def draw(self, d, t):
        any_ = False
        for t0, x, y, vx, vy, life, w in self.p:
            k = t - t0
            if k < 0 or k > life: continue
            any_ = True; drag = (1 - math.exp(-2.2 * k)) / 2.2; px, py = x + vx * drag, y + vy * drag + 520 * k * k
            tx, ty = px - vx * 0.035 * math.exp(-2.2 * k), py - vy * 0.035 * math.exp(-2.2 * k)
            a = int(255 * (1 - k / life) ** 1.3); d.line([(tx, ty), (px, py)], fill=a, width=int(w)); d.ellipse([px - w, py - w, px + w, py + w], fill=a)
        return any_

# ---------------------------------------------------------------- clip reader (sequential, monotonic time)
class Clip:
    def __init__(self, path, w, h, crop_cover=False):
        self.path, self.w, self.h = path, w, h; self.len = dur(path); self.i = -1; self.cur = None
        vf = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=bicubic,crop={w}:{h}" if crop_cover else f"scale={w}:{h}:flags=bicubic"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", vf + f",fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    def at(self, ct):
        want = int(ct * FPS)
        while self.i < want:
            b = self.p.stdout.read(self.w * self.h * 3)
            if len(b) < self.w * self.h * 3: break
            self.cur = b; self.i += 1
        return Image.frombuffer("RGB", (self.w, self.h), self.cur, "raw", "RGB", 0, 1)
    def close(self): self.p.kill(); self.p.wait()

def clip_time(t, d, length, ramp):
    """speed ramp: fast at the cut, settling to 1x; scaled down so it never runs past the clip's end"""
    base = (t + 0.7 * (1 - math.exp(-t / 0.22))) if ramp else t
    end = (d + 0.7) if ramp else d
    return base * min(1.0, (length - 0.12) / end)

# ---------------------------------------------------------------- perspective
def persp_coeffs(dst, src):
    A, B = [], []
    for (X, Y), (u, v) in zip(dst, src):
        A.append([X, Y, 1, 0, 0, 0, -u * X, -u * Y]); B.append(u)
        A.append([0, 0, 0, X, Y, 1, -v * X, -v * Y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def warp(im, ry, rx, scale, f=2300.0):
    """rotate a flat card about its centre (ry around the vertical axis, rx around the horizontal), project, return (img, x0, y0)"""
    w, h = im.size; pts = []
    for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        x1, z1 = x * math.cos(ry), x * math.sin(ry); y2, z2 = y * math.cos(rx) - z1 * math.sin(rx), y * math.sin(rx) + z1 * math.cos(rx)
        s = f / (f + z2) * scale; pts.append((x1 * s, y2 * s))
    x0, y0 = math.floor(min(p[0] for p in pts)), math.floor(min(p[1] for p in pts))
    x1, y1 = math.ceil(max(p[0] for p in pts)), math.ceil(max(p[1] for p in pts))
    dst = [(px - x0, py - y0) for px, py in pts]; src = [(0, 0), (w, 0), (w, h), (0, h)]
    return im.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, persp_coeffs(dst, src), Image.BILINEAR), x0, y0

# ---------------------------------------------------------------- section renderers
PH_H = 960; BZ = 14; SC_H = PH_H - 2 * BZ; SC_W = int(round(SC_H * 540 / 1100)) // 2 * 2; PH_W = SC_W + 2 * BZ; PH_CY = 1228

def phone_template():
    im = Image.new("RGBA", (PH_W, PH_H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, PH_W - 1, PH_H - 1], 62, fill=(14, 14, 16, 255))
    d.rounded_rectangle([0, 0, PH_W - 1, PH_H - 1], 62, outline=GOLD + (255,), width=4)
    # rim light: brighter cream on the upper-left edge
    rim = Image.new("L", im.size, 0); ImageDraw.Draw(rim).rounded_rectangle([1, 1, PH_W - 2, PH_H - 2], 61, outline=255, width=3)
    yy, xx = np.mgrid[0:PH_H, 0:PH_W]; gm = Image.fromarray((255 * np.clip(1.2 - (xx / PH_W + yy / PH_H) * 1.1, 0, 1)).astype(np.uint8))
    hi = Image.new("RGBA", im.size, GOLD_HI + (0,)); hi.putalpha(ImageChops.multiply(rim, gm)); im = Image.alpha_composite(im, hi)
    sm = Image.new("L", (SC_W, SC_H), 0); ImageDraw.Draw(sm).rounded_rectangle([0, 0, SC_W - 1, SC_H - 1], 48, fill=255)
    # glass: one soft static highlight + a band that sweeps once
    x = np.arange(3 * PH_W)[None, :]; y = np.arange(PH_H)[:, None]; c = 1.5 * PH_W + (y - PH_H / 2) * -0.55
    band = (np.exp(-((x - c) / 60.0) ** 2) * 70 + np.exp(-((x - c) / 200.0) ** 2) * 25).astype(np.uint8)
    return im, sm, Image.fromarray(band), im.getchannel("A")

class Ctx:
    def __init__(self, ep, n_apps):
        self.fx = FX(); self.n = n_apps; self.icons = [s["icon"] for s in ep["lines"] if "clip" in s]
        self.phone, self.smask, self.glass, self.palpha = phone_template()
        g = Image.new("L", (PH_W, 300), 0); ga = np.linspace(0.30, 0, 300)[:, None] ** 1.3
        self.refl_grad = Image.fromarray((255 * np.repeat(ga, PH_W, 1)).astype(np.uint8))
        self.kicker = fancy_text("MUSHTARI  APPLICATIONS", F("NotoSans-ExtraBold.ttf", 30), fill=GOLD, glow=None, shadow=0.6)
        self.free = pill("FREE", F("NotoSans-Black.ttf", 50), GREEN, (255, 255, 255), padx=30, pady=12).rotate(-7, Image.BICUBIC, expand=True)

def app_bg(fx, t, accent, seed):
    """animated dark gradient with moving colour blobs, streaks, a perspective floor grid"""
    w, h = 108, 192; yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    base = np.stack([7 + 5 * yy, 8 + 3 * yy, 18 - 10 * yy], -1)
    def blob(cx, cy, r, col): return np.exp(-(((xx - cx) ** 2) / r ** 2 + ((yy - cy) * 0.56) ** 2 / r ** 2))[..., None] * np.array(col)
    ph = seed * 1.7
    base = base + blob(0.25 + 0.18 * math.sin(t * 0.45 + ph), 0.22 + 0.06 * math.cos(t * 0.5), 0.36, (88, 60, 16))
    base = base + blob(0.8 + 0.12 * math.cos(t * 0.38 + ph), 0.62 + 0.1 * math.sin(t * 0.4 + ph), 0.42, tuple(c * 0.75 for c in accent))
    base = base + blob(0.5, 0.97, 0.5, (34, 22, 6))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    off = int((t * 260 + seed * 300) % H); im = Image.composite(fx.goldc, im, fx.streak.crop((0, off, W, off + H)).point(lambda v: int(v * 0.55)))
    d = ImageDraw.Draw(im); hz = 1540
    for k in range(14):
        p = ((k + (t * 0.9) % 1) / 14) ** 2; y = hz + (H - hz) * p
        d.line([(0, y), (W, y)], fill=(int(40 + 70 * p), int(30 + 50 * p), int(10 + 16 * p)), width=2)
    for k in range(-9, 10):
        d.line([(W / 2 + k * 30, hz), (W / 2 + k * 260, H)], fill=(70, 52, 18), width=2)
    return im

def title_block(ctx, s, num, t, d, img, sp_draw, sparks, shake):
    """kicker + progress dots, #N slam, icon, FREE badge, gold name with glint, typed tag. sp_draw: L mask for sparks/glow."""
    fx = ctx.fx; sx, sy = shake; fade = 1 - eo((t - (d - 0.16)) / 0.16)
    put(img, ctx.kicker, 64 + ctx.kicker.width / 2 - ctx.kicker.info["pad"] + sx * 0.3, 246 + sy * 0.3, alpha=eo(t / 0.3) * fade)
    dr = ImageDraw.Draw(img)
    for k in range(ctx.n):
        cx, cy, r = W - 64 - (ctx.n - 1 - k) * 34, 248, 9
        if k + 1 < num: dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(140, 104, 40))
        elif k + 1 == num: rr = r + 3 * math.sin(t * 6) ** 2; dr.ellipse([cx - rr - 2, cy - rr - 2, cx + rr + 2, cy + rr + 2], fill=GOLD_HI)
        else: dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(140, 104, 40), width=2)
    # #N slam: big, scale 2.6 -> overshoot -> 1, lands at 0.2 s
    spr = ctx.cache.get(("num", num))
    if spr is None: spr = ctx.cache[("num", num)] = fancy_text(f"#{num}", F("NotoSans-Black.ttf", 230), glow_r=22, glow_a=0.9)
    pad = spr.info["pad"]; k = clamp(t / 0.2); sc = 2.6 - 1.6 * eo(k) if t < 0.2 else 1 + 0.07 * math.exp(-(t - 0.2) / 0.06) * math.cos((t - 0.2) * 40)
    nw = spr.width - 2 * pad; ncx, ncy = 56 + nw / 2 + sx, 392 + sy
    put(img, spr, ncx, ncy, sc, clamp(t / 0.1) * fade)
    if t >= 0.2 and not ctx.burst_done:
        sparks.burst(ctx.t0 + 0.2, ncx, ncy, 44, 1100); ctx.burst_done = True
    # icon + FREE badge
    ic = icon_sprite(s["icon"], 176); icx = 56 + nw + 40 + 88 + sx * 0.8
    put(img, ic, icx, 392 + sy * 0.8, eback((t - 0.22) / 0.35), fade)
    put(img, ctx.free, icx + 88 + 40 + ctx.free.width / 2 - 20, 392 + sy * 0.6, eback((t - 0.5) / 0.3, 2.6), clamp((t - 0.5) / 0.08) * fade)
    # name: slides in, gold gradient, glint sweeps across it once
    nm = ctx.cache.get(("name", s["name"]))
    if nm is None:
        size = 112
        while size > 60 and ImageDraw.Draw(img).textlength(s["name"], font=F("NotoSans-Black.ttf", size)) > W - 128: size -= 2
        nm = ctx.cache[("name", s["name"])] = fancy_text(s["name"], F("NotoSans-Black.ttf", size), glow_r=14, glow_a=0.55)
    e = eo((t - 0.3) / 0.45); g0 = (t - 0.95) / 0.55
    if 0 < g0 < 1:
        nm = nm.copy(); off = int(1.5 * W - (g0 * (nm.width + 400) - 200))
        gl = ImageChops.multiply(ctx.fx.band.crop((off, H // 2 - nm.height // 2, off + nm.width, H // 2 - nm.height // 2 + nm.height)), nm.getchannel("A"))
        wl = Image.new("RGBA", nm.size, (255, 255, 240, 0)); wl.putalpha(gl.point(lambda v: int(v * 0.8))); nm = Image.alpha_composite(nm, wl)
    put(img, nm, 64 - nm.info["pad"] + nm.width / 2 - 140 * (1 - e) + sx * 0.5, 566 + sy * 0.5, 1, e * fade)
    # tag: typed on, with a caret
    tg = ctx.cache.get(("tag", s["tag"]))
    if tg is None:
        size = 46; fnt = F("NotoSans-ExtraBold.ttf", size)
        while size > 30 and ImageDraw.Draw(img).textlength(s["tag"], font=fnt) > W - 128: size -= 2; fnt = F("NotoSans-ExtraBold.ttf", size)
        tg = ctx.cache[("tag", s["tag"])] = (fancy_text(s["tag"], fnt, fill=WHITE, glow=None, shadow=0.95, stroke=0), fnt)
    tspr, fnt = tg; nchar = int(clamp((t - 0.75) / max(0.6, len(s["tag"]) / 38)) * len(s["tag"]))
    if nchar > 0:
        pad = tspr.info["pad"]; wpx = pad + ImageDraw.Draw(img).textlength(s["tag"][:nchar], font=fnt)
        part = tspr.crop((0, 0, int(wpx) + 4, tspr.height)); x0 = 64 - pad + sx * 0.4; y0 = 676 - tspr.height / 2 + sy * 0.4
        a = part.getchannel("A").point(lambda v: int(v * fade)); part.putalpha(a); img.paste(part, (int(x0), int(y0)), part)
        if nchar < len(s["tag"]) or (t * 2.2) % 1 < 0.5:
            cx = x0 + wpx + 8; ImageDraw.Draw(img).rectangle([cx, y0 + pad + 4, cx + 6, y0 + tspr.height - pad + 2], fill=GOLD)

def shake_at(t, seed):
    if t < 0 or t > 0.45: return 0.0, 0.0
    a = 26 * math.exp(-t / 0.11) + (14 * math.exp(-(t - 0.2) / 0.08) if t > 0.2 else 0)
    r = random.Random(int(t * 1000) + seed * 7919); return r.uniform(-a, a), r.uniform(-a, a)

def render_game(ctx, s, num, t, d, clip, img_prev):
    fx = ctx.fx; ct = clip_time(t, d, clip.len, True); src = clip.at(ct)
    sx, sy = shake_at(t, num)
    z = 1.05 + 0.08 * (t / d) + 0.32 * (1 - eo(t / 0.5)) + 0.07 * eo((t - (d - 0.22)) / 0.22)
    cw, ch = src.width / 1.0 / z, src.width / 1.0 / z * H / W
    if ch > src.height / z: ch = src.height / z; cw = ch * W / H
    drift = (-1 if num % 2 else 1) * (t / d - 0.5) * (src.width - cw) * 0.8
    cx = src.width / 2 + drift + sx * 0.6; cy = src.height / 2 + sy * 0.6
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    img = src.resize((W, H), Image.BILINEAR, box=box).point(fx.lut)
    if t < 0.4 and img_prev is not None: img = Image.blend(img, img_prev, 0.45 * (1 - t / 0.4))   # motion smear while ramping
    img = Image.composite(fx.black, img, fx.gamemask)
    img = ImageChops.add(img, fx.grain[(ctx.frame // 2) % 4], 1.0, -128)
    return img, (sx, sy)

def render_phone(ctx, s, num, t, d, clip):
    fx = ctx.fx; img = app_bg(fx, ctx.T, ACCENTS[num % len(ACCENTS)], num); sx, sy = shake_at(t, num)
    ph = ctx.phone.copy(); ph.paste(clip.at(clip_time(t, d, clip.len, False)), (BZ, BZ), ctx.smask)
    g0 = (t - 0.55) / 1.1
    if 0 < g0 < 1:
        off = int(g0 * 2 * PH_W); gl = Image.new("RGBA", ph.size, (255, 255, 255, 0))
        gl.putalpha(ImageChops.multiply(ctx.glass.crop((off, 0, off + PH_W, PH_H)), ctx.palpha)); ph = Image.alpha_composite(ph, gl)
    side = 1 if num % 2 else -1; e = eo((t - 0.05) / 1.2)
    ry = side * (0.62 * (1 - e) + 0.07) + 0.05 * math.sin(t * 1.1); rx = 0.24 * (1 - e) + 0.03 + 0.025 * math.sin(t * 0.8 + 1)
    sc = (0.78 + 0.22 * eo(t / 0.6)) * (1 + 0.06 * eo((t - (d - 0.22)) / 0.22))
    wp, x0, y0 = warp(ph, ry, rx, sc)
    rise = 760 * (1 - eback(t / 0.6, 1.2)); cx, cy = W / 2 + sx, PH_CY + rise + 9 * math.sin(t * 1.3) + sy
    px, py = int(cx + x0), int(cy + y0)
    # glow + shadow from the warped outline
    P, q = 90, 6; a = wp.getchannel("A"); sm = Image.new("L", ((wp.width + 2 * P) // q, (wp.height + 2 * P) // q), 0)
    sm.paste(a.resize((max(1, wp.width // q), max(1, wp.height // q)), Image.BILINEAR), (P // q, P // q))
    bl = sm.filter(ImageFilter.GaussianBlur(7)).resize((sm.width * q, sm.height * q), Image.BILINEAR)
    img.paste((0, 0, 0), (px - P + 34 * side * -1, py - P + 46), bl.point(lambda v: int(v * 0.8)))
    pulse = 0.55 + 0.2 * math.sin(t * 3)
    img.paste((255, 186, 70), (px - P, py - P), bl.point(lambda v: int(min(255, v * 1.3) * pulse)))
    # reflection on the floor
    bottom = py + wp.height
    if bottom < H - 10:
        rf = wp.transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, wp.width, min(300, H - bottom)))
        ga = ctx.refl_grad.resize((wp.width, 300)).crop((0, 0, rf.width, rf.height)); rf.putalpha(ImageChops.multiply(rf.getchannel("A"), ga))
        img.paste(rf, (px, bottom + 6), rf)
    img.paste(wp, (px, py), wp)
    return img, (sx, sy)

ACCENTS = [(20, 70, 110), (60, 26, 96), (16, 84, 70), (96, 30, 40), (24, 50, 120)]

def render_intro(ctx, s, t, d, img_mask_draw, sparks):
    fx = ctx.fx; img = app_bg(fx, ctx.T, (40, 30, 100), 0); n = len(ctx.icons)
    cols = 3; size = 214; gap = 46; gw = cols * size + (cols - 1) * gap; gx0 = (W - gw) / 2 + size / 2; gy0 = 760 + size / 2
    rows = math.ceil(n / cols); landed = 0; r = random.Random(3)
    for j, k in enumerate(ctx.icons):
        tx, ty = gx0 + (j % cols) * (size + gap), gy0 + (j // cols) * (size + gap + 10)
        ang = r.uniform(0, 2 * math.pi); fx0, fy0 = W / 2 + math.cos(ang) * 1500, H / 2 + math.sin(ang) * 1500; spin = r.uniform(-260, 260)
        t0 = 0.35 + j * 0.19; e = eo((t - t0) / 0.5)
        if t < t0: continue
        if e >= 1:
            landed += 1
            if ("land", j) not in ctx.cache: ctx.cache[("land", j)] = 1; sparks.burst(ctx.t0 + t0 + 0.5, tx, ty, 16, 700)
        bob = 6 * math.sin(t * 2 + j) if e >= 1 else 0
        put(img, icon_sprite(k, size), fx0 + (tx - fx0) * e, fy0 + (ty - fy0) * e + bob, 0.35 + 0.65 * e + 0.08 * math.exp(-max(0, t - t0 - 0.5) / 0.07) * (e >= 1), 1, spin * (1 - e))
    # counter + APPS
    kk = ctx.cache.get("intro_k")
    if kk is None: kk = ctx.cache["intro_k"] = fancy_text("MUSHTARI TRADER  PRESENTS", F("NotoSans-ExtraBold.ttf", 34), fill=GOLD, glow=None)
    put(img, kk, W / 2, 262, 1, eo(t / 0.4))
    if landed:
        key = ("cnt", landed)
        spr = ctx.cache.get(key) or ctx.cache.setdefault(key, fancy_text(str(landed), F("NotoSans-Black.ttf", 300), glow_r=24, glow_a=0.9))
        word = "APP" if landed == 1 else "APPS"
        apps = ctx.cache.get(word) or ctx.cache.setdefault(word, fancy_text(word, F("NotoSans-Black.ttf", 150), fill=WHITE, glow=(255, 190, 80), glow_a=0.4))
        land_t = 0.35 + (landed - 1) * 0.19 + 0.5; pop = 1 + 0.22 * math.exp(-max(0, t - land_t) / 0.08)
        nw = spr.width - 2 * spr.info["pad"]; aw = apps.width - 2 * apps.info["pad"]; tot = nw + 36 + aw; x0 = (W - tot) / 2
        put(img, spr, x0 + nw / 2, 500, pop)
        put(img, apps, x0 + nw + 36 + aw / 2, 530, 1, eo((t - 0.5) / 0.3))
    # Bilkul FREE
    tf = 0.35 + (n - 1) * 0.19 + 0.6
    fr = ctx.cache.get("bf") or ctx.cache.setdefault("bf", pill("Bilkul  FREE", F("NotoSans-Black.ttf", 76), GREEN, (255, 255, 255), padx=46, pady=16))
    if t > tf:
        put(img, fr, W / 2, gy0 + (rows - 1) * (size + gap + 10) + size / 2 + 120, eback((t - tf) / 0.35, 2.4) * (1 + 0.03 * math.sin(t * 7)))
        if "bfb" not in ctx.cache: ctx.cache["bfb"] = 1; sparks.burst(ctx.t0 + tf + 0.12, W / 2, gy0 + (rows - 1) * (size + gap + 10) + size / 2 + 120, 50, 1300)
    fx.dust_on(img_mask_draw, ctx.T)
    if 2.9 < t < 3.7: img = fx.sweep(img, -1 + 2 * (t - 2.9) / 0.8, 0.55)
    return img

def render_outro(ctx, s, t, d, img_mask_draw, sparks):
    fx = ctx.fx; img = app_bg(fx, ctx.T, (30, 70, 40), 3); n = len(ctx.icons)
    hd = ctx.cache.get("sbf") or ctx.cache.setdefault("sbf", fancy_text("SAB BILKUL FREE", F("NotoSans-Black.ttf", 104), fill=(120, 255, 160), glow=(37, 211, 102), glow_a=0.8))
    sc = 2.2 - 1.2 * eo(t / 0.22) if t < 0.22 else 1 + 0.06 * math.exp(-(t - 0.22) / 0.07)
    sx, sy = shake_at(t, 99); put(img, hd, W / 2 + sx, 318 + sy, sc, clamp(t / 0.1))
    if "ob" not in ctx.cache: ctx.cache["ob"] = 1; sparks.burst(ctx.t0 + 0.22, W / 2, 318, 50, 1300)
    cols, size, gap = 3, 178, 34; gw = cols * size + (cols - 1) * gap; gx0 = (W - gw) / 2 + size / 2; gy0 = 470 + size / 2
    for j, k in enumerate(ctx.icons):
        t0 = 0.25 + j * 0.07; e = eback((t - t0) / 0.4)
        put(img, icon_sprite(k, size), gx0 + (j % cols) * (size + gap) + sx * 0.5, gy0 + (j // cols) * (size + gap) + 7 * math.sin(t * 2.2 + j * 0.8) + sy * 0.5, e)
    rows = math.ceil(n / cols); y = gy0 + (rows - 1) * (size + gap) + size / 2 + 150
    url = ctx.cache.get("url")
    if url is None:
        size = 92
        while ImageDraw.Draw(img).textlength("mushtaritrader.com", font=F("NotoSans-Black.ttf", size)) > W - 2 * 64 - 2 * 40: size -= 2
        url = ctx.cache["url"] = pill("mushtaritrader.com", F("NotoSans-Black.ttf", size), GOLD, INK, padx=40, pady=22)
        g = Image.new("L", url.size, 0); ImageDraw.Draw(g).rounded_rectangle([10, 10, url.width - 10, url.height - 10], 70, fill=255)
        ctx.cache["urlglow"] = g.filter(ImageFilter.GaussianBlur(28))
    e = eback((t - 0.9) / 0.4, 1.6)
    if t > 0.9:
        pulse = 0.5 + 0.45 * (0.5 + 0.5 * math.sin((t - 0.9) * 2 * math.pi * 1.1))
        gm = ctx.cache["urlglow"].resize((int(url.width * 1.12), int(url.height * 1.35))).point(lambda v: int(v * pulse))
        img.paste((255, 196, 80), (int(W / 2 - gm.width / 2), int(y - gm.height / 2)), gm)
        u = url
        g0 = ((t - 1.4) % 2.2) / 0.7
        if g0 < 1:
            u = url.copy(); off = int(1.5 * W - (g0 * (u.width + 400) - 200))
            gl = ImageChops.multiply(fx.band.crop((off, H // 2 - u.height // 2, off + u.width, H // 2 - u.height // 2 + u.height)), u.getchannel("A"))
            wl = Image.new("RGBA", u.size, (255, 255, 255, 0)); wl.putalpha(gl.point(lambda v: int(v * 0.7))); u = Image.alpha_composite(u, wl)
        put(img, u, W / 2, y, e * (1 + 0.025 * math.sin((t - 0.9) * 2 * math.pi * 1.1)))
    dl = ctx.cache.get("dl") or ctx.cache.setdefault("dl", fancy_text("Abhi download karein", F("NotoSans-Black.ttf", 70), fill=WHITE, glow=(255, 190, 80), glow_a=0.35))
    e2 = eo((t - 1.4) / 0.4)
    put(img, dl, W / 2, y + 150 + 40 * (1 - e2), 1, e2)
    if t > 1.4:   # bouncing arrow
        ay = y + 238 + 10 * abs(math.sin(t * 4)); dr = ImageDraw.Draw(img)
        dr.polygon([(W / 2 - 30, ay), (W / 2 + 30, ay), (W / 2, ay + 34)], fill=GOLD)
    hd2 = ctx.cache.get("ig") or ctx.cache.setdefault("ig", fancy_text("@mushtaritrader", F("NotoSans-ExtraBold.ttf", 44), fill=GOLD, glow=None))
    put(img, hd2, W / 2, y + 310, 1, eo((t - 1.8) / 0.4))
    fx.dust_on(img_mask_draw, ctx.T)
    return img

# ---------------------------------------------------------------- main
def whoosh(path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.55:c=pink:a=0.6", "-af",
                    "highpass=f=300,lowpass=f=4500,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.3,volume=0.55", path], check=True)

def voice_files(ep, js):
    vd = os.path.join(REPO, ep["voice_dir"]) if ep.get("voice_dir") else os.path.join(AUTO, "cache", ep["id"])
    files = []
    for k, s in enumerate(ep["lines"]):
        f = os.path.join(vd, f"v{k}.mp3"); key = f + ".key"
        if not os.path.exists(f): raise SystemExit(f"voice missing: {f} (this tool never makes voice; voice the line first with the approved voice)")
        if os.path.exists(key) and s["say"] not in open(key, encoding="utf-8").read(): raise SystemExit(f"voice {f} does not match line {k}: {s['say'][:40]}")
        files.append(f)
    return files

def clip_path(c): return c if os.path.isabs(c) else os.path.join(REPO, c) if (c.endswith(".mp4") or "/" in c) else os.path.join(CL, c + ".mp4")

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; js, out = args[0], args[1]
    draft = "--draft" in sys.argv; only = None
    if "--only" in sys.argv: only = {int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")}; args = [a for a in args if not all(c in "0123456789," for c in a)]
    ep = json.load(open(js, encoding="utf-8")); L = ep["lines"]; files = voice_files(ep, js); os.makedirs(SCRATCH, exist_ok=True)
    durs = [max(dur(f) + (1.6 if s.get("kind") == "outro" else 0.75), 3.6) for f, s in zip(files, L)]
    starts = [sum(durs[:k]) for k in range(len(L))]; total = sum(durs)
    secs = [k for k in range(len(L)) if only is None or k in only]
    ctx = Ctx(ep, len([s for s in L if "clip" in s])); ctx.cache = {}
    enc = ["-c:v", "libx264", "-preset", "veryfast" if draft else "medium", "-crf", "21", "-maxrate", "4200k", "-bufsize", "8400k", "-pix_fmt", "yuv420p", "-r", str(FPS)]
    vin = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    tmp_files = []
    if only is None:
        mus = os.path.join(SCRATCH, "music.wav"); wf = os.path.join(SCRATCH, "whoosh.wav"); tmp_files += [mus, wf]
        subprocess.run([sys.executable, os.path.join(AUTO, "tools", "action_music.py"), mus, f"{total:.3f}", ",".join(f"{t:.3f}" for t in starts[1:])], check=True)
        whoosh(wf); nf = len(files)
        afc = "".join(f"[{1 + k}:a]adelay={int((starts[k] + (0.35 if k else 0.25)) * 1000)}|{int((starts[k] + (0.35 if k else 0.25)) * 1000)}[a{k}];" for k in range(nf))
        afc += "".join(f"[a{k}]" for k in range(nf)) + f"amix=inputs={nf}:normalize=0,asplit=2[vo][vk];"
        nw = 2 + nf
        afc += "".join(f"[{nw}:a]adelay={int((starts[k] - 0.15) * 1000)}|{int((starts[k] - 0.15) * 1000)}[w{k}];" for k in range(1, len(starts)))
        afc += "".join(f"[w{k}]" for k in range(1, len(starts))) + f"amix=inputs={len(starts) - 1}:normalize=0[wh];"
        afc += (f"[{1 + nf}:a]volume={ep.get('music_volume', 0.16)},afade=t=in:d=0.4,afade=t=out:st={total - 1.5:.2f}:d=1.5[m0];"
                f"[m0][vk]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350[mu];[vo][mu][wh]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]")
        cmd = ["ffmpeg", "-v", "error", "-y"] + vin + sum([["-i", f] for f in files], []) + ["-i", mus, "-i", wf, "-filter_complex", afc,
               "-map", "0:v", "-map", "[au]", "-t", f"{total:.3f}"] + enc + ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y"] + vin + enc + ["-movflags", "+faststart", out]
    enc_p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    ctx.frame = 0
    for k in secs:
        s, d = L[k], durs[k]; num = sum(1 for q in L[:k + 1] if "clip" in q)
        ctx.t0 = starts[k]; ctx.burst_done = False; sparks = Sparks(k); prev = None
        kind = s.get("kind") or s.get("layout", "phone")
        clip = None
        if "clip" in s:
            cp = clip_path(s["clip"])
            clip = Clip(cp, 1188, 2420, crop_cover=True) if kind == "game" else Clip(cp, SC_W, SC_H)
        nfr = int(round((starts[k] + d) * FPS)) - int(round(starts[k] * FPS))
        for i in range(nfr):
            t = i / FPS; ctx.T = starts[k] + t
            mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
            if kind == "intro": img = render_intro(ctx, s, t, d, md, sparks); sh = (0, 0)
            elif kind == "outro": img = render_outro(ctx, s, t, d, md, sparks); sh = (0, 0)
            elif kind == "game": img, sh = render_game(ctx, s, num, t, d, clip, prev); prev = img
            else:
                img, sh = render_phone(ctx, s, num, t, d, clip); ctx.fx.dust_on(md, ctx.T)
            if "clip" in s: title_block(ctx, s, num, t, d, img, md, sparks, sh)
            sparks.draw(md, ctx.T); img = Image.composite(ctx.fx.goldc, img, mask)
            # transitions: light sweep across every cut, flash on the hit, quick fade-in/out at the ends
            if k > 0 and t < 0.22: img = ctx.fx.sweep(img, t / 0.22, 0.9)
            if k < len(L) - 1 and t > d - 0.2: img = ctx.fx.sweep(img, -1 + (t - (d - 0.2)) / 0.2, 0.9)
            if k > 0 and t < 0.16: img = Image.blend(img, ctx.fx.white, 0.75 * (1 - t / 0.16) ** 2)
            if k == 0 and t < 0.25: img = Image.blend(ctx.fx.black, img, t / 0.25)
            if k == len(L) - 1 and t > d - 0.45: img = Image.blend(img, ctx.fx.black, (t - (d - 0.45)) / 0.45)
            enc_p.stdin.write(img.tobytes()); ctx.frame += 1
        if clip: clip.close()
        print(f"section {k} {kind:6s} {d:.2f}s", flush=True)
    enc_p.stdin.close(); enc_p.wait()
    for f in tmp_files:
        if os.path.exists(f): os.remove(f)
    if enc_p.returncode: raise SystemExit("ffmpeg failed")
    print("OK", out, round(total if only is None else sum(durs[k] for k in secs), 1), "s")

if __name__ == "__main__": main()
