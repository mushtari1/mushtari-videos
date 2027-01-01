#!/usr/bin/env python3
"""Reel cover (thumbnail) maker: 1080x1920 sRGB JPEG under 1 MB, free and local (PIL + ffmpeg).

Look (copied as a STYLE only): a big 2-3 line hook at the top in a heavy serif, cream line(s) and one big
golden line with a thick dark stroke and shadow, a small ribbon badge (series + number) above it, gold
corner ornaments drawn in code, warm cinematic grade, vignette and a dark gradient behind the title.

Usage:
  python3 auto/tools/reel_cover.py <mp4 or still image> --title "line1|LINE2|*line3*" --badge "Do Bhai · 1" \
      [--t <seconds>] [--brand afroz|neki|cartoons|gems|wafa|trader] --out <jpg>

Title syntax: lines split with "|". A line in *stars* is the big golden line (default: the last line).
A line in !bangs! is red with a gold outline (not for cartoons / gems / trader).
--t      frame time for an mp4. Without it the tool samples 12 points (skips the first 1 s and the outro)
         and keeps the sharpest, most contrasty frame with a face.
--no-clean   keep burned-in captions. By default the tool looks for the caption-free picture or motion clip the
         video was made from (script scenes/shots, auto/clips/<ID>/, auto/cache/<ID>/) and uses it when it matches
         the frame; otherwise the caption band is detected and painted out.
Faces: OpenCV YuNet (MIT, 227 KB, fetched once into ~/.cache/reel_cover/, sha256-checked); a skin-tone
         fallback is used offline. --face-y 0.3 forces the head top (fraction of height).
--arabic-verified  allow Arabic/Urdu script in title/badge (the caller has checked the exact text).
Fonts: Noto Serif Display Black (OFL, fonts-noto-extra) for the title, Poppins ExtraBold (OFL) for the badge.
"""
import argparse, io, os, re, shutil, subprocess, sys, tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageCms

W, H = 1080, 1920
FONT_DIRS = ["/usr/share/fonts/truetype/noto", "/usr/share/fonts/truetype/poppins"]
TITLE_FONTS = ["NotoSerifDisplay-Black.ttf", "NotoSerif-Black.ttf", "Poppins-ExtraBold.ttf"]
BADGE_FONTS = ["Poppins-ExtraBold.ttf", "NotoSans-Black.ttf"]
ARABIC_FONTS = ["NotoNaskhArabic-SemiBold.ttf", "NotoNaskhArabic-Medium.ttf"]

# ---------------------------------------------------------------- brand presets
BRANDS = {
    "afroz":    dict(cream=(250, 238, 214), gold=((255, 236, 140), (246, 184, 36), (196, 118, 10)),
                     stroke=(28, 12, 4), red=(214, 36, 30), badge=(178, 24, 24), badge_dark=(112, 12, 12),
                     badge_text=(255, 244, 222), frame=True, warm=1.0, dark=1.0, vignette=0.55,
                     glow=(255, 170, 60), bright=1.0, badge_upper=False),
    "neki":     dict(cream=(246, 240, 222), gold=((255, 238, 160), (232, 190, 70), (170, 120, 20)),
                     stroke=(6, 28, 20), red=(214, 36, 30), badge=(16, 96, 64), badge_dark=(8, 56, 38),
                     badge_text=(255, 246, 220), frame=True, warm=0.7, dark=0.9, vignette=0.5,
                     glow=(240, 200, 110), bright=1.0, badge_upper=False),
    "cartoons": dict(cream=(255, 255, 255), gold=((255, 246, 120), (255, 210, 20), (255, 160, 0)),
                     stroke=(20, 30, 90), red=None, badge=(240, 90, 40), badge_dark=(190, 50, 20),
                     badge_text=(255, 255, 255), frame=True, warm=0.35, dark=0.45, vignette=0.18,
                     glow=(255, 240, 180), bright=1.08, badge_upper=False),
    "gems":     dict(cream=(240, 236, 224), gold=((255, 236, 170), (222, 178, 70), (150, 104, 24)),
                     stroke=(4, 10, 8), red=None, badge=(8, 70, 48), badge_dark=(0, 30, 20),
                     badge_text=(246, 222, 150), frame=True, warm=0.3, dark=1.1, vignette=0.6,
                     glow=(60, 170, 110), bright=1.0, badge_upper=True),
    "wafa":     dict(cream=(252, 236, 232), gold=((255, 226, 196), (236, 168, 140), (176, 96, 80)),
                     stroke=(40, 6, 14), red=(196, 30, 60), badge=(120, 14, 40), badge_dark=(70, 6, 22),
                     badge_text=(255, 236, 228), frame=True, warm=0.6, dark=1.0, vignette=0.55,
                     glow=(230, 120, 140), bright=1.0, badge_upper=False),
    "trader":   dict(cream=(236, 240, 248), gold=((255, 234, 150), (240, 190, 50), (186, 126, 14)),
                     stroke=(4, 10, 24), red=None, badge=(14, 36, 80), badge_dark=(6, 18, 44),
                     badge_text=(255, 232, 160), frame=True, warm=0.15, dark=1.0, vignette=0.5,
                     glow=(80, 140, 240), bright=1.0, badge_upper=True),
}
# Words the covers never use (the style reference sold these; our rules forbid them everywhere).
BANNED_ALL = ["taweez", "taviz", "tawiz", "jadoo", "jadu", "jaadu", "kala ilm", "bandish", "love problem",
              "mohabbat ka amal", "wazifa for love", "istikhara service", "nazar utaar"]
