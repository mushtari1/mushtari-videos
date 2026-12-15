"""Mushtari Fancy Lights promo reel (1080x1920)."""
import sys, os, subprocess
sys.path.insert(0, "/home/user/mushtari-videos/auto")
import cinema_engine as c
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, XF = 1080, 1920, 30, 0.4
AV = "QnjUswmC53JbuAxoFM6F"  # Girish
GOLD, WHITE = (245, 200, 110), (255, 255, 255)
SFXD = "/home/user/mushtari-videos/auto/assets/sfx/"
WHOOSH = SFXD + "fast-cinematic-whoosh-swoosh-transition-302283.mp3"
BOOM = SFXD + "deep-cinematic-boom-impact-hit-with-shim-640cc9.mp3"
OUT = "/home/user/mushtari-videos/personal/mushtari-fancy-lights-real.mp4"
os.makedirs("b", exist_ok=True)
c.MUSIC["lights_lux"] = ("Elegant modern luxury instrumental for a premium home lighting brand advert: shimmering bells and "
    "glockenspiel sparkles, warm piano chords, soft lush strings, deep smooth bass and a light modern beat, magical, "
    "warm and uplifting, 95 bpm, no vocals.")
MUSIC = "/home/user/mushtari-videos/auto/assets/music/lights_lux.mp3"
SWITCH = c.sfx("a single crisp light switch click in a quiet room", 1)
SHIM = c.sfx("magical sparkle shimmer chime, bright glittering", 3)

def font(sz): return ImageFont.truetype(c.DEJ, sz)
def run(cmd): subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


