"""Mushtari TV promo video (1080x1920): app screens from capture.js (apps/tv/video) + Laksh voice + Roman Urdu captions.
Usage: python3 make_tutorial.py <shots dir> <out.mp4>
Render only: this script never posts anything."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "auto"))
import cinema_engine as ce  # voice() = Laksh (VOICE LOCK), dur()

SHOTS, OUT = sys.argv[1], sys.argv[2]
WD = os.path.join(SHOTS, "_build"); os.makedirs(WD, exist_ok=True)
W, H = 1080, 1920
GOLD, INK, BG = (212, 175, 55), (244, 240, 230), (11, 11, 11)
INTER = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_R = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
F = lambda p, s: ImageFont.truetype(p if os.path.exists(p) else ce.DEJ, s)

# (roman caption, Urdu text for the voice). English words are written the way they are spoken.
# "Accounts" stays in English letters: in Urdu letters the voice sometimes said "Accountants" (user 2026-12-19).
SEG = {
 1: ("Assalam-o-Alaikum Merchant Family, kaise ho aap log? Pesh hai Mushtari TV.",
     "السلام علیکم مرچنٹ فیملی، کیسے ہو آپ لوگ؟ پیش ہے، مشتری ٹی وی۔"),
 2: ("Star Plus aur Sony ke purane mashhoor drame, ek hi jagah: Kyunki Saas Bhi Kabhi Bahu Thi, Kasautii Zindagii Kay, Shararat, Ssshhh Koi Hai, Hatim, Aahat, Hum Paanch aur CID.",
     "اسٹار پلس اور سونی کے پرانے مشہور ڈرامے، ایک ہی جگہ: کیونکی ساس بھی کبھی بہو تھی، کسوٹی زندگی کی، شرارت، شش، کوئی ہے، حاتم، آہٹ، ہم پانچ، اور سی آئی ڈی۔"),
 3: ("Bollywood ki purani filmein: Devdas, Naya Daur, Amar Akbar Anthony, Namak Halaal, aur Hollywood bhi.",
     "بالی وُڈ کی پرانی فلمیں: دیوداس، نیا دور، امر اکبر انتھونی، نمک حلال، اور ہالی وُڈ بھی۔"),
 4: ("Live news: Geo, ARY, BBC, CNBC, Al Jazeera, aur Indian news bhi.",
     "لائیو نیوز: جیو، اے آر وائی، بی بی سی، سی این بی سی، الجزیرہ، اور انڈین نیوز بھی۔"),
 5: ("Islamic: Makkah aur Madinah live, aur Hazrat Yousuf alaihissalam ki series.",
     "اسلامک میں: مکہ اور مدینہ لائیو، اور حضرت یوسف علیہ السلام کی سیریز۔"),
 6: ("Ab dhoondne ki zaroorat nahi. Sirf ek click par poori qistein non-stop dekhein, woh bhi bilkul free.",
     "اب ڈھونڈنے کی ضرورت نہیں۔ صرف ایک کلک پر، پوری قسطیں نان اسٹاپ دیکھیں، وہ بھی بالکل فری۔"),
 7: ("Mushtari TV abhi download karein: mushtaritrader.com/tv. To aaiye, Mushtari ke saath judiye.",
     "مشتری ٹی وی ابھی ڈاؤن لوڈ کریں، مشتری ٹریڈر ڈاٹ کام سلیش ٹی وی سے۔ تو آئیے، مشتری کے ساتھ جڑیے۔"),
}
PAD = 0.55  # silence after each line

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def jupiter(size):
    """Small banded planet for the frame header (same look as the app)."""
    s = size * 4; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bands = [(0, "#e8c98f"), (.16, "#b9874a"), (.24, "#e8c98f"), (.30, "#d9a35c"), (.41, "#e8c98f"), (.45, "#f3e3bd"),
             (.52, "#e8c98f"), (.55, "#c07a3f"), (.66, "#e8c98f"), (.70, "#d9b071"), (.77, "#e8c98f"), (.80, "#a8743f"), (.88, "#e8c98f")]
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([s * .08, s * .08, s * .92, s * .92], fill=255)
    pl = Image.new("RGBA", (s, s))
    pd = ImageDraw.Draw(pl)
    for i, (y, c) in enumerate(bands):
        y2 = bands[i + 1][0] if i + 1 < len(bands) else 1
        pd.rectangle([0, y * s, s, y2 * s], fill=c)
    pd.ellipse([s * .25, s * .56, s * .43, s * .65], fill="#b4432c")
    shade = Image.new("L", (s, s), 0); ImageDraw.Draw(shade).ellipse([s * .3, s * .15, s * 1.3, s * 1.15], fill=150)
    pl = Image.composite(Image.new("RGBA", (s, s), (0, 0, 0, 255)), pl, shade.filter(ImageFilter.GaussianBlur(s * .08)).point(lambda v: v * .5))
    im.paste(pl, (0, 0), m)
    d.ellipse([s * .02, s * .02, s * .98, s * .98], outline=GOLD, width=int(s * .025))
    return im.resize((size, size), Image.LANCZOS)

JUP = jupiter(92)

def frame(shot, caption, url, out):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    im.paste(JUP, (60, 52), JUP)
    d.text((170, 62), "Mushtari TV", font=F(SERIF, 52), fill=GOLD)
    d.text((172, 126), "Drame • Filmein • Live News • Islamic", font=F(INTER_R, 28), fill=(170, 162, 147))
    f = F(INTER, 40); y = 190
    for ln in wrap(d, caption, f, W - 120)[:4]:
        d.text((60, y), ln, font=f, fill=INK); y += 60
    # phone screen
    top = 430
    sc = Image.open(shot).convert("RGB")
    sw = 840; sh = int(sc.height * sw / sc.width)
    sc = sc.resize((sw, sh), Image.LANCZOS)
    x0 = (W - sw) // 2
    if url:  # browser address bar for the website shots
        d.rounded_rectangle([x0, top, x0 + sw, top + 70], radius=18, fill=(32, 33, 36))
        d.rounded_rectangle([x0 + 18, top + 12, x0 + sw - 18, top + 58], radius=23, fill=(60, 64, 67))
        d.text((x0 + 44, top + 19), "mushtaritrader.com", font=F(INTER_R, 30), fill=(232, 234, 237))
        top += 70
        sc = sc.crop((0, 0, sw, sh - 70)); sh -= 70
    mask = Image.new("L", (sw, sh), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=28 if not url else 0, fill=255)
    if url: ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=28, fill=255); ImageDraw.Draw(mask).rectangle([0, 0, sw, 40], fill=255)
    im.paste(sc, (x0, top), mask)
    d.rounded_rectangle([x0 - 6, (430 if url else top) - 6, x0 + sw + 6, top + sh + 6], radius=34, outline=GOLD, width=4)
    # footer
    fy = H - 92
    d.text((W // 2, fy), "mushtaritrader.com/tv  •  FREE", font=F(INTER, 40), fill=GOLD, anchor="mm")
    im.save(out)

def end_card(out):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    big = jupiter(340); im.paste(big, ((W - 340) // 2, 300), big)
    d.text((W // 2, 760), "MUSHTARI TV", font=F(SERIF, 100), fill=GOLD, anchor="mm")
    lines = ["Star Plus & Sony ke purane drame", "Purani filmein  •  Bollywood  •  Hollywood", "Live News  •  Islamic", "1 click: poori qistein non-stop"]
    for i, t in enumerate(lines): d.text((W // 2, 900 + i * 64), t, font=F(INTER_R, 40), fill=(220, 214, 200), anchor="mm")
    d.rounded_rectangle([110, 1230, W - 110, 1360], radius=30, fill=GOLD)
    d.text((W // 2, 1295), "mushtaritrader.com/tv", font=F(INTER, 56), fill=BG, anchor="mm")
    d.text((W // 2, 1440), "Bilkul FREE  •  Android phone aur TV", font=F(INTER, 40), fill=INK, anchor="mm")
    d.text((W // 2, 1510), "Aaiye, Mushtari ke saath judiye", font=F(INTER_R, 38), fill=GOLD, anchor="mm")
    d.text((W // 2, 1640), "Sab programs unke official YouTube channels se chalte hain.", font=F(INTER_R, 26), fill=(150, 144, 132), anchor="mm")
    im.save(out)

shots = json.load(open(os.path.join(SHOTS, "shots.json")))
# 1) voice per segment
segdur = {}
for k, (rom, ur) in SEG.items():
    mp = os.path.join(WD, f"v{k:02d}.mp3"); ce.voice(ur, mp, "laksh")
    segdur[k] = ce.dur(mp) + PAD
# 2) frames with durations
items = []
for k in SEG:
    ss = [s for s in shots if s["seg"] == k]
    if k == len(SEG):
        f = os.path.join(WD, "end.png"); end_card(f); items.append((f, segdur[k] + 1.2)); continue
    fixed = sum(s["fd"] for s in ss if s["fd"]); free = [s for s in ss if not s["fd"]]
    if free:
        scale = min(1.0, (segdur[k] - 0.8 * len(free)) / fixed) if fixed else 1.0
        rest = max(0.8, (segdur[k] - fixed * scale) / len(free))
    else:  # every screen has a time: stretch or shrink them so the line fits exactly
        scale, rest = segdur[k] / fixed, 0
    for s in ss:
        f = os.path.join(WD, os.path.basename(s["file"]))
        frame(s["file"], SEG[k][0], s.get("url"), f)
        items.append((f, s["fd"] * scale if s["fd"] else rest))
    segdur[k] = sum(t for _, t in items[-len(ss):])  # the screen time decides the gap before the next line
# 3) video from stills
lst = os.path.join(WD, "list.txt")
with open(lst, "w") as fh:
    for f, t in items: fh.write(f"file '{f}'\nduration {t:.3f}\n")
    fh.write(f"file '{items[-1][0]}'\n")
total = sum(t for _, t in items)
# 4) audio: each line starts when its screens start
parts, t0, fc = [], 0.0, []
for i, k in enumerate(SEG):
    parts += ["-i", os.path.join(WD, f"v{k:02d}.mp3")]
    fc.append(f"[{i}:a]adelay={int(t0 * 1000 + 150)}|{int(t0 * 1000 + 150)}[a{i}]"); t0 += segdur[k]
music = os.path.join(ce.AUTO, "assets", "music", "rise.mp3")
n = len(SEG)
mix = "".join(f"[a{i}]" for i in range(n))
args = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst] + parts
if os.path.exists(music):
    args += ["-stream_loop", "-1", "-i", music]
    fc2 = [x.replace(f"[{i}:a]", f"[{i + 1}:a]") for i, x in enumerate(fc)]
    fc2.append(f"[{n + 1}:a]volume=0.10,afade=t=out:st={total - 2:.2f}:d=2[m]")
    fc2.append(f"{mix}[m]amix=inputs={n + 1}:normalize=0,volume=1.0[aout]")
else:
    fc2 = [x.replace(f"[{i}:a]", f"[{i + 1}:a]") for i, x in enumerate(fc)] + [f"{mix}amix=inputs={n}:normalize=0[aout]"]
args += ["-filter_complex", ";".join(fc2), "-map", "0:v", "-map", "[aout]", "-t", f"{total:.2f}",
         "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", OUT]
subprocess.run(args, check=True)
print("OK", OUT, f"{total:.1f}s", "credits", ce.CREDITS_LOG)