BANNED_BRAND = {
    "gems": ["qismat", "kismat", "luck", "lucky", "naseeb", "taqdeer", "shifa", "ilaj", "ilaaj", "cure",
             "bimari", "beemari", "sehat", "health", "dolat", "daulat", "paisa", "paise", "amir", "ameer",
             "rizq", "wealth", "money", "fortune", "barkat", "power", "taqat"],
    "trader": ["signal", "signals", "guarantee", "guaranteed", "pakka", "100%", "sure shot", "sureshot",
               "double", "munafa pakka", "profit daily", "fixed profit", "kamai pakki", "no loss", "risk free"],
}
ARABIC_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]")


def die(msg):
    print("reel_cover: " + msg, file=sys.stderr)
    sys.exit(2)


def font_path(names):
    for n in names:
        for d in FONT_DIRS:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return p
    die("no font found from " + ", ".join(names))


def check_text(title, badge, brand, arabic_ok):
    low = (title + " " + badge).lower()
    for w in BANNED_ALL + BANNED_BRAND.get(brand, []):
        if re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low):
            die(f"'{w}' is not allowed on a {brand} cover (rules: no fate/health/money claims, no signals, "
                "no taweez/jadoo).")
    if ARABIC_RE.search(title + badge) and not arabic_ok:
        die("Arabic/Urdu script in the text: pass --arabic-verified only for exact text you have verified "
            "(neki: no Arabic at all unless verified).")


# ---------------------------------------------------------------- frames
def ffprobe_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        die("cannot read duration of " + path)


def grab(path, t, out, scale=None):
    vf = ["-vf", f"scale={scale}"] if scale else []
    subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{t:.3f}", "-i", path,
                    "-frames:v", "1"] + vf + ["-y", out], check=True)


YUNET_URL = ("https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/"
             "face_detection_yunet/face_detection_yunet_2023mar.onnx")   # MIT licence, 227 KB
YUNET_SHA = "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"
YUNET_PATHS = [os.environ.get("REEL_COVER_FACE_MODEL", ""), os.path.expanduser("~/.cache/reel_cover/yunet.onnx")]
_YUNET = []


def yunet_model():
    """Path of the YuNet face model; fetched once into ~/.cache (sha256-checked). None if unavailable."""
    for p in YUNET_PATHS:
        if p and os.path.exists(p):
            return p
    dst = YUNET_PATHS[1]
    try:
        import hashlib, urllib.request
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        data = urllib.request.urlopen(YUNET_URL, timeout=20).read()
        if hashlib.sha256(data).hexdigest() != YUNET_SHA:
            return None
        with open(dst, "wb") as fh:
            fh.write(data)
        return dst
    except Exception:
        return None


def faces(rgb):
    """Face boxes (x, y, w, h) on an HxWx3 uint8 RGB image. YuNet (OpenCV DNN, works on our 2D art and on
    realistic stills); falls back to a rough skin-tone heuristic when the model is not available."""
    try:
        import cv2
    except ImportError:
        return []
    h, w = rgb.shape[:2]
    if not _YUNET:
        p = yunet_model()
        try:
            cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
        except Exception:
            pass
        _YUNET.append(cv2.FaceDetectorYN.create(p, "", (320, 320), 0.6, 0.3, 50) if p else None)
    det = _YUNET[0]
    if det is not None:
        sc = 540 / w
        sw_, sh_ = 540, int(round(h * sc))
        small = cv2.resize(np.ascontiguousarray(rgb[..., ::-1]), (sw_, sh_))
        det.setInputSize((sw_, sh_))
        _, fa = det.detect(small)
        out = []
        for r in ([] if fa is None else fa):
            x, y, bw, bh = [int(v / sc) for v in r[:4]]
            if bw * bh >= (w * 0.045) ** 2:
                out.append((max(0, x), max(0, y), bw, bh))
        return out
    return skin_faces(rgb)


def skin_faces(rgb):
    import cv2
    h, w = rgb.shape[:2]
    ycc = cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb)
    Y, Cr, Cb = ycc[..., 0], ycc[..., 1], ycc[..., 2]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    skin = (Y > 55) & (Cr > 136) & (Cr < 176) & (Cb > 80) & (Cb < 128) & (hsv[..., 1] > 40) & (hsv[..., 1] < 190)
    m = skin.astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    out = []
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        fa = area / (w * h)
        if not (0.003 <= fa <= 0.07):
            continue
        if not (0.55 <= bh / max(1, bw) <= 2.0):
            continue
        if area / (bw * bh) < 0.45 or y + bh / 2 > h * 0.78:
            continue
        out.append((int(x), int(y), int(bw), int(bh)))
    return out


def union_faces(boxes):
    """Union of the main faces that share the top row (skin-blob fallback: hands sit lower, so ignore them)."""
    if not boxes:
        return None
    big = max(b[2] * b[3] for b in boxes)
    keep = [b for b in boxes if b[2] * b[3] >= big * 0.3]
    top = min(b[1] for b in keep)
    span = max(b[3] for b in keep)
    keep = [b for b in keep if b[1] <= top + span * 0.8]
    x0 = min(b[0] for b in keep); y0 = min(b[1] for b in keep)
    x1 = max(b[0] + b[2] for b in keep); y1 = max(b[1] + b[3] for b in keep)
    return (x0, y0, x1 - x0, y1 - y0)


