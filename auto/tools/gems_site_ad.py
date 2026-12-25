import json, os, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

G = "/tmp/claude-0/s/466858583335/scratchpad/gad"
R = "/home/user/mushtari-videos"
W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf"
GOLD = (233, 196, 106)
os.makedirs(f"{G}/f", exist_ok=True)

def font(sz): return ImageFont.truetype(FB, sz)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

def ctext(d, y, t, sz, col=GOLD, maxw=980):
    f = font(sz)
    while d.textlength(t, font=f) > maxw and f.size > 24: f = font(f.size - 2)
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0))
    return f.size

def phone(shot, cap, sub=None, tap=None):
    s = Image.open(f"{G}/{shot}.png").convert("RGB")
    bg = s.resize((W, H)).filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.35))
    pw, ph = 800, 1422
    sc = s.resize((pw, ph), Image.LANCZOS)
    if tap:  # tap ring on the button the viewer should press
        d2 = ImageDraw.Draw(sc); x, y = tap[0] * pw / 1080, tap[1] * ph / 1920
        for r, a in ((62, 255), (78, 140)):
            d2.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255), width=7)
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw, ph), 46, fill=255)
    x0, y0 = (W - pw) // 2, 400
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((x0 - 10, y0 - 10, x0 + pw + 10, y0 + ph + 10), 56, fill=(20, 20, 20), outline=GOLD, width=5)
    bg.paste(sc, (x0, y0), m)
    ctext(d, 120, cap, 66)
    if sub: ctext(d, 222, sub, 42, (255, 255, 255))
    return bg

def gem(name, cap, sub):
    s = Image.open(f"{R}/branding/assets/gems/{name}.jpg").convert("RGB").resize((W, W), Image.LANCZOS)
    bg = Image.new("RGB", (W, H), (8, 22, 14)); bg.paste(s, (0, 420))
    d = ImageDraw.Draw(bg)
    ctext(d, 150, cap, 84); ctext(d, 290, sub, 50, (255, 255, 255))
    ctext(d, 1560, "MUSHTARI GEMSTONE", 56)
    return bg

