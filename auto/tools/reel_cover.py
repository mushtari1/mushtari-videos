#!/usr/bin/env python3
"""Reel cover (thumbnail) maker: 1080x1920 sRGB JPEG under 1 MB, free and local (PIL + ffmpeg).

Every PAGE has its own family look and every SERIES inside a page has its own fixed style (user 2027-01-02:
"har ek series ka ek jaisa rakho", "Mushtari Neki ka alag ho, Gemstone ka alag ho, sab page pe ek jaisa nahi").
The style (fonts, colours, frame, badge shape, title layout, grade) comes from SERIES -> STYLES below.
The looks copy only a visual STYLE; never another page's content or claims.

Usage:
  python3 auto/tools/reel_cover.py <mp4 or still image> --title "line1|line2|*key line*" --badge "Do Bhai · 1" \
      [--series aakhri-call|do-bhai|sabaq|trend|asal-kahani|ghar-ki-kahaniyan|cartoons|neki|islamic-story|qasas|
                seerat|gems|gems-class|trader|money-files|cycles|wafa] \
      [--t <seconds>] [--brand afroz|neki|cartoons|gems|wafa|trader] --out <jpg> [--yt [<jpg>]]
--yt also writes a 1280x720 YouTube thumbnail in the same style (default <out>-yt.jpg), for youtube_update_video_thumbnail.
Without --series the series is guessed from the file id (AC.. aakhri-call, DB.. do-bhai, AS.. sabaq, IS.. islamic-story,
G.. gems, C.. cartoons, TI.. trend ...); else the brand's default style is used.

Title syntax: lines split with "|". A line in *stars* is the key line (default: the last line).
A line in !bangs! uses the style's accent colour.
--t      frame time for an mp4. Without it the tool samples 12 points (skips the first 1 s and the outro)
         and keeps the sharpest, most contrasty frame with a face.
--no-clean   keep burned-in captions. By default the tool looks for the caption-free picture or motion clip the
         video was made from (script scenes/shots, auto/clips/<ID>/, auto/cache/<ID>/) and uses it when it matches
         the frame; otherwise the caption band is detected and painted out.
Faces: OpenCV YuNet (MIT, 227 KB, fetched once into ~/.cache/reel_cover/, sha256-checked); a skin-tone
         fallback is used offline. --face-y 0.3 forces the head top (fraction of height).
         Styles with no_face (seerat, qasas) refuse a picture with a face.
--badge auto  badge = series name · running number in POSTING order (user 2027-01-02: "Do Bhai 1, phir 2 ...").
         The number comes from the series' plan file (posted_date order, not the file id: DB001 was the 6th Do Bhai
         posted), via auto/cover_series.json; a video not posted yet gets posted count + 1. A badge with no digit
         ("Money Files") is used as the label and numbered the same way. A badge with a digit is kept as given.
--fallback   never fails: the saved clean still of the video (auto/clips/<ID>, auto/cache/<ID>), else a title card in
         the series colours; no frame picking, no face check. COVER rule: retry once, then --fallback (no reel goes
         out without a cover).
--arabic-verified  allow Arabic/Urdu script in title/badge (the caller has checked the exact text).
Fonts: only free fonts already on the machine (Noto OFL, Poppins OFL, DejaVu); nothing is downloaded.
"""
import argparse, io, os, re, shutil, subprocess, sys, tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageCms

W, H = 1080, 1920
FONT_DIRS = ["/usr/share/fonts/truetype/noto", "/usr/share/fonts/truetype/poppins",
             "/usr/share/fonts/truetype/dejavu"]
FALLBACK_FONTS = ["NotoSerifDisplay-Black.ttf", "Poppins-ExtraBold.ttf", "DejaVuSans-Bold.ttf"]
ARABIC_FONTS = ["NotoNaskhArabic-SemiBold.ttf", "NotoNaskhArabic-Medium.ttf", "NotoNaskhArabic-Bold.ttf", "NotoNaskhArabic-Regular.ttf"]

# ---------------------------------------------------------------- series -> (style, brand for the word rules)
SERIES = {
    # Afroz Merchant page: each series its own look
    "aakhri-call":       ("thriller", "afroz"),
    "do-bhai":           ("village", "afroz"),
    "sabaq":             ("tender", "afroz"),
    "trend":             ("trend", "afroz"),
    "asal-kahani":       ("asal", "afroz"),
    "afroz":             ("classic", "afroz"),
    # Mushtari Cartoons page
    "ghar-ki-kahaniyan": ("kids_home", "cartoons"),
    "cartoons":          ("kids", "cartoons"),
    # Mushtari Neki page
    "neki":              ("neki", "neki"),
    "islamic-story":     ("neki", "neki"),
    "qasas":             ("qasas", "neki"),
    "seerat":            ("seerat", "neki"),
    # Mushtari Gems page
    "gems":              ("gems", "gems"),
    "gems-class":        ("gems_class", "gems"),
    # Mushtari Trader page
    "trader":            ("trader", "trader"),
    "money-files":       ("money_files", "trader"),
    "cycles":            ("trader", "trader"),
    # Mushtari Wafa page
    "wafa":              ("wafa", "wafa"),
}
ID_SERIES = [("AC", "aakhri-call"), ("DB", "do-bhai"), ("AS", "sabaq"), ("TI", "trend"), ("TY", "trend"),
             ("AK", "asal-kahani"), ("IS", "islamic-story"), ("QA", "qasas"), ("SE", "seerat"), ("GC", "gems-class"),
             ("GN", "gems"), ("G", "gems"), ("MF", "money-files"), ("CY", "cycles"), ("CS", "ghar-ki-kahaniyan"),
             ("F", "ghar-ki-kahaniyan"), ("C", "cartoons"), ("W", "wafa")]
BRAND_STYLE = {"afroz": "classic", "neki": "neki", "cartoons": "kids", "gems": "gems", "wafa": "wafa",
               "trader": "trader"}

