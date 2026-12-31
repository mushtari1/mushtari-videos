# Compose car-lineup-v2.jpg from the v2 renders (system python3 + PIL).
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
D = os.path.dirname(os.path.abspath(__file__)); O = D + '/out/'; OLD = os.environ.get('OLDRENDERS', D + '/old/')
OUTF = sys.argv[1]
F = '/home/user/mushtari-videos/auto/assets/fonts/'
fT = ImageFont.truetype(F + 'NotoSans-Black.ttf', 34); fB = ImageFont.truetype(F + 'NotoSans-Black.ttf', 25); fS = ImageFont.truetype(F + 'NotoSans-SemiBold.ttf', 16)
fM = ImageFont.truetype(F + 'NotoSans-Medium.ttf', 17); fX = ImageFont.truetype(F + 'NotoSans-SemiBold.ttf', 13); fb2 = ImageFont.truetype(F + 'NotoSans-Black.ttf', 19)
BG = (226, 229, 233)
S = Image.new('RGB', (1920, 1080), BG); d = ImageDraw.Draw(S)

def load(path, box, pad=.04):
    """load a render, composite on BG, auto-crop around the car and fit into box (w,h)."""
    im = Image.open(path).convert('RGBA')
    if im.getextrema()[3][0] < 255:  # transparent render (car only): add our own soft ground shadow
        a = im.split()[3]; bb = a.point(lambda v: 255 if v > 150 else 0).getbbox()
        x0, y0, x1, y1 = bb; cw, ch = x1 - x0, y1 - y0
        import numpy as np
        M = np.array(a) > 150; cols = np.nonzero(M.any(0))[0]
        ybot = np.array([np.nonzero(M[:, c])[0].max() for c in cols])
        pts = list(zip(cols.tolist(), ybot.tolist())); hull = []
        for p in pts:  # hull along the bottom (largest y) of the silhouette
            while len(hull) >= 2 and ((hull[-1][0] - hull[-2][0]) * (p[1] - hull[-2][1]) - (hull[-1][1] - hull[-2][1]) * (p[0] - hull[-2][0])) >= 0: hull.pop()
            hull.append(p)
        hx = np.array([h[0] for h in hull], float); hy = np.array([h[1] for h in hull], float); ybot = np.interp(cols, hx, hy)
        sh = Image.new('L', im.size, 0); sd = ImageDraw.Draw(sh)
        up, dn = ch * .10, ch * .045
        poly = [(int(c), int(y - up)) for c, y in zip(cols[::3], ybot[::3])] + [(int(c), int(y + dn)) for c, y in zip(cols[::-3], ybot[::-3])]
        sd.polygon(poly, fill=255)
        core_ = sh.filter(ImageFilter.GaussianBlur(max(2, ch * .015))).point(lambda v: int(v * .75))
        soft = sh.filter(ImageFilter.GaussianBlur(max(4, ch * .07))).point(lambda v: int(v * .55))
        sha = ImageChops.lighter(core_, soft)
        bg = Image.new('RGBA', im.size, BG + (255,)); blk = Image.new('RGBA', im.size, (40, 44, 52, 255)); blk.putalpha(sha)
        bg.alpha_composite(blk); bg.alpha_composite(im); im = bg
    else:
        bb = (0, 0, im.width, im.height)
    w, h = box; x0, y0, x1, y1 = bb; cw, ch = x1 - x0, y1 - y0
    sc = min(w * (1 - 2 * pad) / cw, h * (1 - 2 * pad) / ch)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + ch * .03
    rw, rh = w / sc, h / sc
    can = Image.new('RGB', (im.width + 4000, im.height + 4000), BG); can.paste(im.convert('RGB'), (2000, 2000))
    crop = can.crop((int(cx - rw / 2) + 2000, int(cy - rh / 2) + 2000, int(cx + rw / 2) + 2000, int(cy + rh / 2) + 2000))
    # fill outside-of-image areas with BG
    return crop.resize((w, h), Image.LANCZOS)

def tag(x, y, txt, dark=False):
    tw = d.textlength(txt, font=fX); d.rounded_rectangle((x, y, x + tw + 14, y + 20), 9, fill=(40, 44, 54) if dark else (255, 255, 255))
    d.text((x + 7, y + 1), txt, font=fX, fill=(255, 255, 255) if dark else (40, 44, 54))

