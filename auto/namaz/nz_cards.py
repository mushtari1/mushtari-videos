# NAMAZ SERIES CARDS (NZ001+): free on-screen cards for the scenes with a "card" key.
# Arabic is NEVER voiced: the dua words are only shown here (Naskh Arabic + Roman + Urdu meaning + Sahih reference).
# For every card scene it writes cache/<id>/c<k>.mp4 (picture with a slow push-in + the card), which cinema_engine then uses
# as that scene's clip (no paid call: no "motion"/"veo" key). Run AFTER the voice lines exist (cache/<id>/v<k>.mp3):
#   cd auto && python3 namaz/nz_cards.py namaz/<id>-<slug>.json            (add --preview to write only card PNGs)
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AUTO); sys.path.insert(0, AUTO)
W, H, FPS, GAP = 1080, 1920, 30, 0.35
ND = "/usr/share/fonts/truetype/noto"
AR = f"{ND}/NotoNaskhArabic-SemiBold.ttf"; URB, URR = f"{ND}/NotoNastaliqUrdu-Bold.ttf", f"{ND}/NotoNastaliqUrdu-Regular.ttf"
LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GOLD, CREAM = (232, 190, 92), (255, 240, 205)

def font(path, size, rtl): return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)

def fit(d, text, path, size, maxw, rtl):
    while size > 28:
        f = font(path, size, rtl)
        if d.textlength(text, font=f, **(dict(direction="rtl", language="ar" if path == AR else "ur") if rtl else {})) <= maxw: return f
        size -= 2
    return font(path, size, rtl)

def card_layer(c):
    """RGBA 1080x1920 layer with the card panel in the top area (y 150..~640); returns (layer, bottom y)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rows = []  # (text, font path, size, colour, rtl, line height)
    if c.get("label"): rows.append((c["label"], URB, 54, GOLD, True, 100))
    if c.get("ar"): rows.append((c["ar"], AR, 92, (255, 255, 255), True, 160))
    if c.get("tr"): rows.append((c["tr"], LAT, 46, (255, 226, 140), False, 76))
    if c.get("ur"): rows.append((c["ur"], URR, 46, CREAM, True, 118))
    if c.get("ref"): rows.append((c["ref"], LAT, 34 if rows else 38, GOLD, False, 62 if rows else 60))
    top, pad = 150, 34; hgt = sum(r[5] for r in rows) + 2 * pad - (10 if c.get("ar") else 0)
    d.rounded_rectangle((44, top, W - 44, top + hgt), 36, fill=(8, 20, 16, 178), outline=GOLD + (230,), width=3)
    y = top + pad
    for text, path, size, col, rtl, lh in rows:
        f = fit(d, text, path, size, W - 160, rtl); kw = dict(direction="rtl", language="ar" if path == AR else "ur") if rtl else {}
        tw = d.textlength(text, font=f, **kw); asc, desc = f.getmetrics()
        yy = y + (lh - (asc + desc)) / 2 + (8 if path == AR else 0)
        d.text(((W - tw) / 2, yy), text, font=f, fill=col, stroke_width=2 if path != AR else 0, stroke_fill=(0, 0, 0), **kw)
        y += lh
    return lay, top + hgt

def base_frame(src, person):
    """Picture as a 1080x1920 frame. Person pictures are shrunk to 78% and set low on a blurred copy, so the card never
    covers the man's head; masjid pictures stay full-frame (their card is only a small reference line)."""
    im = Image.open(src).convert("RGB"); s = max(W / im.width, H / im.height)
    full = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    full = full.crop(((full.width - W) // 2, (full.height - H) // 2, (full.width - W) // 2 + W, (full.height - H) // 2 + H))
    if not person: return full
    bg = full.filter(ImageFilter.GaussianBlur(28)); sw, sh = int(W * .78), int(H * .78)
    fg = full.resize((sw, sh), Image.LANCZOS); bg.paste(fg, ((W - sw) // 2, H - sh - 30)); return bg

def clip(base, lay, secs, out):
    n = int(round(secs * FPS))
    ff = subprocess.Popen(["nice", "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "2", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for k in range(n):
        p = k / max(1, n - 1); z = 1 + .05 * p; cw, ch = W / z, H / z
        fr = base.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).convert("RGBA")
        a = min(1, max(0, (k / FPS - .25) / .35))
        if a > 0:
            l = lay if a >= 1 else Image.fromarray(__import__("numpy").dstack([__import__("numpy").array(lay)[..., :3],
                                                     (__import__("numpy").array(lay)[..., 3] * a).astype("uint8")]))
            fr.alpha_composite(l)
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()

def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

def main(js, preview=False):
    ep = json.load(open(js, encoding="utf-8")); wd = os.path.join("cache", ep["id"]); os.makedirs(wd, exist_ok=True)
    for k, s in enumerate(ep["scenes"]):
        c = s.get("card")
        if not c: continue
        person = s["src"].startswith("clips/"); lay, _ = card_layer(c); base = base_frame(s["src"], person)
        if preview:
            b = base.convert("RGBA"); b.alpha_composite(lay); b.convert("RGB").save(os.path.join(wd, f"card{k}.jpg"), quality=88); continue
        v = os.path.join(wd, f"v{k}.mp3"); secs = (dur(v) if os.path.exists(v) else 5) + GAP + 1.0
        clip(base, lay, secs, os.path.join(wd, f"c{k}.mp4")); print("card clip", k, round(secs, 1), "s", flush=True)

if __name__ == "__main__":
    main(sys.argv[1], "--preview" in sys.argv)
