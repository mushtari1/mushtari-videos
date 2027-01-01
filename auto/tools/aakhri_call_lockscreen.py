import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS, D = 1080, 1920, 30, 7.0
FD = "/usr/share/fonts/truetype/noto/"
def F(n, s): return ImageFont.truetype(FD + n, s)
bg = Image.open("/home/user/mushtari-videos/auto/clips/AC01v2/S01.jpg").convert("RGB")
bg = bg.crop((0, 0, bg.width, int(bg.width * 16 / 9))).resize((W, H)).filter(ImageFilter.GaussianBlur(38))
bg = Image.blend(bg, Image.new("RGB", (W, H), (4, 8, 16)), 0.55)
def ctext(d, y, t, f, fill):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=fill)
base = bg.copy(); d = ImageDraw.Draw(base)
big = F("NotoSans-Thin.ttf", 300); t = "2:13"; w = d.textlength(t, font=big)
d.text(((W - w) / 2 - 40, 380), t, font=big, fill=(245, 246, 250))
d.text(((W + w) / 2 - 20, 600), "AM", font=F("NotoSans-Light.ttf", 70), fill=(235, 236, 242))
call = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c = ImageDraw.Draw(call)
c.rounded_rectangle((70, 1080, W - 70, 1500), 60, fill=(22, 26, 34, 225))
c.ellipse((120, 1140, 280, 1300), fill=(70, 80, 100, 255)); c.text((200, 1220), "F", font=F("NotoSans-Medium.ttf", 90), fill=(235, 238, 245), anchor="mm")
c.text((320, 1150), "Fahad Bhai", font=F("NotoSans-Medium.ttf", 74), fill=(245, 246, 250))
c.text((322, 1250), "Incoming call...", font=F("NotoSans-Light.ttf", 46), fill=(190, 198, 210))
for cx, col, lab in ((330, (214, 48, 49), "Decline"), (W - 330, (46, 170, 84), "Accept")):
    c.ellipse((cx - 62, 1330, cx + 62, 1454), fill=col + (255,))
    c.text((cx, 1392), lab, font=F("NotoSans-Medium.ttf", 30), fill=(255, 255, 255), anchor="mm")
CALL_T = float(sys.argv[1]) if len(sys.argv) > 1 else 3.2
out = sys.stdout.buffer
for n in range(int(D * FPS)):
    t = n / FPS; z = 1.0 + 0.05 * t / D
    fr = base.copy()
    if t >= CALL_T:
        a = min(1.0, (t - CALL_T) / 0.35); dy = int(60 * (1 - a))
        buzz = (int(6 * math.sin(t * 90)) if ((t - CALL_T) % 1.2) < 0.55 else 0)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(call, (buzz, dy))
        al = np.asarray(lay).copy(); al[..., 3] = (al[..., 3] * a).astype(np.uint8); fr = Image.alpha_composite(fr.convert("RGBA"), Image.fromarray(al)).convert("RGB")
        if buzz: fr = fr.transform((W, H), Image.AFFINE, (1, 0, -buzz * 0.6, 0, 1, 0))
    fr = fr.resize((int(W * z), int(H * z)), Image.BILINEAR); x0 = (fr.width - W) // 2; y0 = (fr.height - H) // 2
    out.write(np.asarray(fr.crop((x0, y0, x0 + W, y0 + H))).tobytes())
