#!/usr/bin/env python3
"""Afroz Merchant promo story (user's request 2026-12-19: "Haan story lagao").

Makes a 9:16 video story for the personal Instagram afrozmerchant that shows the
first seconds of a brand reel with a banner and the brand handle, so the user's
3,119 followers find the brand pages.

usage: python3 auto/tools/promo_story.py <reel.mp4> <brand_key> [out.mp4] [--seconds 15]
brand_key: gems, cartoons, neki, wafa, trader, perfume, lights
Prints the output path and the tag position (x, y) for user_tags.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1080, 1920
BRANDS = {
    "gems":     ("MUSHTARI GEMS",     "mushtarigems",    "Qudrat ke rang, roz naya pathar", (16, 92, 58)),
    "cartoons": ("MUSHTARI CARTOONS", "mushtaricartoon", "Bachon ke liye Islamic cartoon",  (20, 96, 170)),
    "neki":     ("MUSHTARI NEKI",     "mushtarieneki",   "Roz Seerat aur Qasas ul Anbiya",  (14, 100, 80)),
    "wafa":     ("MUSHTARI WAFA",     "mushtariewafa",   "Roz nayi Urdu shayari",           (120, 30, 60)),
    "trader":   ("MUSHTARI TRADER",   "mushtaritrader",  "ICT course aur market update",    (30, 30, 30)),
    "perfume":  ("MUSHTARI PERFUME",  "mushtariperfume", "Roz nayi khushboo",               (90, 50, 20)),
    "lights":   ("MUSHTARI LIGHTS",   "mushtarifancylights", "Fancy lights, real videos",  (60, 40, 10)),
}
GOLD = (212, 175, 55)


def font(size):
    return ImageFont.truetype(FB, size)


def centered(d, y, text, f, fill):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


def overlay(brand_key, path):
    title, handle, line, color = BRANDS[brand_key]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # top banner
    d.rounded_rectangle((60, 120, W - 60, 330), 36, fill=(0, 0, 0, 190), outline=GOLD, width=4)
    centered(d, 150, "AFROZ MERCHANT KI PASAND", font(40), GOLD)
    centered(d, 210, title, font(66), (255, 255, 255, 255))
    # bottom pill with the handle (the user tag sits here)
    d.rounded_rectangle((90, 1500, W - 90, 1750), 48, fill=color + (235,), outline=GOLD, width=5)
    centered(d, 1525, "Is page ko follow karein", font(44), (255, 255, 255, 255))
    centered(d, 1590, "@" + handle, font(64), GOLD)
    centered(d, 1675, line, font(36), (235, 235, 235, 255))
    im.save(path)
    return handle, 0.5, 1625 / H


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    secs = 15
    if "--seconds" in sys.argv:
        secs = float(sys.argv[sys.argv.index("--seconds") + 1])
        args = [a for a in args if a != str(sys.argv[sys.argv.index("--seconds") + 1])]
    src, key = args[0], args[1]
    out = args[2] if len(args) > 2 else f"stories/promo/{key}-{os.path.basename(src)}"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    tmp = tempfile.mkdtemp()
    png = os.path.join(tmp, "ov.png")
    handle, x, y = overlay(key, png)
    vf = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[b];"
          f"[b][1:v]overlay=0:0,format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-t", str(secs), "-i", src, "-i", png,
           "-filter_complex", vf, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "medium",
           "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest", out]
    subprocess.run(cmd, check=True)
    print(json.dumps({"out": out, "user_tag": {"username": handle, "x": x, "y": round(y, 3)}}))


if __name__ == "__main__":
    main()