def sharpness(g):
    g = g.astype(np.float32)
    lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(lap.var())


def pick_time(path, tmp, n=12):
    dur = ffprobe_duration(path)
    start = max(1.0, dur * 0.03)
    end = dur - max(6.0, dur * 0.07)          # skip the outro / follow card
    if end <= start:
        start, end = 0.0, dur
    ts = [start + (end - start) * (i + 0.5) / n for i in range(n)]
    rows = []
    for i, t in enumerate(ts):
        p = os.path.join(tmp, f"s{i}.png")
        grab(path, t, p, "540:-2")
        rgb = np.asarray(Image.open(p).convert("RGB"))
        g = np.asarray(Image.fromarray(rgb).convert("L"))
        os.remove(p)
        top = g[: int(g.shape[0] * 0.62)]      # ignore caption band when scoring
        f = union_faces(faces(rgb))
        fa = (f[2] * f[3]) / g.size if f else 0.0
        rows.append(dict(t=t, sharp=sharpness(top), con=float(top.std()), mean=float(top.mean()), face=fa))

    def rank(key):
        vals = sorted(r[key] for r in rows)
        for r in rows:
            r[key + "_r"] = vals.index(r[key]) / max(1, len(vals) - 1)
    rank("sharp"); rank("con")
    for r in rows:
        r["score"] = 0.35 * r["sharp_r"] + 0.3 * r["con_r"] + (0.55 + min(r["face"] * 8, 0.3) if r["face"] else 0)
        if r["mean"] < 35 or r["mean"] > 225:   # dip-to-black / white flash
            r["score"] -= 1.0
    best = max(rows, key=lambda r: r["score"])
    return best["t"], rows


# ---------------------------------------------------------------- caption removal
def caption_mask(rgb):
    """Mask of burned-in caption text (bright/yellow glyphs with a dark stroke) in the lower band."""
    import cv2
    h = rgb.shape[0]
    y0, y1 = int(h * 0.52), int(h * 0.90)
    band = rgb[y0:y1].astype(np.int16)
    r, g, b = band[..., 0], band[..., 1], band[..., 2]
    mx, mn = band.max(-1), band.min(-1)
    white = (mn > 150) & (mx - mn < 45)                     # caption text, also while fading in
    yellow = (r > 190) & (g > 150) & (b < 130)              # highlighted word
    blue = (b > 200) & (g > 150) & (b - r > 40)             # speaker label ("AMMI:")
    dark = mx < 70
    near_dark = cv2.dilate(dark.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    glyph = (white | yellow | blue) & near_dark
    rows = glyph.mean(1)
    line = rows > 0.012
    if line.sum() < 8:
        return None
    # group rows into caption lines; keep groups that look like text (height 20..160 px)
    mask = np.zeros(rgb.shape[:2], np.uint8)
    idx = np.where(line)[0]
    groups, s = [], idx[0]
    for a, bb in zip(idx, idx[1:]):
        if bb - a > 12:
            groups.append((s, a)); s = bb
    groups.append((s, idx[-1]))
    found = False
    for a, bb in groups:
        if not (14 <= bb - a <= 200):
            continue
        cols = np.where(glyph[a:bb + 1].any(0))[0]
        if len(cols) < 20:
            continue
        x0, x1 = max(0, cols.min() - 14), min(rgb.shape[1], cols.max() + 14)
        ya, yb = max(y0, y0 + a - 12), min(h, y0 + bb + 13)
        sub = np.zeros((yb - ya, rgb.shape[1]), np.uint8)
        gl = glyph[ya - y0:yb - y0].astype(np.uint8)
        # the glyphs plus only the dark stroke that hugs them (not every dark pixel in the row)
        part = (cv2.dilate(gl, np.ones((11, 11), np.uint8)) > 0) | \
               (dark[ya - y0:yb - y0] & (cv2.dilate(gl, np.ones((27, 27), np.uint8)) > 0))
        sub[:, x0:x1] = part[:, x0:x1]
        # close the gaps between letters so no ghost word shapes are left behind
        sub = cv2.morphologyEx(sub, cv2.MORPH_CLOSE, np.ones((15, 31), np.uint8))
        mask[ya:yb] |= cv2.dilate(sub, np.ones((13, 13), np.uint8))
        found = True
    return mask if found else None


def clean_captions(img):
    try:
        import cv2
    except ImportError:
        return img, False
    rgb = np.asarray(img.convert("RGB"))
    m = caption_mask(rgb)
    if m is None:
        return img, False
    out = cv2.inpaint(rgb, m * 255, 11, cv2.INPAINT_TELEA)
    # soften only the painted pixels so they read as depth-of-field, not a smear
    soft = cv2.GaussianBlur(out, (0, 0), 7)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 8)[..., None]
    a = np.clip(a * 1.4, 0, 1)
    out = (out * (1 - a) + soft * a).astype(np.uint8)
    return Image.fromarray(out), True


# ---------------------------------------------------------------- clean source picture
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")


