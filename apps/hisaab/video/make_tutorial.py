"""Mushtari Accounts tutorial video (1080x1920): app screens from capture.js + Laksh voice + Roman Urdu captions.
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
 1: ("Ye hai Mushtari Accounts. Apna daily hisaab kitab aap is mein manage karein, bilkul free.",
     "یہ ہے مشتری Accounts۔ اپنا ڈیلی حساب کتاب، آپ اس میں مینیج کریں، بالکل فری۔"),
 2: ("Mushtari Trader ki website kholein, Mushtari Accounts par tap karein, aur App install dabayein.",
     "مشتری ٹریڈر کی ویب سائٹ کھولیں، مشتری Accounts پر ٹیپ کریں، اور ایپ انسٹال دبائیں۔"),
 3: ("MIS report mein dekhein paisa kahan gaya: zaroori, theek hai, ya fazool.",
     "ایم آئی ایس رپورٹ میں دیکھیں پیسہ کہاں گیا: ضروری، ٹھیک ہے، یا فضول۔"),
 4: ("Munafa MIS: aamdani, kharcha aur munafa, pichle chhe mahine ke saath.",
     "منافع ایم آئی ایس میں آمدنی، خرچہ اور منافع، پچھلے چھ مہینے کے ساتھ۔"),
 5: ("Mahine ke aakhir mein report card: kitna fazool kharch hua, aur agle mahine kitna bach sakta hai.",
     "مہینے کے آخر میں رپورٹ کارڈ ملتا ہے: کتنا فضول خرچ ہوا، اور اگلے مہینے کتنا بچ سکتا ہے۔"),
 6: ("Ab apna hisaab shuru karein: naam, petty cash aur bank likhein.",
     "اب اپنا حساب شروع کریں: نام، پیٹی کیش اور بینک لکھیں۔"),
 7: ("Har kharcha likhein: raqam, kis cheez par, aur ye zaroori tha ya fazool.",
     "ہر خرچہ لکھیں: رقم، کس چیز پر، اور یہ ضروری تھا یا فضول۔"),
 8: ("Aamdani aur petty cash refill bhi yahin se. Upar petty cash hamesha nazar aata hai.",
     "آمدنی اور پیٹی کیش ری فِل بھی یہیں سے۔ اوپر پیٹی کیش ہمیشہ نظر آتا ہے۔"),
 9: ("Lena dena mein udhaar likhein. Payment aate hi baqi khud kam ho jata hai.",
     "لینا دینا میں اُدھار لکھیں، اور پیمنٹ آتے ہی باقی خود کم ہو جاتا ہے۔"),
 10: ("Balance sheet: assets, liabilities aur capital, sab barabar.",
      "بیلنس شیٹ میں ایسیٹس، لائبلٹیز اور کیپیٹل، سب برابر۔"),
 11: ("Tarteeb mein budget likhein, aur har hafte backup WhatsApp par bhej dein.",
      "ترتیب میں بجٹ لکھیں، اور ہر ہفتے بیک اپ واٹس ایپ پر بھیج دیں۔"),
 12: ("Mushtari Accounts. Mushtari Trader ki website se abhi install karein.",
      "مشتری Accounts۔ مشتری ٹریڈر کی ویب سائٹ سے ابھی انسٹال کریں۔"),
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
    d.text((170, 62), "Mushtari Accounts", font=F(SERIF, 52), fill=GOLD)
    d.text((172, 126), "Hisaab Kitab app • kaise chalayein", font=F(INTER_R, 28), fill=(170, 162, 147))
    f = F(INTER, 46); y = 196
    for ln in wrap(d, caption, f, W - 120)[:3]:
        d.text((60, y), ln, font=f, fill=INK); y += 60
    # phone screen
    top = 400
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
    d.rounded_rectangle([x0 - 6, (400 if url else top) - 6, x0 + sw + 6, top + sh + 6], radius=34, outline=GOLD, width=4)
    # footer
    fy = H - 92
    d.text((W // 2, fy), "mushtaritrader.com/accounts", font=F(INTER, 40), fill=GOLD, anchor="mm")
    im.save(out)

def end_card(out):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    big = jupiter(360); im.paste(big, ((W - 360) // 2, 360), big)
    d.text((W // 2, 840), "Mushtari Accounts", font=F(SERIF, 92), fill=GOLD, anchor="mm")
    d.text((W // 2, 930), "Hisaab Kitab", font=F(INTER_R, 44), fill=INK, anchor="mm")
    lines = ["Rozana kharcha  •  Petty cash", "Lena dena  •  Balance sheet", "MIS report  •  Mahina close"]
    for i, t in enumerate(lines): d.text((W // 2, 1060 + i * 64), t, font=F(INTER_R, 40), fill=(200, 194, 180), anchor="mm")
    d.rounded_rectangle([110, 1330, W - 110, 1460], radius=30, fill=GOLD)
    d.text((W // 2, 1395), "mushtaritrader.com/accounts", font=F(INTER, 50), fill=BG, anchor="mm")
    d.text((W // 2, 1530), "Free  •  Bina internet bhi chalti hai", font=F(INTER_R, 36), fill=INK, anchor="mm")
    d.text((W // 2, 1590), "Aap ka hisaab sirf aap ke phone mein", font=F(INTER_R, 36), fill=INK, anchor="mm")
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
    if k == 12:
        f = os.path.join(WD, "end.png"); end_card(f); items.append((f, segdur[k] + 1.2)); continue
    fixed = sum(s["fd"] for s in ss if s["fd"]); free = [s for s in ss if not s["fd"]]
    scale = 1.0
    if fixed > segdur[k] - 0.8 * max(1, len(free)): scale = (segdur[k] - 0.8 * max(1, len(free))) / fixed
    rest = max(0.8, (segdur[k] - fixed * scale) / max(1, len(free)))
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
music = os.path.join(ce.AUTO, "assets", "music", "calm.mp3")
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
