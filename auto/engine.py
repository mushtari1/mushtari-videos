"""Generic Urdu story-Short engine.

Usage:  python3 engine.py episode.json OUT.mp4

episode.json:
{
  "series": "قصص الانبیاء",
  "title": "حضرت آدم", "subtitle": "علیہ السلام", "part": "حصہ دوم",
  "source": "ماخذ: قرآن مجید، سورۃ الاعراف",
  "handle": "@afrozmerchant",
  "scenes": [ {"text": "<Urdu narration>", "bg": "<preset>", "big": "<optional headline>"} , ...],
  "outro": {"text": "<Urdu narration for last scene>", "big1": "...", "big2": "...", "line": "..."}
}
The first scene is always the title card (its narration = scenes[0].text).
Presets: night, heavens, light, clay, fire, desert, sea, river, garden, palace, crowd, rain, mountain
RULE: never draw prophets, angels, Maryam (AS), or family of prophets. 'crowd' draws
faceless flat silhouettes of ordinary people only.
"""
import asyncio, json, math, os, random, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from baba import baba, is_blink

W, H, FPS = 1080, 1920, 30
GAP = 0.25
VOICE, RATE = "ur-PK-AsadNeural", "+14%"
NAS = "/usr/share/fonts/truetype/noto/NotoNastaliqUrdu-Bold.ttf"
NASR = "/usr/share/fonts/truetype/noto/NotoNastaliqUrdu-Regular.ttf"
DEJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GOLD = (232, 190, 92)

def F(size, bold=True):
    return ImageFont.truetype(NAS if bold else NASR, size, layout_engine=ImageFont.Layout.RAQM)

def grad(top, bot):
    t = np.linspace(0, 1, H)[:, None, None]
    a = np.array(top)[None, None, :] * (1 - t) + np.array(bot)[None, None, :] * t
    return Image.fromarray(np.repeat(a, W, axis=1).astype(np.uint8), "RGB").convert("RGBA")

def wrap(d, text, font, maxw):
    out, cur = [], ""
    for w in text.split(" "):
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font, direction="rtl", language="ur") <= maxw: cur = test
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def ctext(img, y, text, font, fill=(255, 255, 255), shadow=True):
    d = ImageDraw.Draw(img)
    tw = d.textlength(text, font=font, direction="rtl", language="ur")
    x = (W - tw) / 2
    if shadow: d.text((x + 3, y + 3), text, font=font, fill=(0, 0, 0), direction="rtl", language="ur")
    d.text((x, y), text, font=font, fill=fill, direction="rtl", language="ur")

def subtitle_layer(text):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = F(52); ls = wrap(d, text, f, W - 160); lh = 120
    boxh = lh * len(ls) + 60; y0 = H - 640 - boxh // 2
    d.rounded_rectangle((50, y0, W - 50, y0 + boxh), 36, fill=(0, 0, 0, 150), outline=GOLD + (170,), width=3)
    for i, l in enumerate(ls): ctext(lay, y0 + 18 + i * lh, l, f)
    return lay

def chrome_layer(ep, ref=True):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((W / 2 - 230, 110, W / 2 + 230, 210), 50, fill=(0, 0, 0, 120), outline=GOLD + (200,), width=2)
    ctext(lay, 100, ep.get("series", "قصص الانبیاء"), F(46), fill=GOLD)
    if ref and ep.get("source"): ctext(lay, 235, ep["source"], F(30, False), fill=(235, 225, 200))
    fe = ImageFont.truetype(DEJ, 34); t = ep.get("handle", "@afrozmerchant")
    d.text(((W - d.textlength(t, font=fe)) / 2, H - 150), t, font=fe, fill=(255, 255, 255, 170))
    return lay

rng = random.Random(7)
STARS = [(rng.uniform(0, W), rng.uniform(0, H * .75), rng.uniform(1, 3.2), rng.uniform(0, 6.28)) for _ in range(260)]
DUST = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 5), rng.uniform(0, 6.28), rng.uniform(15, 45)) for _ in range(90)]

def stars(img, t, a=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r, ph in STARS:
        al = int(255 * a * (.45 + .55 * (.5 + .5 * math.sin(t * 2.2 + ph))))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 230, al))