def endcard():
    bg = Image.new("RGB", (W, H), (8, 22, 14)); d = ImageDraw.Draw(bg)
    gs = ["yaqoot", "neelam", "zamurrad", "pukhraj"]
    for i, g in enumerate(gs):
        im = Image.open(f"{R}/branding/assets/gems/{g}.jpg").convert("RGB").resize((210, 210))
        m = Image.new("L", (210, 210), 0); ImageDraw.Draw(m).ellipse((0, 0, 210, 210), fill=255)
        x = 75 + i * 240; bg.paste(im, (x, 230), m); d.ellipse((x - 4, 226, x + 214, 444), outline=GOLD, width=5)
    ctext(d, 520, "MUSHTARI GEMSTONE", 76)
    ctext(d, 625, "Asli Pathar, Bharose ke Saath", 46, (255, 255, 255))
    qr = Image.open(f"{R}/branding/assets/qr-gems.png").convert("RGB").resize((420, 420))
    d.rounded_rectangle((W // 2 - 230, 760, W // 2 + 230, 1220), 24, fill=(255, 255, 255)); bg.paste(qr, (W // 2 - 210, 780))
    ctext(d, 1250, "mushtarigemjewller.com", 64)
    ctext(d, 1360, "WhatsApp karein: 0325-1556666", 52, (255, 255, 255))
    ctext(d, 1450, "Instagram: @mushtarigems", 46, (255, 255, 255))
    ctext(d, 1700, "Riwayati ilm-e-nujoom, sirf rehnumai ke liye.", 34, (200, 200, 200))
    ctext(d, 1750, "Qismat, sehat aur rizq ka maalik sirf Allah hai.", 34, (200, 200, 200))
    return bg

V = [f"{G}/v/v{i}.mp3" for i in range(7)]
D = [dur(v) for v in V]
# (voice index -> list of (frame, weight))
SEG = [
    [(gem("yaqoot", "AAPKA PATHAR", "kaun sa hai?"), 1), (gem("zamurrad", "AUR ZAICHA", "kya kehta hai?"), 1)],
    [(phone("s00-home", "mushtarigemjewller.com", "Website par khud dekhein"), 1)],
    [(phone("s02-finder", "1. Date of Birth", "likhein"), 0.8), (phone("s03-dob", "1. Date of Birth", "likhein", tap=(540, 1550)), 1),
     (phone("s05-res1b", "Aapka Pathar", "foran samne"), 1.6)],
    [(phone("s07-ztab", "2. Zaicha / Kundli", "Birth time + shehar"), 0.8), (phone("s08-zfill", "2. Zaicha / Kundli", "Birth time + shehar", tap=(540, 1070)), 1.2)],
    [(phone("s09-zres1", "Lagna, Chandra, Surya", None), 1), (phone("s10-zres2", "Aapka Khaas Pathar", None), 1),
     (phone("s11-zres3", "Kaun sa kaam suit karta hai", None), 1)],
    [(phone("s12-zres4", "Sirf rehnumai ke liye", "Qismat ka maalik sirf Allah hai"), 1)],
    [(endcard(), 1)],
]
GAP = 0.45
clips, starts, t = [], [], 0.0
for i, seg in enumerate(SEG):
    sd = D[i] + GAP + (2.2 if i == len(SEG) - 1 else 0)
    starts.append(t); tw = sum(w for _, w in seg)
    for j, (img, w) in enumerate(seg):
        cd = round(sd * w / tw, 3); p = f"{G}/f/{i}_{j}.png"; img.save(p)
        out = f"{G}/f/{i}_{j}.mp4"; n = int(cd * FPS)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", p, "-vf",
                        f"scale=2160:3840,zoompan=z='1+0.035*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={W}x{H}:fps={FPS},format=yuv420p",
                        "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "19", out], check=True)
        clips.append(out); t += n / FPS
total = t
open(f"{G}/f/list.txt", "w").write("".join(f"file '{c}'\n" for c in clips))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{G}/f/list.txt", "-c", "copy", f"{G}/f/video.mp4"], check=True)

SFX = f"{R}/auto/assets/sfx"
whoosh = f"{SFX}/fast-cinematic-whoosh-swoosh-transition-302283.mp3"
chime = f"{SFX}/magical-sparkle-shimmer-chime-bright-gli-c9977a.mp3"
click = f"{SFX}/a-single-crisp-light-switch-click-in-a-q-fca796.mp3"
music = f"{R}/auto/assets/music/calm.mp3"
ins, flt = ["-i", f"{G}/f/video.mp4", "-stream_loop", "-1", "-i", music], []
mix = [f"[1:a]atrim=0:{total},afade=t=in:d=1,afade=t=out:st={total-2}:d=2,volume=0.16[m]"]; lab = ["[m]"]
k = 2
for i, v in enumerate(V):
    ins += ["-i", v]; d = int((starts[i] + 0.15) * 1000)
    mix.append(f"[{k}:a]adelay={d}|{d},volume=1.15[v{i}]"); lab.append(f"[v{i}]"); k += 1
fx = [(whoosh, s, 0.35) for s in starts[1:]] + [(chime, 0.05, 0.4), (chime, starts[2] + D[2] * 0.8, 0.35), (chime, starts[4] + 0.2, 0.35),
      (click, starts[2] + (D[2] + GAP) * 0.33, 0.7), (click, starts[3] + (D[3] + GAP) * 0.42, 0.7)]
for j, (f, s, vol) in enumerate(fx):
    ins += ["-i", f]; d = int(max(0, s - 0.05) * 1000)
    mix.append(f"[{k}:a]atrim=0:2.5,adelay={d}|{d},volume={vol}[x{j}]"); lab.append(f"[x{j}]"); k += 1
mix.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100[a]")
os.makedirs(f"{R}/gems/ads", exist_ok=True)
out = f"{R}/gems/ads/website-pathar-zaicha-ad.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(mix), "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(total), "-movflags", "+faststart", out], check=True)
print("OK", out, round(total, 1), [round(s, 2) for s in starts])