def clean_candidates(video):
    """Caption-free pictures our pipeline used for this video: the script's scene/shot sources, everything in
    auto/clips/<ID>/ (one level of sub-folders too) and auto/cache/<ID>/i*.png.
    ID = file name up to the first '-', also tried with trailing characters cut (AC01v2d -> AC01v2)."""
    import glob, json
    base = os.path.basename(video).split("-")[0]
    ids = []
    while len(base) >= 4 and base not in ids:
        ids.append(base)
        base = base[:-1]
    auto = os.path.join(ROOT, "auto")
    found = []

    def add(p):
        if p and os.path.isfile(p) and p.lower().endswith(IMG_EXT) and p not in found:
            found.append(p)

    def add_dir(d, depth=1):
        if not os.path.isdir(d):
            return
        for f in sorted(os.listdir(d)):
            q = os.path.join(d, f)
            if os.path.isdir(q) and depth > 0:
                add_dir(q, depth - 1)
            else:
                add(q)
    for i in ids:
        for js in glob.glob(os.path.join(auto, "**", i + ".json"), recursive=True) + \
                glob.glob(os.path.join(auto, "**", i + "-*.json"), recursive=True):
            try:
                d = json.load(open(js))
            except Exception:
                continue
            if not isinstance(d, dict):
                continue
            sid = str(d.get("clips_from") or d.get("id") or i)
            for sc in (d.get("scenes") or []) + (d.get("shots") or []):
                if not isinstance(sc, dict):
                    continue
                for key in ("src", "shot", "clip", "still"):
                    v = sc.get(key)
                    if not isinstance(v, str) or len(v) > 200:
                        continue
                    if v.startswith("NEW/"):
                        v = f"clips/{sid}/{v[4:]}"
                    for ext in ("",) + IMG_EXT:
                        for r in (auto, ROOT, os.path.join(auto, "clips", sid)):
                            add(os.path.join(r, v + ext))
            add_dir(os.path.join(auto, "clips", sid))
        add_dir(os.path.join(auto, "clips", i))
        add_dir(os.path.join(auto, "cache", i), 0)
    return found[:200]


def sibling_clips(still):
    """Motion clips (no captions) made from a still: same stem, or same number in the same folder
    (S29.jpg -> S29.mp4; lip/still29.jpg -> lip/L29.mp4)."""
    d, stem = os.path.split(os.path.splitext(still)[0])
    out = [os.path.join(d, stem + ".mp4")]
    num = re.findall(r"\d+", stem)
    if num:
        for f in os.listdir(d):
            if f.endswith(".mp4") and re.findall(r"\d+", f[:-4]) == num[-1:]:
                out.append(os.path.join(d, f))
    return [p for p in dict.fromkeys(out) if os.path.exists(p)]


def strip_bars(img):
    """Crop black letterbox bars (top/bottom, left/right)."""
    g = np.asarray(img.convert("L"), np.float32)
    rows, cols = g.mean(1), g.mean(0)
    def span(v):
        idx = np.where(v > 10)[0]
        return (idx[0], idx[-1] + 1) if len(idx) else (0, len(v))
    t, b = span(rows); l, r = span(cols)
    if (b - t) < g.shape[0] * 0.6 or (r - l) < g.shape[1] * 0.6:
        return img
    if t > 4 or g.shape[0] - b > 4 or l > 4 or g.shape[1] - r > 4:
        return img.crop((l, t, r, b))
    return img


TS = (72, 128)


def _norm(a):
    a = a[: int(TS[1] * 0.55)]                      # top 55%: the caption band is lower
    a = a - a.mean()
    return a / (np.linalg.norm(a) + 1e-6)


def _fit916(img):
    """Centre-crop a PIL image to 9:16."""
    w, h = img.size
    if w / h > 9 / 16:
        nw = round(h * 9 / 16); l = (w - nw) // 2
        return img.crop((l, 0, l + nw, h))
    nh = round(w * 16 / 9); t = (h - nh) // 2
    return img.crop((0, t, w, t + nh))


def _thumb(img):
    g = _fit916(img).convert("L").resize(TS, Image.BILINEAR).filter(ImageFilter.GaussianBlur(1))
    return _norm(np.asarray(g, np.float32))


