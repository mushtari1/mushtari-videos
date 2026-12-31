import sys
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fb = ImageFont.truetype(F, 26); fs = ImageFont.truetype(F, 18)
BG = (205, 210, 217)
def crop(p, box=None):
    im = Image.open(p).convert('RGBA')
    if box: im = im.crop(box)
    bb = im.split()[3].getbbox(); im = im.crop(bb)
    bg = Image.new('RGBA', im.size, BG + (255,)); bg.alpha_composite(im); return bg.convert('RGB')
def fit(im, W, H):
    r = min(W / im.width, H / im.height) * .94; return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
cars = [('shaheen', 'white'), ('raftaar', 'white'), ('badshah', 'white'), ('dala', 'white'), ('pahalwan', 'white'), ('chhotu', 'white'), ('bulbul', 'red'), ('jeeta', 'white'), ('police', 'police')]
CW, CH = 320, 210; TOP = 60; LAB = 34
WT = CW * 6; rowsH = (CH + LAB) * 3
WH = 330
S = Image.new('RGB', (WT, TOP + rowsH + WH + 40), (24, 28, 36)); d = ImageDraw.Draw(S)
d.text((20, 14), 'GAARIYON KE FRONT:  v2 (pehle)  ->  v3 (ab)', font=fb, fill=(245, 200, 70))
d.text((760, 20), 'nayi grille aur lights, asli tyre, wing mirrors, kaale sheeshe | koi brand ya logo nahi', font=fs, fill=(220, 224, 230))
for k, (c, p) in enumerate(cars):
    r, q = divmod(k, 3); x0 = q * CW * 2; y0 = TOP + r * (CH + LAB)
    for j, f in enumerate([f'v2ref/{c}_fq_{p}.png', f'out/{c}_fq_{p}.png']):
        im = fit(crop(f), CW - 8, CH - 8); cell = Image.new('RGB', (CW - 4, CH), BG); cell.paste(im, ((CW - 4 - im.width) // 2, (CH - im.height) // 2)); S.paste(cell, (x0 + j * CW + 2, y0))
        d.rounded_rectangle((x0 + j * CW + 8, y0 + 6, x0 + j * CW + 58, y0 + 30), 6, fill=(40, 44, 52) if j == 0 else (200, 150, 30)); d.text((x0 + j * CW + 16, y0 + 8), 'v2' if j == 0 else 'v3', font=fs, fill=(255, 255, 255))
    d.text((x0 + 12, y0 + CH + 5), c.upper(), font=fb, fill=(255, 255, 255))
y0 = TOP + rowsH + 10
d.text((20, y0), 'PAHIYA (close-up):  v2 mein sirf rim  ->  v3 mein kaala rubber tyre, sidewall aur tread', font=fs, fill=(245, 200, 70)); y0 += 30
# v2 front wheel: crop around the front wheel of the v2 front 3/4 render
v2 = Image.open('v2ref/shaheen_fq_white.png').convert('RGBA'); bb = v2.split()[3].getbbox(); W2 = bb[2] - bb[0]; H2 = bb[3] - bb[1]
wb = (bb[0] + int(W2 * .43), bb[1] + int(H2 * .45), bb[0] + int(W2 * .70), bb[3])
panels = [('v2', crop('v2ref/shaheen_fq_white.png', wb))] + [('v3 ' + c, crop(f'out/{c}_wz_white.png')) for c in ('shaheen', 'badshah', 'dala', 'pahalwan', 'bulbul')]
PW = WT // len(panels)
for k, (t, im) in enumerate(panels):
    im = fit(im, PW - 10, WH - 50); cell = Image.new('RGB', (PW - 6, WH - 20), BG); cell.paste(im, ((PW - 6 - im.width) // 2, (WH - 20 - im.height) // 2)); S.paste(cell, (k * PW + 3, y0))
    d.rounded_rectangle((k * PW + 10, y0 + 6, k * PW + 20 + 11 * len(t), y0 + 30), 6, fill=(40, 44, 52) if k == 0 else (200, 150, 30)); d.text((k * PW + 16, y0 + 8), t, font=fs, fill=(255, 255, 255))
S.save(out, quality=88); print(S.size)