def rays(t, center=(W / 2, -80), n=14, color=(255, 230, 160), strength=60, spread=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); cx, cy = center
    for i in range(n):
        ang = math.pi / 2 + (i - n / 2) / n * 1.9 * spread + .05 * math.sin(t * .6 + i)
        w = .035 + .02 * math.sin(i * 1.7); L = 2600
        a = int(strength * (.6 + .4 * math.sin(t * 1.3 + i * 2.1)))
        d.polygon([(cx, cy), (cx + L * math.cos(ang - w), cy + L * math.sin(ang - w)), (cx + L * math.cos(ang + w), cy + L * math.sin(ang + w))], fill=color + (a,))
    return lay.filter(ImageFilter.GaussianBlur(18))

def glow(r, color, a=200):
    s = int(r * 4); lay = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=color + (a,))
    return lay.filter(ImageFilter.GaussianBlur(r * .45))

def put(img, im, cx, cy): img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def globe(r):
    s = r * 2; yy, xx = np.mgrid[0:s, 0:s]; dx, dy = (xx - r) / r, (yy - r) / r
    m = dx * dx + dy * dy <= 1
    shade = np.clip(1 - .75 * ((dx + .45) ** 2 + (dy + .45) ** 2) / 2.4, .25, 1)
    rgb = np.zeros((s, s, 4), np.uint8)
    rgb[..., :3] = (np.array([40, 110, 190])[None, None] * shade[..., None]).astype(np.uint8); rgb[..., 3] = m * 255
    g = Image.fromarray(rgb, "RGBA"); land = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(land); rr = random.Random(3)
    for _ in range(16):
        x, y = rr.uniform(.15, .85) * s, rr.uniform(.15, .85) * s; a, b = rr.uniform(.06, .16) * s, rr.uniform(.04, .12) * s
        d.ellipse((x - a, y - b, x + a, y + b), fill=(70, 150, 80, 255))
    la = np.array(land.filter(ImageFilter.GaussianBlur(6))); la[..., 3] = (la[..., 3] > 120) * m * 255
    la[..., :3] = (la[..., :3] * shade[..., None]).astype(np.uint8); g.alpha_composite(Image.fromarray(la, "RGBA"))
    return g
GLOBE = globe(300)

def waves(img, t, cols, base, amp=50, sp=.05, freq=180):
    d = ImageDraw.Draw(img, "RGBA")
    for k, c in enumerate(cols):
        b = H * (base + k * .07); pts = [(0, H)]
        for x in range(0, W + 20, 20):
            pts.append((x, b + amp * math.sin(x / (freq + 40 * k) + k * 1.3 + t * sp * (k + 1)) + amp * .5 * math.sin(x / 70 + k + t * sp * 3)))
        pts.append((W, H)); d.polygon(pts, fill=c + (255,))

def dust(img, t, color=(255, 215, 150), down=False):
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r, ph, sp in DUST:
        yy = (y + sp * t * (6 if down else -1)) % H; xx = x + 20 * math.sin(t + ph)
        a = int(140 * (.5 + .5 * math.sin(t * 2 + ph)))
        if down: d.line((xx, yy, xx - 4, yy + 26), fill=color + (a,), width=3)
        else: d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=color + (a,))

