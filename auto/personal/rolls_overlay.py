"""Page-name overlays for the Rolls ad (afroz-rolls-ad). Usage: python3 rolls_overlay.py raw.mp4 out.mp4 scene_durs_csv"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
GOLD = (232, 190, 92); WHITE = (255, 255, 255)
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PAGES = [("AFROZ MERCHANT", "@afrozmerchant"), ("MUSHTARI TRADER", "@mushtaritrader"), ("MUSHTARI GEMSTONE", "@mushtarigems"),
         ("MUSHTARI NEKI", "@mushtarieneki"), ("MUSHTARI-E-WAFA", "@mushtariewafa"), ("MUSHTARI PERFUME", "@mushtariperfume"),
         ("MUSHTARI FANCY LIGHTS", "@mushtarifancylights")]

def chip(lines, y):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(B, 50)
    for k, t in enumerate(lines):
        tw = d.textlength(t, font=f); x = (W - tw) / 2; yy = y + k * 86
        d.rounded_rectangle((x - 30, yy - 12, x + tw + 30, yy + 66), 16, fill=(0, 0, 0, 150), outline=GOLD + (255,), width=3)
        d.text((x, yy), t, font=f, fill=GOLD)
    return im

def names_card():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ft, fn, fh = ImageFont.truetype(B, 60), ImageFont.truetype(B, 50), ImageFont.truetype(R, 34)
    d.rounded_rectangle((90, 260, W - 90, 1300), 36, fill=(0, 0, 0, 190), outline=GOLD + (255,), width=3)  # covers the engine's outro text
    t = "OUR PAGES"; d.text(((W - d.textlength(t, font=ft)) / 2, 300), t, font=ft, fill=WHITE, stroke_width=3, stroke_fill=(0, 0, 0))
    d.line((340, 395, 740, 395), fill=GOLD, width=4)
    y = 440
    for name, h in PAGES:
        d.text(((W - d.textlength(name, font=fn)) / 2, y), name, font=fn, fill=GOLD, stroke_width=3, stroke_fill=(0, 0, 0))
        d.text(((W - d.textlength(h, font=fh)) / 2, y + 60), h, font=fh, fill=WHITE, stroke_width=2, stroke_fill=(0, 0, 0))
        y += 118
    return im

def main(raw, out, durs):
    st = [0.0]
    for d in durs: st.append(st[-1] + d)
    tmp = os.path.dirname(os.path.abspath(out))
    plan = [  # (png, start, end)
        (chip(["AFROZ MERCHANT"], 1380), st[2], st[3]),
        (chip(["MUSHTARI NEKI", "MUSHTARI-E-WAFA"], 1340), st[3], st[4]),
        (chip(["MUSHTARI PERFUME", "MUSHTARI FANCY LIGHTS"], 1340), st[5], st[6]),
        (names_card(), st[-2] + 0.3, st[-1]),
    ]
    ins, fl, last = [], [], "0:v"
    for k, (im, a, b) in enumerate(plan):
        p = os.path.join(tmp, f"_ov{k}.png"); im.save(p); ins += ["-loop", "1", "-i", p]
        fl.append(f"[{k + 1}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.35:alpha=1[o{k}];"
                  f"[{last}][o{k}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})':shortest=1[v{k}]")
        last = f"v{k}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, *ins, "-filter_complex", ";".join(fl), "-map", f"[{last}]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    for k in range(len(plan)): os.remove(os.path.join(tmp, f"_ov{k}.png"))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(",")])
