#!/usr/bin/env python3
"""New-post teaser story (user's request 2026-12-21: "jo bhi posting ho rahi hai, us ki story bhi
laga diya karo, poori nahi, taake sab ko pata chale ke ye lagayi hai").

Takes the first seconds of the reel that was just posted and adds a "NAYI POST" banner and the
page handle, so followers see in their stories that a new post is up. Not the whole video.

usage: python3 auto/tools/post_story.py <reel.mp4> <brand> [out.mp4] [--seconds 10]
brand: neki, wafa, trader, cartoons, gems, perfume, lights, afroz
Prints JSON: {"out": ..., "seconds": ...}. Commit + push the file, then post its raw URL with
instagram_create_story (video_url) and, for pages that have Facebook, facebook_organic_create_video_story.
"""
import json, os, subprocess, sys, tempfile, datetime
from PIL import Image, ImageDraw, ImageFont

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 720, 1280
GOLD = (212, 175, 55)
BRANDS = {
    "neki":     ("MUSHTARI NEKI",     "mushtarieneki",       (14, 100, 80)),
    "wafa":     ("MUSHTARI WAFA",     "mushtariewafa",       (120, 30, 60)),
    "trader":   ("MUSHTARI TRADER",   "mushtaritrader",      (30, 30, 30)),
    "cartoons": ("MUSHTARI CARTOONS", "mushtaricartoon",     (20, 96, 170)),
    "gems":     ("MUSHTARI GEMS",     "mushtarigems",        (16, 92, 58)),
    "perfume":  ("MUSHTARI PERFUME",  "mushtariperfume",     (90, 50, 20)),
    "lights":   ("MUSHTARI LIGHTS",   "mushtarifancylights", (60, 40, 10)),
    "afroz":    ("AFROZ MERCHANT",    "afrozmerchant",       (40, 30, 70)),
}


def font(size):
    return ImageFont.truetype(FB, size)


def centered(d, y, text, f, fill):
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def overlay(brand, path):
    title, handle, color = BRANDS[brand]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 1040, W - 50, 1225), 34, fill=color + (230,), outline=GOLD, width=3)
    d.rounded_rectangle((200, 1000, W - 200, 1068), 28, fill=(200, 20, 30, 245), outline=GOLD, width=3)
    centered(d, 1012, "NAYI POST", font(38), (255, 255, 255, 255))
    centered(d, 1092, "Poori video profile par dekhein", font(30), (255, 255, 255, 255))
    centered(d, 1144, "@" + handle, font(40), GOLD)
    im.save(path)


def main():
    argv = sys.argv[1:]
    secs = 10.0
    if "--seconds" in argv:
        i = argv.index("--seconds"); secs = float(argv[i + 1]); del argv[i:i + 2]
    src, brand = argv[0], argv[1]
    if brand not in BRANDS:
        sys.exit(f"unknown brand {brand}; one of {', '.join(BRANDS)}")
    day = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5))).strftime("%Y-%m-%d")
    out = argv[2] if len(argv) > 2 else f"stories/new/{day}-{brand}-{os.path.basename(src)}"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    png = os.path.join(tempfile.mkdtemp(), "ov.png")
    overlay(brand, png)
    vf = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[b];"
          f"[b][1:v]overlay=0:0,fade=t=out:st={max(0, secs - 0.6):.2f}:d=0.6,format=yuv420p[v];"
          f"[0:a]afade=t=out:st={max(0, secs - 0.8):.2f}:d=0.8[a]")
    base = ["ffmpeg", "-y", "-loglevel", "error", "-t", str(secs), "-i", src, "-i", png]
    tail = ["-c:v", "libx264", "-preset", "medium", "-crf", "27", "-r", "30",
            "-movflags", "+faststart", "-t", str(secs), out]
    r = subprocess.run(base + ["-filter_complex", vf, "-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "96k"] + tail)
    if r.returncode != 0:  # reel without sound
        vf2 = vf.split(";[0:a]")[0]
        subprocess.run(base + ["-filter_complex", vf2, "-map", "[v]"] + tail, check=True)
    print(json.dumps({"out": out, "seconds": secs}))


if __name__ == "__main__":
    main()
