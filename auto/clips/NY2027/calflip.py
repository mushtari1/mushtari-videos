"""Free calendar page-turn clip (PIL + ffmpeg): 31 December 2026 -> 1 January 2027 on a painted wall."""
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
bg_path, out = sys.argv[1], sys.argv[2]
W, H, FPS, SECS = 1080, 1920, 30, 5.4
DEJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
NAS = "/usr/share/fonts/truetype/noto/NotoNastaliqUrdu-Bold.ttf"
bg = Image.open(bg_path).convert("RGB").resize((W, H))
PW, PH = 600, 640; X0, Y0 = (W - 520) // 2 + 40, 560  # page box (upper half: captions sit at 70% height)
def F(p, s): return ImageFont.truetype(p, s)
def page(month, day, year, band, urdu):
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, PW - 1, PH - 1), 18, fill=(246, 240, 226, 255), outline=(200, 190, 170, 255), width=3)
    d.rounded_rectangle((0, 0, PW - 1, 150), 18, fill=band); d.rectangle((0, 110, PW - 1, 150), fill=band)
    f = F(DEJ, 62); d.text(((PW - d.textlength(month, font=f)) / 2, 40), month, font=f, fill=(255, 255, 255))
    f = F(DEJ, 300); bb = d.textbbox((0, 0), day, font=f); d.text(((PW - (bb[2] - bb[0])) / 2 - bb[0], 165), day, font=f, fill=(40, 36, 32))
    f = F(DEJ, 78); d.text(((PW - d.textlength(year, font=f)) / 2, 500), year, font=f, fill=band[:3])
    f = F(NAS, 40); d.text(((PW - d.textlength(urdu, font=f)) / 2, 572), urdu, font=f, fill=(90, 80, 70), features=["-kern"]) if False else None
    return im
old = page("DECEMBER", "31", "2026", (168, 38, 38, 255), "")
new = page("JANUARY", "1", "2027", (30, 110, 70, 255), "")
old, new = old.resize((520, 555), Image.LANCZOS), new.resize((520, 555), Image.LANCZOS); PW, PH = 520, 555
back = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); ImageDraw.Draw(back).rounded_rectangle((0, 0, PW - 1, PH - 1), 18, fill=(222, 214, 196, 255))
def coeffs(dst, src):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()
def warp(img, quad):  # quad = dest corners TL, TR, BR, BL on the canvas
    src = [(0, 0), (PW, 0), (PW, PH), (0, PH)]
    return img.transform((W, H), Image.PERSPECTIVE, coeffs(quad, src), Image.BICUBIC)
def binding(c):
    d = ImageDraw.Draw(c); d.rounded_rectangle((X0 - 20, Y0 - 46, X0 + PW + 20, Y0 + 14), 14, fill=(60, 42, 30, 255))
    for rx in (X0 + 150, X0 + PW - 150):
        d.ellipse((rx - 16, Y0 - 34, rx + 16, Y0 - 2), fill=(200, 200, 205, 255), outline=(120, 120, 125, 255), width=3)
def shadow(c):
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(s).rounded_rectangle((X0 + 10, Y0 + 18, X0 + PW + 14, Y0 + PH + 24), 18, fill=(0, 0, 0, 120))
    c.alpha_composite(s.filter(ImageFilter.GaussianBlur(14)))
def ease(p): return p * p * (3 - 2 * p)
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
N = int(SECS * FPS); T0, T1 = 1.3, 2.6
for k in range(N):
    t = k / FPS; c = bg.copy().convert("RGBA"); shadow(c)
    c.alpha_composite(warp(new, [(X0, Y0), (X0 + PW, Y0), (X0 + PW, Y0 + PH), (X0, Y0 + PH)]))
    if t < T1:
        p = 0 if t < T0 else ease((t - T0) / (T1 - T0)); th = p * math.pi
        h = math.cos(th) * PH; grow = math.sin(th) * 0.22 * PW  # the swinging edge comes towards the viewer
        if h > 1:
            quad = [(X0, Y0), (X0 + PW, Y0), (X0 + PW + grow, Y0 + h), (X0 - grow, Y0 + h)]
            pg = old.copy()
            if p > 0:  # darken as it turns
                dk = Image.new("RGBA", (PW, PH), (0, 0, 0, int(110 * math.sin(th)))); pg = Image.alpha_composite(pg, Image.new("RGBA", (PW, PH))); pg.alpha_composite(dk); pg.putalpha(old.split()[3])
            c.alpha_composite(warp(pg, quad))
        elif h < -1:
            h = h * 0.32; quad = [(X0 - grow * .5, Y0 + h), (X0 + PW + grow * .5, Y0 + h), (X0 + PW, Y0), (X0, Y0)]
            bk = back.copy(); a = int(255 * min(1, (T1 - t) / 0.45)); bk.putalpha(bk.split()[3].point(lambda v: v * a // 255))
            c.alpha_composite(warp(bk, quad))
    binding(c)
    z = 1 + 0.035 * (t / SECS); cw, ch = W / z, H / z
    fr = c.convert("RGB").resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait(); print("OK", out)