F = "/tmp/claude-0/s/466858583335/scratchpad/fl/"
def endcard():
    bg = Image.open(F + "web/p19.jpg").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(30))
    bg = Image.blend(Image.new("RGB", (W, H)), bg, 0.3).convert("RGBA"); d = ImageDraw.Draw(bg)
    lg = Image.open("/home/user/mushtari-videos/branding/assets/lights-logo.png").convert("RGB").resize((520, 520)); m = Image.new("L", (520, 520), 0); ImageDraw.Draw(m).ellipse((0, 0, 520, 520), fill=255)
    bg.paste(lg, ((W - 520) // 2, 220), m)
    def ctext(t, y, sz, col, sw=4):
        f = font(sz)
        while d.textlength(t, font=f) > W - 90: f = font(f.size - 2)
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=col, stroke_width=sw, stroke_fill=(0, 0, 0))
    ctext("MUSHTARI", 800, 120, GOLD, 5); ctext("FANCY LIGHTS", 930, 96, GOLD, 5)
    ctext("Roshni jo dil jeet le", 1060, 56, WHITE)
    d.rounded_rectangle((80, 1180, W - 80, 1600), 40, fill=(0, 0, 0, 190), outline=GOLD + (255,), width=4)
    ctext("ORDER KE LIYE WHATSAPP", 1220, 48, GOLD, 3)
    ctext("0325-1556666", 1290, 92, WHITE, 4)
    ctext("Asli videos dekhein:", 1430, 44, WHITE, 3)
    ctext("mushtarifancylight.com", 1490, 62, GOLD, 4)
    bg.convert("RGB").save("b/end.png")
endcard()
S = [
 (F+"s19.mp4", "Ghar ko roshan karna hai? To dekhiye, Mushtari Fancy Lights!", "MUSHTARI FANCY LIGHTS", "shim"),
 (F+"s21.mp4", "Crystal ring chandeliers, shahi andaaz ke saath.", "CRYSTAL RING CHANDELIER", None),
 (F+"s17.mp4", "Halo ring jhoomar, modern bhi, classy bhi.", "HALO RING CHANDELIER", None),
 (F+"s08.mp4", "Gold aur crystal ka khoobsurat milaap.", "GOLD CRYSTAL CHANDELIER", None),
 (F+"s18.mp4", "Har design, apni alag pehchaan.", "BUBBLE TUBE CHANDELIER", None),
 (F+"s20.mp4", "LED ring lights, jo har nazar ko rok lein.", "LED RING LIGHTS", None),
 (F+"s13.mp4", "Royal gold wall lights,", "WALL LIGHTS", None),
 (F+"s07.mp4", "aur crystal tulip wall lights.", "WALL LIGHTS", None),
 (F+"s02.mp4", "Saath mein modern ceiling lights bhi.", "CEILING LIGHTS", None),
 ("b/end.png", "Mushtari Fancy Lights. Roshni, jo dil jeet le! Order ke liye abhi WhatsApp karein.", "", "boom"),
]
OFF = {F+"s19.mp4": 1.5, F+"s21.mp4": 8.0, F+"s17.mp4": 6.0, F+"s08.mp4": 4.0, F+"s18.mp4": 1.5, F+"s20.mp4": 0.0, F+"s13.mp4": 0.0, F+"s07.mp4": 0.0, F+"s02.mp4": 0.3}
def overlay(name, top, sub):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    g = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(g)
    for y in range(380): gd.line([(0, y), (W, y)], fill=int(150 * (1 - y / 380)))
    for y in range(H - 520, H): gd.line([(0, y), (W, y)], fill=int(200 * (y - H + 520) / 520))
    lay.paste((0, 0, 0, 255), (0, 0), g); d = ImageDraw.Draw(lay)
    if top:
        f = font(86)
        while d.textlength(top, font=f) > W - 100: f = font(f.size - 2)
        d.text(((W - d.textlength(top, font=f)) / 2, 150), top, font=f, fill=GOLD, stroke_width=5, stroke_fill=(0, 0, 0))
    if sub:
        words, lines, cur = sub.split(), [], ""
        for w_ in words:
            if d.textlength((cur + " " + w_).strip(), font=font(54)) > W - 140: lines.append(cur); cur = w_
            else: cur = (cur + " " + w_).strip()
        lines.append(cur); y = H - 380 - 70 * (len(lines) - 1)
        for ln in lines:
            d.text(((W - d.textlength(ln, font=font(54))) / 2, y), ln, font=font(54), fill=WHITE, stroke_width=4, stroke_fill=(0, 0, 0)); y += 70
    lay.save(name); return name

def clip(src, d, ovs, out, pre=0.0):
    if src.endswith(".mp4"):
        ss, sd = OFF.get(src, 0.0), c.dur(src) - OFF.get(src, 0.0)
        sp = max(1.0, (d - pre) / sd)
        vf = f"setpts={sp:.4f}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS}" + (f",tpad=start_duration={pre}:start_mode=clone" if pre else "") + f",trim=0:{d:.3f},setpts=PTS-STARTPTS"
        ins = ["-ss", f"{ss:.2f}", "-i", src]
    else:
        N = int(d * FPS) + 1; zz = f"(1+0.10*(3*pow(on/{N},2)-2*pow(on/{N},3)))"
        im = Image.open(src).convert("RGB"); im = im.resize((W, int(im.height * W / im.width))) if im.width != W else im
        if im.height < H: im = im.resize((int(im.width * H / im.height), H))
        im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)).save(out + ".png"); src = out + ".png"
        vf = f"scale={W*3}:{H*3},zoompan=z='{zz}':d=1:s={W}x{H}:fps={FPS}:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"
        ins = ["-loop", "1", "-framerate", str(FPS), "-t", f"{d}", "-i", src]
    oi, fc, last = [], [f"[0:v]{vf},format=rgba[b0]"], "[b0]"
    for k, (ov, a, b_) in enumerate(ovs):
        oi += ["-i", ov]; fc.append(f"{last}[{k+1}:v]overlay=0:0:enable='between(t,{a:.2f},{b_:.2f})'[b{k+1}]"); last = f"[b{k+1}]"
    fc.append(f"{last}format=yuv420p[v]")
    run(["ffmpeg", "-y", *ins, *oi, "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{d}", "-r", str(FPS),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out])

