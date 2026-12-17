"""Mushtari Cartoons long-form compilation (16:9, 1920x1080) from already-made episodes.

usage: python3 auto/tools/cartoon_compile.py <out-slug> "<Title line>" C001 C002 ...
Writes cartoons/compilations/<out-slug>.mp4 + <out-slug>-thumb.jpg and prints YouTube chapter lines.
Each vertical episode is shown in the centre over a blurred copy of itself; a chapter tag shows for 4 s.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H, FPS = 1920, 1080, 30
GOLD, WHITE = (255, 210, 90), (255, 255, 255)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def fit(d, t, sz, maxw):
    f = ImageFont.truetype(FB, sz)
    while d.textlength(t, font=f) > maxw and f.size > 18:
        f = ImageFont.truetype(FB, f.size - 2)
    return f


def card(path, bgsrc, title, sub, lines):
    bg = Image.open(bgsrc).convert("RGB").resize((W, int(W * 16 / 9))).crop((0, 400, W, 400 + H)).filter(ImageFilter.GaussianBlur(18))
    bg = Image.blend(Image.new("RGB", (W, H), (10, 20, 50)), bg, 0.45); d = ImageDraw.Draw(bg)
    f = fit(d, "MUSHTARI CARTOONS", 64, W - 200); d.text(((W - d.textlength("MUSHTARI CARTOONS", font=f)) / 2, 90), "MUSHTARI CARTOONS", font=f, fill=GOLD, stroke_width=4, stroke_fill=(0, 0, 0))
    f = fit(d, title, 104, W - 160); d.text(((W - d.textlength(title, font=f)) / 2, 230), title, font=f, fill=WHITE, stroke_width=6, stroke_fill=(0, 0, 0))
    f = fit(d, sub, 54, W - 200); d.text(((W - d.textlength(sub, font=f)) / 2, 380), sub, font=f, fill=GOLD, stroke_width=3, stroke_fill=(0, 0, 0))
    y = 520
    for ln in lines:
        f = fit(d, ln, 50, W - 300); d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=WHITE, stroke_width=3, stroke_fill=(0, 0, 0)); y += 72
    bg.save(path)


def tag(path, text):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = fit(d, text, 46, 620)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle((40, 40, 40 + tw + 60, 40 + 84), 24, fill=(0, 0, 0, 170), outline=GOLD + (255,), width=3)
    d.text((70, 52), text, font=f, fill=WHITE)
    lay.save(path)


if __name__ == "__main__":
    slug, title, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
    plan = {e["id"]: e for e in json.load(open(os.path.join(ROOT, "auto/cartoons_plan.json")))["episodes"]}
    wd = f"/tmp/cartoon_comp/{slug}"; os.makedirs(wd, exist_ok=True)
    eps = []
    for i, eid in enumerate(ids):
        e = plan[eid]; f = os.path.join(ROOT, e.get("file") or f"cartoons/{eid}-{e['slug']}.mp4")
        eps.append((f"Part {i + 1}: {e['topic'].split(':')[0].strip()}", f))
    first = f"{wd}/f0.png"; run(["ffmpeg", "-y", "-ss", "3", "-i", eps[0][1], "-frames:v", "1", first])
    card(f"{wd}/intro.png", first, title, "Bachon ke liye, aasaan Urdu mein", [t for t, _ in eps][:6])
    parts = []
    # intro 5 s with soft silence
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", "5", "-i", f"{wd}/intro.png", "-f", "lavfi", "-t", "5", "-i", "anullsrc=r=44100:cl=stereo",
         "-vf", f"zoompan=z='1+0.0006*on':d=1:s={W}x{H}:fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-shortest", f"{wd}/p0.mp4"])
    parts.append(f"{wd}/p0.mp4")
    chapters, t = ["0:00 Shuru"], 5.0
    for k, (txt, f) in enumerate(eps, 1):
        tag(f"{wd}/tag{k}.png", txt)
        fc = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:3,eq=brightness=-0.15[bg];"
              f"[b]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/2:0[m];[m][1:v]overlay=0:0:enable='lt(t,4.5)',fps={FPS},format=yuv420p[v];"
              f"[0:a]aresample=44100,aformat=channel_layouts=stereo[a0]")
        run(["ffmpeg", "-y", "-i", f, "-i", f"{wd}/tag{k}.png", "-filter_complex", fc, "-map", "[v]", "-map", "[a0]",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", f"{wd}/p{k}.mp4"])
        parts.append(f"{wd}/p{k}.mp4")
        chapters.append(f"{int(t // 60)}:{int(t % 60):02d} {txt}"); t += dur(f"{wd}/p{k}.mp4")
    with open(f"{wd}/list.txt", "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in parts)
    out = os.path.join(ROOT, f"cartoons/compilations/{slug}.mp4"); os.makedirs(os.path.dirname(out), exist_ok=True)
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{wd}/list.txt", "-c", "copy", "-movflags", "+faststart", out])
    Image.open(f"{wd}/intro.png").convert("RGB").save(out.replace(".mp4", "-thumb.jpg"), quality=90)
    print("OK", out, round(dur(out), 1))
    print("\n".join(chapters))