GOLD = ((255, 236, 140), (246, 184, 36), (196, 118, 10))
BASE = dict(
    font="NotoSerifDisplay-Black.ttf", key_font=None, upper=False, align="center", pos="top",
    text=((255, 244, 222), (250, 238, 214), (215, 204, 184)), key=GOLD, accent=(214, 36, 30),
    stroke=(28, 12, 4), stroke_r=0.075, shadow=0.85, caps=(150, 235), ratio=0.80, key_fx="fill",
    box=(255, 214, 0), box_text=(12, 12, 12),
    badge="ribbon", badge_font="Poppins-ExtraBold.ttf", badge_fill=(178, 24, 24), badge_dark=(112, 12, 12),
    badge_line=(246, 184, 36), badge_text=(255, 244, 222), badge_upper=False,
    frame="gold_ornate", frame_col=GOLD,
    grade=dict(bright=1.0, contrast=0.5, sat=1.12, warm=1.0, sh=(0, 0, 0), sh_amt=0.0, hi=(255, 255, 255),
               hi_amt=0.0, lift=0.0, crush=0.18),
    vignette=0.55, top_dark=0.82, bot_dark=0.55, shade=(0, 0, 0), glow=(255, 170, 60), glow_amt=0.33,
    extras=(), footer=None, no_face=False, panel=None,
)
STYLES = {
    # Afroz default (the first approved look): cream + gold heavy serif, red ribbon, ornate gold corners
    "classic": {},
    # Aakhri Call thriller: cold teal night, condensed caps low-left, blood-red key line, scan lines, call pill
    "thriller": dict(
        font="NotoSans-ExtraCondensedBlack.ttf", upper=True, align="left", pos="low",
        text=((250, 252, 255), (236, 242, 248), (196, 208, 220)), key=((255, 70, 60), (214, 18, 24), (150, 6, 12)),
        stroke=(0, 0, 0), stroke_r=0.05, caps=(190, 250), ratio=0.70, key_fx="glitch",
        badge="call", badge_font="NotoSans-CondensedBlack.ttf", badge_fill=(206, 18, 26), badge_text=(255, 255, 255),
        badge_upper=True, frame="thriller",
        grade=dict(bright=0.98, contrast=0.75, sat=0.66, warm=-0.7, sh=(0, 44, 66), sh_amt=0.45, hi=(220, 235, 255),
                   hi_amt=0.10, lift=0.0, crush=0.30),
        vignette=0.75, top_dark=0.55, bot_dark=0.92, shade=(0, 8, 14), glow=(200, 20, 30), glow_amt=0.0,
        extras=("scanlines",), footer="MUSHTARI PRODUCTION"),
    # Do Bhai village: dusty evening, slab serif cream + mustard, wooden frame, wooden plank tag
    "village": dict(
        font="DejaVuSerif-Bold.ttf", upper=False,
        text=((255, 246, 222), (246, 232, 200), (214, 196, 160)), key=((255, 214, 96), (232, 160, 30), (186, 104, 12)),
        stroke=(46, 26, 10), stroke_r=0.08, caps=(135, 205), ratio=0.78,
        badge="plank", badge_font="DejaVuSerif-Bold.ttf", badge_text=(255, 240, 206), badge_upper=True,
        frame="wood",
        grade=dict(bright=1.0, contrast=0.45, sat=0.88, warm=0.9, sh=(60, 38, 16), sh_amt=0.22, hi=(255, 214, 140),
                   hi_amt=0.10, lift=0.05, crush=0.10),
        vignette=0.5, top_dark=0.75, bot_dark=0.5, shade=(34, 20, 8), glow=(230, 150, 50), glow_amt=0.25,
        extras=("dust",)),
    # Sabaq Kahani: tender navy + candle gold, elegant serif, thin double frame, rounded gold label with a heart
    "tender": dict(
        font="NotoSerifDisplay-SemiBold.ttf", key_font="NotoSerifDisplay-SemiBoldItalic.ttf",
        text=((255, 255, 255), (250, 250, 252), (226, 230, 240)), key=((255, 238, 190), (244, 206, 128), (214, 160, 80)),
        stroke=(10, 18, 46), stroke_r=0.03, shadow=0.75, caps=(140, 210), ratio=0.78, key_fx="glow",
        badge="rounded", badge_font="NotoSans-SemiBold.ttf", badge_fill=(240, 204, 130), badge_text=(18, 28, 64),
        badge_upper=True, frame="double", frame_col=((250, 226, 170), (236, 200, 128), (200, 158, 90)),
        grade=dict(bright=1.0, contrast=0.35, sat=0.85, warm=-0.3, sh=(14, 26, 80), sh_amt=0.6, hi=(255, 214, 150),
                   hi_amt=0.16, lift=0.04, crush=0.05),
        vignette=0.45, top_dark=0.85, bot_dark=0.4, shade=(8, 16, 48), glow=(255, 200, 120), glow_amt=0.30,
        extras=("heart",)),
    # Trend IG: bold modern sans caps, yellow highlight box on the key line, plain tag
    "trend": dict(
        font="NotoSansDisplay-Black.ttf", upper=True, text=(255, 255, 255), key=(12, 12, 12), stroke=(0, 0, 0),
        stroke_r=0.06, caps=(140, 180), ratio=0.9, key_fx="box", box=(255, 214, 0),
        badge="tag", badge_font="NotoSansDisplay-Black.ttf", badge_fill=(255, 214, 0), badge_text=(12, 12, 12),
        badge_upper=True, frame="none",
        grade=dict(bright=1.02, contrast=0.55, sat=1.15, warm=0.2, crush=0.12), vignette=0.35, glow_amt=0.0),
    # Asal Kahani: documentary sepia, serif caps, amber key, film-strip edges
    "asal": dict(
        font="NotoSerifDisplay-CondensedBlack.ttf", upper=True, text=(246, 240, 228),
        key=((255, 206, 120), (232, 150, 40), (170, 90, 10)), stroke=(20, 14, 8), stroke_r=0.06, caps=(160, 220),
        badge="tag", badge_font="NotoSans-CondensedBlack.ttf", badge_fill=(20, 16, 12), badge_text=(255, 196, 90),
        badge_upper=True, frame="film",
        grade=dict(bright=1.0, contrast=0.55, sat=0.45, warm=1.2, sh=(40, 28, 16), sh_amt=0.2, crush=0.2),
        vignette=0.6, glow_amt=0.0),
    # Mushtari Cartoons: bright, friendly, rounded, no scary mood
    "kids": dict(
        font="Poppins-ExtraBold.ttf", text=(255, 255, 255), key=((255, 246, 120), (255, 210, 20), (255, 160, 0)),
        stroke=(24, 40, 120), stroke_r=0.09, caps=(140, 190), ratio=0.82,
        badge="bubble", badge_fill=(255, 112, 60), badge_text=(255, 255, 255), frame="bubbly",
        grade=dict(bright=1.08, contrast=0.3, sat=1.2, warm=0.3, crush=0.0), vignette=0.12, top_dark=0.35,
        bot_dark=0.15, glow=(255, 250, 200), glow_amt=0.25),
    "kids_home": dict(
        font="Poppins-ExtraBold.ttf", text=(255, 255, 255), key=((255, 214, 236), (255, 120, 180), (220, 60, 130)),
        stroke=(70, 24, 90), stroke_r=0.09, caps=(140, 190), ratio=0.82,
        badge="bubble", badge_fill=(120, 80, 220), badge_text=(255, 255, 255), frame="bubbly",
        grade=dict(bright=1.08, contrast=0.3, sat=1.18, warm=0.4, crush=0.0), vignette=0.12, top_dark=0.35,
        bot_dark=0.15, glow=(255, 230, 240), glow_amt=0.25),
    # Mushtari Neki: calm green + white, no Arabic unless verified
    "neki": dict(
        font="NotoSerifDisplay-SemiBold.ttf", text=(255, 255, 255), key=((200, 255, 214), (120, 220, 150), (40, 160, 90)),
        stroke=(4, 40, 26), stroke_r=0.06, caps=(140, 200), ratio=0.8,
        badge="rounded", badge_font="NotoSans-SemiBold.ttf", badge_fill=(255, 255, 255), badge_text=(8, 90, 56),
        badge_upper=True, frame="star", frame_col=((255, 255, 255), (230, 245, 236), (190, 220, 200)),
        panel=dict(color=(8, 92, 58), alpha=222, line=(255, 255, 255)), top_dark=0.2,
        grade=dict(bright=1.02, contrast=0.35, sat=0.95, warm=0.1, sh=(0, 50, 34), sh_amt=0.25, crush=0.05),
        vignette=0.4, bot_dark=0.35, glow=(120, 220, 160), glow_amt=0.22),
    "qasas": dict(
        font="NotoSerifDisplay-ExtraCondensedBlack.ttf", upper=True, text=(246, 226, 190), key=GOLD,
        stroke=(30, 18, 6), stroke_r=0.06, caps=(170, 230), badge="tag", badge_font="NotoSans-CondensedBlack.ttf",
        badge_fill=(110, 70, 24), badge_text=(255, 232, 170), badge_upper=True, frame="sand",
        grade=dict(bright=0.95, contrast=0.7, sat=0.8, warm=1.1, sh=(40, 22, 6), sh_amt=0.3, crush=0.35),
        vignette=0.7, glow=(230, 170, 80), glow_amt=0.2, no_face=True),
    "seerat": dict(
        font="NotoSerifDisplay-SemiBold.ttf", text=(255, 255, 255), key=((255, 236, 170), (226, 190, 90), (170, 130, 40)),
        stroke=(6, 44, 28), stroke_r=0.05, caps=(140, 200), badge="rounded", badge_font="NotoSans-SemiBold.ttf",
        badge_fill=(226, 190, 90), badge_text=(8, 50, 32), badge_upper=True, frame="double",
        frame_col=((255, 236, 170), (226, 190, 90), (170, 130, 40)),
        grade=dict(bright=1.0, contrast=0.35, sat=0.9, warm=0.3, sh=(0, 60, 40), sh_amt=0.35, crush=0.05),
        vignette=0.45, glow=(200, 230, 160), glow_amt=0.25, no_face=True),
    # Mushtari Gems: black, emerald and gold luxury; gem shapes at the corners
    "gems": dict(
        font="NotoSerifDisplay-SemiBold.ttf", upper=True, text=(244, 240, 228),
        key=((255, 240, 190), (226, 186, 90), (160, 112, 30)), stroke=(0, 0, 0), stroke_r=0.04, caps=(120, 190),
        ratio=0.72, key_fx="glow", glow=(40, 170, 110), glow_amt=0.28,
        badge="lux", badge_font="NotoSans-SemiBold.ttf", badge_fill=(6, 64, 44), badge_line=(226, 186, 90),
        badge_text=(246, 222, 150), badge_upper=True, frame="lux",
        grade=dict(bright=0.98, contrast=0.6, sat=1.05, warm=0.0, sh=(0, 36, 24), sh_amt=0.3, crush=0.3),
        vignette=0.7, top_dark=0.88, bot_dark=0.6),
    "gems_class": dict(
        font="NotoSansDisplay-ExtraBold.ttf", upper=True, text=(240, 250, 246),
        key=((190, 255, 226), (60, 210, 150), (10, 140, 90)), stroke=(0, 0, 0), stroke_r=0.05, caps=(120, 180),
        ratio=0.78, badge="lux", badge_font="NotoSans-SemiBold.ttf", badge_fill=(0, 0, 0), badge_line=(60, 210, 150),
        badge_text=(190, 255, 226), badge_upper=True, frame="lux", frame_col=((190, 255, 226), (60, 210, 150), (10, 140, 90)),
        grade=dict(bright=1.0, contrast=0.55, sat=1.05, warm=-0.2, sh=(0, 30, 24), sh_amt=0.3, crush=0.25),
        vignette=0.65, glow=(60, 210, 150), glow_amt=0.2),
    # Mushtari Trader: navy and gold, a chart line at the bottom (never signals or promises)
    "trader": dict(
        font="NotoSans-CondensedExtraBold.ttf", upper=True, text=(236, 242, 252),
        key=((255, 234, 150), (240, 190, 50), (186, 126, 14)), stroke=(4, 10, 30), stroke_r=0.06, caps=(160, 220),
        badge="tag", badge_font="NotoSans-CondensedBlack.ttf", badge_fill=(240, 190, 50), badge_text=(8, 20, 50),
        badge_upper=True, frame="chart", frame_col=((255, 234, 150), (240, 190, 50), (186, 126, 14)),
        grade=dict(bright=1.0, contrast=0.5, sat=0.9, warm=-0.4, sh=(6, 20, 60), sh_amt=0.35, crush=0.2),
        vignette=0.55, glow=(60, 120, 230), glow_amt=0.25),
    "money_files": dict(
        font="NotoSans-ExtraCondensedBlack.ttf", upper=True, align="left", text=(236, 242, 252),
        key=((140, 255, 190), (40, 210, 120), (10, 140, 70)), stroke=(0, 0, 0), stroke_r=0.05, caps=(190, 250),
        ratio=0.72, badge="tag", badge_font="NotoSans-CondensedBlack.ttf", badge_fill=(40, 210, 120),
        badge_text=(4, 20, 12), badge_upper=True, frame="chart", frame_col=((140, 255, 190), (40, 210, 120), (10, 140, 70)),
        grade=dict(bright=0.98, contrast=0.6, sat=0.8, warm=-0.5, sh=(4, 18, 40), sh_amt=0.35, crush=0.25),
        vignette=0.6, glow_amt=0.0),
    # Mushtari Wafa: rose and dusk, italic serif, soft bokeh
    "wafa": dict(
        font="NotoSerifDisplay-SemiBoldItalic.ttf", text=(255, 240, 244),
        key=((255, 214, 220), (240, 140, 160), (190, 70, 100)), stroke=(50, 8, 24), stroke_r=0.04, caps=(140, 200),
        key_fx="glow", badge="rounded", badge_font="NotoSans-SemiBold.ttf", badge_fill=(190, 70, 100),
        badge_text=(255, 236, 240), badge_upper=True, frame="double",
        frame_col=((255, 214, 220), (240, 160, 176), (190, 90, 116)),
        grade=dict(bright=1.0, contrast=0.4, sat=0.95, warm=0.2, sh=(60, 14, 50), sh_amt=0.3, hi=(255, 200, 190),
                   hi_amt=0.12, crush=0.1),
        vignette=0.5, glow=(240, 140, 160), glow_amt=0.3, extras=("bokeh",)),
}


