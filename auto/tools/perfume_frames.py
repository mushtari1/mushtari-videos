"""Pre-place the REAL perfume photo frames for a Mushtari Perfume reel (run BEFORE cinema_engine.py).

Usage:  python3 auto/tools/perfume_frames.py auto/perfume/<id>-<slug>.json

cinema_engine.py skips image generation when auto/cache/<id>/i{k}.png already exists. Every scene with
"real": "wide" | "close" | "card" gets its picture made here from the real product photo ("photo" in the
episode JSON). The photo is only scaled and placed (never redrawn, recoloured or retouched), so the label
stays exact. Around it: a blurred, darkened copy of the same photo fills the 9:16 frame.
The outro ("img_from_scene": 99) gets i99.png, a dark-gold blurred background for the engine's Urdu end text.

Layout notes: the engine zooms stills by 1.18-1.35x, so all card text sits inside y 290-1460 (the
engine's own @handle line is at y 1800).
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(AUTO)
W, H = 1080, 1920
GOLD, GOLD_L, CREAM = (232, 190, 92), (246, 220, 150), (239, 230, 210)
SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-SemiBold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"
SANS_M = "/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf"


def font(path, size):
    try: return ImageFont.truetype(path, size)
    except OSError: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", size)


def backdrop(photo, dark=0.42, blur=46):
    """Blurred, darkened, slightly warm copy of the same photo, covering 1080x1920."""
    s = max(W / photo.width, H / photo.height)
    bg = photo.resize((int(photo.width * s) + 1, int(photo.height * s) + 1), Image.LANCZOS)
    l, t = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(blur))
    bg = ImageEnhance.Brightness(bg).enhance(dark)
    warm = Image.new("RGB", (W, H), (60, 40, 10))
    return Image.blend(bg, warm, 0.18)


def feather_mask(w, h, edge):
    """Opaque centre, soft fade only in the outer `edge` px (the photo's dark backdrop, never the bottle)."""
    a = np.ones((h, w), np.float32)
    ramp = np.linspace(0, 1, edge, dtype=np.float32)
    a[:edge, :] *= ramp[:, None]; a[-edge:, :] *= ramp[::-1][:, None]
    a[:, :edge] *= ramp[None, :]; a[:, -edge:] *= ramp[::-1][None, :]
    return Image.fromarray((a * 255).astype(np.uint8), "L")


def place(canvas, photo, size, x, y, edge=90):
    p = photo.resize((size, size), Image.LANCZOS)
    canvas.paste(p, (x, y), feather_mask(size, size, edge))


def ctext(d, y, text, f, fill, spacing=0):
    if spacing:
        widths = [d.textlength(c, font=f) for c in text]; tw = sum(widths) + spacing * (len(text) - 1); x = (W - tw) / 2
        for c, w in zip(text, widths): d.text((x, y), c, font=f, fill=fill); x += w + spacing
    else:
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def card(photo, ep):
    img = backdrop(photo, dark=0.30)
    place(img, photo, 640, (W - 640) // 2, 290, edge=100)      # bottle, unaltered
    d = ImageDraw.Draw(img)
    d.line((320, 952, 760, 952), fill=GOLD, width=2)
    ctext(d, 966, "MUSHTARI", font(SERIF, 42), GOLD_L, spacing=10)
    name = ep["perfume"]; size = 88
    while size > 52 and d.textlength(name, font=font(SERIF, size)) > 740: size -= 4
    ctext(d, 1020, name, font(SERIF, size), GOLD)
    ctext(d, 1140, "Eau de Parfum  ·  100 ml", font(SANS_M, 34), CREAM)
    d.rounded_rectangle((310, 1200, 770, 1280), 40, fill=GOLD)
    ctext(d, 1213, "Price: DM karein", font(SANS, 40), (26, 18, 6))
    ctext(d, 1305, "WhatsApp 0325 1556666", font(SANS, 42), (255, 255, 255))
    ctext(d, 1368, "@mushtariperfume", font(SANS, 38), GOLD_L)
    ctext(d, 1424, "mushtariperfume.com", font(SANS_M, 30), (200, 190, 170))
    return img


def main(epf):
    ep = json.load(open(epf, encoding="utf-8"))
    photo = Image.open(os.path.join(ROOT, ep["photo"])).convert("RGB")
    wd = os.path.join(AUTO, "cache", ep["id"]); os.makedirs(wd, exist_ok=True)
    for k, s in enumerate(ep["scenes"]):
        kind = s.get("real")
        if not kind: continue
        if kind == "wide":    # whole photo, full width, centred
            img = backdrop(photo); place(img, photo, 1080, 0, (H - 1080) // 2, edge=110)
        elif kind == "close": # same photo larger: label fills the middle of the frame
            img = backdrop(photo); place(img, photo, 1500, (W - 1500) // 2, (H - 1500) // 2 - 60, edge=120)
        elif kind == "card":
            img = card(photo, ep)
        else: raise SystemExit(f"unknown real kind {kind}")
        img.save(os.path.join(wd, f"i{k}.png")); print("real photo frame", f"i{k}.png", kind)
    if ep.get("outro", {}).get("img_from_scene") == 99:
        img = backdrop(photo, dark=0.55, blur=60); img.save(os.path.join(wd, "i99.png")); print("outro i99.png")
    missing = [k for k, s in enumerate(ep["scenes"]) if s.get("real") and not os.path.exists(os.path.join(wd, f"i{k}.png"))]
    if missing: raise SystemExit(f"real frames missing: {missing}")


if __name__ == "__main__":
    main(sys.argv[1])