parts, vos, sfxs, t = [], [], [], 0.0
for i, (src, vo, top, fx) in enumerate(S):
    f = f"b/v{i}.mp3"; c.voice(vo, f, AV, speed=1.05, stability=0.4, style=0.5); vd = c.dur(f)
    lead = 0.6 if i == 0 else 0.25
    D = vd + lead + (1.2 if i == len(S) - 1 else 0.35)
    d = D + (XF if i else 0); st = (XF if i else 0)
    w_ = vo.split(); g = max(1, -(-len(w_) // 8)); per = -(-len(w_) // g)
    grp = [" ".join(w_[q:q + per]) for q in range(0, len(w_), per)]
    ovs, cur = [], st + lead
    for q, gt in enumerate(grp):
        dd = vd * len(gt.split()) / len(w_)
        a = 0 if q == 0 else cur; b_ = d + 1 if q == len(grp) - 1 else cur + dd
        ovs.append((overlay(f"b/ov{i}_{q}.png", top, None if i == len(S) - 1 else gt), a, b_)); cur += dd
    out = f"b/c{i}.mp4"; clip(src, d, ovs, out, pre=0.0); parts.append((out, d))
    vos.append((f, t + lead))
    if fx: sfxs.append((fx, t + 0.3))
    t += D
total = t
print("total", round(total, 1))

ins = []; [ins.extend(["-i", p]) for p, _ in parts]
fc, last, off, cuts = [], "[0:v]", 0.0, []
for k in range(1, len(parts)):
    off += parts[k - 1][1] - XF; cuts.append(off)
    tr = "fadeblack" if k == len(parts) - 1 else ["fade", "smoothleft", "circleopen", "smoothup"][k % 4]
    fc.append(f"{last}[{k}:v]xfade=transition={tr}:duration={XF}:offset={off:.3f}[x{k}]"); last = f"[x{k}]"
run(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(fc), "-map", last, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "b/video.mp4"])

ains, fa, n = ["-i", MUSIC], [], 1
vl = []
for f, st in vos:
    ains += ["-i", f]; fa.append(f"[{n}:a]adelay={int(st*1000)}|{int(st*1000)}[vo{n}]"); vl.append(f"[vo{n}]"); n += 1
fxl = []
for ct in cuts:
    ains += ["-i", WHOOSH]; fa.append(f"[{n}:a]volume=0.3,adelay={int(max(0,ct-0.1)*1000)}|{int(max(0,ct-0.1)*1000)}[f{n}]"); fxl.append(f"[f{n}]"); n += 1
for fx, st in sfxs:
    src = {"switch": SWITCH, "shim": SHIM, "boom": BOOM}[fx]; vol = {"switch": 0.9, "shim": 0.35, "boom": 0.45}[fx]
    trim = ",atrim=0:0.7" if fx == "switch" else ""
    ains += ["-i", src]; fa.append(f"[{n}:a]volume={vol}{trim},adelay={int(st*1000)}|{int(st*1000)}[f{n}]"); fxl.append(f"[f{n}]"); n += 1
fa.append("".join(vl) + f"amix=inputs={len(vl)}:normalize=0[vox]")
fa.append(f"[vox]apad=whole_dur={total:.2f},asplit[voa][vob]")
fa.append(f"[0:a]atrim=0:{total:.2f},afade=t=in:d=0.5,afade=t=out:st={total-2.2:.2f}:d=2.2,volume=0.55[mus]")
fa.append("[mus][vob]sidechaincompress=threshold=0.04:ratio=3:attack=20:release=300[duck]")
fa.append("[voa][duck]" + "".join(fxl) + f"amix=inputs={len(fxl)+2}:normalize=0,alimiter=limit=0.95[a]")
run(["ffmpeg", "-y", *ains, "-filter_complex", ";".join(fa), "-map", "[a]", "-t", f"{total:.2f}", "-c:a", "aac", "-b:a", "192k", "b/audio.m4a"])
run(["ffmpeg", "-y", "-i", "b/video.mp4", "-i", "b/audio.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy", "-shortest", "-movflags", "+faststart", OUT])
print("wrote", OUT, round(c.dur(OUT), 1))