def flame(img, t, cx, cy, scale=1.0, alpha=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, (c, sz) in enumerate([((150, 20, 10), 1), ((230, 80, 20), .75), ((255, 170, 40), .5), ((255, 235, 150), .28)]):
        pts = []
        for i in range(40):
            a = i / 40 * 2 * math.pi; r = 120 * sz * scale
            wob = 1 + .12 * math.sin(a * 3 + t * 9 + k) + .08 * math.sin(a * 5 - t * 13)
            pts.append((cx + r * math.sin(a) * wob * .8, cy - r * (1 - math.cos(a)) * 1.6 * wob + r * .6))
        d.polygon(pts, fill=c + (int(230 * alpha),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))

def palm(d, x, y, s=1.0, col=(40, 70, 45)):
    d.polygon([(x - 8 * s, y), (x + 8 * s, y), (x + 3 * s, y - 260 * s), (x - 3 * s, y - 260 * s)], fill=(90, 60, 40, 255))
    for a in range(0, 360, 45):
        r = math.radians(a)
        d.ellipse((x + 70 * s * math.cos(r) - 70 * s, y - 260 * s + 30 * s * math.sin(r) - 18 * s, x + 70 * s * math.cos(r) + 70 * s, y - 260 * s + 30 * s * math.sin(r) + 18 * s), fill=col + (255,))

def person(d, x, y, s, col, t, ph):
    """Faceless flat silhouette of an ordinary person (robe + head cloth)."""
    bob = 4 * math.sin(t * 3 + ph)
    d.polygon([(x - 38 * s, y), (x + 38 * s, y), (x + 22 * s, y - 120 * s + bob), (x - 22 * s, y - 120 * s + bob)], fill=col + (255,))
    d.ellipse((x - 22 * s, y - 165 * s + bob, x + 22 * s, y - 118 * s + bob), fill=tuple(max(0, c - 25) for c in col) + (255,))
    d.polygon([(x - 26 * s, y - 140 * s + bob), (x + 26 * s, y - 140 * s + bob), (x + 30 * s, y - 95 * s + bob), (x - 30 * s, y - 95 * s + bob)], fill=(230, 220, 200, 255))

def background(preset, t, p):
    if preset == "night":
        img = grad((8, 12, 40), (40, 25, 70)); stars(img, t)
        put(img, glow(120, (255, 245, 210), 200), 760, 420)
    elif preset == "heavens":
        img = grad((10, 20, 60), (30, 50, 110)); stars(img, t, .7); img.alpha_composite(rays(t, strength=55))
        gy = int(H * .29 - 50 * p); put(img, glow(330, (90, 160, 255), 110), W / 2, gy + 300); img.alpha_composite(GLOBE, (W // 2 - 300, gy))
    elif preset == "light":
        img = grad((25, 25, 60), (60, 40, 70)); stars(img, t, .5)
        img.alpha_composite(rays(t, n=16, color=(255, 235, 170), strength=int(60 + 40 * p)))
        put(img, glow(int(220 + 140 * p), (255, 240, 200), int(130 + 70 * p)), W / 2, 420)
    elif preset == "clay":
        img = grad((235, 170, 110), (200, 120, 80)); put(img, glow(240, (255, 245, 210), 220), W / 2, 560)
        img.alpha_composite(rays(t, center=(W / 2, 560), n=18, color=(255, 245, 210), strength=40, spread=3.2))
        waves(img, t, [(150, 95, 60), (120, 74, 45), (95, 58, 36), (70, 42, 27)], .58); dust(img, t)
    elif preset == "fire":
        img = grad((15, 5, 5), (45, 10, 8)); flame(img, t, W * .5, H * .45, 1.3); dust(img, t, (255, 140, 60))
    elif preset == "desert":
        img = grad((255, 190, 110), (240, 140, 80)); put(img, glow(150, (255, 240, 180), 255), 780, 520)
        waves(img, t, [(225, 160, 90), (205, 140, 75), (180, 120, 62), (150, 98, 50)], .55, amp=40, sp=.02, freq=260)
        d = ImageDraw.Draw(img); palm(d, 170, int(H * .62), .8)
    elif preset == "sea":
        img = grad((20, 40, 80), (40, 90, 140)); stars(img, t, .3)
        waves(img, t, [(30, 80, 140), (25, 65, 120), (20, 50, 100), (15, 38, 80)], .5, amp=60, sp=.6, freq=150)
    elif preset == "river":
        img = grad((140, 200, 230), (200, 225, 210))
        waves(img, t, [(90, 150, 80), (70, 130, 65)], .5, amp=25, sp=.02, freq=300)
        waves(img, t, [(60, 130, 190), (50, 115, 175), (40, 100, 160)], .64, amp=18, sp=.8, freq=110)
        d = ImageDraw.Draw(img); [palm(d, x, int(H * .56), .7) for x in (120, 930)]
    elif preset == "garden":
        img = grad((150, 210, 240), (200, 235, 200)); put(img, glow(140, (255, 250, 220), 230), 800, 450)
        waves(img, t, [(110, 180, 90), (90, 160, 75), (70, 140, 60)], .58, amp=30, sp=.02, freq=260)
        d = ImageDraw.Draw(img, "RGBA")
        for k, x in enumerate((150, 380, 700, 940)):
            y = int(H * .62); d.rectangle((x - 14, y - 160, x + 14, y), fill=(100, 70, 45, 255))
            for j in range(5):
                d.ellipse((x - 110 + j * 20, y - 330 + (j % 2) * 40, x + 10 + j * 25, y - 170 + (j % 2) * 30), fill=(50 + 10 * j, 130 + 8 * j, 60, 255))
        for k in range(14):
            fx, fy = (k * 77) % W, int(H * .66 + (k * 53) % 180)
            d.ellipse((fx - 9, fy - 9, fx + 9, fy + 9), fill=[(255, 120, 150), (255, 220, 90), (255, 255, 255)][k % 3] + (255,))
    elif preset == "palace":
        img = grad((60, 40, 30), (110, 70, 40)); d = ImageDraw.Draw(img, "RGBA")
        for x in range(60, W, 190):
            d.rectangle((x, 380, x + 70, 1250), fill=(190, 150, 90, 255)); d.rectangle((x - 15, 360, x + 85, 400), fill=(160, 120, 70, 255))
        d.rectangle((0, 1250, W, H), fill=(80, 55, 35, 255)); put(img, glow(200, (255, 200, 120), 90), W / 2, 700)
    elif preset == "crowd":
        img = grad((230, 160, 100), (190, 110, 70)); put(img, glow(150, (255, 240, 190), 230), W / 2, 500)
        waves(img, t, [(170, 110, 65), (140, 90, 55)], .6, amp=25, sp=.02, freq=280)
        d = ImageDraw.Draw(img, "RGBA"); cols = [(110, 80, 60), (90, 70, 95), (70, 90, 80), (120, 95, 70)]
        for k in range(9):
            person(d, 80 + k * 115, int(H * .7 + (k % 2) * 40), 1.0 + (k % 3) * .1, cols[k % 4], t, k)
    elif preset == "rain":
        img = grad((40, 45, 60), (70, 75, 90)); waves(img, t, [(50, 60, 70), (40, 50, 60)], .65, amp=20, sp=.05)
        dust(img, t, (200, 210, 230), down=True)
    elif preset == "mountain":
        img = grad((90, 120, 170), (220, 170, 140)); d = ImageDraw.Draw(img, "RGBA")
        d.polygon([(0, 1250), (330, 520), (600, 1250)], fill=(110, 90, 85, 255)); d.polygon([(380, 1250), (720, 420), (1080, 1250)], fill=(90, 75, 72, 255))
        d.polygon([(660, 560), (720, 420), (780, 560)], fill=(240, 240, 245, 255)); d.rectangle((0, 1250, W, H), fill=(120, 95, 70, 255))
        put(img, glow(int(120 + 80 * p), (255, 240, 200), 180), 720, 400)
    else:
        img = grad((8, 12, 40), (40, 25, 70)); stars(img, t)
    return img

def envelope(f):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"])
    a = np.frombuffer(raw, np.int16).astype(np.float32); hop = 16000 // FPS; n = len(a) // hop
    e = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)); return e / (np.percentile(e, 95) + 1e-6)

async def tts_all(texts, wd):
    import certifi
    if os.path.exists("/root/.ccr/ca-bundle.crt"): certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
    import edge_tts
    out = []
    for i, t in enumerate(texts):
        f = os.path.join(wd, f"l{i}.mp3"); await edge_tts.Communicate(t, VOICE, rate=RATE, proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")).save(f)
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f])); out.append((f, d))
    return out