# header
d.rectangle((0, 0, 1920, 58), fill=(24, 28, 40))
d.text((22, 6), 'MUSHTARI', font=fT, fill=(255, 210, 80)); d.text((22 + d.textlength('MUSHTARI ', font=fT), 6), 'GAARIYAN  v3', font=fT, fill=(255, 255, 255))
d.text((520, 18), 'nayi front, asli tyre, wing mirrors, kaale sheeshe  |  apne naam, apni grille aur lights  |  koi brand, logo ya badge nahi', font=fM, fill=(200, 206, 220))
d.text((1700, 18), 'Karachi + Racer', font=fM, fill=(255, 210, 80))

HERO = [('shaheen', 'SHAHEEN', 'family sedan'), ('raftaar', 'RAFTAAR', 'sporty fastback sedan'), ('badshah', 'BADSHAH', 'crossover SUV'),
        ('dala', 'DALA', 'double-cabin pickup'), ('pahalwan', 'PAHALWAN', 'badi 4x4 SUV'), ('chhotu', 'CHHOTU', '660cc city hatch')]
CW, CH, Y0 = 640, 404, 60
for i, (k, name, hint) in enumerate(HERO):
    x, y = (i % 3) * CW, Y0 + (i // 3) * CH
    S.paste(load(O + f'{k}_fq_white.png', (CW, 256), .03), (x, y))
    S.paste(load(O + f'{k}_side_silver.png', (CW // 2, 112), .05), (x, y + 256))
    S.paste(load(O + f'{k}_rq_black.png', (CW // 2, 112), .05), (x + CW // 2, y + 256))
    tag(x + 10, y + 10, 'SAFED'); tag(x + 10, y + 262, 'SILVER'); tag(x + CW // 2 + 10, y + 262, 'KALA', True)
    d.rectangle((x, y + 368, x + CW - 1, y + CH - 2), fill=(30, 34, 44))
    d.text((x + 14, y + 369), name, font=fB, fill=(255, 255, 255))
    d.text((x + 22 + d.textlength(name, font=fB), y + 378), hint, font=fS, fill=(200, 206, 218))
    if i % 3: d.line((x, y, x, y + CH), fill=(205, 209, 215), width=2)
SM = [(O + 'bulbul_fq_red.png', 'BULBUL', 'chhoti sporty hatch'), (O + 'jeeta_fq_white.png', 'JEETA', 'chhota pickup'), (O + 'police_fq_police.png', 'POLICE', 'Shaheen, police rang'),
      (OLD + 'glb_minibus_fq.png', 'MINIBUS', 'coaster wagon'), (OLD + 'glb_rickshaw_fq.png', 'RICKSHAW', 'auto rickshaw'), (OLD + 'glb_motorbike_fq.png', 'BIKE', '70cc bike')]
Y1 = Y0 + 2 * CH; SW, SH = 320, 1080 - Y1
for i, (p, name, hint) in enumerate(SM):
    x = i * SW
    if 'glb_' in p:
        im = Image.open(p).convert('RGB'); ca = (250, 170, 650, 450) if 'motorbike' in p else (80, 60, 820, 520)
        im = im.crop(ca); r = min(SW / im.width, (SH - 30) / im.height); im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        cell = Image.new('RGB', (SW, SH - 30), im.getpixel((2, 2))); cell.paste(im, ((SW - im.width) // 2, (SH - 30 - im.height) // 2)); S.paste(cell, (x, Y1))
    else:
        S.paste(load(p, (SW, SH - 30), .05), (x, Y1))
    d.rectangle((x, Y1 + SH - 30, x + SW - 1, 1079), fill=(30, 34, 44))
    d.text((x + 10, Y1 + SH - 30), name, font=fb2, fill=(255, 255, 255)); d.text((x + 18 + d.textlength(name, font=fb2), Y1 + SH - 25), hint, font=fX, fill=(200, 206, 218))
    if i: d.line((x, Y1, x, 1080), fill=(205, 209, 215), width=2)
d.line((0, Y1, 1920, Y1), fill=(205, 209, 215), width=2)
tag(3 * SW + 8, Y1 + 6, 'pehle jaise (v1)', True)
S.save(OUTF, quality=92)
print(OUTF)