def _fine(img, ft, quick=False):
    """Best NCC of a still against the frame over Ken Burns zooms and offsets -> (score, (z, dx, dy))."""
    g = _fit916(img).convert("L").resize((288, 512), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
    best = (-1.0, (1.0, 0.0, 0.0))
    offs = [0.0] if quick else np.arange(-0.5, 0.51, 0.125)
    for z in np.arange(1.0, 1.42, 0.05):
        cw, ch = 288 / z, 512 / z
        for dx in offs:
            for dy in offs:
                l = (288 - cw) / 2 * (1 + dx); t = (512 - ch) / 2 * (1 + dy)
                a = np.asarray(g.resize(TS, Image.BILINEAR, box=(l, t, l + cw, t + ch)), np.float32)
                sc = float((ft * _norm(a)).sum())
                if sc > best[0]:
                    best = (sc, (float(z), float(dx), float(dy)))
    return best


def match_clean(frame, video, min_ncc=0.8, tmp=None):
    """Return (clean 1080x1920 picture, path, score) when a caption-free source matches the frame.
    Stills get a Ken Burns search; a still's sibling .mp4 (motion clip, no captions) is also sampled."""
    cands = clean_candidates(video)
    if not cands:
        return None
    ft = _thumb(frame)
    coarse = []
    for p in cands:
        try:
            im = Image.open(p)
            if not (0.45 <= im.width / im.height <= 0.66):
                continue
            im.draft("RGB", (360, 640))
            im = im.convert("RGB")
        except Exception:
            continue
        coarse.append((float((ft * _thumb(im)).sum()), p, im))
    coarse.sort(key=lambda r: -r[0])
    best = (-1.0, None, None)                     # score, path, how
    for sc0, p, im in coarse[:5]:
        sc, how = _fine(im, ft)
        if sc > best[0]:
            best = (sc, p, ("still", how))
        for clip in (sibling_clips(p) if tmp else []):
            d = ffprobe_duration(clip)
            for k in range(6):
                t = d * (k + 0.5) / 6
                q = os.path.join(tmp, "m.png")
                grab(clip, t, q, "288:-2")
                c = Image.open(q).convert("RGB"); c.load(); os.remove(q)
                sc, how = _fine(c, ft, quick=True)
                if sc > best[0]:
                    best = (sc, clip, ("clip", (t,) + how))
    if best[1] is None or best[0] < min_ncc:
        return None
    kind, how = best[2]
    if kind == "clip":
        q = os.path.join(tmp, "m.png")
        grab(best[1], how[0], q)
        im = Image.open(q).convert("RGB"); im.load(); os.remove(q)
        how = how[1:]
    else:
        im = Image.open(best[1]).convert("RGB")
    z, dx, dy = how
    im = _fit916(im)
    cw, ch = im.width / z, im.height / z
    l = (im.width - cw) / 2 * (1 + dx); t = (im.height - ch) / 2 * (1 + dy)
    im = im.resize((W, H), Image.LANCZOS, box=(l, t, l + cw, t + ch))
    return im, best[1], round(best[0], 3)


# ---------------------------------------------------------------- grade / helpers
def grade(img, P):
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
    a = np.clip(a * P["bright"], 0, 1)
    # contrast S-curve
    k = 0.55 if P["dark"] >= 0.8 else 0.3
    a = a + k * (a - 0.5) * (1 - np.abs(2 * a - 1)) * 0.9
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    sat = 1.12 if P["dark"] >= 0.8 else 1.18
    a = lum[..., None] + (a - lum[..., None]) * sat
    w = P["warm"]
    rb = float(a[..., 0].mean() / max(1e-3, a[..., 2].mean()))
    if rb > 1.3:                                  # already warm (lamp-lit art): don't push skin to orange
        w *= float(np.clip((1.7 - rb) / 0.4, 0.15, 1.0))
    a[..., 0] *= 1 + 0.07 * w
    a[..., 1] *= 1 + 0.015 * w
    a[..., 2] *= 1 - 0.10 * w
    # shadows a touch deeper for the dramatic look
    a = np.where(a < 0.25, a * (1 - 0.18 * min(P["dark"], 1.0)), a)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def vignette(img, strength):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.56) / (H * 0.62)) ** 2)
    v = 1 - strength * np.clip(d - 0.45, 0, 1) ** 1.6
    a = np.asarray(img).astype(np.float32) * v[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def gradient_fill(size, stops):
    """Vertical gradient image through the given colour stops."""
    w, h = size
    t = np.linspace(0, 1, h)[:, None]
    n = len(stops) - 1
    out = np.zeros((h, 1, 3), np.float32)
    for c in range(3):
        xs = np.linspace(0, 1, n + 1)
        out[..., c] = np.interp(t, xs, [s[c] for s in stops])
    return Image.fromarray(np.repeat(out, w, 1).astype(np.uint8))


# ---------------------------------------------------------------- text
def parse_title(title, P):
    lines = [s.strip() for s in title.split("|") if s.strip()]
    if not lines:
        die("empty --title")
    if len(lines) > 4:
        die("use at most 4 title lines")
    out, starred = [], False
    for s in lines:
        kind = "cream"
        if len(s) > 2 and s.startswith("*") and s.endswith("*"):
            kind, s, starred = "gold", s[1:-1].strip(), True
        elif len(s) > 2 and s.startswith("!") and s.endswith("!"):
            kind, s = ("red" if P["red"] else "gold"), s[1:-1].strip()
        out.append([kind, s])
    if not starred and not any(k == "gold" for k, _ in out):
        out[-1][0] = "gold"
    return out


def fit_font(path, text, max_w, max_size, min_size=40):
    size = max_size
    while size > min_size:
        f = ImageFont.truetype(path, size)
        box = f.getbbox(text, stroke_width=int(size * 0.07))
        if box[2] - box[0] <= max_w:
            return f, size
        size -= 4
    return ImageFont.truetype(path, min_size), min_size


def draw_title(canvas, lines, P, top, bottom_limit, font_file, arabic_file):
    """Draws the title lines centred from y=top; returns the bottom y of the text block."""
    max_w = int(W * 0.90)
    caps = {"cream": 150, "red": 170, "gold": 235}
    specs = []
    for kind, s in lines:
        fp = arabic_file if ARABIC_RE.search(s) else font_file
        f, size = fit_font(fp, s, max_w, caps[kind])
        specs.append([kind, s, fp, size])
    # cream/red lines: keep them a similar size to each other, and clearly smaller than gold
    gold_sz = min([sz for k, _, _, sz in specs if k == "gold"] or [200])
    for sp in specs:
        if sp[0] != "gold":
            sp[3] = max(56, min(sp[3], int(gold_sz * 0.80)))
    gap = lambda sz: int(sz * 0.06)
    height = lambda sz: int(sz * 1.08)
    total = sum(height(sp[3]) + gap(sp[3]) for sp in specs)
    avail = bottom_limit - top
    if total > avail:
        k = avail / total
        for sp in specs:
            sp[3] = max(40, int(sp[3] * k))
    y = top
    shadow = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shadow)
    layers = []
    for kind, s, fp, size in specs:
        f = ImageFont.truetype(fp, size)
        sw = max(6, int(size * 0.075))
        bb = f.getbbox(s, stroke_width=sw)
        tw = bb[2] - bb[0]
        x = (W - tw) // 2 - bb[0]
        ty = y - bb[1] + int(size * 0.02)
        sd.text((x + int(size * 0.05), ty + int(size * 0.07)), s, font=f, fill=255, stroke_width=sw + 4)
        layers.append((kind, s, f, sw, x, ty, size))
        y += height(size) + gap(size)
    # soft drop shadow
    sh = shadow.filter(ImageFilter.GaussianBlur(10))
    canvas.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh.point(lambda v: int(v * 0.85)))
    for kind, s, f, sw, x, ty, size in layers:
        m_fill = Image.new("L", (W, H), 0)
        m_str = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m_str).text((x, ty), s, font=f, fill=255, stroke_width=sw)
        ImageDraw.Draw(m_fill).text((x, ty), s, font=f, fill=255)
        bb = m_str.getbbox() or (0, 0, W, H)
        if kind == "red":
            # gold outer ring, then dark inner ring, then red fill
            m_out = Image.new("L", (W, H), 0)
            ImageDraw.Draw(m_out).text((x, ty), s, font=f, fill=255, stroke_width=sw + max(4, size // 28))
            canvas.paste(P["stroke"], (0, 0), m_out)
            gold = gradient_fill((W, bb[3] - bb[1] + 8), P["gold"])
            gl = Image.new("RGB", (W, H)); gl.paste(gold, (0, bb[1] - 4))
            canvas.paste(gl, (0, 0), m_str)
            inner = Image.new("L", (W, H), 0)
            ImageDraw.Draw(inner).text((x, ty), s, font=f, fill=255, stroke_width=max(2, sw // 3))
            canvas.paste(P["stroke"], (0, 0), inner)
            red = gradient_fill((W, bb[3] - bb[1] + 8), [tuple(min(255, c + 40) for c in P["red"]), P["red"],
                                                         tuple(int(c * 0.6) for c in P["red"])])
            rl = Image.new("RGB", (W, H)); rl.paste(red, (0, bb[1] - 4))
            canvas.paste(rl, (0, 0), m_fill)
            continue
        canvas.paste(P["stroke"], (0, 0), m_str)
        if kind == "gold":
            g = gradient_fill((W, bb[3] - bb[1] + 8), [P["gold"][0], P["gold"][1], P["gold"][1], P["gold"][2]])
            gl = Image.new("RGB", (W, H)); gl.paste(g, (0, bb[1] - 4))
            canvas.paste(gl, (0, 0), m_fill)
            # thin bright top-edge highlight for a metallic feel
            hi = m_fill.filter(ImageFilter.MinFilter(3))
            hi = Image.fromarray(np.clip(np.asarray(m_fill, np.int16) -
                                         np.roll(np.asarray(hi, np.int16), 3, axis=0), 0, 255).astype(np.uint8))
            canvas.paste((255, 250, 225), (0, 0), hi.point(lambda v: int(v * 0.5)))
        else:
            c = P["cream"]
            g = gradient_fill((W, bb[3] - bb[1] + 8), [tuple(min(255, v + 6) for v in c), c,
                                                       tuple(int(v * 0.86) for v in c)])
            gl = Image.new("RGB", (W, H)); gl.paste(g, (0, bb[1] - 4))
            canvas.paste(gl, (0, 0), m_fill)
    return y


def draw_badge(canvas, text, P, cy, badge_file, arabic_file):
    if not text:
        return cy
    if P["badge_upper"] and not ARABIC_RE.search(text):
        text = text.upper()
    fp = arabic_file if ARABIC_RE.search(text) else badge_file
    size = 40
    f = ImageFont.truetype(fp, size)
    while f.getlength(text) > W * 0.62 and size > 24:
        size -= 2
        f = ImageFont.truetype(fp, size)
    S = 2                                   # draw at 2x, then downsample for smooth edges
    tw = f.getlength(text)
    bw, bh = int(tw + 70), int(size * 1.75)
    tail = int(bh * 0.55)
    Wl, Hl = (bw + 2 * tail + 20) * S, (bh + 24) * S
    lay = Image.new("RGBA", (Wl, Hl), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ox, oy = (tail + 10) * S, 12 * S
    dk = P["badge_dark"] + (255,)
    gold = P["gold"][1] + (255,)
    # swallowtail ends, a bit lower than the band
    for side in (-1, 1):
        if side < 0:
            x0, x1 = ox - tail * S, ox + 14 * S
            pts = [(x0, oy + 10 * S), (x1, oy + 10 * S), (x1, oy + (bh + 10) * S), (x0, oy + (bh + 10) * S),
                   (x0 + int(tail * 0.45) * S, oy + (bh // 2 + 10) * S)]
        else:
            x0, x1 = ox + (bw - 14) * S, ox + (bw + tail) * S
            pts = [(x0, oy + 10 * S), (x1, oy + 10 * S), (x1 - int(tail * 0.45) * S, oy + (bh // 2 + 10) * S),
                   (x1, oy + (bh + 10) * S), (x0, oy + (bh + 10) * S)]
        d.polygon(pts, fill=dk, outline=gold, width=2 * S)
    # main band with gold border and an inner hairline
    d.rounded_rectangle([ox, oy, ox + bw * S, oy + bh * S], radius=8 * S, fill=P["badge"] + (255,),
                        outline=gold, width=4 * S)
    d.rounded_rectangle([ox + 9 * S, oy + 9 * S, ox + (bw - 9) * S, oy + (bh - 9) * S], radius=5 * S,
                        outline=P["gold"][0] + (170,), width=1 * S)
    # small gold diamonds either side of the text
    for dx in (ox + 20 * S, ox + (bw - 20) * S):
        cy2 = oy + bh * S // 2
        r = 6 * S
        d.polygon([(dx, cy2 - r), (dx + r, cy2), (dx, cy2 + r), (dx - r, cy2)], fill=gold)
    lay = lay.resize((Wl // S, Hl // S), Image.LANCZOS)
    dt = ImageDraw.Draw(lay)
    tb = f.getbbox(text)
    tx = (tail + 10) + (bw - (tb[2] - tb[0])) / 2 - tb[0]
    ty = 12 + (bh - (tb[3] - tb[1])) / 2 - tb[1]
    dt.text((tx + 2, ty + 3), text, font=f, fill=(0, 0, 0, 170))
    dt.text((tx, ty), text, font=f, fill=P["badge_text"] + (255,))
    x = (W - lay.width) // 2
    y = int(cy - lay.height / 2)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.6)).filter(ImageFilter.GaussianBlur(6)))
    canvas.paste(sh, (x + 4, y + 6), sh)
    canvas.paste(lay, (x, y), lay)
    return y + lay.height


def draw_frame(canvas, P):
    """Gold border and ornate corners, drawn in code at 2x."""
    S = 2
    lay = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(lay)
    m1, m2 = 26 * S, 40 * S
    d.rectangle([m1, m1, W * S - m1, H * S - m1], outline=255, width=3 * S)
    d.rectangle([m2, m2, W * S - m2, H * S - m2], outline=200, width=1 * S)
    L = 150 * S
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        cx = m1 if sx > 0 else W * S - m1
        cy = m1 if sy > 0 else H * S - m1
        P_ = lambda x, y: (cx + sx * x, cy + sy * y)

        def box(x0, y0, x1, y1):
            xs = sorted([cx + sx * x0, cx + sx * x1]); ys = sorted([cy + sy * y0, cy + sy * y1])
            return [xs[0], ys[0], xs[1], ys[1]]
        # thick L
        d.line([P_(0, 0), P_(L, 0)], fill=255, width=8 * S)
        d.line([P_(0, 0), P_(0, L)], fill=255, width=8 * S)
        # inner L
        d.line([P_(30 * S, 30 * S), P_(L - 20 * S, 30 * S)], fill=255, width=3 * S)
        d.line([P_(30 * S, 30 * S), P_(30 * S, L - 20 * S)], fill=255, width=3 * S)
        # quarter-circle flourish and a scroll curl at each arm end
        r = 52 * S
        start = {(1, 1): 0, (-1, 1): 90, (-1, -1): 180, (1, -1): 270}[(sx, sy)]
        d.arc([cx - r, cy - r, cx + r, cy + r], start, start + 90, fill=255, width=4 * S)
        rr = 14 * S
        for ax, ay in ((L, 0), (0, L)):
            ex, ey = P_(ax, ay)
            d.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], outline=255, width=4 * S)
            d.ellipse([ex - 5 * S, ey - 5 * S, ex + 5 * S, ey + 5 * S], fill=255)
        # diamond on the corner
        dx, dy = P_(30 * S, 30 * S)
        q = 16 * S
        d.polygon([(dx, dy - q), (dx + q, dy), (dx, dy + q), (dx - q, dy)], fill=255)
        # dots along the arms
        for t in (70, 95):
            for ax, ay in ((t * S, 14 * S), (14 * S, t * S)):
                ex, ey = P_(ax, ay)
                d.ellipse([ex - 4 * S, ey - 4 * S, ex + 4 * S, ey + 4 * S], fill=255)
    mask = lay.resize((W, H), Image.LANCZOS)
    # shadow, then metallic gold through the mask
    sh = mask.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.8))
    canvas.paste((0, 0, 0), (3, 4), sh)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (np.sin((xx + yy) / 140.0) + 1) / 2
    g0, g1, g2 = [np.array(c, np.float32) for c in P["gold"]]
    gold = np.where(t[..., None] > 0.5, g1 + (g0 - g1) * (t[..., None] - 0.5) * 2,
                    g2 + (g1 - g2) * t[..., None] * 2)
    canvas.paste(Image.fromarray(gold.astype(np.uint8)), (0, 0), mask)


# ---------------------------------------------------------------- compose
def compose(src, face, P, title_lines, badge, fonts):
    """src: 1080x1920 RGB (graded). face: (x,y,w,h) in src coords or None."""
    title_font, badge_font, arabic_font = fonts
    # measure the title block first on a scratch canvas to know where it ends
    scratch = Image.new("RGB", (W, H))
    badge_cy = 150
    title_top = badge_cy + 62 if badge else 120
    limit = int(H * 0.38) + 40
    title_bottom = draw_title(scratch, title_lines, P, title_top, limit, title_font, arabic_font)
    del scratch
    # shift the scene down so the face sits below the title
    head_top = int(face[1] - face[3] * 0.45) if face else int(H * 0.20)   # YuNet box starts at the brow
    need = title_bottom + 50
    dy = int(np.clip(need - head_top, 0, H * 0.36))
    scene = Image.new("RGB", (W, H))
    if dy > 0:
        # top fill: the frame's own top strip, stretched, heavily blurred and darkened
        strip = src.crop((0, 0, W, max(60, int(H * 0.25)))).resize((W, dy + 200)).filter(ImageFilter.GaussianBlur(40))
        strip = Image.fromarray((np.asarray(strip).astype(np.float32) * 0.55).astype(np.uint8))
        scene.paste(strip, (0, 0))
        m = Image.new("L", (W, H - dy), 255)
        ramp = np.clip(np.arange(H - dy)[:, None] / 160.0, 0, 1) * 255
        m = Image.fromarray(np.repeat(ramp, W, 1).astype(np.uint8))
        scene.paste(src.crop((0, 0, W, H - dy)), (0, dy), m)
    else:
        scene = src.copy()
    scene = vignette(scene, P["vignette"])
    a = np.asarray(scene).astype(np.float32)
    # dark gradient behind the title and at the bottom (reads on a phone, hides leftover captions)
    y = np.arange(H, dtype=np.float32)[:, None]
    tb = title_bottom + 140
    top = np.clip(1 - y / tb, 0, 1) ** 1.2 * (0.82 * min(1.0, P["dark"] + 0.1))
    bot = np.clip((y - H * 0.80) / (H * 0.20), 0, 1) ** 1.5 * 0.55 * P["dark"]
    a = a * (1 - np.maximum(top, bot))[..., None]
    scene = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # warm glow behind the title
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([W * 0.08, title_top - 40, W * 0.92, title_bottom + 40], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(110)).point(lambda v: int(v * 0.33))
    scene.paste(P["glow"], (0, 0), glow)
    draw_badge(scene, badge, P, badge_cy, badge_font, arabic_font)
    draw_title(scene, title_lines, P, title_top, limit, title_font, arabic_font)
    if P["frame"]:
        draw_frame(scene, P)
    return scene, dict(title_bottom=title_bottom, shift=dy)


def save_jpeg(img, out):
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    for q in (90, 86, 82, 78, 72, 66):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=q, optimize=True, progressive=True, subsampling=0 if q >= 86 else 2,
                 icc_profile=icc)
        if buf.tell() < 1_000_000:
            break
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(buf.getvalue())
    return buf.tell(), q


def main():
    ap = argparse.ArgumentParser(description="Make a 1080x1920 reel cover JPEG.")
    ap.add_argument("src", help="mp4 or still image")
    ap.add_argument("--title", required=True, help='"line1|LINE2|*gold line*"')
    ap.add_argument("--badge", default="", help='series + number, e.g. "Do Bhai · 1"')
    ap.add_argument("--t", type=float, default=None, help="frame time in seconds (mp4)")
    ap.add_argument("--brand", default="afroz", choices=sorted(BRANDS))
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-clean", action="store_true",
                    help="keep burned-in captions (default: use the matching clean source picture, else paint them out)")
    ap.add_argument("--arabic-verified", action="store_true")
    ap.add_argument("--face-y", type=float, default=None, help="override head top as a 0-1 fraction of height")
    args = ap.parse_args()
    try:
        os.nice(10)
    except OSError:
        pass
    P = BRANDS[args.brand]
    check_text(args.title, args.badge, args.brand, args.arabic_verified)
    lines = parse_title(args.title, P)
    fonts = (font_path(TITLE_FONTS), font_path(BADGE_FONTS), font_path(ARABIC_FONTS))
    if not os.path.exists(args.src):
        die("not found: " + args.src)
    tmp = tempfile.mkdtemp(prefix="reelcover_")
    try:
        info = {}
        is_video = args.src.lower().endswith((".mp4", ".mov", ".mkv", ".webm", ".m4v"))
        if is_video:
            if args.t is None:
                t, rows = pick_time(args.src, tmp)
                info["picked"] = round(t, 2)
            else:
                t = args.t
            p = os.path.join(tmp, "frame.png")
            grab(args.src, t, p)
            img = Image.open(p).convert("RGB")
            img.load()
            os.remove(p)
            img = strip_bars(img)
        else:
            img = Image.open(args.src).convert("RGB")
        # cover-fit to 1080x1920
        s = max(W / img.width, H / img.height)
        img = img.resize((max(W, round(img.width * s)), max(H, round(img.height * s))), Image.LANCZOS)
        l, tp = (img.width - W) // 2, (img.height - H) // 2
        img = img.crop((l, tp, l + W, tp + H))
        if not args.no_clean:
            m = match_clean(img, args.src, tmp=tmp) if is_video else None
            if m:
                img, info["clean_src"], info["match"] = m
            else:
                img, cleaned = clean_captions(img)
                info["captions_removed"] = cleaned
        face = union_faces(faces(np.asarray(img)))
        if args.face_y is not None:
            face = (0, int(args.face_y * H), W, 1)
        info["face"] = face
        img = grade(img, P)
        cover, lay = compose(img, face, P, lines, args.badge, fonts)
        info.update(lay)
        size, q = save_jpeg(cover, args.out)
        info.update(out=args.out, kb=size // 1024, quality=q)
        print(info)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
