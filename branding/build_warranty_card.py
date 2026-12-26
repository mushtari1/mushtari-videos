"""Mushtari Gemstone Warranty & Certificate Card (user 2026-12-26: "certificate card bana do, jaise GK Jeweller ka hai").
Own design and own wording. Print size 85.6 x 54 mm + 3 mm bleed, 600 dpi. Out: branding/out/warranty-card-*.png/.pdf + mockup."""
import os, math, qrcode
from PIL import Image, ImageDraw, ImageFont, ImageFilter
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(O, exist_ok=True)
DPI = 600; mm = lambda v: int(round(v / 25.4 * DPI)); B = mm(3)
CW, CH = mm(85.6), mm(54); W, H = CW + 2 * B, CH + 2 * B
SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-SemiBold.ttf"; SERIFL = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Light.ttf"
SANS = "/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
GOLD = [(247, 226, 170), (226, 190, 120), (196, 152, 84), (150, 110, 52)]
def gold_grad(w, h, horiz=True):
    g = Image.new("RGB", (w, h)); px = g.load(); n = w if horiz else h
    stops = [(0, (190, 146, 82)), (0.35, (244, 222, 168)), (0.6, (214, 176, 110)), (1, (160, 118, 58))]
    for i in range(n):
        t = i / max(1, n - 1)
        for a, b in zip(stops, stops[1:]):
            if a[0] <= t <= b[0]:
                u = (t - a[0]) / (b[0] - a[0]); c = tuple(int(a[1][k] + (b[1][k] - a[1][k]) * u) for k in range(3)); break
        if horiz:
            for j in range(h): px[i, j] = c
        else:
            for j in range(w): px[j, i] = c
    return g
def black_bg():
    bg = Image.new("RGB", (W, H), (20, 19, 18)); g = Image.new("L", (W, H), 0); d = ImageDraw.Draw(g)
    d.ellipse((-W * 0.2, -H * 0.6, W * 0.9, H * 0.9), fill=60); g = g.filter(ImageFilter.GaussianBlur(W // 6))
    return Image.composite(Image.new("RGB", (W, H), (44, 41, 37)), bg, g)
def gold_text(img, xy, text, font, anchor="la"):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).text(xy, text, font=font, fill=255, anchor=anchor)
    bb = m.getbbox()
    if not bb: return
    gg = gold_grad(bb[2] - bb[0], bb[3] - bb[1]); full = Image.new("RGB", img.size); full.paste(gg, bb[:2])
    img.paste(full, (0, 0), m)
def diamond(img, cx, cy, w):
    """Faceted diamond mark with small sparkles."""
    h = w * 0.78; t = cy - h * 0.42; mid = cy - h * 0.12; bot = cy + h * 0.58; L, R = cx - w / 2, cx + w / 2
    tl, tr = cx - w * 0.28, cx + w * 0.28
    facets = [([(L, mid), (tl, t), (cx - w * 0.12, mid)], 1), ([(tl, t), (cx, t), (cx - w * 0.12, mid)], 0), ([(cx, t), (tr, t), (cx + w * 0.12, mid)], 0),
              ([(tr, t), (R, mid), (cx + w * 0.12, mid)], 2), ([(cx - w * 0.12, mid), (cx, t), (cx + w * 0.12, mid)], 1),
              ([(L, mid), (cx - w * 0.12, mid), (cx, bot)], 2), ([(cx - w * 0.12, mid), (cx + w * 0.12, mid), (cx, bot)], 0), ([(cx + w * 0.12, mid), (R, mid), (cx, bot)], 3)]
    d = ImageDraw.Draw(img)
    for pts, k in facets: d.polygon(pts, fill=GOLD[k], outline=(40, 34, 26), width=max(2, int(w / 90)))
    for sx, sy, r in ((R + w * 0.12, t - h * 0.05, w * 0.07), (L - w * 0.06, t + h * 0.02, w * 0.045), (cx + w * 0.05, t - h * 0.2, w * 0.04)):
        d.polygon([(sx, sy - r), (sx + r * 0.25, sy - r * 0.25), (sx + r, sy), (sx + r * 0.25, sy + r * 0.25), (sx, sy + r), (sx - r * 0.25, sy + r * 0.25), (sx - r, sy), (sx - r * 0.25, sy - r * 0.25)], fill=GOLD[0])
def strip(img, x, w, flip):
    g = gold_grad(w, H, horiz=True); img.paste(g, (x, 0))
    lab = Image.new("RGBA", (H, w), (0, 0, 0, 0)); d = ImageDraw.Draw(lab)
    d.text((H / 2, w / 2), "Warranty & Certificate Card", font=F(SERIF, int(w * 0.36)), fill=(35, 28, 20), anchor="mm")
    lab = lab.rotate(90 if not flip else -90, expand=True); img.paste(lab, (x, 0), lab)
def front():
    im = black_bg(); sw = mm(6.5)
    strip(im, 0, B + sw, False); strip(im, W - B - sw, B + sw, True)
    cx = W / 2; diamond(im, cx, H * 0.30, mm(13))
    gold_text(im, (cx, H * 0.56), "MUSHTARI", F(SERIF, mm(6.6)), "mm")
    gold_text(im, (cx, H * 0.69), "G E M S T O N E", F(SERIFL, mm(3.0)), "mm")
    d = ImageDraw.Draw(im); y = H * 0.765
    d.line((cx - mm(14), y, cx + mm(14), y), fill=(196, 152, 84), width=mm(0.22))
    gold_text(im, (cx, H * 0.83), "Natural Gemstones · Pakistan", F(SERIFL, mm(2.3)), "mm")
    return im
def back():
    im = black_bg(); d = ImageDraw.Draw(im); x0 = B + mm(5); x1 = W - B - mm(5)
    diamond(im, x0 + mm(5), B + mm(7.5), mm(8))
    f_lab = F(SERIF, mm(2.6)); f_txt = F(SERIFL, mm(2.25)); dot = (176, 140, 82)
    gold_text(im, (x0 + mm(12), B + mm(8.6)), "No.", f_lab, "lm"); d.line((x0 + mm(18), B + mm(9.6), x0 + mm(48), B + mm(9.6)), fill=dot, width=mm(0.18))
    q = qrcode.QRCode(border=1, box_size=10); q.add_data("https://mushtarigemjewller.com/"); q.make()
    qi = q.make_image(fill_color=(226, 190, 120), back_color=(20, 19, 18)).convert("RGB").resize((mm(11), mm(11)), Image.NEAREST)
    im.paste(qi, (x1 - mm(11), B + mm(3)))
    lines = ["We certify that this gemstone has been examined by Mushtari Gemstone",
             "and is sold as a natural stone, exactly as described below. Any lab",
             "report given with it carries its own number and lab name."]
    y = B + mm(17)
    for t in lines: gold_text(im, (x0, y), t, f_txt, "lm"); y += mm(3.4)
    y += mm(1.6); half = (x1 - x0) / 2
    def field(x, y, lab, w):
        gold_text(im, (x, y), lab, f_lab, "lm"); lw = d.textlength(lab, font=f_lab)
        d.line((x + lw + mm(1.5), y + mm(1), x + w - mm(3), y + mm(1)), fill=dot, width=mm(0.18))
    field(x0, y, "Stone:", half); field(x0 + half, y, "Weight (ct):", half); y += mm(5.2)
    field(x0, y, "Shape / Colour:", half); field(x0 + half, y, "Lab Report No.:", half); y += mm(5.2)
    field(x0, y, "Date:", half); field(x0 + half, y, "Signature:", half)
    gold_text(im, ((x0 + x1) / 2, H - B - mm(3)), "WhatsApp 0325-1556666  ·  mushtarigemjewller.com", F(SANS, mm(2.1)), "mm")
    return im
def save(im, name):
    im.save(f"{O}/{name}.png", dpi=(DPI, DPI)); im.convert("RGB").save(f"{O}/{name}.pdf", resolution=DPI)
def rounded(im, r):
    c = im.crop((B, B, B + CW, B + CH)); m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.size[0] - 1, c.size[1] - 1), r, fill=255)
    out = Image.new("RGBA", c.size, (0, 0, 0, 0)); out.paste(c, (0, 0), m); return out