def style(name):
    s = dict(BASE)
    s.update(STYLES[name])
    g = dict(BASE["grade"]); g.update(STYLES[name].get("grade", {})); s["grade"] = g
    s["name"] = name
    return s


def series_for(path):
    base = os.path.basename(path).upper()
    for pre, ser in ID_SERIES:
        if re.match(pre + r"\d", base):
            return ser
    return None


# Words the covers never use (the style reference sold these; our rules forbid them everywhere).
BANNED_ALL = ["taweez", "taviz", "tawiz", "jadoo", "jadu", "jaadu", "kala ilm", "bandish", "love problem",
              "mohabbat ka amal", "wazifa for love", "istikhara service", "nazar utaar"]
BANNED_BRAND = {
    "gems": ["qismat", "kismat", "luck", "lucky", "naseeb", "taqdeer", "shifa", "ilaj", "ilaaj", "cure",
             "bimari", "beemari", "sehat", "health", "dolat", "daulat", "paisa", "paise", "amir", "ameer",
             "rizq", "wealth", "money", "fortune", "barkat", "power", "taqat", "rahu", "shani", "museebat", "nazar"],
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
        ya, yb = max(y0, y0 + a - 12), min(h, y0 + bb + 13, y0 + glyph.shape[0])  # stay inside the band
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
    if os.sep + "cache" + os.sep in d:           # cache parts (p*.mp4) are rendered WITH captions
        return []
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
def is_col(c):
    return isinstance(c[0], (int, np.integer))


def grade(img, S):
    G = S["grade"]
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
    a = np.clip(a * G["bright"], 0, 1)
    if G["lift"]:
        a = G["lift"] + a * (1 - G["lift"])
    k = G["contrast"]
    a = a + k * (a - 0.5) * (1 - np.abs(2 * a - 1)) * 0.9
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    a = lum[..., None] + (a - lum[..., None]) * G["sat"]
    w = G["warm"]
    rb = float(a[..., 0].mean() / max(1e-3, a[..., 2].mean()))
    if w > 0 and rb > 1.3:                        # already warm (lamp-lit art): don't push skin to orange
        w *= float(np.clip((1.7 - rb) / 0.4, 0.15, 1.0))
    a[..., 0] *= 1 + 0.07 * w
    a[..., 1] *= 1 + 0.015 * w
    a[..., 2] *= 1 - 0.10 * w
    lum = np.clip(a @ np.array([0.299, 0.587, 0.114], np.float32), 0, 1)[..., None]
    if G["sh_amt"]:
        t = G["sh_amt"] * (1 - lum) ** 2
        a = a * (1 - t) + np.array(G["sh"], np.float32) / 255 * t
    if G["hi_amt"]:
        t = G["hi_amt"] * lum ** 2
        a = a * (1 - t) + np.array(G["hi"], np.float32) / 255 * t
    if G["crush"]:
        a = np.where(a < 0.25, a * (1 - G["crush"]), a)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def vignette(img, strength):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.56) / (H * 0.62)) ** 2)
    v = 1 - strength * np.clip(d - 0.45, 0, 1) ** 1.6
    a = np.asarray(img).astype(np.float32) * v[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def gradient_fill(size, stops):
    """Vertical gradient image through the given colour stops (or one flat colour)."""
    w, h = size
    if is_col(stops):
        return Image.new("RGB", (w, h), tuple(stops))
    t = np.linspace(0, 1, max(2, h))[:, None]
    n = len(stops) - 1
    out = np.zeros((max(2, h), 1, 3), np.float32)
    for c in range(3):
        out[..., c] = np.interp(t, np.linspace(0, 1, n + 1), [s[c] for s in stops])
    return Image.fromarray(np.repeat(out, w, 1).astype(np.uint8))


def mid(c):
    return tuple(c) if is_col(c) else tuple(c[len(c) // 2])


def paste_grad(canvas, mask, stops):
    bb = mask.getbbox()
    if not bb:
        return
    g = gradient_fill((W, bb[3] - bb[1] + 2), stops)
    layer = Image.new("RGB", (W, H)); layer.paste(g, (0, bb[1]))
    canvas.paste(layer, (0, 0), mask)


def noise(shape, sx, sy, seed=7):
    import cv2
    rng = np.random.default_rng(seed)
    n = rng.random(shape, dtype=np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sigmaX=sx, sigmaY=sy)
    n = (n - n.min()) / (np.ptp(n) + 1e-6)
    return n


# ---------------------------------------------------------------- text
def parse_title(title):
    lines = [s.strip() for s in title.split("|") if s.strip()]
    if not lines:
        die("empty --title")
    if len(lines) > 4:
        die("use at most 4 title lines")
    out, starred = [], False
    for s in lines:
        kind = "text"
        if len(s) > 2 and s.startswith("*") and s.endswith("*"):
            kind, s, starred = "key", s[1:-1].strip(), True
        elif len(s) > 2 and s.startswith("!") and s.endswith("!"):
            kind, s = "accent", s[1:-1].strip()
        out.append([kind, s])
    if not starred and not any(k == "key" for k, _ in out):
        out[-1][0] = "key"
    return out


def layout_title(lines, S, fonts, max_w, max_h):
    """Sizes for each line so it fits max_w, key line biggest, whole block within max_h."""
    text_f, key_f, arabic_f = fonts
    specs = []
    for kind, s in lines:
        if S["upper"] and not ARABIC_RE.search(s):
            s = s.upper()
        fp = arabic_f if ARABIC_RE.search(s) else (key_f if kind == "key" else text_f)
        cap = S["caps"][1] if kind == "key" else S["caps"][0]
        pad = 1.25 if (kind == "key" and S["key_fx"] == "box") else 1.0
        size = cap
        while size > 44:
            f = ImageFont.truetype(fp, size)
            bb = f.getbbox(s, stroke_width=int(size * S["stroke_r"]))
            if (bb[2] - bb[0]) * pad + (size * 0.5 if pad > 1 else 0) <= max_w:
                break
            size -= 4
        specs.append([kind, s, fp, size])
    key_sz = min([sp[3] for sp in specs if sp[0] == "key"] or [200])
    for sp in specs:
        if sp[0] != "key":
            sp[3] = max(52, min(sp[3], int(key_sz * S["ratio"])))
    step = lambda sp: int(sp[3] * (1.32 if (sp[0] == "key" and S["key_fx"] == "box") else 1.12))
    total = sum(step(sp) for sp in specs)
    if total > max_h:
        k = max_h / total
        for sp in specs:
            sp[3] = max(40, int(sp[3] * k))
        total = sum(step(sp) for sp in specs)
    return specs, total, step


def render_title(canvas, specs, step, S, top, align, margin):
    shadow = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shadow)
    rows, y = [], top
    for kind, s, fp, size in specs:
        f = ImageFont.truetype(fp, size)
        sw = max(3, int(size * S["stroke_r"]))
        bb = f.getbbox(s, stroke_width=sw)
        tw = bb[2] - bb[0]
        boxpad = int(size * 0.18) if (kind == "key" and S["key_fx"] == "box") else 0
        x = (margin + boxpad - bb[0]) if align == "left" else (W - tw) // 2 - bb[0]
        ty = y - bb[1] + int(size * 0.04) + boxpad // 2
        sd.text((x + int(size * 0.04), ty + int(size * 0.06)), s, font=f, fill=255, stroke_width=sw + 3)
        rows.append((kind, s, f, sw, x, ty, size, bb, boxpad))
        y += step([kind, s, fp, size])
    if S["shadow"]:
        sh = shadow.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * S["shadow"]))
        canvas.paste((0, 0, 0), (0, 0), sh)
    for kind, s, f, sw, x, ty, size, bb, boxpad in rows:
        m_fill = Image.new("L", (W, H), 0); ImageDraw.Draw(m_fill).text((x, ty), s, font=f, fill=255)
        m_str = Image.new("L", (W, H), 0); ImageDraw.Draw(m_str).text((x, ty), s, font=f, fill=255, stroke_width=sw)
        fx = S["key_fx"] if kind == "key" else "fill"
        fill = S["key"] if kind == "key" else (S["accent"] if kind == "accent" else S["text"])
        if fx == "box":
            tb = m_fill.getbbox()
            d = ImageDraw.Draw(canvas)
            d.rounded_rectangle([tb[0] - boxpad, tb[1] - boxpad, tb[2] + boxpad, tb[3] + boxpad],
                                radius=int(size * 0.12), fill=S["box"])
            canvas.paste(S["box_text"], (0, 0), m_fill)
            continue
        if fx == "glitch":
            # cold cyan + red offset ghosts behind the red line, a few sliced bars
            cy = Image.new("L", (W, H), 0); ImageDraw.Draw(cy).text((x - 7, ty), s, font=f, fill=255)
            canvas.paste((40, 230, 255), (0, 0), cy.point(lambda v: int(v * 0.55)))
            canvas.paste(S["stroke"], (0, 0), m_str)
            paste_grad(canvas, m_fill, fill)
            tb = m_fill.getbbox()
            arr = np.asarray(canvas).copy()
            rng = np.random.default_rng(13)
            for _ in range(2):                    # thin slices only, the words must stay readable
                yy = int(rng.integers(tb[1] + (tb[3] - tb[1]) // 4, tb[1] + (tb[3] - tb[1]) * 3 // 4))
                hh = int(rng.integers(3, 6)); sh_ = int(rng.integers(6, 12)) * (1 if rng.random() > 0.5 else -1)
                arr[yy:yy + hh, tb[0]:tb[2]] = np.roll(arr[yy:yy + hh, tb[0]:tb[2]], sh_, axis=1)
            canvas.paste(Image.fromarray(arr))
            continue
        if fx == "glow":
            gl = m_fill.filter(ImageFilter.GaussianBlur(max(6, size // 10))).point(lambda v: int(min(255, v * 1.2)))
            canvas.paste(mid(fill), (0, 0), gl.point(lambda v: int(v * 0.55)))
        canvas.paste(S["stroke"], (0, 0), m_str)
        paste_grad(canvas, m_fill, fill)
    return y


def spaced_text(d, xy, text, f, fill, spacing):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + spacing
    return x


def spaced_len(text, f, spacing):
    return sum(f.getlength(c) for c in text) + spacing * max(0, len(text) - 1)


def draw_badge(canvas, text, S, cy, fonts, align="center", margin=80):
    """Badge in the style's shape; returns its (top, bottom)."""
    if not text:
        return cy, cy
    if S["badge_upper"] and not ARABIC_RE.search(text):
        text = text.upper()
    fp = fonts[2] if ARABIC_RE.search(text) else font_path([S["badge_font"]] + FALLBACK_FONTS)
    kind = S["badge"]
    size = 40 if kind in ("ribbon", "bubble", "plank") else 34
    spacing = 0 if kind in ("ribbon", "bubble") else 4
    f = ImageFont.truetype(fp, size)
    while spaced_len(text, f, spacing) > W * 0.6 and size > 22:
        size -= 2; f = ImageFont.truetype(fp, size)
    tw = spaced_len(text, f, spacing)
    S2 = 2
    icon = kind in ("call",) or (kind == "rounded" and "heart" in S["extras"])
    bh = int(size * 1.75)
    iw = bh if icon else 0
    bw = int(tw + 64 + iw)
    tail = int(bh * 0.55) if kind == "ribbon" else 0
    Wl, Hl = (bw + 2 * tail + 24), (bh + 28)
    lay = Image.new("RGBA", (Wl * S2, Hl * S2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ox, oy = (tail + 12) * S2, 12 * S2
    X0, Y0, X1, Y1 = ox, oy, ox + bw * S2, oy + bh * S2
    c = lambda col, a=255: tuple(col) + (a,)
    if kind == "ribbon":
        dk, gold = c(S["badge_dark"]), c(S["badge_line"])
        for side in (-1, 1):
            if side < 0:
                x0, x1 = X0 - tail * S2, X0 + 14 * S2
                pts = [(x0, Y0 + 10 * S2), (x1, Y0 + 10 * S2), (x1, Y1 + 10 * S2), (x0, Y1 + 10 * S2),
                       (x0 + int(tail * 0.45) * S2, (Y0 + Y1) // 2 + 10 * S2)]
            else:
                x0, x1 = X1 - 14 * S2, X1 + tail * S2
                pts = [(x0, Y0 + 10 * S2), (x1, Y0 + 10 * S2), (x1 - int(tail * 0.45) * S2, (Y0 + Y1) // 2 + 10 * S2),
                       (x1, Y1 + 10 * S2), (x0, Y1 + 10 * S2)]
            d.polygon(pts, fill=dk, outline=gold, width=2 * S2)
        d.rounded_rectangle([X0, Y0, X1, Y1], radius=8 * S2, fill=c(S["badge_fill"]), outline=gold, width=4 * S2)
        for dx in (X0 + 20 * S2, X1 - 20 * S2):
            r = 6 * S2; cy2 = (Y0 + Y1) // 2
            d.polygon([(dx, cy2 - r), (dx + r, cy2), (dx, cy2 + r), (dx - r, cy2)], fill=gold)
    elif kind == "call":
        d.rounded_rectangle([X0, Y0, X1, Y1], radius=(Y1 - Y0) // 2, fill=c(S["badge_fill"]))
        r = (Y1 - Y0) // 2 - 7 * S2
        cx, cyy = X0 + (Y1 - Y0) // 2, (Y0 + Y1) // 2
        d.ellipse([cx - r, cyy - r, cx + r, cyy + r], fill=(255, 255, 255, 255))
        # handset: a thick arc with two rounded ends
        rr = int(r * 0.55)
        d.arc([cx - rr, cyy - rr, cx + rr, cyy + rr], 100, 260, fill=c(S["badge_fill"]), width=int(r * 0.32))
        for ang in (100, 260):
            ex = cx + rr * np.cos(np.radians(ang)); ey = cyy + rr * np.sin(np.radians(ang))
            q = int(r * 0.2)
            d.ellipse([ex - q, ey - q, ex + q, ey + q], fill=c(S["badge_fill"]))
    elif kind == "plank":
        rng = np.random.default_rng(5)
        pts = [(X0 + int(rng.integers(0, 8)) * S2, Y0 + int(rng.integers(0, 5)) * S2),
               (X1 - int(rng.integers(0, 8)) * S2, Y0 + int(rng.integers(0, 5)) * S2),
               (X1 + 6 * S2, (Y0 + Y1) // 2), (X1 - int(rng.integers(0, 8)) * S2, Y1 - int(rng.integers(0, 5)) * S2),
               (X0 + int(rng.integers(0, 8)) * S2, Y1 - int(rng.integers(0, 5)) * S2), (X0 - 6 * S2, (Y0 + Y1) // 2)]
        m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
        n = noise((lay.size[1], lay.size[0]), 40, 1.2, seed=3)
        base = np.array([120, 76, 38], np.float32)
        tex = np.clip(base[None, None] * (0.7 + 0.6 * n[..., None]), 0, 255).astype(np.uint8)
        lay.paste(Image.fromarray(tex), (0, 0), m)
        d.polygon(pts, outline=(40, 22, 8, 255), width=3 * S2)
        for nx in (X0 + 14 * S2, X1 - 14 * S2):
            q = 5 * S2; ny = (Y0 + Y1) // 2
            d.ellipse([nx - q, ny - q, nx + q, ny + q], fill=(60, 60, 64, 255), outline=(170, 170, 176, 255), width=S2)
    elif kind in ("rounded", "bubble"):
        fill = c(S["badge_fill"])
        d.rounded_rectangle([X0, Y0, X1, Y1], radius=(Y1 - Y0) // 2, fill=fill,
                            outline=(255, 255, 255, 255) if kind == "bubble" else None,
                            width=5 * S2 if kind == "bubble" else 0)
        if icon:
            hx, hy, q = X0 + (Y1 - Y0) // 2 + 4 * S2, (Y0 + Y1) // 2, int((Y1 - Y0) * 0.2)
            col = c(S["badge_text"])
            d.ellipse([hx - q, hy - q, hx, hy], fill=col); d.ellipse([hx, hy - q, hx + q, hy], fill=col)
            d.polygon([(hx - q, hy - q // 2 + 2), (hx + q, hy - q // 2 + 2), (hx, hy + q)], fill=col)
    elif kind == "lux":
        d.rectangle([X0, Y0, X1, Y1], fill=c(S["badge_fill"]), outline=c(S["badge_line"]), width=2 * S2)
        d.rectangle([X0 + 6 * S2, Y0 + 6 * S2, X1 - 6 * S2, Y1 - 6 * S2], outline=c(S["badge_line"], 150), width=S2)
        for dx in (X0, X1):
            r = 9 * S2; cy2 = (Y0 + Y1) // 2
            d.polygon([(dx, cy2 - r), (dx + r, cy2), (dx, cy2 + r), (dx - r, cy2)], fill=c(S["badge_line"]))
    else:  # tag
        d.rectangle([X0, Y0, X1, Y1], fill=c(S["badge_fill"]))
    lay = lay.resize((Wl, Hl), Image.LANCZOS)
    dt = ImageDraw.Draw(lay)
    tb = f.getbbox(text)
    tx = tail + 12 + iw + (bw - iw - tw) / 2 - tb[0]
    ty = 12 + (bh - (tb[3] - tb[1])) / 2 - tb[1]
    if kind in ("ribbon", "plank", "bubble"):
        spaced_text(dt, (tx + 2, ty + 3), text, f, (0, 0, 0, 160), spacing)
    spaced_text(dt, (tx, ty), text, f, tuple(S["badge_text"]) + (255,), spacing)
    x = margin - (tail + 12) if align == "left" else (W - Wl) // 2
    y = int(cy - Hl / 2)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sh.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.55)).filter(ImageFilter.GaussianBlur(6)))
    canvas.paste(sh, (x + 3, y + 5), sh)
    canvas.paste(lay, (x, y), lay)
    return y + 12, y + 12 + bh


# ---------------------------------------------------------------- frames
def metal(mask, stops, canvas, shadow=True):
    if shadow:
        canvas.paste((0, 0, 0), (3, 4), mask.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.8)))
    if is_col(stops):
        canvas.paste(tuple(stops), (0, 0), mask); return
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = ((np.sin((xx + yy) / 140.0) + 1) / 2)[..., None]
    g0, g1, g2 = [np.array(c, np.float32) for c in stops]
    gold = np.where(t > 0.5, g1 + (g0 - g1) * (t - 0.5) * 2, g2 + (g1 - g2) * t * 2)
    canvas.paste(Image.fromarray(gold.astype(np.uint8)), (0, 0), mask)


def frame_gold_ornate(canvas, S):
    S2 = 2
    lay = Image.new("L", (W * S2, H * S2), 0)
    d = ImageDraw.Draw(lay)
    m1, m2 = 26 * S2, 40 * S2
    d.rectangle([m1, m1, W * S2 - m1, H * S2 - m1], outline=255, width=3 * S2)
    d.rectangle([m2, m2, W * S2 - m2, H * S2 - m2], outline=200, width=1 * S2)
    L = 150 * S2
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        cx = m1 if sx > 0 else W * S2 - m1
        cy = m1 if sy > 0 else H * S2 - m1
        P_ = lambda x, y: (cx + sx * x, cy + sy * y)
        d.line([P_(0, 0), P_(L, 0)], fill=255, width=8 * S2)
        d.line([P_(0, 0), P_(0, L)], fill=255, width=8 * S2)
        d.line([P_(30 * S2, 30 * S2), P_(L - 20 * S2, 30 * S2)], fill=255, width=3 * S2)
        d.line([P_(30 * S2, 30 * S2), P_(30 * S2, L - 20 * S2)], fill=255, width=3 * S2)
        r = 52 * S2
        start = {(1, 1): 0, (-1, 1): 90, (-1, -1): 180, (1, -1): 270}[(sx, sy)]
        d.arc([cx - r, cy - r, cx + r, cy + r], start, start + 90, fill=255, width=4 * S2)
        rr = 14 * S2
        for ax, ay in ((L, 0), (0, L)):
            ex, ey = P_(ax, ay)
            d.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], outline=255, width=4 * S2)
            d.ellipse([ex - 5 * S2, ey - 5 * S2, ex + 5 * S2, ey + 5 * S2], fill=255)
        dx, dy = P_(30 * S2, 30 * S2)
        q = 16 * S2
        d.polygon([(dx, dy - q), (dx + q, dy), (dx, dy + q), (dx - q, dy)], fill=255)
        for t in (70, 95):
            for ax, ay in ((t * S2, 14 * S2), (14 * S2, t * S2)):
                ex, ey = P_(ax, ay)
                d.ellipse([ex - 4 * S2, ey - 4 * S2, ex + 4 * S2, ey + 4 * S2], fill=255)
    metal(lay.resize((W, H), Image.LANCZOS), S["frame_col"], canvas)


def frame_double(canvas, S):
    S2 = 2
    lay = Image.new("L", (W * S2, H * S2), 0)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([30 * S2, 30 * S2, (W - 30) * S2, (H - 30) * S2], radius=26 * S2, outline=255, width=3 * S2)
    d.rounded_rectangle([44 * S2, 44 * S2, (W - 44) * S2, (H - 44) * S2], radius=18 * S2, outline=190, width=1 * S2)
    # small dot at the middle of each side
    for x, y in ((W // 2, 30), (W // 2, H - 30), (30, H // 2), (W - 30, H // 2)):
        q = 6 * S2
        d.ellipse([x * S2 - q, y * S2 - q, x * S2 + q, y * S2 + q], fill=255)
    metal(lay.resize((W, H), Image.LANCZOS), S["frame_col"], canvas, shadow=False)


def frame_wood(canvas, S):
    bw = 44
    n = noise((H, W), 50, 0.8, seed=11) * 0.7 + noise((H, W), 6, 0.6, seed=13) * 0.3
    nv = noise((H, W), 0.8, 50, seed=12) * 0.7 + noise((H, W), 0.6, 6, seed=14) * 0.3
    base = np.array([112, 72, 36], np.float32)
    ring = np.zeros((H, W), np.float32)
    ring[:bw] = 1; ring[-bw:] = 1; ring[:, :bw] = 1; ring[:, -bw:] = 1
    vert = np.zeros((H, W), bool); vert[:, :bw] = True; vert[:, -bw:] = True
    vert[:bw] = False; vert[-bw:] = False
    g = np.where(vert, nv, n)
    tex = base[None, None] * (0.45 + 1.1 * g[..., None])
    # plank seams every ~260 px along each bar
    seam = ((xx_ := np.arange(W)[None, :].repeat(H, 0)) % 260 < 3) & ~vert
    seam |= (np.arange(H)[:, None].repeat(W, 1) % 300 < 3) & vert
    tex[seam] *= 0.4
    # darker inner + outer edges for depth
    yy, xx = np.mgrid[0:H, 0:W]
    edge = np.minimum.reduce([yy, xx, H - 1 - yy, W - 1 - xx]).astype(np.float32)
    shade = 1 - 0.35 * np.clip(1 - np.abs(edge - bw / 2) / (bw / 2), 0, 1) ** 4
    shade = np.where(edge > bw - 5, 0.55, shade)
    tex = np.clip(tex * shade[..., None], 0, 255).astype(np.uint8)
    arr = np.asarray(canvas).copy()
    m = ring > 0
    arr[m] = tex[m]
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    # inner shadow + thin mustard line
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rectangle([bw, bw, W - bw, H - bw], outline=255, width=10)
    img.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.7)))
    d.rectangle([bw + 10, bw + 10, W - bw - 10, H - bw - 10], outline=mid(S["key"]), width=2)
    for x, y in ((bw // 2, bw // 2), (W - bw // 2, bw // 2), (bw // 2, H - bw // 2), (W - bw // 2, H - bw // 2)):
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(58, 56, 56), outline=(176, 170, 160), width=2)
    canvas.paste(img)


def frame_thriller(canvas, S, title_box):
    d = ImageDraw.Draw(canvas)
    red = mid(S["key"])
    # thin red corner brackets
    L, m = 70, 34
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        cx = m if sx > 0 else W - m; cy = m if sy > 0 else H - m
        d.line([(cx, cy), (cx + sx * L, cy)], fill=red, width=4)
        d.line([(cx, cy), (cx, cy + sy * L)], fill=red, width=4)
    # a broken red scan line above the badge
    y = title_box[0] - 110
    x = 60
    rng = np.random.default_rng(21)
    while x < W - 60:
        seg = int(rng.integers(40, 180)); gap = int(rng.integers(8, 30))
        dy = int(rng.integers(-3, 4)) if rng.random() > 0.7 else 0
        d.line([(x, y + dy), (min(W - 60, x + seg), y + dy)], fill=red, width=3)
        x += seg + gap


def frame_bubbly(canvas, S):
    S2 = 2
    lay = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([22 * S2, 22 * S2, (W - 22) * S2, (H - 22) * S2], radius=60 * S2,
                        outline=(255, 255, 255, 255), width=12 * S2)
    cols = [(255, 90, 90), (255, 200, 40), (60, 200, 120), (60, 160, 255), (190, 100, 255)]
    rng = np.random.default_rng(4)
    for i in range(26):
        side = i % 4
        t = rng.random()
        x = (60 + t * (W - 120)) if side < 2 else (44 if side == 2 else W - 44)
        y = (44 if side == 0 else H - 44) if side < 2 else 60 + t * (H - 120)
        r = int(rng.integers(6, 12)) * S2
        d.ellipse([x * S2 - r, y * S2 - r, x * S2 + r, y * S2 + r], fill=cols[i % 5] + (255,))
    lay = lay.resize((W, H), Image.LANCZOS)
    canvas.paste(lay, (0, 0), lay)


def star_pts(cx, cy, r):
    pts = []
    for i in range(16):
        a = np.pi * i / 8 - np.pi / 2
        rr = r if i % 2 == 0 else r * 0.62
        pts.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    return pts


def frame_star(canvas, S):
    S2 = 2
    lay = Image.new("L", (W * S2, H * S2), 0)
    d = ImageDraw.Draw(lay)
    d.rectangle([30 * S2, 30 * S2, (W - 30) * S2, (H - 30) * S2], outline=255, width=3 * S2)
    d.rectangle([42 * S2, 42 * S2, (W - 42) * S2, (H - 42) * S2], outline=170, width=1 * S2)
    for x, y in ((36, 36), (W - 36, 36), (36, H - 36), (W - 36, H - 36)):
        d.polygon(star_pts(x * S2, y * S2, 22 * S2), fill=255)
        d.polygon(star_pts(x * S2, y * S2, 10 * S2), fill=0)
    metal(lay.resize((W, H), Image.LANCZOS), S["frame_col"], canvas)


def frame_sand(canvas, S):
    S2 = 2
    lay = Image.new("L", (W * S2, H * S2), 0)
    d = ImageDraw.Draw(lay)
    for y in (40, 54, H - 54, H - 40):
        d.line([(80 * S2, y * S2), ((W - 80) * S2, y * S2)], fill=255, width=(3 if y in (40, H - 40) else 1) * S2)
    for y in (47, H - 47):
        q = 12 * S2
        d.polygon([(W // 2 * S2, y * S2 - q), (W // 2 * S2 + q, y * S2), (W // 2 * S2, y * S2 + q),
                   (W // 2 * S2 - q, y * S2)], fill=255)
    metal(lay.resize((W, H), Image.LANCZOS), S["frame_col"], canvas)
    a = np.asarray(canvas).astype(np.float32)
    g = np.random.default_rng(2).normal(0, 7, (H, W, 1)).astype(np.float32)
    canvas.paste(Image.fromarray(np.clip(a + g, 0, 255).astype(np.uint8)))


def frame_lux(canvas, S):
    S2 = 2
    lay = Image.new("L", (W * S2, H * S2), 0)
    d = ImageDraw.Draw(lay)
    d.rectangle([34 * S2, 34 * S2, (W - 34) * S2, (H - 34) * S2], outline=255, width=2 * S2)
    pts = [(34, 34), (W - 34, 34), (34, H - 34), (W - 34, H - 34), (W // 2, 34), (W // 2, H - 34),
           (34, H // 2), (W - 34, H // 2)]
    for i, (x, y) in enumerate(pts):
        q = (16 if i < 4 else 10) * S2
        cx, cy = x * S2, y * S2
        # faceted gem: diamond with an inner facet line
        d.polygon([(cx, cy - q), (cx + q, cy), (cx, cy + q), (cx - q, cy)], fill=255)
        d.line([(cx - q // 2, cy), (cx + q // 2, cy)], fill=0, width=S2)
    metal(lay.resize((W, H), Image.LANCZOS), S["frame_col"], canvas)


def frame_chart(canvas, S):
    S2 = 2
    lay = Image.new("L", (W * S2, H * S2), 0)
    d = ImageDraw.Draw(lay)
    d.rectangle([30 * S2, 30 * S2, (W - 30) * S2, (H - 30) * S2], outline=255, width=3 * S2)
    metal(lay.resize((W, H), Image.LANCZOS), S["frame_col"], canvas, shadow=False)
    # faint grid + a generic wavy line at the bottom (decoration only, no prices / signals)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for x in range(60, W - 40, 90):
        od.line([(x, H - 300), (x, H - 60)], fill=(255, 255, 255, 26), width=1)
    for y in range(H - 300, H - 50, 60):
        od.line([(50, y), (W - 50, y)], fill=(255, 255, 255, 26), width=1)
    xs = np.linspace(60, W - 60, 40)
    ys = H - 150 + 50 * np.sin(xs / 90.0) + 25 * np.sin(xs / 37.0)
    od.line(list(zip(xs, ys)), fill=mid(S["frame_col"]) + (150,), width=4)
    canvas.paste(ov, (0, 0), ov)


def frame_film(canvas, S):
    d = ImageDraw.Draw(canvas)
    for xs in ((0, 46), (W - 46, W)):
        d.rectangle([xs[0], 0, xs[1], H], fill=(10, 8, 6))
        for y in range(20, H, 64):
            d.rounded_rectangle([xs[0] + 12, y, xs[1] - 12, y + 34], radius=5, fill=(210, 196, 170))


def draw_frame(canvas, S, title_box):
    f = S["frame"]
    if f == "gold_ornate": frame_gold_ornate(canvas, S)
    elif f == "double": frame_double(canvas, S)
    elif f == "wood": frame_wood(canvas, S)
    elif f == "thriller": frame_thriller(canvas, S, title_box)
    elif f == "bubbly": frame_bubbly(canvas, S)
    elif f == "star": frame_star(canvas, S)
    elif f == "sand": frame_sand(canvas, S)
    elif f == "lux": frame_lux(canvas, S)
    elif f == "chart": frame_chart(canvas, S)
    elif f == "film": frame_film(canvas, S)


def extras_before_text(img, S):
    a = np.asarray(img).astype(np.float32)
    if "scanlines" in S["extras"]:
        a[::4] *= 0.82
    if "dust" in S["extras"]:
        rng = np.random.default_rng(9)
        g = rng.normal(0, 5, (H, W, 1)).astype(np.float32)
        a = a + g
        haze = np.linspace(0.10, 0, H)[:, None, None]
        a = a * (1 - haze) + np.array([214, 170, 110], np.float32) * haze
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if "bokeh" in S["extras"]:
        ov = Image.new("L", (W, H), 0)
        od = ImageDraw.Draw(ov)
        rng = np.random.default_rng(8)
        for _ in range(18):
            x, y, r = rng.integers(60, W - 60), rng.integers(60, int(H * 0.45)), rng.integers(14, 40)
            od.ellipse([x - r, y - r, x + r, y + r], fill=int(rng.integers(40, 110)))
        img.paste(mid(S["key"]), (0, 0), ov.filter(ImageFilter.GaussianBlur(6)))
    return img


# ---------------------------------------------------------------- compose
def compose(src, face, S, lines, badge, fonts):
    """src: 1080x1920 RGB (graded). face: (x,y,w,h) in src coords or None."""
    left = S["align"] == "left"
    margin = 80 if left else 0
    max_w = int(W * (0.84 if left else 0.90))
    low = S["pos"] == "low"
    footer_h = 90 if S["footer"] else 0
    if low:
        specs, total, step = layout_title(lines, S, fonts, max_w, int(H * 0.30))
        title_top = H - 110 - footer_h - total
        badge_cy = title_top - 56 if badge else title_top
    else:
        badge_cy = 150
        title_top = badge_cy + 66 if badge else 120
        specs, total, step = layout_title(lines, S, fonts, max_w, int(H * 0.38) + 40 - title_top)
    title_bottom = title_top + total
    # move the scene so the face stays clear of the title block (and of a panel's arch)
    clear = title_bottom + 50 + (130 if S["panel"] else 0)
    dy = 0
    if face:
        head_top = int(face[1] - face[3] * 0.45)          # YuNet box starts at the brow
        chin = int(face[1] + face[3] * 1.12)
        if low:
            dy = int(np.clip((badge_cy - 50) - chin, -H * 0.30, 0))
        else:
            dy = int(np.clip(clear - head_top, 0, H * 0.36))
    elif not low:
        dy = int(np.clip(clear - H * 0.20, 0, H * 0.36))
    scene = Image.new("RGB", (W, H))
    if dy > 0:
        strip = src.crop((0, 0, W, int(H * 0.25))).resize((W, dy + 200)).filter(ImageFilter.GaussianBlur(40))
        scene.paste(Image.fromarray((np.asarray(strip).astype(np.float32) * 0.55).astype(np.uint8)), (0, 0))
        ramp = np.clip(np.arange(H - dy)[:, None] / 160.0, 0, 1) * 255
        scene.paste(src.crop((0, 0, W, H - dy)), (0, dy), Image.fromarray(np.repeat(ramp, W, 1).astype(np.uint8)))
    elif dy < 0:
        up = -dy
        strip = src.crop((0, int(H * 0.75), W, H)).resize((W, up + 200)).filter(ImageFilter.GaussianBlur(40))
        scene.paste(Image.fromarray((np.asarray(strip).astype(np.float32) * 0.5).astype(np.uint8)), (0, H - up - 200))
        ramp = np.clip((H - up - 1 - np.arange(H - up))[:, None] / 160.0, 0, 1) * 255
        scene.paste(src.crop((0, up, W, H)), (0, 0), Image.fromarray(np.repeat(ramp, W, 1).astype(np.uint8)))
    else:
        scene = src.copy()
    scene = vignette(scene, S["vignette"])
    a = np.asarray(scene).astype(np.float32)
    y = np.arange(H, dtype=np.float32)[:, None]
    if low:
        top = np.clip(1 - y / 420, 0, 1) ** 1.5 * S["top_dark"]
        bot = np.clip((y - (badge_cy - 220)) / (H - badge_cy + 220), 0, 1) ** 0.9 * S["bot_dark"]
    else:
        top = np.clip(1 - y / (title_bottom + 140), 0, 1) ** 1.2 * S["top_dark"]
        bot = np.clip((y - H * 0.80) / (H * 0.20), 0, 1) ** 1.5 * S["bot_dark"]
    t = np.maximum(top, bot)[..., None]
    a = a * (1 - t) + np.array(S["shade"], np.float32) * t      # darken toward the style's shade colour
    scene = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    scene = extras_before_text(scene, S)
    if S["glow_amt"]:
        glow = Image.new("L", (W, H), 0)
        ImageDraw.Draw(glow).ellipse([W * 0.08, title_top - 40, W * 0.92, title_bottom + 40], fill=255)
        glow = glow.filter(ImageFilter.GaussianBlur(110)).point(lambda v: int(v * S["glow_amt"]))
        scene.paste(S["glow"], (0, 0), glow)
    if S["panel"]:                                    # a solid arch-bottomed panel behind the title (Neki)
        P = S["panel"]
        pb, depth = title_bottom + 40, 70
        xs = np.linspace(0, W, 60)
        edge = [(float(x), float(pb + depth * (1 - ((x - W / 2) / (W / 2)) ** 2))) for x in xs]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.polygon([(0, 0), (W, 0)] + edge[::-1], fill=tuple(P["color"]) + (P["alpha"],))
        sh = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sh).line(edge, fill=200, width=16)
        scene.paste((0, 0, 0), (0, 10), sh.filter(ImageFilter.GaussianBlur(12)))
        scene.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(scene)
        d.line([(x, y + 14) for x, y in edge], fill=tuple(P["line"]), width=3)
        d.polygon(star_pts(W / 2, pb + depth + 14, 20), fill=tuple(P["line"]))
    if S["frame"] in ("wood", "film"):                # opaque frames go under the text
        draw_frame(scene, S, (title_top, title_bottom))
    draw_badge(scene, badge, S, badge_cy, fonts, "left" if left else "center", margin)
    render_title(scene, specs, step, S, title_top, "left" if left else "center", margin)
    if S["footer"]:
        f = ImageFont.truetype(font_path(["NotoSans-CondensedBold.ttf"] + FALLBACK_FONTS), 30)
        tw = spaced_len(S["footer"], f, 8)
        d = ImageDraw.Draw(scene)
        fy = H - 96
        d.line([(W / 2 - tw / 2 - 70, fy + 18), (W / 2 - tw / 2 - 20, fy + 18)], fill=mid(S["key"]), width=3)
        d.line([(W / 2 + tw / 2 + 20, fy + 18), (W / 2 + tw / 2 + 70, fy + 18)], fill=mid(S["key"]), width=3)
        spaced_text(d, (W / 2 - tw / 2, fy), S["footer"], f, (232, 238, 244), 8)
    if S["frame"] not in ("wood", "film", "none"):
        draw_frame(scene, S, (title_top, title_bottom))
    return scene, dict(title=(title_top, title_bottom), shift=dy)


def yt_compose(src, face, S, lines, badge, fonts):
    """1280x720 YouTube variant in the same series style: the subject on the right, the title beside it."""
    global W, H
    W0, H0 = W, H
    W, H = 1280, 720
    try:
        S = dict(S); S["panel"] = None
        fcx = (face[0] + face[2] / 2) / src.width if face else 0.5
        fcy = (face[1] + face[3] / 2) / src.height if face else 0.38
        # background: the same picture, wide, blurred and darkened
        k = 1280 / src.width
        bg = src.resize((1280, round(src.height * k)), Image.LANCZOS)
        t = int(np.clip(fcy * bg.height - 360, 0, bg.height - 720))
        bg = bg.crop((0, t, 1280, t + 720)).filter(ImageFilter.GaussianBlur(28))
        bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.55).astype(np.uint8))
        # subject panel on the right, cropped around the face
        pw, ph = 700, 720
        cw = src.width
        ch = int(cw * ph / pw)
        if face:
            cw = int(min(src.width, max(face[2] * 2.6, src.width * 0.7)))
            ch = int(cw * ph / pw)
        cx = int(np.clip(fcx * src.width - cw / 2, 0, src.width - cw))
        cy = int(np.clip(fcy * src.height - ch * 0.42, 0, src.height - ch))
        panel = src.crop((cx, cy, cx + cw, cy + ch)).resize((pw, ph), Image.LANCZOS)
        ramp = np.clip(np.arange(pw)[None, :] / 180.0, 0, 1) * 255
        scene = bg.copy()
        scene.paste(panel, (W - pw, 0), Image.fromarray(np.repeat(ramp, ph, 0).astype(np.uint8)))
        scene = vignette(scene, S["vignette"] * 0.7)
        a = np.asarray(scene).astype(np.float32)
        x = np.arange(W, dtype=np.float32)[None, :]
        tt = (np.clip(1 - x / 780, 0, 1) ** 1.1 * max(0.6, S["top_dark"]))[..., None]
        a = a * (1 - tt) + np.array(S["shade"], np.float32) * tt
        scene = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        scene = extras_before_text(scene, S)
        margin = 64
        specs, total, step = layout_title(lines, S, fonts, 600, 430)
        bh = 70 if badge else 0
        top = int((H - total - bh) / 2 + bh)
        if S["frame"] in ("wood", "film"):
            draw_frame(scene, S, (top, top + total))
        if S["glow_amt"]:
            glow = Image.new("L", (W, H), 0)
            ImageDraw.Draw(glow).ellipse([0, top - 60, 700, top + total + 60], fill=255)
            scene.paste(S["glow"], (0, 0), glow.filter(ImageFilter.GaussianBlur(90)).point(
                lambda v: int(v * S["glow_amt"])))
        draw_badge(scene, badge, S, top - 44, fonts, "left", margin)
        render_title(scene, specs, step, S, top, "left", margin)
        if S["footer"]:
            f = ImageFont.truetype(font_path(["NotoSans-CondensedBold.ttf"] + FALLBACK_FONTS), 22)
            spaced_text(ImageDraw.Draw(scene), (margin, H - 62), S["footer"], f, (232, 238, 244), 6)
        if S["frame"] not in ("wood", "film", "none"):
            draw_frame(scene, S, (top, top + total))
        return scene
    finally:
        W, H = W0, H0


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


# ---------------------------------------------------------------- badge auto-numbering (auto/cover_series.json)


def _plan_items(o):
    if isinstance(o, dict):
        if ("id" in o or "key" in o) and ("file" in o or "status" in o):
            yield o
            return
        for v in o.values():
            yield from _plan_items(v)
    elif isinstance(o, list):
        for v in o:
            yield from _plan_items(v)


def _is_posted(e):
    st = str(e.get("status") or "")
    return st.startswith("posted") or bool(e.get("posted_date")) or isinstance(e.get("posted"), dict)


def _posted_order(cfg):
    """Posted items of one series in posting order: (date, file index). Missing dates inherit the previous one."""
    items = list(_plan_items(read_json(os.path.join(ROOT, cfg["plan"]))))
    idf, pre, last, out = cfg.get("id_field", "id"), cfg.get("prefix"), "", []
    for i, e in enumerate(items):
        iid = str(e.get(idf) or e.get("id") or "")
        if pre and not re.match(re.escape(pre) + r"\d", iid):
            continue
        d = ""
        for k in ("posted_date", "posted_utc", "posted_at", "date"):
            if isinstance(e.get(k), str) and re.match(r"\d{4}-\d\d-\d\d", e[k]):
                d = e[k][:10]
                break
        d = d or last
        last = d
        if _is_posted(e):
            out.append((d, i, iid, os.path.normpath(e.get("file") or "")))
    out.sort(key=lambda r: (r[0], r[1]))
    return out


def read_json(path):
    import json
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def auto_badge(src, series, label=None):
    """'<label> · <n>': n = this video's place in its series' posting order, or posted count + 1 if not posted yet."""
    import glob as _glob
    cfg_all = read_json(os.path.join(ROOT, "auto", "cover_series.json"))
    table = cfg_all["series"]
    rel = os.path.normpath(os.path.relpath(os.path.abspath(src), ROOT))
    for key, cfg in table.items():                       # 1) the video is in a plan file / glob
        if "glob" in cfg:
            files = sorted(os.path.normpath(os.path.relpath(f, ROOT)) for f in _glob.glob(os.path.join(ROOT, cfg["glob"])))
            if rel in files:
                return "%s · %d" % (label or cfg["label"], files.index(rel) + 1), key
            continue
        rows = _posted_order(cfg)
        for n, r in enumerate(rows, 1):
            if r[3] == rel:
                return "%s · %d" % (label or cfg["label"], n), key
    key = series if series in table else cfg_all.get("style_default", {}).get(series)   # 2) new post: count + 1
    if key not in table:
        die("--badge auto: %s is in no plan file and series %r is not in auto/cover_series.json; "
            "add it there or pass the badge with its number" % (rel, series))
    cfg = table[key]
    if "glob" in cfg:
        n = len([f for f in _glob.glob(os.path.join(ROOT, cfg["glob"])) if os.path.normpath(os.path.relpath(f, ROOT)) != rel]) + 1
    else:
        n = len(_posted_order(cfg)) + 1
    return "%s · %d" % (label or cfg["label"], n), key


def fallback_picture(src, S, faces_ok):
    """--fallback: never fails. A clean still our pipeline saved for this video (auto/clips/<ID>, auto/cache/<ID>),
    else a title card in the series colours (no picture). Styles with no_face always get the title card."""
    if faces_ok:
        try:
            vid = os.path.basename(src).split("-")[0]
            for p in clean_candidates(src):
                if os.sep + vid + os.sep not in p:      # only this video's own stills, never a look-alike id
                    continue
                try:
                    img = Image.open(p).convert("RGB")
                    s = max(W / img.width, H / img.height)
                    img = img.resize((max(W, round(img.width * s)), max(H, round(img.height * s))), Image.LANCZOS)
                    l, tp = (img.width - W) // 2, (img.height - H) // 2
                    return img.crop((l, tp, l + W, tp + H)), p
                except Exception:
                    continue
        except Exception:
            pass
    dark = tuple(max(0, int(c * 0.35)) for c in mid(S["badge_fill"]))
    deep = tuple(max(0, int(c * 0.12)) for c in mid(S["badge_fill"]))
    card = gradient_fill((W, H), [deep, dark, deep])
    return vignette(card, 0.6) if S.get("vignette") is not None else card, "title card"


def main():
    ap = argparse.ArgumentParser(description="Make a 1080x1920 reel cover JPEG.")
    ap.add_argument("src", help="mp4 or still image")
    ap.add_argument("--title", required=True, help='"line1|line2|*key line*"')
    ap.add_argument("--badge", default="", help='series + number, e.g. "Do Bhai · 6"; "auto" (or a label with no '
                    'number) = series label · running number in posting order from auto/cover_series.json')
    ap.add_argument("--series", default=None, choices=sorted(SERIES), help="fixed look per series (see SERIES)")
    ap.add_argument("--t", type=float, default=None, help="frame time in seconds (mp4)")
    ap.add_argument("--brand", default=None, choices=sorted(BRAND_STYLE), help="page word rules (default: series)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-clean", action="store_true",
                    help="keep burned-in captions (default: use the matching clean source picture, else paint them out)")
    ap.add_argument("--arabic-verified", action="store_true")
    ap.add_argument("--fallback", action="store_true",
                    help="always succeeds: saved clean still of this video, else a title card in the series colours "
                         "(no frame picking, no face check); use after the normal run failed twice")
    ap.add_argument("--face-y", type=float, default=None, help="override head top as a 0-1 fraction of height")
    ap.add_argument("--yt", nargs="?", const="auto", default=None,
                    help="also write a 1280x720 YouTube thumbnail (default path: <out>-yt.jpg)")
    args = ap.parse_args()
    try:
        os.nice(10)
    except OSError:
        pass
    series = args.series or series_for(args.src)
    if series:
        sname, brand = SERIES[series]
        brand = args.brand or brand
    else:
        brand = args.brand or "afroz"
        sname = BRAND_STYLE[brand]
    S = style(sname)
    if args.badge.strip().lower() == "auto" or (args.badge.strip() and not re.search(r"\d", args.badge)):
        lab = None if args.badge.strip().lower() == "auto" else args.badge.strip()
        args.badge, ckey = auto_badge(args.src, series, lab)
        print("badge (auto, %s): %s" % (ckey, args.badge))
    check_text(args.title, args.badge, brand, args.arabic_verified)
    lines = parse_title(args.title)
    fonts = (font_path([S["font"]] + FALLBACK_FONTS), font_path([S["key_font"] or S["font"]] + FALLBACK_FONTS),
             font_path(ARABIC_FONTS))
    if not os.path.exists(args.src):
        die("not found: " + args.src)
    tmp = tempfile.mkdtemp(prefix="reelcover_")
    try:
        info = dict(series=series, style=sname, brand=brand)
        is_video = args.src.lower().endswith((".mp4", ".mov", ".mkv", ".webm", ".m4v"))
        if args.fallback:
            img, info["fallback"] = fallback_picture(args.src, S, not S["no_face"])
            face = (0, int(0.45 * H), W, 1)     # keep the picture under the title, no detection
            img = grade(img, S)
            cover, lay = compose(img, face, S, lines, args.badge, fonts)
            size, q = save_jpeg(cover, args.out)
            info.update(out=args.out, kb=size // 1024, quality=q)
            if args.yt:
                yt_out = os.path.splitext(args.out)[0] + "-yt.jpg" if args.yt == "auto" else args.yt
                ysize, _ = save_jpeg(yt_compose(img, face, S, lines, args.badge, fonts), yt_out)
                info.update(yt=yt_out, yt_kb=ysize // 1024)
            print(info)
            return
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
        if face and S["no_face"]:
            die(f"the {sname} style is for pictures without people (a face was found); choose another frame")
        if args.face_y is not None:
            face = (0, int(args.face_y * H), W, 1)
        info["face"] = face
        img = grade(img, S)
        cover, lay = compose(img, face, S, lines, args.badge, fonts)
        info.update(lay)
        size, q = save_jpeg(cover, args.out)
        info.update(out=args.out, kb=size // 1024, quality=q)
        if args.yt:
            yt_out = os.path.splitext(args.out)[0] + "-yt.jpg" if args.yt == "auto" else args.yt
            ysize, _ = save_jpeg(yt_compose(img, face, S, lines, args.badge, fonts), yt_out)
            info.update(yt=yt_out, yt_kb=ysize // 1024)
        print(info)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
