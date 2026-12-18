"""Website / channel advert builder for Mushtari brands (same style as gems_site_ad.py).

Usage: python3 auto/tools/brand_ad.py perfume|lights|cartoons
Lines live in auto/tools/brand_ad_lines.json. Screenshots (phone frames) are read from SHOTS
(mobile Playwright screenshots, 360x640 @3x). Real product photos / real clips only, no AI images.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import qrcode
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = "/home/user/mushtari-videos"
SHOTS = os.environ.get("AD_SHOTS", "/tmp/claude-0/s/466858583335/scratchpad/ads")
W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf"
FX = "/usr/share/fonts/truetype/poppins/Poppins-ExtraBold.ttf"
WHITE = (255, 255, 255)
LIGHTS_SITE = "/home/user/mushtarifancylight"
RAW = f"{R}/lights/raw"

BRAND = sys.argv[1]
T = {"perfume": dict(acc=(232, 190, 92), bg=(14, 11, 6), stroke=(0, 0, 0)),
     "lights": dict(acc=(240, 200, 110), bg=(10, 10, 14), stroke=(0, 0, 0)),
     "cartoons": dict(acc=(255, 214, 64), bg=(24, 104, 178), stroke=(16, 40, 90))}[BRAND]
ACC, BG, STK = T["acc"], T["bg"], T["stroke"]
WORK = f"{SHOTS}/{BRAND}"; os.makedirs(f"{WORK}/f", exist_ok=True); os.makedirs(f"{WORK}/v", exist_ok=True)

def font(sz, x=False): return ImageFont.truetype(FX if x else FB, sz)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

def ctext(d, y, t, sz, col=None, maxw=980, x=False):
    f = font(sz, x)
    while d.textlength(t, font=f) > maxw and f.size > 24: f = font(f.size - 2, x)
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=col or ACC, stroke_width=5, stroke_fill=STK)

def qr(url, size):
    q = qrcode.QRCode(border=1, box_size=10); q.add_data(url); q.make(fit=True)
    return q.make_image(fill_color="black", back_color="white").convert("RGB").resize((size, size), Image.NEAREST)

def ring(d, x, y):
    for r in (62, 80): d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE, width=7)

# ---------- frame makers: each returns ("img", PIL) or ("clip", spec) ----------
def phone(shot, cap, sub=None, tap=None):
    s = Image.open(f"{SHOTS}/{shot}.png").convert("RGB")
    bg = s.resize((W, H)).filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.35))
    pw, ph = 800, 1422
    sc = s.resize((pw, ph), Image.LANCZOS)
    if tap: ring(ImageDraw.Draw(sc), tap[0] * pw / 1080, tap[1] * ph / 1920)
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw, ph), 46, fill=255)
    x0, y0 = (W - pw) // 2, 400
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((x0 - 10, y0 - 10, x0 + pw + 10, y0 + ph + 10), 56, fill=(20, 20, 20), outline=ACC, width=5)
    bg.paste(sc, (x0, y0), m)
    ctext(d, 120, cap, 66)
    if sub: ctext(d, 222, sub, 42, WHITE)
    return ("img", bg)

def photo(path, cap, sub, foot):
    """A real product photo (perfume bottle) on a dark card."""
    s = Image.open(path).convert("RGB"); sw, sh = s.size; k = min(sw, sh)
    s = s.crop(((sw - k) // 2, (sh - k) // 2, (sw + k) // 2, (sh + k) // 2)).resize((W, W), Image.LANCZOS)
    bg = Image.new("RGB", (W, H), BG); bg.paste(s, (0, 420))
    d = ImageDraw.Draw(bg)
    ctext(d, 150, cap, 84); ctext(d, 290, sub, 50, WHITE)
    ctext(d, 1560, foot, 56)
    return ("img", bg)

def clip(path, ss, cap, sub=None, box=None):
    """A real clip. box=None: full screen (cropped to 9:16) with caption band; box=(x,y,w,h) crop placed in a card."""
    return ("clip", dict(path=path, ss=ss, cap=cap, sub=sub, box=box))

def endcard():
    bg = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(bg)
    if BRAND == "perfume":
        g = Image.open(f"{R}/site/mushtari-perfume/img/group.webp").convert("RGB")
        gw, gh = g.size; g = g.resize((960, int(960 * gh / gw)), Image.LANCZOS); bg.paste(g, (60, 150))
        y = 160 + g.size[1] + 30
        ctext(d, y, "MUSHTARI PERFUME", 80, x=True); ctext(d, y + 110, "Har trader ka, har mood", 48, WHITE)
        url, site, lines = "https://mushtariperfume.com", "mushtariperfume.com", [
            ("WhatsApp karein: 0325-1556666", 50), ("Instagram: @mushtariperfume", 44), ("Price: DM karein", 44)]
        qy = y + 200
    elif BRAND == "lights":
        f = f"{WORK}/f/end_bg.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", f"{RAW}/1000465954.mp4", "-frames:v", "1",
                        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", f], check=True)
        bg = Image.open(f).convert("RGB").filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.32)); d = ImageDraw.Draw(bg)
        logo = Image.open(f"{R}/branding/assets/lights-logo.png").convert("RGBA").resize((260, 260))
        bg.paste(logo, (W // 2 - 130, 150), logo)
        ctext(d, 440, "MUSHTARI FANCY LIGHTS", 76, x=True); ctext(d, 545, "Roshni jo dil jeet le", 48, WHITE)
        url, site, lines = "https://mushtarifancylight.com", "mushtarifancylight.com", [
            ("WhatsApp karein: 0325-1556666", 50), ("Instagram: @mushtarifancylights", 44), ("Price, size, design: WhatsApp par", 40)]
        qy = 660
    else:  # cartoons
        for i in range(H):  # sky gradient
            t = i / H; d.line((0, i, W, i), fill=(int(40 + 60 * t), int(150 + 60 * t), int(235 - 20 * t)))
        f = f"{WORK}/f/end_ali.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "3", "-i", f"{R}/cartoons/C001-wuzu.mp4", "-frames:v", "1",
                        "-vf", "crop=980:1120:50:320", f], check=True)
        a = Image.open(f).convert("RGB").resize((560, 640), Image.LANCZOS)
        m = Image.new("L", a.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *a.size), 48, fill=255)
        d.rounded_rectangle((W // 2 - 290, 110, W // 2 + 290, 770), 58, fill=WHITE); bg.paste(a, (W // 2 - 280, 120), m)
        ctext(d, 810, "MUSHTARI CARTOONS", 86, x=True); ctext(d, 925, "Islami Seekh, Ali ke saath!", 50, WHITE)
        bx = (W // 2 - 300, 1040, W // 2 + 300, 1190)
        d.rounded_rectangle(bx, 40, fill=(230, 33, 23)); f2 = font(74, True)
        d.text(((W - d.textlength("SUBSCRIBE", font=f2)) / 2, 1062), "SUBSCRIBE", font=f2, fill=WHITE)
        ring(d, bx[2] - 40, bx[3] - 20)
        ctext(d, 1240, "YouTube: @MUSHTARICARTOONS", 50, WHITE)
        q = qr("https://www.youtube.com/@MUSHTARICARTOONS", 330)
        d.rounded_rectangle((W // 2 - 185, 1340, W // 2 + 185, 1710), 26, fill=WHITE); bg.paste(q, (W // 2 - 165, 1360))
        ctext(d, 1750, "Roz ek naya cartoon, subscribe zaroor karein", 40, WHITE)
        return ("img", bg)
    d.rounded_rectangle((W // 2 - 200, qy, W // 2 + 200, qy + 400), 24, fill=WHITE); bg.paste(qr(url, 360), (W // 2 - 180, qy + 20))
    ctext(d, qy + 430, site, 64)
    for i, (t, sz) in enumerate(lines): ctext(d, qy + 540 + i * 85, t, sz, WHITE)
    return ("img", bg)

# ---------- per brand storyboards (one list per voice line; (frame, weight)) ----------
CBOX = (50, 320, 980, 1120)  # picture area of the cartoon episodes (drops their burned-in titles/subtitles)
C1, C2 = f"{R}/cartoons/C001-wuzu.mp4", f"{R}/cartoons/C002-namaz-1.mp4"
PIMG = f"{R}/site/mushtari-perfume/img"
SEGS = {
    "perfume": [
        [(photo(f"{PIMG}/tphit.webp", "TP HIT HUA?", "ya loss ho gaya?", "MUSHTARI PERFUME"), 1),
         (photo(f"{PIMG}/moodswing.webp", "HAR MOOD KI", "ek khushboo", "MUSHTARI PERFUME"), 1)],
        [(phone("p00", "mushtariperfume.com", "Website par khud dekhein"), 1)],
        [(phone("p02", "TP Hit hua?", "Mushtari TP Hit lagao"), 1), (phone("p03", "Loss hua?", "Ek spray, mood wapas"), 1)],
        [(photo(f"{PIMG}/gold.webp", "GOLD", "Gold traders ke liye", "9 LUXURY EAU DE PARFUM"), 1),
         (photo(f"{PIMG}/silver.webp", "SILVER", "Saaf, sharp, classy", "9 LUXURY EAU DE PARFUM"), 1),
         (photo(f"{PIMG}/bitcoin.webp", "BITCOIN", "Crypto ke deewanon ke liye", "9 LUXURY EAU DE PARFUM"), 1),
         (photo(f"{PIMG}/ethereum.webp", "ETHEREUM", "Crypto ki doosri pehchaan", "9 LUXURY EAU DE PARFUM"), 1)],
        [(phone("p12", "Mood Guide", "Aaj ka mood, aaj ki khushboo"), 1)],
        [(phone("p01", "App Install Karein", "Phone par website, app ki tarah", tap=(564, 522)), 1),
         (phone("p09", "Order karein", "WhatsApp par", tap=(372, 732)), 1)],
        [(endcard(), 1)],
    ],
    "lights": [
        [(clip(f"{RAW}/1000465953.mp4", 0.5, "GHAR KO ROSHAN", "karna hai?"), 1), (clip(f"{RAW}/1000465954.mp4", 0.5, "CRYSTAL CHANDELIER", None), 1),
         (clip(f"{RAW}/1000465959.mp4", 0.5, "WALL LIGHTS", None), 1)],
        [(phone("l00", "mushtarifancylight.com", "Website par dekhein"), 1)],
        [(phone("l04", "Showroom ki asli videos", "Light par click karein"), 1), (clip(f"{RAW}/1000465960.mp4", 0.5, "ASLI VIDEO", "hamare showroom se"), 1.2)],
        [(phone("l02", "Sab ek jagah", "Chandeliers, Ring, Ceiling, Wall"), 1), (clip(f"{RAW}/1000465965.mp4", 0.5, "CEILING LIGHTS", None), 1),
         (clip(f"{RAW}/1000465948.mp4", 0.5, "MODERN PENDANTS", None), 1)],
        [(phone("l13", "WhatsApp par order", "Light ka code khud chala jayega"), 1), (phone("l05", "WhatsApp par order", "dabayein", tap=(288, 816)), 1)],
        [(phone("l01", "App Install Karein", "Phone par website, app ki tarah", tap=(564, 594)), 1)],
        [(endcard(), 1)],
    ],
    "cartoons": [
        [(clip(C1, 2.0, "BACHON!", "Wuzu aur Namaz seekhein?", CBOX), 1)],
        [(clip(C1, 18.5, "MUSHTARI CARTOONS", "Ali aur Dada Abbu ke saath", CBOX), 1)],
        [(clip(C1, 29.0, "WUZU", None, CBOX), 1), (clip(C2, 9.0, "NAMAZ", None, CBOX), 1), (clip(C2, 28.0, "KALMA, DUAEIN", "achhi aadatein", CBOX), 1)],
        [(clip(C1, 38.5, "ROZ EK NAYA CARTOON", "sirf 1 minute ka", CBOX), 1)],
        [(clip(C2, 49.0, "AMMI ABBU!", "bachon ke saath dekhein", CBOX), 1)],
        [(endcard(), 1)],
    ],
}[BRAND]

# ---------- voice ----------
import cinema_engine as C
LINES = json.load(open(f"{R}/auto/tools/brand_ad_lines.json", encoding="utf-8"))[BRAND]
assert len(LINES) == len(SEGS), (len(LINES), len(SEGS))
V = []
for i, t in enumerate(LINES):
    out = f"{WORK}/v/v{i}.mp3"; C.voice(C.spoken({"text": t}), out, "Laksh"); V.append(out)
D = [dur(v) for v in V]

# ---------- render ----------
def render_img(img, cd, out):
    p = out[:-4] + ".png"; img.save(p); n = int(cd * FPS)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", p, "-vf",
                    f"scale=2160:3840,zoompan=z='1+0.035*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={W}x{H}:fps={FPS},format=yuv420p",
                    "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "19", out], check=True)
    return n

def render_clip(sp, cd, out):
    n = int(cd * FPS); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if sp["box"]:  # card on a bright background (cartoons)
        x, y, w, h = sp["box"]; tw = 1000; th = int(h * tw / w); top = 420
        base = Image.new("RGB", (W, H), BG); bd = ImageDraw.Draw(base)
        for i in range(H): t = i / H; bd.line((0, i, W, i), fill=(int(40 + 60 * t), int(150 + 60 * t), int(235 - 20 * t)))
        bd.rounded_rectangle((W // 2 - tw // 2 - 14, top - 14, W // 2 + tw // 2 + 14, top + th + 14), 50, fill=WHITE)
        bd2 = ImageDraw.Draw(base)
        ctext(bd2, 140, sp["cap"], 92, x=True)
        if sp["sub"]: ctext(bd2, 270, sp["sub"], 54, WHITE)
        ctext(bd2, top + th + 60, "@MUSHTARICARTOONS", 48, WHITE)
        bp = out[:-4] + "_bg.png"; base.save(bp)
        flt = (f"[1:v]crop={w}:{h}:{x}:{y},scale={tw}:{th},setsar=1,fps={FPS}[c];"
               f"[0:v][c]overlay={(W - tw) // 2}:{top}:shortest=1,format=yuv420p[v]")
        ins = ["-loop", "1", "-framerate", str(FPS), "-i", bp, "-ss", str(sp["ss"]), "-i", sp["path"]]
    else:  # full-screen real clip with a dark caption band
        for i in range(520): d.line((0, i, W, i), fill=(0, 0, 0, int(190 * (1 - i / 520))))
        ctext(d, 140, sp["cap"], 84, x=True)
        if sp["sub"]: ctext(d, 260, sp["sub"], 52, WHITE)
        lp = out[:-4] + "_lay.png"; lay.save(lp)
        flt = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},"
               f"zoompan=z='1+0.04*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS}[c];[c][1:v]overlay=0:0,format=yuv420p[v]")
        ins = ["-ss", str(sp["ss"]), "-stream_loop", "-1", "-i", sp["path"], "-loop", "1", "-i", lp]
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", flt, "-map", "[v]", "-an",
                    "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "19", out], check=True)
    return n

GAP = 0.45
clips, starts, t = [], [], 0.0
for i, seg in enumerate(SEGS):
    sd = D[i] + GAP + (2.4 if i == len(SEGS) - 1 else 0)
    starts.append(t); tw = sum(w for _, w in seg)
    for j, ((kind, obj), w) in enumerate(seg):
        cd = round(sd * w / tw, 3); out = f"{WORK}/f/{i}_{j}.mp4"
        n = render_img(obj, cd, out) if kind == "img" else render_clip(obj, cd, out)
        clips.append(out); t += n / FPS
total = t
open(f"{WORK}/f/list.txt", "w").write("".join(f"file '{c}'\n" for c in clips))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/f/list.txt", "-c", "copy", f"{WORK}/f/video.mp4"], check=True)

SFX = f"{R}/auto/assets/sfx"
whoosh = f"{SFX}/fast-cinematic-whoosh-swoosh-transition-302283.mp3"
chime = f"{SFX}/magical-sparkle-shimmer-chime-bright-gli-c9977a.mp3"
click = f"{SFX}/a-single-crisp-light-switch-click-in-a-q-fca796.mp3"
mus = f"{R}/auto/assets/music/{'calm' if BRAND != 'cartoons' else 'calm'}.mp3"
ins, mix, lab = ["-i", f"{WORK}/f/video.mp4", "-stream_loop", "-1", "-i", mus], [], ["[m]"]
mix.append(f"[1:a]atrim=0:{total},afade=t=in:d=1,afade=t=out:st={total-2}:d=2,volume=0.16[m]")
k = 2
for i, v in enumerate(V):
    ins += ["-i", v]; dl = int((starts[i] + 0.15) * 1000)
    mix.append(f"[{k}:a]adelay={dl}|{dl},volume=1.15[v{i}]"); lab.append(f"[v{i}]"); k += 1
fx = [(whoosh, s, 0.35) for s in starts[1:]] + [(chime, 0.05, 0.4), (chime, starts[-1] + 0.2, 0.4)]
if BRAND == "lights": fx.append((click, starts[4] + (D[4] + GAP) * 0.6, 0.7))
if BRAND == "perfume": fx.append((click, starts[5] + 0.4, 0.7))
if BRAND == "cartoons": fx.append((click, starts[-1] + D[-1] * 0.55, 0.7))
for j, (f, s, vol) in enumerate(fx):
    ins += ["-i", f]; dl = int(max(0, s - 0.05) * 1000)
    mix.append(f"[{k}:a]atrim=0:2.5,adelay={dl}|{dl},volume={vol}[x{j}]"); lab.append(f"[x{j}]"); k += 1
mix.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100[a]")
os.makedirs(f"{R}/{BRAND}/ads", exist_ok=True)
out = f"{R}/{BRAND}/ads/{BRAND}-ad.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(mix), "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(total), "-movflags", "+faststart", out], check=True)
print("OK", out, round(total, 1), [round(s, 2) for s in starts])
