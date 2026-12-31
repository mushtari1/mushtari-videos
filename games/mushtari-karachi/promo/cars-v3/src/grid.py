import sys
from PIL import Image
# grid.py out.jpg view ids... : crop each render to its alpha bbox, 4 per row
out, view, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
ims = []
for i in ids:
    im = Image.open(f'out/{i}_{view}_white.png').convert('RGBA'); bb = im.split()[3].getbbox(); im = im.crop(bb)
    bg = Image.new('RGBA', im.size, (196, 201, 208, 255)); bg.alpha_composite(im); ims.append(bg.convert('RGB'))
W = 480; H = 300; cols = min(4, len(ims)); rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (W * cols, H * rows), (196, 201, 208))
for k, im in enumerate(ims):
    r = min(W / im.width, H / im.height) * .96; im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    S.paste(im, ((k % cols) * W + (W - im.width) // 2, (k // cols) * H + (H - im.height) // 2))
S.save(out, quality=90)