def frame(ep, kind, sc, t, dur, mouth):
    p = t / dur
    if kind == "title":
        img = grad((8, 12, 40), (40, 25, 70)); stars(img, t); put(img, glow(260, (255, 210, 120), 90), W / 2, 780)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ctext(lay, 560, ep["title"], F(130 if len(ep["title"]) < 12 else 96), fill=GOLD)
        if ep.get("subtitle"): ctext(lay, 800, ep["subtitle"], F(70), fill=(255, 240, 210))
        ImageDraw.Draw(lay).line((300, 975, W - 300, 975), fill=GOLD, width=3)
        ctext(lay, 1000, ep.get("part", ""), F(64))
        a = min(1, t / .8)
        if a < 1: arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
        img.alpha_composite(lay); img.alpha_composite(chrome_layer(ep, False))
        im = baba(mouth, is_blink(t), 1.0); img.alpha_composite(im, ((W - im.width) // 2, H - 720)); return img
    if kind == "outro":
        img = grad((20, 10, 30), (50, 20, 30)); stars(img, t, .6)
        put(img, glow(200, (255, 200, 120), 80), W / 2, 900)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ctext(lay, 380, sc.get("big1", ""), F(92), fill=(255, 235, 200)); ctext(lay, 540, sc.get("big2", ""), F(100), fill=(255, 150, 70))
        if p > .3: ctext(lay, 1000, sc.get("line", "اگلا پارٹ جلد آ رہا ہے"), F(54), fill=GOLD); ctext(lay, 1090, "فالو ضرور کریں", F(48))
        img.alpha_composite(lay); img.alpha_composite(chrome_layer(ep, False))
        im = baba(mouth, is_blink(t), .85); img.alpha_composite(im, ((W - im.width) // 2, H - im.height + 5)); return img
    img = background(sc.get("bg", "night"), t, p)
    z = 1 + .06 * p; cw, ch = W / z, H / z
    img = img.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    if sc.get("big"): ctext(img, 300, sc["big"], F(78), fill=(255, 245, 220))
    img.alpha_composite(sc["_sub"]); img.alpha_composite(sc["_chrome"])
    im = baba(mouth, is_blink(t), .5); img.alpha_composite(im, (W - im.width - 10, H - im.height + 5 + int(4 * math.sin(t * 2))))
    return img

def render_scene(args):
    ep, kind, sc, f, d, out = args
    dur = d + GAP; n = int(round(dur * FPS)); env = envelope(f)
    if kind == "scene": sc["_sub"] = subtitle_layer(sc["text"]); sc["_chrome"] = chrome_layer(ep)
    tmp = out[:-4] + ".tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n):
        t = k / FPS; m = float(min(1, env[k] * 1.1)) if k < len(env) else 0.0
        img = frame(ep, kind, sc, t, dur, m)
        fade = min(1, (dur - t) / .25) if kind == "title" else min(1, t / .25, (dur - t) / .25)
        if fade < 1: img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0, fade))
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, out)
    return out

def main(epf, outf):
    from multiprocessing import Pool
    ep = json.load(open(epf, encoding="utf-8")); wd = tempfile.mkdtemp()
    items = [("title", ep["scenes"][0])] + [("scene", s) for s in ep["scenes"][1:]] + [("outro", ep["outro"])]
    aud = asyncio.run(tts_all([s["text"] for _, s in items], wd))
    jobs = [(ep, k, s, f, d, os.path.join(wd, f"s{i}.mp4")) for i, ((k, s), (f, d)) in enumerate(zip(items, aud))]
    with Pool(min(8, os.cpu_count() or 2)) as pool: outs = pool.map(render_scene, jobs)
    open(os.path.join(wd, "list.txt"), "w").write("".join(f"file '{o}'\n" for o in outs))
    ins, fl = [], []
    for i, (f, d) in enumerate(aud):
        dd = round((d + GAP) * FPS) / FPS; ins += ["-i", f]
        fl.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{dd:.4f},asetpts=PTS-STARTPTS[a{i}]")
    fc = ";".join(fl) + ";" + "".join(f"[a{i}]" for i in range(len(aud))) + f"concat=n={len(aud)}:v=0:a=1,loudnorm=I=-14:TP=-1.5[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[a]", "-c:a", "aac", "-b:a", "160k", os.path.join(wd, "voice.m4a")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(wd, "list.txt"), "-c", "copy", os.path.join(wd, "v.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(wd, "v.mp4"), "-i", os.path.join(wd, "voice.m4a"), "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-shortest", "-movflags", "+faststart", outf], check=True)
    tot = sum(d + GAP for _, d in aud); print(f"OK {outf} {tot:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
