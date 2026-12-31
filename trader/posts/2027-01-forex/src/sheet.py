"""contact sheet: python3 sheet.py out.png img1 img2 ... (5 per row, 324x576 each)"""
import sys
from PIL import Image
fs = sys.argv[2:]; w, h = 324, 576; cols = 5; rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (w * cols, h * rows), (0, 0, 0))
for k, f in enumerate(fs): S.paste(Image.open(f).convert('RGB').resize((w, h)), ((k % cols) * w, (k // cols) * h))
S.save(sys.argv[1])