def coeffs(src, dst):
    import numpy as np
    A = []; bb = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; bb += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(bb, float)).tolist()
def place(canvas, card, cx, cy, ang):
    c = card.rotate(ang, expand=True, resample=Image.BICUBIC); x, y = int(cx - c.size[0] / 2), int(cy - c.size[1] / 2)
    sh = Image.new("L", canvas.size, 0); sh.paste(c.split()[3].point(lambda v: 110 if v > 0 else 0), (x + 30, y + 55)); sh = sh.filter(ImageFilter.GaussianBlur(38))
    canvas.paste(Image.new("RGB", canvas.size, (55, 55, 58)), (0, 0), sh); canvas.paste(c, (x, y), c)
def mockup(fr, bk, out, size=(1600, 1600), title=None):
    Wm, Hm = size; cv = Image.new("RGB", size, (214, 215, 217)); g = Image.new("L", size, 0)
    ImageDraw.Draw(g).ellipse((-Wm * 0.2, -Hm * 0.3, Wm * 0.9, Hm * 0.8), fill=255); g = g.filter(ImageFilter.GaussianBlur(Wm // 5))
    cv = Image.composite(Image.new("RGB", size, (238, 238, 240)), cv, g)
    a = rounded(fr, mm(3.2)).resize((1000, 631), Image.LANCZOS); b = rounded(bk, mm(3.2)).resize((1000, 631), Image.LANCZOS)
    oy = (Hm - 1600) // 2 + (120 if title else 0)
    k = Wm / 1600; a = a.resize((int(1000 * k), int(631 * k))); b = b.resize((int(1000 * k), int(631 * k)))
    if Wm < Hm:  # story: bigger cards, one above the other
        a = a.resize((int(a.size[0] * 1.3), int(a.size[1] * 1.3))); b = b.resize(a.size)
        place(cv, b, Wm * 0.53, Hm * 0.64, 6); place(cv, a, Wm * 0.47, Hm * 0.36, 10)
    else:
        place(cv, b, Wm * 0.58, Hm * 0.66, 6); place(cv, a, Wm * 0.42, Hm * 0.36, 12)
    if title:
        d = ImageDraw.Draw(cv)
        for i, (t, fnt, col) in enumerate(title):
            d.text((Wm / 2, t), fnt[0], font=fnt[1], fill=col, anchor="mm")
    cv.save(out, quality=92)
fr, bk = front(), back(); save(fr, "warranty-card-front"); save(bk, "warranty-card-back")
mockup(fr, bk, f"{O}/warranty-card-mockup.jpg")
T1 = F(SERIF, 64); T2 = F(SANS, 44); T3 = F(SANS, 40)
mockup(fr, bk, f"{O}/warranty-card-story.jpg", size=(1080, 1920), title=[(150, ("Har Pathar ke Saath", T1), (30, 30, 30)), (250, ("Warranty & Certificate Card", T1), (176, 130, 60)),
       (1690, ("Asli pathar, bharose ke saath", T2), (40, 40, 40)), (1770, ("WhatsApp 0325-1556666", T3), (20, 120, 60))])
print("ok", W, H)
